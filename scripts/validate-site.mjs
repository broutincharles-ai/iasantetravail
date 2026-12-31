import { resourceDirectory } from "./resource-directory.mjs";
import { access, readdir, readFile } from "node:fs/promises";
import path from "node:path";
import {
  INDEXABLE_EN_FILES,
  INDEXABLE_FILES,
  INDEXABLE_FR_FILES,
  INDEXABLE_PAIRS,
  publicUrl
} from "./indexing-scope.mjs";

const root = process.cwd();
const ignoredDirectories = new Set([".git", "newsletter-backend", "node_modules"]);

async function files(directory = root) {
  const entries = await readdir(directory, { withFileTypes: true });
  const result = [];
  for (const entry of entries) {
    if (ignoredDirectories.has(entry.name) || entry.name.startsWith("demo-")) continue;
    const absolute = path.join(directory, entry.name);
    if (entry.isDirectory()) result.push(...await files(absolute));
    else result.push(absolute);
  }
  return result;
}

const allFiles = await files();
const htmlFiles = allFiles.filter(file => file.endsWith(".html"));
const cssFiles = allFiles.filter(file => file.endsWith(".css"));
const errors = [];
let checkedLinks = 0;
const htmlCache = new Map();
const indexableTitles = new Map();
const indexableDescriptions = new Map();
const bilingualPages = new Map(INDEXABLE_PAIRS.map(({ fr, en }) => [fr, en]));

async function cachedHtml(file) {
  if (!htmlCache.has(file)) htmlCache.set(file, await readFile(file, "utf8"));
  return htmlCache.get(file);
}

function targetPath(source, raw) {
  const clean = raw.split("#")[0].split("?")[0];
  if (!clean) return null;
  const decoded = decodeURIComponent(clean);
  const absolute = decoded.startsWith("/")
    ? path.join(root, decoded)
    : path.resolve(path.dirname(source), decoded);
  return path.extname(absolute) ? absolute : path.join(absolute, "index.html");
}

