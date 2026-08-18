import json

import pytest

import tool_orchestrator
from tool_call_service import (
    RequestedToolCall,
    ToolDecision,
)
from tool_orchestrator import (
    ToolOrchestrationError,
    execute_requested_tools,
)
from tool_registry import ToolExecutionError


def make_tool_call(
    *,
    call_id: str = "call-test-1",
    arguments_json: str = '{"limit": 2}',
) -> RequestedToolCall:
    return RequestedToolCall(
        call_id=call_id,
        tool_type="function",
        name="get_chat_history",
        arguments_json=arguments_json,
    )


def make_tool_decision(
    *tool_calls: RequestedToolCall,
) -> ToolDecision:
    return ToolDecision(
        content=None,
        tool_calls=list(tool_calls),
    )


def test_execute_requested_tool(
    monkeypatch,
):
    captured = {}

    def fake_execute_tool(
        *,
        tool_name: str,
        session_id: str,
        arguments_json: str,
    ) -> dict[str, object]:
        captured["tool_name"] = tool_name
        captured["session_id"] = session_id
        captured["arguments_json"] = (
            arguments_json
        )

        return {
            "count": 1,
            "messages": [
                {
                    "role": "user",
                    "content": "你好",
                }
            ],
        }

    monkeypatch.setattr(
        tool_orchestrator,
        "execute_tool",
        fake_execute_tool,
    )

    decision = make_tool_decision(
        make_tool_call()
    )

    messages = execute_requested_tools(
        decision=decision,
        session_id="session-a",
    )

    assert captured == {
        "tool_name": "get_chat_history",
        "session_id": "session-a",
        "arguments_json": '{"limit": 2}',
    }

    assert len(messages) == 1

    message = messages[0]

    assert message.role == "tool"
    assert (
        message.tool_call_id
        == "call-test-1"
    )

    result = json.loads(
        message.content
    )

    assert result["count"] == 1
    assert (
        result["messages"][0]["content"]
        == "你好"
    )
    assert "你好" in message.content


def test_multiple_tool_calls_keep_order(
    monkeypatch,
):
    captured_call_ids = []

    def fake_execute_tool(
        *,
        tool_name: str,
        session_id: str,
        arguments_json: str,
    ) -> dict[str, object]:
        captured_call_ids.append(
            arguments_json
        )

        return {
            "arguments": arguments_json,
        }

    monkeypatch.setattr(
        tool_orchestrator,
        "execute_tool",
        fake_execute_tool,
    )

    decision = make_tool_decision(
        make_tool_call(
            call_id="call-1",
            arguments_json='{"limit": 1}',
        ),
        make_tool_call(
            call_id="call-2",
            arguments_json='{"limit": 2}',
        ),
    )

    messages = execute_requested_tools(
        decision=decision,
        session_id="session-a",
    )

    assert captured_call_ids == [
        '{"limit": 1}',
        '{"limit": 2}',
    ]
    assert [
        message.tool_call_id
        for message in messages
    ] == [
        "call-1",
        "call-2",
    ]


def test_direct_answer_executes_no_tool(
    monkeypatch,
):
    def fail_if_called(**kwargs):
        raise AssertionError(
            "不应该执行工具。"
        )

    monkeypatch.setattr(
        tool_orchestrator,
        "execute_tool",
        fail_if_called,
    )

    decision = ToolDecision(
        content="你好，有什么可以帮助你？",
        tool_calls=[],
    )

    messages = execute_requested_tools(
        decision=decision,
        session_id="session-a",
    )

    assert messages == []


def test_tool_execution_error_is_wrapped(
    monkeypatch,
):
    def failing_execute_tool(**kwargs):
        raise ToolExecutionError(
            "模拟工具执行失败。"
        )

    monkeypatch.setattr(
        tool_orchestrator,
        "execute_tool",
        failing_execute_tool,
    )

    decision = make_tool_decision(
        make_tool_call()
    )

    with pytest.raises(
        ToolOrchestrationError,
        match="工具执行失败",
    ) as exc_info:
        execute_requested_tools(
            decision=decision,
            session_id="session-a",
        )

    assert isinstance(
        exc_info.value.__cause__,
        ToolExecutionError,
    )


def test_non_serializable_result_rejected(
    monkeypatch,
):
    def fake_execute_tool(**kwargs):
        return {
            "unsupported": object(),
        }

    monkeypatch.setattr(
        tool_orchestrator,
        "execute_tool",
        fake_execute_tool,
    )

    decision = make_tool_decision(
        make_tool_call()
    )

    with pytest.raises(
        ToolOrchestrationError,
        match="序列化",
    ):
        execute_requested_tools(
            decision=decision,
            session_id="session-a",
        )


def test_blank_session_id_rejected():
    decision = make_tool_decision(
        make_tool_call()
    )

    with pytest.raises(
        ToolOrchestrationError,
        match="工具执行失败",
    ) as exc_info:
        execute_requested_tools(
            decision=decision,
            session_id="   ",
        )

    assert isinstance(
        exc_info.value.__cause__,
        ToolExecutionError,
    )