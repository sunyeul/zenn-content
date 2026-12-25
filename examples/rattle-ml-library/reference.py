"""記事の設計を検算する Python 参照実装。対象は非負整数の有限列。"""

from fractions import Fraction


def _check(xs):
    if not xs or any(type(x) is not int or x < 0 for x in xs):
        raise ValueError("空でない非負整数列が必要です")


def lower_median(xs):
    _check(xs)
    return sorted(xs)[(len(xs) - 1) // 2]


def mean(xs):
    """合計と個数から、丸めずに平均を返す。"""
    _check(xs)
    return Fraction(sum(xs), len(xs))


def argmin(values):
    """最小値が最初に現れる位置を返す。"""
    return min(range(len(values)), key=values.__getitem__)


def distance(x, center):
    # center = S/N。約分しても値は同じで、分母は必ず正。
    if type(x) is not int or x < 0 or not isinstance(center, (int, Fraction)):
        raise ValueError("非負整数の点と有理数の中心が必要です")
    n, s = center.denominator, center.numerator
    return Fraction(abs(n * x - s), n)


def nearest_center(x, centers):
    # Fraction 同士の大小比較は多倍長整数の交差積を使う。
    return argmin([distance(x, center) for center in centers])


def class_centers(groups):
    """各組の長さは異なってよい。クラス番号は渡された順に 0, 1, …。"""
    if not groups:
        raise ValueError("少なくとも一つの組が必要です")
    return tuple(map(mean, groups))


def classify(x, groups):
    return nearest_center(x, class_centers(groups))


def update_centers(xs, labels, k):
    """クラスタ番号は 0 以上 k 未満。空クラスタの処理は対象外。"""
    if type(k) is not int or not 1 <= k <= len(xs):
        raise ValueError("クラスタ数は 1 以上、点の数以下にしてください")
    groups = [[] for _ in range(k)]
    for x, i in zip(xs, labels, strict=True):
        if type(i) is not int or not 0 <= i < k:
            raise ValueError("範囲外のクラスタ番号です")
        groups[i].append(x)
    return class_centers(groups)


def lloyd_step(xs, labels, k):
    """現在の所属から中心を更新し、入力と同じ順序で一度だけ再割り当てする。"""
    centers = update_centers(xs, labels, k)
    return tuple(nearest_center(x, centers) for x in xs)


def squared_error(ys):
    center = mean(ys)
    return sum((y - center) ** 2 for y in ys)


def split_loss(ys, left):
    """左の葉に入る行番号で候補を表す。残りが右の葉になる。"""
    left = frozenset(left)
    if any(type(i) is not int or not 0 <= i < len(ys) for i in left):
        raise ValueError("範囲外の行番号です")
    left_ys = [y for i, y in enumerate(ys) if i in left]
    right_ys = [y for i, y in enumerate(ys) if i not in left]
    return squared_error(left_ys) + squared_error(right_ys)


def best_split(ys, candidates):
    return argmin([split_loss(ys, left) for left in candidates])
