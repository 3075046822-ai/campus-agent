from llm_service import generate_answer
from settings import settings


def test_mock_llm_without_context(monkeypatch):
    monkeypatch.setattr(
        settings,
        "llm_mode",
        "mock",
    )
    monkeypatch.setattr(
        settings,
        "llm_model",
        "mock-campus-model",
    )

    answer = generate_answer(
        question="图书馆几点关门？"
    )

    assert "mock-campus-model" in answer
    assert "图书馆几点关门？" in answer


def test_mock_llm_with_context(monkeypatch):
    monkeypatch.setattr(
        settings,
        "llm_mode",
        "mock",
    )
    monkeypatch.setattr(
        settings,
        "llm_model",
        "mock-campus-model",
    )

    answer = generate_answer(
        question="图书馆几点关门？",
        context="图书馆每天22:00关闭。",
    )

    assert "mock-campus-model" in answer
    assert "图书馆每天22:00关闭。" in answer