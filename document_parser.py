from pathlib import Path

from docx import Document
from pypdf import PdfReader

SUPPORTED_DOCUMENT_SUFFIXES = {
    ".txt",
    ".docx",
    ".pdf",
}


def extract_text(file_path:str | Path)-> str:
    path = Path(file_path)
    suffix = path.suffix.lower()


    if suffix == ".txt":
        return path.read_text(
            encoding="utf-8"
        ).strip()


    if suffix == ".docx":
        document = Document(path)

        return "\n".join(
            paragraph.text.strip()
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        )

    if suffix == ".pdf":
        reader = PdfReader(path)

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        ).strip()

    raise ValueError(
        f"暂不支持的文件类型:{suffix or '无扩展名'}"
    )