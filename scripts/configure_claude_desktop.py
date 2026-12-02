"""Back up and safely merge the local Claude Desktop MCP configuration."""
import copy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import stat
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path.home() / 'Library/Application Support/Claude/claude_desktop_config.json'
NAME = 'indian-ecommerce-sql'

def main():
    if not CONFIG.is_file() or CONFIG.is_symlink():
        raise RuntimeError('Expected an existing regular Claude Desktop configuration file')
    python = ROOT / '.venv/bin/python'
    if not python.is_file(): raise RuntimeError('Project virtual environment Python is missing')
    original = CONFIG.read_bytes()
    parsed = json.loads(original)
    if not isinstance(parsed, dict): raise ValueError('Claude configuration root must be a JSON object')
    servers = parsed.get('mcpServers', {})
    if not isinstance(servers, dict): raise ValueError('Existing mcpServers must be a JSON object')
    entry = {'command': str(python), 'args': ['-m', 'mcp_server.server'], 'env': {'PYTHONPATH': str(ROOT)}}
    if NAME in servers:
        if servers[NAME] == entry:
            print('Requested Claude server entry is already configured; no changes made.')
            return
        raise RuntimeError('An entry with the requested name already exists; refusing to overwrite it')
    result = copy.deepcopy(parsed)
    result.setdefault('mcpServers', {})[NAME] = entry
    check = copy.deepcopy(result)
    del check['mcpServers'][NAME]
    if 'mcpServers' not in parsed: del check['mcpServers']
    if check != parsed: raise RuntimeError('Existing configuration would not be preserved')
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    backup = CONFIG.with_name(CONFIG.name + f'.backup-{stamp}')
    descriptor = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, 'wb') as file:
        file.write(original)
        file.flush()
        os.fsync(file.fileno())
    if CONFIG.read_bytes() != original:
        raise RuntimeError(f'Claude config changed concurrently; no update made. Backup: {backup}')
    temp_name = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=CONFIG.parent, prefix='.claude-config-', delete=False) as temp:
            temp_name = temp.name
            os.fchmod(temp.fileno(), stat.S_IMODE(CONFIG.stat().st_mode) & 0o600)
            json.dump(result, temp, indent=2, ensure_ascii=False)
            temp.write('\n')
            temp.flush()
            os.fsync(temp.fileno())
        os.replace(temp_name, CONFIG)
        temp_name = None
    finally:
        if temp_name and os.path.exists(temp_name): os.unlink(temp_name)
    print(f'Backed up Claude Desktop config to: {backup}')
    print(f'Added {NAME}; all existing settings were preserved.')

if __name__ == '__main__': main()
