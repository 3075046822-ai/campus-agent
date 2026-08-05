from rag_service import build_knowledge_chunks


def to_bigrams(text:str)->set[str]:
    cleaned_text = "".join(
        character
        for character in text.lower()
        if character.isalnum()
    )
    if len(cleaned_text) < 2:
        return {cleaned_text} if cleaned_text else set()

    return{
        cleaned_text[index:index+2]
        for index in range(len(cleaned_text)-1)
    }


def calculate_score(question:str,content:str)->int:
    question_terms = to_bigrams(question)
    content_terms = to_bigrams(content)

    return len(question_terms & content_terms)



def retrieve_chunks(
        question:str,
        top_k:int = 3,
)->list[dict[str,str]]:
    if top_k<=0:
        raise ValueError("top_k 必须大于 0。") 

    ranked_chunks = []

    for chunk in build_knowledge_chunks():
        score = calculate_score(
            question=question,
            content=chunk["content"]
        )

        if score > 0:
            ranked_chunks.append(
                (score,chunk)
            )


    ranked_chunks.sort(
        key=lambda item:item[0],
        reverse=True,
    )

    return [
        chunk
        for _, chunk in ranked_chunks[:top_k]
    ]


    
