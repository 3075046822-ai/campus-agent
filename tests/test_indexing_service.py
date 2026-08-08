import indexing_service

def test_index_knowledge_base(monkeypatch):
    chunks = [
        {
            "chunk_id": "demo.txt#0",
            "source": "demo.txt",
            "content": "图书馆每天开放。",
        },
        {
            "chunk_id": "demo.txt#1",
            "source": "demo.txt",
            "content": "宿舍晚上十点关门。",
        },
    ]

    captured = {}
    monkeypatch.setattr(
        indexing_service,
        "build_knowledge_chunks",
        lambda: chunks,
    )

    monkeypatch.setattr(
        indexing_service,
        "generate_embedding",
        lambda text:[float(len(text)),0.0],
    )

    def fake_upsert_chunks(
            chunks:list[dict[str,str]],
            embeddings:list[list[float]],
    )->int:
        captured["chunks"] = chunks
        captured["embeddings"]= embeddings
        return len(chunks)


    monkeypatch.setattr(
        indexing_service,
        "upsert_chunks",
        fake_upsert_chunks,
    )
    count = indexing_service.index_knowledge_base()
    assert captured["chunks"] == chunks
    assert captured["embeddings"] == [
        [8.0,0.0],
        [9.0,0.0],
    ]