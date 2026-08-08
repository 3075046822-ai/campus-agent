from fastapi import FastAPI,HTTPException
from settings import settings

from database import init_database
from message_service import get_messages, save_message

from knowledge_service import answer_question, get_all_topics
from schemas import ChatRequest, ChatResponse,MessageResponse

from llm_service import generate_answer,LLMServiceError
from semantic_retriever import retrieve_semantic_chunks

app = FastAPI(
    title=settings.app_name,
    description="校园知识库 Agent 的后端服务",
    version=settings.app_version,
)

init_database()

@app.get("/")
def home():
    return {
        "message": "校园智能助手后端运行成功",
        "version": settings.app_version,
    }


@app.get("/topics")
def get_topics():
    return {
        "topics": get_all_topics(),
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    question = request.question.strip()


    if not question:
        return{
            "answer":"请回答问题。",
            "matched_keyword" : None,
            "sources":[],
        }

    knowledge_result = answer_question(question)

    matched_keyword = knowledge_result["matched_keyword"]

    retrieved_chunks= retrieve_semantic_chunks(
        question=question,
        top_k=2,
    )

    sources = []

    for chunk in retrieved_chunks:
        source = chunk["source"]

        if source not in sources:
            sources.append(source)

    context = None

    if retrieved_chunks:
        context = "\n\n".join(
            chunk["content"]
            for chunk in retrieved_chunks
        )
    elif matched_keyword:
        context = knowledge_result["answer"]

    if  matched_keyword:
        context = knowledge_result["answer"]

    try:
        model_answer = generate_answer(
            question = question,
            context = context,
        )
    except LLMServiceError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )from exc


    save_message(
            session_id = request.session_id,
            role="user",
            content = question,
        )

    save_message(
            session_id = request.session_id,
            role="assistant",
            content= model_answer,
        )

    return{
            "answer": model_answer,
            "matched_keyword": matched_keyword,
            "sources":sources,
        }



   
@app.get(
    "/history/{session_id}",
    response_model=list[MessageResponse],
)
def get_history(session_id:str):
    return get_messages(session_id)