from text_splitter import chunk_documents,split_text


def test_split_text_with_overlap():
    text = "0123456789abcdefghij"


    chunks = split_text(
        text=text,
        chunk_size=10,
        overlap = 2,
    )
    assert chunks == [
        "0123456789",
        "89abcdefgh",
        "ghij",
    ]


def test_chunk_documents_keeps_source():
    documents = [
        {
            "source": "demo.txt",
            "content": "图书馆每天开放。",
        }
    ]
    chunks = chunk_documents(
        documents= documents,
        chunk_size=5,
        overlap=1,
    )

    assert len(chunks) > 0
    assert chunks[0]["source"] == "demo.txt"
    assert chunks[0]["chunk_id"] == "demo.txt#0"