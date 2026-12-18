// Builds site/assets.json, site/llms.txt and site/llms/*.txt from the README tables.
// README.md is the single source of truth. Run: node tools/build-data.mjs
import { readFileSync, writeFileSync, existsSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";

const root = new URL("../", import.meta.url);
const readme = readFileSync(new URL("README.md", root), "utf8");
const SITE = "https://awesome-free-roblox-assets.vercel.app";
const slug = (n) => n.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
const source = (u) => {
  const host = new URL(u).hostname;
  return host === "create.roblox.com" ? "Creator Store" : host === "devforum.roblox.com" ? "DevForum" : host === "github.com" ? "GitHub" : host.endsWith("itch.io") ? "itch.io" : "Other";
};
const num = (m) => (m ? Number(m[1].replace(/,/g, "")) : undefined);

const items = [];
let category = null;
for (const line of readme.split(/\r?\n/)) {
  const h = line.match(/^## (.+)/);
  if (h) { category = h[1].trim(); continue; }
  const row = line.match(/^\| \[(.+?)\]\((https?:.+?)\) \| (.+?) \| (.+?) \| (.+?) \|$/);
  if (!row) continue;
  const [, name, url, by, what, license] = row;
  const store = url.match(/store\/asset\/(\d+)/);
  const key = store ? `rbx-${store[1]}` : createHash("sha1").update(url).digest("hex").slice(0, 12);
  const a = { name, url, by: by === "-" ? undefined : by.replace(/\\/g, ""), what, license, category, source: license === "CC0" ? "CC0 packs" : source(url) };
  if (store) {
    a.id = Number(store[1]);
    a.scripts = /No scripts/.test(what) ? 0 : num(what.match(/([\d,]+) scripts?\b/));
    a.triangles = num(what.match(/([\d,]+) triangles/));
    a.votes = num(what.match(/of ([\d,]+)\+ votes/));
    a.up = num(what.match(/(\d+)% of/));
  } else if (a.source === "DevForum") a.likes = num(what.match(/([\d,]+) likes/));
  else if (a.source === "GitHub") a.stars = num(what.match(/([\d,]+) stars/));
  if (existsSync(new URL(`site/thumbs/${key}.webp`, root))) a.thumb = `thumbs/${key}.webp`;
  items.push(a);
}
writeFileSync(new URL("site/assets.json", root), JSON.stringify(items));

const cats = [...new Set(items.map((a) => a.category))];
mkdirSync(new URL("site/llms", root), { recursive: true });
for (const c of cats) {
  const rows = items.filter((a) => a.category === c).map((a) => `${a.name} | ${a.by ?? "-"} | ${a.what} | ${a.license} | ${a.url}`);
  writeFileSync(new URL(`site/llms/${slug(c)}.txt`, root), `# ${c}\nname | by | details | license | page\n\n${rows.join("\n")}\n`);
}
writeFileSync(new URL("site/llms.txt", root), `# Awesome Free Roblox Assets

> ${items.length} free assets for Roblox Studio. Links go to the original pages; no files are hosted here.

Pick the category you need and read only that list. Each line is: name | by | details | license | page.

## Lists

${cats.map((c) => `- [${c}](${SITE}/llms/${slug(c)}.txt): ${items.filter((a) => a.category === c).length} assets`).join("\n")}

## Data

- [assets.json](${SITE}/assets.json): every asset with name, url, by, what, license, category, source, and for Creator Store items id, scripts, triangles, votes and up (percent)

## Rules

- A Creator Store asset id goes into Studio with the Toolbox, or in a script with InsertService or AssetService.
- Prefer items with scripts = 0. Read every script before use: search for require(, getfenv, loadstring and HttpService.
- License "Roblox" means for use in Roblox games. "Check page" means read the creator's page first.
`);
console.log(`${items.length} assets, ${items.filter((a) => a.thumb).length} with a picture`);
