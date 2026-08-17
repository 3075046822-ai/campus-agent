import logging
from typing import Literal, Self

from openai import OpenAI, OpenAIError
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    model_validator,
)

from settings import settings
from tool_registry import TOOL_DEFINITIONS


logger = logging.getLogger(__name__)


class ToolCallServiceError(Exception):
    """工具决策模型调用或返回结果异常。"""


class RequestedToolCall(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )

    call_id: str = Field(
        min_length=1,
    )
    tool_type: Literal["function"]
    name: str = Field(
        min_length=1,
    )
    arguments_json: str = Field(
        min_length=1,
    )


class ToolDecision(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    content: str | None = None
    tool_calls: list[RequestedToolCall] = (
        Field(default_factory=list)
    )

    @model_validator(mode="after")
    def validate_has_output(self) -> Self:
        if (
            self.content is None
            and not self.tool_calls
        ):
            raise ValueError(
                "模型既没有返回文本，"
                "也没有请求调用工具。"
            )

        return self

    @property
    def requires_tool_execution(self) -> bool:
        return bool(self.tool_calls)


def parse_tool_decision(
    message: object,
) -> ToolDecision:
    try:
        content = getattr(
            message,
            "content",
            None,
        )

        if isinstance(content, str):
            content = content.strip() or None

        raw_tool_calls = (
            getattr(
                message,
                "tool_calls",
                None,
            )
            or []
        )

        tool_calls = [
            RequestedToolCall(
                call_id=tool_call.id,
                tool_type=tool_call.type,
                name=tool_call.function.name,
                arguments_json=(
                    tool_call.function.arguments
                ),
            )
            for tool_call in raw_tool_calls
        ]

        return ToolDecision(
            content=content,
            tool_calls=tool_calls,
        )

    except (
        AttributeError,
        TypeError,
        ValidationError,
    ) as exc:
        raise ToolCallServiceError(
            "工具决策模型返回结构不完整。"
        ) from exc


def request_real_tool_decision(
    question: str,
) -> ToolDecision:
    clean_question = question.strip()

    if not clean_question:
        raise ValueError(
            "待判断的问题不能为空。"
        )

    if not settings.llm_api_key:
        raise ToolCallServiceError(
            "未配置 LLM_API_KEY。"
        )

    if not settings.llm_base_url:
        raise ToolCallServiceError(
            "未配置 LLM_BASE_URL。"
        )

    try:
        client = OpenAI(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            timeout=30.0,
            max_retries=2,
        )

        logger.info(
            "正在请求工具决策，model=%s",
            settings.llm_model,
        )

        response = (
            client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "你是校园智能助手的"
                            "工具调度器。"
                            "当用户要求查看自己之前的"
                            "聊天记录时，"
                            "请使用聊天历史工具。"
                            "不要编造工具执行结果。"
                            "如果不需要工具，"
                            "可以直接简短回答。"
                        ),
                    },
                    {
                        "role": "user",
                        "content": clean_question,
                    },
                ],
                tools=TOOL_DEFINITIONS,
                tool_choice="auto",
                temperature=0.0,
            )
        )

    except OpenAIError as exc:
        logger.exception(
            "工具决策模型调用失败"
        )

        raise ToolCallServiceError(
            "工具决策模型暂时不可用。"
        ) from exc

    if not response.choices:
        raise ToolCallServiceError(
            "工具决策模型没有返回候选结果。"
        )

    return parse_tool_decision(
        response.choices[0].message
    )