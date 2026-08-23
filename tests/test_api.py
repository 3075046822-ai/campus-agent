from uuid import uuid4
from fastapi.testclient import TestClient
import api
from settings import settings
import pytest
from llm_service import LLMServiceError




client = TestClient(api.app)

@pytest.fixture(autouse=True)
def mock_llm_for_api_tests(monkeypatch):
    def fake_generate_answer(
            question:str,
            context:str |None = None,
    )-> str:
        if context:
            if "宿舍晚上十点关门。" in context:
                return "宿舍晚上十点关门。"

            return context

        return "暂时没有找到相关信息。"



    def fake_retrieve_semantic_chunks(
            question:str,
            top_k:int = 3,
    )->list[dict[str,str | float]]:
        if "宿舍" in question:
            return [
                {
                    "chunk_id": "campus_service_guide.txt#1",
                    "content": "宿舍晚上十点关门。",
                    "source": "campus_service_guide.txt",
                    "distance": 0.1,
                }
            ]
        return []
    monkeypatch.setattr(
        api,
        "generate_answer",
        fake_generate_answer,
    )

    monkeypatch.setattr(
        api,
        "retrieve_semantic_chunks",
        fake_retrieve_semantic_chunks,
    )


    def unexpected_tool_agent(
        *,
        question: str,
        session_id: str,
    ) -> str:
        raise AssertionError(
            "普通校园问题不应该"
            "调用历史 Tool Agent。"
        )

    monkeypatch.setattr(
        api,
        "run_real_tool_agent",
        unexpected_tool_agent,
    )


def test_home():
    response = client.get("/")
    data = response.json()

    assert response.status_code ==200
    assert response.json()["message"]=="校园智能助手后端运行成功"
    assert data["version"] == settings.app_version



def test_get_topics():
    response = client.get("/topics")
    data = response.json()

    assert response.status_code==200
    assert "topics" in data
    assert "图书馆" in data["topics"]
    assert "宿舍" in data["topics"]


def test_chat_with_known_question():
    response = client.post(
        "/chat",
        json={"question":"宿舍几点关门？"},
    )
    data = response.json()

    assert response.status_code == 200
    assert data["matched_keyword"]=="宿舍"
    assert data["answer"] == "宿舍晚上十点关门。"
    assert data["sources"] == ["campus_service_guide.txt"]

def test_chat_with_unknown_question():
    response = client.post(
        "/chat",
        json = {"question":"今天天气怎么样？"},
    )
    data = response.json()

    assert response.status_code ==200
    assert data["matched_keyword"] is None
    assert data["answer"] =="暂时没有找到相关信息。"
    assert data["sources"] == []

def test_chat_without_question():
    response = client.post(
        "/chat",
        json={"name":"宿舍几点关门？"},
    )

    assert response.status_code ==422


def test_chat_saves_history():
    session_id = f"test-{uuid4()}"

    chat_response = client.post(
        "/chat",
        json={
            "question":"宿舍几点关门？",
            "session_id":session_id,
        },
    )

    assert chat_response.status_code ==200

    history_response = client.get(
        f"/history/{session_id}"
    )
    messages = history_response.json()

    assert history_response.status_code ==200
    assert len(messages) == 2
    assert messages[0]["role"]=="user"
    assert messages[0]["content"]=="宿舍几点关门？"
    assert messages[1]["role"] =="assistant"
    assert messages[1]["content"]=="宿舍晚上十点关门。"


def test_chat_when_llm_fails(monkeypatch):
    def failing_generate_answer(
            question: str,
            context: str | None = None,
    )->str:
         raise LLMServiceError(
            "模型服务暂时不可用。"
        )

    monkeypatch.setattr(
        api,
        "generate_answer",
        failing_generate_answer,
    )
    response = client.post(
        "/chat",
        json={
            "question":"图书馆几点关门？",
            "session_id":"llm-error-test",
        },
    )
    assert response.status_code ==503
    assert response.json()== {
        "detail":"模型服务暂时不可用。"
    }


