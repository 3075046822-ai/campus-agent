from openai import OpenAI

from settings import settings

import logging 
from openai import(
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from settings import settings

logger = logging.getLogger(__name__)
class LLMServiceError(Exception):
    """模型服务调用失败。"""


def generate_answer(
    question: str,
    context: str | None = None,
) -> str:
    if settings.llm_mode == "mock":
        return generate_mock_answer(
            question=question,
            context=context,
        )

    if settings.llm_mode == "real":
        return generate_real_answer(
            question=question,
            context=context,
        )

    raise RuntimeError(
        f"暂不支持模型模式：{settings.llm_mode}"
    )


def generate_mock_answer(
    question: str,
    context: str | None = None,
) -> str:
    if context:
        return (
            f"[模拟模型：{settings.llm_model}] "
            f"根据提供的校园资料，{context}"
        )

    return (
        f"[模拟模型：{settings.llm_model}] "
        f"我收到了你的问题：{question}"
    )


def generate_real_answer(
    question: str,
    context: str | None = None,
) -> str:
    if not settings.llm_api_key:
        raise RuntimeError("没有配置LLM_API_KEY")

    if not settings.llm_base_url:
        raise RuntimeError("没有配置LLM_BASE_URL")

    client = OpenAI(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        timeout=30.0,
        max_retries=2,
    )

    system_prompt = (
        "你是一个校园智能助手。"
        "请使用简洁、准确的中文回答用户问题。"
        "不知道的信息不要编造。"
    )

    user_content = question

    if context:
        user_content = (
            f"参考资料：\n{context}\n\n"
            f"用户问题：\n{question}"
    )

    try:
        logger.info(
            "正在调用模型,model=%s",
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
                    "content": user_content,
                },
            ],
            temperature=0.2,
        )
    except AuthenticationError as exc:
        logger.exception("模型服务认证失败")

        raise LLMServiceError(
            "模型服务认证失败,请检查API Key。"
        ) from exc

    except RateLimitError as exc:
        logger.exception("模型服务请求过于频繁或额度不足")
        raise LLMServiceError(
            "模型服务请求过于频繁或额度不足,请稍后重试。"
        )from exc

    except APITimeoutError as exc:
        logger.exception("模型服务请求超时")

        raise LLMServiceError(
            "模型服务响应超时,请稍后重试。"
        ) from exc

    except APIConnectionError as exc:
        logger.exception("无法连接模型服务")

        raise LLMServiceError(
            "暂时无法连接模型服务,请检查网络。"
        )from exc

    except APIStatusError as exc:
        logger.exception(
            "模型服务返回异常状态码:%s",
            exc.status_code,
        )

        raise LLMServiceError(
            "模型服务暂时不可用,请稍后重试。"
        )from exc

    answer = response.choices[0].message.content

    if not answer:
        raise LLMServiceError("模型返回了空答案")

    return answer

    

    
    