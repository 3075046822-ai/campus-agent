import json
import logging

from openai import OpenAI, OpenAIError

from settings import settings
from structured_output import (
    LLMDecision,
    StructuredOutputError,
    parse_llm_decision,
)


logger = logging.getLogger(__name__)


class IntentServiceError(Exception):
    """意图分类服务执行失败。"""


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


def generate_real_decision(question: str) -> str:
    clean_question = question.strip()

    if not clean_question:
        raise ValueError("待分类的问题不能为空。")

    if not settings.llm_api_key:
        raise IntentServiceError(
            "未配置 LLM_API_KEY。"
        )

    if not settings.llm_base_url:
        raise IntentServiceError(
            "未配置 LLM_BASE_URL。"
        )

    schema_json = json.dumps(
        LLMDecision.model_json_schema(),
        ensure_ascii=False,
    )

    system_prompt = (
        "你是校园助手的意图分类器。"
        "你的任务只是判断用户意图，不要回答用户问题。"
        "你必须只返回一个JSON对象，"
        "不能返回Markdown代码块、解释或其他文字。"
        "intent字段的含义如下："
        "campus_qa表示校园知识或校园服务问题；"
        "history_query表示查询当前用户的聊天历史；"
        "unsupported表示超出校园助手能力范围。"
        "如果用户表达过于模糊，"
        "将needs_clarification设为true，"
        "并提供clarification_question；"
        "否则needs_clarification必须为false，"
        "clarification_question必须为null。"
        f"返回结果必须满足以下JSON Schema：{schema_json}"
    )

    try:
        client = OpenAI(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            timeout=30.0,
            max_retries=2,
        )

        logger.info(
            "正在调用意图分类模型，model=%s",
            settings.llm_model,
        )

        response = client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": clean_question,
                },
            ],
            temperature=0.0,
        )

    except OpenAIError as exc:
        logger.exception("意图分类模型调用失败")

        raise IntentServiceError(
            "意图分类模型暂时不可用。"
        ) from exc

    if not response.choices:
        raise IntentServiceError(
            "意图分类模型没有返回候选结果。"
        )

    raw_output = response.choices[0].message.content

    if not raw_output:
        raise IntentServiceError(
            "意图分类模型返回了空结果。"
        )

    return raw_output


def classify_question(question: str) -> LLMDecision:
    clean_question = question.strip()

    if not clean_question:
        raise ValueError("待分类的问题不能为空。")

    if settings.llm_mode == "mock":
        raw_output = generate_mock_decision(
            clean_question
        )

    elif settings.llm_mode == "real":
        raw_output = generate_real_decision(
            clean_question
        )

    else:
        raise RuntimeError(
            f"暂不支持模型模式：{settings.llm_mode}"
        )

    try:
        return parse_llm_decision(raw_output)
    except StructuredOutputError as exc:
        logger.exception(
            "意图分类结果格式不符合要求"
        )

        raise IntentServiceError(
            "意图分类结果格式不符合要求。"
        ) from exc