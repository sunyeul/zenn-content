# zenn-content

[Zenn（@sunyeul89）](https://zenn.dev/sunyeul89)で公開している記事の原稿と、記事で使うサンプルコード・ノートブック・画像を管理するリポジトリです。

## 記事

| 記事 | 原稿 | ノートブック |
| --- | --- | --- |
| [Rattleで機械学習ライブラリを作ったら、どんな設計になるだろう？](https://zenn.dev/sunyeul89/articles/rattle-ml-library) | [原稿](articles/rattle-ml-library.md) | — |
| [ボードゲームの「コツ」をPythonとZ3で探してみたら、相手の手を読まずに済んだ](https://zenn.dev/sunyeul89/articles/puerto-rico-cegis) | [原稿](articles/puerto-rico-cegis.md) | [Colab](https://colab.research.google.com/github/sunyeul/zenn-content/blob/main/notebooks/puerto_rico_cegis_ja.ipynb) |
| [Google Meetのチャットをニコ動風にWebページへ流すChrome拡張を作った](https://zenn.dev/sunyeul89/articles/meet-flow-introduction) | [原稿](articles/meet-flow-introduction.md) | — |
| [クラシック・データサイエンスの現在地 #2 k-means — 少数の代表から圧縮・検索・学習へ](https://zenn.dev/sunyeul89/articles/classic-kmeans) | [原稿](articles/classic-kmeans.md) | — |
| [QD-Recは推薦理由をどう育てる？米国株で探索・転用・入れ替えを観察してみた](https://zenn.dev/sunyeul89/articles/qd-rec-stock-ideas) | [原稿](articles/qd-rec-stock-ideas.md) | — |
| [TimesFM 3で施策の効果は測れる？「効果なし」と「効果あり」で確かめてみた](https://zenn.dev/sunyeul89/articles/timesfm3-causalimpact-validation) | [原稿](articles/timesfm3-causalimpact-validation.md) | [Colab](https://colab.research.google.com/github/sunyeul/zenn-content/blob/main/notebooks/timesfm3_causalimpact_bsts_validation_ja.ipynb) |
| [TimesFM 3をColabで試す：関連データや予定を足すと予測は変わる？](https://zenn.dev/sunyeul89/articles/timesfm-3-handson) | [原稿](articles/timesfm-3-handson.md) | [Colab](https://colab.research.google.com/github/sunyeul/zenn-content/blob/main/notebooks/timesfm3_catchup_colab_ja.ipynb) |

## ディレクトリ構成

| パス | 内容 |
| --- | --- |
| `articles/` | 記事の原稿（ファイル名がZennのslug） |
| `books/` | 本の原稿（現在は未作成） |
| `examples/` | 記事のサンプルコードと再現手順（[Rattleの実装と証明](examples/rattle-ml-library/rattle/)・[Pythonの参照実装と検算](examples/rattle-ml-library/)） |
| `images/` | 記事で使う画像（記事ごとのサブディレクトリ） |
| `scripts/` | 記事の検証と、上の記事一覧の更新に使うスクリプト |
| `notebooks/` | 記事に対応するJupyterノートブック |
| `docs/` | 運用ルールと、記事に関連する資料（Meet FlowのPRD） |
| `AGENTS.md` | AIエージェント共通の指示（`CLAUDE.md`はこれを読み込むだけ） |
| `.agents/skills/` | 記事執筆に使うAIエージェント向けスキルの原本 |
| `.claude/skills/` | Claude Code用。原本へのシンボリックリンク |
| `Taskfile.yml` | Zenn CLIをまとめたタスク定義 |

## セットアップ

Node.js 22.12以上が必要です。`task`コマンドを使う場合は、[Task](https://taskfile.dev/)もインストールしてください。

```bash
npm ci
```

## 使い方

| やりたいこと | Task | Taskを使わない場合 |
| --- | --- | --- |
| プレビュー | `task preview` | `npx zenn preview` |
| 記事の追加 | `task new:article SLUG=my-article-slug` | `npx zenn new:article --slug my-article-slug` |
| 記事の検証 | `task check` | `npm run check` |
| 上の記事一覧の更新 | `task readme` | `npm run readme` |
| 本の追加 | `task new:book SLUG=my-book-slug` | `npx zenn new:book --slug my-book-slug` |
| 記事の一覧 | `task list:articles` | `npx zenn list:articles` |

プレビューのポートを変えるときは`task preview PORT=3000`のように指定します。すべてのタスクは`task --list`で確認できます。`task check`と同じ検証は、PRを作ると自動でも実行されます。

新しい記事は`published: false`で書き始め、公開するときに`published: true`へ変更します。

ブランチ、公開、修正、削除の手順は[Zenn運用ルール](docs/zenn-operations.md)にまとめています。

## 参考

- [Zenn CLIの使い方](https://zenn.dev/zenn/articles/zenn-cli-guide)
- [ZennのMarkdown記法](https://zenn.dev/zenn/articles/markdown-guide)
