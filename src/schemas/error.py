from datetime import datetime
from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    error: str = Field(..., description="Summary error message")
    error_type: str = Field(..., description="Error classification tag")
    status_code: int = Field(..., description="HTTP status code")
    timestamp: datetime = Field(..., description="UTC timestamp of the error")
