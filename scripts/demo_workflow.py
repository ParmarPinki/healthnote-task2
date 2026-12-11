"""Run the exact assignment through a running FastAPI server, preserving evidence."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import requests

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--url', default='http://127.0.0.1:8000')
args = parser.parse_args()
session = requests.Session()
session.headers['X-Requested-With'] = 'HealthNote'


def call(method, path, **kwargs):
    response = session.request(method, args.url.rstrip('/') + '/api' + path, timeout=150, **kwargs)
    return response, response.json() if response.content else None


response, current = call('GET', '/patients')
response.raise_for_status()
if current['patients']:
    raise SystemExit('The database must be empty. Existing records have been preserved. Use the UI to work with them, or configure a separate evaluation database.')
_, configuration = call('GET', '/config')
cases = json.loads((root / 'data' / 'task2_cases.json').read_text())
report = {'recorded_at': datetime.now(timezone.utc).isoformat(), 'configuration': configuration, 'cases': []}
for case in cases:
    payload = {k: v for k, v in case.items() if k != 'test_number'}
    response, result = call('POST', '/patients', json=payload)
    report['cases'].append({'original': case, 'http_status': response.status_code, 'response': result})
    print(f"Test {case['test_number']:>2}: {response.status_code} {'created' if response.status_code == 201 else 'rejected'}")
_, report['list_after_create'] = call('GET', '/patients')
if [item['http_status'] for item in report['cases']] != [201, 422, 201, 422, 201, 409, 201, 422, 201, 201]:
    output = root / 'output'; output.mkdir(exist_ok=True)
    (output / 'task2-interrupted.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    raise SystemExit('Unexpected create results. Partial evidence saved; no edit or delete was attempted.')
prem = next(item for item in report['list_after_create']['patients'] if item['full_name'] == 'Prem Kumar')
payload = {k: prem[k] for k in ('full_name', 'date_of_birth', 'email', 'glucose', 'haemoglobin', 'cholesterol')}
payload['email'] = 'gokul@infocare.com'
response, report['edited_record'] = call('PUT', f"/patients/{prem['id']}", json=payload)
response.raise_for_status()
sam = next(item for item in report['list_after_create']['patients'] if item['full_name'] == 'Sam Kerr')
response, _ = call('DELETE', f"/patients/{sam['id']}")
response.raise_for_status()
report['deleted_record'] = {'id': sam['id'], 'full_name': sam['full_name'], 'http_status': response.status_code}
_, report['list_after_delete'] = call('GET', '/patients')
assert len(report['list_after_delete']['patients']) == 5
output = root / 'output'; output.mkdir(exist_ok=True)
(output / 'task2-evidence.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print('Created 6 records. Updated Prem Kumar email to gokul@infocare.com. Deleted Sam Kerr. Final count: 5.')
print(f"Analysis mode: {configuration['ai_provider']}. Evidence: output/task2-evidence.json")
if configuration['ai_provider'] != 'gemini':
    print('Offline demo only: configure and demonstrate the live API before submission.')
