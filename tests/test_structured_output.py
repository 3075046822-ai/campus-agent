import pytest

from structured_output import (
    StructuredOutputError,
    parse_llm_decision,
)


def test_parse_llm_decision():
    raw_output = """
    {
        "intent": "campus_qa",
        "needs_clarification": false,
        "clarification_question": null
    }
    """

    result = parse_llm_decision(raw_output)

    assert result.intent == "campus_qa"
    assert result.needs_clarification is False
    assert result.clarification_question is None


def test_parse_llm_decision_rejects_invalid_json():
    raw_output = """
    {
        "intent": "campus_qa"
    """

    with pytest.raises(
        StructuredOutputError,
        match="合法 JSON",
    ):
        parse_llm_decision(raw_output)


def test_parse_llm_decision_rejects_missing_field():
    raw_output = """
    {
        "needs_clarification": false,
        "clarification_question": null
    }
    """

    with pytest.raises(
        StructuredOutputError,
        match="结构",
    ):
        parse_llm_decision(raw_output)


def test_parse_llm_decision_rejects_invalid_intent():
    raw_output = """
    {
        "intent": "unknown",
        "needs_clarification": false,
        "clarification_question": null
    }
    """

    with pytest.raises(
        StructuredOutputError,
        match="结构",
    ):
        parse_llm_decision(raw_output)


def test_parse_llm_decision_rejects_extra_field():
    raw_output = """
    {
        "intent": "campus_qa",
        "needs_clarification": false,
        "clarification_question": null,
        "unexpected": "value"
    }
    """

    with pytest.raises(
        StructuredOutputError,
        match="结构",
    ):
        parse_llm_decision(raw_output)


def test_parse_llm_decision_accepts_clarification():
    raw_output = """
    {
        "intent": "campus_qa",
        "needs_clarification": true,
        "clarification_question": "你想查询哪个校区的宿舍？"
    }
    """

    result = parse_llm_decision(raw_output)

    assert result.intent == "campus_qa"
    assert result.needs_clarification is True
    assert (
        result.clarification_question
        == "你想查询哪个校区的宿舍？"
    )


def test_parse_llm_decision_rejects_missing_clarification_question():
    raw_output = """
    {
        "intent": "campus_qa",
        "needs_clarification": true,
        "clarification_question": null
    }
    """

    with pytest.raises(
        StructuredOutputError,
        match="结构",
    ):
        parse_llm_decision(raw_output)


def test_parse_llm_decision_rejects_blank_clarification_question():
    raw_output = """
    {
        "intent": "campus_qa",
        "needs_clarification": true,
        "clarification_question": "   "
    }
    """

    with pytest.raises(
        StructuredOutputError,
        match="结构",
    ):
        parse_llm_decision(raw_output)


def test_parse_llm_decision_rejects_unexpected_clarification_question():
    raw_output = """
    {
        "intent": "campus_qa",
        "needs_clarification": false,
        "clarification_question": "你想查询哪个校区？"
    }
    """

    with pytest.raises(
        StructuredOutputError,
        match="结构",
    ):
        parse_llm_decision(raw_output)