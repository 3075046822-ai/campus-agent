from llm_service import generate_answer

def test_mock_llm_without_context():
    answer = generate_answer(
        question="图书馆几点关门？"
    )

    assert "mock-campus-model" in answer
    assert "图书馆几点关门？" in answer

def test_mock_llm_with_context():
    answer = generate_answer(
        question = "图书馆几点关门？",
        context = "图书馆每天22:00关闭。",
    )
    assert "mock-campus-model" in answer
    assert "图书馆每天22:00关闭。" in answer

