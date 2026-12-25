"""記事の 4.3 節で使う平均の最適性と、左右 3 点ずつの SSE の式を検算する。"""

from sympy import expand, symbols


def squared_error(values, prediction):
    return sum((y - prediction) ** 2 for y in values)


def main():
    values = symbols("y1:7", real=True)
    left, right = values[:3], values[3:]
    L, R = sum(left), sum(right)

    # 1 枚の葉で予測値を平均から t に変えると、誤差はこの平方の分だけ増える。
    t = symbols("t", real=True)
    mean = L / 3
    excess = squared_error(left, t) - squared_error(left, mean)
    assert expand(excess - 3 * (t - mean) ** 2) == 0
    print("平均の最適性を示す平方完成の式が成り立ちます。")

    # 左右の葉でそれぞれ平均を予測値にしたときの SSE を 2 通りに書き直す。
    sse = squared_error(left, L / 3) + squared_error(right, R / 3)
    total_squares = sum(y**2 for y in values)
    assert expand(sse - (total_squares - (L**2 + R**2) / 3)) == 0
    assert expand(sse - (total_squares - ((L + R) ** 2 + (L - R) ** 2) / 6)) == 0
    print("左右 3 点ずつの SSE の恒等式が成り立ちます。")


if __name__ == "__main__":
    main()
