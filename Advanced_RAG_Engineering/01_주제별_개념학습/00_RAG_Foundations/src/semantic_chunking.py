"""문장 순서를 유지하면서 현재 청크의 평균 벡터로 다음 문장을 판단한다."""

from math import hypot, isfinite

from .local_rag import dense_cosine


def segment_by_centroid(
    ids: list[str], vectors: dict[str, list[float]], threshold: float
) -> list[list[str]]:
    """다음 문장과 현재 청크의 중심 벡터를 비교해 청크별 문장 ID를 반환한다.

    Args:
        ids: 원문 순서대로 나열한 문장 ID. 섹션 경계를 지키려면 섹션별로 호출한다.
        vectors: 같은 모델로 만든 문장별 벡터. 원본 벡터는 변경하지 않는다.
        threshold: -1부터 1까지의 코사인 유사도 기준값. 같으면 같은 청크에 넣는다.

    Returns:
        입력 순서를 유지한 문장 ID 묶음. 입력 문장이 없으면 빈 리스트를 반환한다.

    Raises:
        KeyError: 문장 ID에 해당하는 벡터가 없는 경우.
        ValueError: 기준값이 범위를 벗어나거나 벡터의 차원이 다른 경우.
            비교할 벡터의 길이가 0이거나 유한하지 않은 경우에도 발생한다.
    """
    if not -1 <= threshold <= 1:
        raise ValueError("유사도 기준값은 -1 이상 1 이하여야 합니다.")

    groups: list[list[str]] = []
    vector_sum: list[float] = []
    sentence_count = 0

    for current_id in ids:
        current_vector = vectors[current_id]
        if sentence_count == 0:
            # 첫 문장은 비교할 대상이 없어 dense_cosine의 검사를 거치지 않는다.
            length = hypot(*current_vector)
            if not isfinite(length) or length == 0:
                raise ValueError("첫 문장의 벡터 길이는 유한한 양수여야 합니다.")
            start_new_chunk = True
        else:
            # 후보 문장을 미리 더하면 중심이 후보 쪽으로 이동해 유사도가 달라진다.
            centroid = [total / sentence_count for total in vector_sum]
            similarity = dense_cosine(centroid, current_vector)
            start_new_chunk = similarity < threshold

        if start_new_chunk:
            groups.append([current_id])
            # 이후 누적합을 수정해도 원본 문장 벡터는 그대로 남도록 복사한다.
            vector_sum = current_vector.copy()
            sentence_count = 1
        else:
            groups[-1].append(current_id)
            for index, value in enumerate(current_vector):
                vector_sum[index] += value
            sentence_count += 1

    return groups
