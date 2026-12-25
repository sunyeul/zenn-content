---
title: "Rattleで機械学習ライブラリを作ったら、どんな設計になるだろう？"
emoji: "📐"
type: "tech"
topics: ["rattle", "機械学習", "scikitlearn", "形式検証", "python"]
published: false
---

## 1. Rattleというプログラミング言語

### 1.1 Rattleとは

「100点を超えたら100点にする」。こんな関数を書いたとき、どんな点数を渡しても戻り値が100以下になることを、どう確かめますか。

最近、Anthropicが研究用に公開した [Rattle](https://github.com/anthropics/rattle) というプログラミング言語を知りました。Rustに似た構文で、関数の実装と、その関数が満たすべき数学的な性質を一緒に書けます。

Rattleでは、実装がその性質を満たすことを、AnTTという証明言語を使って検証します。まずは、点数の例で試してみます。

### 1.2 簡単な関数を実装してみる

80点なら80点、120点なら100点を返す関数を `cap` とします。

```rust
pub fn cap(x: u32) -> u32
    ensures bounds { result ≤ 100 }
    ensures keep   { x ≤ 100 → result ≡ x }
    ensures limit  { 100 < x → result ≡ 100 }
{
    if x > 100 { 100 } else { x }
}
```

点数を調整するのは、最後の `if` の1行です。引数と戻り値の型 `u32` は、符号なしの32ビット整数を表します。

その上の `ensures` に、関数が値を返すときに成り立つべき条件（事後条件）を書きます。`result` は戻り値、`≡` は「等しい」、`→` は「ならば」と読みます。

| 事後条件 | 何を保証するか |
| --- | --- |
| `bounds` | 戻り値は100以下になる |
| `keep` | 入力が100以下なら、その値をそのまま返す |
| `limit` | 入力が100を超えたら、100を返す |

今回使ったのは、コミュニティが開発を続けている[フォーク版](https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2)です。通常のビルドとは別に `cargo-rattle prove` で証明を検査します。実験用プロジェクト `mini` で実行すると、証明が通りました。

```console
$ cargo-rattle prove --offline -j 3
    Proved `mini` (5 steps, 22.6s)
```

実際のソースでは、関数の直前に `#[total]` を付けて、必ず処理が終了し、パニックも起こさないことを求めています。

では、三つの事後条件を残したまま、全員に0点を付けたらどうなるでしょうか。

```diff
-    if x > 100 { 100 } else { x }
+    0
```

同じコマンドを実行すると、二つのエラーが出ました。読みやすいようにログを改行しています。

```text
error: `cap` has goals that its tactic doesn't prove
    goal returns-clause-keep, line 8 : ⟦x ≤ 100 → result ≡ x⟧
        where x = args.x, result = 0
    goal returns-clause-limit, line 8 : ⟦100 < x → result ≡ 100⟧
        where x = args.x, result = 0
```

80点を渡しても0点になるので `keep` を、120点を渡しても0点になるので `limit` を満たしません。

では、全員0点のまま、事後条件を `bounds` 一つに絞るとどうでしょう。今度は証明が通りました。0点でも「100点以下」という約束は守っているからです。

### 1.3 一つの関数定義に実装と数学的な仕様が共存する

元の `cap` に戻って、関数の定義を色分けしてみました。

![cap の引数と戻り値の型を灰色、三つの事後条件を青、点数を調整する if 式を緑で示したコード](/images/rattle-ml-library/fig01.png)
*図1　Rattleの関数定義*

緑の `if` は点数をどう調整するかを、青の `ensures` は調整後の点数が満たすべき条件を表しています。元の `cap` では、どの `u32` の値を渡しても、戻り値が三つの条件をすべて満たすことを証明できました。

**実行コードと数学的な仕様が、一つの関数定義の中に共存している。** 私がRattleを見て、いちばん面白いと感じたのはこの点です。

## 2. データサイエンティストとして思いついたこと

今度は、`cap` を呼び出す側に立ってみます。2科目の点数をそれぞれ `cap` で調整してから足すとき、合計が200点以下だと示すには、何がわかればよいでしょうか。

どちらの点数も100以下だから、足しても200以下。これで十分です。`cap` の中で `if` のどちらの分岐を通ったかは、考えずに済みました。

このとき使ったのが、1章で証明した `bounds` です。Rattleでは、[呼び出した関数の事後条件を、呼び出し元の証明に使えます](https://github.com/rattle-foundation/rattle/blob/v0.1.0-preview.2/rattle/docs/REFERENCE.md#contracts)。

こうやって一度示したことを次の証明で使うのは、数学で**補題**を使うときとよく似ています。

```mermaid
flowchart BT
  accDescr: 補題AとBから導いた補題Cを、定理1と定理2の証明で使う
  A["補題 A"] --> C["補題 C"]
  B["補題 B"] --> C
  C --> F["定理 1"]
  C --> G["定理 2"]
  classDef dist fill:#e9eff6,stroke:#859ab6,color:#1e3753
  classDef pick fill:#f9e2ef,stroke:#bc6498,color:#84285e
  classDef near fill:#dfedff,stroke:#5d8bd5,color:#134681
  classDef dark fill:#25405d,stroke:#91adca,color:#ffffff
  class A dist
  class B pick
  class C near
  class F,G dark
```

*図2　数学における定理と補題の関係*

図2では、補題AとBから一度Cを導いておけば、二つの定理の証明でCを使うたびに同じ議論を繰り返さずに済みます。

ここで、データサイエンティストとして日々使っている機械学習ライブラリのことが頭に浮かびました。

機械学習のアルゴリズムの多くは、数学や統計学の理論に基づいています。例えばscikit-learnでは、そうしたアルゴリズムをモデルごとにクラスにまとめ、共通のメソッドで使えるようにしています。

では、自分でその中身を実装するなら、どこで関数を切り出すでしょうか。

同じ計算が何度も出てくると、そこを関数にまとめたくなります。Rattleなら、**違うアルゴリズムの証明に同じ議論が何度も出てくるところ**も、関数を切り出す候補になりそうです。

その議論を一つの補題にまとめ、対応する計算を関数に切り出す。`cap` の `bounds` のように、補題の結論をその関数の `ensures` に書いて、実装がそれを満たすことを証明しておきます。

**関数を再利用するとき、その関数の正しさの証明も一緒に再利用できるでしょうか。**

## 3. 数学的な仕様から機械学習ライブラリを設計してみる

### 3.1 普段使っているscikit-learnの設計

まずは、scikit-learnでおなじみの二つのモデルを、利用者の側から眺めてみます。分類に使う [NearestCentroid](https://scikit-learn.org/1.8/modules/generated/sklearn.neighbors.NearestCentroid.html) と、クラスタリングに使う [KMeans](https://scikit-learn.org/1.8/modules/generated/sklearn.cluster.KMeans.html) です。

```mermaid
flowchart TD
  accDescr: NearestCentroidはfitに正解ラベルも渡す。どちらもfitで学習し、predictで新しい点の所属を求める
  API["共通の API　fit / predict"] --> N["NearestCentroid"]
  API --> K["KMeans"]
  N --> NF["fit(X, y)"] --> NP["predict(X_new) → クラス"]
  K --> KF["fit(X)"] --> KP["predict(X_new) → クラスタ"]
  classDef dark fill:#25405d,stroke:#91adca,color:#ffffff
  classDef cls fill:#fff0c8,stroke:#cb902f,color:#764009
  classDef km fill:#eee9ff,stroke:#9574db,color:#503091
  class API dark
  class N,NF,NP cls
  class K,KF,KP km
```

*図3　scikit-learnの利用者から見た二つのモデル*

学習時に正解ラベル `y` を渡すのは分類のほうだけですが、どちらも学習には `fit`、新しい点の所属を求めるには `predict` を使います。こうした[共通のインターフェース](https://scikit-learn.org/stable/developers/develop.html)のおかげで、初めて使うモデルでも呼び出し方の見当がつきます。

ここからは、この使い勝手を念頭に置いて、自分で小さなライブラリを設計してみます。二つのモデルの正しさを示そうとすると、どこで同じ議論が出てくるでしょうか。

### 3.2 二つのアルゴリズムの正しさを考えてみる

NearestCentroidでは `predict` による分類を、K-meansでは `fit` の途中で行う1回の再割り当てを取り上げます。どちらにも、次の一次元のデータを使います。

| グループ | データ | 平均 |
| --- | --- | ---: |
| 0 | 1, 4, 10 | 5 |
| 1 | 8, 17, 20 | 15 |

**NearestCentroid** では、グループの番号が正解ラベルです。新しい点 `8` から二つのクラスの中心までの距離は、それぞれ3と7。近いほうのクラス0に分類します。ここではユークリッド距離を使い、クラスの事前確率は等しく、重心の縮小は行いません。

**K-means** では、グループの番号は現時点での割り当てです。中心を5と15に更新すると、クラスタ1にいた `8` は、先ほどと同じ理由でクラスタ0に移ります。

では、どちらの中心からも距離が5の `10` はどうしましょう。今回は、分類でも再割り当てでも、等距離なら0を選ぶことにします。

### 3.3 共通する補題を切り出してみる

分類を `classify`、1回の再割り当てを `lloyd` という関数にします。どちらでも、距離を求める `gap` と、小さいほうを選ぶ `argmin2` を使います。この二つについて、次のことを証明しておきます。

- **補題A**　`gap(u, v)` は、差の絶対値 $|u-v|$ を返す。
- **補題B**　`argmin2(a, b)` は、$a \le b$ なら0、それ以外なら1を返す。

点 `8` について、`classify` がなぜ近い中心を選べるのか、順にたどってみます。補題Aから、`gap` が返す二つの値は中心までの距離3と7です。補題Bから、`argmin2(3, 7)` は0を返します。したがって、選ばれたのは距離が小さいほうの中心です。

`lloyd` が点 `8` をクラスタ0に移す理由を書こうとすると、今の説明がそのまま使えます。点が `10` なら、どちらでも補題Aから距離が5と5、補題Bから答えは0です。

**繰り返しているのは、AとBを組み合わせて「近い中心を選べる」と示すところです。** そこで、この部分を `assign` という関数に切り出し、任意の点と二つの中心について、次のことを一度だけ証明します。

> **補題C**　`assign` は、近いほうの中心の番号を返す。等距離なら0を返す。

図4では、点を $x$、二つの中心を $\mu_0, \mu_1$、それぞれの中心までの距離を $d_0, d_1$、選ばれた番号を $r$ とします。

```mermaid
flowchart LR
  accDescr: 左右ともgapとargmin2について補題AとBを証明済み。左では分類と再割り当てのそれぞれでAとBから近い中心を選ぶことを示す。右ではこの議論をassignの補題Cにまとめ、近い中心を選び等距離なら0を返すという結論を両方の証明で使う。
  subgraph pre["変更前　各モデルでAとBを組み合わせる"]
    direction BT
    X0["`**gap(u, v)**
u ≥ v なら u − v
それ以外は v − u`"] -->|Rattleで証明| A0["`**補題A　gap**
差の絶対値
∣u − v∣`"]
    Y0["`**argmin2(a, b)**
a ≤ b なら 0
それ以外は 1`"] -->|Rattleで証明| B0["`**補題B　argmin2**
小さい方の番号
同点なら 0`"]
    A0 -->|絶対差| C0["`**分類で A＋B**
近い中心を選ぶ
等距離なら 0`"]
    B0 --> C0
    A0 --> C1["`**再割り当てで A＋B**
近い中心を選ぶ
等距離なら 0`"]
    B0 -->|同点なら 0| C1
    C0 -->|新しい点に適用| F0["`**classify**
新しい点を分類`"]
    C1 -->|各点に適用| G0["`**lloyd**
6点を再割り当て`"]
  end
  subgraph post["変更後　AとBから補題Cを一度だけ導く"]
    direction BT
    X["`**gap(u, v)**
u ≥ v なら u − v
それ以外は v − u`"] -->|Rattleで証明| A["`**補題A　gap**
差の絶対値
∣u − v∣`"]
    Y["`**argmin2(a, b)**
a ≤ b なら 0
それ以外は 1`"] -->|Rattleで証明| B["`**補題B　argmin2**
小さい方の番号
同点なら 0`"]
    A -->|"`**戻り値 dᵢ**
dᵢ = ∣x − μᵢ∣`"| C["`**補題C　assign**
近い中心を選ぶ
等距離なら 0`"]
    B -->|"`**戻り値 r ∈ {0, 1}**
r = 0 ⇔ d₀ ≤ d₁`"| C
    C -->|"`r は最近傍の番号
同点なら r = 0`"| F["`**classify**
新しい点を分類`"]
    C -->|"`r は最近傍の番号
同点なら r = 0`"| G["`**lloyd**
6点を再割り当て`"]
  end
  pre ~~~ post
  style pre fill:transparent,stroke:#859ab6
  style post fill:transparent,stroke:#859ab6
  %% A・BからCを導き、Cを二つの証明で使う
  linkStyle 10 stroke:#859ab6,stroke-width:2px
  linkStyle 11 stroke:#bc6498,stroke-width:2px
  linkStyle 12,13 stroke:#548ee1,stroke-width:2.5px
  classDef calc fill:#25405d,stroke:#91adca,color:#fff
  class X0,X,Y0,Y calc
  style C stroke:#4786e3,stroke-width:3px
  classDef dist fill:#e9eff6,stroke:#859ab6,color:#1e3753
  classDef pick fill:#f9e2ef,stroke:#bc6498,color:#84285e
  classDef near fill:#dfedff,stroke:#5d8bd5,color:#134681
  classDef cls fill:#fff0c8,stroke:#cb902f,color:#764009
  classDef km fill:#eee9ff,stroke:#9574db,color:#503091
  class A0,A dist
  class B0,B pick
  class C near
  class C0,F0,F cls
  class C1,G0,G km
```

*図4　左右とも補題AとBは共通。右では、AとBから導いたCも共有する*

右の設計では、`classify` は新しい点に、`lloyd` は手元の6点に、補題Cを適用します。どちらも、AとBから「近い中心を選べる」と導き直す必要はありません。**図2で見た補題の積み上げ方が、関数の分け方に表れました。**

右の矢印に書いたのは、呼び出し元の証明に使える戻り値の性質です。例えば、BからCへの矢印の `r = 0 ⇔ d₀ ≤ d₁` からは、距離が等しければ必ず0が返るとわかります。

ここまで、二つの中心はすでにわかっているものとしてきました。では、その中心が各グループの平均になっていることは、どう示せばよいでしょうか。

### 3.4 Rattleで補題を実装してみる

各グループには3点ずつあるので、平均は合計を3で割った値です。割り切れない場合も整数で扱えるように、合計をそのまま「中心の3倍」として使います。ここで、もう一つ補題を用意します。

> **補題D**　`fit_groups` は、二つのグループについて、それぞれに属する3点の合計を返す。

点の座標も3倍すれば、中心までの距離はどちらも3倍になり、大小関係も同点も変わりません。図5の `p` と `q` が各組の合計、`g₀` と `g₁` が3倍した距離です。

```mermaid
flowchart BT
  accDescr: gapの戻り値は点の座標の3倍と各組の合計との差の絶対値。argmin2の戻り値は0か1で、最初の値がもう一方以下のときに限り0になる。この二つからassignが近い中心の番号を返し、等距離なら0を返すことを導く。fit_groupsが各組の3点の合計を返すことと合わせて、分類と再割り当ての正しさを示す。
  A["`**補題A　gap**
差の絶対値を返す`"] -->|"`g₀ = ∣3x − p∣
g₁ = ∣3x − q∣`"| C["`**補題C　assign**
近い中心の番号を返す
等距離なら 0`"]
  B["`**補題B　argmin2**
小さい方の番号を返す
同点なら 0`"] -->|"`r ∈ {0, 1}
r = 0 ⇔ g₀ ≤ g₁`"| C
  C --->|"`r は最近傍の番号
同点なら r = 0`"| F["`**classify　C＋D**
新しい点を最も近い
クラスに分類する`"]
  D["`**補題D　fit_groups**
各組の合計を返す`"] --->|"`p = a + b + c
q = d + e + f`"| F
  C --->|"`r は最近傍の番号
同点なら r = 0`"| G["`**lloyd　C＋D**
各点を最も近い
クラスタに割り当てる`"]
  D --->|"`p = a + b + c
q = d + e + f`"| G
  %% 補題CとDを同じ高さに並べる
  B ~~~ D
  classDef dist fill:#e9eff6,stroke:#859ab6,color:#1e3753
  classDef pick fill:#f9e2ef,stroke:#bc6498,color:#84285e
  classDef near fill:#dfedff,stroke:#5d8bd5,color:#134681
  classDef center fill:#def5e9,stroke:#279170,color:#095e4c
  classDef cls fill:#fff0c8,stroke:#cb902f,color:#764009
  classDef km fill:#eee9ff,stroke:#9574db,color:#503091
  class A dist
  class B pick
  class C near
  class D center
  class F cls
  class G km
  linkStyle 0 stroke:#859ab6,stroke-width:2px
  linkStyle 1 stroke:#bc6498,stroke-width:2px
  linkStyle 2,4 stroke:#548ee1,stroke-width:2px
  linkStyle 3,5 stroke:#279170,stroke-width:2px
```

*図5　矢印は、Rattleで証明した戻り値の性質を、どの関数の証明で使うかを表す*

1章の `cap` と同じように、補題の結論を `ensures` に書き、`cargo-rattle prove` で証明を検査します。まずは補題AとBです。

```rust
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

`dist` は差の絶対値、`Choice` は「小さいほうの番号を返し、同点なら0を返す」という条件です。この二つを使って、補題Cに対応する `assign` を書きます。

```rust
#[total]
pub fn assign(x: u32, p: u64, q: u64) -> u8
    ensures nearest { specs.Nearest x p q result }
{
    let t = (x as u64) * 3;
    argmin2(gap(t, p), gap(t, q))
}
```

点 `10` なら、`assign(10, 15, 45)` が呼ぶのは `argmin2(15, 15)` です。

`Nearest` は「近いほうの中心の番号を返し、等距離なら0を返す」という補題Cの結論です。呼び出し元の事後条件にも、同じ `Nearest` が出てきます。

```rust
// classify の事後条件
ensures nearest { specs.Nearest x (a + b + c) (d + e + f) result }

// lloyd の事後条件（6点のうち最初の1点）
ensures a_label { specs.Nearest a (a + b + c) (d + e + f) result.0 }
```

`classify` では、`fit_groups` が返した `p` と `q` に補題Dを使います。`assign` の事後条件にある `p` を `a + b + c` に、`q` を `d + e + f` に置き換えると、ちょうど `classify` の `ensures` になります。

`lloyd` でも、点 `x` を手元の6点に一つずつ置き換えれば、同じ議論が使えます。

**どちらの証明でも、`gap` の引き算や `argmin2` の分岐まで戻る必要はありません。**

:::details 数学の補題とRattleの仕様の対応、呼び出し側のコード

| 数学 | Rattle |
| --- | --- |
| 補題の仮定 | 呼び出し側が満たす事前条件 `requires` |
| 示したい命題 | 戻り値が満たすべき事後条件 `ensures` |
| 補題を使う | 呼び出した関数の証明済みの事後条件を使う |

今回の実験用プロジェクト `contractlab` では、`Choice` と `Nearest` を次のように定義しました。

```text
Choice a b i = (i ≤ 1) × (i ≡ 0 → a ≤ b) × (i ≡ 1 → b < a)
Nearest x p q i = Choice (dist (3 * x) p) (dist (3 * x) q) i
```

`×` でつないだ三つの条件がすべて成り立つことを求めています。`classify` の本体は次の2行です。

```rust
let (p, q) = fit_groups(a, b, c, d, e, f);
assign(x, p, q)
```

`lloyd` は、6点の割り当てがすべて済むまで同じ中心を使います。

```rust
let (p, q) = fit_groups(a, b, c, d, e, f);
(assign(a, p, q), assign(b, p, q), assign(c, p, q),
 assign(d, p, q), assign(e, p, q), assign(f, p, q))
```

各グループに3点ずつ、入力は `u32` という条件で、各組の合計の計算と最近傍の選択を検証しました。クラスタの初期化や収束、空クラスタの扱いは対象外です。

:::

## 4. 補題を切り出すと、アルゴリズムの追加はどう変わる？

回帰木には、近い中心を探す処理が出てきません。それでも、図5の補題を使えるでしょうか。今度は、追加する関数の戻り値に何を保証したいか、というところから考えてみます。

### 4.1 回帰木の分割で何を保証したいか

回帰木の学習から、二つの分割候補のうち残差平方和（SSE）が小さいほうを選ぶ処理を取り出し、`best_split` という関数にします。

同じ6点を左右の葉に3点ずつ分け、各葉で目的変数の平均を予測値にします。表の数値は目的変数の値です。各点の値と予測値の差を二乗し、6点分を足すとSSEになります。

| 候補 | 左の葉 | 右の葉 | 左右の平均 | SSE |
| --- | --- | --- | --- | ---: |
| 0 | 0, 0, 3 | 1, 6, 2 | 1, 3 | 20 |
| 1 | 0, 3, 6 | 0, 1, 2 | 3, 1 | 20 |

どちらもSSEは20です。今回も、同点なら候補0を選ぶことにします。

同じ6点を3点ずつに分けるとき、**左右の葉の合計の差が大きいほど、SSEは小さくなります**。ここでいう差は絶対値です（理由は4.3節の末尾にまとめました）。

この差を候補0では `first`、候補1では `second` とすると、`best_split` に求めるのは「`first ≥ second` なら0、それ以外なら1を返す」ことです。

### 4.2 ほしい保証から既存の補題までさかのぼる

3章の `argmin2` は、小さいほうを選ぶ関数でした。今度は大きいほうを選びたいので、別の関数が要りそうです。

図6の右上にある `best_split` から、矢印を逆にたどってみます。オレンジの箱が、今回追加する関数です。

```mermaid
flowchart BT
  accDescr: 分類と再割り当ては補題CとDを使う。回帰木では補題Dで左右の合計、補題Aでその差の絶対値を求められることから、分割候補一つを評価する補題Eを導く。Eを両候補に適用し、補題Bを使って差の大きい候補を選び、同点なら0を返す。
  A["`**補題A　gap**
差の絶対値を返す`"] --->|"`g₀ = ∣3x − p∣
g₁ = ∣3x − q∣`"| C["`**補題C　assign**
近い中心の番号を返す
等距離なら 0`"]
  B["`**補題B　argmin2**
小さい方の番号を返す
同点なら 0`"] --->|"`r ∈ {0, 1}
r = 0 ⇔ g₀ ≤ g₁`"| C
  C ---->|"`r は最近傍の番号
同点なら r = 0`"| F["`**classify　C＋D**
新しい点を最も近い
クラスに分類する`"]
  D["`**補題D　fit_groups**
各組の合計を返す`"] ---->|"`p = a + b + c
q = d + e + f`"| F
  C ---->|"`r は最近傍の番号
同点なら r = 0`"| G["`**lloyd　C＋D**
各点を最も近い
クラスタに割り当てる`"]
  D ---->|"`p = a + b + c
q = d + e + f`"| G
  %% 補題CとDを同じ高さに並べる
  B ~~~~ D
  A ----->|"戻り値 = ∣p − q∣"| S["`**補題E　separation**
左右の合計の差の
絶対値を返す`"]
  D --->|"`p = 左の和
q = 右の和`"| S
  S -->|"`first = 候補0の絶対差
second = 候補1の絶対差`"| H["`**best_split　E＋B**
差の大きい候補を選ぶ
同点なら 0`"]
  B ------>|"`r ∈ {0, 1}
r = 0 ⇔ second ≤ first`"| H
  classDef dist fill:#e9eff6,stroke:#859ab6,color:#1e3753
  classDef pick fill:#f9e2ef,stroke:#bc6498,color:#84285e
  classDef near fill:#dfedff,stroke:#5d8bd5,color:#134681
  classDef center fill:#def5e9,stroke:#279170,color:#095e4c
  classDef cls fill:#fff0c8,stroke:#cb902f,color:#764009
  classDef km fill:#eee9ff,stroke:#9574db,color:#503091
  classDef added fill:#ffe7d7,stroke:#d9772a,color:#8b380c
  class A dist
  class B pick
  class C near
  class D center
  class F cls
  class G km
  class S,H added
  linkStyle 0 stroke:#859ab6,stroke-width:2px
  linkStyle 1 stroke:#bc6498,stroke-width:2px
  linkStyle 2,4 stroke:#548ee1,stroke-width:2px
  linkStyle 3,5 stroke:#279170,stroke-width:2px
  %% 回帰木の証明で使う4本をオレンジで示す
  linkStyle 8 interpolate stepAfter stroke:#db803b,stroke-width:2px
  linkStyle 9,10 stroke:#db803b,stroke-width:2px
  linkStyle 7 interpolate stepBefore stroke:#db803b,stroke-width:2px
```

*図6　補題AとDからEを導き、EとBを使って分割候補を選ぶ*

まず、補題Bからの矢印です。候補0を選ぶ条件 `first ≥ second` を、左右を入れ替えて書き直します。

> `second ≤ first` なら0を返し、それ以外なら1を返す。

これは `argmin2(second, first)` の保証とぴったり一致します。**補題Bを使える形に書き直すと、引数の順番まで決まりました。**

もう一方の矢印をたどると、`first` と `second` がそれぞれの分割で「左右の合計の差の絶対値」になっていることを示す必要があります。候補によって変わるのは、左右の葉にどの点が入るかだけです。

そこで、候補一つ分の計算を `separation` に切り出し、両方の候補に使える補題を立てます。

> **補題E**　`separation` は、左の葉の合計と右の葉の合計の差を絶対値で返す。

### 4.3 補題を組み合わせて二つの関数の正しさを示す

3章で「中心の3倍」として使った `fit_groups` の戻り値を、今度はそのまま**左右の葉の合計**として使えます。

```rust
#[total]
pub fn separation(a: u32, b: u32, c: u32, d: u32, e: u32, f: u32) -> u64
    ensures exact { result ≡ specs.dist (a + b + c) (d + e + f) }
{
    let (p, q) = fit_groups(a, b, c, d, e, f);
    gap(p, q)
}
```

補題Dから `p = a + b + c`、`q = d + e + f`。補題Aから `gap(p, q)` の戻り値は `|p − q|` です。代入すると、上の `ensures exact`、つまり補題Eの結論が得られます。

`best_split` の本体は次の3行です。

```rust
let first = separation(a, b, c, d, e, f);
let second = separation(a, c, e, b, d, f);
argmin2(second, first)
```

最初の2行で、補題Eをそれぞれの候補に適用します。最後の行で補題Bを使えば、同点の扱いを含めて `best_split` の事後条件 `selection` を示せます。

表の例では、左右の合計は候補0が3と9、候補1が9と3です。最後の呼び出しは `argmin2(6, 6)` なので、選ばれるのは候補0です。

Rattleで証明したのは、左右の合計の差の絶対値を求め、その大小と同点の規則に従って候補を選ぶところまでです。平均が二乗誤差の和を最小にすることと、次のSSEの恒等式は、別途SymPyで確かめました。

:::details 3点ずつに分けると、なぜ合計の差で比べられるのか

6点の目的変数を $y_1,\ldots,y_6$、左右の葉の合計を $L, R$ とします。各葉で平均を予測値にして二乗誤差を展開すると、次のようになります。

$$
\begin{aligned}
\mathrm{SSE}
&= \sum_{i=1}^6 y_i^2 - \frac{L^2+R^2}{3} \\
&= \sum_{i=1}^6 y_i^2 - \frac{(L+R)^2+(L-R)^2}{6}
\end{aligned}
$$

同じ6点なら、分け方を変えても平方和と合計 $L+R$ は変わりません。したがって、$|L-R|$ が大きいほどSSEは小さくなります。この式は左右とも3点の場合に限っています。

:::

### 4.4 リファクタリングの前後で実装と証明を比べる

図4と同じように、切り出す前と後で、使える補題をそろえて比べてみます。どちらの設計でも、A・B・Dは証明済みです。

| | 候補ごとに直接計算する場合 | `separation` を切り出した場合 |
| --- | --- | --- |
| 候補の評価 | 候補ごとに `fit_groups` と `gap` を組み合わせる | 各候補を `separation` に渡す |
| 評価値が正しい根拠 | 候補ごとにDとAから導く | DとAから一度だけEを証明し、両方に使う |
| 候補の選択 | `argmin2(second, first)` にBを使う | 同じ |

3章で切り出した「近い中心を選ぶ」という補題Cは、回帰木では使いませんでした。ところが、**Cの証明に使った補題Bは、回帰木でもそのまま使えました。** Bには、中心も距離も出てこないからです。

## 5. Pythonでもできるのでは？

### 5.1 Pythonでも同じ構成にできる

ここまでと同じ単位で関数を切り出すことは、Pythonでもできます。例えば、3章の `assign` はこう書けます。

```python
def gap(x, y):
    return abs(x - y)


def argmin2(left, right):
    return 0 if left <= right else 1


def assign(x, p, q):
    return argmin2(gap(3 * x, p), gap(3 * x, q))
```

関数を再利用していることは、コードを見ればわかります。では、2章で考えたように、**その関数について証明したことも、呼び出し元で使われている**と確かめるにはどうすればよいでしょうか。

図6で、補題Bから `assign` と `best_split` に伸びる2本の矢印に注目します。どちらの証明でも「同点なら0」を使っているなら、Bからその保証だけを外すと、何が起きるでしょうか。

### 5.2 実装を変えずに数学的な仕様だけを変えてみる

1章では `cap` の仕様を残して実装を変えました。今度は逆に、`argmin2` の `if` はそのままにして、1を返してよい条件だけを緩めます。

```diff
- result ≡ 1 → right < left
+ result ≡ 1 → right ≤ left
```

これで、同点のときは1を返しても仕様を満たします。実装はこれまでどおり0を返します。

共通の定義 `Choice` を変えると、呼び出し元が満たすべき条件まで緩んでしまいます。そこで `Choice` はそのままにして、`argmin2` の `ensures` にだけ変更後の条件を直接書きました。

### 5.3 関数の仕様はどこで利用されているのか

まず、Pythonで `assign` の戻り値を調べました。各組3点ずつと新しい1点、計7点の値をそれぞれ0〜3の範囲で変えると、入力は $4^7=16{,}384$ 通りです。`assign` がそのまま返す `argmin2` の結果は、全件で変更前と変更後の両方の条件を満たしました。同点になった2,792件では、すべて0が返りました。

次に、Rattleで通常のビルドと `cargo-rattle prove` をそれぞれ実行しました。

| 確認したもの | 変更前 | 変更後 |
| --- | :---: | :---: |
| Rattleの通常ビルド | 成功 | 成功 |
| Rattleの実行ファイル | 比較元 | バイト単位で同一 |
| `assign` の事後条件 `nearest` の証明 | 成功 | 失敗 |
| `best_split` の事後条件 `selection` の証明 | 成功 | 失敗 |

**実行ファイルは1バイトも変わらなかったのに、二つの証明が通らなくなりました。**

```mermaid
flowchart BT
  accDescr: argmin2で同点のときに1を許すと、呼び出し元のassignとbest_splitの証明が通らなくなる
  B["B　argmin2　同点なら0か1"] --> C["C　assign"]
  B --> H["best_split"]
  C --> X["nearest の証明に失敗"]
  H --> Y["selection の証明に失敗"]
  classDef pick fill:#f9e2ef,stroke:#bc6498,color:#84285e
  classDef near fill:#dfedff,stroke:#5d8bd5,color:#134681
  classDef added fill:#ffe7d7,stroke:#d9772a,color:#8b380c
  classDef fail fill:#ffe5e6,stroke:#dc6474,color:#952436
  class B pick
  class C near
  class H added
  class X,Y fail
```

*図7　補題Bから「同点なら0」を外すと、どこで証明が止まるか*

- 3章の `assign` では、点 `10` を中心0に割り当てるために、`argmin2(15, 15)` が0を返すことが必要です。
- 4章の `best_split` では、候補0を選ぶために、`argmin2(6, 6)` が0を返すことが必要です。

どちらの呼び出しでも、変更後の事後条件だけを見ると、戻り値が1の可能性を排除できません。**実行すれば同点では必ず0が返るのに、呼び出し元ではそれを証明できなくなったのです。**

2章の問いに対する、今回の答えは「はい」です。`argmin2` で一度証明した「同点なら0」を、距離を比べるときにも、分割を選ぶときにも、補題として使っていました。

Pythonでも同じ1行を関数に切り出せます。Rattleでは、その1行のすぐ上に書いた `ensures` が、次の証明の根拠になります。これが、私にとって、証明の単位に合わせて関数を切り出す理由になりました。

[Rattleのソースと証明](https://github.com/sunyeul/zenn-content/tree/main/examples/rattle-ml-library/rattle)・[Pythonの参照実装と再現手順](https://github.com/sunyeul/zenn-content/tree/main/examples/rattle-ml-library)

## 6. Rattleを使ってみて

### 6.1 数学的な性質をコードとして残せること

最後に、1章の `cap` と、2章で考えた2科目の合計に戻ります。

![capは実行時に調整後の点数を返し、検証時には戻り値が満たす三つの条件を呼び出し側に提供する](/images/rattle-ml-library/fig14.png)
*図8　一つの関数が持つ二つの役割*

合計が200点以下だと示すには `bounds` 一つで十分でした。でも、80点と120点を調整した合計が180点になることは、`bounds` だけでは示せません。全員0点でも満たせる条件だからです。

`keep` から80点はそのまま、`limit` から120点は100点になるとわかって、初めて180点と言えます。

### 6.2 実際に使ってみて難しかったこと

難しかったのは、`ensures` にどこまで書くかを決めることでした。

`argmin2` の実装を見れば、同点なら0を返すことはすぐにわかります。ところが、その一言を仕様から落とすと、呼び出す側で困ります。何を保証しておくとよいかは、**その先で何を証明したいか**によって変わります。

今回扱ったのは、一次元の整数を3点ずつ2組に分けた例です。多次元の浮動小数点データを使った学習全体の正しさまでは示していません。

### 6.3 数学的な性質を単位としたライブラリ

Rattleで機械学習ライブラリを作るなら、利用者には、いつもの `fit` と `predict` が見えてほしい。中を開けると、図2で見たように、小さな補題を組み合わせて次の補題を導く構成になっている。図6を眺めていると、そんな設計が思い浮かびます。

`cap` を初めて見たときに面白いと思ったのは、実行コードと数学的な仕様を一緒に書けることでした。実際に使ってみると、同じ関数に二つの使い道がありました。

**実行するときは、関数が返す値を使う。証明するときは、その値について証明したことを補題として使う。**
