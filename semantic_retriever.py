from embedding_service import generate_embedding
from vector_store import query_chunks


def retrieve_semantic_chunks(
    question: str,
    top_k: int = 3,
) -> list[dict[str, str | float]]:
    clean_question = question.strip()

    if not clean_question:
        raise ValueError("问题不能为空。")

    question_embedding = generate_embedding(
        clean_question
    )

    return query_chunks(
        query_embedding=question_embedding,
        top_k=top_k,
    )