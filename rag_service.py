from document_loader import load_documents
from text_splitter import chunk_documents


def build_knowledge_chunks()->list[dict[str,str]]:
    documents = load_documents()

    chunks = chunk_documents(
        documents=documents,
        chunk_size=100,
        overlap=20,
    )

    return chunks