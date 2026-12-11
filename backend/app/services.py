from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .ai import predict
from .models import Patient
from .validation import ValidationError, validate_patient

AI_COLUMNS = ('remarks', 'review_priority', 'ai_status', 'ai_provider', 'ai_model', 'ai_generated_at')


def serialize(patient: Patient):
    result = {column.name: getattr(patient, column.name) for column in Patient.__table__.columns
              if column.name != 'identity_name'}
    result['date_of_birth'] = patient.date_of_birth.strftime('%d/%m/%Y')
    for field in ('glucose', 'haemoglobin', 'cholesterol'):
        result[field] = float(result[field])
    return result


def duplicate_error():
    return ValidationError({'full_name': 'A patient with this name and date of birth already exists.'})


def save_patient(session: Session, payload: dict, patient_id: int | None = None):
    values = validate_patient(payload)
    old = session.get(Patient, patient_id) if patient_id is not None else None
    if patient_id is not None and old is None:
        raise LookupError('Patient not found.')
    duplicate = session.scalar(select(Patient.id).where(
        Patient.identity_name == values['identity_name'],
        Patient.date_of_birth == date.fromisoformat(values['date_of_birth']),
        Patient.id != (patient_id or -1),
    ))
    if duplicate:
        raise duplicate_error()
    changed_labs = old is None or any(float(values[k]) != float(getattr(old, k))
                                     for k in ('glucose', 'haemoglobin', 'cholesterol'))
    if old is not None and old.date_of_birth.isoformat() != values['date_of_birth']:
        changed_labs = True
    prediction = predict(values) if changed_labs else {k: getattr(old, k) for k in AI_COLUMNS}
    values['date_of_birth'] = date.fromisoformat(values['date_of_birth'])
    patient = old or Patient()
    for key, value in {**values, **prediction}.items():
        setattr(patient, key, value)
    session.add(patient)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise duplicate_error() from None
    session.refresh(patient)
    return serialize(patient)


def retry_prediction(session: Session, patient_id: int):
    patient = session.get(Patient, patient_id)
    if patient is None:
        raise LookupError('Patient not found.')
    values = {k: getattr(patient, k) for k in ('glucose', 'haemoglobin', 'cholesterol')}
    values['date_of_birth'] = patient.date_of_birth.isoformat()
    for key, value in predict(values).items():
        setattr(patient, key, value)
    session.commit()
    session.refresh(patient)
    return serialize(patient)
