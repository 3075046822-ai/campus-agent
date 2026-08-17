from pydantic import(
    BaseModel,
    ConfigDict,
    Field,
)
from message_service import get_messages


class GetChatHistoryArgs(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    limit:int = Field(
        default=10,
        ge=1,
        le=50,
    )

GET_CHAT_HISTORY_TOOL = {
        "type":"function",
        "function":{
            "name":"get_chat_history",
            "description":(
                "读取当前会话最近的聊天记录。"
                "当用户询问自己刚才问过什么。"
                "之前聊过什么或要求查看聊天历史时使用。"
            ),
            "parameters":(
                GetChatHistoryArgs.model_json_schema()
            ),
        },
}



def execute_get_chat_history(
        *,
        session_id:str,
        raw_arguments:dict[str,object] | None = None,
)->dict[str,object]:
    if(
        not isinstance(session_id,str)
        or not session_id.strip()
    ):raise ValueError(
        "session_id 不能为空。"
    )
    clean_session_id = session_id.strip()

    arguments_data = (
        {}
        if raw_arguments is None
        else raw_arguments
    )
    arguments = (
        GetChatHistoryArgs.model_validate(
            arguments_data
        )
    )

    messages = get_messages(
        clean_session_id
    )

    recent_messages = messages[
        -arguments.limit:
    ]
    safe_messages = [
        {
            "role":message["role"],
            "content":message["content"],
        }
        for message in recent_messages
    ]

    return {
        "count":len(safe_messages),
        "messages":safe_messages,
    }

