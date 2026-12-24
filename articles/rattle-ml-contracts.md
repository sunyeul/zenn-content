---
title: "Rattleで機械学習ライブラリを作るとしたら？ 同点の扱いを仕様から消してみた"
emoji: "⚖️"
type: "tech"
topics: ["rattle", "機械学習", "形式検証", "scikitlearn", "python"]
published: false
---

2つの値を比べて、小さい方の番号を返す。同じ値なら、先に渡した方を選ぶ。

こんな関数の仕様から、後半の「同じ値なら、先に渡した方を選ぶ」を消してみました。比較するコードはそのままです。普通にビルドすると、変更前後の実行ファイルはバイト単位で一致しました。

ところが、証明をやり直すと、**最近傍の中心を選ぶ関数と、回帰木の分割を選ぶ関数の2か所**で止まりました。

この2つは、どこで同点の扱いを当てにしていたのでしょうか。

## 1. 中央値を返す関数に、何と書くか

まずは、3つの非負整数の中央値を返す関数です。[Rattle](https://github.com/anthropics/rattle)では、次のように書けます。

```rust:contractlab/src/main.rt
#[total]
pub fn median3(a: u32, b: u32, c: u32) -> u32
    ensures optimal {
        (t : ℕ) → specs.absolute_loss a b c result
                ≤ specs.absolute_loss a b c t
    }
{
    if a <= b {
        if b <= c { b } else if a <= c { c } else { a }
    } else {
        if a <= c { a } else if b <= c { c } else { b }
    }
}
```

下半分の `if` を追ってみます。`median3(2, 3, 9)` なら、`2 <= 3`、`3 <= 9` と進んで、真ん中の `3` を返します。

その上の `ensures optimal` には、返り値について成り立つ性質を書きました。**事後条件**と呼びます。ここで使った `absolute_loss` は、3つの値から候補 $t$ までの距離の合計です。入力が $2,3,9$ の場合は次の式になります。

$$
L(t) = |2-t| + |3-t| + |9-t|
$$

返り値の $3$ なら $1+0+6=7$。試しに $4$ にずらすと $2+1+5=8$ です。では、ほかにもっと小さくできる候補はないでしょうか。

`(t : ℕ) →` は「どの自然数 $t$ に対しても」と読みます。`result` が返り値なので、先ほどの事後条件は次の意味になります。

> どの自然数を持ってきても、この関数の返り値より絶対誤差の和を小さくすることはできない。

`if` を読むと、3つのうち真ん中の値を選んでいることが分かります。`ensures` を読むと、**絶対誤差の和を最小にしたいとき、この関数を使ってよい**ことが分かります。

Rattleは、Rustに似た構文で書いた関数に、証明言語AnTTでこうした[仕様を記述できる言語](https://github.com/anthropics/rattle/blob/main/rattle/docs/REFERENCE.md#contracts)です。`#[total]` を付けたこの関数では、パニックを起こさずに終了することも証明の対象です。

今回使ったのは[コミュニティ版の v0.1.0-preview.2](https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2)です。`absolute_loss` の定義を用意し、プロジェクト共通の[自動証明の設定](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md#proofs)を有効にすると、`median3` は個別に証明を書かずに通りました。

## 2. これで機械学習ライブラリを作るとしたら？

scikit-learnで分類器を使うとき、普段は `fit` で学習して、`predict` で予測します。今回は、その内側を作る側に回ってみます。

たとえば、次の2クラスの代表値を求めて、新しい点 $4$ を近い方に分類するとします。

| 代表値の決め方 | クラス0の3点 $(0, 0, 9)$ | クラス1の3点 $(6, 6, 6)$ | 点 $4$ の分類先 |
| --- | ---: | ---: | --- |
| 平均 | 3 | 6 | クラス0 |
| 中央値 | 0 | 6 | クラス1 |

先ほどの `median3` は証明を通っています。ところが、代表値を平均から中央値に替えると、点 $4$ の予測が逆転します。

ここで、中心を求める関数と、中心を使って分類する関数に分けてみます。

- 中心を求める側は、**何を代表値にしたのか**を保証する。
- 分類する側は、**与えられた代表値のうち、どれを選んだのか**を保証する。

後者の関数を `assign` と呼ぶことにします。せっかくなので、この関数をほかのモデルでも使ってみます。

## 3. どこまで「近い方を選ぶ」で書けるか

### 分類とクラスタリング

平均を使う方に戻ります。点 $4$ から中心 $3$ までの距離は $1$、中心 $6$ までは $2$。近いのは最初の中心です。

![点4から中心3、6までの距離はそれぞれ1、2。分類では新しい1点に、クラスタリングでは全点に同じ最近傍の条件を使う。](/images/rattle-ml-contracts/nearest.png)
*図1　中心を決めたあとの処理を、Rattleでどう書き分けるか。*

[NearestCentroid](https://scikit-learn.org/1.8/modules/generated/sklearn.neighbors.NearestCentroid.html)では、クラスごとの平均を求め、新しい点を最も近いクラスに分類します。ここではユークリッド距離を使い、事前確率は一様、中心の縮小はなしとします。

一方、[KMeans](https://scikit-learn.org/1.8/modules/generated/sklearn.cluster.KMeans.html)では、現在の割り当てから中心を計算し直し、各点を最も近い中心に割り当て直します。先ほどの6点を最初の3点と残りの3点に分けておくと、中心は同じ $3$ と $6$。今度は、もともと左にいた $9$ が右に移ります。

新しい点を1つ分類するか、手元の6点をすべて割り当て直すか。どちらも、`assign` に求める性質は共通です。

> 近い方を選ぶ。同じ距離なら、先に渡した方を選ぶ。

後半の一文が効いてくるのが、次の例です。

### 欠損値の補完と区間分け

$(5, 100)$ と $(15, 200)$ の2行を使って、$(8, \text{?})$ の欠損値を埋めてみます。[KNNImputer](https://scikit-learn.org/1.8/modules/generated/sklearn.impute.KNNImputer.html)で近傍数を1にした例です。観測できた1列目で比べると、$8$ に近いのは $5$ なので、同じ行の $100$ を借ります。

今度は [KBinsDiscretizer](https://scikit-learn.org/1.8/modules/generated/sklearn.preprocessing.KBinsDiscretizer.html) のように、$0$ から $20$ までを等幅の2区間に分けます。各区間の中心は $5$ と $15$。幅が同じなので、境界の $10$ がちょうど両中心の中点になります。ここでも $8$ に近いのは $5$ です。

![入力8は5に近いので100で補完し、左の区間に入れる。入力10は等距離なので、補完では5、区間分けでは15を先に渡す。](/images/rattle-ml-contracts/applications.png)
*図2　同じ距離になったときにどちらを選ぶかは、候補を渡す順番で変えられる。*

では、**入力を $8$ から $10$ に変えるとどうでしょうか。**

- 補完では、同じ距離なら1行目を優先する、と今回は決めます。$5, 15$ の順に渡すと、1行目の $100$ で埋まります。
- 区間分けでは、境界を右の区間に含めます。そこで $15, 5$ の順に渡します。`assign` が選んだのは先頭の候補、つまり右の区間です。

どちらも `assign` の返り値は `0` です。ところが、補完で受け取るのは1行目の値、区間分けで返すのは右の区間番号 `1` です。**候補の番号と、呼び出し側が欲しい答えは別物**です。

図の2組は、scikit-learnの処理の一部を切り出してRattleで組み直したものです。実際の [KBinsDiscretizerの実装](https://github.com/scikit-learn/scikit-learn/blob/1.8.0/sklearn/preprocessing/_discretization.py#L466)は、保存した境界を `searchsorted` で検索します。また、補完で1行目を優先するのは、この例で決めたルールです。

## 4. 実行するときは返り値を、証明するときは事後条件を使う

### 分類器から `assign` を呼ぶ

図1の実装を見てみます。各クラスの点は3つずつなので、平均は分母を3に固定して、分子だけを持つことにしました。先ほどの例なら $p=0+0+9=9$、$q=6+6+6=18$ です。

```rust:contractlab/src/main.rt
#[total]
pub fn assign(x: u32, p: u64, q: u64) -> u8
    ensures nearest { specs.Nearest x p q result }
{
    let t = (x as u64) * 3;
    argmin2(gap(t, p), gap(t, q))
}
```

`gap` は差の絶対値、`argmin2` は小さい方の番号を返します。点 $4$ も3倍しておけば、平均を丸める必要がありません。

$$
\text{assign}(4,9,18)
\ \longrightarrow\ \text{argmin2}(3,6)
\ \longrightarrow\ 0
$$

事後条件に出てくる `Nearest` の定義がこちらです。`dist` は自然数上で定義した差の絶対値です。

```text:contractlab/specs/Lib.antt（抜粋）
Choice a b i = (i ≤ 1) × (i ≡ 0 → a ≤ b) × (i ≡ 1 → b < a)

Nearest x p q i = Choice (dist (3 * x) p) (dist (3 * x) q) i
```

`Choice` の `×` でつないだ3つの条件を順番に読みます。

1. 返り値 $i$ は自然数で、$0$ か $1$。
2. $0$ を選んだなら、最初の距離 $a$ は次の距離 $b$ 以下。
3. $1$ を選んだなら、$b$ は $a$ より**小さい**。

3つ目だけ不等号が厳しくなっています。$a=b$ のとき、$1$ を返すとこの条件に反します。これで「同じ距離なら先に渡した方」が表現できました。

では、これを使う分類器はどうなるでしょうか。

```rust:contractlab/src/main.rt
#[total]
pub fn classify(a: u32, b: u32, c: u32, d: u32, e: u32, f: u32, x: u32) -> u8
    ensures nearest { specs.Nearest x (a + b + c) (d + e + f) result }
{
    let (p, q) = fit_groups(a, b, c, d, e, f);
    assign(x, p, q)
}
```

`classify` の事後条件と `assign` の事後条件を見比べてみてください。`p` が `a + b + c` に、`q` が `d + e + f` に置き換わっています。

この置き換えの根拠が、`fit_groups` の事後条件です。

```text
ensures left  { result.0 ≡ a + b + c }
ensures right { result.1 ≡ d + e + f }
```

`fit_groups` が2つの和を返す。`assign` がその和を使って近い方を選ぶ。これで `classify` の事後条件が導けます。ここまで来ると、`argmin2` の中でどんな `if` を書いたかは、分類器の証明には出てきません。

K-meansの1回分の更新を実装した `lloyd` でも、同じことを6点分繰り返します。

```rust:contractlab/src/main.rt（lloyd の関数本体）
let (p, q) = fit_groups(a, b, c, d, e, f);
(assign(a, p, q), assign(b, p, q), assign(c, p, q),
 assign(d, p, q), assign(e, p, q), assign(f, p, q))
```

初期の割り当てを `000111` として、$(0,0,9,6,6,6)$ で実行すると `001111`。3番目の $9$ だけが移りました。証明したのは、更新した2つの中心に対して各点の割り当てが `Nearest` を満たすところまでです。

### 区間の境界で入力順を入れ替えてみる

図1と図2で共通なのは「近い方を選び、同点なら先頭を選ぶ」という仕様です。図2では同じ名前の `assign` を別に実装しました。点と2候補の座標をそのまま受け取り、2つの距離を配列にして `nearest` に渡します。

この `nearest` は、空でない配列なら何要素でも、最小値が最初に現れる位置を返します。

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

`lo` は左端、`w` は1区間の幅です。`requires` で、呼び出す側に正の幅を要求しています。幅が奇数でも区間の中心を整数で表せるように、点と中心をすべて2倍しました。

図2の境界 $10$ では、実際の呼び出しは `assign(20, 30, 10)` です。右の中心を先に渡しているので、返ってきた `0` を右の区間番号 `1` に変換します。

試しに、左の中心から順に渡すようにして、番号の変換も合わせてみます。

```diff
-    if assign(2 * (x as u64), b, a) == 0 { 1 } else { 0 }
+    if assign(2 * (x as u64), a, b) == 0 { 0 } else { 1 }
```

| 入力 | 右を先に渡す | 左を先に渡す |
| ---: | ---: | ---: |
| 8 | 0 | 0 |
| **10** | **1** | **0** |
| 12 | 1 | 1 |

両端の例では気づきませんが、境界の $10$ だけが左に移りました。`cargo-rattle prove` を実行すると、まさに「境界以上なら右」という `ensures right` の証明が通りません。

なお、配列を走査する `nearest` では、`median3` よりも書くものが増えました。「ここまでに見た範囲の最初の最小値を指している」というループ不変条件、残りの要素数が減っていくこと、1回の更新で不変条件が保たれることをAnTTで補いました。

## 5. Pythonでも同じように関数を分けられるのでは？

分けられます。返ってきた値が条件を満たすかどうかも、Pythonで検査できます。たとえば、距離を比べる関数なら、次のように書けます。

```python
def argmin2(left, right):
    i = 0 if left <= right else 1
    if not ((i == 0 and left <= right) or (i == 1 and right < left)):
        raise AssertionError("argmin2.choice")
    return i
```

ここで、`if not` の中の `right < left` を `right <= left` に変えます。`i` を決める比較式はそのままです。

`argmin2(5, 5)` は、変更前も変更後も `0` を返します。呼び出し側で「同点なら `0` が返ってきたか」を検査しても、やはり通ります。

では、Rattleの方でも同じ変更を加えたらどうなるでしょうか。

```rust:contractlab/src/main.rt
#[total]
pub fn argmin2(left: u64, right: u64) -> u8
    ensures choice { specs.Choice left right result }
{
    if left <= right { 0 } else { 1 }
}
```

共通の `Choice` はそのままにして、`argmin2` の事後条件だけを展開し、最後の不等号を緩めました。

```diff
-    ensures choice { specs.Choice left right result }
+    ensures choice {
+        (result ≤ 1) × (result ≡ 0 → left ≤ right)
+                     × (result ≡ 1 → right ≤ left)
+    }
```

6点と新しい1点のそれぞれに $0,1,2,3$ を入れると、全部で $4^7=16{,}384$ 通りです。Pythonでは各関数の実際の返り値を検査し、Rattleでは関数の仕様を使って呼び出し側の性質を証明しました。

| 確認したこと | 元の仕様 | 同点の規則を外した仕様 |
| --- | --- | --- |
| Pythonで実行中に条件に違反した入力 | 0件 | 0件 |
| 変更前の規則で求めた出力と異なる入力 | 0件 | 0件 |
| Rattleの通常ビルド | 成功 | 成功。元と同一のバイナリ |
| Rattleの証明 | 数値関数10個が通過 | `assign` と `best_split` で未解決のゴールが残った |

違いを確かめるには、**距離がともに5で、返り値が1** という組を考えるのが早いです。

元の仕様なら $5 < 5$ が必要なので、この組は認められません。変更後は $5 \leq 5$ でよく、認められます。実行すると決して返ってこない `1` が、仕様を読む限りは返ってきてもよくなりました。

`assign` の証明では、**`argmin2` の仕様が許すすべての返り値**を考える必要があります。同点で `1` を許すと、`assign` が約束している「同点なら `0`」をそこから導けません。

区間分けの実験では、実装が変わって境界の答えが変わりました。今回は実行結果が同じでも、呼び出し側が必要としている情報が仕様から抜け落ちました。どちらも証明は止まりますが、直す場所が違います。

:::details 同点のケースだけを手元で試す（約20行）

Linux x86-64で、上記のコミュニティ版の `cargo-rattle` を使います。`cargo-rattle new nearest_demo` を実行し、`nearest_demo/src/main.rt` を以下で置き換えます。生成された `proofs/Lib.antt` はそのままで構いません。

```rust:src/main.rt
#[total]
pub fn argmin2(left: u64, right: u64) -> u8
    ensures choice {
        (result ≤ 1) × (result ≡ 0 → left ≤ right)
                     × (result ≡ 1 → right < left)
    }
{
    if left <= right { 0 } else { 1 }
}

#[total]
pub fn tie(x: u64) -> u8
    ensures first { result ≡ 0 }
{
    argmin2(x, x)
}

#[unconfined]
fn main() {
    println!("{}", tie(5));
}
```

```bash
cd nearest_demo
cargo-rattle prove --offline
cargo-rattle status
./target/prove/bin/nearest_demo
```

`argmin2` と `tie` の2つが `proved` になり、実行結果は `0` です。

次に、`ensures choice` の中だけで `right < left` を `right ≤ left` に変えます。`if` の行は変えません。

```bash
cargo-rattle build --offline
./target/debug/nearest_demo
cargo-rattle prove --offline
```

通常ビルドの実行結果はやはり `0` です。ところが最後の証明では、呼び出し側の `tie` で `result ≡ 0` を示せなくなります。
:::

## 6. もう1つ、回帰木を追加するとしたら？

冒頭で登場した、もう1つの関数 `best_split` に戻ります。

分類に使った6つの値 $(0,0,9,6,6,6)$ を、今度は回帰の目的変数だと思ってください。各点を順に $a,b,c,d,e,f$ とします。特徴量が2つあり、片方では $a,b,c$ と $d,e,f$ に、もう片方では $a,c,e$ と $b,d,f$ に分かれるとします。各葉の予測値には、その葉の平均を使います。

| 候補 | 左の葉 | 右の葉 | 左右の平均の差の絶対値 | 残差平方和 |
| --- | --- | --- | ---: | ---: |
| 0 | $(0,0,9)$ | $(6,6,6)$ | 3 | 54 |
| 1 | $(0,9,6)$ | $(0,6,6)$ | 1 | 66 |

残差平方和が小さいのは候補0です。実はこの条件なら、左右の平均がどれだけ離れているかを比べるだけで選べます。

左右の平均を $m_L, m_R$、全体の平均を $m$ とします。左右とも3点なので $m=(m_L+m_R)/2$。分割による残差平方和の減少量は、

$$
\begin{aligned}
\Delta \mathrm{SSE}
&= 3(m_L-m)^2 + 3(m_R-m)^2 \\
&= \frac{3}{2}(m_L-m_R)^2
\end{aligned}
$$

です。そこで、`best_split` に求める性質を「左右の平均の差の絶対値が大きい候補を選ぶ。同点なら候補0を選ぶ」と書けます。

手元にあるのは、**小さい方**を選ぶ `argmin2` です。これを使って、大きい方を選べるでしょうか。

```rust:contractlab/src/main.rt（best_split の関数本体）
let first = separation(a, b, c, d, e, f);
let second = separation(a, c, e, b, d, f);
argmin2(second, first)
```

`separation` は左右の合計の差の絶対値を返します。平均の差の絶対値を3倍した値なので、候補0なら $9$、候補1なら $3$ です。

引数を逆順にして `argmin2(3, 9)` と呼べば、返り値は `0`。元の候補0が選ばれます。候補1の方が大きければ `1` が返ります。

ここで、5番目の $e$ だけを $6$ から $0$ に変えます。どちらの候補でも左の合計は $9$、右は $12$。呼び出しは `argmin2(3, 3)` になります。

残差平方和は同じです。ところが、2番目の点 $b$ は、候補0なら左の葉に入り、予測値は $3$。候補1なら右の葉に入り、予測値は $4$ です。**同点のときにどちらを選ぶかで、個々の点の予測値は変わります。**

これで、中心を選ぶ `assign` と、分割を選ぶ `best_split` の証明が同時に止まった理由が分かりました。片方は小さい方を、もう片方は大きい方を選びますが、どちらも同点では候補0を選ぶと約束していたからです。

Rattleで証明したのは、左右の合計の差の絶対値を正しく計算し、上の規則で候補を選ぶところまでです。残差平方和との関係は別に式を展開して確認しました。左右の件数が変わる分割どうしを比べるなら、件数による重みも必要になります。

## おわりに

今回、`argmin2` を使う側から見ると、`left <= right` の等号には2つの使い道がありました。実行時には、同点でどちらに進むかを決めます。証明時には、その振る舞いを事後条件に書いておくことで、別の関数でも「同点なら先頭」と言えるようになります。

数学の証明なら、一度示した性質に名前を付けて、次の証明で補題として使います。今回のようにRattleでいくつかの処理を組み合わせてみると、**実行時に呼び出している関数の事後条件が、そのまま補題の役割を果たしていました。**

新しい関数を追加するとき、まず呼び出す側に立って考えてみると、仕様に残すべき一行が見えてきます。

> この関数が返した値について、次の関数は何を当てにしているのか？

## 補足　IrisとWineで同じ答えになるか

最後に、整数の例から離れて、scikit-learn 1.8.0と出力を照合しました。IrisとWineをそれぞれ `StratifiedKFold(n_splits=5, shuffle=True, random_state=452)` で分け、全行を1回ずつテストに使いました。表は**出力が一致した件数 / 比較した件数**です。正解ラベルに対する精度は測っていません。

| 比較した出力 | Iris（150行・4列） | Wine（178行・13列） |
| --- | ---: | ---: |
| NearestCentroidのクラス | 150/150 | 178/178 |
| KMeansの固定した中心に対するクラスタ番号 | 150/150 | 178/178 |
| KNNImputerの補完値（各行1か所） | 150/150 | 178/178 |
| KBinsDiscretizerの等幅2区間の番号（全セル） | 600/600 | 2,314/2,314 |

分類とクラスタリングでは、scikit-learnで学習した中心を固定しました。補完ではテスト行ごとに1列だけ隠し、訓練データから近傍を1行選びました。この3つでは、多次元の距離をPython側で計算し、有限かつ非負の `float64` の距離を、大小関係を保つ `u64` のキーに変換しています。Rattleが担当したのは、その配列から最初の最小値の位置を選ぶ部分です。

区間分けでは、Irisは10倍、Wineは100万倍して整数に丸め、元の倍率で割ると元の値に戻ることを確認しました。そのうえで各列の訓練データの最小値と最大値の中点を境界にしました。表の比較相手は、元の浮動小数点のデータに対して `fit` したモデルです。

全部一致したので、整数について証明できれば浮動小数点でも安心でしょうか。たった3つの数で、答えが分かれます。

```python
from sklearn.preprocessing import KBinsDiscretizer

bins = KBinsDiscretizer(n_bins=2, strategy="uniform", encode="ordinal")
bins.fit([[0.1], [0.5]])
print(float(bins.bin_edges_[0][1]))  # 0.30000000000000004
print(int(bins.transform([[0.3]])[0, 0]))  # 0
```

整数の目盛りで $1$ と $5$ の中点を取れば $3$。境界なので、$3$ は右の区間に入ります。ところが、実験環境で計算した境界は `0.30000000000000004` でした。`0.3` はその少し手前にあるので、左の区間に入ります。

どちらも「境界以上なら右」を守っています。**境界そのものが、すでに違っていた**わけです。

今回の証明は、各整数関数に書いた条件についてのものです。Python側の距離計算や変換、入出力を担う `main`、モデルの学習全体は対象に含めていません。証明検査器や標準ライブラリについては、利用した版の[信頼の前提と既知の制約](https://github.com/rattle-foundation/rattle/blob/v0.1.0-preview.2/rattle/docs/THREAT_MODEL.md)も参照してください。
