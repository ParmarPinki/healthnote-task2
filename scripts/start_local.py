"""Start the prepared local workspace without relying on Docker Desktop."""
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
if not (root / 'frontend' / 'dist' / 'index.html').exists():
    raise SystemExit('Build the React frontend first: run pnpm install and pnpm build in frontend/.')
if (root / '.runtime' / 'mysql-8.4.13-winx64' / 'bin' / 'mysqld.exe').exists():
    subprocess.run([sys.executable, str(root / 'scripts' / 'portable_mysql.py')], check=True)
print('Starting React + FastAPI at http://127.0.0.1:8000. Press Ctrl+C to stop.', flush=True)
try:
    subprocess.run([sys.executable, '-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1',
                    '--port', '8000'], cwd=root / 'backend', check=True)
except KeyboardInterrupt:
    pass
