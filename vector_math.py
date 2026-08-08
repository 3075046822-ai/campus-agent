from math import sqrt


def cosine_similarity(
        left_vector: list[float],
        right_vector: list[float],
)-> float:
    if len(left_vector) != len(right_vector):
        raise ValueError("两个向量长度必须相等。")

    if not left_vector:
        raise ValueError("向量不能为空。")


    dot_product = sum(
        left * right
        for left,right in zip(left_vector,right_vector)
    )
    left_norm = sqrt(
        sum(value ** 2 for value in left_vector)
    )

    right_norm = sqrt(
        sum(value ** 2 for value in right_vector)
    )

    if left_norm == 0 or right_norm == 0:
        raise ValueError("向量不能全部为 0。")

    return dot_product / (left_norm * right_norm)