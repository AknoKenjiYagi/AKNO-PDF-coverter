import tempfile
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from src.models.schemas import JobStatus
from src.services.job_store import ConversionJob, InMemoryJobStore
from src.services.pdf_renderer import PDFRenderer
from src.services.slides_gateway import SlidesGateway


class ConversionService:
    def __init__(
        self,
        job_store: InMemoryJobStore,
        pdf_renderer: PDFRenderer,
        slides_gateway: SlidesGateway | None,
    ) -> None:
        self.job_store = job_store
        self.pdf_renderer = pdf_renderer
        self.slides_gateway = slides_gateway

    def create_job(self, title: str) -> ConversionJob:
        job = ConversionJob(
            job_id=str(uuid.uuid4()),
            status=JobStatus.queued,
            title=title,
        )
        self.job_store.create(job)
        return job

    async def run_conversion(
        self,
        job: ConversionJob,
        file: UploadFile,
        folder_id: str | None,
    ) -> ConversionJob:
        if file.content_type not in {"application/pdf", "application/octet-stream"}:
            raise HTTPException(status_code=400, detail="PDFファイルのみアップロード可能です")

        if self.slides_gateway is None:
            raise HTTPException(status_code=500, detail="Google認証情報が未設定です")

        job.status = JobStatus.processing
        self.job_store.update(job)

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                tmp = Path(tmpdir)
                pdf_path = tmp / "input.pdf"
                pdf_path.write_bytes(await file.read())

                image_paths = self.pdf_renderer.render_pages(pdf_path, tmp)
                presentation_id = self.slides_gateway.create_presentation(job.title, folder_id)
                for idx, image_path in enumerate(image_paths, start=1):
                    self.slides_gateway.append_image_slide(presentation_id, image_path, idx)

                job.presentation_id = presentation_id
                job.presentation_url = self.slides_gateway.presentation_url(presentation_id)
                job.status = JobStatus.succeeded
                self.job_store.update(job)
                return job
        except HTTPException:
            raise
        except Exception as exc:  # noqa: BLE001
            job.status = JobStatus.failed
            job.error_message = str(exc)
            self.job_store.update(job)
            return job

    def get_job(self, job_id: str) -> ConversionJob:
        job = self.job_store.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="job not found")
        return job
