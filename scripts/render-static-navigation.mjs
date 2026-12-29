// Renders the shared site shell (assets/js/unified-navigation.js) into every page and
// normalises the shared part of each <head>. Idempotent: run it after changing the
// navigation, adding a page or editing a page head.
//
//   node scripts/render-static-navigation.mjs
//
// The browser script only rebuilds a header whose static markup is older than NAVIGATION_VERSION,
// so pages stay complete (and readable by crawlers) without JavaScript.
import { readFile, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { INDEXABLE_FILES } from "./indexing-scope.mjs";

const require = createRequire(import.meta.url);
const { renderNavigationShell, NAVIGATION_VERSION } = require("../assets/js/unified-navigation.js");

// Pages that carry the shell besides the indexable ones.
export const SHELL_EXTRA_FILES = [
  "confidentialite/index.html",
  "mentions-legales/index.html",
  "en/privacy/index.html",
  "en/legal-notice/index.html",
  "404.html"
];
// Legal pages share one layout; their body classes used to be added by script after the first paint.
const LEGAL_FILES = new Set(["confidentialite/index.html", "mentions-legales/index.html", "en/privacy/index.html", "en/legal-notice/index.html"]);
const LEGAL_BODY_CLASSES = ["page-shell-v2", "legal-refresh"];
// Built by the Préconisations app (React): the site shell goes around its root, never inside it.
const APP_FILE = "outils/preconisations/index.html";

const ASSETS = {
  fontsCss: "/assets/css/fonts.css?v=1.0",
  uxCss: "/assets/css/ux-improvements.css?v=1.1",
  readabilityCss: "/assets/css/readability.css?v=1.0",
  editorialCss: "/assets/css/editorial-consistency.css?v=1.1",
  shellCss: "/assets/css/unified-navigation.css?v=9.0",
  nojsCss: "/assets/css/navigation-nojs.css?v=2.2",
  sideCss: "/assets/css/page-side.css?v=1.0",
  appShellCss: "/assets/css/preconisations-shell.css?v=1.2",
  navJs: `/assets/js/unified-navigation.js?v=${NAVIGATION_VERSION}`,
  uxJs: "/assets/js/ux-improvements.js?v=1.5",
  consentJs: "/assets/js/consent.js?v=1.1",
  languageJs: "/assets/js/language-routing.js?v=2.2"
};

// Pages that keep the horizontal contents bar on wide screens: the assessment tool needs the full width,
// and the short index pages (two to five entries) would only repeat their own list.
const HORIZONTAL_CONTENTS = new Set([
  "evaluer/index.html", "en/evaluate/index.html",
  "risques-prevention/index.html", "en/risks/index.html",
  "publications/index.html", "en/publications/index.html"
]);
// The page banner: the vertical contents list starts right after it.
const BANNER_CLASSES = ["artwork-free-hero", "collection-hero", "bench-masthead", "economic-hero", "demo-article-hero", "article-masthead"];

const escapeRegExp = value => value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const assetTag = (name, file) => new RegExp(`[ \\t]*<(?:link|script)\\b[^>]*(?:href|src)=["'][^"']*/${escapeRegExp(file)}(?:\\?[^"']*)?["'][^>]*>(?:</script>)?[ \\t]*\\n?`, "gi");

const INTERIOR_FAMILIES = {
  guides: ["understand-editorial-v3", "governance-editorial-v3", "spsti-editorial-v3", "cse-editorial-v2", "risk-intro-page", "risk-resource-page", "economic-risk-page", "reco-page"],
  reading: ["reading-simple", "reading-redesign", "demo-reading-article", "editorial-publication", "collection-page", "about-focused", "ai-safety-publications"],
  tools: ["tools-page", "evaluer-work-monitor-v3"]
};

function interiorStyles(html, file) {
  if (file === "index.html" || file === "en/index.html") return [];
  const classes = new Set((html.match(/<body\b[^>]*\bclass=["']([^"']*)/i)?.[1] || "").split(/\s+/));
  const family = file === APP_FILE ? "tools" : Object.keys(INTERIOR_FAMILIES)
    .find(key => INTERIOR_FAMILIES[key].some(name => classes.has(name)));
  const sheets = ["interior", ...(family ? [`interior-${family}`] : [])];
  return sheets.map(name => `<link rel="stylesheet" media="screen" href="/assets/css/${name}.css?v=1.3">`);
}

// End of the element whose opening tag starts at `start` (same-name tags can be nested).
function elementEnd(html, start) {
  const name = html.slice(start).match(/^<([a-z0-9]+)/i)[1];
  const tags = new RegExp(`<(/?)${name}\\b[^>]*>`, "gi");
  tags.lastIndex = start;
  let depth = 0;
  for (let tag = tags.exec(html); tag; tag = tags.exec(html)) {
    depth += tag[1] ? -1 : 1;
    if (!depth) return tags.lastIndex;
  }
  throw new Error(`Unclosed <${name}>`);
}

// Wide screens: the page contents as a vertical list beside the text (assets/css/page-side.css).
// It repeats the links of the header bar, which narrower screens keep as a menu.
function renderSideContents(html, file, pageNav, english) {
  html = html
    .replace(/\s*<!-- page-side:start -->[\s\S]*?<!-- page-side:end -->/g, "")
    .replace(/(<(?:main|article)\b[^>]*?) data-page-side(?=[ >])/g, "$1");
  if (!pageNav || HORIZONTAL_CONTENTS.has(file)) return { html, side: false };
  const links = [...pageNav.matchAll(/<a\b[^>]*href="(#[^"]+)"[^>]*>([\s\S]*?)<\/a>/g)];
  const mainStart = html.search(/<main\b/i);
  const banner = html.slice(mainStart).match(new RegExp(`<(?:section|header)\\b[^>]*class="[^"]*\\b(?:${BANNER_CLASSES.join("|")})\\b[^"]*"[^>]*>`));
  if (!banner) throw new Error(`${file}: no page banner to place the contents after`);
  const bannerStart = mainStart + banner.index;
  let position = elementEnd(html, bannerStart);
  const source = html.slice(position).match(/^\s*(?=<aside\b[^>]*class="[^"]*\barticle-source-banner\b)/);
  if (source) position = elementEnd(html, position + source[0].length);
  // The long guides open on their own detailed contents: the list starts after it.
  const guideContents = html.slice(position).match(/^\s*<!-- chapter-toc:start -->[\s\S]*?<!-- chapter-toc:end -->/);
  if (guideContents) position += guideContents[0].length;
  const label = english ? "On this page" : "Sur cette page";
  const block = `
  <!-- page-side:start --><div class="page-side" id="page-side"><nav class="page-side-nav" aria-label="${english ? "Page contents" : "Sommaire de la page"}"><details open><summary>${label}</summary><ol>${links.map(([, href, text]) => `<li><a href="${href}">${text.trim()}</a></li>`).join("")}</ol></details></nav></div><!-- page-side:end -->`;
  html = html.slice(0, position) + block + html.slice(position);
  // The direct parent of the banner holds the two columns.
  const parent = Math.max(html.lastIndexOf("<main", bannerStart), html.lastIndexOf("<article", bannerStart));
  return { html: html.slice(0, parent) + html.slice(parent).replace(/^<(main|article)\b([^>]*)>/, "<$1$2 data-page-side>"), side: true };
}

function normaliseHead(html, { app, file, side }) {
  let head = html.slice(0, html.search(/<\/head>/i));
  const rest = html.slice(head.length);

  // Third-party requests made before any consent: Google Fonts and the inline Google tag.
  head = head
    .replace(/[ \t]*<link\b[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>[ \t]*\n?/gi, "")
    .replace(/[ \t]*<!--\s*Google tag \(gtag\.js\)\s*-->[ \t]*\n?/gi, "")
    .replace(/[ \t]*<script\b[^>]*googletagmanager\.com\/gtag\/js[^>]*><\/script>[ \t]*\n?/gi, "")
    .replace(/[ \t]*<script>(?:(?!<\/script>)[\s\S])*?gtag\(\s*['"]config['"][\s\S]*?<\/script>[ \t]*\n?/gi, "")
    .replace(/[ \t]*<noscript>\s*<link\b[^>]*navigation-nojs\.css[^>]*>\s*<\/noscript>[ \t]*\n?/gi, "");

  for (const file of [
    "assets/css/fonts.css", "assets/css/ux-improvements.css", "assets/css/readability.css", "assets/css/editorial-consistency.css",
    "assets/css/interior.css", ...Object.keys(INTERIOR_FAMILIES).map(key => `assets/css/interior-${key}.css`),
    "assets/css/unified-navigation.css", "assets/css/page-side.css", "assets/css/navigation-nojs.css", "assets/css/preconisations-shell.css",
    "assets/js/unified-navigation.js", "assets/js/ux-improvements.js", "assets/js/consent.js",
    "assets/js/language-routing.js", "assets/js/site-shell.js"
  ]) head = head.replace(assetTag(file, file), "");

  // Fonts first, so text is laid out with the right metrics.
  const fonts = `<link rel="stylesheet" href="${ASSETS.fontsCss}">`;
  head = /<meta\b[^>]*name=["']viewport["'][^>]*>/i.test(head)
    ? head.replace(/(<meta\b[^>]*name=["']viewport["'][^>]*>)/i, match => `${match}\n  ${fonts}`)
    : head.replace(/(<head\b[^>]*>)/i, match => `${match}\n  ${fonts}`);

  // After the page styles: the minimum text sizes (readability.css), then the shell styles
  // (ID-scoped anyway), then the scripts. The language script stays synchronous and comes after
  // the hreflang links so it can read them before the first paint.
  const tail = [
    `<link rel="stylesheet" href="${ASSETS.uxCss}">`,
    ...(app ? [] : [`<link rel="stylesheet" href="${ASSETS.readabilityCss}">`]),
    `<link rel="stylesheet" href="${ASSETS.shellCss}">`,
    ...(app ? [`<link rel="stylesheet" href="${ASSETS.appShellCss}">`] : []),
    `<link rel="stylesheet" href="${ASSETS.editorialCss}">`,
    ...interiorStyles(html, file),
    ...(side ? [`<link rel="stylesheet" href="${ASSETS.sideCss}">`] : []),
    `<noscript><link rel="stylesheet" href="${ASSETS.nojsCss}"></noscript>`,
    `<script defer src="${ASSETS.navJs}"></script>`,
    `<script defer src="${ASSETS.uxJs}"></script>`,
    `<script defer src="${ASSETS.consentJs}"></script>`,
    `<script src="${ASSETS.languageJs}"></script>`
  ];
  head = `${head.replace(/\s*$/, "")}\n  ${tail.join("\n  ")}\n`;
  // Older copies of the shared scripts left at the end of <body> would load them a second time.
  let body = rest;
  for (const file of ["assets/js/unified-navigation.js", "assets/js/ux-improvements.js", "assets/js/consent.js", "assets/js/language-routing.js", "assets/js/site-shell.js"]) {
    body = body.replace(assetTag(file, file), "");
  }
  return head + body;
}

function renderShell(html, file) {
  const english = file.startsWith("en/");
  const route = "/" + file.replace(/index\.html$/, "");
  const app = file === APP_FILE;
  const headerPattern = /<header\b[^>]*class="[^"]*\b(?:site-header|site-system-header)\b[^"]*"[^>]*>[\s\S]*?<\/header>|<nav\b[^>]*class="[^"]*\bnav glass\b[^"]*"[^>]*>[\s\S]*?<\/nav>/;
  let pageNav = app ? "" : html.match(headerPattern)?.[0].match(/<nav\b[^>]*class="page-nav"[^>]*>[\s\S]*?<\/nav>/)?.[0] || "";
  const contents = renderSideContents(html, file, pageNav, english);
  html = normaliseHead(contents.html, { app, file, side: contents.side });
  if (LEGAL_FILES.has(file)) {
    html = html.replace(/<body\b([^>]*)\bclass="([^"]*)"/i, (match, before, classes) => {
      const list = classes.split(/\s+/).filter(Boolean);
      for (const name of LEGAL_BODY_CLASSES) if (!list.includes(name)) list.push(name);
      return `<body${before}class="${list.join(" ")}"`;
    });
  }

  if (app) {
    const { headerMarkup, footerMarkup, headerOpen, footerOpen } = renderNavigationShell(route, english, "");
    const header = `${headerOpen}${headerMarkup}</header>`;
    const footer = `${footerOpen}${footerMarkup}</footer>`;
    const existingShell = /<header\b[^>]*\bid=["']site-header["'][^>]*>[\s\S]*?<\/header>\s*/i;
    html = existingShell.test(html) ? html.replace(existingShell, () => `${header}\n`) : html.replace(/(<body\b[^>]*>)/i, (match, body) => `${body}\n${header}\n`);
    // The app's own skip link sits inside #root, after the site header: give the page one before it.
    const skipLink = '<a class="skip-link" href="#main-content">Aller à la relecture</a>';
    if (!/<a class="skip-link" href="#main-content">[^<]*<\/a>\s*<header\b[^>]*\bid=["']site-header["']/i.test(html)) {
      html = html.replace(/<header\b[^>]*\bid=["']site-header["']/i, match => `${skipLink}\n${match}`);
    }
    const existingFooter = /<footer\b[^>]*\bid=["']site-footer["'][^>]*>[\s\S]*?<\/footer>\s*/i;
    html = existingFooter.test(html)
      ? html.replace(existingFooter, () => `${footer}\n`)
      : html.replace(/(\s*<script>window\.__PRECONISATIONS_API_ORIGIN__)/, match => `\n${footer}${match}`);
    return html;
  }

  const headerMatch = html.match(headerPattern);
  pageNav = pageNav.replace(/^<nav class="page-nav"(?: data-side)?/, `<nav class="page-nav"${contents.side ? " data-side" : ""}`);
  const { headerMarkup, footerMarkup, headerOpen, footerOpen } = renderNavigationShell(route, english, pageNav);
  const header = `${headerOpen}${headerMarkup}</header>`;
  // Replacements are functions so that "$" in labels or links is never read as a pattern.
  if (headerMatch) html = html.replace(headerMatch[0], () => header);
  else if (/<a\b[^>]*class="skip-link"[^>]*>[\s\S]*?<\/a>/.test(html)) html = html.replace(/(<a\b[^>]*class="skip-link"[^>]*>[\s\S]*?<\/a>)/, match => `${match}\n  ${header}`);
  else html = html.replace(/(<body\b[^>]*>)/i, match => `${match}\n  ${header}`);

  const footer = `${footerOpen}${footerMarkup}</footer>`;
  const footerPattern = /<footer\b[^>]*class="[^"]*\b(?:site-footer|site-system-footer)\b[^"]*"[^>]*>[\s\S]*?<\/footer>/;
  if (footerPattern.test(html)) html = html.replace(footerPattern, () => footer);
  else {
    // Legal pages and the 404 page end with a bare <footer> after <main>, or none at all.
    const bareFooter = /(<\/main>\s*)<footer>[\s\S]*?<\/footer>/i;
    html = bareFooter.test(html)
      ? html.replace(bareFooter, (match, end) => `${end}${footer}`)
      : html.replace(/(<\/main>)/i, match => `${match}\n  ${footer}`);
  }
  return html;
}

const files = [...INDEXABLE_FILES, ...SHELL_EXTRA_FILES];
for (const file of files) {
  const html = await readFile(file, "utf8");
  const next = renderShell(html, file);
  if (next !== html) await writeFile(file, next);
}
console.log(`Rendered site shell ${NAVIGATION_VERSION} on ${files.length} pages.`);
