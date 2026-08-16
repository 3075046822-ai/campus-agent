import json
from typing import Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    ValidationError,
    model_validator,
)


class StructuredOutputError(Exception):
    """模型结构化输出无法解析或验证。"""


class LLMDecision(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )

    intent:Literal[
        "campus_qa",
        "history_query",
        "unsupported",
    ]
    needs_clarification:bool
    clarification_question:str | None = None

    @model_validator(mode="after")
    def validate_clarification(self) -> Self:
        if (
            self.needs_clarification
            and not self.clarification_question
        ):
            raise ValueError(
                "需要追问时，必须提供追问问题。"
            )

        if (
            not self.needs_clarification
            and self.clarification_question is not None
        ):
            raise ValueError(
                "不需要追问时，追问问题必须为空。"
            )

        return self


def parse_llm_decision(raw_output: str)->LLMDecision:
    if not isinstance(raw_output,str):
        raise StructuredOutputError(
            "模型输出必须是字符串。"
        )
    clean_output = raw_output.strip()

    if not clean_output:
        raise StructuredOutputError(
            "模型输出不能为空。"
        )

    try:
        data = json.loads(clean_output)
    except json.JSONDecodeError as exc:
        raise StructuredOutputError(
            "模型输出不是合法 JSON。"
        )from exc

    try:
        return LLMDecision.model_validate(data)
    except ValidationError as exc:
        raise StructuredOutputError(
            "模型输出结构不符合要求。"
        )from exc
