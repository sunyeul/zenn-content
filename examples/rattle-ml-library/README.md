# 機械学習ライブラリの設計を検算する

[記事の原稿](../../articles/rattle-ml-library.md)と[Rattle の実験](rattle/)に対応する Python 参照実装です。以下のコマンドはこのディレクトリで実行します。Python の検算と Rattle の形式証明は別々に行います。

## 一次元の整数データ

[reference.py](reference.py) と [test_reference.py](test_reference.py) は Python 3.10 以降の標準ライブラリだけで動きます。

```sh
python3 -B -m unittest -v test_reference.py
```

```python
from reference import best_split, classify, lower_median, split_loss

groups = ((1, 2, 4, 8, 10), (12, 15, 18))
print(classify(10, groups))           # 0（中心 5 と 15 から等距離）
print(lower_median((1, 2, 8, 10)))   # 2

ys = (0, 2, 4, 6, 8, 10)
candidates = [{0}, {0, 1, 2}]       # 左の葉に入る行番号。残りが右の葉
print([str(split_loss(ys, s)) for s in candidates])  # ['40', '16']
print(best_split(ys, candidates))    # 1（候補 B）
```

- 点は非負整数で、入力の各組・各葉には少なくとも 1 点必要です。組の大きさは異なって構いません。
- 平均と距離には有理数型 `Fraction` を使います。比較の交差積には Python の多倍長整数が使われるため、固定幅整数でのオーバーフローの有無はこのテストから判断できません。
- `lloyd_step` は現在の所属から中心を計算して一度だけ再割り当てします。更新後に空の組ができた場合の再初期化は扱いません。
- `best_split` は与えられた候補の中で残差平方和が最小のものを選びます。特徴量から候補を生成する処理は含みません。

記事の第3章に対応するテストでは、8 と 10 の分類と6点の再割り当てを検算します。第4章では、左右3点ずつに分けた二つの分割候補が同点になる例を扱います。第5章では、6点と問い合わせ点にそれぞれ 0〜3 を入れた全 16,384 通りで、`assign` の戻り値が `argmin2` の事後条件を緩める前と後の両方で条件を満たすかを調べます。Rattle の証明と通常ビルドの比較は [rattle/README.md](rattle/README.md) に手順があります。

補足のテストでは長さ 1〜5、各要素が 0〜3 の全 1,364 通りで、下側中央値の最適性と、最小値の先頭を選ぶ条件を緩める前後の両方を確認します。有限のテストなので、これだけで任意の長さに対する正しさは証明できません。

## 4.3 節の式を SymPy で確かめる

次のコマンドで [verify_sympy.py](verify_sympy.py) を実行します。

```sh
uv run --no-project --python 3.12 --with sympy==1.14.0 python -B verify_sympy.py
```

3 点の平均を `m` とすると、予測値を `m` から `t` に変えたときの二乗誤差の和の増分は `3 * (t - m) ** 2` です。これは常に 0 以上で、`t = m` のときだけ 0 になります。

続いて、左右の葉に 3 点ずつ入る場合の残差平方和（SSE）を、本文の 2 通りの式と照合します。どちらの検算でも実数の記号を使い、両辺の差を展開して 0 になることを確かめます。

## Iris と Wine の出力比較

[compare.py](compare.py) は scikit-learn のデータセットを層化 5 分割し、各行を一度ずつ評価します。乱数シードは 452 です。再実験には Python 3.12.8、NumPy 2.5.5、SciPy 1.18.1、scikit-learn 1.9.1 を使用しました。

```sh
uv run --no-project --python 3.12.8 --with numpy==2.5.5 --with scipy==1.18.1 \
  --with scikit-learn==1.9.1 python -B compare.py
```

| 比較対象 | 参照実装で計算する部分 | Iris | Wine |
| --- | --- | ---: | ---: |
| NearestCentroid | クラスごと、列ごとの平均と最近傍の選択 | 150/150 | 178/178 |
| KMeans | 学習済みの中心を固定した割り当て | 150/150 | 178/178 |
| KNNImputer | 1 行につき 1 箇所を隠し、欠損を考慮した距離から 1 行を選択 | 150/150 | 178/178 |
| KBinsDiscretizer | 整数目盛りでの等幅 2 区間の選択 | 600/600 | 2,314/2,314 |

入力を Iris では 10 倍、Wine では 1,000,000 倍して整数にし、元の単位に戻したときにデータが一致することを確認しています。分類とクラスタリングでは各列の距離の二乗和を使います。欠損値補完の距離は scikit-learn の `nan_euclidean_distances` で計算します。区間の中心は右から渡し、同点なら右に入れます。

表の分子は scikit-learn と出力が一致した件数です。今回の再実験は Python だけで実行しており、Rattle の検証範囲は広がりません。
