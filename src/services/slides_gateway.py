import io
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

SCOPES = [
    "https://www.googleapis.com/auth/presentations",
    "https://www.googleapis.com/auth/drive",
]


class SlidesGateway:
    def __init__(self, credentials_path: str) -> None:
        credentials = service_account.Credentials.from_service_account_file(
            credentials_path,
            scopes=SCOPES,
        )
        self.slides = build("slides", "v1", credentials=credentials)
        self.drive = build("drive", "v3", credentials=credentials)

    def create_presentation(self, title: str, folder_id: str | None = None) -> str:
        presentation = self.slides.presentations().create(body={"title": title}).execute()
        presentation_id = presentation["presentationId"]

        if folder_id:
            file = self.drive.files().get(fileId=presentation_id, fields="parents").execute()
            previous_parents = ",".join(file.get("parents", []))
            self.drive.files().update(
                fileId=presentation_id,
                addParents=folder_id,
                removeParents=previous_parents,
                fields="id, parents",
            ).execute()

        return presentation_id

    def _upload_image(self, image_path: Path) -> str:
        with image_path.open("rb") as f:
            buffer = io.BytesIO(f.read())
        media = MediaIoBaseUpload(buffer, mimetype="image/png", resumable=False)
        file = self.drive.files().create(
            body={"name": image_path.name, "mimeType": "image/png"},
            media_body=media,
            fields="id",
        ).execute()
        return file["id"]

    def append_image_slide(self, presentation_id: str, image_path: Path, page_no: int) -> None:
        image_id = self._upload_image(image_path)
        image_url = f"https://drive.google.com/uc?id={image_id}"
        slide_id = f"slide_{page_no}"
        image_object_id = f"img_{page_no}"

        requests = [
            {
                "createSlide": {
                    "objectId": slide_id,
                    "insertionIndex": page_no,
                }
            },
            {
                "createImage": {
                    "objectId": image_object_id,
                    "url": image_url,
                    "elementProperties": {
                        "pageObjectId": slide_id,
                        "size": {
                            "height": {"magnitude": 405, "unit": "PT"},
                            "width": {"magnitude": 720, "unit": "PT"},
                        },
                        "transform": {
                            "scaleX": 1,
                            "scaleY": 1,
                            "translateX": 0,
                            "translateY": 0,
                            "unit": "PT",
                        },
                    },
                }
            },
        ]

        self.slides.presentations().batchUpdate(
            presentationId=presentation_id,
            body={"requests": requests},
        ).execute()

    @staticmethod
    def presentation_url(presentation_id: str) -> str:
        return f"https://docs.google.com/presentation/d/{presentation_id}/edit"
