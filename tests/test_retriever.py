from retriever import retrieve_chunks


def test_retrieve_chunks_returns_library_content():
    results = retrieve_chunks(
        question="图书馆几点关门？",
        top_k=1,
    )

    assert len(results) == 1
    assert "图书馆" in results[0]["content"]

def test_retrieve_chunks_returns_empty_when_no_match():
    results = retrieve_chunks(
        question="火星基地在哪里？",
    )


    assert results == []


