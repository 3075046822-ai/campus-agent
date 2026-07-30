from settings import settings

def generate_answer(question:str,context:str|None=None)->str:
    if settings.llm_mode=="mock":
        return generate_mock_answer(
            question=question,
            context=context,
        )


    raise RuntimeError(
        f"暂不支持模型模式：{settings.llm_mode}"
    )



def generate_mock_answer(
        question:str,
        context:str | None=None,
)->str:
    if context:
        return (
            f"[模拟模型：{settings.llm_model}]"
            f"根据提供的校园资料，{context}"
        )

    return (
        f"[模拟模型：{settings.llm_model}]"
        f"我收到了你的问题：{question}"
    )