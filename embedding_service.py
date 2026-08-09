from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from settings import settings


class EmbeddingServiceError(Exception):
    """文本向量调用失败。"""


def generate_embedding(text:str)->list[float]:
    clean_text = text.strip()

    if not clean_text:
        raise ValueError("待向量化的文本不能为空。")


    if not settings.llm_api_key:
        raise EmbeddingServiceError("未配置 LLM_API_KEY。")

    if not settings.llm_base_url:
        raise EmbeddingServiceError("未配置 LLM_BASE_URL。")

    client = OpenAI(
        api_key=settings.llm_api_key,
        base_url = settings.llm_base_url,
        timeout=30.0,
        max_retries=2,
    )

    try:
        response = client.embeddings.create(
            model=settings.embedding_model,
            input=clean_text,
        )

    except AuthenticationError as exc:
        raise EmbeddingServiceError(
            "向量模型鉴权失败,请检查 API Key。"
        )from exc
    except RateLimitError as exc:
        raise EmbeddingServiceError(
            "向量模型请求过于频繁,请稍后再试。"
        )from exc
    except(APITimeoutError,APIConnectionError) as exc:
        raise EmbeddingServiceError(
            "无法连接向量服务器。"
        )from exc
    except APIStatusError as exc:
        raise EmbeddingServiceError(
            f"向量模型服务返回异常:{exc.status_code}"
        )from exc
    if not response.data:
        raise EmbeddingServiceError(
            "向量模型未返回任何向量。"
        )

    return response.data[0].embedding
