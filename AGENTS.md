# AGENTS.md

Zennの記事・スクラップと、記事で使うノートブック・画像を管理するリポジトリです。構成とコマンドは[README.md](README.md)にあります。

最初に`npm ci`を実行します。`task`がない環境では、`npm run check`、`npm run readme`、`npx zenn`を使ってください。

## 必ず守ること

- `main`へ直接コミットやpushをしない。誤字の修正も含め、すべての変更をPRで出す。
- `published: true`への変更、PRのマージ、記事の削除は、本人が明示して依頼したときだけ行う。
- 記事の作成・公開・修正・削除、画像やslugの変更、PRの作成をする前に、[docs/zenn-operations.md](docs/zenn-operations.md)を読んで従う。

## スクラップ

- 作成・投稿・修正の前に[スクラップの書き方と投稿手順](scraps/README.md)を読む。原稿は `scraps/<テーマ名>/001.md` から始め、1コメントにつき1ファイルに本文だけを書く。公開リポジトリなので下書きもpushすると公開される。
- マージだけではZennに反映されない。本人が明示して依頼したときだけ、`main` の原稿を [Zenn Scrap](.github/workflows/scrap.yml) から手動で投稿する。新規公開は `create`、追記は `post`、修正は `update-comment` を使う。スクラップ全体の削除は本人が明示して依頼したときだけ、公開URLとタイトルを照合し、同じワークフローの `delete` を使う。
- 実行後はログとZennの公開ページを確認する。結果が不明なときは、重複を避けるため投稿の有無を確認してから再実行する。

## 作業に応じて選ぶスキル

ブログでは[著者自身の問い](docs/author-profile.md#著者の方針)を絞り、答えと根拠を正確に伝える。別の問いに答えるための一般化や追加実験は、今回の依頼に含まれる場合に扱う。

依頼された成果物に合わせて必要な指示書だけを読む。複数の成果物を頼まれた場合は組み合わせてよい。運用ルールを優先する。

| 依頼 | 読むもの |
| --- | --- |
| 企画、先行研究・続編の調査、スクラップ原稿 | [zenn-research](.agents/skills/zenn-research/SKILL.md) |
| 数式化・導出、一般化が成り立つ条件、反例の探索 | [research-formulation](.agents/skills/research-formulation/SKILL.md) |
| 比較実験の設計・実装・再現、検証用ノートブック | [research-experiment](.agents/skills/research-experiment/SKILL.md) |
| 記事の執筆・修正、スクラップからの本文化 | [zenn-blog-writing](.agents/skills/zenn-blog-writing/SKILL.md) |
| 研究の問い・実験・原稿の批評、根拠の検証 | [zenn-review](.agents/skills/zenn-review/SKILL.md) |
| 本人が文章の流れの改善を明示した場合のみ | [cognitive-rhythm-writing](.agents/skills/cognitive-rhythm-writing/SKILL.md) |
| 公開前の点検・記事の公開操作 | [Zenn運用ルール](docs/zenn-operations.md#公開前の点検) |

例えば「2品目の結論は3品目にも通用するか」なら、まず定式化で前提と反例を調べる。全探索も頼まれたら、実験でその条件を検査し、探索範囲を記録する。論文やノートブックの作業はそこで終えてよい。スクラップや記事への転用は依頼に応じて行う。

誤字だけなら記事の修正、スクラップの投稿だけなら上の投稿手順で足りる。書き方を固定しない。企画の参考は[問いの立て方](docs/author-profile.md)と[続編の候補](docs/research-backlog.md)にある。

原本は `.agents/skills/` に置き、追加・改名・削除時には `.claude/skills/` のシンボリックリンクもそろえる。

## レビューを分担するとき

通常は主担当がレビューする。本人がサブエージェントによる検討を頼んだ場合は、必要な役割だけを選ぶ。各担当に依頼の範囲、対象資料、想定読者を渡す。外部の原典を参照できない担当には確認済みの該当箇所も渡す。

| 観点 | Codex | Claude Code |
| --- | --- | --- |
| 先行研究と重なる点、問いの独自性 | [research_critic](.codex/agents/research-critic.toml) | [research-critic](.claude/agents/research-critic.md) |
| 比較条件、再現性、結論の範囲 | [experiment_reviewer](.codex/agents/experiment-reviewer.toml) | [experiment-reviewer](.claude/agents/experiment-reviewer.md) |
| 読者がつまずく箇所、冒頭の問いと結論の対応 | [reader_reviewer](.codex/agents/reader-reviewer.toml) | [reader-reviewer](.claude/agents/reader-reviewer.md) |

判断基準は [zenn-review](.agents/skills/zenn-review/SKILL.md) に集約する。各担当は指摘だけを返す。主担当が原資料で指摘を確かめ、採否と修正を引き受ける。投稿・マージは委任しない。専用設定を使えない場合は同じ観点で確認し、独立レビューの有無を明記する。
