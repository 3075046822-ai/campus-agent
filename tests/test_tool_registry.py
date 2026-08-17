import pytest

import tool_registry
from tool_registry import (
    TOOL_DEFINITIONS,
    TOOL_EXECUTORS,
    ToolExecutionError,
    execute_tool,
)


def test_tool_definitions_expose_registered_tool():
    function_definition = (
        TOOL_DEFINITIONS[0]["function"]
    )
    tool_name = function_definition["name"]

    assert (
        tool_name
        == "get_chat_history"
    )
    assert tool_name in TOOL_EXECUTORS


def test_execute_tool_dispatches_known_tool(
    monkeypatch,
):
    captured = {}

    def fake_executor(
        *,
        session_id: str,
        raw_arguments: dict[str, object],
    ) -> dict[str, object]:
        captured["session_id"] = session_id
        captured["raw_arguments"] = (
            raw_arguments
        )

        return {
            "count": 1,
            "messages": [
                {
                    "role": "user",
                    "content": "宿舍几点关门？",
                }
            ],
        }

    monkeypatch.setitem(
        tool_registry.TOOL_EXECUTORS,
        "get_chat_history",
        fake_executor,
    )

    result = execute_tool(
        tool_name="get_chat_history",
        session_id="session-a",
        arguments_json='{"limit": 1}',
    )

    assert (
        captured["session_id"]
        == "session-a"
    )
    assert captured["raw_arguments"] == {
        "limit": 1,
    }
    assert result["count"] == 1


def test_execute_tool_rejects_unknown_tool():
    with pytest.raises(
        ToolExecutionError,
        match="未注册",
    ):
        execute_tool(
            tool_name="delete_all_messages",
            session_id="session-a",
            arguments_json="{}",
        )


def test_execute_tool_rejects_invalid_json():
    with pytest.raises(
        ToolExecutionError,
        match="合法JSON",
    ):
        execute_tool(
            tool_name="get_chat_history",
            session_id="session-a",
            arguments_json='{"limit": 2',
        )


def test_execute_tool_rejects_json_array():
    with pytest.raises(
        ToolExecutionError,
        match="JSON对象",
    ):
        execute_tool(
            tool_name="get_chat_history",
            session_id="session-a",
            arguments_json='[{"limit": 2}]',
        )


def test_execute_tool_wraps_validation_error():
    with pytest.raises(
        ToolExecutionError,
        match="未通过验证",
    ):
        execute_tool(
            tool_name="get_chat_history",
            session_id="session-a",
            arguments_json='{"limit": 0}',
        )


def test_execute_tool_rejects_model_session_id():
    with pytest.raises(
        ToolExecutionError,
        match="未通过验证",
    ):
        execute_tool(
            tool_name="get_chat_history",
            session_id="session-a",
            arguments_json=(
                '{"limit": 2, '
                '"session_id": "session-b"}'
            ),
        )


def test_execute_tool_rejects_blank_session_id():
    with pytest.raises(
        ToolExecutionError,
        match="会话标识",
    ):
        execute_tool(
            tool_name="get_chat_history",
            session_id="   ",
            arguments_json="{}",
        )