# Retired: drew the programme marks of the former homepage. The current homepage (scripts/build-home.py) does not use them.
"""Draws the two programme marks of the homepages (/ and /en/) from the site's own data.

- OccupationalHealthBench: one tick per response pattern of OccupationalHealthBench Employeur — 50 scenarios (columns)
  x 5 models (rows), read from benchmark/employeur/occupationalhealthbench-employer-v1-scenarios.csv.
  Full ink: the model advised occupational health in 3 runs out of 3; light: 1 or 2; rust: never.
- Observatoire: the world map of /observatoire/ as a grid of dots (assets/data/observatoire-monde.json),
  each dot shaded by the share of 15-64 year olds who have used generative AI
  (content/observatoire/usage-ia.json, "adults", latest value); France in rust.

Run after updating either data file:  python3 scripts/build-home-marks.py
"""
import csv, json, re
from pathlib import Path
from matplotlib.path import Path as MPath
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
INK, RUST = "#1f3730", "#ab482c"


def bench_mark():
    rows = list(csv.DictReader(open(ROOT / "benchmark/employeur/occupationalhealthbench-employer-v1-scenarios.csv", encoding="utf-8")))
    models = [k for k in rows[0] if k not in ("scenario_id", "category", "runs_per_model", "source")]
    pitch, w, h, gap = 3.0, 1.6, 8.0, 4.0
    width, height = len(rows) * pitch - (pitch - w), len(models) * (h + gap) - gap
    out = []
    for j, m in enumerate(models):
        y = j * (h + gap)
        for i, r in enumerate(rows):
            v = int(r[m])
            fill, op = (RUST, 1) if v == 0 else (INK, 1) if v == 3 else (INK, .3)
            attr = f' fill-opacity="{op}"' if op != 1 else ""
            out.append(f'<rect x="{i*pitch:.1f}" y="{y:.1f}" width="{w}" height="{h}" fill="{fill}"{attr}/>')
    body = "".join(out)
    return (f'<svg class="program-icon program-mark" viewBox="0 0 {width:.1f} {height:.1f}" width="{width:.0f}" '
            f'height="{height:.0f}" aria-hidden="true" focusable="false">{body}</svg>')


def polygons(d):
    polys, cur = [], []
    for cmd, x, y in re.findall(r"([MLZ])\s*(?:(-?[\d.]+)[ ,](-?[\d.]+))?", d):
        if cmd == "M":
            if cur: polys.append(cur)
            cur = [(float(x), float(y))]
        elif cmd == "L":
            cur.append((float(x), float(y)))
        else:
            if cur: polys.append(cur)
            cur = []
    if cur: polys.append(cur)
    return [MPath(np.array(p)) for p in polys if len(p) > 2]


def map_mark():
    world = json.load(open(ROOT / "assets/data/observatoire-monde.json", encoding="utf-8"))
    usage = json.load(open(ROOT / "content/observatoire/usage-ia.json", encoding="utf-8"))["adults"]["values"]
    world = [f for f in world if f["id"] != "ATA"]
    step = 21.0                     # source units (frame 1000 x 459)
    x0, y0, x1, y1 = 0, 8, 1000, 449
    cols, rows = int((x1 - x0) / step), int((y1 - y0) / step)
    shapes = [(f["id"], polygons(f["d"])) for f in world]
    sub = np.array([(a, b) for a in (.2, .5, .8) for b in (.2, .5, .8)])
    grid = {}
    for r in range(rows):
        for c in range(cols):
            pts = np.array([(x0 + (c + a) * step, y0 + (r + b) * step) for a, b in sub])
            best, cover = None, 0
            for cid, polys in shapes:
                n = sum(int(p.contains_points(pts).sum()) for p in polys)
                if n > cover: best, cover = cid, n
            if cover >= 2: grid[(c, r)] = best
    fra = next(f for f in world if f["id"] == "FRA")["c"]
    grid[(int((fra[0] - x0) / step), int((fra[1] - y0) / step))] = "FRA"
    s, rad = 3.1, 1.22              # output pitch and dot radius
    out = []
    for (c, r), cid in sorted(grid.items(), key=lambda k: k[0][::-1]):
        vals = [v for v in usage.get(cid, []) if v is not None]
        if cid == "FRA": fill, op = RUST, 1
        elif not vals: fill, op = INK, .2
        else:
            v = vals[-1]
            fill, op = INK, (.38 if v < 15 else .6 if v < 25 else .82 if v < 40 else 1)
        attr = f' fill-opacity="{op}"' if op != 1 else ""
        out.append(f'<circle cx="{c*s+s/2:.2f}" cy="{r*s+s/2:.2f}" r="{rad if cid != "FRA" else rad*1.35:.2f}" fill="{fill}"{attr}/>')
    width, height = cols * s, rows * s
    return (f'<svg class="program-icon program-mark" viewBox="0 0 {width:.1f} {height:.1f}" width="{width:.0f}" '
            f'height="{height:.0f}" aria-hidden="true" focusable="false">{"".join(out)}</svg>')


def write(bench, world):
    for page, links in (("index.html", ("/benchmark/", "/observatoire/")), ("en/index.html", ("/en/benchmark/", "/en/observatory/"))):
        p = ROOT / page
        html = p.read_text(encoding="utf-8")
        for svg, href in ((bench, links[0]), (world, links[1])):
            pat = re.compile(r'(<article class="program"[^>]*>)<svg class="program-icon(?:(?!</article>).)*?</svg>(?=(?:(?!</article>).)*href="' + re.escape(href) + '")', re.S)
            html, n = pat.subn(lambda m: m.group(1) + svg, html, count=1)
            if n != 1: raise SystemExit(f"{page}: programme {href} not found")
        p.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    write(bench_mark(), map_mark())
    print("Programme marks written to index.html and en/index.html")