function metaContent(html, name) {
  const tag = (html.match(/<meta\b[^>]*>/gi) || [])
    .find(candidate => new RegExp(`name=["']${name}["']`, "i").test(candidate));
  return tag?.match(/content=(["'])([\s\S]*?)\1/i)?.[2] || "";
}

function metadataCount(head, attribute, value) {
  return (head.match(new RegExp(`<meta\\b(?=[^>]*${attribute}=["']${value}["'])[^>]*>`, "gi")) || []).length;
}

function linkCount(head, rel) {
  return (head.match(new RegExp(`<link\\b(?=[^>]*rel=["']${rel}["'])[^>]*>`, "gi")) || []).length;
}

function linkHref(head, rel) {
  const tag = (head.match(/<link\b[^>]*>/gi) || [])
    .find(candidate => new RegExp(`rel=["']${rel}["']`, "i").test(candidate));
  return tag?.match(/href=["']([^"']*)/i)?.[1] || "";
}

function linksByRel(head, rel) {
  return (head.match(/<link\b[^>]*>/gi) || [])
    .filter(candidate => new RegExp(`rel=["']${rel}["']`, "i").test(candidate));
}

function alternateHref(head, lang) {
  const tag = (head.match(/<link\b[^>]*>/gi) || [])
    .find(candidate => /rel=["']alternate["']/i.test(candidate) && new RegExp(`hreflang=["']${lang}["']`, "i").test(candidate));
  return tag?.match(/href=["']([^"']*)/i)?.[1] || "";
}

function schemaTypes(entity) {
  const value = entity?.["@type"];
  return Array.isArray(value) ? value : value ? [value] : [];
}

function topLevelSchemaNodes(value) {
  const roots = Array.isArray(value) ? value : [value];
  return roots.flatMap(root => Array.isArray(root?.["@graph"]) ? root["@graph"] : [root]);
}

for (const file of htmlFiles) {
  const html = await readFile(file, "utf8");
  const relative = path.relative(root, file).split(path.sep).join("/");
  // Search Console ownership tokens are verification responses, not HTML pages.
  if (/^google[a-f0-9]+\.html$/.test(relative) && html.trim() === `google-site-verification: ${relative}`) continue;
  const markup = html
    .replace(/<script\b[\s\S]*?<\/script>/gi, "")
    .replace(/<style\b[\s\S]*?<\/style>/gi, "");
  // Ids written inside scripts (templates, regular expressions) are not part of the page.
  const ids = [...markup.matchAll(/\bid=["']([^"']+)["']/gi)].map(match => match[1]);
  const duplicates = [...new Set(ids.filter((id, index) => ids.indexOf(id) !== index))];
  if (duplicates.length) errors.push(`${path.relative(root, file)}: duplicate id(s): ${duplicates.join(", ")}`);

  // A page-specific table of contents must point to sections on this page.
  for (const nav of markup.matchAll(/<nav\b[^>]*class=["']page-nav["'][^>]*>([\s\S]*?)<\/nav>/gi)) {
    if (!/class=["']page-nav-inner["']/.test(nav[1]) || !/class=["']page-nav-links["']/.test(nav[1])) {
      errors.push(`${relative}: page navigation is missing its shared layout`);
    }
    for (const link of nav[1].matchAll(/href=["']#([^"']+)["']/gi)) {
      if (!ids.includes(decodeURIComponent(link[1]))) {
        errors.push(`${relative}: page navigation points to missing #${link[1]}`);
      }
    }
  }

  // The vertical contents list repeats the header bar, link for link.
  const contentsLinks = pattern => [...(markup.match(pattern)?.[0] || "").matchAll(/href=["'](#[^"']+)["']/gi)].map(match => match[1]).join(" ");
  const sideLinks = contentsLinks(/<!-- page-side:start -->[\s\S]*?<!-- page-side:end -->/);
  const hasSideBar = /<nav\b[^>]*class=["']page-nav["'][^>]*\bdata-side\b/i.test(markup);
  if (hasSideBar !== Boolean(sideLinks) || (sideLinks && sideLinks !== contentsLinks(/<nav\b[^>]*class=["']page-nav["'][^>]*>[\s\S]*?<\/nav>/i))) {
    errors.push(`${relative}: vertical page contents differ from the header bar (run render-static-navigation.mjs)`);
  }

  const hasNoindex = /<meta\b[^>]*name=["']robots["'][^>]*content=["'][^"']*noindex/i.test(html);
  const shouldIndex = INDEXABLE_FILES.has(relative);
  if (shouldIndex && hasNoindex) errors.push(`${relative}: allowlisted page must be indexable`);
  if (!shouldIndex && !hasNoindex) errors.push(`${relative}: page outside the indexable allowlist must be noindex`);
  if (shouldIndex) {
    // Audience measurement is loaded only after consent, by the shared consent script.
    const consentLoaders = [...html.matchAll(/<script\b[^>]*src=["']\/assets\/js\/consent\.js(?:\?[^"']*)?["'][^>]*><\/script>/g)].length;
    const directGoogleTag = /googletagmanager\.com\/gtag\/js|gtag\(['"]config['"]/.test(html);
    if (consentLoaders !== 1 || directGoogleTag) {
      errors.push(`${relative}: audience measurement must load only through assets/js/consent.js (found ${consentLoaders} consent loader(s)${directGoogleTag ? " and a direct Google tag" : ""})`);
    }
    // The language script reads the hreflang links, so it must come after them.
    const headHtml = html.match(/<head>[\s\S]*?<\/head>/i)?.[0] || "";
    const languageScript = headHtml.search(/<script\b[^>]*src=["']\/assets\/js\/language-routing\.js/i);
    const lastAlternate = [...headHtml.matchAll(/<link\b[^>]*rel=["']alternate["'][^>]*>/gi)].pop()?.index ?? -1;
    if (languageScript === -1) errors.push(`${relative}: language detection script missing`);
    else if (languageScript < lastAlternate) errors.push(`${relative}: language detection script must follow the hreflang links`);
  }

  for (const match of markup.matchAll(/\b(?:href|src)=["']([^"']+)["']/gi)) {
    const raw = match[1];
    if (/^(?:https?:|mailto:|tel:|data:|javascript:|#)/i.test(raw)) continue;
    const target = targetPath(file, raw);
    if (!target) continue;
    checkedLinks += 1;
    try {
      await access(target);
    } catch {
      errors.push(`${path.relative(root, file)}: missing ${raw}`);
      continue;
    }
    const fragment = raw.includes("#") ? decodeURIComponent(raw.split("#")[1].split("?")[0]) : "";
    if (fragment && target.endsWith(".html")) {
      const targetHtml = await cachedHtml(target);
      const escaped = fragment.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      if (!new RegExp(`\\bid=["']${escaped}["']`, "i").test(targetHtml)) {
        errors.push(`${path.relative(root, file)}: missing fragment #${fragment} in ${path.relative(root, target)}`);
      }
    }
  }

  for (const block of html.matchAll(/<script[^>]+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)) {
    try {
      const schema = JSON.parse(block[1]);
      if (shouldIndex) {
        for (const entity of topLevelSchemaNodes(schema)) {
          const types = schemaTypes(entity);
          const entityId = String(entity["@id"] || "");
          const entityUrl = String(entity.url || "");
          const hasExternalCanonicalUrl = entityUrl && !entityUrl.startsWith("https://www.iasantetravail.com/");
          const isSiteEntity = !hasExternalCanonicalUrl && (
            entityId.startsWith("https://www.iasantetravail.com/")
            || entityUrl.startsWith("https://www.iasantetravail.com/")
          );
          const isEditorialArticle = types.some(type => ["Article", "TechArticle", "MedicalWebPage"].includes(type))
            && (entity.mainEntityOfPage || isSiteEntity);
          if (isEditorialArticle && !entity.datePublished) errors.push(`${relative}: editorial article JSON-LD requires datePublished`);
          if (isEditorialArticle && !entity.dateModified) errors.push(`${relative}: editorial article JSON-LD requires dateModified`);
          if (isSiteEntity && entity.author) {
            if (entity.author["@id"] !== "https://www.iasantetravail.com/a-propos/#person") {
              errors.push(`${relative}: JSON-LD author must reuse the stable Person @id`);
            }
          }
          if (isSiteEntity && entity.publisher) {
            if (entity.publisher["@id"] !== "https://www.iasantetravail.com/#organization") {
              errors.push(`${relative}: JSON-LD publisher must reuse the stable Organization @id`);
            }
          }
        }
      }
    } catch {
      errors.push(`${path.relative(root, file)}: invalid JSON-LD`);
    }
  }

  for (const match of html.matchAll(/https:\/\/(?:[a-z]{2}\.)?linkedin\.com\/in\/[^"'\s<]+/gi)) {
    if (match[0] !== "https://www.linkedin.com/in/charles-broutin-a03932201") {
      errors.push(`${relative}: unexpected LinkedIn identity URL ${match[0]}`);
    }
  }
}

for (const file of cssFiles) {
  const css = await readFile(file, "utf8");
  for (const match of css.matchAll(/url\(\s*["']?([^"')]+)["']?\s*\)/gi)) {
    const raw = match[1].trim();
    if (/^(?:https?:|data:|#|%23)/i.test(raw)) continue;
    const target = targetPath(file, raw);
    if (!target) continue;
    checkedLinks += 1;
    try {
      await access(target);
    } catch {
      errors.push(`${path.relative(root, file)}: missing ${raw}`);
    }
  }
}

for (const file of htmlFiles) {
  const html = await readFile(file, "utf8");
  const relative = path.relative(root, file).split(path.sep).join("/");
  if (!INDEXABLE_FILES.has(relative)) continue;
  const head = html.match(/<head>[\s\S]*?<\/head>/i)?.[0] || "";
  const staticHeader = html.match(/<header\b[^>]*class=["'][^"']*\bsite-system-header\b[^>]*>[\s\S]*?<\/header>/i)?.[0] || "";
  const hasStaticFooter = /<footer\b[^>]*class=["'][^"']*\bsite-system-footer\b/i.test(html);
  const isPreconisationsApp = relative === "outils/preconisations/index.html";
  const citationLinks = relative.startsWith("en/") ? ["/en/publications/", "/en/collaborate/"] : ["/publications/", "/collaborer/"];
  const footer = html.match(/<footer\b[^>]*class="site-system-footer"[^>]*>[\s\S]*?<\/footer>/i)?.[0] || "";
  for (const link of citationLinks) if (!footer.includes('href="' + link + '"')) errors.push(relative + ": missing footer link " + link);
  if (!staticHeader || !hasStaticFooter) errors.push(`${relative}: indexable pages require static navigation and footer`);
  const english = relative.startsWith("en/");
  if (isPreconisationsApp && (!html.includes('class="site-header"') || !html.includes('class="page-footer"') || !html.includes('href="https://www.iasantetravail.com/outils/"'))) errors.push(`${relative}: application navigation and return to Tools are required`);
  const requiredNavigation = english
    ? ["/en/ai-safety/", "/en/pathways/collective-risks/", "/en/pathways/prevent/", "/en/benchmark/", "/en/publications/", "/en/observatory/", "/en/reading/", "/en/about/", "/en/actions/"]
    : ["/securite-ia/", "/parcours/risques-collectifs/", "/parcours/prevenir/", "/benchmark/", "/publications/", "/observatoire/", "/lecture/", "/a-propos/", "/actions/"];
  for (const href of requiredNavigation) {
    if (!staticHeader.includes(`href="${href}"`)) errors.push(`${relative}: missing static navigation link to ${href}`);
  }
  const titleCount = [...head.matchAll(/<title\b/gi)].length;
  const descriptionCount = metadataCount(head, "name", "description");
  const canonicalCount = linkCount(head, "canonical");
  const describedbyLinks = linksByRel(head, "describedby");
  const title = head.match(/<title[^>]*>([^<]+)<\/title>/i)?.[1].replace(/&amp;/g, "&").trim() || "";
  const description = metaContent(head, "description").trim();
  const documentMarkup = html.replace(/<script\b[\s\S]*?<\/script>/gi, "");
  const h1Count = [...documentMarkup.matchAll(/<h1\b/gi)].length;
  if (titleCount !== 1) errors.push(`${path.relative(root, file)}: expected exactly one title in head, found ${titleCount}`);
  if (descriptionCount !== 1) errors.push(`${path.relative(root, file)}: expected exactly one meta description, found ${descriptionCount}`);
  if (canonicalCount !== 1 && !file.endsWith("404.html")) errors.push(`${path.relative(root, file)}: expected exactly one canonical, found ${canonicalCount}`);
  if (describedbyLinks.length !== 1) {
    errors.push(`${relative}: expected exactly one llms.txt discovery link, found ${describedbyLinks.length}`);
  } else if (!/\bhref=["']\/llms\.txt["']/i.test(describedbyLinks[0]) || !/\btype=["']text\/plain["']/i.test(describedbyLinks[0])) {
    errors.push(`${relative}: describedby link must target /llms.txt with type text/plain`);
  }
  if (!title) errors.push(`${path.relative(root, file)}: title missing`);
  else if (title.length > 70) errors.push(`${path.relative(root, file)}: title is ${title.length} characters; keep it at 70 or fewer`);
  if (!description) errors.push(`${path.relative(root, file)}: meta description missing`);
  else if (description.length > 180) errors.push(`${path.relative(root, file)}: meta description is ${description.length} characters; keep it at 180 or fewer`);
  if (title) {
    if (indexableTitles.has(title)) errors.push(`${relative}: duplicate title also used by ${indexableTitles.get(title)}`);
    else indexableTitles.set(title, relative);
  }
  if (description) {
    if (indexableDescriptions.has(description)) errors.push(`${relative}: duplicate meta description also used by ${indexableDescriptions.get(description)}`);
    else indexableDescriptions.set(description, relative);
  }
  if (h1Count !== 1) errors.push(`${path.relative(root, file)}: expected exactly one h1, found ${h1Count}`);
  const requiredSocialMetadata = [
    ["property", "og:title"], ["property", "og:description"], ["property", "og:url"],
    ["property", "og:type"], ["property", "og:site_name"], ["name", "twitter:card"],
    ["name", "twitter:title"], ["name", "twitter:description"],
    ["property", "og:image"], ["property", "og:image:alt"], ["name", "twitter:image"], ["name", "twitter:image:alt"]
  ];
  for (const [attribute, value] of requiredSocialMetadata) {
    const count = metadataCount(head, attribute, value);
    if (count !== 1) errors.push(`${path.relative(root, file)}: expected exactly one ${value}, found ${count}`);
  }
  const socialImage = metaContent(head.replaceAll("property=", "name="), "og:image");
  if (!socialImage.startsWith("https://www.iasantetravail.com/assets/images/")) errors.push(`${relative}: social image must use a canonical site asset`);
  else {
    const imagePath = path.join(root, new URL(socialImage).pathname);
    try {
      const imageBytes = await readFile(imagePath);
      if (imageBytes.toString("hex", 0, 8) !== "89504e470d0a1a0a") throw new Error("PNG expected");
      const width = metaContent(head.replaceAll("property=", "name="), "og:image:width");
      const height = metaContent(head.replaceAll("property=", "name="), "og:image:height");
      if (Number(width) !== imageBytes.readUInt32BE(16) || Number(height) !== imageBytes.readUInt32BE(20)) errors.push(`${relative}: social image dimensions disagree with the file`);
    } catch { errors.push(`${relative}: missing or invalid social image`); }
  }
  if (metaContent(head, "twitter:image") !== socialImage) errors.push(`${relative}: Twitter image must match Open Graph image`);
  const canonical = linkHref(head, "canonical");
  if (canonical !== publicUrl(relative)) errors.push(relative + ": canonical must be " + publicUrl(relative));
  for (const tag of head.match(/<meta\b[^>]*>/gi) || []) {
    if (!/\bname=["'](?:robots|bingbot|googlebot|oai-searchbot|perplexitybot)["']/i.test(tag)) continue;
    if (/\b(?:noindex|nofollow|nosnippet|none)\b|max-snippet\s*:\s*0\b/i.test(tag)) {
      errors.push(relative + ": search preview or indexing restricted by " + tag);
    }
  }
  if (canonical && !canonical.startsWith("https://www.iasantetravail.com/")) {
    errors.push(`${path.relative(root, file)}: canonical must use the absolute www HTTPS domain`);
  }
  const ogUrl = metaContent(head.replaceAll("property=", "name="), "og:url");
  if (canonical && ogUrl && canonical !== ogUrl) errors.push(`${path.relative(root, file)}: og:url must match canonical`);
}

const robots = await readFile(path.join(root, "robots.txt"), "utf8");
if (!/^Sitemap: https:\/\/www\.iasantetravail\.com\/sitemap\.xml$/m.test(robots)) {
  errors.push("robots.txt: canonical sitemap declaration missing");
}
if (/Disallow:\s*\/$/m.test(robots)) errors.push("robots.txt: site root must not be blocked");

// This static site has a simple public policy. A path restriction should be
// reviewed against the sitemap and the data links before introducing it.
const publicAgents = new Set(["*", "googlebot", "google-extended", "bingbot", "oai-searchbot",
  "claude-searchbot", "claude-user", "chatgpt-user", "perplexitybot", "perplexity-user"]);
let group = [];
let hasRule = false;
for (const line of robots.split(/\r?\n/)) {
  const match = line.split("#")[0].trim().match(/^([a-z-]+)\s*:\s*(.*)$/i);
  if (!match) continue;
  const [, field, value] = match.map(part => part.toLowerCase());
  if (field === "user-agent") {
    if (hasRule) group = [];
    group.push(value);
    hasRule = false;
  } else if (field === "allow" || field === "disallow") {
    hasRule = true;
    if (field === "disallow" && value && group.some(agent => publicAgents.has(agent))) {
      errors.push("robots.txt: review access for " + group.join(", ") + " at " + value);
    }
  }
}

const agentResourceRelative = "agents/index.html";
const agentResourceUrl = "https://www.iasantetravail.com/agents/";
const agentMachineResources = [
  ["agents/ai-manager-resources.json", `${agentResourceUrl}ai-manager-resources.json`],
  ["agents/ai-manager-questions-en.md", `${agentResourceUrl}ai-manager-questions-en.md`],
  ["agents/ai-manager-questions-fr.md", `${agentResourceUrl}ai-manager-questions-fr.md`],
  ["agents/assessment-template.json", `${agentResourceUrl}assessment-template.json`]
];
const agentResource = await cachedHtml(path.join(root, agentResourceRelative));
const agentResourceHead = agentResource.match(/<head>[\s\S]*?<\/head>/i)?.[0] || "";
if (!/<meta\b[^>]*name=["']robots["'][^>]*content=["'][^"']*noindex/i.test(agentResourceHead)) {
  errors.push(`${agentResourceRelative}: agent resource must remain noindex`);
}
if (linkHref(agentResourceHead, "canonical") !== agentResourceUrl) {
  errors.push(`${agentResourceRelative}: canonical must point to ${agentResourceUrl}`);
}
const agentDescribedbyLinks = linksByRel(agentResourceHead, "describedby");
if (agentDescribedbyLinks.length !== 1 || !/\bhref=["']\/llms\.txt["']/i.test(agentDescribedbyLinks[0]) || !/\btype=["']text\/plain["']/i.test(agentDescribedbyLinks[0])) {
  errors.push(`${agentResourceRelative}: expected one describedby link to /llms.txt with type text/plain`);
}
if (INDEXABLE_FILES.has(agentResourceRelative)) {
  errors.push(`${agentResourceRelative}: agent resource must remain outside the public indexing allowlist`);
}
const agentResourceMarkup = agentResource.replace(/<script\b[\s\S]*?<\/script>/gi, "").replace(/<style\b[\s\S]*?<\/style>/gi, "");
if ([...agentResourceMarkup.matchAll(/<h1\b/gi)].length !== 1) {
  errors.push(`${agentResourceRelative}: expected exactly one h1`);
}
if (/\bdata:[^\s"')]+/i.test(agentResource)) {
  errors.push(`${agentResourceRelative}: embedded data URI remains; expose machine resources and assets as normal files`);
}
const embeddedAgentDataMatch = agentResource.match(/<script[^>]+id=["']agent-resource-data["'][^>]*>([\s\S]*?)<\/script>/i);
let embeddedAgentData;
try {
  embeddedAgentData = JSON.parse(embeddedAgentDataMatch?.[1] || "");
} catch {
  errors.push(`${agentResourceRelative}: embedded agent resource JSON is invalid`);
}
try {
  const exportedAgentData = JSON.parse(await readFile(path.join(root, "agents/ai-manager-resources.json"), "utf8"));
  if (JSON.stringify(exportedAgentData) !== JSON.stringify(embeddedAgentData)) {
    errors.push("agents/ai-manager-resources.json: exported data must match the HTML resource payload");
  }
  if (exportedAgentData.questions?.length !== 10) {
    errors.push("agents/ai-manager-resources.json: expected exactly ten management questions");
  }
} catch {
  errors.push("agents/ai-manager-resources.json: invalid or missing JSON");
}
try {
  const exportedTemplate = JSON.parse(await readFile(path.join(root, "agents/assessment-template.json"), "utf8"));
  if (JSON.stringify(exportedTemplate) !== JSON.stringify(embeddedAgentData?.template)) {
    errors.push("agents/assessment-template.json: exported template must match the HTML resource payload");
  }
} catch {
  errors.push("agents/assessment-template.json: invalid or missing JSON");
}
for (const file of htmlFiles) {
  const relative = path.relative(root, file).split(path.sep).join("/");
  if (!INDEXABLE_FILES.has(relative)) continue;
  const markup = (await cachedHtml(file)).replace(/<script\b[\s\S]*?<\/script>/gi, "").replace(/<style\b[\s\S]*?<\/style>/gi, "");
  if (/href=["'](?:https:\/\/www\.iasantetravail\.com)?\/agents\//i.test(markup)) {
    errors.push(`${relative}: human-facing indexed page must not link to the agent-only resource`);
  }
}

const llms = await readFile(path.join(root, "llms.txt"), "utf8");
if (!llms.includes(agentResourceUrl)) {
  errors.push("llms.txt: agent resource declaration missing");
}
for (const [, url] of agentMachineResources) {
  if (!llms.includes(url)) errors.push(`llms.txt: machine-readable agent resource missing: ${url}`);
}

const languageRouting = await readFile(path.join(root, "assets/js/language-routing.js"), "utf8");
const languageRedirects = [...languageRouting.matchAll(/\blocation\.(?:replace|assign)\s*\(|\blocation\.href\s*=/g)].length;
if (languageRedirects > 1 || (languageRedirects === 1 && !languageRouting.includes('window.location.pathname === "/" && preferred === "en"'))) {
  errors.push("assets/js/language-routing.js: only the language-neutral homepage may switch language automatically; other language URLs must stay where they are");
}
const consentScript = await readFile(path.join(root, "assets/js/consent.js"), "utf8");
if (!consentScript.includes('MEASUREMENT_ID = "G-RKEJVY4XVC"')) errors.push("assets/js/consent.js: Google Analytics measurement ID missing");

const sitemap = await readFile(path.join(root, "sitemap.xml"), "utf8");
const expectedSitemapUrls = new Set([...INDEXABLE_FILES].map(publicUrl));
const actualSitemapUrls = new Set([...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(match => match[1]));
if (actualSitemapUrls.has(agentResourceUrl)) errors.push("sitemap.xml: agent resource must remain absent");
for (const expected of expectedSitemapUrls) {
  if (!actualSitemapUrls.has(expected)) errors.push(`sitemap.xml: allowlisted URL missing: ${expected}`);
}
for (const actual of actualSitemapUrls) {
  if (!expectedSitemapUrls.has(actual)) errors.push(`sitemap.xml: URL outside the indexable allowlist: ${actual}`);
}
if (actualSitemapUrls.size !== expectedSitemapUrls.size) errors.push(`sitemap.xml: expected exactly ${expectedSitemapUrls.size} URLs, found ${actualSitemapUrls.size}`);

const directoryRecords = [];
for (const [indexFile, languageFiles] of [
  ["assets/js/search-index.js", INDEXABLE_FR_FILES],
  ["assets/js/search-index-en.js", INDEXABLE_EN_FILES]
]) {
  const source = await readFile(path.join(root, indexFile), "utf8");
  const records = JSON.parse(source.replace(/^window\.SEARCH_INDEX\s*=\s*/, "").replace(/;\s*$/, ""));
  const jsonFile = languageFiles === INDEXABLE_FR_FILES ? "assets/data/search-fr.json" : "assets/data/search-en.json";
  if (JSON.stringify(records) !== (await readFile(path.join(root, jsonFile), "utf8")).trim()) {
    errors.push(jsonFile + ": search results differ from " + indexFile);
  }
  directoryRecords.push(...records);
  const expectedUrls = new Set(languageFiles.map(relative => relative === "index.html" ? "" : relative.replace(/index\.html$/, "")));
  const actualUrls = new Set(records.map(record => record.url));
  if (records.length !== languageFiles.length) errors.push(`${indexFile}: expected exactly ${languageFiles.length} pages, found ${records.length}`);
  for (const expected of expectedUrls) if (!actualUrls.has(expected)) errors.push(`${indexFile}: missing ${expected || "/"}`);
  for (const actual of actualUrls) if (!expectedUrls.has(actual)) errors.push(`${indexFile}: unexpected ${actual}`);
}

if (llms !== resourceDirectory(directoryRecords)) {
  errors.push("llms.txt: rebuild the bilingual directory with node scripts/build-search-index.mjs");
}

// The same measurements are published in both languages. Every CSV must have
// a visible link, a matching Dataset distribution and a public local file.
for (const fr of ["benchmark/employeur/index.html", "benchmark/workplacebench/index.html", "benchmark/medecin-du-travail/index.html", "benchmark/droit-lean/index.html"]) {
  const sources = [];
  for (const file of [fr, bilingualPages.get(fr)]) {
    const html = await cachedHtml(path.join(root, file));
    const nodes = [...html.matchAll(/<script[^>]+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)]
      .flatMap(block => topLevelSchemaNodes(JSON.parse(block[1])));
    const data = nodes.find(node => node.mainEntity?.["@type"] === "Dataset")?.mainEntity;
    if (data?.["@id"] !== publicUrl(fr) + "#dataset" || !data?.name || !data?.description || !data?.distribution?.length) {
      errors.push(file + ": missing or incomplete benchmark Dataset");
      continue;
    }
    const downloads = data.distribution.map(item => item.contentUrl).sort();
    const links = [...html.matchAll(/<a\b[^>]*\bhref=["'](\/benchmark\/[^"']+\.csv)["']/gi)]
      .map(match => new URL(match[1], publicUrl(fr)).href);
    if (JSON.stringify([...new Set(links)].sort()) !== JSON.stringify(downloads)) {
      errors.push(file + ": CSV links differ from Dataset metadata");
    }
    for (const item of data.distribution) {
      if (item["@type"] !== "DataDownload" || item.encodingFormat !== "text/csv" ||
          !item.contentUrl.startsWith(publicUrl(fr)) || !llms.includes("(" + item.contentUrl + ")")) {
        errors.push(file + ": check DataDownload metadata and directory link for " + item.contentUrl);
      }
    }
    sources.push(downloads);
  }
  if (JSON.stringify(sources[0]) !== JSON.stringify(sources[1])) errors.push(fr + ": FR/EN distributions differ");
}

for (const [frPage, enPage] of bilingualPages) {
  const expected = { fr: publicUrl(frPage), en: publicUrl(enPage) };
  for (const [relative, lang] of [[frPage, "fr"], [enPage, "en"]]) {
    const html = await cachedHtml(path.join(root, relative));
    const documentMarkup = html.replace(/<script\b[\s\S]*?<\/script>/gi, "");
    const h1Count = [...documentMarkup.matchAll(/<h1\b/gi)].length;
    if (h1Count !== 1) errors.push(`${relative}: expected exactly one h1, found ${h1Count}`);
    if (!new RegExp(`<html[^>]+lang=["']${lang}["']`, "i").test(html)) errors.push(`${relative}: html lang must be ${lang}`);
    const head = html.match(/<head>[\s\S]*?<\/head>/i)?.[0] || "";
    if (!alternateHref(head, "fr")) errors.push(`${relative}: French hreflang missing`);
    if (!alternateHref(head, "en")) errors.push(`${relative}: English hreflang missing`);
    if (alternateHref(head, "fr") !== expected.fr) errors.push(`${relative}: French hreflang must point to ${expected.fr}`);
    if (alternateHref(head, "en") !== expected.en) errors.push(`${relative}: English hreflang must point to ${expected.en}`);
  }
}

// The English Research shortcut and menu must continue to open the bibliography.
const researchAlias = await readFile(path.join(root, "en/research/index.html"), "utf8");
if (INDEXABLE_FILES.has("en/research/index.html") ||
    !researchAlias.includes('http-equiv="refresh" content="0; url=/en/publications/"') ||
    linkHref(researchAlias, "canonical") !== publicUrl("en/publications/index.html")) {
  errors.push("en/research/: expected the publications redirect and canonical URL");
}

// The French Recherche shortcut and menu must also open the bibliography.
const rechercheAlias = await readFile(path.join(root, "recherche/index.html"), "utf8");
if (INDEXABLE_FILES.has("recherche/index.html") ||
    !rechercheAlias.includes('http-equiv="refresh" content="0; url=/publications/"') ||
    linkHref(rechercheAlias, "canonical") !== publicUrl("publications/index.html")) {
  errors.push("recherche/: expected the publications redirect and canonical URL");
}

// The former T1 questionnaires (evaluer/impact/) now redirect to the single assessment tool (/evaluer/).

if (errors.length) {
  console.error(errors.join("\n"));
  process.exitCode = 1;
} else {
  console.log(`Validation passed: ${htmlFiles.length} HTML and ${cssFiles.length} CSS files, ${checkedLinks} local references, no duplicate IDs.`);
}
