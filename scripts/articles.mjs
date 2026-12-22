// 記事の検証（check）と、READMEの記事一覧の更新（readme）を行う。
// front matterの読み込みと本文・画像のエラー判定は、zenn-cliのプレビューサーバーに任せる。
// front matterの規則はCLIのコマンドからは呼べないため、プレビュー画面の規則をここに写している。

import { spawn } from "node:child_process";
import { existsSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { createServer } from "node:net";
import { dirname, join } from "node:path";
import { setTimeout as sleep } from "node:timers/promises";
import { fileURLToPath } from "node:url";

const USER = "sunyeul89";
const COLAB = "https://colab.research.google.com/github/sunyeul/zenn-content/blob/main/";
const TABLE_HEAD = "| 記事 | 原稿 | ノートブック |\n| --- | --- | --- |\n";

process.chdir(join(dirname(fileURLToPath(import.meta.url)), ".."));

async function freePort() {
  const server = createServer();
  await new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(0, "127.0.0.1", resolve);
  });
  const { port } = server.address();
  await new Promise((resolve) => server.close(resolve));
  return port;
}

// 各記事を { slug, meta, bodyErrors, colabPaths } で返す。読めない記事は meta が null になる。
async function loadArticles() {
  const slugs = readdirSync("articles")
    .filter((name) => name.endsWith(".md"))
    .map((name) => name.slice(0, -3));
  const base = `http://127.0.0.1:${await freePort()}`;
  const server = spawn(
    process.execPath,
    ["node_modules/zenn-cli/dist/server/zenn.js", "preview", "--no-watch", "--port", new URL(base).port],
    { stdio: "ignore" },
  );
  try {
    await waitForServer(base, server);
    const articles = [];
    for (const slug of slugs) articles.push(await loadArticle(base, slug));
    return articles;
  } finally {
    server.kill();
  }
}

async function waitForServer(base, server) {
  for (let i = 0; i < 100; i++) {
    if (server.exitCode !== null) break;
    try {
      if ((await fetch(`${base}/api/local-info`)).ok) return;
    } catch {
      // 起動待ち
    }
    await sleep(200);
  }
  throw new Error("zenn previewを起動できませんでした。npm ciを実行したか確認してください");
}

async function loadArticle(base, slug) {
  const colabPaths = [];
  const source = readFileSync(`articles/${slug}.md`, "utf8");
  for (const [, path] of source.matchAll(new RegExp(`${COLAB.replaceAll(".", "\\.")}([^\\s)"'<>#?]+)`, "g"))) {
    if (!colabPaths.includes(path)) colabPaths.push(path);
  }
  const response = await fetch(`${base}/api/articles/${encodeURIComponent(slug)}`);
  if (!response.ok) return { slug, meta: null, bodyErrors: [], colabPaths };
  const { bodyHtml, toc, ...meta } = (await response.json()).article;
  const bodyErrors = [...bodyHtml.matchAll(/<(p|span) data-body-error[^>]*>(.*?)<\/\1>/gs)].map(([, , html]) =>
    html.replace(/<[^>]+>/g, ""),
  );
  return { slug, meta, bodyErrors, colabPaths };
}

function isSingleEmoji(value) {
  const graphemes = [...new Intl.Segmenter("ja").segment(value)];
  return graphemes.length === 1 && /\p{Extended_Pictographic}|\p{Regional_Indicator}|\u20e3/u.test(value);
}

