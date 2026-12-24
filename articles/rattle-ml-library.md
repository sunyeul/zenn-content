---
title: "Rattle로 머신러닝 라이브러리를 만든다면 어떤 모습일까？"
emoji: "📐"
type: "tech"
topics: ["rattle", "機械学習", "scikitlearn", "形式検証", "python"]
published: false
---

## 1. Rattleという言語

[Rattle](https://github.com/anthropics/rattle)は、Rustに似た文法でプログラムを書き、そのプログラムが仕様を満たすことを数学的に証明できる言語です。

証明の書き方を知らなくても、普段コードを書くときに考えていることから始められます。「この入力なら、何が返ってきてほしいか」です。

テストの点数にボーナスを加えたところ、合計が100点を超える人が出ました。42点の人は42点のまま、108点の人は100点にしたい。これをRattleで書くと、こうなります。

```rust
#[total]
pub fn cap(x: u32) -> u32
    ensures bounds { result ≤ 100 }
    ensures keep   { x ≤ 100 → result ≡ x }
    ensures limit  { 100 < x → result ≡ 100 }
{
    if x > 100 { 100 } else { x }
}
```

まず、関数本体の `if` を見てください。入力 `x` が100を超えたら100を、それ以外なら `x` を返します。`cap(42)` は `42`、`cap(108)` は `100`。ここまでは、見慣れた条件分岐です。

その上にある `ensures` で始まる3行はどうでしょう。`result` は返り値、`→` は「ならば」、`≡` は「等しい」と読んでみてください。

- `bounds`　返り値は100以下である。
- `keep`　入力が100以下なら、返り値は入力に等しい。
- `limit`　入力が100を超えるなら、返り値は100に等しい。

関数が値を返したときに成り立つ条件を**事後条件**と呼びます。`ensures` の中は、証明支援系AnTTの記法です。

面白いのは、**どう計算するかを表す実行コードと、計算結果についての数学的な命題が、一つの関数定義の中に並んでいる**ところです。

試しに、`if` の行を丸ごと `0` に変えてみます。これでも「返り値は100以下」は守れますね。では、どの条件に引っかかるでしょうか。

実際に[証明ビルド](https://github.com/rattle-foundation/rattle/blob/v0.1.0-preview.2/rattle/docs/REFERENCE.md#contracts)を試すと、`bounds` だけなら通りました。三つとも書くと、`keep` には $x=1$、`limit` には $x=101$ という反例が出ました。

元の `if` に戻すと、`u32`（符号なし32ビット整数）のどの値を入れても三つの条件が成り立つと証明できました。`#[total]` は、パニックを起こさずに停止することも求める指定です。この例では、共通の自動証明の設定だけで済みました。

さて、別の関数から `cap` を呼ぶとき、返り値が100以下だと示すにはどうすればよいでしょう。

もう一度 `if` で場合分けする手間は要りません。`cap` で証明した `bounds` を、今度は呼び出した側の証明に使えます。

## 2. データサイエンティストとして思いついたアイデア

数学の教科書を読んでいると、前の節で証明したことを使って、次の定理を証明する場面が出てきます。こうして、ほかの証明に使うために用意しておく命題を**補題**と呼びます。`cap` の事後条件も、呼び出し側から見れば、そんな補題の一つです。

ここで、普段使っている機械学習ライブラリのことが頭に浮かびました。

**Rattleを使えば、数学の教科書で定義、補題、定理を積み上げていくように、実際に動く機械学習ライブラリを設計できるのではないか？**

たとえば、各クラスの中心までの距離で分類する、scikit-learnの [`NearestCentroid`](https://scikit-learn.org/1.8/modules/generated/sklearn.neighbors.NearestCentroid.html) を使ってみます。

```python
from sklearn.neighbors import NearestCentroid

X = [[1], [3], [5], [4], [6], [8]]
y = [0, 0, 0, 1, 1, 1]

model = NearestCentroid().fit(X, y)
print(model.predict([[4]]))  # [0]
```

使う側から見ると、`fit` で学習し、`predict` で予測するという流れです。では、ライブラリを作る側に回って、この `0` が仕様どおりだと説明するには何が要るでしょうか。

まず、`fit` で求めた2つの中心が、それぞれのクラスの平均になっていること。次に、`predict` が、入力に近い方の中心に対応するクラスを返すこと。ここではデフォルトのユークリッド距離、均等な事前確率、中心の縮小なしを想定します。

「近い方を選ぶ」とはどういうことかを定義し、二つの関数がそれぞれ上の性質を満たすことを証明しておく。すると、この二つを補題にして「入力に最も近い平均を持つクラスのラベルを返す」という分類器の定理が書けそうです。

それなら、同じ補題を必要とするアルゴリズムは、ほかにもあるでしょうか。

## 3. 機械学習ライブラリの再設計

scikit-learnのモジュールを見渡すと、近傍法の `neighbors`、クラスタリングの `cluster`、欠損補完の `impute`、前処理の `preprocessing` に、同じ補題を使えそうな処理が一つずつ見つかりました。

そこで、四つの公開APIから一つずつ処理を取り出し、Rattleで実装するとしたらどんな命題が必要かを図にしました。上から読むと「この処理には何が必要か」、下から矢印をたどると「この性質から何が言えるか」が分かります。矢印は、今回の実装での証明の依存関係を表します。

### 分類とクラスタリングで、点4の行き先を決める

![fit_groupsが二つの中心を求め、assignが近い方を選ぶ。この二つの事後条件をclassifyとlloydがそれぞれの証明に使う。](/images/rattle-ml-library/nearest.png)
*図1　同じ二つの補題を使って、新しい1点の分類と、手元の6点の再割り当てを説明する。*

左側は先ほどの分類です。ラベル $0$ の3点 $(1,3,5)$ の平均は $3$、ラベル $1$ の3点 $(4,6,8)$ の平均は $6$。新たに観測した値 $4$ からの距離はそれぞれ $1$ と $2$ なので、クラス $0$ を返します。

右側の [`KMeans`](https://scikit-learn.org/1.8/modules/generated/sklearn.cluster.KMeans.html) では、同じ6点に付けた $0,0,0,1,1,1$ を、今度は**仮のクラスタ番号**と考えます。この割り当てから中心を更新し、6点を一度だけ割り当て直すのが、ここで扱うLloyd法の1ステップです。

4番目の点 $4$ は、もともとクラスタ $1$ にいました。中心を計算し直すと、近いのはクラスタ $0$ の方です。逆に、3番目の点 $5$ はクラスタ $1$ に移ります。

| 点の値 | 1 | 3 | 5 | 4 | 6 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 更新前のクラスタ番号 | 0 | 0 | 0 | 1 | 1 | 1 |
| 再割り当て後 | 0 | 0 | 1 | 0 | 1 | 1 |

ここで、もし「近い中心を選ぶ」ことだけが証明できていたらどうでしょう。たとえば、誤って中心に $1$ と $6$ を渡すと、点 $4$ から近いのは $6$ です。比較は正しいのに、分類結果は変わってしまいます。

そこで図1では、**どの中心と比べたか**を `fit_groups` で、**そのうちどちらを選んだか**を `assign` で保証します。`classify` で新しい1点を分類するときも、`lloyd` で6点を割り当て直すときも、両方が必要です。

このうち、`assign` に求める性質をもう少し正確に書いておきます。

> 2候補のうち、入力に近い方の番号を返す。距離が等しければ、先に渡された方を選ぶ。

ここまでの例では、最後の一文がなくても結果は決まります。この一文が効いてくるのが、残る二つの前処理です。

### 欠損値の補完と区間分けで、8をどちらに寄せるか

![欠損補完は候補を5、15の順に、等幅の区間分けは15、5の順に渡す。入力8ではどちらも5を選び、境界10で選択が分かれる。](/images/rattle-ml-library/applications.png)
*図2　同じ「先に渡した方を選ぶ」という条件で、先頭の行を優先する処理と、境界を右に含める処理を表す。*

左側の [`KNNImputer`](https://scikit-learn.org/1.8/modules/generated/sklearn.impute.KNNImputer.html) は、近くの行を使って欠損値を補います。今回は `n_neighbors=1`。$(8,\,?)$ の空欄に、$(5,100)$ と $(15,200)$ のどちらの値を借りればよいでしょうか。

比べられるのは第1列だけで、差の絶対値は $3$ と $7$。近い行から $100$ を借ります。scikit-learnが使う[欠損を考慮した距離](https://scikit-learn.org/1.8/modules/generated/sklearn.metrics.pairwise.nan_euclidean_distances.html)では両方に $\sqrt{2}$ が掛かるので、この例では順位が変わりません。

右側の [`KBinsDiscretizer`](https://scikit-learn.org/1.8/modules/generated/sklearn.preprocessing.KBinsDiscretizer.html) では、$0$ と $20$ を両端として、同じ幅の2区間を作ります。設定は `n_bins=2`、`strategy="uniform"`、`encode="ordinal"`。境界は $10$ なので、$8$ は左の区間に入り、区間番号は $0$ です。

ここに、近い方を選ぶ計算がどこにあるのでしょうか。

二つの区間の**中心**を取ると $5$ と $15$ です。幅が等しいおかげで、二つの中心の中点はちょうど区間の境界に重なります。つまり「$8$ は境界の左か」という問いを、「$8$ は $15$ よりも $5$ に近いか」と言い換えられます。これで、図の左右に同じ `assign` が現れました。

### ちょうど10だったら？

入力を $10$ に変えると、両方の候補までの距離が $5$ になります。ここで呼び出し側が何を求めるかを比べてみます。

| 処理 | 同じ距離のときの要件 | 先に渡す候補 | 返したい値 |
| --- | --- | --- | --- |
| 欠損補完 | 元の行順を優先する | 1行目の $5$ | その行の $100$ |
| 区間分け | 境界を右の区間に含める | 右の中心 $15$ | 右の区間番号 $1$ |

補完で先頭の行を優先するのは、今回の実装で決めたルールです。一方、区間分けはscikit-learnの[境界を右に含める実装](https://github.com/scikit-learn/scikit-learn/blob/1.8.0/sklearn/preprocessing/_discretization.py#L466)に合わせました。実際の `KBinsDiscretizer` は保存した境界を `searchsorted` で検索します。

図2を下から読むと、`assign` から得られる結論はどちらも「先に渡した候補の番号 $0$ を返す」です。そこから `impute` は「1行目の値 $100$ を返す」、`uniform_bin` は「右の区間番号 $1$ を返す」と、それぞれ違う結論を導きます。

## 4. 実際にRattleで実装してみる

図1を `contractlab`、図2を `nearestlab` という別々のプロジェクトで実装しました。どちらも候補の番号は $0$ と $1$ です。まず、図1の二つの補題がコードのどこに現れるか、見てみましょう。

### 図1の二つの補題を関数に書く

3点の平均は整数とは限りません。そこで、中心を $p/3, q/3$ と表し、`fit_groups` は分子の $p,q$ を返します。二つの `ensures` が、それぞれの分子と元のデータを結びつけます。

```rust:contractlab/src/main.rt
#[total]
pub fn fit_groups(
    a: u32, b: u32, c: u32,
    d: u32, e: u32, f: u32
) -> (u64, u64)
    ensures left  { result.0 ≡ a + b + c }
    ensures right { result.1 ≡ d + e + f }
{
    (mean3(a, b, c), mean3(d, e, f))
}
```

次は `assign` です。入力も3倍すれば、中心を丸めずに距離の大小と同点を判定できます。

```rust:contractlab/src/main.rt
#[total]
pub fn assign(x: u32, p: u64, q: u64) -> u8
    ensures nearest { specs.Nearest x p q result }
{
    let t = (x as u64) * 3;
    argmin2(gap(t, p), gap(t, q))
}
```

先ほどの点 $4$ なら、`assign(4, 9, 18)` です。`gap` は差の絶対値を返すので、最後の行は `argmin2(3, 6)` になり、結果は $0$ です。

さて、上の `ensures nearest` が指している `Nearest` は、次のように定義しました。`dist` は差の絶対値で、`Choice` は二つの値から小さい方の番号を選ぶ条件です。

```text:contractlab/specs/Lib.antt
Choice a b i = (i ≤ 1) × (i ≡ 0 → a ≤ b) × (i ≡ 1 → b < a)

Nearest x p q i = Choice (dist (3 * x) p) (dist (3 * x) q) i
```

`×` で三つの条件を束ねています。番号は $0$ か $1$。$0$ を返すなら $a \le b$、$1$ を返すなら $b < a$。最後だけ不等号が厳しいので、同点では $0$ しか選べません。

:::details 中心の分子と距離を計算し、小さい方を選ぶ関数

```rust:contractlab/src/main.rt
#[total]
pub fn mean3(a: u32, b: u32, c: u32) -> u64
    ensures balance { result ≡ a + b + c }
{
    (a as u64) + (b as u64) + (c as u64)
}

#[total]
pub fn gap(x: u64, y: u64) -> u64
    ensures distance { result ≡ specs.dist x y }
{
    if x >= y { x - y } else { y - x }
}

#[total]
pub fn argmin2(left: u64, right: u64) -> u8
    ensures choice { specs.Choice left right result }
{
    if left <= right { 0 } else { 1 }
}
```

`mean3` の返り値は平均の分子です。足し算の前にそれぞれを `u64` に広げています。
:::

### 二つの補題から分類と再割り当ての正しさを示す

左側の `classify` では、`fit_groups` が返す二つの分子をそのまま `assign` に渡します。

```rust:contractlab/src/main.rt
#[total]
pub fn classify(
    a: u32, b: u32, c: u32,
    d: u32, e: u32, f: u32, x: u32
) -> u8
    ensures nearest {
        specs.Nearest x (a + b + c) (d + e + f) result
    }
{
    let (p, q) = fit_groups(a, b, c, d, e, f);
    assign(x, p, q)
}
```

関数本体の2行から、`ensures nearest` をどう導けるでしょうか。

1. `fit_groups` の事後条件から、$p=a+b+c$、$q=d+e+f$ が分かる。
2. `assign` の事後条件から、返り値について `Nearest x p q result` が成り立つ。
3. $p,q$ にそれぞれの和を代入すると、ちょうど `classify` の `ensures nearest` になる。

右側の `lloyd` では、最後の1行が次のように変わります。

```rust
(assign(a, p, q), assign(b, p, q), assign(c, p, q),
 assign(d, p, q), assign(e, p, q), assign(f, p, q))
```

6点のどれにも同じ二つの中心を渡します。4番目の点について主張したいのは `Nearest d (a + b + c) (d + e + f) result.3`。先ほどの3ステップで、`x` を `d` に、返り値をタプルの4番目に置き換えるだけです。

:::details lloyd の6個の事後条件と実装

```rust:contractlab/src/main.rt
#[total]
pub fn lloyd(
    a: u32, b: u32, c: u32,
    d: u32, e: u32, f: u32
) -> (u8, u8, u8, u8, u8, u8)
    ensures a_label {
        specs.Nearest a (a + b + c) (d + e + f) result.0
    }
    ensures b_label {
        specs.Nearest b (a + b + c) (d + e + f) result.1
    }
    ensures c_label {
        specs.Nearest c (a + b + c) (d + e + f) result.2
    }
    ensures d_label {
        specs.Nearest d (a + b + c) (d + e + f) result.3
    }
    ensures e_label {
        specs.Nearest e (a + b + c) (d + e + f) result.4
    }
    ensures f_label {
        specs.Nearest f (a + b + c) (d + e + f) result.5
    }
{
    let (p, q) = fit_groups(a, b, c, d, e, f);
    (assign(a, p, q), assign(b, p, q), assign(c, p, q),
     assign(d, p, q), assign(e, p, q), assign(f, p, q))
}
```

:::

### 図2では、候補の座標をそのまま渡す

今度の候補は行の値や区間の中心で、3点の平均とは限りません。こちらの `assign` は座標をそのまま受け取ります。

```rust:nearestlab/src/main.rt
#[total]
pub fn assign(x: u64, a: u64, b: u64) -> usize
    ensures nearest { specs.Nearest x a b result }
{
    let ds = [gap(x, a), gap(x, b)];
    nearest(&ds)
}
```

こちらの `Nearest` は `Choice (dist x a) (dist x b) i` です。`nearest` は配列から最初の最小値の位置を返します。図1とは計算方法が違っても、**同じ距離なら先頭を選ぶ**ことは共通です。

:::details nearest で空でない配列から最初の最小値を探す

```rust:nearestlab/src/main.rt
#[total]
pub fn nearest(ds: &[u64]) -> usize
    requires nonempty { 0 < length ds.now }
    ensures first { specs.First ds.now (length ds.now) result }
{
    let n = ds.len();
    let mut best = 0usize;
    let mut index = 1usize;
    while index < n {
        if ds[index] < ds[best] {
            best = index;
        }
        index += 1;
    }
    best
}
```

`requires` は呼び出し側が満たす前提条件です。ここでは配列が空でないことを要求しています。`First` は「返り値が指す要素は対象範囲の最小値で、同じ最小値が手前にない」という条件です。

このループには「ここまで読んだ範囲で、最初の最小値を指している」という不変条件と、残りの長さが減っていくことを別途記述し、不変条件が保たれることも証明しました。
:::

### 同じ事後条件から補完値と区間番号を求める

左側の `impute` は、観測値 `a, b` に対応する補完用の値を `va, vb` として受け取ります。

```rust:nearestlab/src/main.rt
#[total]
pub fn impute(
    x: u32, a: u32, b: u32, va: u32, vb: u32
) -> u32
    ensures first {
        specs.dist x a ≤ specs.dist x b → result ≡ va
    }
    ensures second {
        specs.dist x b < specs.dist x a → result ≡ vb
    }
{
    if assign(x as u64, a as u64, b as u64) == 0 {
        va
    } else {
        vb
    }
}
```

`impute(10, 5, 15, 100, 200)` では、`assign(10, 5, 15)` が $0$ を返すので、`va` の $100$ が選ばれます。`ensures first` の $\le$ が等号を含むところまで、`assign` の仕様から説明できます。

右側の `uniform_bin` で注目してほしいのは、最後の行の **`b, a` という順番**です。

```rust:nearestlab/src/main.rt
#[total]
pub fn uniform_bin(x: u32, lo: u32, w: u32) -> u8
    requires positive { 0 < w }
    ensures left { x < lo + w → result ≡ 0 }
    ensures right { lo + w ≤ x → result ≡ 1 }
{
    let a = 2 * (lo as u64) + (w as u64);
    let b = a + 2 * (w as u64);
    if assign(2 * (x as u64), b, a) == 0 { 1 } else { 0 }
}
```

`lo` は左端、`w` は各区間の幅です。幅が奇数でも中心を整数で表せるように、座標を2倍にしました。`uniform_bin(10, 0, 10)` では、左の中心が `a = 10`、右の中心が `b = 30` です。

そこで `assign(20, 30, 10)` は、同点なので先頭の $0$ を返します。先頭に置いたのは右の中心ですから、区間番号に戻すと $1$。これで `ensures right` の等号が成り立ちます。

試しに左の中心を先に渡し、返す番号も合わせてみます。

```diff
- if assign(2 * (x as u64), b, a) == 0 { 1 } else { 0 }
+ if assign(2 * (x as u64), a, b) == 0 { 0 } else { 1 }
```

$8$ は左、$12$ は右のまま。ところが $10$ だけは左に移り、`ensures right` の証明も通らなくなりました。

[Rattleのコミュニティ版 v0.1.0-preview.2](https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2)では、変更前の `contractlab` の数値関数10個と `nearestlab` の5個が証明を通過しました。入出力を担う `main` は対象外です。

:::details 補足　実データでscikit-learnと照らし合わせるとどうなるか

IrisとWineを層化5分割し、各行を1回ずつテストに使いました。表はscikit-learn 1.8.0と出力が一致した件数です。正解ラベルに対する精度は測っていません。

| 比較した出力 | Iris | Wine |
| --- | ---: | ---: |
| NearestCentroidのクラス | 150/150 | 178/178 |
| KMeansの固定した中心への割り当て | 150/150 | 178/178 |
| KNNImputerで各行1か所を補った値 | 150/150 | 178/178 |
| KBinsDiscretizerで各列を等幅に二分した区間番号 | 600/600 | 2,314/2,314 |

分類とクラスタリングの中心はscikit-learnで学習しました。最初の3行ではPythonが多次元の距離を計算し、順序を保つ整数のキーに変換して、Rattleの `nearest` が候補を選びました。区間分けはIrisを10倍、Wineを100万倍して整数に移し、元の値を復元できることを確認してから `uniform_bin` を使いました。

すべて一致しましたが、整数についての証明が浮動小数点でも通用するとは限りません。たとえば $0.1$ と $0.5$ の間を二分すると、10倍した整数の目盛りでは $3$ はちょうど境界に乗り、右に入ります。今回の環境でscikit-learnが計算した境界は `0.30000000000000004` で、`0.3` は左に入りました。
:::

## 5. Pythonでもできるのでは？

Pythonでも、関数ごとに仕様を決めて組み合わせることはできます。図1と同じ計算をPythonで書き、`argmin2` の返り値 `i` を次の条件で検査しました。

```python
(i == 0 and left <= right) or (i == 1 and right < left)
```

では、比較するコードはそのままで、**この関数が保証することだけ**を減らしたら、何が起きるでしょうか。

Pythonの検査では `right < left` を `right <= left` に緩めます。Rattleでは `Choice` の定義を残し、`argmin2` の `ensures` だけに `right ≤ left` を許す条件を直接書きました。これで同点のときは $1$ も許されます。呼び出し側は依然として、同点なら $0$ が返ると期待しています。

Python版では、6点と分類用の1点にそれぞれ $0,1,2,3$ を入れた全 $4^7=16{,}384$ 通りで、検査違反も出力の変化もゼロでした。Rattle版も、通常ビルドの実行ファイルは変更前後でバイト単位で一致しました。

ところが、Rattleの証明ビルドでは、`assign` と、次に出てくる `best_split` の2か所で証明が止まりました。

たとえば `argmin2(0, 0)` を実行すると、今も $0$ が返ります。でも、緩めた命題から分かるのは「$0$ か $1$」までです。何度実行しても出てこない $1$ を、呼び出し側の証明では排除できません。

Pythonでも、二つの仕様が整合するかを別途調べられます。Rattleでは、[呼び出した関数の事後条件を証明に使える](https://github.com/rattle-foundation/rattle/blob/v0.1.0-preview.2/rattle/docs/REFERENCE.md#contracts)ので、仕様を弱めた影響が呼び出し側の証明に現れました。

## 6. 新しいアルゴリズムを追加してみる

ライブラリに、回帰木の二つの分割候補から一つを選ぶ `best_split` を追加してみます。先ほどの6点を目的変数とし、各葉の予測値には平均を使います。

| 分割候補 | 左の葉 | 右の葉 | 左右の平均の差の絶対値 |
| --- | --- | --- | ---: |
| 0 | 1, 3, 5 | 4, 6, 8 | 3 |
| 1 | 1, 5, 6 | 3, 4, 8 | 1 |

同じ6点を3点ずつに分けるとき、左右の平均の差の絶対値を $g$ とすると、分割による残差平方和の減少量は

$$
3\left(\frac{g}{2}\right)^2 + 3\left(\frac{g}{2}\right)^2
= \frac{3}{2}g^2
$$

です。全体の平均から左右の平均までの距離がどちらも $g/2$ で、各葉に3点ずつあるためです。減少量は候補0が $13.5$、候補1が $1.5$。大きい方を選び、同点なら候補0を選ぶことにします。

ここまでで必要な性質が決まりました。今回は中心までの距離を比べる `assign` よりも、一段下にある `argmin2` が使えます。

```rust:contractlab/src/main.rt
#[total]
pub fn best_split(
    a: u32, b: u32, c: u32,
    d: u32, e: u32, f: u32
) -> u8
    ensures selection {
        specs.Choice (specs.dist (a + c + e) (b + d + f))
                     (specs.dist (a + b + c) (d + e + f)) result
    }
{
    let first = separation(a, b, c, d, e, f);
    let second = separation(a, c, e, b, d, f);
    argmin2(second, first)
}
```

`separation` は左右の合計値の差の絶対値、つまり $3g$ を返します。これを逆順に並べた `argmin2(second, first)` は、`second ≤ first` のとき $0$ を返します。この例では `argmin2(3, 9)` なので候補0です。同点でも候補0になるところまで、元の仕様が使えました。

:::details separation の実装

```rust:contractlab/src/main.rt
#[total]
pub fn separation(
    a: u32, b: u32, c: u32,
    d: u32, e: u32, f: u32
) -> u64
    ensures exact { result ≡ specs.dist (a + b + c) (d + e + f) }
{
    let (p, q) = fit_groups(a, b, c, d, e, f);
    gap(p, q)
}
```

:::

Rattleで証明したのは、合計値の差を正しく求め、その差が大きい方を同点規則どおりに選ぶところまでです。上の残差平方和の式は別に導きました。葉の大きさが分割ごとに変わるなら、平均の差だけで比べてよいかも考え直す必要があります。

## 7. 使ってみて感じたこと

今回作った小さなライブラリには、二通りの読み方がありました。

`classify` を上から実行すると、`fit_groups` で二つの合計を求め、`assign` で近い方を選んで、クラス番号が返ってきます。今度はそれぞれの `ensures` を読むと、**「近い」の定義から、二つの補題を経て、「入力に最も近い平均を持つクラスを返す」という定理まで**をたどれます。この二つの読み方が同じ関数の中でできるところに、Rattleの面白さを感じました。

特に印象に残ったのは、距離を最小にする分類と、誤差の減少量を最大にする回帰木が、どちらも `argmin2` の「同点なら先頭を選ぶ」という一節に頼っていたことです。これを外しても、実行結果は変わりません。変わったのは、そこから先に何を証明できるかでした。

もちろん、`cap` に「100以下」としか書かなければ、0を返し続ける関数も証明を通ります。次に関数を書くときは、呼び出す側で何を言いたいのかを先に考えてみようと思います。最小値を取る位置ならどこでもよいのか。それとも、最初に現れた位置でなければ困るのか。
