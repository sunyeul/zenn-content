"""Iris と Wine で記事の Python 参照実装を検算する。Rattle は呼び出さない。"""

from collections import Counter
from fractions import Fraction
from platform import python_version

import numpy as np
import sklearn
from sklearn.cluster import KMeans
from sklearn.datasets import load_iris, load_wine
from sklearn.impute import KNNImputer
from sklearn.metrics.pairwise import nan_euclidean_distances
from sklearn.model_selection import StratifiedKFold
from sklearn.neighbors import NearestCentroid
from sklearn.preprocessing import KBinsDiscretizer

from reference import argmin, distance, mean, nearest_center

SEED = 452


def closest(rows, centers):
    # 多次元では、各列の差の二乗和を比較する。
    def squared_distance(row, center):
        return sum(distance(x, c) ** 2 for x, c in zip(row, center, strict=True))

    return np.array([
        argmin([squared_distance(row, center) for center in centers]) for row in rows
    ])


def check(load_data, scale):
    X, y = load_data(return_X_y=True)
    grid = np.rint(X * scale).astype(np.int64)
    np.testing.assert_array_equal(grid / scale, X)
    matches, totals = Counter(), Counter()

    def score(name, actual, expected):
        actual = np.asarray(actual)
        if actual.shape != expected.shape:
            raise ValueError("出力の形状が一致しません")
        matches[name] += int(np.count_nonzero(actual == expected))
        totals[name] += expected.size

    cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
    for train, test in cv.split(X, y):
        rows = grid[test].tolist()
        nc = NearestCentroid(priors="uniform").fit(X[train], y[train])
        # 学習データから各クラス・各列の平均を有理数で計算し直す。
        centers = [
            [mean(col.tolist()) for col in grid[train][y[train] == label].T]
            for label in nc.classes_
        ]
        score("NearestCentroid", nc.classes_[closest(rows, centers)], nc.predict(X[test]))

        # KMeans は学習済み中心を固定し、その浮動小数点値を正確に有理数に変換する。
        km = KMeans(n_clusters=3, n_init=5, random_state=SEED, algorithm="lloyd").fit(X[train])
        fixed = [[Fraction(float(x)) * scale for x in center] for center in km.cluster_centers_]
        score("KMeans", closest(rows, fixed), km.predict(X[test]))

        # 評価用の各行で 1 列だけを隠す。学習データには欠損がない。
        mask = (np.arange(len(test)), test % X.shape[1])
        queries = X[test].copy()
        queries[mask] = np.nan
        d = nan_euclidean_distances(queries, X[train])
        filled = X[train][[argmin(row) for row in d], mask[1]]
        imputer = KNNImputer(n_neighbors=1).fit(X[train])
        score("KNNImputer", filled, imputer.transform(queries)[mask])

        # 右の中心を先に渡し、等距離なら右の区間を選ぶ。
        bins = KBinsDiscretizer(n_bins=2, strategy="uniform", encode="ordinal", subsample=None)
        limits = [(int(min(col)), int(max(col))) for col in grid[train].T]
        ordered = [(Fraction(lo + 3 * hi, 4), Fraction(3 * lo + hi, 4)) for lo, hi in limits]
        predicted = [
            [1 - nearest_center(x, pair) for x, pair in zip(row, ordered, strict=True)]
            for row in rows
        ]
        score("KBinsDiscretizer", predicted, bins.fit(grid[train]).transform(grid[test]))

    for name, n in totals.items():
        print(f"{name} {matches[name]}/{n}")
    if matches != totals:
        raise AssertionError("出力の差を確認してください")


if __name__ == "__main__":
    print(f"Python {python_version()}, NumPy {np.__version__}, scikit-learn {sklearn.__version__}")
    for name, loader, scale in [("Iris", load_iris, 10), ("Wine", load_wine, 1_000_000)]:
        print(name)
        check(loader, scale)
