import math


def compare_results(gold_result, model_result, ordered=False):
    if not len(gold_result) == len(model_result):
        return False
    # 如果 ordered 为 True，按照原始顺序比较
    if not ordered:
        gold_result = sorted(gold_result)
        model_result = sorted(model_result)
    for x, y in zip(gold_result, model_result):
        if not compare_rows(x, y):
            return False
    return True


def compare_values(a, b):
    # 如果两个值都是数字，使用 math.isclose()
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    # 否则使用普通的 == 比较
    else:
        return a == b


def compare_rows(row1, row2):
    if not len(row1) == len(row2):
        return False
    for x, y in zip(row1, row2):
        if not compare_values(x, y):
            return False
    return True


if __name__ == "__main__":
    print(compare_results([(1,), (2,)], [(2,), (1,)]))

    print(compare_results([(1,), (2,)], [(2,), (1,)], ordered=True))

    print(compare_results([(0.3,)], [(0.1 + 0.2,)]))

    print(compare_results([("S001",)], [("S001", 28.59)]))

    print(compare_results([(1,), (1,)], [(1,), (2,)]))
