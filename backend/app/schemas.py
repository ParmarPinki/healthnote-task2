from pydantic import BaseModel, ConfigDict, StrictFloat, StrictInt, StrictStr


class PatientInput(BaseModel):
    # Business validation collects all errors, including multiple errors in test #8.
    model_config = ConfigDict(extra='forbid')
    full_name: str
    date_of_birth: str
    email: str
    glucose: StrictStr | StrictFloat | StrictInt
    haemoglobin: StrictStr | StrictFloat | StrictInt
    cholesterol: StrictStr | StrictFloat | StrictInt


class AnalysisInfo(BaseModel):
    ai_provider: str
    ai_configured: bool
    ai_model: str
    database: str = 'MySQL'