def test_upload_document(
        monkeypatch,
):
    captured = {}

    def fake_save_uploaded_document(
            filename: str | None,
            content: bytes,
    )->str:
        captured["filename"]= filename
        captured["content"]= content

        return "guide.txt"

    monkeypatch.setattr(
        api,
        "save_uploaded_document",
        fake_save_uploaded_document,
    )
    response = client.post(
        "/documents",
        files={
            "file":(
                "guide.txt",
                "图书馆每天开放。".encode("utf-8"),
                "text/plain",
            )
        },
    )

    data = response.json()

    assert response.status_code == 201
    assert data =={
        "filename":"guide.txt",
        "message": "文件上传成功，请重新建库后再查询。",
        "reindex_required": True,
    }
    assert captured["filename"]=="guide.txt"
    assert captured["content"] == (
        "图书馆每天开放。".encode("utf-8")
    )


def test_upload_document_return_400_when_save_fails(
        monkeypatch,
):
    def fake_save_uploaded_document(
            filename:str | None,
            content: bytes,
    )->str:
        raise api.DocumentStorageError(
            "仅支持 TXT、DOCX、PDF 文件。"
        )


    monkeypatch.setattr(
        api,
        "save_uploaded_document",
        fake_save_uploaded_document,
    )

    response = client.post(
        "/documents",
        files={
            "file":(
                "score.xlsx",
                b"demo",
                "application/vnd.ms-excel",
            )
        },
    )
    assert response.status_code == 400
    assert response.json()["detail"] == (
        "仅支持 TXT、DOCX、PDF 文件。"
    )

def test_upload_document_requires_file():
    response = client.post("/documents")

    assert response.status_code == 422



