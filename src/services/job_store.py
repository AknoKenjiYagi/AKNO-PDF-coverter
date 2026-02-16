from dataclasses import dataclass
from typing import Dict, Optional

from src.models.schemas import JobStatus


@dataclass
class ConversionJob:
    job_id: str
    status: JobStatus
    title: str
    presentation_id: Optional[str] = None
    presentation_url: Optional[str] = None
    error_message: Optional[str] = None


class InMemoryJobStore:
    def __init__(self) -> None:
        self._jobs: Dict[str, ConversionJob] = {}

    def create(self, job: ConversionJob) -> None:
        self._jobs[job.job_id] = job

    def get(self, job_id: str) -> Optional[ConversionJob]:
        return self._jobs.get(job_id)

    def update(self, job: ConversionJob) -> None:
        self._jobs[job.job_id] = job
