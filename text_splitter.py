def split_text(
        text:str,
        chunk_size:int = 200,
        overlap:int = 40,
)->list[str]:
    if chunk_size<= 0:
        raise ValueError("chunk_size 必须大于 0。")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap 必须大于等于 0,且小于 chunk_size。")

    chunks = []
    start = 0

    while start < len(text):
        end = start +chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >=len(text):
            break

        start = end - overlap

    return chunks

def chunk_documents(
        documents: list[dict[str,str]],
        chunk_size: int =200,
        overlap: int = 40,
)-> list[dict[str,str]]:
    chunks = []

    for document in documents:
        text_chunks = split_text(
            text = document["content"],
            chunk_size = chunk_size,
            overlap=overlap,
        )

        for index,content in enumerate(text_chunks):
            chunks.append(
                {
                    "chunk_id": f'{document["source"]}#{index}',
                    "source": document["source"],
                    "content": content,
                }
            )
    return chunks
