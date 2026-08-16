import json
from types import SimpleNamespace

import pytest

import intent_service
from intent_service import (
    IntentServiceError,
    classify_question,
)
from settings import settings
from structured_output import LLMDecision


@pytest.fixture(autouse=True)
def use_mock_mode(monkeypatch):
    monkeypatch.setattr(
        settings,
        "llm_mode",
        "mock",
    )



def test_classify_campus_question():
    result = classify_question(
        "宿舍几点关门？"
    )

    assert isinstance(result, LLMDecision)
    assert result.intent == "campus_qa"
    assert result.needs_clarification is False
    assert result.clarification_question is None


def test_classify_history_question():
    result = classify_question(
        "查询我的聊天记录。"
    )

    assert result.intent == "history_query"
    assert result.needs_clarification is False
    assert result.clarification_question is None


def test_classify_ambiguous_question():
    result = classify_question(
        "帮我查一下"
    )

    assert result.intent == "campus_qa"
    assert result.needs_clarification is True
    assert (
        result.clarification_question
        == "请说明你想查询哪项校园信息。"
    )


def test_classify_unsupported_question():
    result = classify_question(
        "帮我订一张明天的机票。"
    )

    assert result.intent == "unsupported"
    assert result.needs_clarification is False
    assert result.clarification_question is None


def test_classify_blank_question():
    with pytest.raises(
        ValueError,
        match="不能为空",
    ):
        classify_question("   ")



def test_classify_question_uses_real_mode(
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "llm_mode",
        "real",
    )

    def fake_generate_real_decision(
        question: str,
    ) -> str:
        assert question == "查询聊天记录。"

        return """
        {
            "intent": "history_query",
            "needs_clarification": false,
            "clarification_question": null
        }
        """

    monkeypatch.setattr(
        intent_service,
        "generate_real_decision",
        fake_generate_real_decision,
    )

    result = classify_question(
        "查询聊天记录。"
    )

    assert result.intent == "history_query"
    assert result.needs_clarification is False


def test_classify_question_rejects_invalid_real_output(
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "llm_mode",
        "real",
    )
    monkeypatch.setattr(
        intent_service,
        "generate_real_decision",
        lambda question: "这不是JSON",
    )

    with pytest.raises(
        IntentServiceError,
        match="格式",
    ):
        classify_question("宿舍几点关门？")


def test_generate_real_decision_calls_client(
    monkeypatch,
):
    captured = {}

    expected_output = """
    {
        "intent": "campus_qa",
        "needs_clarification": false,
        "clarification_question": null
    }
    """

    class FakeCompletions:
        def create(self, **kwargs):
            captured["request"] = kwargs

            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(
                            content=expected_output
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
        intent_service,
        "OpenAI",
        FakeClient,
    )

    raw_output = (
        intent_service.generate_real_decision(
            "宿舍几点关门？"
        )
    )
    payload = json.loads(raw_output)

    assert payload["intent"] == "campus_qa"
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
        captured["request"]["temperature"]
        == 0.0
    )
    assert (
        "JSON Schema"
        in captured["request"]["messages"][0]["content"]
    )
    assert (
        captured["request"]["messages"][1]["content"]
        == "宿舍几点关门？"
    )


def test_generate_real_decision_requires_api_key(
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "llm_api_key",
        "",
    )

    with pytest.raises(
        IntentServiceError,
        match="LLM_API_KEY",
    ):
        intent_service.generate_real_decision(
            "宿舍几点关门？"
        )


def test_generate_real_decision_wraps_sdk_error(
    monkeypatch,
):
    class FailingCompletions:
        def create(self, **kwargs):
            raise intent_service.OpenAIError(
                "模拟模型服务失败"
            )

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(
                completions=FailingCompletions()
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
        intent_service,
        "OpenAI",
        FakeClient,
    )

    with pytest.raises(
        IntentServiceError,
        match="暂时不可用",
    ):
        intent_service.generate_real_decision(
            "宿舍几点关门？"
        )


def test_classify_question_rejects_unknown_mode(
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "llm_mode",
        "unknown",
    )

    with pytest.raises(
        RuntimeError,
        match="暂不支持模型模式",
    ):
        classify_question("宿舍几点关门？")