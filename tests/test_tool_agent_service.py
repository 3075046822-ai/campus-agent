from types import SimpleNamespace

import pytest

import tool_agent_service
from settings import settings
from tool_agent_service import (
    ToolAgentServiceError,
    build_assistant_tool_message,
    request_real_final_answer,
    run_real_tool_agent,
)
from tool_call_service import (
    RequestedToolCall,
    ToolCallServiceError,
    ToolDecision,
)
from tool_orchestrator import (
    ToolOrchestrationError,
    ToolResultMessage,
)


def make_decision() -> ToolDecision:
    return ToolDecision(
        content=None,
        tool_calls=[
            RequestedToolCall(
                call_id="call-test-1",
                tool_type="function",
                name="get_chat_history",
                arguments_json='{"limit": 2}',
            )
        ],
    )


def make_tool_message(
    call_id: str = "call-test-1",
) -> ToolResultMessage:
    return ToolResultMessage(
        tool_call_id=call_id,
        content=(
            '{"count": 1, "messages": '
            '[{"role": "user", '
            '"content": "你好"}]}'
        ),
    )


def test_build_assistant_tool_message():
    message = build_assistant_tool_message(
        make_decision()
    )

    assert message == {
        "role": "assistant",
        "content": "",
        "tool_calls": [
            {
                "id": "call-test-1",
                "type": "function",
                "function": {
                    "name": "get_chat_history",
                    "arguments": '{"limit": 2}',
                },
            }
        ],
    }


def test_final_answer_uses_protocol_order(
    monkeypatch,
):
    captured = {}

    class FakeCompletions:
        def create(self, **kwargs):
            captured["request"] = kwargs

            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(
                            content=(
                                "  你最近问候了一次。  "
                            )
                        )
                    )
                ]
            )

    class FakeClient:
        def __init__(self, **kwargs):
            captured["client"] = kwargs
            self.chat = SimpleNamespace(
                completions=FakeCompletions()
            )

    monkeypatch.setattr(
        settings,
        "llm_api_key",
        "test-key",
    )
    monkeypatch.setattr(
        settings,
        "llm_base_url",
        "https://example.invalid/v1",
    )
    monkeypatch.setattr(
        settings,
        "llm_model",
        "test-model",
    )
    monkeypatch.setattr(
        tool_agent_service,
        "OpenAI",
        FakeClient,
    )

    answer = request_real_final_answer(
        question="查看最近的聊天记录。",
        decision=make_decision(),
        tool_messages=[
            make_tool_message()
        ],
    )

    assert answer == "你最近问候了一次。"

    request = captured["request"]
    messages = request["messages"]

    assert [
        message["role"]
        for message in messages
    ] == [
        "system",
        "user",
        "assistant",
        "tool",
    ]

    assert (
        messages[2]["tool_calls"][0]["id"]
        == "call-test-1"
    )
    assert (
        messages[3]["tool_call_id"]
        == "call-test-1"
    )
    assert (
        messages[3]["role"]
        == "tool"
    )
    assert "tools" not in request
    assert request["temperature"] == 0.2


def test_final_answer_rejects_mismatched_ids():
    with pytest.raises(
        ValueError,
        match="一一对应",
    ):
        request_real_final_answer(
            question="查看聊天记录。",
            decision=make_decision(),
            tool_messages=[
                make_tool_message(
                    call_id="wrong-call-id"
                )
            ],
        )


def test_agent_returns_direct_answer(
    monkeypatch,
):
    decision = ToolDecision(
        content="你好，有什么可以帮助你？",
        tool_calls=[],
    )

    monkeypatch.setattr(
        tool_agent_service,
        "request_real_tool_decision",
        lambda question: decision,
    )

    def fail_if_called(**kwargs):
        raise AssertionError(
            "不应该执行工具或第二次调用。"
        )

    monkeypatch.setattr(
        tool_agent_service,
        "execute_requested_tools",
        fail_if_called,
    )
    monkeypatch.setattr(
        tool_agent_service,
        "request_real_final_answer",
        fail_if_called,
    )

    answer = run_real_tool_agent(
        question="你好",
        session_id="session-a",
    )

    assert answer == "你好，有什么可以帮助你？"


