import { lstatSync, mkdirSync, readdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const [name, ...extra] = process.argv.slice(2);
if (!name || !/^[a-z0-9][a-z0-9_-]*$/.test(name) || extra.length) {
  console.error("npm run new:scrap -- <テーマ名>（英小文字・数字で始め、以降は - と _ も使用可）");
  process.exit(1);
}

const dir = join("scraps", name);
mkdirSync(dir, { recursive: true });
if (!lstatSync(dir).isDirectory()) {
  console.error(`${dir} は通常のディレクトリではありません`);
  process.exit(1);
}

// 途中の番号が抜けていても、既存の原稿より後ろに追加する。
let next = 1;
for (const file of readdirSync(dir)) {
  const match = file.match(/^(\d+)\.md$/);
  if (match) next = Math.max(next, Number(match[1]) + 1);
}
const path = join(dir, `${String(next).padStart(3, "0")}.md`);
writeFileSync(path, "", { flag: "wx" });
console.log(path);
