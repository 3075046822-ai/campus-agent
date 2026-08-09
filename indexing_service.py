from embedding_service import generate_embedding
from rag_service import build_knowledge_chunks
from vector_store import upsert_chunks,clear_collection

def index_knowledge_base()->int:
    chunks = build_knowledge_chunks()

    embeddings = []

    for chunk in chunks:
        embedding = generate_embedding(
            chunk["content"]
        )

        embeddings.append(embedding)

    return upsert_chunks(
        chunks = chunks,
        embeddings=embeddings
    )

def rebuild_knowledge_base()->dict[str,int]:
    deleted_count = clear_collection()

    indexed_count = index_knowledge_base()

    return {
        "deleted_count": deleted_count,
        "indexed_count": indexed_count,
    }