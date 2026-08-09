from pathlib import Path
from document_parser import SUPPORTED_DOCUMENT_SUFFIXES

BASE_DIR = Path(__file__).parent
DOCUMENTS_DIR = BASE_DIR /"data" / "documents"


class DocumentStorageError(ValueError):
    pass


def save_uploaded_document(
        filename:str |None,
        content: bytes,
) ->str:
    if not filename:
        raise DocumentStorageError(
            "文件名不能为空。"
        )

    clean_filename = Path(filename).name

    if clean_filename != filename:
        raise DocumentStorageError(
            "文件名不能包含路径。"
        )
    suffix = Path(clean_filename).suffix.lower()

    if suffix not in SUPPORTED_DOCUMENT_SUFFIXES:
        raise DocumentStorageError(
            "仅支持 TXT、DOCX、PDF 文件。"
        )
    if not content:
        raise DocumentStorageError(
            "上传文件不能为空。"
        )
    DOCUMENTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )
    destination = DOCUMENTS_DIR / clean_filename

    if destination.exists():
        raise DocumentStorageError(
            "同名文件已经存在，请修文件名后重试。"
        )

    destination.write_bytes(content)

    return clean_filename