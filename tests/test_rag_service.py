from rag_service import build_knowledge_chunks


def test_build_knowledge_chunks():
    chunks = build_knowledge_chunks()

    assert len(chunks) > 0
    assert chunks[0]["source"] == "campus_service_guide.txt"

    all_content = "".join(
        chunk["content"]
        for chunk in chunks
    )

    assert "图书馆" in all_content
