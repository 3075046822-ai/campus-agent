from types import SimpleNamespace
import embedding_service


def test_generate_embedding(monkeypatch):
    captured={}
    class FakeEmbeddings:
        def create(self,model:str,input:str):
            captured["model"] = model
            captured["input"] = input

            return SimpleNamespace(
                data=[
                    SimpleNamespace(
                        embedding=[0.1,0.2,0.3]
                    )
                ]
            )

    class FakeClient:
        def __init__(self,**kwargs):
            self.embeddings = FakeEmbeddings()

    monkeypatch.setattr(
        embedding_service,
        "OpenAI",
        FakeClient,
    )

    result = embedding_service.generate_embedding(
        "图书馆几点关门？"
    )

    assert captured["model"] == "text-embedding-v3"
    assert captured["input"] == "图书馆几点关门？"
    assert result == [0.1,0.2,0.3]