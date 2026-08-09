from pathlib import Path

from document_parser import(
    SUPPORTED_DOCUMENT_SUFFIXES,
    extract_text,
)

BASE_DIR = Path(__file__).parent
DOCUMENTS_DIR = BASE_DIR/"data"/"documents"



def load_documents()-> list[dict[str,str]]:
    documents = []

    for document_path in sorted(
        DOCUMENTS_DIR.iterdir()
    ):
        if not document_path.is_file():
            continue

        if (
            document_path.suffix.lower()
            not in SUPPORTED_DOCUMENT_SUFFIXES
        ):
            continue

        content = extract_text(document_path)

        if content:
            documents.append(
                {
                    "source": document_path.name,
                    "content":content,
                }
            )

    return documents