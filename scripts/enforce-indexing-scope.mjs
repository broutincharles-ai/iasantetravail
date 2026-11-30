import { readdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { INDEXABLE_FILES, INDEXABLE_PAIRS, INDEXABLE_SINGLETONS, publicUrl } from "./indexing-scope.mjs";

const root = process.cwd();
const ignoredDirectories = new Set([".git", "newsletter-backend", "node_modules"]);
const llmsDiscoveryLink = '<link rel="describedby" type="text/plain" href="/llms.txt">';

async function htmlFiles(directory = root) {
  const entries = await readdir(directory, { withFileTypes: true });
  const result = [];
  for (const entry of entries) {
    if (ignoredDirectories.has(entry.name) || entry.name.startsWith("demo-")) continue;
    const absolute = path.join(directory, entry.name);
    if (entry.isDirectory()) result.push(...await htmlFiles(absolute));
    else if (entry.name.endsWith(".html")) result.push(absolute);
  }
  return result;
}

function setRobots(html, content) {
  const tag = `<meta name="robots" content="${content}">`;
  if (/<meta\b[^>]*name=["']robots["'][^>]*>/i.test(html)) {
    return html.replace(/<meta\b[^>]*name=["']robots["'][^>]*>/i, tag);
  }
  return html.replace(/(<meta\s+name=["']viewport["'][^>]*>)/i, `$1\n  ${tag}`);
}

function setLlmsDiscovery(html, enabled) {
  if (!enabled) return html;
  const tags = html.match(/<link\b[^>]*>/gi) || [];
  const alreadyLinked = tags.some(tag => (
    /\brel=["']describedby["']/i.test(tag)
    && /\bhref=["']\/llms\.txt["']/i.test(tag)
  ));
  if (alreadyLinked) return html;
  return html.replace(/<\/head>/i, `  ${llmsDiscoveryLink}\n</head>`);
}

let indexableCount = 0;
let excludedCount = 0;
for (const file of await htmlFiles()) {
  const relative = path.relative(root, file).split(path.sep).join("/");
  const html = await readFile(file, "utf8");
  // Preserve Search Console ownership tokens byte-for-byte.
  if (/^google[a-f0-9]+\.html$/.test(relative) && html.trim() === `google-site-verification: ${relative}`) continue;
  const indexable = INDEXABLE_FILES.has(relative);
  const robotsContent = indexable
    ? "index,follow,max-image-preview:large"
    : relative === "agents/index.html"
      ? "noindex,follow,noarchive"
      : "noindex,follow";
  let next = setRobots(html, robotsContent);
  next = setLlmsDiscovery(next, indexable);
  if (next !== html) await writeFile(file, next, "utf8");
  if (indexable) indexableCount += 1;
  else excludedCount += 1;
}

// A pair can carry frLastmod or enLastmod when only one language changed.
const entries = INDEXABLE_PAIRS.flatMap(({ fr, en, lastmod, frLastmod, enLastmod }) => {
  const frUrl = publicUrl(fr);
  const enUrl = publicUrl(en);
  return [
    `  <url>\n    <loc>${frUrl}</loc>\n    <lastmod>${frLastmod || lastmod}</lastmod>\n    <xhtml:link rel="alternate" hreflang="fr" href="${frUrl}"/>\n    <xhtml:link rel="alternate" hreflang="en" href="${enUrl}"/>\n    <xhtml:link rel="alternate" hreflang="x-default" href="${frUrl}"/>\n  </url>`,
    `  <url>\n    <loc>${enUrl}</loc>\n    <lastmod>${enLastmod || lastmod}</lastmod>\n    <xhtml:link rel="alternate" hreflang="fr" href="${frUrl}"/>\n    <xhtml:link rel="alternate" hreflang="en" href="${enUrl}"/>\n    <xhtml:link rel="alternate" hreflang="x-default" href="${frUrl}"/>\n  </url>`
  ];
});

for (const { file, lang, lastmod } of INDEXABLE_SINGLETONS) {
  const url = publicUrl(file);
  entries.push(`  <url>\n    <loc>${url}</loc>\n    <lastmod>${lastmod}</lastmod>\n    <xhtml:link rel="alternate" hreflang="${lang}" href="${url}"/>\n    <xhtml:link rel="alternate" hreflang="x-default" href="${url}"/>\n  </url>`);
}

const sitemap = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
${entries.join("\n")}
</urlset>
`;
await writeFile(path.join(root, "sitemap.xml"), sitemap, "utf8");

console.log(`Indexing scope: ${indexableCount} indexable pages, ${excludedCount} excluded HTML files.`);
