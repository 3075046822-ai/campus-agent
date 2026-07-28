from fastapi import FastAPI

from knowledge_service import answer_question, get_all_topics
from schemas import ChatRequest, ChatResponse


app = FastAPI(
    title="校园智能助手 API",
    description="校园知识库 Agent 的后端服务",
    version="0.1.0",
)


@app.get("/")
def home():
    return {
        "message": "校园智能助手后端运行成功",
        "version": "0.1.0",
    }


@app.get("/topics")
def get_topics():
    return {
        "topics": get_all_topics(),
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = answer_question(request.question)
    return result