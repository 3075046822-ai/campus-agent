import chromadb
from settings import settings




def get_collection():
    client = chromadb.PersistentClient(
        path=settings.chroma_path,
    )

    return client.get_or_create_collection(
        name = settings.chroma_collection_name,
        embedding_function=None,
    )



def clear_collection()->int:
    collection = get_collection()
    existing_records = collection.get()
    existing_ids = existing_records["ids"]

    if not existing_ids:
        return 0

    collection.delete(
        ids=existing_ids,
    )
    return len(existing_ids)



def upsert_chunks(
        chunks:list[dict[str,str]],
        embeddings:list[list[float]],
)->int:
    if len(chunks) != len(embeddings):
        raise ValueError("chunks 数量必须与 embeddings 数量相同。")

    if not chunks:
        return 0

    collection = get_collection()

    collection.upsert(
        ids=[
            chunk["chunk_id"]
            for chunk in chunks
        ],
        documents=[
            chunk["content"]
            for chunk in chunks
        ],
        metadatas=[
            {
                "source": chunk["source"],
            }
            for chunk in chunks
        ],
        embeddings = embeddings,
    )
    return len(chunks)


def query_chunks(
        query_embedding:list[float],
        top_k:int = 3,
)->list[dict[str,str | float]]:
    if not query_embedding:
        raise ValueError("查询向量不能为空。")


    if top_k <= 0:
        raise ValueError("top_k 必须大于 0。")

    collection = get_collection()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )
    chunks = []

    for chunk_id,content,metadata,distance in zip(
        results["ids"][0],
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks.append(
            {
                "chunk_id": chunk_id,
                "content": content,
                "source": metadata["source"],
                "distance": distance,
            }
        )
    return chunks
