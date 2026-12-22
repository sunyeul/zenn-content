# Article Design Patterns

Pick the pattern that matches the article’s role. The outlines are starting points: rename, merge, or drop headings so they state this article’s own questions.

## Outline Depth

If a flat `##` outline contains adjacent sections that are really stages of one larger flow, group that flow under one `##` and demote the stages to `###`. Use `####` for small repeated details such as one before/after example, one trace attribute group, one caveat, or one command output summary. Keep optional omake, beyond-MVP, or exploratory sections near the conclusion when they would otherwise interrupt the main argument.

## Default: Issue-Driven Technical Post

Use this for most build/tooling/adoption posts, especially when the article could otherwise become "I added X." The main value is solving an operational, explanation, observability, reliability, or decision-making problem.

```markdown
## はじめに
## 困っていたこと
### 具体例: 導入前は何がつらかったか
### 欲しかったもの
## 導入後に何が変わったか
### Before
### After
### 変わらなかったもの
## 実装は最小限にした
### 設計方針
### 実装した範囲
### あえてやらなかったこと
## 検証したこと
### 確認できたこと
### まだ言えないこと
## 分かったこと
## 注意点
## まとめ
```

Make the central issue explicit before naming the tool. Prefer framing like "the evidence exists, but the decision flow is hard to reconstruct" over "added a tool." Include a small before/after table when it clarifies the benefit. Use implementation details to explain tradeoffs, not as the main story.

Before finalizing an issue-driven outline or draft, check that the article answers:

- Why would the reader care before they know the implementation?
- What was painful, invisible, slow, risky, or hard to explain before?
- What changed after the intervention, in one concrete before/after example?
- What can the chosen tool reveal that was previously only reconstructed manually?
- Is the implementation section serving the issue, rather than becoming the protagonist?
- Are limits and non-goals clear enough to avoid overclaiming?

## Issue-Driven AI Agent / Experiment Post

Use this when writing about AI-agent workflows, skill improvement, evaluations, traces, or harnesses. Show role boundaries and evidence early so the reader can tell what was actually verified.

```markdown
## はじめに
## 何を「改善した気がする」で済ませたくなかったのか
## 導入前の状態
### 見えなかったもの
### 判断しづらかったもの
## 今回欲しかった観測・証拠
### artifact で残したいもの
### trace で見たいもの
## やったこと
### 変更した範囲
### 変更しなかった範囲
## 導入後に確認できたこと
### artifact で確認したこと
### trace で確認したこと
## まだ言えないこと
## まとめ
```

Separate evidence from interpretation. For example, artifacts may prove what remained, while traces may show how a decision flow progressed. Do not let the tool imply stronger claims than the artifacts support.

## Paper-Inspired Project

Use this when the post starts from a paper but the main value is the user's experiment.

```markdown
## はじめに
## 論文のざっくりした話
### この記事で拾う範囲
### 深追いしない範囲
## そこに自分の小さな疑問があった
## 作ったもの
### 最小構成
### 設計上の割り切り
## 実験設計
### 比較条件
### 評価方法
## 結果
### 観測できたこと
### 期待と違ったこと
## 何が効いたのか
## 限界
## まとめ
## 参考
```

Keep the paper summary lightweight. Use the user's work as the spine of the article.

## Usage-Oriented Tooling Post

Use this when the reader mainly needs usage, structure, or operational guidance. For a beginner hands-on, briefly establish the benefit, then organize around runnable examples and their results; omit design or operations sections that do not serve that goal.

```markdown
## はじめに
## 何に困っていたか
## 設計方針
### 優先したこと
### 捨てたこと
## 実装したもの
### 主要コンポーネント
### 最小の使い方
## 実際の使い方
### 基本フロー
### 失敗時の見方
## 運用して分かったこと
## まとめ
```

## Experiment Post

```markdown
## はじめに
## 仮説
## 実験環境
### 対象
### 条件
## 比較条件
### Before
### After
## 結果
### 観測結果
### 代表例
## 解釈
### 何が言えるか
### まだ言えないこと
## 限界
## 次にやりたいこと
```

## Concept Explainer

Use this when the reader wants to understand a method or idea and where it is used, rather than adopt a tool or judge a new experiment. Carry one concrete example from the opening through the mechanism, its limits, and its uses. Replace the placeholder headings with the questions the article actually answers.

```markdown
## はじめに
## [身近な例]に使うと、何が起きる？
### 具体例で操作を見る
### 例から用語と定式化へ進む
## どうやって求める？
### 仕組み
### 小さな数値例で確かめる
## どこまで信頼できる？
### 成り立つ条件
### うまくいかない例
## どこで使われている？
## 今、学ぶ価値はある？
## 参考
```

Introduce a term or formula only after the example has created a need for it. Put derivations and historical variants in `:::details`. Cite a primary source for each claimed use, and separate the method's own contribution from that of the surrounding system.