def test_chat_does_not_call_llm_without_context(
    monkeypatch,
):
    monkeypatch.setattr(
        api,
        "retrieve_semantic_chunks",
        lambda question, top_k: [],
    )

    def should_not_call_llm(
        question: str,
        context: str | None = None,
    ) -> str:
        raise AssertionError(
            "没有资料时不应该调用大模型。"
        )

    monkeypatch.setattr(
        api,
        "generate_answer",
        should_not_call_llm,
    )

    response = client.post(
        "/chat",
        json={
            "question": "校园游泳池什么时候开放？"
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data["answer"] == (
        "暂时没有找到相关信息。"
    )
    assert data["matched_keyword"] is None
    assert data["sources"] == []



def test_chat_returns_retrieval_references(
        monkeypatch,
):
    monkeypatch.setattr(
        api,
        "retrieve_semantic_chunks",
        lambda question, top_k: [
            {
                "chunk_id": "test.txt#0",
                "content": "体育馆每天晚上九点关闭。",
                "source": "test.txt",
                "distance": 0.3632,
            }
        ],
    )

    response = client.post(
        "/chat",
        json={
            "question":"体育馆最晚什么时候关门？"
        },
    )
    data = response.json()

    assert response.status_code == 200
    assert data["sources"] == [
        "test.txt"
    ]
    assert data["references"] == [
        {
            "source": "test.txt",
            "chunk_id": "test.txt#0",
            "distance": 0.3632,
        }
    ]


def test_ui_page():
    response = client.get("/ui/")
    assert response.status_code == 200
    assert "校园知识库助手" in response.text


def test_chat_routes_history_to_tool_agent(
    monkeypatch,
):
    events = []

    monkeypatch.setattr(
        settings,
        "llm_mode",
        "real",
    )

    def fake_tool_agent(
        *,
        question: str,
        session_id: str,
    ) -> str:
        events.append(
            (
                "tool_agent",
                question,
                session_id,
            )
        )

        return (
            "你最近询问了宿舍关门时间。"
        )

    def fake_save_exchange(
        *,
        session_id: str,
        user_content: str,
        assistant_content: str,
    ) -> None:
        events.append(
            (
                "save_exchange",
                session_id,
                user_content,
                assistant_content,
            )
        )

    def fail_if_rag_called(
        *args,
        **kwargs,
    ):
        raise AssertionError(
            "历史问题不应该调用RAG。"
        )

    monkeypatch.setattr(
        api,
        "run_real_tool_agent",
        fake_tool_agent,
    )
    monkeypatch.setattr(
        api,
        "save_exchange",
        fake_save_exchange,
    )
    monkeypatch.setattr(
        api,
        "answer_question",
        fail_if_rag_called,
    )
    monkeypatch.setattr(
        api,
        "retrieve_semantic_chunks",
        fail_if_rag_called,
    )
    monkeypatch.setattr(
        api,
        "generate_answer",
        fail_if_rag_called,
    )

    response = client.post(
        "/chat",
        json={
            "question": (
                "请概括我最近两条聊天记录。"
            ),
            "session_id": "session-history",
        },
    )

    data = response.json()

    assert response.status_code == 200
    assert data == {
        "answer": (
            "你最近询问了宿舍关门时间。"
        ),
        "matched_keyword": None,
        "sources": [],
        "references": [],
    }

    assert events == [
        (
            "tool_agent",
            "请概括我最近两条聊天记录。",
            "session-history",
        ),
        (
            "save_exchange",
            "session-history",
            "请概括我最近两条聊天记录。",
            "你最近询问了宿舍关门时间。",
        ),
    ]


def test_chat_history_tool_failure_returns_503(
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "llm_mode",
        "real",
    )

    def failing_tool_agent(
        *,
        question: str,
        session_id: str,
    ) -> str:
        raise api.ToolAgentServiceError(
            "历史工具暂时不可用。"
        )

    def fail_if_called(
        *args,
        **kwargs,
    ):
        raise AssertionError(
            "工具失败后不应该继续处理。"
        )

    monkeypatch.setattr(
        api,
        "run_real_tool_agent",
        failing_tool_agent,
    )
    monkeypatch.setattr(
        api,
        "save_exchange",
        fail_if_called,
    )
    monkeypatch.setattr(
        api,
        "answer_question",
        fail_if_called,
    )
    monkeypatch.setattr(
        api,
        "retrieve_semantic_chunks",
        fail_if_called,
    )
    monkeypatch.setattr(
        api,
        "generate_answer",
        fail_if_called,
    )

    response = client.post(
        "/chat",
        json={
            "question": "查看我的聊天记录。",
            "session_id": "session-history",
        },
    )

    assert response.status_code == 503
    assert response.json() == {
        "detail": "历史工具暂时不可用。"
    }

def test_chat_history_requires_real_mode(
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "llm_mode",
        "mock",
    )

    def fail_if_called(
        *args,
        **kwargs,
    ):
        raise AssertionError(
            "mock模式不应该调用真实工具Agent。"
        )

    monkeypatch.setattr(
        api,
        "run_real_tool_agent",
        fail_if_called,
    )
    monkeypatch.setattr(
        api,
        "save_exchange",
        fail_if_called,
    )

    response = client.post(
        "/chat",
        json={
            "question": "查看我的聊天记录。",
            "session_id": "session-history",
        },
    )

    assert response.status_code == 503
    assert response.json() == {
        "detail": (
            "聊天历史工具问答"
            "暂时只支持 real 模式。"
        )
    }
def test_chat_rejects_blank_session_id(
    monkeypatch,
):
    def fail_if_called(
        *args,
        **kwargs,
    ):
        raise AssertionError(
            "无效会话不应该继续处理。"
        )

    monkeypatch.setattr(
        api,
        "save_exchange",
        fail_if_called,
    )

    response = client.post(
        "/chat",
        json={
            "question": "宿舍几点关门？",
            "session_id": "   ",
        },
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "session_id 不能为空。"
    }


def test_chat_saves_exchange_once(
    monkeypatch,
):
    exchange_calls = []
    legacy_calls = []

    def fake_save_exchange(
        *,
        session_id: str,
        user_content: str,
        assistant_content: str,
    ) -> None:
        exchange_calls.append(
            {
                "session_id": session_id,
                "user_content": user_content,
                "assistant_content": (
                    assistant_content
                ),
            }
        )

    def fake_save_message(
        **kwargs,
    ) -> None:
        legacy_calls.append(kwargs)

    monkeypatch.setattr(
        api,
        "save_exchange",
        fake_save_exchange,
    )

    monkeypatch.setattr(
        api,
        "save_message",
        fake_save_message,
        raising=False,
    )

    response = client.post(
        "/chat",
        json={
            "question": "宿舍几点关门？",
            "session_id": "session-exchange",
        },
    )

    assert response.status_code == 200

    assert exchange_calls == [
        {
            "session_id": "session-exchange",
            "user_content": (
                "宿舍几点关门？"
            ),
            "assistant_content": (
                "宿舍晚上十点关门。"
            ),
        }
    ]

    assert legacy_calls == []
