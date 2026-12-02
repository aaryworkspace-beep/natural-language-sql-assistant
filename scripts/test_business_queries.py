"""Execute read-only business benchmarks and compare complete result snapshots."""
import argparse
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path
import re
from time import perf_counter

import mysql.connector
ROOT = Path(__file__).resolve().parents[1]

SQL_FILE = ROOT / 'database' / 'indian' / 'business_queries.sql'
FIXTURE = ROOT / 'tests' / 'fixtures' / 'sql_benchmark.json'
REPORT = ROOT / 'docs' / 'sql_query_report.md'
MARKER = re.compile(r'^-- (Q\d{2}) \| (Easy|Medium|Advanced) \| (.+)$', re.MULTILINE)

def read_queries():
    text = SQL_FILE.read_text(encoding='utf-8')
    markers = list(MARKER.finditer(text))
    queries = []
    for idx, match in enumerate(markers):
        end = markers[idx + 1].start() if idx + 1 < len(markers) else len(text)
        sql = text[match.end():end].strip()
        if not sql.endswith(';') or sql.count(';') != 1 or not re.match(r'^(SELECT|WITH)\b', sql, re.IGNORECASE):
            raise ValueError(f'{match.group(1)} must be one SELECT or WITH query')
        queries.append({'id': match.group(1), 'difficulty': match.group(2), 'question': match.group(3), 'sql': sql})
    if len(queries) < 30 or len({q['id'] for q in queries}) != len(queries):
        raise ValueError('Expected at least 30 queries with distinct identifiers')
    return queries

def canonical(value):
    if isinstance(value, Decimal): return str(value)
    if isinstance(value, (datetime, date, time)): return value.isoformat()
    if isinstance(value, timedelta): return str(value)
    if isinstance(value, bytes): return value.decode('utf-8')
    return value

def main():
    from indian_config import DATABASE, connection_config

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true', help='Create a new fixture only if none exists; review it before relying on it')
    args = parser.parse_args()
    queries = read_queries()
    if args.capture and FIXTURE.exists(): raise FileExistsError(f'Refusing to overwrite {FIXTURE}')
    if not args.capture and not FIXTURE.exists(): raise FileNotFoundError(f'Missing baseline fixture: {FIXTURE}')
    expected = None if args.capture else json.loads(FIXTURE.read_text(encoding='utf-8'))
    if expected and (expected['database'] != DATABASE or len(expected['benchmarks']) != len(queries)):
        raise ValueError('Fixture database or benchmark count differs')
    conn = mysql.connector.connect(**connection_config(), database=DATABASE)
    cur = conn.cursor()
    results = []
    try:
        cur.execute('SELECT VERSION()')
        version = cur.fetchone()[0]
        conn.start_transaction(consistent_snapshot=True, isolation_level='REPEATABLE READ', readonly=True)
        for index, query in enumerate(queries):
            start = perf_counter()
            try:
                cur.execute(query['sql'])
                columns = [c[0] for c in cur.description]
                rows = [[canonical(value) for value in row] for row in cur.fetchall()]
                elapsed = (perf_counter() - start) * 1000
                actual = {'columns': columns, 'rows': rows}
                error = None
                if expected:
                    reference = expected['benchmarks'][index]
                    if any(query[k] != reference[k] for k in ('id', 'difficulty', 'question', 'sql')):
                        error = 'Query metadata or SQL differs from baseline'
                    elif actual != reference['expected_result']:
                        error = 'Result differs from baseline'
                results.append({'query': query, 'actual': actual, 'elapsed_ms': elapsed, 'error': error})
            except mysql.connector.Error as exc:
                results.append({'query': query, 'actual': None, 'elapsed_ms': (perf_counter() - start) * 1000, 'error': str(exc)})
            result = results[-1]
            print(f"{query['id']} {'FAIL' if result['error'] else 'PASS'} {result['elapsed_ms']:.2f} ms" + (f": {result['error']}" if result['error'] else ''), flush=True)
    finally:
        conn.rollback()
        cur.close(); conn.close()
    failures = [r for r in results if r['error']]
    if args.capture:
        if failures: raise RuntimeError('Capture failed; no fixture was written')
        FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        payload = {'database': DATABASE, 'mysql_version': version, 'captured_utc': datetime.now(timezone.utc).isoformat(), 'serialization': 'DECIMAL values are strings; dates and times use ISO strings; rows are ordered.', 'benchmarks': [{**r['query'], 'expected_result': r['actual']} for r in results]}
        FIXTURE.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        print(f'Captured {len(results)} benchmarks to {FIXTURE.relative_to(ROOT)}; run again to verify.')
        return
    report = ['# Indian e-commerce SQL benchmark results', '', f'Executed: {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S UTC}', f'MySQL version: {version}', f'Outcome: {len(results)-len(failures)}/{len(results)} passed; {len(failures)} failed.', '', 'Each query was executed in a single repeatable-read, read-only transaction. Results are compared in full, including column names and row order, with the saved fixture. The fixture was captured from this database and checked in a separate execution; a passing result confirms reproducibility, not independent proof of business correctness. Times include fetching all result rows and reflect this local run.', '', '| ID | Difficulty | Result | Rows | Time (ms) | Question |', '| --- | --- | --- | ---: | ---: | --- |']
    for r in results:
        q = r['query']; status = 'FAIL' if r['error'] else 'PASS'
        report.append(f"| {q['id']} | {q['difficulty']} | {status} | {len(r['actual']['rows']) if r['actual'] else '—'} | {r['elapsed_ms']:.2f} | {q['question']} |")
    report += ['', '## Representative results', '']
    for wanted in ('Q02', 'Q07', 'Q12', 'Q20', 'Q36'):
        r = next(x for x in results if x['query']['id'] == wanted)
        report += [f"### {wanted}: {r['query']['question']}", '']
        if r['actual']:
            report += ['| ' + ' | '.join(r['actual']['columns']) + ' |', '| ' + ' | '.join('---' for _ in r['actual']['columns']) + ' |']
            report += ['| ' + ' | '.join('NULL' if v is None else str(v).replace('|', '\\|') for v in row) + ' |' for row in r['actual']['rows']]
        else: report += [f"Error: {r['error']}"]
        report.append('')
    if failures:
        report += ['## Failures', ''] + [f"- {r['query']['id']}: {r['error']}" for r in failures] + ['']
    REPORT.write_text('\n'.join(report), encoding='utf-8')
    print(f"{len(results)-len(failures)}/{len(results)} passed; report: {REPORT.relative_to(ROOT)}")
    if failures: raise SystemExit(1)

if __name__ == '__main__': main()
