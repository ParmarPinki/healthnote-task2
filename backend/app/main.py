"""FastAPI REST API; also serves the compiled React app in the Docker build."""
import json
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, or_, select, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from .config import ROOT, get_settings
from .database import Base, engine, get_session
from .models import Patient
from .schemas import AnalysisInfo, PatientInput
from .services import retry_prediction, save_patient, serialize
from .validation import ValidationError


@asynccontextmanager
async def lifespan(_app):
    Base.metadata.create_all(engine)
    yield
    engine.dispose()


app = FastAPI(title='HealthNote API', version='1.0.0', lifespan=lifespan,
              description='Patient blood-test records and educational AI remarks. Local evaluation app.')
DB = Annotated[Session, Depends(get_session)]


def write_header(x_requested_with: Annotated[str, Header()] = 'HealthNote'):
    if x_requested_with != 'HealthNote':
        raise HTTPException(403, 'X-Requested-With must be HealthNote.')


@app.middleware('http')
async def secure_requests(request: Request, call_next):
    if request.method in {'POST', 'PUT', 'PATCH', 'DELETE'}:
        # Custom header prevents browser cross-site form submissions. No CORS is enabled.
        if request.headers.get('X-Requested-With') != 'HealthNote':
            return JSONResponse({'error': 'Missing X-Requested-With: HealthNote header.'}, status_code=403)
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'same-origin'
    response.headers['X-Frame-Options'] = 'DENY'
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response


@app.exception_handler(ValidationError)
async def business_error(_request, error):
    status = 409 if 'already exists' in ' '.join(error.errors.values()) else 422
    return JSONResponse({'error': str(error), 'fields': error.errors}, status_code=status)


@app.exception_handler(RequestValidationError)
async def schema_error(_request, error):
    fields = {str(item['loc'][-1]): item['msg'] for item in error.errors()}
    return JSONResponse({'error': 'Check the submitted data.', 'fields': fields}, status_code=422)


@app.exception_handler(LookupError)
async def missing_record(_request, error):
    return JSONResponse({'error': str(error)}, status_code=404)


@app.exception_handler(OperationalError)
async def database_error(_request, _error):
    return JSONResponse({'error': 'MySQL is unavailable. Check the database service and configuration.'}, status_code=503)


@app.get('/api/health')
def health(db: DB):
    db.execute(text('SELECT 1'))
    return {'status': 'ok', 'database': 'MySQL'}


@app.get('/api/config', response_model=AnalysisInfo)
def config():
    settings = get_settings()
    return AnalysisInfo(ai_provider=settings.ai_provider,
                        ai_configured=bool(settings.gemini_api_key) if settings.ai_provider == 'gemini' else True,
                        ai_model=settings.gemini_model if settings.ai_provider == 'gemini' else 'local-demo-rules-v1')


@app.get('/api/patients')
def list_patients(db: DB, q: str = ''):
    statement = select(Patient)
    if q.strip():
        term = q.strip().lower()
        statement = statement.where(or_(func.lower(Patient.full_name).contains(term, autoescape=True),
                                        func.lower(Patient.email).contains(term, autoescape=True)))
    return {'patients': [serialize(row) for row in db.scalars(statement.order_by(Patient.id.desc()))]}


@app.get('/api/patients/{patient_id}')
def read_patient(patient_id: int, db: DB):
    patient = db.get(Patient, patient_id)
    if patient is None:
        raise HTTPException(404, 'Patient not found.')
    return {'patient': serialize(patient)}


@app.post('/api/patients', status_code=201, dependencies=[Depends(write_header)])
def create_patient(payload: PatientInput, db: DB):
    return {'patient': save_patient(db, payload.model_dump())}


@app.put('/api/patients/{patient_id}', dependencies=[Depends(write_header)])
def update_patient(patient_id: int, payload: PatientInput, db: DB):
    return {'patient': save_patient(db, payload.model_dump(), patient_id)}


@app.delete('/api/patients/{patient_id}', status_code=204, dependencies=[Depends(write_header)])
def delete_patient(patient_id: int, db: DB):
    patient = db.get(Patient, patient_id)
    if patient is None:
        raise HTTPException(404, 'Patient not found.')
    db.delete(patient)
    db.commit()
    return Response(status_code=204)


@app.post('/api/patients/{patient_id}/predict', dependencies=[Depends(write_header)])
def retry_ai(patient_id: int, db: DB):
    return {'patient': retry_prediction(db, patient_id)}


@app.get('/api/task-cases')
def task_cases():
    return {'cases': json.loads((ROOT / 'data' / 'task2_cases.json').read_text(encoding='utf-8'))}


frontend = ROOT / 'frontend' / 'dist'
if (frontend / 'index.html').exists():
    app.mount('/assets', StaticFiles(directory=frontend / 'assets'), name='assets')

    @app.get('/', include_in_schema=False)
    def frontend_index():
        return FileResponse(frontend / 'index.html')
