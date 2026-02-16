from pathlib import Path

from fastapi.testclient import TestClient

from src.main import app, conversion_service


class DummyPDFRenderer:
    def render_pages(self, pdf_path: Path, output_dir: Path) -> list[Path]:
        output = output_dir / "page_1.png"
        output.write_bytes(b"img")
        return [output]


class DummySlidesGateway:
    def create_presentation(self, title: str, folder_id: str | None = None) -> str:
        return "presentation_123"

    def append_image_slide(self, presentation_id: str, image_path: Path, page_no: int) -> None:
        return None

    @staticmethod
    def presentation_url(presentation_id: str) -> str:
        return f"https://docs.google.com/presentation/d/{presentation_id}/edit"


def setup_module() -> None:
    conversion_service.pdf_renderer = DummyPDFRenderer()
    conversion_service.slides_gateway = DummySlidesGateway()


def test_health() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_conversion_and_get_status() -> None:
    client = TestClient(app)
    files = {"file": ("sample.pdf", b"%PDF-1.4 mock", "application/pdf")}
    data = {"title": "NotebookLM Export"}

    create_res = client.post("/v1/conversions", files=files, data=data)
    assert create_res.status_code == 200
    body = create_res.json()
    assert body["status"] == "succeeded"

    job_id = body["job_id"]
    status_res = client.get(f"/v1/conversions/{job_id}")
    assert status_res.status_code == 200
    status_body = status_res.json()
    assert status_body["presentation_id"] == "presentation_123"
    assert status_body["presentation_url"].endswith("/presentation_123/edit")
