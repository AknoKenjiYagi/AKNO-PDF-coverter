from pathlib import Path

from pdf2image import convert_from_path


class PDFRenderer:
    def render_pages(self, pdf_path: Path, output_dir: Path) -> list[Path]:
        images = convert_from_path(str(pdf_path), dpi=150)
        output_paths: list[Path] = []
        for index, image in enumerate(images, start=1):
            path = output_dir / f"page_{index}.png"
            image.save(path, "PNG")
            output_paths.append(path)
        return output_paths
