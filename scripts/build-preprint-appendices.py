"""Rebuild the three preprint appendices and the v2 public coding files.

The existing, translated figure payloads in the two articles are the source.
Since version 2.1, witnesses are identified by number and role only: never add their
names, or a link whose address contains one, to the payloads.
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
CSV, JSON, GUIDE = "coding-v2.csv", "coding-v2.json", "codebook-v2.md"
CSV_V1, HEALTH_V1 = "coding-v1.csv", 15  # published version 1; health data were never in the public files
AXES = ("int", "emo", "aut", "rap", "val", "ins")
FAMILIES = {"secu", "rech", "prod", "comp", "coop", "np"}
REVISED = "2027-01-01"  # version 2.1 of the article; the coding files are still those of version 2
# The address of the main source contains the name of a witness: the link is left out and marked with a dagger.
NO_LINK = {"T08", "T12", "T43", "T45", "T57", "T60", "T70", "T71"}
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
    if sorted(r["id"] for r in rows) != [f"T{i:02d}" for i in range(1, 74)] or len(payload["context"]) != 16:
        raise ValueError("Check preprint v2 sample and IDs before publishing")
    if [r["sortDate"] for r in rows] != sorted(r["sortDate"] for r in rows):
        raise ValueError("Rows must be in chronological order")
    for row in rows:
        if "witness" in row:
            raise ValueError("Witness names must not be published: " + row["id"])
        if set(row["codes"]) != set(AXES) or not set(row["codes"].values()) <= set(LABELS["en"]):
            raise ValueError("Unexpected dimension code in " + row["id"])
        if (row["q"] not in (None, "E", "S") or row["family"] not in FAMILIES | {None}
                or bool(row["q"]) != bool(row["family"])):
            raise ValueError("Unexpected quality coding in " + row["id"])
        url = urlparse(row["link"] or "")
        linked = url.scheme == "https" and bool(url.netloc)
        if linked == (row["id"] in NO_LINK) or not row["justif"]:
            raise ValueError("Missing or invalid source or coding note in " + row["id"])
    if (Counter(r["codes"]["val"] for r in rows) != {"E": 48, "S": 13, None: 12}
            or sum(r["q"] is not None for r in rows) != 46
            or sum(r["family"] == "secu" for r in rows) != 29
            or Counter(r["added"] for r in rows) != {1: 39, 2: 34}):
        raise ValueError("Coded values diverge from v2 findings")
    return payload


def export_rows(payload):
    # Explicit allowlist. Never serialize the full source, personal data or quotations.
    return [{"id": row["id"], **{a: row["codes"][a] for a in AXES},
             "quality": row["q"], "family": row["family"], "added_in_version": row["added"]}
            for row in sorted(payload["rows"], key=lambda r: r["id"])]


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


def detail(row):
    """What the role adds to the short description and the organisation already shown."""
    role, short = row["role"], row["short"]
    extra = re.fullmatch(re.escape(short) + r"(?:, (.+)| \(([^()]+)\))?", role)
    text = (extra[1] or extra[2]) if extra else role
    if not text or text.casefold() == row["orgDetail"].casefold():
        return None
    return text if text[1].isupper() else text[0].upper() + text[1:]  # xAI keeps its small x


def record(row, lang):
    fr = lang == "fr"
    key = row["id"]
    date = as_date(row["date"], lang)
    org = row["orgDetail"] if row["lane"] in ("Autres", "Other") else row["org"]
    label = "Effet sur la santé rapporté" if fr else "Reported health effect"
    dot = f'<span class="hdot" aria-hidden="true"></span><span class="sr">{label}</span>'
    cells = "".join(cell(row["codes"][a], lang) for a in AXES) + cell(row["q"], lang, True)
    added = ("ajouté dans la version 2" if fr else "added in version 2") if row["added"] == 2 else None
    meta = " · ".join(filter(None, (detail(row), row["orgDetail"], row["situation"], date, added)))
    coding = "Codage" if fr else "Coding"
    quality = "Qualité" if fr else "Quality"
    notes = "Remarques" if fr else "Notes"
    publication = row["media"] or row["sourceType"] or "Source"
    source = (f'<a href="{escape(row["link"])}" rel="noopener noreferrer" target="_blank">{escape(publication)}</a>'
              if row["link"] else escape(publication) + "†")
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


COURT = {"T33", "T48", "T49", "T50", "T51", "T52", "T53"}
PACE = {"T12", "T39", "T59", "T60", "T61", "T69", "T70", "T71", "T72", "T73"}
AXIS_LABELS = {
    "fr": {"val": "Conflits de valeurs", "rap": "Rapports sociaux", "aut": "Autonomie", "int": "Intensité",
           "ins": "Insécurité", "emo": "Exigences émotionnelles"},
    "en": {"val": "Value conflicts", "rap": "Social relations", "aut": "Autonomy", "int": "Intensity",
           "ins": "Insecurity", "emo": "Emotional demands"},
}


def robustness_table(rows, lang):
    fr = lang == "fr"
    with (ROOT / DATA.lstrip("/") / CSV_V1).open(encoding="utf-8", newline="") as handle:
        v1 = [{"id": r["id"], "codes": {a: r[a] or None for a in AXES}, "q": r["quality"] or None,
               "family": r["family"] or None} for r in csv.DictReader(handle)]
    subsets = [
        ("Version 1" if fr else "Version 1", v1, HEALTH_V1),
        ("Ajouts" if fr else "Additions", [r for r in rows if r["added"] == 2], None),
        ("Version 2" if fr else "Version 2", rows, None),
        ("Sans les déclarations judiciaires" if fr else "Without court declarations", [r for r in rows if r["id"] not in COURT], None),
        ("Sans les départs liés au rythme" if fr else "Without pace-related departures", [r for r in rows if r["id"] not in PACE], None),
        ("Sans Anthropic" if fr else "Without Anthropic", [r for r in rows if r["lane"] != "Anthropic"], None),
    ]
    space = "\u00a0" if fr else ""

    def share(k, n):
        return f"{k} ({round(100 * k / n)}{space}%)"

    head = "".join(f'<th scope="col">{escape(name)}<br><small>n = {len(items)}</small></th>' for name, items, _ in subsets)
    body = []
    measures = [(AXIS_LABELS[lang][a], lambda r, a=a: r["codes"][a] in ("E", "S")) for a in ("val", "rap", "aut", "int", "ins", "emo")]
    measures += [("Impact sur la qualité du travail" if fr else "Impact on work quality", lambda r: bool(r["q"])),
                 ("dont travail de sécurité" if fr else "of which safety work", lambda r: r["family"] == "secu"),
                 ("Effets sur la santé" if fr else "Health effects", None)]
    for label, test in measures:
        cells = ""
        for _, items, health in subsets:
            k = sum(map(test, items)) if test else (health if health is not None else sum(bool(r["health"]) for r in items))
            cells += f"<td>{share(k, len(items))}</td>"
        body.append(f'<tr><th scope="row">{label}</th>{cells}</tr>')
    first = "Mesure" if fr else "Measure"
    return "\n".join([f'<table class="dt" aria-labelledby="tabA3"><thead><tr><th scope="col">{first}</th>{head}</tr></thead><tbody>',
                      *body, "</tbody></table>"])


def schema(page, lang):
    fr = lang == "fr"
    pattern = r'<script type="application/ld\+json">(.+?)</script>'
    block = re.search(pattern, page)
    data = json.loads(block[1])
    graph = data["@graph"]
    article = next(node for node in graph if node["@type"] == "ScholarlyArticle")
    web = next(node for node in graph if node["@type"] == "WebPage")
    web["dateModified"] = REVISED
    dataset_id = ORIGIN + URLS["fr"] + "#coding-data"
    dataset = {
        "@type": "Dataset", "@id": dataset_id, "version": "2",
        "url": ORIGIN + URLS[lang] + "#coding-data",
        "name": ("Conditions de travail et sécurité de l’IA, codage de 73 témoignages" if fr else
                 "Working conditions and AI safety, coding of 73 public accounts"),
        "description": ("Codage des six axes de Gollac et de la qualité du travail dans 73 témoignages publics. "
                        "Ce corpus qualitatif ne permet pas de mesurer une prévalence." if fr else
                        "Six Gollac dimensions and reported effects on work quality in 73 public accounts. "
                        "This qualitative sample cannot establish prevalence."),
        "creator": {"@type": "Person", "@id": ORIGIN + "/a-propos/#person", "name": "Charles Broutin"},
        "publisher": {"@id": ORIGIN + "/#organization"},
        "isBasedOn": {"@id": article["@id"]},
        "isAccessibleForFree": True, "temporalCoverage": "2024-01-01/2026-12-28",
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
    page = fill(page, r'(<div class="tablewrap annex-ctx" id="t-rob">).*?(</div>)',
                robustness_table(payload["rows"], lang))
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
    print("Preprint v2 (FR + EN): 73 observations, 16 context items, 61 value conflicts, 46 quality flags, 29 safety-related.")


if __name__ == "__main__":
    main()
