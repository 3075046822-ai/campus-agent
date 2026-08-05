from document_loader import load_documents


def test_load_documents():
    documents = load_documents()


    assert len(documents)>0
    assert documents[0]["source"] == "campus_service_guide.txt"
    assert "图书馆" in documents[0]["content"]