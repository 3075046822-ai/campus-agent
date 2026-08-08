import pytest

import semantic_retriever


def test_retrieve_semantic_chunks(monkeypatch):
    captured = {}

    monkeypatch.setattr(
        semantic_retriever,
        "generate_embedding",
        lambda text: [0.1, 0.2, 0.3],
    )

    def fake_query_chunks(
        query_embedding: list[float],
        top_k: int,
    ) -> list[dict[str, str | float]]:
        captured["query_embedding"] = query_embedding
        captured["top_k"] = top_k

        return [
            {
                "chunk_id": "demo.txt#0",
                "content": "宿舍晚上十点关门。",
                "source": "demo.txt",
                "distance": 0.12,
            }
        ]

    monkeypatch.setattr(
        semantic_retriever,
        "query_chunks",
        fake_query_chunks,
    )

    results = semantic_retriever.retrieve_semantic_chunks(
        question="晚上什么时候不能回宿舍？",
        top_k=2,
    )

    assert captured["query_embedding"] == [0.1, 0.2, 0.3]
    assert captured["top_k"] == 2
    assert results[0]["source"] == "demo.txt"


def test_retrieve_semantic_chunks_rejects_blank_question():
    with pytest.raises(ValueError):
        semantic_retriever.retrieve_semantic_chunks("   ")