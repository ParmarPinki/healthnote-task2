"""Generate local-only database credentials without printing them."""
import secrets
from pathlib import Path

root = Path(__file__).resolve().parents[1]
destination = root / '.env'
if destination.exists():
    print('Existing .env kept. No credentials changed.')
else:
    template = (root / '.env.example').read_text()
    template = template.replace('DB_PASSWORD=\n', f'DB_PASSWORD={secrets.token_urlsafe(30)}\n')
    template = template.replace('MYSQL_ROOT_PASSWORD=\n', f'MYSQL_ROOT_PASSWORD={secrets.token_urlsafe(36)}\n')
    destination.write_text(template, encoding='utf-8')
    print('Created a private .env with random MySQL credentials. Do not commit this file.')
