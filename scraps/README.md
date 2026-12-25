# スクラップの書き方と投稿手順

1つのテーマを1つのディレクトリにまとめ、コメントごとにMarkdownファイルを作ります。[ZennのGitHub連携](https://zenn.dev/zenn/articles/setup-zenn-github-with-export)ではスクラップは同期されません。原稿はPRで管理し、マージ後にGitHub Actionsから1件ずつ手動で投稿します。

**このリポジトリは公開されています。** 下書きもpushした時点で誰でも読めます。限定公開の原稿やURL、APIキーはコミットしないでください。

## 原稿を作る

リポジトリのルートで実行します。原稿の作成にAPIキーは不要です。`NAME` は英小文字か数字で始め、2文字目以降は `-` と `_` も使えます。Taskを使わない場合は `npm run new:scrap -- llm-speed` で作れます。

```bash
task new:scrap NAME=llm-speed
```

初回は `scraps/llm-speed/001.md`、同じコマンドをもう一度実行すると `002.md` ができます。ファイルの中身はすべて本文として送信されるので、記事用のfront matterは付けません。

## 初回の設定

1. [ZennのAPIキー設定](https://zenn.dev/settings/api-keys)でスクラップの書き込み権限を付けたキーを発行します。
2. [New repository secret](https://github.com/sunyeul/zenn-content/settings/secrets/actions/new) を開き、Name に `ZENN_API_KEY`、Secret にキーの値だけを入力して **Add secret** を押します。

[シークレット](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)はワークフロー内で[Zenn CLI](https://info.zenn.dev/2026-10-20-scrap-public-api-and-cli)を実行するステップにだけ渡します。手元にキーを保存する必要はありません。

## GitHubから投稿・削除する

[Actions → Zenn Scrap](https://github.com/sunyeul/zenn-content/actions/workflows/scrap.yml) で **Run workflow** を開き、ブランチに `main` を選びます。投稿・修正時は `file` に `scraps/llm-speed/001.md` のような原稿のパスを指定します。削除時は `file` を空欄にします。

| operation | 操作 | file 以外に入力する項目 |
| --- | --- | --- |
| `create` | 新しいスクラップを一般公開 | `title` にタイトル |
| `post` | コメントを追加 | `scrap` に公開済みスクラップのURLかslug |
| `update-comment` | コメントを修正 | `scrap` に同じURLかslug、`comment` にコメントのslug |
| `delete` | スクラップと全コメントを完全に削除 | `scrap` に `https://zenn.dev/sunyeul89/scraps/…` 形式の公開URL、`title` に現在のタイトル |

入力内容とログは公開されるため、キーや限定公開のURLを入力しないでください。`create` と `post` は再実行すると重複するので、結果が分からないときは先にZennを確認します。

作成したスクラップのURLは実行ログで確認できます。修正するコメントのslugは、Zennの[「コメントリンクをコピー」](https://info.zenn.dev/2026-09-10-scrap-comment-ogp)で取得した `https://zenn.dev/link/comments/{slug}` の末尾です。

### スクラップを削除する場合

**削除は取り消せません。** `delete` は公開ページのタイトルが入力と一致したときだけアーカイブし、Zennの応答でslug・タイトル・アーカイブ状態を確認してから削除します。完了後は実行ログと公開URLを確認します。途中で止まるとアーカイブ済みの状態で残ることがあります。その場合は再実行せず、Zennの管理画面で状態を確認してください。

GitHub上の原稿は残ります。原稿も不要なら別途PRで削除します。原稿を削除しただけではZennのスクラップは消えません。

## ターミナルから同じワークフローを実行する

[GitHub CLI](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) からも、リポジトリに書き込み権限のあるアカウントで実行できます。使うのは `main` にある原稿です。

```bash
gh workflow run scrap.yml -R sunyeul/zenn-content --ref main \
  -f operation=create -f file=scraps/llm-speed/001.md -f title='LLMの推論速度を測る'
```

`task scrap --` と `npm run scrap --` は手元のZenn CLIを直接実行します。こちらで投稿する場合は、シェルの環境変数 `ZENN_API_KEY` が別途必要です。
