"""Rebuild the two preprint appendices and the v1 public coding files.

The existing, translated figure payloads in the two articles are the source.
Run from anywhere with Python 3.9+. Use --check to detect a stale build.
"""
import argparse
import csv
import io
import json
import re
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://www.iasantetravail.com"
URLS = {
    "fr": "/publications/sante-travail-securite-modeles-frontieres/",
    "en": "/en/publications/occupational-health-frontier-ai-safety/",
}
DATA = "/datasets/frontier-ai-safety/"
CSV, JSON, GUIDE = "coding-v1.csv", "coding-v1.json", "codebook-v1.md"
AXES = ("int", "emo", "aut", "rap", "val", "ins")
FAMILIES = {"secu", "rech", "prod", "comp", "coop", "np"}
MONTHS = {
    "fr": "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split(),
    "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
}
LABELS = {
    "fr": {"E": "explicite", "S": "suggéré", "R": "ressource", None: "non codé"},
    "en": {"E": "explicit", "S": "suggested", "R": "resource", None: "not coded"},
}


def read_payload(page):
    payload = json.loads(re.search(r'^const D = (.+);$', page, flags=re.M)[1])
    rows = payload["rows"]
    if [r["id"] for r in rows] != [f"T{i:02d}" for i in range(1, 40)] or len(payload["context"]) != 11:
        raise ValueError("Check preprint v1 sample and IDs before publishing")
    for row in rows:
        if set(row["codes"]) != set(AXES) or not set(row["codes"].values()) <= set(LABELS["en"]):
            raise ValueError("Unexpected dimension code in " + row["id"])
        if (row["q"] not in (None, "E", "S") or row["family"] not in FAMILIES | {None}
                or bool(row["q"]) != bool(row["family"])):
            raise ValueError("Unexpected quality coding in " + row["id"])
        url = urlparse(row["link"])
        if url.scheme != "https" or not url.netloc or not row["justif"]:
            raise ValueError("Missing or invalid source or coding note in " + row["id"])
    if (Counter(r["codes"]["val"] for r in rows) != {"E": 23, "S": 8, None: 8}
            or sum(r["q"] is not None for r in rows) != 28
            or sum(r["family"] == "secu" for r in rows) != 12):
        raise ValueError("Coded values diverge from v1 findings")
    return payload


def export_rows(payload):
    # Explicit allowlist. Never serialize the full source, personal data or quotations.
    return [{"id": row["id"], **{a: row["codes"][a] for a in AXES},
             "quality": row["q"], "family": row["family"]} for row in payload["rows"]]


def as_date(date, lang):
    year, m, *rest = date.split("-")
    month = MONTHS[lang][int(m) - 1]
    if not rest:
        return f"{month} {year}"
    day = int(rest[0])
    if lang == "en":
        return f"{month} {day}, {year}"
    return f"{'1er' if day == 1 else day} {month} {year}"


def cell(code, lang, quality=False):
    label = LABELS[lang][code]
    cls = ("q" if quality else "") + code.lower() if code else "none"
    return (f'<td class="c"><span class="cell {cls}" title="{label}" aria-hidden="true">'
            f'{"R" if code == "R" else ""}</span><span class="sr">{label}</span></td>')


def record(row, lang):
    fr = lang == "fr"
    key = row["id"]
    date = as_date(row["date"], lang)
    org = row["orgDetail"] if row["lane"] in ("Autres", "Other") else row["org"]
    label = "Effet sur la santé rapporté" if fr else "Reported health effect"
    dot = f'<span class="hdot" aria-hidden="true"></span><span class="sr">{label}</span>'
    cells = "".join(cell(row["codes"][a], lang) for a in AXES) + cell(row["q"], lang, True)
    meta = " · ".join(filter(None, (row["role"], row["orgDetail"], row["situation"], date)))
    coding = "Codage" if fr else "Coding"
    quality = "Qualité" if fr else "Quality"
    notes = "Remarques" if fr else "Notes"
    publication = row["media"] or row["sourceType"] or "Source"
    source = f'<a href="{escape(row["link"])}" rel="noopener noreferrer" target="_blank">{escape(publication)}</a>'
    link = ("Lien vers la fiche " if fr else "Link to record ") + key
    fields = f'<dt>{coding}</dt><dd>{escape(row["justif"])}</dd>'
    if row["qNature"]:
        fields += f'<dt>{quality}</dt><dd>{escape(row["qNature"])}</dd>'
    fields += f'<dt>Source</dt><dd>{source}</dd>'
    if row["remarks"]:
        fields += f'<dt>{notes}</dt><dd>{escape(row["remarks"])}</dd>'
    return f'''<tr id="row-{key}" class="mrow">
<th scope="row" class="c-t"><a class="mbtn" href="#det-{key}"><span class="mid">{key}</span><span class="mname">{escape(row["short"])}</span><span class="mmeta"><span class="mo">{escape(org)}</span><span class="md"> · {date}</span></span><span class="chev" aria-hidden="true"></span></a></th>
{cells}<td class="c c-health">{dot if row["health"] else ""}</td></tr>
<tr id="det-{key}" class="mdet"><td colspan="9"><div class="det">
<p class="det-meta">{escape(meta)}</p><p>{escape(row["summary"])}</p>
<dl>{fields}</dl><p><a href="#row-{key}">{link}</a></p>
</div></td></tr>'''


