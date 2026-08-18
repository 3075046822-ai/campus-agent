from typing import Literal


ChatRoute = Literal[
    "history_tool",
    "rag",
]


HISTORY_OBJECT_MARKERS = (
    "聊天记录",
    "聊天历史",
    "对话记录",
    "对话历史",
)


HISTORY_CONTEXT_MARKERS = (
    "我的",
    "我们",
    "当前会话",
    "本次会话",
    "刚才",
    "刚刚",
    "之前的",
    "上次的",
    "最近的",
    "最近几条",
    "最近两条",
)


HISTORY_ACTION_MARKERS = (
    "查看",
    "查询",
    "看看",
    "显示",
    "列出",
    "总结",
    "概括",
    "回顾",
    "读取",
    "告诉我",
)


DIRECT_HISTORY_PATTERNS = (
    "我刚才问了什么",
    "我刚刚问了什么",
    "我之前问了什么",
    "我最近问了什么",
    "我问过什么",
    "我上一个问题",
    "上一个问题是什么",
    "你刚才回答了什么",
    "你刚刚回答了什么",
    "你上一条回答",
    "我们刚才聊了什么",
    "我们之前聊了什么",
    "我们最近聊了什么",
)


def route_chat_question(
    question: str,
) -> ChatRoute:
    if not isinstance(question, str):
        raise TypeError(
            "question 必须是字符串。"
        )

    clean_question = question.strip()

    if not clean_question:
        raise ValueError(
            "待路由的问题不能为空。"
        )

    if any(
        pattern in clean_question
        for pattern in DIRECT_HISTORY_PATTERNS
    ):
        return "history_tool"

    has_history_object = any(
        marker in clean_question
        for marker in HISTORY_OBJECT_MARKERS
    )

    has_history_context = any(
        marker in clean_question
        for marker in HISTORY_CONTEXT_MARKERS
    )

    has_history_action = any(
        marker in clean_question
        for marker in HISTORY_ACTION_MARKERS
    )

    if (
        has_history_object
        and (
            has_history_context
            or has_history_action
        )
    ):
        return "history_tool"

    return "rag"