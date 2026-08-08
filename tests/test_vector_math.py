import pytest

from vector_math import cosine_similarity


def test_cosine_similarity_for_same_direction():
    result = cosine_similarity(
        [1.0, 0.0],
        [2.0, 0.0],
    )

    assert result == pytest.approx(1.0)


def test_cosine_similarity_for_orthogonal_vectors():
    result = cosine_similarity(
        [1.0, 0.0],
        [0.0, 1.0],
    )

    assert result == pytest.approx(0.0)


def test_cosine_similarity_rejects_different_lengths():
    with pytest.raises(ValueError):
        cosine_similarity(
            [1.0, 0.0],
            [1.0],
        )