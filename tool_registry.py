import json

from pydantic import ValidationError

from tool_service import(
    GET_CHAT_HISTORY_TOOL,
    execute_get_chat_history,
)


class ToolExecutionError(Exception):
    """模型请求的工具无法被安全执行。"""




TOOL_DEFINITIONS = [
    GET_CHAT_HISTORY_TOOL,
]

TOOL_EXECUTORS = {
    "get_chat_history":execute_get_chat_history
}




def execute_tool(
        *,
        tool_name:str,
        session_id:str,
        arguments_json:str,
)->dict[str,object]:
    if(
        not isinstance(tool_name,str)
        or not tool_name
    ):
        raise ToolExecutionError(
            "工具名称不能为空。"
        )

    executor = TOOL_EXECUTORS.get(tool_name)
    if executor is None:
        raise ToolExecutionError(
            "模型请求了未注册的工具。"
        )
    if(
        not isinstance(session_id,str)
        or not session_id.strip()
    ):
        raise ToolExecutionError(
            "当前会话标识无效。"
        )

    if (
        not isinstance(arguments_json, str)
        or not arguments_json.strip()
    ):
        raise ToolExecutionError(
            "工具参数必须是非空JSON字符串。"
        )


    try:
        raw_arguments = json.loads(arguments_json)

    except json.JSONDecodeError as exc:
        raise ToolExecutionError(
            "工具参数不是合法JSON。"
        )from exc
    if not isinstance(
        raw_arguments,
        dict,
    ):
        raise ToolExecutionError(
            "工具参数必须时JSON对象。"
        )
    try:
        return executor(
            session_id=session_id,
            raw_arguments=raw_arguments,
        )
    except ValidationError as exc:
        raise ToolExecutionError(
            "工具参数未通过验证。"
        )from exc