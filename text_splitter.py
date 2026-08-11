def _validate_chunk_options(
    chunk_size: int,
    overlap: int,
) -> None:
    if chunk_size <= 0:
        raise ValueError("chunk_size 必须大于 0。")

    if overlap < 0:
        raise ValueError("overlap 不能小于 0。")

    if overlap >= chunk_size:
        raise ValueError(
            "overlap 必须小于 chunk_size。"
        )


def split_text(
    text: str,
    chunk_size: int = 200,
    overlap: int = 20,
) -> list[str]:
    clean_text = text.strip()

    if not clean_text:
        return []

    _validate_chunk_options(
        chunk_size=chunk_size,
        overlap=overlap,
    )

    chunks = []
    start = 0
    step = chunk_size - overlap

    while start < len(clean_text):
        end = start + chunk_size

        chunks.append(
            clean_text[start:end]
        )

        start += step

    return chunks


def split_text_by_paragraphs(
    text: str,
    chunk_size: int = 200,
    overlap: int = 20,
) -> list[str]:
    clean_text = text.strip()

    if not clean_text:
        return []

    _validate_chunk_options(
        chunk_size=chunk_size,
        overlap=overlap,
    )

    paragraphs = [
        paragraph.strip()
        for paragraph in clean_text.split("\n\n")
        if paragraph.strip()
    ]

    if len(paragraphs) <= 1:
        return split_text(
            text=clean_text,
            chunk_size=chunk_size,
            overlap=overlap,
        )

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:
        if len(paragraph) > chunk_size:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            chunks.extend(
                split_text(
                    text=paragraph,
                    chunk_size=chunk_size,
                    overlap=overlap,
                )
            )
            continue

        if not current_chunk:
            current_chunk = paragraph
            continue

        candidate = (
            f"{current_chunk}\n\n{paragraph}"
        )

        if len(candidate) <= chunk_size:
            current_chunk = candidate
        else:
            chunks.append(current_chunk)
            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def chunk_documents(
    documents: list[dict[str, str]],
    chunk_size: int = 200,
    overlap: int = 20,
) -> list[dict[str, str]]:
    chunks = []

    for document in documents:
        text_chunks = split_text_by_paragraphs(
            text=document["content"],
            chunk_size=chunk_size,
            overlap=overlap,
        )

        for index, content in enumerate(text_chunks):
            chunks.append(
                {
                    "chunk_id": (
                        f"{document['source']}#{index}"
                    ),
                    "source": document["source"],
                    "content": content,
                }
            )

    return chunks