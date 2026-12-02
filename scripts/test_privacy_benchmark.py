"""Capture once or verify the privacy-compatible SQL benchmark through MCP tools."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mcp_server import tools

SQL_FILE = ROOT / 'database/indian/privacy_business_queries.sql'
FIXTURE = ROOT / 'tests/fixtures/privacy_sql_benchmark.json'
REPORT = ROOT / 'docs/privacy_sql_benchmark_report.md'
MARKER = re.compile(r'^-- (P\d{2}) \| (Easy|Medium|Advanced) \| (.+)$', re.MULTILINE)

def queries():
    text = SQL_FILE.read_text(encoding='utf-8')
    matches = list(MARKER.finditer(text))
    items = []
    for index, match in enumerate(matches):
        end = matches[index+1].start() if index+1 < len(matches) else len(text)
        sql = text[match.end():end].strip()
        if not sql.endswith(';') or sql.count(';') != 1: raise ValueError('Expected one SQL statement per question')
        items.append({'id': match.group(1), 'difficulty': match.group(2), 'question': match.group(3), 'sql': sql})
    if len(items) < 40 or len({q['id'] for q in items}) != len(items): raise ValueError('At least 40 distinct questions required')
    return items

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true', help='Capture only if no fixture exists')
    args = parser.parse_args()
    if args.capture and FIXTURE.exists(): raise FileExistsError('Refusing to overwrite the existing fixture')
    expected = None if args.capture else json.loads(FIXTURE.read_text(encoding='utf-8'))['benchmarks']
    items = queries()
    if expected and len(expected) != len(items): raise ValueError('Fixture question count differs')
    results = []
    for index, item in enumerate(items):
        start = perf_counter()
        answer = tools.execute_query(item['sql'])
        elapsed = (perf_counter()-start)*1000
        actual = None
        if answer.get('ok') and not answer['data']['truncated']:
            actual = {k: answer['data'][k] for k in ('columns','rows')}
        error = None
        if actual is None:
            error = 'Query failed or result was truncated'
        elif expected and ({k: expected[index][k] for k in item} != item or expected[index]['expected_result'] != actual):
            error = 'Question, SQL or result differs from fixture'
        results.append({'query': item, 'expected_result': actual, 'elapsed_ms': elapsed, 'error': error})
        print(f"{item['id']} {'FAIL' if error else 'PASS'} {elapsed:.2f} ms", flush=True)
    failures = [r for r in results if r['error']]
    if args.capture:
        if failures: raise RuntimeError('Capture failed; no fixture written')
        FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        FIXTURE.write_text(json.dumps({'captured_utc': datetime.now(timezone.utc).isoformat(), 'database': 'indian_ecommerce_db', 'note': 'Captured from MCP aggregate views and independently rerun; decimals are strings.', 'benchmarks': [{**r['query'], 'expected_result': r['expected_result']} for r in results]}, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
        print('Captured fixture; run without --capture to verify.')
        return
    lines = ['# Privacy-compatible SQL benchmark', '', f'Executed: {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S UTC}', '', f'{len(results)-len(failures)}/{len(results)} passed; {len(failures)} failed. Full results, SQL and questions are in `tests/fixtures/privacy_sql_benchmark.json`.', '', 'Queries run through the MCP execution layer against delivered-only aggregate views. Snapshot matching verifies reproducibility, not independent proof of business correctness. Times include database execution and result fetching.', '', '| ID | Difficulty | Result | Time ms | Question |', '| --- | --- | --- | ---: | --- |']
    for r in results:
        q = r['query']
        lines.append(f"| {q['id']} | {q['difficulty']} | {'FAIL' if r['error'] else 'PASS'} | {r['elapsed_ms']:.2f} | {q['question']} |")
    for wanted in ('P03','P09','P31'):
        r = next(r for r in results if r['query']['id'] == wanted)
        if r['expected_result']:
            result = r['expected_result']
            lines += ['', f"## {wanted}: {r['query']['question']}", '', '| ' + ' | '.join(result['columns']) + ' |', '| ' + ' | '.join('---' for _ in result['columns']) + ' |']
            lines += ['| ' + ' | '.join('NULL' if v is None else str(v) for v in row) + ' |' for row in result['rows']]
    REPORT.write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print(f'{len(results)-len(failures)}/{len(results)} passed; report: {REPORT.relative_to(ROOT)}')
    if failures: raise SystemExit(1)

if __name__ == '__main__': main()
