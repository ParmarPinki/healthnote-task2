import json
from decimal import Decimal
from unittest.mock import Mock

import pytest
import requests

from app.ai import gemini_prediction, laboratory_payload, predict
from app.config import get_settings
from app.validation import validate_patient
from test_validation import payload


@pytest.fixture
def live_settings(monkeypatch):
    monkeypatch.setattr(get_settings(), 'ai_provider', 'gemini')
    monkeypatch.setattr(get_settings(), 'gemini_api_key', 'test-only-not-a-real-key')


def response(remarks='Possible glucose concern; clinical confirmation needed.', priority='review'):
    result = Mock(status_code=200)
    result.json.return_value = {'candidates': [{'finishReason': 'STOP', 'content': {'parts': [
        {'text': json.dumps({'remarks': remarks, 'review_priority': priority})}
    ]}}]}
    return result


def test_payload_omits_personal_details():
    data = laboratory_payload(validate_patient(payload()))
    assert set(data) == {'age_years', 'glucose_mg_dl', 'haemoglobin_g_dl', 'total_cholesterol_mg_dl', 'fasting_status', 'sex'}
    assert 'Robyn' not in json.dumps(data) and '@' not in json.dumps(data)


def test_mysql_decimal_values_can_be_sent_as_json():
    patient = validate_patient(payload())
    patient['haemoglobin'] = Decimal('13.500000')
    assert json.loads(json.dumps(laboratory_payload(patient)))['haemoglobin_g_dl'] == 13.5


def test_live_request_and_structured_response(live_settings, monkeypatch):
    post = Mock(return_value=response()); monkeypatch.setattr('app.ai.requests.post', post)
    result = predict(validate_patient(payload()))
    assert result['ai_status'] == 'complete'
    assert 'clinical confirmation' in result['remarks']
    kwargs = post.call_args.kwargs
    assert kwargs['timeout'][0] == 5 and kwargs['allow_redirects'] is False
    assert kwargs['headers']['x-goog-api-key'] == 'test-only-not-a-real-key'
    assert 'robyn@gmail.com' not in json.dumps(kwargs['json'])


@pytest.mark.parametrize('code', [400, 401, 403, 404, 429, 500, 503])
def test_http_failures_never_become_demo_results(code, live_settings, monkeypatch):
    monkeypatch.setattr('app.ai.requests.post', Mock(return_value=Mock(status_code=code)))
    result = predict(validate_patient(payload()))
    assert result['ai_status'] == 'unavailable'
    assert result['review_priority'] == 'unknown'
    assert 'No prediction generated' in result['remarks']


@pytest.mark.parametrize('exception', [requests.Timeout, requests.ConnectionError])
def test_network_failure_is_visible(exception, live_settings, monkeypatch):
    monkeypatch.setattr('app.ai.requests.post', Mock(side_effect=exception))
    assert predict(validate_patient(payload()))['ai_status'] == 'unavailable'


@pytest.mark.parametrize('remarks,priority', [('', 'review'), ('x' * 1201, 'review'), ('Text', 'healthy'), (42, 'routine')])
def test_invalid_ai_output_rejected(remarks, priority, live_settings, monkeypatch):
    monkeypatch.setattr('app.ai.requests.post', Mock(return_value=response(remarks, priority)))
    assert predict(validate_patient(payload()))['ai_status'] == 'unavailable'


def test_safety_block_rejected(live_settings, monkeypatch):
    result = Mock(status_code=200); result.json.return_value = {'promptFeedback': {'blockReason': 'SAFETY'}}
    monkeypatch.setattr('app.ai.requests.post', Mock(return_value=result))
    assert predict(validate_patient(payload()))['ai_status'] == 'unavailable'


def test_missing_key_never_contacts_network(live_settings, monkeypatch):
    monkeypatch.setattr(get_settings(), 'gemini_api_key', '')
    post = Mock(); monkeypatch.setattr('app.ai.requests.post', post)
    assert predict(validate_patient(payload()))['ai_status'] == 'unavailable'
    post.assert_not_called()


def test_demo_label_is_explicit(monkeypatch):
    monkeypatch.setattr(get_settings(), 'ai_provider', 'demo')
    result = predict(validate_patient(payload(7)))
    assert result['ai_status'] == 'demo'
    assert result['remarks'].startswith('OFFLINE DEMO - not AI generated.')
    assert result['review_priority'] == 'priority'
