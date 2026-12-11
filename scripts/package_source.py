"""Create a source-only ZIP, explicitly excluding credentials and runtime data."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
output = root / 'output'
output.mkdir(exist_ok=True)
archive = output / 'HealthNote_Task2_Source.zip'
root_files = {'.gitignore', '.dockerignore', '.env.example', 'README.md', 'Dockerfile', 'compose.yaml'}
allowed_directories = {'backend', 'frontend', 'data', 'scripts', 'docs', '.github'}
excluded_parts = {'node_modules', 'dist', '.venv', '.runtime', '.git', '__pycache__', '.pytest_cache'}
files = []
for file in root.rglob('*'):
    if not file.is_file():
        continue
    relative = file.relative_to(root)
    if any(part in excluded_parts for part in relative.parts):
        continue
    if len(relative.parts) == 1:
        if relative.name not in root_files:
            continue
    elif relative.parts[0] not in allowed_directories:
        continue
    if file.name.startswith('.env') and file.name != '.env.example':
        continue
    if file.suffix in {'.pyc', '.log', '.db', '.sqlite3'}:
        continue
    files.append((file, relative))
with ZipFile(archive, 'w', ZIP_DEFLATED) as bundle:
    for file, relative in sorted(files):
        bundle.write(file, Path('Health_prediction_application') / relative)
print(f'Source-only archive created: {archive.name} ({len(files)} files).')
