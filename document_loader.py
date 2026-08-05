from pathlib import Path

BASE_DIR = Path(__file__).parent
DOCUMENTS_DIR = BASE_DIR/"data"/"documents"



def load_documents()-> list[dict[str,str]]:
    documents = []

    for document_path in DOCUMENTS_DIR.glob("*.txt"):
        content = document_path.read_text(encoding="utf-8").strip()


        if content:
            documents.append(
                {
                    "source":document_path.name,
                    "content" : content,
                }
            )

    return documents