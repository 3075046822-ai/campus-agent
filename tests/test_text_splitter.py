from text_splitter import (
    chunk_documents,
    split_text,
    split_text_by_paragraphs,
)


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


def test_split_text_by_paragraphs_keeps_topics_separate():
    text = (
        "图书馆每天八点开放。"
        "\n\n"
        "食堂每天六点半开放。"
    )

    chunks = split_text_by_paragraphs(
        text=text,
        chunk_size=15,
        overlap=2,
    )

    assert chunks == [
        "图书馆每天八点开放。",
        "食堂每天六点半开放。",
    ]


def test_split_text_by_paragraphs_splits_long_paragraph():
    text = "0123456789abcdefghij"

    chunks = split_text_by_paragraphs(
        text=text,
        chunk_size=10,
        overlap=2,
    )

    assert chunks == [
        "0123456789",
        "89abcdefgh",
        "ghij",
    ]