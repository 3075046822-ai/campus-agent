import pytest

from intent_service import classify_question
from structured_output import LLMDecision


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