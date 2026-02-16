from enum import Enum
from typing import Optional

from pydantic import BaseModel


class JobStatus(str, Enum):
    queued = "queued"
    processing = "processing"
    succeeded = "succeeded"
    failed = "failed"


class CreateConversionResponse(BaseModel):
    job_id: str
    status: JobStatus


class ConversionStatusResponse(BaseModel):
    job_id: str
    status: JobStatus
    title: Optional[str] = None
    presentation_id: Optional[str] = None
    presentation_url: Optional[str] = None
    error_message: Optional[str] = None
