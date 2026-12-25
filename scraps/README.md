# スクラップの書き方と投稿手順

1つのテーマを1つのディレクトリにまとめ、コメントごとにMarkdownファイルを作ります。[ZennのGitHub連携](https://zenn.dev/zenn/articles/setup-zenn-github-with-export)ではスクラップは同期されません。原稿はPRで管理し、Zennに反映するときは[公式CLI](https://info.zenn.dev/2026-10-20-scrap-public-api-and-cli)で1件ずつ投稿します。

**このリポジトリは公開されています。** 下書きもpushした時点で誰でも読めます。限定公開の原稿やURL、APIキーはコミットしないでください。

## 原稿を作る

リポジトリのルートで実行します。原稿の作成にAPIキーは不要です。`NAME` は英小文字か数字で始め、2文字目以降は `-` と `_` も使えます。

```bash
task new:scrap NAME=llm-speed
```

初回は `scraps/llm-speed/001.md`、同じコマンドをもう一度実行すると `002.md` ができます。ファイルの中身はすべて本文として送信されるので、記事用のfront matterは付けません。

## 投稿前の準備

[ZennのAPIキー設定](https://zenn.dev/settings/api-keys)でスクラップの書き込み権限を付けたキーを発行します。下の `get` でコメントを確認する場合は読み取り権限も必要です。

環境変数 `ZENN_API_KEY` を設定するか、リポジトリ直下の `.env.local`（Gitの管理対象外）に次の1行を保存します。

```dotenv
ZENN_API_KEY=ここを発行したキーに置き換える
```

## 新規作成・追記・修正

以下の `create` は**すぐに一般公開**します。限定公開にする場合は `--unlisted` を付けます。限定公開でもURLを知っている人は読めます。

```bash
task scrap -- create --title 'LLMの推論速度を測る' --file scraps/llm-speed/001.md
```

表示されたURLを控えます。ローカルのディレクトリ名とZennのslugは別です。次の原稿を書いたら、同じスクラップに追記します。

```bash
SCRAP='ここを作成時のURLに置き換える'
task scrap -- post "$SCRAP" --file scraps/llm-speed/002.md
```

投稿済みの本文を直すときは `get` で対象コメントの `slug` を確認してから、修正したファイルを指定します。

```bash
task scrap -- get "$SCRAP"
task scrap -- update-comment "$SCRAP" '<コメントのslug>' --file scraps/llm-speed/002.md
```

`create` と `post` は実行するたびに新規投稿します。通信エラーで結果が分からないときは、再実行の前に `task scrap -- list` や `get` で確認してください。

Taskを使わない場合は `task new:scrap NAME=llm-speed` を `npm run new:scrap -- llm-speed` に、`task scrap --` を `npm run scrap --` に置き換えます。
