import vector_store


def test_upsert_chunks_sends_data_to_collection(monkeypatch):
    captured = {}

    class FakeCollection:
        def upsert(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr(
        vector_store,
        "get_collection",
        lambda: FakeCollection(),
    )

    chunks = [
        {
            "chunk_id": "demo.txt#0",
            "source": "demo.txt",
            "content": "图书馆每天开放。",
        }
    ]

    count = vector_store.upsert_chunks(
        chunks=chunks,
        embeddings=[[0.1, 0.2, 0.3]],
    )

    assert count == 1
    assert captured["ids"] == ["demo.txt#0"]
    assert captured["documents"] == ["图书馆每天开放。"]
    assert captured["metadatas"] == [{"source": "demo.txt"}]


def test_query_chunks_formats_chroma_result(monkeypatch):
    class FakeCollection:
        def query(self, **kwargs):
            return {
                "ids": [["demo.txt#0"]],
                "documents": [["图书馆每天开放。"]],
                "metadatas": [[{"source": "demo.txt"}]],
                "distances": [[0.12]],
            }

    monkeypatch.setattr(
        vector_store,
        "get_collection",
        lambda: FakeCollection(),
    )

    chunks = vector_store.query_chunks(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=1,
    )

    assert chunks == [
        {
            "chunk_id": "demo.txt#0",
            "content": "图书馆每天开放。",
            "source": "demo.txt",
            "distance": 0.12,
        }
    ]

def test_clear_collection_deletes_existing_chunks(
        monkeypatch,
):
    captured = {}

    class FakeCollection:
        def get(self):
            return{
                "ids":[
                    "demo.txt#0",
                    "demo.txt#1",
                ]
            }
        def delete(self,*,ids):
            captured["ids"]=ids

    monkeypatch.setattr(
        vector_store,
        "get_collection",
        lambda: FakeCollection(),
    )

    deleted_count = vector_store.clear_collection()

    assert captured["ids"] == [
        "demo.txt#0",
        "demo.txt#1",
    ]
    assert deleted_count == 2


def test_clear_collection_returns_zero_when_empty(
        monkeypatch,
):
    class FakeCollection:
        def get(self):
            return{
                "ids":[]
            }
        def delete(self,*,ids):
            raise AssertionError(
                "空集合不应该调用 delete。"
            )

    monkeypatch.setattr(
        vector_store,
        "get_collection",
        lambda:FakeCollection(),
    )

    deleted_count = vector_store.clear_collection()

    assert deleted_count == 0