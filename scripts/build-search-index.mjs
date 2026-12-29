import { resourceDirectory } from "./resource-directory.mjs";
import { mkdir, readdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { INDEXABLE_FILES } from "./indexing-scope.mjs";

const root = process.cwd();
const ignoredDirectories = new Set([".git", "newsletter-backend", "node_modules"]);

async function htmlFiles(directory = root) {
  const entries = await readdir(directory, { withFileTypes: true });
  const files = [];
  for (const entry of entries) {
    if (ignoredDirectories.has(entry.name) || entry.name.startsWith("demo-")) continue;
    const absolute = path.join(directory, entry.name);
    if (entry.isDirectory()) files.push(...await htmlFiles(absolute));
    else if (entry.name.endsWith(".html")) files.push(absolute);
  }
  return files;
}

function decodeEntities(value) {
  return value
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#(?:39|x27);/gi, "'")
    .replace(/&#(\d+);/g, (_, code) => String.fromCodePoint(Number(code)));
}

function text(value) {
  return decodeEntities(value)
    .replace(/<script\b[\s\S]*?<\/script>/gi, " ")
    .replace(/<style\b[\s\S]*?<\/style>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function match(html, expression) {
  return text(html.match(expression)?.[1] || "");
}

function metaContent(html, name) {
  const tag = (html.match(/<meta\b[^>]*>/gi) || [])
    .find(candidate => new RegExp(`name=["']${name}["']`, "i").test(candidate));
  return text(tag?.match(/content=(["'])([\s\S]*?)\1/i)?.[2] || "");
}

function publicUrl(file) {
  const relative = path.relative(root, file).split(path.sep).join("/");
  if (relative === "index.html") return "";
  return relative.endsWith("/index.html")
    ? relative.slice(0, -"index.html".length)
    : relative;
}

const records = [];
for (const file of await htmlFiles()) {
  const relative = path.relative(root, file).split(path.sep).join("/");
  if (!INDEXABLE_FILES.has(relative)) continue;
  const html = await readFile(file, "utf8");
  if (/name=["']robots["'][^>]+noindex/i.test(html) || /http-equiv=["']refresh["']/i.test(html)) continue;
  const url = publicUrl(file);
  if (url === "404.html") continue;

  const language = html.match(/<html[^>]+lang=["']([^"']+)/i)?.[1]?.toLowerCase() || "fr";
  const title = match(html, /<title[^>]*>([\s\S]*?)<\/title>/i).replace(/\s+[—|]\s+(?:IA & Santé au Travail|AI & Occupational Health).*$/i, "");
  const description = metaContent(html, "description");
  const main = html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i)?.[1] || html;
  const keywords = text(main.replace(/<!-- page-side:start -->[\s\S]*?<!-- page-side:end -->/, " ")).slice(0, 2600);
  if (title) records.push({ language, title, description, keywords, url });
}

records.sort((a, b) => a.url.localeCompare(b.url, "fr"));
const french = records.filter(item => !item.language.startsWith("en")).map(({ language, ...item }) => item);
const english = records.filter(item => item.language.startsWith("en")).map(({ language, ...item }) => item);

await writeFile(path.join(root, "assets/js/search-index.js"), `window.SEARCH_INDEX = ${JSON.stringify(french)};\n`, "utf8");
await writeFile(path.join(root, "assets/js/search-index-en.js"), `window.SEARCH_INDEX = ${JSON.stringify(english)};\n`, "utf8");
await mkdir(path.join(root, "assets/data"), { recursive: true });
await writeFile(path.join(root, "assets/data/search-fr.json"), JSON.stringify(french), "utf8");
await writeFile(path.join(root, "assets/data/search-en.json"), JSON.stringify(english), "utf8");
await writeFile(path.join(root, "llms.txt"), resourceDirectory(records), "utf8");
console.log(`Search index: ${french.length} French pages, ${english.length} English pages.`);