def context_table(items, lang):
    headers = (["Date", "Organisation", "Acteur", "Contenu (paraphrase)"] if lang == "fr"
               else ["Date", "Organization", "Actor", "Content (paraphrase)"])
    cells = "".join(f'<th scope="col">{label}</th>' for label in headers)
    rows = []
    for i, item in enumerate(items, 1):
        rows.append(f'<tr id="context-{i:02d}"><th scope="row">{as_date(item["date"], lang)}</th>'
                    f'<td>{escape(item["org"])}</td><td>{escape(item["actor"])}</td>'
                    f'<td>{escape(item["content"])}<br><small>{escape(item["nature"])}</small></td></tr>')
    return "\n".join([f'<table class="dt" aria-labelledby="tabA2"><thead><tr>{cells}</tr></thead><tbody>',
                      *rows, "</tbody></table>"])


def schema(page, lang):
    fr = lang == "fr"
    pattern = r'<script type="application/ld\+json">(.+?)</script>'
    block = re.search(pattern, page)
    data = json.loads(block[1])
    graph = data["@graph"]
    article = next(node for node in graph if node["@type"] == "ScholarlyArticle")
    web = next(node for node in graph if node["@type"] == "WebPage")
    web["dateModified"] = "2026-12-26"
    dataset_id = ORIGIN + URLS["fr"] + "#coding-data"
    dataset = {
        "@type": "Dataset", "@id": dataset_id, "version": "1",
        "url": ORIGIN + URLS[lang] + "#coding-data",
        "name": ("Conditions de travail et sécurité de l’IA, codage de 39 témoignages" if fr else
                 "Working conditions and AI safety, coding of 39 public accounts"),
        "description": ("Codage des six axes de Gollac et de la qualité du travail dans 39 témoignages publics. "
                        "Ce corpus qualitatif ne permet pas de mesurer une prévalence." if fr else
                        "Six Gollac dimensions and reported effects on work quality in 39 public accounts. "
                        "This qualitative sample cannot establish prevalence."),
        "creator": {"@type": "Person", "@id": ORIGIN + "/a-propos/#person", "name": "Charles Broutin"},
        "publisher": {"@id": ORIGIN + "/#organization"},
        "isBasedOn": {"@id": article["@id"]},
        "isAccessibleForFree": True, "temporalCoverage": "2024-01-01/2026-09-30",
        "distribution": [{"@type": "DataDownload", "encodingFormat": mime,
                          "contentUrl": ORIGIN + DATA + filename}
                         for filename, mime in [(CSV, "text/csv"), (JSON, "application/json")]],
    }
    data["@graph"] = [node for node in graph if node.get("@id") != dataset_id] + [dataset]
    return page[:block.start(1)] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + page[block.end(1):]


def build(page, lang, payload):
    def fill(text, pattern, content):
        text, changes = re.subn(pattern, lambda m: m[1] + "\n" + content + "\n" + m[2], text, flags=re.S)
        if changes != 1:
            raise ValueError("Could not locate a unique appendix container")
        return text

    page = fill(page, r'(<tbody id="mbody">).*?(</tbody>)',
                "\n".join(record(r, lang) for r in payload["rows"]))
    page = fill(page, r'(<div class="tablewrap annex-ctx" id="t-ctx">).*?(</div>)',
                context_table(payload["context"], lang))
    return schema(page, lang)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    pages = {lang: ROOT / path.lstrip("/") / "index.html" for lang, path in URLS.items()}
    text = {lang: path.read_text(encoding="utf-8") for lang, path in pages.items()}
    sources = {lang: read_payload(page) for lang, page in text.items()}
    values = export_rows(sources["fr"])
    if values != export_rows(sources["en"]):
        raise ValueError("FR and EN coding differs")
    for fr, en in zip(sources["fr"]["rows"], sources["en"]["rows"]):
        if fr["date"] != en["date"] or fr["link"] != en["link"]:
            raise ValueError("Source mismatch for " + fr["id"])
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(values[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(values)
    dest = ROOT / DATA.lstrip("/")
    if not (dest / GUIDE).is_file():
        raise ValueError("Missing bilingual codebook")
    targets = {pages[lang]: build(text[lang], lang, sources[lang]) for lang in pages}
    targets[dest / JSON] = json.dumps(values, ensure_ascii=False, indent=2) + "\n"
    targets[dest / CSV] = stream.getvalue()
    for path, content in targets.items():
        if args.check:
            if path.read_bytes() != content.encode("utf-8"):
                raise SystemExit(f"Out of date: {path.relative_to(ROOT)}")
        else:
            path.write_text(content, encoding="utf-8")
    print("Preprint v1 (FR + EN): 39 observations, 11 context items, 31 value conflicts, 28 quality flags, 12 safety-related.")


if __name__ == "__main__":
    main()
