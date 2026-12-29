(() => {
  "use strict";

  // One source of truth for the site shell (header, menus, footer).
  // Node uses it to write the static markup into every page (scripts/render-static-navigation.mjs);
  // the browser only re-renders a page whose static markup is older than this version.
  const NAVIGATION_VERSION = "9.6";

  // French page -> English equivalent. Used by the language switch and the footer link.
  const PAIRS = {
    "/recherche/programme/": "/en/research/programme/",
    "/recherche/supervision-humaine/": "/en/research/human-oversight/",
    "/recherche/management-agentique/": "/en/research/agentic-management/",
    "/recherche/travail-invisible/": "/en/research/hidden-work/",
    "/recherche/conditions-travail-laboratoires-ia/": "/en/research/ai-lab-working-conditions/",
    "/donnees/": "/en/datasets/",
    "/collaborer/": "/en/collaborate/",
    "/benchmark/workplacebench/": "/en/benchmark/workplacebench/",
    "/": "/en/",
    "/benchmark/": "/en/benchmark/",
    "/benchmark/medecin-du-travail/": "/en/benchmark/occupational-physician/",
    "/benchmark/employeur/": "/en/benchmark/employer/",
    "/benchmark/droit-lean/": "/en/benchmark/law-lean/",
    "/observatoire/etudes/": "/en/observatory/evidence/",
    "/securite-ia/": "/en/ai-safety/",
    "/parcours/comprendre/": "/en/pathways/understand/",
    "/parcours/risques-collectifs/": "/en/pathways/collective-risks/",
    "/parcours/prevenir/": "/en/pathways/prevent/",
    "/parcours/ia-sante-travail/": "/en/pathways/ai-in-occupational-health/",
    "/comprendre/": "/en/understand/",
    "/risques-prevention/": "/en/risks/",
    "/risques-prevention/psychosociaux/": "/en/risks-prevention/",
    "/risques-prevention/economique-social/": "/en/risks/economic-social/",
    "/recommandations/": "/en/recommendations/",
    "/ia-en-spst/": "/en/uses-and-field/occupational-health-example/",
    "/evaluer/": "/en/evaluate/",
    "/outils/fiches-prevention/": "/en/tools/prevention-fact-sheets/",
    "/droit-gouvernance/": "/en/legal-governance/",
    "/cse/": "/en/cse/",
    "/cse/jurisprudence/": "/en/cse/case-law/",
    "/comprendre/llm/": "/en/understand/llm/",
    "/comprendre/ia-agentique/": "/en/understand/agentic-ai/",
    "/comprendre/hallucinations-ia/": "/en/understand/ai-hallucinations/",
    "/comprendre/benchmarks-ia/": "/en/understand/ai-benchmarks/",
    "/comprendre/agi/": "/en/understand/agi/",
    "/recommandations/medecin-du-travail/": "/en/recommendations/occupational-physician/",
    "/recommandations/employeur/": "/en/recommendations/employer/",
    "/recommandations/preventeur/": "/en/recommendations/prevention-specialist/",
    "/recommandations/salarie/": "/en/recommendations/employee/",
    "/recommandations/chercheur/": "/en/recommendations/researcher/",
    "/recommandations/charte-ia/": "/en/recommendations/ai-charter/",
    "/publications/sante-au-travail-enjeu-securite-ia/": "/en/publications/occupational-health-ai-safety-issue/",
    "/lecture/": "/en/reading/",
    "/observatoire/": "/en/observatory/",
    "/observatoire/capacites-modeles/": "/en/observatory/model-capabilities/",
    "/observatoire/metriques-macroeconomiques/": "/en/observatory/macroeconomic-metrics/",
    "/lecture/sante-travail-securite-ia/": "/en/reading/occupational-health-ai-safety/",
    "/lecture/humain-dans-la-boucle/": "/en/reading/human-in-the-loop/",
    "/lecture/ingenierie-code-ia/": "/en/reading/engineering-ai-code/",
    "/lecture/agents-ia-workaholisme/": "/en/reading/ai-agents-workaholism/",
    "/lecture/frontieres-metiers-ia/": "/en/reading/ai-occupational-boundaries/",
    "/lecture/ia-deploiement-travail-reel/": "/en/reading/ai-deployment-real-work/",
    "/lecture/ia-sens-metier-mathematiques/": "/en/reading/ai-meaning-work-mathematics/",
    "/lecture/management-agentique/": "/en/reading/agentic-management/",
    "/lecture/travailleurs-ia-risques-psychosociaux/": "/en/reading/ai-workers-psychosocial-risks/",
    "/a-propos/": "/en/about/",
    "/publications/": "/en/publications/",
    "/publications/ia-preconisations-medicales/": "/en/publications/ai-medical-recommendations/",
    "/publications/llm-risques-psychosociaux/": "/en/publications/llm-psychosocial-risks/",
    "/publications/sante-travail-securite-modeles-frontieres/": "/en/publications/occupational-health-frontier-ai-safety/",
    "/actions/": "/en/actions/",
    "/mentions-legales/": "/en/legal-notice/",
    "/confidentialite/": "/en/privacy/"
  };

  const SITE = {
    fr: {
      home: "/",
      brand: { name: "IA & Santé au Travail", tagline: "Initiative indépendante de sécurité de l’IA", label: "IA et Santé au Travail, accueil" },
      mainLabel: "Navigation principale",
      searchShort: "Rechercher",
      searchLong: "Rechercher dans le site",
      menu: "Menu",
      language: { code: "EN", lang: "en", label: "View this page in English", footer: "English version", homeLabel: "English homepage (this page is in French only)", homeFooter: "English homepage" },
      items: [
        { key: "safety", label: "Sécurité de l’IA", href: "/securite-ia/" },
        { key: "risks", label: "Risques collectifs", href: "/parcours/risques-collectifs/" },
        { key: "prevent", label: "Prévenir", href: "/parcours/prevenir/" },
        { key: "benchmark", label: "Benchmark", href: "/benchmark/", secondary: true, divider: true },
        { key: "publications", label: "Recherche", href: "/publications/", secondary: true },
        { key: "observatory", label: "Observatoire", href: "/observatoire/", secondary: true },
        { key: "reading", label: "Lectures", href: "/lecture/", secondary: true },
        { key: "about-group", label: "À propos", secondary: true, children: [
          { key: "about", label: "Charles Broutin", href: "/a-propos/", desc: "Médecin du travail, auteur du site" },
          { key: "actions", label: "Interventions", href: "/actions/", desc: "Séminaires, journées et colloques" }
        ] }
      ],
      footer: {
        tagline: "Des repères indépendants, sourcés et datés pour comprendre comment l’IA transforme le travail réel et la santé.",
        groups: [
          { id: "systemFooterUnderstand", title: "Les parcours", links: [
            ["Sécurité de l’IA", "/securite-ia/"], ["Risques collectifs", "/parcours/risques-collectifs/"], ["Prévenir", "/parcours/prevenir/"],
            ["Espace chercheurs", "/recommandations/chercheur/"], ["Études et situations de travail", "/observatoire/etudes/"]
          ] },
          { id: "systemFooterTools", title: "Pour agir", links: [
            ["Comprendre l’IA", "/parcours/comprendre/"], ["Évaluer un projet", "/evaluer/#outil"], ["Agir et gouverner", "/parcours/prevenir/#agir"],
            ["Suivre et ajuster", "/parcours/prevenir/#suivre"], ["Espace santé au travail", "/parcours/ia-sante-travail/"], ["Tous les outils", "/outils/"]
          ] },
          { id: "systemFooterSite", title: "Le site", links: [
            ["Benchmark", "/benchmark/"], ["Publications", "/publications/"], ["Données", "/donnees/"], ["Collaborer", "/collaborer/"], ["Observatoire", "/observatoire/"], ["Lectures", "/lecture/"], ["À propos", "/a-propos/"], ["Interventions", "/actions/"],
            ["Newsletter", "https://substack.com/@charlesbroutin", true], ["LinkedIn", "https://www.linkedin.com/in/charles-broutin-a03932201", true]
          ] }
        ],
        privacy: ["Confidentialité", "/confidentialite/"],
        legal: ["Mentions légales", "/mentions-legales/"],
        cookies: "Gérer les cookies",
        external: "ouvre dans un nouvel onglet",
        copyright: "© 2026 IA & Santé au Travail — Initiative indépendante de recherche en sécurité de l’IA."
      }
    },
    en: {
      home: "/en/",
      brand: { name: "AI & Occupational Health", tagline: "Independent AI safety initiative", label: "AI & Occupational Health, home" },
      mainLabel: "Main navigation",
      searchShort: "Search",
      searchLong: "Search the site",
      menu: "Menu",
      language: { code: "FR", lang: "fr", label: "Voir cette page en français", footer: "Version française", homeLabel: "Accueil en français (cette page n’existe qu’en anglais)", homeFooter: "Accueil en français" },
      items: [
        { key: "safety", label: "AI safety", href: "/en/ai-safety/" },
        { key: "risks", label: "Collective risks", href: "/en/pathways/collective-risks/" },
        { key: "prevent", label: "Prevent", href: "/en/pathways/prevent/" },
        { key: "benchmark", label: "Benchmark", href: "/en/benchmark/", secondary: true, divider: true },
        { key: "publications", label: "Research", href: "/en/publications/", secondary: true },
        { key: "observatory", label: "Observatory", href: "/en/observatory/", secondary: true },
        { key: "reading", label: "Reading", href: "/en/reading/", secondary: true },
        { key: "about-group", label: "About", secondary: true, children: [
          { key: "about", label: "Charles Broutin", href: "/en/about/", desc: "Occupational physician, author of the site" },
          { key: "actions", label: "Talks", href: "/en/actions/", desc: "Seminars, study days and conferences" }
        ] }
      ],
      footer: {
        tagline: "Independent, sourced and dated perspectives for understanding how AI transforms real work and worker health.",
        groups: [
          { id: "systemFooterUnderstand", title: "The pathways", links: [
            ["AI safety", "/en/ai-safety/"], ["Collective risks", "/en/pathways/collective-risks/"], ["Prevent", "/en/pathways/prevent/"],
            ["For researchers", "/en/recommendations/researcher/"], ["AI & Work Evidence Tracker", "/en/observatory/evidence/"]
          ] },
          { id: "systemFooterTools", title: "Take action", links: [
            ["Understand AI", "/en/pathways/understand/"], ["Assess a project", "/en/evaluate/#outil"], ["Act and govern", "/en/pathways/prevent/#agir"],
            ["Monitor and adjust", "/en/pathways/prevent/#suivre"], ["Occupational health space", "/en/pathways/ai-in-occupational-health/"], ["Prevention fact sheets", "/en/tools/prevention-fact-sheets/"]
          ] },
          { id: "systemFooterSite", title: "The site", links: [
            ["Benchmark", "/en/benchmark/"], ["Publications", "/en/publications/"], ["Datasets", "/en/datasets/"], ["Collaborate", "/en/collaborate/"], ["Observatory", "/en/observatory/"], ["Reading", "/en/reading/"], ["About", "/en/about/"], ["Talks", "/en/actions/"],
            ["Newsletter", "https://substack.com/@charlesbroutin", true], ["LinkedIn", "https://www.linkedin.com/in/charles-broutin-a03932201", true]
          ] }
        ],
        privacy: ["Privacy", "/en/privacy/"],
        legal: ["Legal notice", "/en/legal-notice/"],
        cookies: "Cookie settings",
        external: "opens in a new tab",
        copyright: "© 2026 AI & Occupational Health — Independent AI safety research initiative."
      }
    }
  };

  const ICONS = {
    search: '<svg class="system-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="18" height="18"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="m15.5 15.5 5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    chevron: '<svg class="system-nav-chevron" aria-hidden="true" focusable="false" viewBox="0 0 12 12" width="10" height="10"><path d="m2.5 4.5 3.5 3.5 3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    arrow: '<svg class="system-icon" aria-hidden="true" focusable="false" viewBox="0 0 16 16" width="14" height="14"><path d="M3 8h9.5M8.5 4l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    external: '<svg class="system-icon" aria-hidden="true" focusable="false" viewBox="0 0 16 16" width="12" height="12"><path d="M5 11 11 5M6 5h5v5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
  };

  const escapeHtml = value => String(value)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

  function activeKeyFor(path) {
    const rules = [
      [/^\/(?:en\/)?benchmark\//, "benchmark"],
      [/^\/(?:securite-ia|en\/ai-safety)\//, "safety"],
      [/^\/(?:parcours\/comprendre|en\/pathways\/understand|en\/understand|comprendre)\//, "prevent"],
      [/^\/risques-prevention\/duerp\//, "prevent"],
      [/^\/(?:parcours\/risques-collectifs|en\/pathways\/collective-risks|en\/risks(?:-prevention)?|risques-prevention)\//, "risks"],
      [/^\/(?:parcours\/prevenir|en\/pathways\/prevent|en\/recommendations|recommandations|en\/evaluate|evaluer|en\/legal-governance|droit-gouvernance|(?:en\/)?cse)\//, "prevent"],
      [/^\/(?:parcours\/ia-sante-travail|en\/pathways\/ai-in-occupational-health|en\/uses-and-field\/occupational-health-example|ia-en-spst|outils|en\/tools)\//, "prevent"],
      [/^\/(?:(?:en\/)?publications|recherche|donnees|collaborer|en\/(?:research|datasets|collaborate))\//, "publications"],
      [/^\/(?:observatoire|en\/observatory)\//, "observatory"],
      [/^\/(?:en\/reading|lecture)\//, "reading"],
      [/^\/(?:en\/)?actions\//, "actions"],
      [/^\/(?:en\/about|a-propos)\//, "about"]
    ];
    const match = rules.find(([pattern]) => pattern.test(path));
    return match ? match[1] : "";
  }

  // The equivalent page in the other language, or that language's homepage when there is none.
  function translationFor(path, isEnglish) {
    if (!isEnglish) return PAIRS[path] ? { url: PAIRS[path], exact: true } : { url: "/en/", exact: false };
    const reverse = Object.fromEntries(Object.entries(PAIRS).map(([fr, en]) => [en, fr]));
    return reverse[path] ? { url: reverse[path], exact: true } : { url: "/", exact: false };
  }

  function renderNavigationShell(pathname, isEnglish, pageNavMarkup = "") {
    const path = pathname.replace(/\/index\.html$/, "/");
    const site = isEnglish ? SITE.en : SITE.fr;
    // The publications index has the same works in the same order in both languages.
    if (path === "/publications/" || path === "/en/publications/") {
      const publicationSections = isEnglish ? [
        ["llm-risques-psychosociaux", "Archives · LLMs and psychosocial risks"],
        ["ia-preconisations-medicales", "INRS · Medical recommendations"],
        ["occupational-health-ai-safety-joem", "JOEM · Occupational health and AI safety"],
        ["bulletin-joly-travail", "Bulletin Joly Travail · AI and psychosocial risks"],
        ["sante-travail-securite-modeles-frontieres", "Preprint · Frontier AI researchers"]
      ] : [
        ["llm-risques-psychosociaux", "Archives · LLM et risques psychosociaux"],
        ["ia-preconisations-medicales", "INRS · Préconisations médicales"],
        ["occupational-health-ai-safety-joem", "JOEM · Santé au travail et AI Safety"],
        ["bulletin-joly-travail", "Bulletin Joly Travail · IA et risques psychosociaux"],
        ["sante-travail-securite-modeles-frontieres", "Preprint · Chercheurs en IA"]
      ];
      pageNavMarkup = `<nav class="page-nav" aria-label="${isEnglish ? "Page contents" : "Sommaire de la page"}"><div class="page-nav-inner"><span class="page-nav-label">${isEnglish ? "On this page" : "Sur cette page"}</span><div class="page-nav-links">${publicationSections.map(([id, label]) => `<a href="#${id}">${escapeHtml(label)}</a>`).join("")}</div><span class="page-progress" aria-hidden="true"><i></i></span></div></nav>`;
    }
    const activeKey = activeKeyFor(path);
    const translation = translationFor(path, isEnglish);
    const translationUrl = translation.url;
    const languageLabel = translation.exact ? site.language.label : site.language.homeLabel;
    const languageFooter = translation.exact ? site.language.footer : site.language.homeFooter;
    const isHome = path === site.home;
    // A link to a section of another page (#…) is never the current page.
    const current = (key, href) => key === activeKey && !href.includes("#") ? (path === href ? ' aria-current="page"' : ' aria-current="true"') : "";

    const describedLink = item => `<a href="${item.href}"${current(item.key, item.href)}><span class="system-nav-title">${escapeHtml(item.label)}</span><span class="system-nav-desc">${escapeHtml(item.desc)}</span></a>`;
    // A group is current when the page is one of its entries (a link to a section of a page does not count).
    const groupIsCurrent = item => item.children.some(child => child.key === activeKey && !child.href.includes("#")) || Boolean(item.all && item.all.key === activeKey);

    const itemClasses = item => `${item.secondary ? " is-secondary" : " is-primary"}${item.divider ? " has-divider" : ""}`;
    const linkAttributes = item => `href="${item.href}"${item.hreflang ? ` hreflang="${item.hreflang}"` : ""}${current(item.key, item.href)}`;
    const desktopItems = site.items.map(item => {
      if (!item.children) return `<a class="system-nav-link${itemClasses(item)}" ${linkAttributes(item)}>${escapeHtml(item.label)}</a>`;
      const all = item.all ? `<a class="system-nav-all" href="${item.all.href}"${current(item.all.key, item.all.href)}>${escapeHtml(item.all.label)} ${ICONS.arrow}</a>` : "";
      return `<details class="system-nav-group${itemClasses(item)}${groupIsCurrent(item) ? " is-current" : ""}"><summary>${escapeHtml(item.label)}${ICONS.chevron}</summary><div class="system-nav-dropdown${item.wide ? " is-wide" : ""}"><ul class="system-nav-list">${item.children.map(child => `<li>${describedLink(child)}</li>`).join("")}</ul>${all}</div></details>`;
    }).join("");

    // On phones the groups are closed when the menu opens: one line each, like the plain links.
    const mobileItems = site.items.map(item => {
      if (!item.children) return `<a class="system-mobile-link${itemClasses(item)}" ${linkAttributes(item)}>${escapeHtml(item.label)}</a>`;
      const all = item.all ? `<a class="system-mobile-all" href="${item.all.href}"${current(item.all.key, item.all.href)}>${escapeHtml(item.all.label)} ${ICONS.arrow}</a>` : "";
      return `<details class="system-mobile-group${itemClasses(item)}${groupIsCurrent(item) ? " is-current" : ""}"><summary>${escapeHtml(item.label)}${ICONS.chevron}</summary><div class="system-mobile-sublist"><ul class="system-nav-list">${item.children.map(child => `<li>${describedLink(child)}</li>`).join("")}</ul>${all}</div></details>`;
    }).join("");

    const searchButton = `<button type="button" class="system-search-button" data-site-search aria-label="${escapeHtml(site.searchLong)}" title="${escapeHtml(site.searchLong)} (Ctrl K)">${ICONS.search}<span class="system-search-text">${escapeHtml(site.searchShort)}</span></button>`;

    const headerMarkup = `
    <nav class="system-nav" aria-label="${escapeHtml(site.mainLabel)}">
      <a class="system-brand" href="${site.home}"${isHome ? ' aria-current="page"' : ""} aria-label="${escapeHtml(site.brand.label)}">
        <span class="system-brand-mark" aria-hidden="true"></span>
        <span class="system-brand-copy"><strong>${escapeHtml(site.brand.name)}</strong><small>${escapeHtml(site.brand.tagline)}</small></span>
      </a>
      <div class="system-desktop-navigation"><div class="system-primary-links">${desktopItems}</div></div>
      <div class="system-nav-actions">
        ${searchButton}
        <a class="system-language-switch" href="${translationUrl}" lang="${site.language.lang}" hreflang="${site.language.lang}" aria-label="${escapeHtml(languageLabel)}" title="${escapeHtml(languageLabel)}">${site.language.code}</a>
        <button class="system-menu-button" type="button" aria-controls="systemMobilePanel" aria-expanded="false">${escapeHtml(site.menu)}</button>
      </div>
      <div class="system-mobile-panel" id="systemMobilePanel" aria-hidden="true">
        <div class="system-mobile-inner">
          <button type="button" class="system-mobile-search" data-site-search>${escapeHtml(site.searchLong)} ${ICONS.search}</button>
          ${mobileItems}
        </div>
      </div>
    </nav>${pageNavMarkup}`;

    const footerLink = ([label, href, external]) => external
      ? `<li><a href="${href}" target="_blank" rel="noopener noreferrer" aria-label="${escapeHtml(label)} (${escapeHtml(site.footer.external)})">${escapeHtml(label)} ${ICONS.external}</a></li>`
      : `<li><a href="${href}"${path === href ? ' aria-current="page"' : ""}>${escapeHtml(label)}</a></li>`;

    const footerMarkup = `
    <div class="system-footer-grid">
      <div class="system-footer-intro"><a class="system-brand" href="${site.home}" aria-label="${escapeHtml(site.brand.label)}"><span class="system-brand-mark" aria-hidden="true"></span><span class="system-brand-copy"><strong>${escapeHtml(site.brand.name)}</strong></span></a><p>${escapeHtml(site.footer.tagline)}</p></div>
      ${site.footer.groups.map(group => `<nav class="system-footer-group" aria-labelledby="${group.id}"><h2 id="${group.id}">${escapeHtml(group.title)}</h2><ul>${group.links.map(footerLink).join("")}</ul></nav>`).join("\n      ")}
    </div>
    <div class="system-footer-bottom">
      <span>${escapeHtml(site.footer.copyright)}</span>
      <span class="system-footer-legal"><a href="${translationUrl}" lang="${site.language.lang}" hreflang="${site.language.lang}">${escapeHtml(languageFooter)}</a><a href="${site.footer.privacy[1]}">${escapeHtml(site.footer.privacy[0])}</a><a href="${site.footer.legal[1]}">${escapeHtml(site.footer.legal[0])}</a><button type="button" data-consent-open>${escapeHtml(site.footer.cookies)}</button></span>
    </div>`;

    return {
      headerMarkup,
      footerMarkup,
      headerOpen: `<header class="site-system-header" id="site-header" data-navigation-version="${NAVIGATION_VERSION}">`,
      footerOpen: `<footer class="site-system-footer" id="site-footer" data-navigation-version="${NAVIGATION_VERSION}">`
    };
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { renderNavigationShell, NAVIGATION_VERSION, PAIRS, SITE };
    return;
  }

  if (window.__IASTShellReady) return;
  window.__IASTShellReady = true;

  const path = window.location.pathname.replace(/\/index\.html$/, "/");
  // Old addresses that pointed to sections now published as their own pages.
  if (path === "/evaluer/" && window.location.hash === "#preconisations") {
    window.location.replace("/outils/preconisations/");
    return;
  }
  if (path === "/a-propos/" && ["#publications", "#actions-menees"].includes(window.location.hash)) {
    window.location.replace(window.location.hash === "#publications" ? "/publications/" : "/actions/");
    return;
  }
  if (path === "/en/about/" && ["#publications", "#actions-menees", "#activities"].includes(window.location.hash)) {
    window.location.replace(window.location.hash === "#publications" ? "/en/publications/" : "/en/actions/");
    return;
  }
  // Keep old deep links to the matrix and prevention walkthrough usable.
  if ((path === "/" || path === "/en/") && ["#safety-map", "#prevenir", "#before", "#during", "#after"].includes(location.hash)) {
    location.replace((path === "/" ? "/parcours/prevenir/" : "/en/pathways/prevent/") + location.hash);
    return;
  }
  // Sections of the former homepage (/#comprendre, /#legislation…) now have their own pages.
  if (path === "/" && window.location.hash) {
    const formerSections = {
      comprendre: "/comprendre/", pratique: "/evaluer/", terrain: "/evaluer/", evaluer: "/evaluer/",
      modeles: "/comprendre/#benchmarks", risques: "/risques-prevention/", legislation: "/droit-gouvernance/",
      apropos: "/a-propos/", mentions: "/mentions-legales/", confidentialite: "/confidentialite/"
    };
    let fragment = "";
    try { fragment = decodeURIComponent(window.location.hash.slice(1)); } catch { /* malformed */ }
    const owner = Object.keys(formerSections).find(key => fragment === key || fragment.startsWith(`${key}-`));
    if (owner && !document.getElementById(fragment)) {
      window.location.replace(formerSections[owner]);
      return;
    }
  }
  const isEnglish = document.documentElement.lang.toLowerCase().startsWith("en") || path.startsWith("/en/");

  if (["/confidentialite/", "/mentions-legales/", "/en/privacy/", "/en/legal-notice/"].includes(path)) {
    document.body.classList.add("page-shell-v2", "legal-refresh");
  }

  // Pages whose static shell is older than this version are rebuilt here, keeping their page contents bar.
  const existingHeader = document.querySelector("body > header.site-header, body > header.site-system-header") || document.querySelector("body > nav.nav");
  const hasStaticHeader = existingHeader?.dataset.navigationVersion === NAVIGATION_VERSION;
  let header = existingHeader;
  if (!hasStaticHeader) {
    const existingPageNav = existingHeader?.querySelector(".page-nav");
    const legacyPageToc = document.querySelector("main .page-toc");
    const legacyPageLinks = [...(legacyPageToc?.querySelectorAll('a[href^="#"]') || [])]
      .map(link => `<a href="${link.getAttribute("href")}">${escapeHtml(link.textContent.trim())}</a>`)
      .join("");
    const pageNavMarkup = existingPageNav
      ? existingPageNav.outerHTML
      : legacyPageLinks
        ? `<nav class="page-nav" aria-label="${isEnglish ? "Page contents" : "Sommaire de la page"}"><div class="page-nav-inner"><span class="page-nav-label">${isEnglish ? "On this page" : "Sur cette page"}</span><div class="page-nav-links">${legacyPageLinks}</div><span class="page-progress" aria-hidden="true"><i></i></span></div></nav>`
        : "";
    if (legacyPageToc && !existingPageNav) legacyPageToc.remove();
    const { headerMarkup } = renderNavigationShell(path, isEnglish, pageNavMarkup);
    header = document.createElement("header");
    header.className = "site-system-header";
    header.id = "site-header";
    header.dataset.navigationVersion = NAVIGATION_VERSION;
    header.innerHTML = headerMarkup;
    if (existingHeader) existingHeader.replaceWith(header);
    else document.body.insertBefore(header, document.body.firstChild?.nextSibling || document.body.firstChild);
  }
  header.querySelectorAll("[data-site-search]").forEach(button => { button.hidden = false; });

  const dropdowns = [...header.querySelectorAll(".system-nav-group")];
  const closeDropdowns = () => dropdowns.forEach(group => { group.open = false; });
  dropdowns.forEach(group => {
    group.addEventListener("toggle", () => {
      if (group.open) dropdowns.forEach(other => { if (other !== group) other.open = false; });
    });
    group.addEventListener("focusout", event => {
      const next = event.relatedTarget;
      if (next && group.contains(next)) return;
      // Focus going nowhere while the pointer is over the panel: a click on its padding.
      if (!next && group.matches(":hover")) return;
      requestAnimationFrame(() => {
        if (!group.contains(document.activeElement)) group.open = false;
      });
    });
    group.querySelectorAll("a").forEach(link => link.addEventListener("click", () => { group.open = false; }));
  });
  header.addEventListener("keydown", event => {
    const group = event.target.closest(".system-nav-group");
    if (event.key === "Escape" && group?.open) {
      event.stopPropagation();
      group.open = false;
      group.querySelector("summary").focus();
    }
  });
  // Escape also works after a click on a panel's blank area, which leaves the focus on the page.
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    const group = dropdowns.find(item => item.open);
    if (!group || group.contains(document.activeElement)) return;
    group.open = false;
    group.querySelector("summary").focus();
  });

  const menuButton = header.querySelector(".system-menu-button");
  const mobilePanel = header.querySelector(".system-mobile-panel");
  // Phone menu groups: one open at a time, all closed again whenever the menu closes.
  const mobileGroups = [...header.querySelectorAll(".system-mobile-group")];
  mobileGroups.forEach(group => {
    group.addEventListener("toggle", () => {
      if (!group.open) return;
      mobileGroups.forEach(other => { if (other !== group) other.open = false; });
      // Closing a longer group above can leave this one's title out of view.
      requestAnimationFrame(() => group.querySelector("summary")?.scrollIntoView({ block: "nearest" }));
    });
  });
  const inertedByMenu = new Set();
  const closeMenu = (restoreFocus = false) => {
    closeDropdowns();
    mobileGroups.forEach(group => { group.open = false; });
    if (!menuButton || !mobilePanel) return;
    inertedByMenu.forEach(element => { element.inert = false; });
    inertedByMenu.clear();
    menuButton.textContent = isEnglish ? "Menu" : "Menu";
    header.classList.remove("is-open");
    document.body.classList.remove("system-menu-open");
    menuButton.setAttribute("aria-expanded", "false");
    mobilePanel.setAttribute("aria-hidden", "true");
    if (restoreFocus) menuButton.focus();
  };
  const openMenu = () => {
    // Everything outside the header (page, skip link, banners, dialogs) is out of reach while the menu is open.
    [...document.body.children].forEach(element => {
      if (element === header || element.matches("script, style, link, template, noscript") || element.inert) return;
      element.inert = true;
      inertedByMenu.add(element);
    });
    menuButton.textContent = isEnglish ? "Close" : "Fermer";
    header.classList.add("is-open");
    document.body.classList.add("system-menu-open");
    menuButton.setAttribute("aria-expanded", "true");
    mobilePanel.setAttribute("aria-hidden", "false");
    requestAnimationFrame(() => mobilePanel.querySelector("a, button")?.focus());
  };

  if (menuButton && mobilePanel) {
    menuButton.addEventListener("click", () => header.classList.contains("is-open") ? closeMenu() : openMenu());
    mobilePanel.querySelectorAll("a").forEach(link => link.addEventListener("click", () => closeMenu()));
    window.matchMedia("(min-width: 1121px)").addEventListener?.("change", () => closeMenu());
  }
  document.addEventListener("click", event => { if (!header.contains(event.target)) closeMenu(); });
  document.addEventListener("keydown", event => { if (event.key === "Escape" && header.classList.contains("is-open")) closeMenu(true); });

  header.addEventListener("keydown", event => {
    if (event.key !== "Tab" || !header.classList.contains("is-open")) return;
    // Links in a closed group are out of reach, even where the browser still reports boxes for them.
    const focusable = [...header.querySelectorAll("a[href], button, summary")]
      .filter(element => element.getClientRects().length && !element.disabled && !element.closest("details:not([open]) > :not(summary)"));
    const first = focusable[0], last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  });
  document.addEventListener("iast:close-menu", () => closeMenu());

  const pageNav = header.querySelector(".page-nav");
  const pageNavLabel = pageNav?.querySelector(".page-nav-label");
  const pageNavLinks = [...(pageNav?.querySelectorAll('.page-nav-links a[href^="#"]') || [])];
  const pageProgress = pageNav?.querySelector(".page-progress i");
  // Wide screens show the same links as a vertical list beside the text (page-side.css).
  const sideNav = document.querySelector("#page-side .page-side-nav");
  const sideList = sideNav?.querySelector("ol");
  const sideLinks = [...(sideList?.querySelectorAll('a[href^="#"]') || [])];

  if (pageNav && pageNavLabel) {
    const linksId = pageNav.querySelector(".page-nav-links")?.id || "pageNavLinks";
    pageNav.querySelector(".page-nav-links")?.setAttribute("id", linksId);
    const tocMedia = window.matchMedia(pageNav.hasAttribute("data-side") ? "(max-width: 1279.98px)" : "(max-width: 760px)");
    const updateTocControl = () => {
      if (tocMedia.matches) { pageNavLabel.setAttribute("role", "button"); pageNavLabel.tabIndex = 0; pageNavLabel.setAttribute("aria-expanded", String(pageNav.classList.contains("is-open"))); }
      else { pageNavLabel.removeAttribute("role"); pageNavLabel.removeAttribute("tabindex"); pageNavLabel.removeAttribute("aria-expanded"); pageNav.classList.remove("is-open"); }
    };
    tocMedia.addEventListener("change", updateTocControl);
    pageNavLabel.setAttribute("aria-controls", linksId);
    updateTocControl();
    const togglePageNav = () => {
      if (!tocMedia.matches) return;
      const open = pageNav.classList.toggle("is-open");
      pageNavLabel.setAttribute("aria-expanded", String(open));
    };
    pageNavLabel.addEventListener("click", togglePageNav);
    pageNav.addEventListener("keydown", event => {
      if (event.key === "Escape" && pageNav.classList.contains("is-open")) {
        event.stopPropagation(); pageNav.classList.remove("is-open"); pageNavLabel.setAttribute("aria-expanded", "false"); pageNavLabel.focus();
      }
    });
    pageNavLabel.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        togglePageNav();
      }
    });
    pageNavLinks.forEach(link => link.addEventListener("click", () => {
      pageNav.classList.remove("is-open");
      if (tocMedia.matches) pageNavLabel.setAttribute("aria-expanded", "false");
    }));
  }

  // Where am I? Phones show the current section next to the collapsed "On this page" label;
  // wider screens keep the current link in view when the bar scrolls sideways.
  const pageNavLinksBox = pageNav?.querySelector(".page-nav-links");
  const pageNavCurrent = pageNavLabel && pageNavLinks.length ? document.createElement("span") : null;
  if (pageNavCurrent) {
    pageNavCurrent.className = "page-nav-current";
    pageNavLabel.append(pageNavCurrent);
  }
  const updateLinksOverflow = () => {
    if (!pageNavLinksBox) return;
    const { scrollLeft, scrollWidth, clientWidth } = pageNavLinksBox;
    pageNavLinksBox.classList.toggle("has-more-before", scrollLeft > 2);
    pageNavLinksBox.classList.toggle("has-more-after", scrollLeft + clientWidth < scrollWidth - 2);
  };
  if (pageNavLinksBox) {
    pageNavLinksBox.addEventListener("scroll", updateLinksOverflow, { passive: true });
    window.addEventListener("resize", updateLinksOverflow);
    updateLinksOverflow();
    // A mouse wheel over the bar scrolls its links sideways, then the page once an end is reached.
    pageNavLinksBox.addEventListener("wheel", event => {
      if (event.ctrlKey || event.metaKey) return; // browser zoom, trackpad pinch
      if (Math.abs(event.deltaY) <= Math.abs(event.deltaX)) return;
      const max = pageNavLinksBox.scrollWidth - pageNavLinksBox.clientWidth;
      if (max <= 0 || getComputedStyle(pageNavLinksBox).overflowX === "visible") return;
      const next = Math.max(0, Math.min(max, pageNavLinksBox.scrollLeft + event.deltaY));
      if (Math.abs(next - pageNavLinksBox.scrollLeft) < 1) return;
      event.preventDefault();
      pageNavLinksBox.scrollLeft = next;
    }, { passive: false });
  }
  // The marker on the vertical list slides along its track to the current link.
  const placeSideMarker = () => {
    const link = sideList?.querySelector('a[aria-current="location"]');
    if (!link || !link.getClientRects().length) return;
    const list = sideList.getBoundingClientRect(), box = link.getBoundingClientRect();
    sideList.style.setProperty("--side-marker-top", `${Math.round(box.top - list.top)}px`);
    sideList.style.setProperty("--side-marker-height", `${Math.round(box.height)}px`);
    // A long list on a short window scrolls on its own: keep the current link in view.
    const view = sideNav.getBoundingClientRect();
    if (box.top < view.top + 40 || box.bottom > view.bottom - 40) sideNav.scrollTop += box.top - view.top - view.height / 2;
  };
  const setSideSection = id => {
    // Above the first section, the list starts on its first entry.
    const current = sideLinks.find(link => link.getAttribute("href") === `#${id}`) || sideLinks[0];
    sideLinks.forEach(link => {
      if (link === current) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
    placeSideMarker();
  };
  if (sideList) {
    setSideSection("");
    new ResizeObserver(placeSideMarker).observe(sideList);
  }
  const FADE = 56; // width of the faded edges (unified-navigation.css)
  let activeSectionId = null;
  const setActiveSection = id => {
    if (id === activeSectionId) return;
    activeSectionId = id;
    let activeLink = null;
    pageNavLinks.forEach(link => {
      if (link.getAttribute("href") === `#${id}`) { link.setAttribute("aria-current", "location"); activeLink = link; }
      else link.removeAttribute("aria-current");
    });
    if (sideList) setSideSection(id);
    if (pageNavCurrent) pageNavCurrent.textContent = activeLink ? activeLink.textContent.trim() : "";
    if (activeLink && pageNavLinksBox && pageNavLinksBox.scrollWidth > pageNavLinksBox.clientWidth) {
      const box = pageNavLinksBox.getBoundingClientRect();
      const link = activeLink.getBoundingClientRect();
      // Keep the current link clear of the faded edges.
      if (link.left < box.left + FADE || link.right > box.right - FADE) {
        const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        pageNavLinksBox.scrollTo({ left: pageNavLinksBox.scrollLeft + link.left - box.left - FADE - 16, behavior: reduceMotion ? "auto" : "smooth" });
      }
    }
  };
  const sections = pageNavLinks.map(link => {
    try { return document.getElementById(decodeURIComponent(link.hash.slice(1))); } catch { return null; }
  }).filter(Boolean);
  let framePending = false;
  const updateReadingPosition = () => {
    framePending = false;
    // A little more than the anchor offset, so a section reached from a link counts as current.
    const threshold = header.getBoundingClientRect().height + 40;
    // The section that started last above the threshold (sections can be nested, as on /evaluer/).
    let currentSection = "";
    let currentTop = -Infinity;
    for (const section of sections) {
      if (!section.getClientRects().length) continue; // hidden, e.g. inside a closed <details>
      const top = section.getBoundingClientRect().top;
      if (top <= threshold && top >= currentTop) { currentSection = section.id; currentTop = top; }
    }
    // At the very end of the page, the last sections can no longer reach the top: the last one in view is current.
    if (sections.length && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) {
      const inView = sections.filter(section => section.getClientRects().length && section.getBoundingClientRect().top < window.innerHeight);
      // The one starting lowest on screen (sections can be nested).
      const last = inView.reduce((best, section) => !best || section.getBoundingClientRect().top >= best.getBoundingClientRect().top ? section : best, null);
      if (last) currentSection = last.id;
    }
    setActiveSection(currentSection);
    if (pageProgress) {
      const scrollable = document.documentElement.scrollHeight - window.innerHeight;
      pageProgress.style.width = `${scrollable > 0 ? Math.min(100, Math.max(0, window.scrollY / scrollable * 100)) : 0}%`;
    }
  };
  const scheduleReadingPosition = () => {
    if (!framePending) { framePending = true; requestAnimationFrame(updateReadingPosition); }
  };
  if (sections.length || pageProgress) {
    window.addEventListener("scroll", scheduleReadingPosition, { passive: true });
    window.addEventListener("resize", scheduleReadingPosition);
    window.addEventListener("load", scheduleReadingPosition);
    scheduleReadingPosition();
  }

  // Links to a section hidden in a closed <details> open it first.
  const targetOf = hash => {
    if (!hash || hash.length < 2) return null;
    try { return document.getElementById(decodeURIComponent(hash.slice(1))); } catch { return null; }
  };
  const openDetailsAround = target => {
    for (let node = target; node; node = node.parentElement) {
      if (node.tagName === "DETAILS" && !node.open) node.open = true;
    }
  };
  document.addEventListener("click", event => {
    const link = event.target?.closest?.('a[href^="#"]');
    if (link) openDetailsAround(targetOf(link.getAttribute("href")));
  }, true);
  window.addEventListener("hashchange", () => openDetailsAround(targetOf(window.location.hash)));

  // Opened at an address ending in #section: fonts and figures can still change the layout after the
  // browser has jumped there. Jump again once they are in place, unless the reader has already moved.
  const initialTarget = targetOf(window.location.hash);
  const navigationType = performance.getEntriesByType?.("navigation")?.[0]?.type || "navigate";
  if (initialTarget) openDetailsAround(initialTarget);
  if (initialTarget && navigationType === "navigate") {
    let readerMoved = false;
    const markMoved = () => { readerMoved = true; };
    ["wheel", "touchstart", "keydown", "mousedown"].forEach(type => window.addEventListener(type, markMoved, { once: true, passive: true }));
    const settle = () => {
      if (readerMoved || !initialTarget.isConnected) return;
      const offset = parseFloat(getComputedStyle(initialTarget).scrollMarginTop) || 0;
      if (Math.abs(initialTarget.getBoundingClientRect().top - offset) > 4) initialTarget.scrollIntoView({ block: "start", behavior: "instant" });
    };
    document.fonts?.ready?.then(() => requestAnimationFrame(settle));
    window.addEventListener("load", () => requestAnimationFrame(settle), { once: true });
  }

  const existingFooter = document.querySelector("body > footer.site-system-footer, body > footer.site-footer, body > footer:last-of-type");
  if (existingFooter?.dataset.navigationVersion !== NAVIGATION_VERSION) {
    const { footerMarkup } = renderNavigationShell(path, isEnglish);
    const footer = document.createElement("footer");
    footer.className = "site-system-footer";
    footer.id = "site-footer";
    footer.dataset.navigationVersion = NAVIGATION_VERSION;
    footer.innerHTML = footerMarkup;
    if (existingFooter && existingFooter.parentElement === document.body) existingFooter.replaceWith(footer);
    else document.body.appendChild(footer);
  }

  document.querySelectorAll(".reveal").forEach(element => element.classList.add("in"));
  document.documentElement.classList.add("site-system-ready");
})();
