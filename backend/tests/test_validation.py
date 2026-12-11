import json
from datetime import date

import pytest

from app.config import ROOT
from app.validation import ValidationError, validate_patient

CASES = json.loads((ROOT / 'data' / 'task2_cases.json').read_text())


def payload(number=1):
    return {k: v for k, v in CASES[number - 1].items() if k != 'test_number'}


@pytest.mark.parametrize('number', [1, 3, 5, 6, 7, 9, 10])
def test_valid_supplied_values(number):
    result = validate_patient(payload(number), today=date(2026, 11, 17))
    assert result['glucose'] == CASES[number - 1]['glucose']
    assert result['email'] == CASES[number - 1]['email']


@pytest.mark.parametrize('number,fields', [(2, {'email'}), (4, {'date_of_birth'}), (8, {'email', 'date_of_birth'})])
def test_invalid_supplied_values(number, fields):
    with pytest.raises(ValidationError) as error:
        validate_patient(payload(number), today=date(2026, 11, 17))
    assert set(error.value.errors) == fields


@pytest.mark.parametrize('value', ['abc', 'NaN', 'Infinity', '-1', '0', True, None, [], '1e3', '1,000', '1.1234567'])
def test_invalid_numeric_values(value):
    data = payload(); data['glucose'] = value
    with pytest.raises(ValidationError) as error:
        validate_patient(data)
    assert 'glucose' in error.value.errors


@pytest.mark.parametrize('value', ['29/02/2025', '01/01/2100', '2020-01-01', '1/01/2000', '01.01/2000'])
def test_invalid_dates(value):
    data = payload(); data['date_of_birth'] = value
    with pytest.raises(ValidationError):
        validate_patient(data, today=date(2026, 11, 17))


def test_slashes_and_dots_have_same_calendar_meaning():
    dots = payload(); slashes = {**dots, 'date_of_birth': '28/01/1960'}
    assert validate_patient(dots) == validate_patient(slashes)


def test_leap_day_and_today_allowed():
    for value in ['29/02/2000', '17/11/2026']:
        assert validate_patient({**payload(), 'date_of_birth': value}, today=date(2026, 11, 17))


def test_original_fixtures_not_modified():
    assert payload(4)['date_of_birth'] == '31.11.2001'
    assert payload(8)['email'] == 'Kris.wu.gmail.com'
    assert payload(1) == payload(6)
