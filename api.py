from fastapi import FastAPI
from settings import settings

from database import init_database
from message_service import get_messages, save_message

from knowledge_service import answer_question, get_all_topics
from schemas import ChatRequest, ChatResponse,MessageResponse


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
    result = answer_question(question)

    if question:
        save_message(
            session_id=request.session_id,
            role = "user",
            content = question,
        )

        save_message(
            session_id=request.session_id,
            role="assistant",
            content=result["answer"],
        )
    return result

@app.get(
    "/history/{session_id}",
    response_model=list[MessageResponse],
)
def get_history(session_id:str):
    return get_messages(session_id)