# Zenn運用ルール

このリポジトリで記事を書き、Zennに公開し、直すときのルールです。コマンドの一覧は[README](../README.md#使い方)、公開準備の確認項目は[公開前の点検](#公開前の点検)にあります。

各ルールの根拠は次の印で区別します。

- **公式**: Zennの公式ページに書かれている仕様
- **実測**: このリポジトリのzenn-cli 0.5.20で動かして確かめた挙動
- **方針**: 仕様ではなく、このリポジトリでの決めごと

## 要点

1. `main`への反映が公開操作になる。`published: true`の記事を`main`に入れるのは、公開してよいと決めたときだけ。
2. `main`へ直接コミットやpushはしない。誤字の修正も含め、すべての変更をPRで残す（方針）。
3. 作成と更新はすべてこのリポジトリで行い、ZennのWebエディタでは編集しない。
4. slugと`published_at`は後から変えられない。公開前に確定させる。
5. マージ前に、PRで自動実行される`check`が通ったことと、`task preview`の見た目を確かめる。`list:articles`が通っても検証したことにはならない。
6. `main`に入れたら、デプロイ履歴と公開URLの両方を確認する。

## GitHubとZennの対応

以下は、Zennに登録したデプロイ対象ブランチが`main`であることを前提にしています。設定は[デプロイ設定](https://zenn.dev/dashboard/deploys?tab=repo_settings)で確認できます。

| GitHubでの操作 | Zennで起きること | 根拠 |
| --- | --- | --- |
| 作業ブランチへpush（PRなし） | 何も起きない | [公式][connect] |
| `main`へのpush、PRのマージ | 変更した記事が同期される。`published: true`なら公開、`false`なら下書き | [公式][connect] |
| コミットメッセージに`[ci skip]`か`[skip ci]` | デプロイされない | [公式][cli] |
| 記事ファイルの削除 | Zennの記事は消えない | [公式][cli] |
| `images/`の画像の削除 | Zenn側の画像も消える | [公式][images] |

## 公開前の点検

- `task check` でファイルの決まりとREADMEを確認する。新規下書きは `published: false`、既存記事は依頼がない限り公開設定を変えない。
- `task preview` で画像・数式・表・埋め込みを確認する。意味のある画像には代替テキストがあり、スマートフォンでも読めるかを見る。
- 記事・ノートブック・参考資料のリンクを開く。マージ後に有効になるリンクは、PRに対象ファイルが含まれているか確認する。
- 結論の範囲と比較条件、数値・表・引用した出力を原資料と照合する。論文や製品仕様には一次資料を示し、実行・測定・体験の記述は確認できたことに限る。詳しい批評には[原稿レビュー](../.agents/skills/zenn-review/SKILL.md)を使える。
- 確認できた項目と未確認の項目を分けて報告する。点検の依頼だけでは公開操作に進まない。

## 新しい記事を公開する

1. 最新の`main`から`article/<slug>`ブランチを切る（方針）。
2. `task new:article SLUG=<slug>`で作る。`published: false`で始まる（実測）。
3. 原稿、画像、ノートブックを同じPRに入れる（方針）。Colabリンクは`main`のノートブックを指すため、記事だけ先に公開するとリンク切れになる。
4. `task check`を通し、`task preview`で見た目を確かめる。
5. 公開を決めたら`published: true`に変えて`task readme`を実行し、READMEの差分も同じPRに入れてマージする。
6. [デプロイ履歴](https://zenn.dev/dashboard/deploys)と公開URLを開き、本文、画像、Colabリンクを確かめる（方針）。

公開は1日1本までにします（方針）。投稿数には上限があり、値は利用者ごとに異なります（[公式][ai]）。

### 公開日時を予約する場合

`published: true`と未来の`published_at: YYYY-MM-DD hh:mm`（日本時間）を指定して`main`に入れます。日時は一度しか指定できず、設定後は変更できません（[公式][cli]）。予約の必要がない記事には`published_at`を書きません（方針）。

## ファイルの決まり

| 対象 | ルール | 根拠 |
| --- | --- | --- |
| slug（ファイル名） | `a-z0-9`、`-`、`_`で12〜50字。Zenn全体で重複不可。変えると別記事になる | [公式][slug] |
| `title` | 70字以内 | 実測 |
| `type` | `tech`か`idea` | [公式][cli] |
| `topics` | 1〜5個、各18字以内。記号とスペースは使わない | 実測 |
| `published` | `true`か`false`。引用符で囲まない | 実測 |
| 画像の形式 | `.png` `.jpg` `.jpeg` `.gif` `.webp`、1ファイル3MB以内 | [公式][images] |
| 画像の参照 | `/images/`から始まる絶対パス | [公式][images] |
| 画像の置き場所 | 新しい記事は`images/<slug>/`。既存の記事のディレクトリ名は変えない | 方針 |

`list:articles`は、`type`や`topics`が不正な記事があっても一覧を出し、終了コードも0でした。`new:article`は不正なslugでエラーを表示しますが、これも終了コードは0です（実測）。そのため、検証には`task check`を使います。

### `task check`で確かめること

- 上の表のslug、`title`、`type`、`topics`、`published`、画像の形式と参照の決まりと、`emoji`、`published_at`の書式
- 本文と画像について、プレビュー画面に出るエラー
- Colabリンク先のノートブックがリポジトリにあること
- READMEの記事一覧が、公開記事のslug、タイトル、ノートブックと一致すること

問題があれば終了コード1で終わります。見た目、外部リンク、slugの重複、本（`books/`）は対象外です。front matterの規則はzenn-cli 0.5.20のプレビュー画面に合わせて`scripts/articles.mjs`に書いてあるため、zenn-cliを更新したら見直します。

## 公開済みの記事を直す

- ファイル名は変えず、本文を直してPRをマージする。同じslugの記事が上書きされる（[公式][export]）。
- 誤字やリンクだけの修正でもPRを作り、プレビューで確認してからマージする（方針）。
- タイトルを変えたら、`task readme`でREADMEの記事一覧も更新する（方針）。
- 画像を消したり名前を変えたりする前に、参照している記事がないか検索する（方針）。

## 記事を削除する

1. 記事ファイルを消して`task readme`を実行し、PRをマージする。
2. Zennのダッシュボードの投稿管理から記事を削除する。

両方が必要です。ファイルが残っていると、ダッシュボードで消しても次のデプロイで復活します（[公式][connect]）。ほかの記事が使っていない画像は、最後に削除します。

## 公開されないとき

デプロイ履歴を開き、表示に応じて対応します。

| 状態 | 対応 | 根拠 |
| --- | --- | --- |
| 自動投稿の疑いで保留 | 履歴の「確認して公開する」から、本人が確認を済ませる | [公式][detect] |
| 投稿数の上限に達した | 時間を置き、記事ファイルに変更を加えたPRをマージする。連続で試さない | [利用者の報告][retry] |
| front matterや画像のエラー | `task check`で原因を確かめて直し、PRをマージする | 方針 |
| 履歴に何もない | 連携中のリポジトリと、GitHub App側で許可したリポジトリが一致しているか確認する | [公式][connect] |

## AIエージェントに任せる範囲

Zennは執筆でのAI利用を禁止していませんが、公開前の正確性の検証と、著者自身の経験や洞察を込めることを求めています。生成AIによる量産は控えるよう求め、違反と判断した場合はアカウント停止もあり得るとしています（[公式][ai]）。そこで、次のように分担します（方針）。

- **エージェントに任せる:** 調査、下書き、画像とノートブックの整備、プレビュー確認、PRの作成
- **本人が決める:** 内容の最終確認、`published: true`への変更とマージ、記事の削除

本人が明示して依頼した公開操作は、エージェントが代行してかまいません。ただし、自動投稿の確認には必ず本人が応答します。

## 任意: PRで下書きデプロイ

[デプロイ設定](https://zenn.dev/dashboard/deploys?tab=repo_settings)で有効にすると、`main`へのPRを作成または更新したときに、記事がZennへ下書きとして送られます。スマートフォンなど実際のZennの画面で確認したいときに使えます。公開済みと予約中の記事は更新されません。PRを閉じても下書きと画像は残るため、不要なら手で削除します（[公式][draft]）。

## 確認範囲

2026-12-22に、zenn.devの公式ページは公開中の本文で、info.zenn.devのお知らせは2026年12月に取得された版で確認しました。次の点は未確認です。

- Zenn側の現在の設定（デプロイ対象ブランチ、PRで下書きデプロイの有効・無効）
- [投稿数の上限に関する公式FAQ](https://zenn.dev/faq/rate-limit)の本文
- 公開済みの記事を`published: false`に戻したときの挙動

[connect]: https://zenn.dev/zenn/articles/connect-to-github
[cli]: https://zenn.dev/zenn/articles/zenn-cli-guide
[images]: https://zenn.dev/zenn/articles/deploy-github-images
[slug]: https://zenn.dev/zenn/articles/what-is-slug
[export]: https://zenn.dev/zenn/articles/setup-zenn-github-with-export
[draft]: https://info.zenn.dev/2026-08-26-personal-pr-draft-deploy
[detect]: https://info.zenn.dev/2026-12-09-auto-post-detection
[ai]: https://info.zenn.dev/2026-03-10-ai-contents-guideline
[retry]: https://zenn.dev/yorusuzu/articles/zenn-github-deploy-rate-limit
