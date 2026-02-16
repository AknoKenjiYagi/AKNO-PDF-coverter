from fastapi import FastAPI, File, Form, UploadFile

from src.config import settings
from src.models.schemas import ConversionStatusResponse, CreateConversionResponse
from src.services.conversion_service import ConversionService
from src.services.job_store import InMemoryJobStore
from src.services.pdf_renderer import PDFRenderer
from src.services.slides_gateway import SlidesGateway

app = FastAPI(title="NotebookLM PDF to Google Slides Converter", version="0.1.0")

job_store = InMemoryJobStore()
pdf_renderer = PDFRenderer()
slides_gateway = (
    SlidesGateway(settings.google_application_credentials)
    if settings.google_application_credentials
    else None
)
conversion_service = ConversionService(job_store, pdf_renderer, slides_gateway)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/conversions", response_model=CreateConversionResponse)
async def create_conversion(
    file: UploadFile = File(...),
    title: str = Form(...),
    folder_id: str | None = Form(None),
) -> CreateConversionResponse:
    job = conversion_service.create_job(title=title)
    await conversion_service.run_conversion(job, file, folder_id)
    return CreateConversionResponse(job_id=job.job_id, status=job.status)


@app.get("/v1/conversions/{job_id}", response_model=ConversionStatusResponse)
def get_conversion(job_id: str) -> ConversionStatusResponse:
    job = conversion_service.get_job(job_id)
    return ConversionStatusResponse(
        job_id=job.job_id,
        status=job.status,
        title=job.title,
        presentation_id=job.presentation_id,
        presentation_url=job.presentation_url,
        error_message=job.error_message,
    )
