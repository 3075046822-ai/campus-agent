import pytest
from pydantic import ValidationError

import tool_service
from tool_service import (
    GET_CHAT_HISTORY_TOOL,
    execute_get_chat_history,
)


def make_message(index: int) -> dict:
    return {
        "id": index,
        "session_id": "session-a",
        "role": (
            "user"
            if index % 2 == 1
            else "assistant"
        ),
        "content": f"消息{index}",
        "created_at": None,
    }


def test_tool_schema_only_exposes_limit():
    function_schema = (
        GET_CHAT_HISTORY_TOOL["function"]
    )
    parameters = function_schema["parameters"]

    assert (
        function_schema["name"]
        == "get_chat_history"
    )
    assert set(
        parameters["properties"]
    ) == {"limit"}
    assert (
        parameters["additionalProperties"]
        is False
    )


def test_execute_uses_default_limit(
    monkeypatch,
):
    captured = {}

    def fake_get_messages(
        session_id: str,
        limit: int | None = None,
    ) -> list[dict]:
        captured["session_id"] = session_id
        captured["limit"] = limit

        # 假装数据库已经只返回最近10条。
        return [
            make_message(index)
            for index in range(3, 13)
        ]

    monkeypatch.setattr(
        tool_service,
        "get_messages",
        fake_get_messages,
    )

    result = execute_get_chat_history(
        session_id=" session-a ",
    )

    assert captured == {
        "session_id": "session-a",
        "limit": 10,
    }
    assert result["count"] == 10
    assert (
        result["messages"][0]["content"]
        == "消息3"
    )
    assert (
        result["messages"][-1]["content"]
        == "消息12"
    )


def test_execute_returns_recent_messages_in_order(
    monkeypatch,
):
    captured = {}

    def fake_get_messages(
        session_id: str,
        limit: int | None = None,
    ) -> list[dict]:
        captured["session_id"] = session_id
        captured["limit"] = limit

        # 数据库层已经完成最近2条的查询和排序。
        return [
            make_message(4),
            make_message(5),
        ]

    monkeypatch.setattr(
        tool_service,
        "get_messages",
        fake_get_messages,
    )

    result = execute_get_chat_history(
        session_id="session-a",
        raw_arguments={"limit": 2},
    )

    assert captured == {
        "session_id": "session-a",
        "limit": 2,
    }

    assert result == {
        "count": 2,
        "messages": [
            {
                "role": "assistant",
                "content": "消息4",
            },
            {
                "role": "user",
                "content": "消息5",
            },
        ],
    }


@pytest.mark.parametrize(
    "invalid_arguments",
    [
        {"limit": 0},
        {"limit": 51},
        {"limit": "2"},
    ],
)
def test_execute_rejects_invalid_limit(
    invalid_arguments,
):
    with pytest.raises(ValidationError):
        execute_get_chat_history(
            session_id="session-a",
            raw_arguments=invalid_arguments,
        )


def test_execute_rejects_model_session_id():
    with pytest.raises(ValidationError):
        execute_get_chat_history(
            session_id="session-a",
            raw_arguments={
                "limit": 2,
                "session_id": "session-b",
            },
        )


def test_execute_rejects_blank_session_id():
    with pytest.raises(
        ValueError,
        match="session_id",
    ):
        execute_get_chat_history(
            session_id="   ",
            raw_arguments={"limit": 2},
        )