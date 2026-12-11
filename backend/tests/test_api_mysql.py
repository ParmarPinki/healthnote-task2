import pytest
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Patient
from test_validation import payload

pytestmark = pytest.mark.mysql


def test_all_ten_supplied_cases_and_crud(client, mysql_engine):
    results = [client.post('/api/patients', json=payload(n)) for n in range(1, 11)]
    assert [r.status_code for r in results] == [201, 422, 201, 422, 201, 409, 201, 422, 201, 201]
    assert set(results[7].json()['fields']) == {'email', 'date_of_birth'}
    rows = client.get('/api/patients').json()['patients']
    assert len(rows) == 6
    patient = rows[0]
    updated = client.put(f"/api/patients/{patient['id']}", json={**payload(10), 'email': 'gokul@infocare.com'})
    assert updated.status_code == 200
    assert updated.json()['patient']['email'] == 'gokul@infocare.com'
    # A separate SQLAlchemy session proves committed persistence, not an in-memory store.
    with Session(mysql_engine) as session:
        assert session.get(Patient, patient['id']).email == 'gokul@infocare.com'
    assert client.delete(f"/api/patients/{patient['id']}").status_code == 204
    assert len(client.get('/api/patients').json()['patients']) == 5
    assert client.get(f"/api/patients/{patient['id']}").status_code == 404


def test_duplicate_normalization_and_update_exclusion(client):
    first = client.post('/api/patients', json=payload()).json()['patient']
    assert client.post('/api/patients', json={**payload(), 'full_name': '  ROBYN   PEARS  '}).status_code == 409
    assert client.put(f"/api/patients/{first['id']}", json=payload()).status_code == 200


def test_validation_rejects_boolean_and_does_not_save(client):
    assert client.post('/api/patients', json={**payload(), 'glucose': True}).status_code == 422
    assert client.get('/api/patients').json()['patients'] == []


def test_failed_ai_is_saved_then_retry_succeeds(client, monkeypatch):
    monkeypatch.setattr(get_settings(), 'ai_provider', 'gemini')
    monkeypatch.setattr(get_settings(), 'gemini_api_key', '')
    result = client.post('/api/patients', json=payload()).json()['patient']
    assert result['ai_status'] == 'unavailable'
    monkeypatch.setattr(get_settings(), 'ai_provider', 'demo')
    retried = client.post(f"/api/patients/{result['id']}/predict").json()['patient']
    assert retried['ai_status'] == 'demo'


def test_contact_only_edits_reuse_prediction(client, monkeypatch):
    patient = client.post('/api/patients', json=payload()).json()['patient']
    def unexpected_call(_data):
        raise AssertionError('A contact-only edit must not call the AI API.')
    monkeypatch.setattr('app.services.predict', unexpected_call)
    changed = client.put(f"/api/patients/{patient['id']}", json={**payload(), 'email': 'gokul@infocare.com'})
    assert changed.status_code == 200
    assert changed.json()['patient']['remarks'] == patient['remarks']


def test_lab_edit_regenerates_prediction(client, monkeypatch):
    patient = client.post('/api/patients', json=payload()).json()['patient']
    from app.ai import predict
    calls = []
    def tracking(data):
        calls.append(data['glucose']); return predict(data)
    monkeypatch.setattr('app.services.predict', tracking)
    result = client.put(f"/api/patients/{patient['id']}", json={**payload(), 'glucose': 85})
    assert result.status_code == 200 and calls == [85]


def test_search_literal_wildcards_and_write_header(client):
    client.post('/api/patients', json=payload())
    assert len(client.get('/api/patients?q=ROBYN').json()['patients']) == 1
    assert client.get('/api/patients?q=%25').json()['patients'] == []
    assert client.post('/api/patients', json=payload(3), headers={'X-Requested-With': ''}).status_code == 403


def test_not_found_and_health(client):
    assert client.get('/api/health').json()['database'] == 'MySQL'
    assert client.delete('/api/patients/999999').status_code == 404
    assert client.post('/api/patients/999999/predict').status_code == 404
