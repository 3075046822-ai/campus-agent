import json
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

from tool_call_service import ToolDecision
from tool_registry import (
    ToolExecutionError,
    execute_tool,
)


class ToolOrchestrationError(Exception):
    """工具调用编排过程执行失败。"""


class ToolResultMessage(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )

    role: Literal["tool"] = "tool"
    tool_call_id: str = Field(
        min_length=1,
    )
    content: str = Field(
        min_length=1,
    )


def execute_requested_tools(
    *,
    decision: ToolDecision,
    session_id: str,
) -> list[ToolResultMessage]:
    if not isinstance(
        decision,
        ToolDecision,
    ):
        raise TypeError(
            "decision 必须是 ToolDecision。"
        )

    tool_messages = []

    for tool_call in decision.tool_calls:
        try:
            result = execute_tool(
                tool_name=tool_call.name,
                session_id=session_id,
                arguments_json=(
                    tool_call.arguments_json
                ),
            )
        except ToolExecutionError as exc:
            raise ToolOrchestrationError(
                "模型请求的工具执行失败。"
            ) from exc

        try:
            result_json = json.dumps(
                result,
                ensure_ascii=False,
            )
        except (
            TypeError,
            ValueError,
        ) as exc:
            raise ToolOrchestrationError(
                "工具结果无法序列化为JSON。"
            ) from exc

        tool_messages.append(
            ToolResultMessage(
                tool_call_id=(
                    tool_call.call_id
                ),
                content=result_json,
            )
        )

    return tool_messages