function checkArticle({ slug, meta, bodyErrors, colabPaths }) {
  if (!meta) return ["front matterを読み込めません。YAMLの書き方を確認してください"];
  const errors = [];
  const expect = (ok, message) => ok || errors.push(message);
  const { title, emoji, type, topics, published, published_at: publishedAt } = meta;

  expect(/^[0-9a-z\-_]{12,50}$/.test(slug), "slug（ファイル名）はa-z0-9、-、_の12〜50字にしてください");
  expect(typeof title === "string" && title.length > 0, "titleを文字列で入力してください");
  expect(typeof title !== "string" || title.length <= 70, `titleは70字以内にしてください（現在${title?.length}字）`);
  expect(typeof emoji === "string" && isSingleEmoji(emoji), "emojiに絵文字を1つだけ指定してください");
  expect(type === "tech" || type === "idea", "typeはtechかideaにしてください");
  expect(typeof published === "boolean", "publishedはtrueかfalseにしてください（引用符で囲まない）");

  if (!Array.isArray(topics) || topics.length < 1 || topics.length > 5) {
    errors.push("topicsを1〜5個の配列で指定してください");
  } else {
    for (const topic of topics) {
      expect(
        typeof topic === "string" && /^[^ -/:-@[-`{-~]{1,18}$/.test(topic),
        `topicsの「${topic}」が不正です。記号とスペースを含まない18字以内の文字列にしてください`,
      );
    }
  }

  if (publishedAt != null) {
    const valid =
      /^\d{4}-\d{2}-\d{2}(\s\d{2}:\d{2})?$/.test(publishedAt) && !Number.isNaN(Date.parse(publishedAt.replace(/\s/, "T")));
    expect(valid, "published_atはYYYY-MM-DDかYYYY-MM-DD hh:mmにしてください");
  }

  errors.push(...bodyErrors);
  for (const path of colabPaths) {
    expect(existsSync(decodeURIComponent(path)), `Colabリンク先のノートブックがありません: ${path}`);
  }
  return errors;
}

// 公開記事だけを並べる。既存の順序は保ち、新しい記事は先頭に加える。
function renderReadme(readme, articles) {
  const start = readme.indexOf(TABLE_HEAD);
  if (start === -1) throw new Error("READMEに記事一覧の表が見つかりません");
  const rowsStart = start + TABLE_HEAD.length;
  const rows = readme.slice(rowsStart).match(/^(?:\|.*\n)*/)[0];
  const order = [...rows.matchAll(/\]\(articles\/([^)]+)\.md\)/g)].map(([, slug]) => slug);

  const published = articles.filter(({ meta }) => meta?.published === true);
  const added = published.filter(({ slug }) => !order.includes(slug));
  const kept = order.flatMap((slug) => published.find((article) => article.slug === slug) ?? []);
  const table = [...added, ...kept].map(renderRow).join("");
  return readme.slice(0, rowsStart) + table + readme.slice(rowsStart + rows.length);
}

function renderRow({ slug, meta, colabPaths }) {
  const title = String(meta.title).replace(/[\\|[\]]/g, "\\$&");
  const notebooks = colabPaths.map((path) => `[Colab](${COLAB}${path})`).join(" ") || "—";
  return `| [${title}](https://zenn.dev/${USER}/articles/${slug}) | [原稿](articles/${slug}.md) | ${notebooks} |\n`;
}

const command = process.argv[2];
if (command !== "check" && command !== "readme") {
  console.error("使い方: node scripts/articles.mjs <check|readme>");
  process.exit(2);
}

const articles = await loadArticles();
const readme = readFileSync("README.md", "utf8");
const updatedReadme = renderReadme(readme, articles);

if (command === "readme") {
  if (updatedReadme === readme) {
    console.log("READMEの記事一覧は最新です");
  } else {
    writeFileSync("README.md", updatedReadme);
    console.log("READMEの記事一覧を更新しました");
  }
} else {
  let failed = false;
  for (const article of articles) {
    const errors = checkArticle(article);
    const state = { true: "公開", false: "下書き" }[JSON.stringify(article.meta?.published)] ?? "公開設定が不明";
    console.log(`${errors.length ? "NG" : "OK"}  ${article.slug}（${state}）`);
    for (const error of errors) console.log(`    - ${error}`);
    failed ||= errors.length > 0;
  }
  if (updatedReadme !== readme) {
    console.log("NG  READMEの記事一覧が原稿と一致しません。npm run readmeで更新してください");
    failed = true;
  }
  process.exitCode = failed ? 1 : 0;
}
