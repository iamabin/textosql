from pydantic import BaseModel, Field, StrictBool


class StartRunRequest(BaseModel):## Runtime Data Validation
    message: str = Field(min_length=1)
    database_id: str = Field(min_length=1)
class ResumeRunRequest(BaseModel):
    approved: StrictBool
    feedback: str = ""