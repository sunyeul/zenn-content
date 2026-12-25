# Rattle の実験を再現する

記事で使ったのは `mini` と `contractlab` です。前提は Linux x86-64（AVX2）と [Rattle コミュニティ版 v0.1.0-preview.2](https://github.com/rattle-foundation/rattle/releases/tag/v0.1.0-preview.2) です。配布物を展開して `cargo-rattle` のあるディレクトリを `PATH` に追加し、この README のある場所で実行してください。

| 章 | ソース | 証明の範囲 |
| --- | --- | --- |
| 1 | [mini](mini/src/main.rt) | `cap` の上限、入力の維持、上限超過時の値。ほかの小例も元の実験と同じ状態で収録 |
| 3・4・5 | [contractlab](contractlab/src/main.rt) | 各3点の合計、最近傍の選択、分類と1回の再割り当て、等分割の評価値の比較。3点の中央値は補足例 |
| 記事外 | [nearestlab](nearestlab/src/main.rt) | 空でない任意長の整数列で最初の最小値を選ぶ操作、整数の2候補での割り当て・補完・等幅ビニング |

## 正常な実装を調べる

```sh
(cd mini && cargo-rattle prove --offline -j 3 && ./target/prove/bin/mini)
(cd contractlab && cargo-rattle prove --offline -j 3 && cargo-rattle status)
(cd nearestlab && cargo-rattle prove --offline -j 3 && cargo-rattle status)
nearestlab/target/prove/bin/nearestlab min,8,3,5,3,9 imp,10,5,15,100,200 bin,10,0,10
```

最後のコマンドの答えは順に `1`、`100`、`1` です。配列の添字と区間番号は 0 から数えます。`nearest` の [事後条件](nearestlab/specs/Lib.antt)、[不変条件と終了の尺度](nearestlab/proofs/Invariants.antt)、[不変条件を保つ証明](nearestlab/proofs/Lib.antt) をあわせて読めます。

## 実装または仕様だけを変える

Python 3.12 で `python3 verify.py` を実行すると、[スクリプト](verify.py) が一時コピーごとに次の変更を加えて証明を試みます。意図した失敗も診断の内容まで検査します。

| 変更 | 元の実験結果 |
| --- | --- |
| `cap` が常に 0 を返し、上限だけを要求 | 証明成功 |
| 同じ実装に `keep` と `limit` を戻す | それぞれ 1 と 101 が反例 |
| `argmin2` の事後条件だけを緩め、同点で 1 を許す | 通常ビルドの実行ファイルは変更前と一致。証明は `assign` と `best_split` で失敗 |

共通の [Choice](contractlab/specs/Lib.antt) を書き換えると呼び出し側の要求まで変わるため、ここでは `argmin2` だけに緩めた条件を直接書きます。

## Iris と Wine で出力を照合する

`nearestlab` の証明ビルドを済ませ、Python 3.12 の仮想環境で実行します。

```sh
python3 -m pip install -r nearestlab/requirements.txt
export NEAREST_BIN="$PWD/nearestlab/target/prove/bin/nearestlab"
python3 nearestlab/compare.py
python3 nearestlab/boundaries.py
```

[比較実験](nearestlab/compare.py) では scikit-learn が学習し、[Python 側](nearestlab/nearest.py) が距離や整数キーを用意します。Rattle が受け取るのは整数です。各行の予測精度ではなく、二通りの計算の出力が一致した件数を数えます。[境界の例](nearestlab/boundaries.py) では、区間の端を 0.1 と 0.5 に取ると、浮動小数点で得た境界と 10 倍した整数で得た境界で 0.3 の所属が変わります。

証明にはコンパイラ、証明検査器、標準ライブラリの契約を信頼します。入出力を扱う `main`、Python の変換・学習処理、任意のサイズの群を扱う [Python 参照実装](../reference.py) は証明の対象外です。
