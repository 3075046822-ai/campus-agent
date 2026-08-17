from types import SimpleNamespace

import pytest

import tool_call_service
from settings import settings
from tool_call_service import (
    ToolCallServiceError,
    parse_tool_decision,
    request_real_tool_decision,
)


def make_tool_call_message():
    return SimpleNamespace(
        content="",
        tool_calls=[
            SimpleNamespace(
                id="call-test-1",
                type="function",
                function=SimpleNamespace(
                    name="get_chat_history",
                    arguments='{"limit": 2}',
                ),
            )
        ],
    )


def test_parse_tool_call_decision():
    result = parse_tool_decision(
        make_tool_call_message()
    )

    assert result.content is None
    assert (
        result.requires_tool_execution
        is True
    )
    assert len(result.tool_calls) == 1

    tool_call = result.tool_calls[0]

    assert (
        tool_call.call_id
        == "call-test-1"
    )
    assert (
        tool_call.tool_type
        == "function"
    )
    assert (
        tool_call.name
        == "get_chat_history"
    )
    assert (
        tool_call.arguments_json
        == '{"limit": 2}'
    )


def test_parse_direct_answer():
    message = SimpleNamespace(
        content="  你好，有什么可以帮助你？  ",
        tool_calls=None,
    )

    result = parse_tool_decision(
        message
    )

    assert (
        result.content
        == "你好，有什么可以帮助你？"
    )
    assert result.tool_calls == []
    assert (
        result.requires_tool_execution
        is False
    )


def test_parse_empty_message_rejected():
    message = SimpleNamespace(
        content="",
        tool_calls=None,
    )

    with pytest.raises(
        ToolCallServiceError,
        match="结构不完整",
    ):
        parse_tool_decision(message)


def test_request_real_tool_decision_calls_sdk(
    monkeypatch,
):
    captured = {}

    class FakeCompletions:
        def create(self, **kwargs):
            captured["request"] = kwargs

            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=(
                            make_tool_call_message()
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
        tool_call_service,
        "OpenAI",
        FakeClient,
    )

    result = request_real_tool_decision(
        "  查看最近2条聊天记录。  "
    )

    assert (
        result.requires_tool_execution
        is True
    )
    assert (
        captured["client"]["api_key"]
        == "test-key"
    )
    assert (
        captured["client"]["base_url"]
        == "https://example.invalid/v1"
    )
    assert (
        captured["request"]["model"]
        == "test-model"
    )
    assert (
        captured["request"]["tool_choice"]
        == "auto"
    )
    assert (
        captured["request"]["temperature"]
        == 0.0
    )
    assert (
        captured["request"]["tools"]
        == tool_call_service.TOOL_DEFINITIONS
    )
    assert (
        captured["request"]["messages"][1][
            "content"
        ]
        == "查看最近2条聊天记录。"
    )


def test_request_rejects_blank_question():
    with pytest.raises(
        ValueError,
        match="不能为空",
    ):
        request_real_tool_decision("   ")


def test_request_requires_api_key(
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "llm_api_key",
        "",
    )

    with pytest.raises(
        ToolCallServiceError,
        match="LLM_API_KEY",
    ):
        request_real_tool_decision(
            "查看聊天记录。"
        )


def test_request_wraps_sdk_error(
    monkeypatch,
):
    class FailingCompletions:
        def create(self, **kwargs):
            raise tool_call_service.OpenAIError(
                "模拟模型服务失败"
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
        tool_call_service,
        "OpenAI",
        FakeClient,
    )

    with pytest.raises(
        ToolCallServiceError,
        match="暂时不可用",
    ):
        request_real_tool_decision(
            "查看聊天记录。"
        )


def test_request_rejects_empty_choices(
    monkeypatch,
):
    class EmptyCompletions:
        def create(self, **kwargs):
            return SimpleNamespace(
                choices=[]
            )

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(
                completions=(
                    EmptyCompletions()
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
        tool_call_service,
        "OpenAI",
        FakeClient,
    )

    with pytest.raises(
        ToolCallServiceError,
        match="候选结果",
    ):
        request_real_tool_decision(
            "查看聊天记录。"
        )