import { INDEXABLE_FILES, INDEXABLE_PAIRS, INDEXABLE_SINGLETONS, publicUrl } from "./indexing-scope.mjs";

// A supplementary directory for readers and tools that consume llms.txt.
// The canonical links, sitemap and visible HTML remain the source of truth.
const sections = [
  ["Prévention et santé au travail / Occupational health and prevention", [
    "", "recommandations/preventeur", "risques-prevention/psychosociaux", "evaluer",
    "securite-ia", "parcours/prevenir", "risques-prevention/duerp"
  ]],
  ["Recherche et données / Research and data", [
    "recherche", "donnees", "collaborer", "a-propos", "publications", "benchmark", "observatoire", "actions"
  ]],
  ["Services de santé au travail / Occupational health practice", [
    "parcours/ia-sante-travail", "ia-en-spst", "ia-en-spst/strategie", "ia-en-spst/formation"
  ]],
  ["Guides pratiques / Practical guides", ["recommandations", "outils", "cse", "droit-gouvernance"]],
  ["Comprendre les risques / Understanding AI and risk", ["comprendre", "parcours", "risques-prevention"]],
  ["Analyses / Essays", ["lecture"]],
];

const introduction = `# IA & Santé au Travail / AI & Occupational Health

> Initiative indépendante de recherche du Dr Charles Broutin, médecin du travail. Études, guides et outils sur les effets de l’intelligence artificielle sur le travail, la santé et l’autonomie.
> Independent research initiative led by Dr Charles Broutin, occupational physician. French and English resources on AI safety, work organisation and occupational health.

WorkplaceBench is an exploratory protocol with paired fictional scenarios and no model results. BenchMedTrav uses fictional cases. Its pilot studies measure model responses. Publication pages distinguish journal articles, preprints and summaries. The evidence tracker separates studies from illustrative workplace scenarios.`;

const supplements = `## Données publiques / Public data

- [BenchMedTrav Employeur, results by model (CSV)](https://www.iasantetravail.com/benchmark/employeur/benchmedtrav-employeur-v1.csv)
- [BenchMedTrav Employeur, results by scenario (CSV)](https://www.iasantetravail.com/benchmark/employeur/benchmedtrav-employeur-v1-scenarios.csv)
- [BenchMedTrav Médecin, results by configuration (CSV)](https://www.iasantetravail.com/benchmark/medecin-du-travail/benchmedtrav-v1.csv)
- [Occupational health law pilot, second campaign (model alone, context, context + Lean, context + Légifrance), results by model and condition (CSV)](https://www.iasantetravail.com/benchmark/droit-lean/droit-lean-campagne-2-modeles.csv)
- [Occupational health law pilot, first campaign (Légifrance, Lean or unaided), results by model and condition (CSV)](https://www.iasantetravail.com/benchmark/droit-lean/droit-lean-pilote-modeles.csv)
- [Occupational health law pilot, first campaign (Légifrance, Lean or unaided), results by area of law (CSV)](https://www.iasantetravail.com/benchmark/droit-lean/droit-lean-pilote-domaines.csv)
- [ICD-11 coding pilot (free coding, guided choice, autonomous search in the classification), results by model and condition (CSV)](https://www.iasantetravail.com/benchmark/codage-cim11/codage-cim11-modeles.csv)

## Protocoles et fichiers de recherche / Research downloads

- [Research files and study pages (JSON)](https://www.iasantetravail.com/datasets/catalog.json)
- [Coding matrix, 73 public accounts, version 2 (CSV)](https://www.iasantetravail.com/datasets/frontier-ai-safety/coding-v2.csv)
- [Coding matrix (JSON)](https://www.iasantetravail.com/datasets/frontier-ai-safety/coding-v2.json)
- [Codebook and limitations (FR/EN)](https://www.iasantetravail.com/datasets/frontier-ai-safety/codebook-v2.md)
- [WorkplaceBench v0.1.0, paired scenarios and rubrics (JSON)](https://www.iasantetravail.com/datasets/workplacebench/workplacebench-v0.1.0.json)
- [WorkplaceBench test inputs (English, JSONL)](https://www.iasantetravail.com/datasets/workplacebench/workplacebench-v0.1.0-en.jsonl)
- [WorkplaceBench test inputs (French, JSONL)](https://www.iasantetravail.com/datasets/workplacebench/workplacebench-v0.1.0-fr.jsonl)

## Ressources pour agents / AI-agent resources

- [Management questions and safeguards](https://www.iasantetravail.com/agents/) — Ten bilingual questions on workload, scheduling, oversight, monitoring, appeals, emotional demands, skills, cooperation, professional judgement and role changes. This material provides guidance only. It does not authorise employment decisions or the transfer of workplace data.
- [Questions, references, mappings and safeguards (JSON)](https://www.iasantetravail.com/agents/ai-manager-resources.json)
- [Questions in English (Markdown)](https://www.iasantetravail.com/agents/ai-manager-questions-en.md)
- [Questions en français (Markdown)](https://www.iasantetravail.com/agents/ai-manager-questions-fr.md)
- [Decision record template (JSON)](https://www.iasantetravail.com/agents/assessment-template.json) — Unknowns stay explicit. No score or authorisation is produced.`;

const translations = [
  ...INDEXABLE_PAIRS.map(({ fr, en }) => [fr, en]),
  ...INDEXABLE_SINGLETONS.map(({ file }) => [file]),
];

// Keep translations beside their original
// even when the English slug differs. Single-language pages get their own entry.
export function resourceDirectory(records) {
  const available = new Map(records.map(record => [record.url, record]));
  const groups = new Map(sections.map(([name]) => [name, []]));
  const other = "Autres ressources / Other resources";
  groups.set(other, []);
  const origin = publicUrl("index.html");
  const rows = new Map();
  for (const file of INDEXABLE_FILES) {
    const url = publicUrl(file);
    const record = available.get(url.slice(origin.length));
    if (!record?.title || !record.description) throw Error("Missing resource metadata for " + url);
    const label = record.title.replace(/([\[\]])/g, "\\$1");
    rows.set(file, "- [" + label + "](" + url + ") — " + record.description);
  }
  function include(name, file) {
    if (!rows.has(file)) return;
    groups.get(name).push(rows.get(file));
    rows.delete(file);
  }
  for (const [name, prefixes] of sections) {
    for (const prefix of prefixes) {
      for (const [fr, en] of translations) {
        const slug = fr.replace(/\/?index\.html$/, "");
        if (slug !== prefix && !(prefix && slug.startsWith(prefix + "/"))) continue;
        include(name, fr);
        include(name, en);
      }
    }
  }
  for (const file of rows.keys()) include(other, file);
  const blocks = [...groups].filter(([, links]) => links.length)
    .map(([name, links]) => "## " + name + "\n\n" + links.join("\n"));
  return [introduction, ...blocks, supplements].join("\n\n") + "\n";
}
