import pytest

from chat_router import route_chat_question


@pytest.mark.parametrize(
    "question",
    [
        "查看我的聊天记录。",
        "请概括我最近两条聊天记录。",
        "我刚才问了什么？",
        "你上一条回答是什么？",
        "我们之前聊了什么？",
        "显示当前会话的对话记录。",
    ],
)
def test_explicit_history_question_uses_tool(
    question,
):
    assert (
        route_chat_question(question)
        == "history_tool"
    )


@pytest.mark.parametrize(
    "question",
    [
        "宿舍几点关门？",
        "学校的发展历史是什么？",
        "聊天记录功能是怎么实现的？",
        "学校是否有聊天记录保存政策？",
        "今天天气怎么样？",
    ],
)
def test_other_question_uses_rag(
    question,
):
    assert (
        route_chat_question(question)
        == "rag"
    )


def test_blank_question_rejected():
    with pytest.raises(
        ValueError,
        match="不能为空",
    ):
        route_chat_question("   ")


def test_non_string_question_rejected():
    with pytest.raises(
        TypeError,
        match="字符串",
    ):
        route_chat_question(None)