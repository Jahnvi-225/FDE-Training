from datetime import datetime
from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["healthy"])
    service: str = Field(..., examples=["fde-training"])
    version: str = Field(..., examples=["0.1.0"])
    timestamp: datetime = Field(...)
