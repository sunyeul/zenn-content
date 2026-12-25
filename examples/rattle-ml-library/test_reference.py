"""有限個の入力での検算。Rattle の証明の代わりにはならない。"""

import unittest
from fractions import Fraction
from itertools import product

from reference import (
    argmin, best_split, class_centers, classify, distance, lloyd_step,
    lower_median, mean, nearest_center, split_loss, squared_error, update_centers,
)


def contract(values, r, *, first):
    if not 0 <= r < len(values):
        return False
    minimum = all(values[r] <= v for v in values)
    if first:
        return minimum and all(values[r] < v for v in values[:r])
    return minimum and all(values[r] <= v for v in values[:r])


class TestReference(unittest.TestCase):
    def test_shared_lemmas(self):
        xs = (1, 4, 10, 8, 17, 20)
        groups = (xs[:3], xs[3:])
        self.assertEqual(class_centers(groups), (5, 15))
        self.assertEqual(classify(8, groups), 0)
        self.assertEqual(classify(10, groups), 0)
        self.assertEqual(lloyd_step(xs, (0, 0, 0, 1, 1, 1), 2), (0, 0, 0, 0, 1, 1))

    def test_argmin2_contracts(self):
        def gap(x, y):
            return abs(x - y)

        def argmin2(left, right):
            return 0 if left <= right else 1

        def assign(x, p, q):
            return argmin2(gap(3 * x, p), gap(3 * x, q))

        # 同じ実装と入力で、argmin2 の事後条件だけを変える。
        for a, b, c, d, e, f, x in product(range(4), repeat=7):
            p, q = a + b + c, d + e + f
            left, right = abs(3 * x - p), abs(3 * x - q)
            result = assign(x, p, q)
            self.assertTrue(contract((left, right), result, first=True))
            self.assertTrue(contract((left, right), result, first=False))
            self.assertEqual(result, int((3 * x - q) ** 2 < (3 * x - p) ** 2))
        self.assertFalse(contract((15, 15), 1, first=True))
        self.assertTrue(contract((15, 15), 1, first=False))

    def test_balanced_split_tie(self):
        ys = (0, 0, 3, 1, 6, 2)
        candidates = ({0, 1, 2}, {0, 2, 4})
        self.assertEqual([split_loss(ys, s) for s in candidates], [20, 20])
        self.assertEqual(best_split(ys, candidates), 0)
        a, b, c, d, e, f = ys
        first = abs((a + b + c) - (d + e + f))
        second = abs((a + c + e) - (b + d + f))
        self.assertEqual((first, second), (6, 6))
        self.assertEqual(argmin((second, first)), 0)

    def test_median(self):
        xs = (1, 2, 4, 8, 10)
        self.assertEqual((mean(xs), lower_median(xs)), (5, 4))
        self.assertEqual(squared_error(xs), 60)
        xs = (1, 2, 8, 10)
        losses = [sum(abs(x - t) for x in xs) for t in range(2, 9)]
        self.assertEqual(losses, [15] * 7)
        self.assertEqual(lower_median(xs), 2)

    def test_arbitrary_length_contracts(self):
        # 4 + 4² + … + 4⁵ = 1,364 通り
        for n in range(1, 6):
            for xs in product(range(4), repeat=n):
                r = argmin(xs)
                self.assertTrue(contract(xs, r, first=True))
                self.assertTrue(contract(xs, r, first=False))
                losses = [sum(abs(x - t) for x in xs) for t in range(4)]
                self.assertEqual(lower_median(xs), argmin(losses))

    def test_tie(self):
        d = [8, 3, 5, 3, 9]
        self.assertEqual([argmin(d[:i]) for i in range(1, 6)], [0, 1, 1, 1, 1])
        self.assertFalse(contract(d, 3, first=True))
        self.assertTrue(contract(d, 3, first=False))

    def test_unequal_sizes(self):
        groups = ((1, 2, 4, 8, 10), (12, 15, 18))
        self.assertEqual(class_centers(groups), (5, 15))
        self.assertEqual([classify(x, groups) for x in (8, 10, 12)], [0, 0, 1])
        xs = (10, 1, 8, 4, 2, 12, 15, 18, 0)
        labels = (0, 0, 0, 0, 0, 1, 1, 1, 2)
        self.assertEqual(update_centers(xs, labels, 3), (5, 15, 0))
        self.assertEqual(lloyd_step(xs, labels, 3), (0, 2, 0, 0, 2, 1, 1, 1, 2))

    def test_exact_comparison(self):
        # 約分後も分母の異なる中心を比べる。単に分子 1 と 2 を比べると逆になる。
        centers = class_centers(((0, 1), (0, 0, 0, 1, 1)))
        self.assertEqual(centers, (Fraction(1, 2), Fraction(2, 5)))
        self.assertEqual(nearest_center(0, centers), 1)
        self.assertEqual(distance(1, centers[1]), Fraction(3, 5))
        huge = 2**128
        self.assertEqual(classify(huge, ((huge, huge + 1), (huge, huge, huge + 1))), 1)
        for x, n, m in product(range(5), range(1, 6), range(1, 6)):
            a, b = abs(x * n - 7), abs(x * m - 11)
            self.assertEqual(nearest_center(x, (Fraction(7, n), Fraction(11, m))),
                             0 if a * m <= b * n else 1)

    def test_split(self):
        ys = (0, 2, 4, 6, 8, 10)
        candidates = [{0}, {0, 1, 2}]
        self.assertEqual(squared_error(ys), 70)
        self.assertEqual([split_loss(ys, c) for c in candidates], [40, 16])
        self.assertEqual(best_split(ys, candidates), 1)
        self.assertEqual(best_split(ys, [{0}, {1, 2}, {0, 1, 2}, {3, 4, 5}]), 2)
        for n in range(1, len(ys)):
            a, b = ys[:n], ys[n:]
            gain = Fraction(len(a) * len(b), len(ys)) * (mean(a) - mean(b)) ** 2
            self.assertEqual(squared_error(ys) - split_loss(ys, range(n)), gain)

    def test_preconditions(self):
        for func, args in [
            (mean, ([],)), (mean, ([-1],)), (lower_median, ([],)), (argmin, ([],)),
            (classify, (1, [])), (lloyd_step, ([2, 3], [1, 1], 2)),
            (lloyd_step, ([2], [0, 1], 1)), (best_split, ([0, 1], [])),
            (split_loss, ([2, 3], [])), (split_loss, ([2, 3], [0, 1])),
            (split_loss, ([2, 3], [0, 2])),
        ]:
            with self.subTest(func=func, args=args), self.assertRaises(ValueError):
                func(*args)


if __name__ == "__main__":
    unittest.main()