def test_agent_executes_tool_and_finishes(
    monkeypatch,
):
    captured = {}
    decision = make_decision()
    tool_messages = [
        make_tool_message()
    ]

    def fake_decision(question: str):
        captured["decision_question"] = question
        return decision

    def fake_execute(
        *,
        decision: ToolDecision,
        session_id: str,
    ):
        captured["executed_decision"] = decision
        captured["session_id"] = session_id
        return tool_messages

    def fake_final(
        *,
        question: str,
        decision: ToolDecision,
        tool_messages: list,
    ):
        captured["final_question"] = question
        captured["final_decision"] = decision
        captured["tool_messages"] = (
            tool_messages
        )
        return "你最近发送了一条问候消息。"

    monkeypatch.setattr(
        tool_agent_service,
        "request_real_tool_decision",
        fake_decision,
    )
    monkeypatch.setattr(
        tool_agent_service,
        "execute_requested_tools",
        fake_execute,
    )
    monkeypatch.setattr(
        tool_agent_service,
        "request_real_final_answer",
        fake_final,
    )

    answer = run_real_tool_agent(
        question="  查看聊天记录。  ",
        session_id=" session-a ",
    )

    assert (
        answer
        == "你最近发送了一条问候消息。"
    )
    assert (
        captured["decision_question"]
        == "查看聊天记录。"
    )
    assert (
        captured["session_id"]
        == "session-a"
    )
    assert (
        captured["tool_messages"]
        == tool_messages
    )


def test_agent_wraps_decision_error(
    monkeypatch,
):
    def failing_decision(question: str):
        raise ToolCallServiceError(
            "模拟工具决策失败。"
        )

    monkeypatch.setattr(
        tool_agent_service,
        "request_real_tool_decision",
        failing_decision,
    )

    with pytest.raises(
        ToolAgentServiceError,
        match="工具决策失败",
    ) as exc_info:
        run_real_tool_agent(
            question="查看聊天记录。",
            session_id="session-a",
        )

    assert isinstance(
        exc_info.value.__cause__,
        ToolCallServiceError,
    )


def test_agent_wraps_orchestration_error(
    monkeypatch,
):
    monkeypatch.setattr(
        tool_agent_service,
        "request_real_tool_decision",
        lambda question: make_decision(),
    )

    def failing_execution(**kwargs):
        raise ToolOrchestrationError(
            "模拟工具编排失败。"
        )

    monkeypatch.setattr(
        tool_agent_service,
        "execute_requested_tools",
        failing_execution,
    )

    with pytest.raises(
        ToolAgentServiceError,
        match="工具执行失败",
    ) as exc_info:
        run_real_tool_agent(
            question="查看聊天记录。",
            session_id="session-a",
        )

    assert isinstance(
        exc_info.value.__cause__,
        ToolOrchestrationError,
    )


def test_final_answer_wraps_sdk_error(
    monkeypatch,
):
    class FailingCompletions:
        def create(self, **kwargs):
            raise tool_agent_service.OpenAIError(
                "模拟最终回答失败"
            )

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(
                completions=(
                    FailingCompletions()
                )
            )

    monkeypatch.setattr(
        settings,
        "llm_api_key",
        "test-key",
    )
    monkeypatch.setattr(
        settings,
        "llm_base_url",
        "https://example.invalid/v1",
    )
    monkeypatch.setattr(
        tool_agent_service,
        "OpenAI",
        FakeClient,
    )

    with pytest.raises(
        ToolAgentServiceError,
        match="暂时无法",
    ):
        request_real_final_answer(
            question="查看聊天记录。",
            decision=make_decision(),
            tool_messages=[
                make_tool_message()
            ],
        )