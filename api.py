from fastapi import (
    File,
    FastAPI,
    HTTPException,
    UploadFile,
    )

from pathlib import Path
from fastapi.staticfiles import StaticFiles

from settings import settings

from database import init_database
from message_service import get_messages, save_message

from knowledge_service import answer_question, get_all_topics
from schemas import ChatRequest, ChatResponse,MessageResponse,DocumentUploadResponse

from llm_service import generate_answer,LLMServiceError
from semantic_retriever import retrieve_semantic_chunks
from document_storage import(
    DocumentStorageError,
    save_uploaded_document,
)


from chat_router import route_chat_question
from tool_agent_service import (
    ToolAgentServiceError,
    run_real_tool_agent,
)





app = FastAPI(
    title=settings.app_name,
    description="校园知识库 Agent 的后端服务",
    version=settings.app_version,
)

BASE_DIR = Path(__file__).parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/ui",
    StaticFiles(
        directory=FRONTEND_DIR,
        html=True,
    ),
    name = "ui",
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


@app.post(
        "/documents",
        response_model = DocumentUploadResponse,
        status_code=201,
)
async def upload_document(
    file:UploadFile = File(...),
)-> DocumentUploadResponse:
    try:
        content = await file.read()
        saved_filename = save_uploaded_document(
            filename=file.filename,
            content=content,
        )
    except DocumentStorageError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )from exc
    finally:
        await file.close()

    return DocumentUploadResponse(
        filename=saved_filename,
        message="文件上传成功，请重新建库后再查询。",
        reindex_required=True,
    )






@app.post(
    "/chat",
    response_model=ChatResponse,
)
def chat(request: ChatRequest):
    question = request.question.strip()

    if not question:
        return {
            "answer": "请回答问题。",
            "matched_keyword": None,
            "sources": [],
            "references": [],
        }

    session_id = request.session_id.strip()

    if not session_id:
        raise HTTPException(
            status_code=400,
            detail="session_id 不能为空。",
        )

    route = route_chat_question(
        question
    )

    if route == "history_tool":
        if settings.llm_mode != "real":
            raise HTTPException(
                status_code=503,
                detail=(
                    "聊天历史工具问答"
                    "暂时只支持 real 模式。"
                ),
            )

        try:
            model_answer = (
                run_real_tool_agent(
                    question=question,
                    session_id=session_id,
                )
            )
        except ToolAgentServiceError as exc:
            raise HTTPException(
                status_code=503,
                detail=str(exc),
            ) from exc

        matched_keyword = None
        sources = []
        references = []

    else:
        knowledge_result = answer_question(
            question
        )

        matched_keyword = (
            knowledge_result[
                "matched_keyword"
            ]
        )

        retrieved_chunks = (
            retrieve_semantic_chunks(
                question=question,
                top_k=2,
            )
        )

        sources = []

        for chunk in retrieved_chunks:
            source = chunk["source"]

            if source not in sources:
                sources.append(source)

        references = [
            {
                "source": str(
                    chunk["source"]
                ),
                "chunk_id": str(
                    chunk["chunk_id"]
                ),
                "distance": float(
                    chunk["distance"]
                ),
            }
            for chunk in retrieved_chunks
        ]

        if retrieved_chunks:
            context = "\n\n".join(
                chunk["content"]
                for chunk in retrieved_chunks
            )

        elif matched_keyword:
            context = (
                knowledge_result["answer"]
            )

        else:
            context = None

        if context is None:
            model_answer = (
                knowledge_result["answer"]
            )

        else:
            try:
                model_answer = generate_answer(
                    question=question,
                    context=context,
                )
            except LLMServiceError as exc:
                raise HTTPException(
                    status_code=503,
                    detail=str(exc),
                ) from exc

    save_message(
        session_id=session_id,
        role="user",
        content=question,
    )

    save_message(
        session_id=session_id,
        role="assistant",
        content=model_answer,
    )

    return {
        "answer": model_answer,
        "matched_keyword": (
            matched_keyword
        ),
        "sources": sources,
        "references": references,
    }






@app.get(
    "/history/{session_id}",
    response_model=list[MessageResponse],
)
def get_history(session_id:str):
    return get_messages(session_id)