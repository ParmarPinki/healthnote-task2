"""Validate all fields together so one response explains every input error."""
import math
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

FIELDS = ('full_name', 'date_of_birth', 'email', 'glucose', 'haemoglobin', 'cholesterol')
EMAIL = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")
NUMERIC = re.compile(r'^\d+(?:\.\d+)?$')


class ValidationError(Exception):
    def __init__(self, errors):
        self.errors = errors
        super().__init__('Please correct the highlighted fields.')


def validate_patient(payload, today=None):
    today = today or date.today()
    if not isinstance(payload, dict):
        raise ValidationError({'form': 'Send a JSON object containing the patient fields.'})
    errors, cleaned = {}, {}
    name = payload.get('full_name')
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 120:
        errors['full_name'] = 'Enter a full name between 1 and 120 characters.'
    elif any(ord(c) < 32 for c in name):
        errors['full_name'] = 'The name must not contain control characters.'
    else:
        cleaned['full_name'] = name.strip()
        cleaned['identity_name'] = ' '.join(name.casefold().split())
        if len(cleaned['identity_name']) > 120:
            errors['full_name'] = 'The normalized name must be no more than 120 characters.'

    raw_date = payload.get('date_of_birth')
    if not isinstance(raw_date, str) or not re.fullmatch(r'\d{2}([/.])\d{2}\1\d{4}', raw_date.strip()):
        errors['date_of_birth'] = 'Use dd/mm/yyyy (the supplied dd.mm.yyyy dates are also accepted).'
    else:
        try:
            dob = datetime.strptime(raw_date.strip().replace('.', '/'), '%d/%m/%Y').date()
            if dob > today:
                errors['date_of_birth'] = 'Date of birth cannot be in the future.'
            else:
                cleaned['date_of_birth'] = dob.isoformat()
        except ValueError:
            errors['date_of_birth'] = 'Enter a real calendar date; November has only 30 days.' if raw_date.startswith('31.11') or raw_date.startswith('31/11') else 'Enter a real calendar date.'

    email = payload.get('email')
    if (not isinstance(email, str) or len(email.strip()) > 254
            or not EMAIL.fullmatch(email.strip())
            or email.strip().split('@')[0].startswith('.')
            or email.strip().split('@')[0].endswith('.')
            or '..' in email.strip().split('@')[0]):
        errors['email'] = 'Enter a valid email with an @ sign and a domain, such as name@example.com.'
    else:
        cleaned['email'] = email.strip()

    for field, label in [('glucose', 'Glucose'), ('haemoglobin', 'Haemoglobin'), ('cholesterol', 'Cholesterol')]:
        raw = payload.get(field)
        try:
            if isinstance(raw, bool) or not isinstance(raw, (str, int, float)):
                raise ValueError
            text = str(raw).strip()
            if len(text) > 24 or not NUMERIC.fullmatch(text):
                raise ValueError
            if '.' in text and len(text.split('.')[1]) > 6:
                raise ValueError
            value = float(Decimal(text))
            if not math.isfinite(value) or value <= 0 or value > 1_000_000:
                raise ValueError
            cleaned[field] = value
        except (ValueError, InvalidOperation, OverflowError):
            errors[field] = f'{label} must be a positive, finite number no greater than 1,000,000, with up to 6 decimal places.'
    if errors:
        raise ValidationError(errors)
    return cleaned
