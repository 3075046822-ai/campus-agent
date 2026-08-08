from embedding_service import generate_embedding
from rag_service import build_knowledge_chunks
from vector_store import upsert_chunks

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