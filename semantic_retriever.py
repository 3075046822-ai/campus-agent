from embedding_service import generate_embedding
from vector_store import query_chunks
from settings import settings


def retrieve_semantic_chunks(
    question: str,
    top_k: int = 3,
    max_distance: float | None = None,
) -> list[dict[str, str | float]]:
    clean_question = question.strip()

    if not clean_question:
        raise ValueError("问题不能为空。")

    if max_distance is None:
        max_distance = settings.max_retrieval_distance

    if max_distance < 0:
        raise ValueError(
            "最大检索距离不能小于 0。"
        )
    query_embedding = generate_embedding(
        clean_question
    )


    chunks = query_chunks(
        query_embedding=query_embedding,
        top_k=top_k,
    )

    return [
        chunk
        for chunk in chunks
        if float(chunk["distance"])<= max_distance
    ]