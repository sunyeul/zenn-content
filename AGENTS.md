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

## スキル

問いと進める範囲は本人が決める。依頼に答えたら、別の論点や次の提案を足さずに終える。結論を左右する誤りや不足は伝える。

依頼に合う指示書だけを読む。運用ルールを優先する。原本は `.agents/skills/` に置き、追加・改名・削除時は `.claude/skills/` のシンボリックリンクもそろえる。

- [zenn-research](.agents/skills/zenn-research/SKILL.md) — 企画、調査、定式化、実験、スクラップ原稿
- [zenn-blog-writing](.agents/skills/zenn-blog-writing/SKILL.md) — 記事の執筆と修正
- [zenn-review](.agents/skills/zenn-review/SKILL.md) — 問い、根拠、読者の観点からの批評
- [cognitive-rhythm-writing](.agents/skills/cognitive-rhythm-writing/SKILL.md) — 本人が明示的に頼んだ場合のみ、文章の流れを改善

独立レビューを依頼されたら、標準のサブエージェントに対象資料と必要な観点を渡し、zenn-review に沿って指摘だけを受け取る。採否と修正は主担当が引き受ける。
