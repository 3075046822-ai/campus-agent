import json

from structured_output import (
    LLMDecision,
    parse_llm_decision,
)


def generate_mock_decision(question: str) -> str:
    clean_question = question.strip()

    if not clean_question:
        raise ValueError("待分类的问题不能为空。")

    if any(
        keyword in clean_question
        for keyword in (
            "聊天记录",
            "历史记录",
            "刚才问过",
        )
    ):
        payload = {
            "intent": "history_query",
            "needs_clarification": False,
            "clarification_question": None,
        }

    elif clean_question in {
        "帮我查一下",
        "帮我看看",
        "查一下",
    }:
        payload = {
            "intent": "campus_qa",
            "needs_clarification": True,
            "clarification_question": (
                "请说明你想查询哪项校园信息。"
            ),
        }

    elif any(
        keyword in clean_question
        for keyword in (
            "机票",
            "订酒店",
            "网上购物",
        )
    ):
        payload = {
            "intent": "unsupported",
            "needs_clarification": False,
            "clarification_question": None,
        }

    else:
        payload = {
            "intent": "campus_qa",
            "needs_clarification": False,
            "clarification_question": None,
        }

    return json.dumps(
        payload,
        ensure_ascii=False,
    )


def classify_question(question: str) -> LLMDecision:
    raw_output = generate_mock_decision(question)

    return parse_llm_decision(raw_output)