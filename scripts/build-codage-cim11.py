"""Écrit la page de l’étude pilote « Codage CIM-11 » : /benchmark/codage-cim11/ (en français seulement).

Trois modèles, 150 diagnostics présentés chacun deux fois (seul, puis dans une note clinique), trois conditions
(codage libre, choix guidé entre deux rubriques, recherche autonome dans la classification), passations des
13 et 14 décembre 2026 avec la console BenchMedTrav CIM-11 1.3. Les graphiques et les tableaux de résultats
sont ceux du tableau de bord d’analyse : leur HTML et leur code sont repris tels quels de
content/benchmark/codage-cim11/tableau-de-bord.txt, et le code de dessin tourne sur les données agrégées des
réponses (appels.json : modèle, condition, statut, jetons de sortie, limite, coût ; ni diagnostic ni corrigé).

Entrées  : content/benchmark/codage-cim11/ (appels.json, recherche_par_methode.json, recherche_libre.json,
           recherche.json, reglages.json, tableau-de-bord.txt).
Sorties  : benchmark/codage-cim11/index.html, cim11.js, cim11.css, codage-cim11-modeles.csv.
           À la première écriture, l’en-tête, la navigation et le pied viennent de la page Droit & santé au
           travail ; ensuite le script garde ceux de la page existante. d3 est celui de /benchmark/droit-lean/.

Depuis la racine du dépôt, puis la chaîne du README (render-static-navigation, enforce-indexing-scope,
build-search-index, validate-site) :

    python3 scripts/build-codage-cim11.py
"""
import csv, html, io, json, pathlib, re, statistics

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENTREES = ROOT / 'content/benchmark/codage-cim11'
DOSSIER = ROOT / 'benchmark/codage-cim11'
CHEMIN = '/benchmark/codage-cim11/'
URL = 'https://www.iasantetravail.com'
DATE = '2026-12-14'
MODELE_PAGE = DOSSIER / 'index.html' if (DOSSIER / 'index.html').exists() else ROOT / 'benchmark/droit-lean/index.html'
ANCIEN = MODELE_PAGE.read_text(encoding='utf-8')

NB = '&nbsp;'
def t(s):
    """Typographie française : espaces insécables avant : ; ? ! et %."""
    return re.sub(r' ([:;?!%])', NB + r'\1', s)
def n(v):
    return f'{v:,}'.replace(',', NB)
def d(v, k=1):
    return f'{v:.{k}f}'.replace('.', ',')
def pts(v, k=1):
    return ('+' if v > 0 else '−' if v < 0 else '') + d(abs(v), k)
def usd(v, k=3):
    return d(v, k) + NB + '$'
esc = html.escape

A = json.loads((ENTREES / 'appels.json').read_text(encoding='utf-8'))
APPELS = [dict(zip(A['champs'], l)) for l in A['lignes']]
PAR_METHODE = {r['methode']: r for r in json.loads((ENTREES / 'recherche_par_methode.json').read_text(encoding='utf-8'))}
PAR_MODELE = json.loads((ENTREES / 'recherche_libre.json').read_text(encoding='utf-8'))
RECHERCHE = json.loads((ENTREES / 'recherche.json').read_text(encoding='utf-8'))
REGLAGES = {r['modele']: r for r in json.loads((ENTREES / 'reglages.json').read_text(encoding='utf-8'))}

BRAS = ['Codage libre', 'Choix guidé', 'Recherche autonome']
MODELES = ['GPT-6.1 Sol', 'DeepSeek V4.1 Flash', 'Mistral Small 4']
SANS = {'abstention', 'réponse tronquée', 'limite de recherche', 'erreur technique', 'commande non exécutée'}
def cellule(m, b):
    rs = [a for a in APPELS if (m is None or a['modele'] == m) and a['bras'] == b]
    justes = sum(a['statut'] == 'juste' for a in rs)
    sans = sum(a['statut'] in SANS for a in rs)
    inexistants = sum(a['statut'] == 'code inexistant' for a in rs)
    return {'n': len(rs), 'justes': justes, 'faux': len(rs) - justes - sans, 'inexistants': inexistants, 'sans': sans,
            'pct': 100 * justes / len(rs), 'cout': sum(a['cout_total_usd'] for a in rs),
            'tokens': int(statistics.median(a['tokens_sortie'] for a in rs))}
TOT = {b: cellule(None, b) for b in BRAS}
PM = {(m, b): cellule(m, b) for m in MODELES for b in BRAS}
N_APPELS = len(APPELS)
LIBRE_PM = {r['modele']: r for r in PAR_MODELE}

# contrôles : les chiffres cités dans les textes sont ceux des données
assert N_APPELS == 2700 and all(TOT[b]['n'] == 900 for b in BRAS)
assert [TOT[b]['justes'] for b in BRAS] == [281, 896, 871]
assert [PM[(m, 'Codage libre')]['justes'] for m in MODELES] == [143, 108, 30]
assert PM[('Mistral Small 4', 'Codage libre')]['inexistants'] == 137
assert (PAR_METHODE['Codage libre']['ecart_points'], PAR_METHODE['Choix guidé']['ecart_points']) == (65.6, -2.8)
assert set(REGLAGES[m]['limite_sortie'] for m in MODELES) == {2048}

# ---------------------------------------------------------------- textes
TITRE = 'Quel est le meilleur moyen d’aider les modèles à trouver le bon code CIM-11&nbsp;?'
TITRE_COURT = 'Aider les modèles d’IA à coder en CIM-11'
NOM = {'Codage libre': 'Codage libre', 'Choix guidé': 'Choix guidé', 'Recherche autonome': 'Recherche autonome'}
pct = {b: d(TOT[b]['pct']) + NB + '%' for b in BRAS}
EC_LIBRE, EC_GUIDE = PAR_METHODE['Codage libre'], PAR_METHODE['Choix guidé']

OUVERTURE = f'''<p>{t(f"Trois modèles d’IA ont cherché le code CIM-11 de 150 diagnostics, présentés chacun seul puis dans une note clinique, dans trois conditions : de mémoire, en choisissant entre deux rubriques proposées, ou en consultant eux-mêmes la classification. De mémoire, ils rendent le code exact dans {pct['Codage libre']} des cas. Entre deux rubriques, {pct['Choix guidé']}. En consultant la classification, {pct['Recherche autonome']}.")}</p>
        <p>{t(f"La consultation de la classification apporte l’essentiel du gain : {pts(EC_LIBRE['ecart_points'])} points sur le codage de mémoire. Elle reste un peu en dessous du choix guidé ({pts(EC_GUIDE['ecart_points'])} points), où la bonne rubrique figure parmi les deux propositions. De mémoire, GPT-6.1 Sol trouve le code exact une fois sur deux, Mistral Small 4 une fois sur dix, avec {PM[('Mistral Small 4', 'Codage libre')]['inexistants']} codes qui n’existent pas dans la classification.")}</p>'''

METHODE = f'''<p><strong>150 diagnostics, deux formulations.</strong> {t("Les diagnostics couvrent 14 chapitres de la CIM-11 MMS française (OMS, version 2026-01). Chacun est présenté seul, puis dans une note clinique : 300 réponses par modèle et par condition.")}</p>
          <p><strong>Trois conditions.</strong></p>
          <ul>
            <li>{t("Codage libre : le modèle donne le code de mémoire.")}</li>
            <li>{t("Choix guidé : il choisit entre la rubrique attendue et une rubrique voisine, présentées avec leur libellé.")}</li>
            <li>{t("Recherche autonome : il interroge une copie locale de la classification, par mots ou par fiche de rubrique, en quatre consultations au plus, puis répond.")}</li>
          </ul>
          <p><strong>Trois modèles, une passation chacun.</strong> {t(f"GPT-6.1 Sol, DeepSeek V4.1 Flash et Mistral Small 4 traitent les 150 diagnostics dans les trois conditions, soit {n(N_APPELS)} réponses, avec {n(2048)} jetons de sortie. Une réponse vide coupée à cette limite est redemandée une fois avec un plafond doublé. Les passations du 13 décembre ont été reprises le 14 avec la version 1.3 de la console, qui exécute aussi les commandes de recherche suivies de texte.")}</p>
          <p><strong>Un code exact, au caractère près.</strong> {t("Seule compte juste la rubrique attendue. La présentation est tolérée : espaces, mise en forme, point final, une seule rubrique citée. Tout le reste compte faux : rubrique voisine, catégorie trop large, code inexistant, abstention, réponse tronquée.")}</p>
          <p><strong>Des comparaisons appariées.</strong> {t("Chaque réponse est comparée à celle du même modèle, pour le même diagnostic et la même formulation, dans l’autre condition (test exact de McNemar). Les intervalles à 95 % viennent de 5 000 rééchantillonnages des 150 diagnostics.").replace('5 000', '5' + NB + '000')}</p>'''

CITATION = f'''<p>Broutin C. <cite>{TITRE}</cite> Étude pilote. IA &amp; Santé au Travail, 2026.</p>
          <p>{t("Analyse du 14 décembre 2026, calculée sur l’export des passations reprises. Le corrigé est celui de la console d’évaluation.")}</p>
          <p>{t("Le fichier donne, pour chaque modèle et chaque condition, les codes exacts, les codes faux, dont les codes inexistants, les réponses sans code et le coût des appels. Les diagnostics et leur corrigé ne sont pas publiés.")}</p>
          <div class="bench-intro-links">
            <a href="{CHEMIN}codage-cim11-modeles.csv" type="text/csv" download>Résultats par modèle et par condition (CSV)</a>
          </div>'''


# ---------------------------------------------------------------- graphiques et tableaux repris tels quels du tableau de bord
TDB = (ENTREES / 'tableau-de-bord.txt').read_text(encoding='utf-8')
def bloc_tdb(debut, fin):
    s = TDB[TDB.index(debut):TDB.index(fin)]
    s = s.replace(' dash-skeleton', '').replace(' data-embeddable', '')
    s = re.sub(r"<h2 class='pd-h2'( id='[^']+'>)(.*?)</h2>", r'<h3\1\2</h3>', s)
    return s
DASH_HTML = '<div class="pd-zone">\n' + bloc_tdb("<section id='composition'>", "<details class='pd-details'") + '</div>\n'
for i in ['composition', 'budget', 'prix', 'methodes', 'comparaison', 'detail']:
    assert f"<section id='{i}'>" in DASH_HTML, i
assert 'pd-h2' not in DASH_HTML and 'pd-details' not in DASH_HTML

CSS = '''/* Écrit par scripts/build-codage-cim11.py : ne pas modifier à la main. */
.benchmark-page.cim11-page { --page-title-size: clamp(31px, 3.9vw, 54px); }
.cim11-page .bench-masthead h1 { max-width: min(100%, 1120px) !important; }
.bmt-highlights.cim11-cles { grid-template-columns: repeat(auto-fit, minmax(min(100%, 190px), 1fr)); }
.bmt-results .bmt-more > p { color: var(--bmt-muted); font-size: .9rem; }
.bmt-results .bmt-more table { min-width: 560px; }
.pd-zone { --pd-ink: #1E2925; --pd-muted: #5A645F; --pd-line: #D5D9D1; --pd-panel: #FBFBF8; color: var(--pd-ink); }
.pd-zone section { margin: 0 0 2.6rem; }
.pd-zone h3 { margin: 0 0 .5rem; }
.pd-zone .pd-p { max-width: 74ch; margin: .4em 0 1em; }
.pd-zone .pd-note { max-width: 82ch; margin: .8em 0 1.1em; color: var(--pd-muted); font-size: .88em; }
.pd-zone .pd-num { font-weight: 600; font-variant-numeric: tabular-nums; white-space: nowrap; }
.pd-zone .pd-card { background: var(--pd-panel); border: 1px solid var(--pd-line); border-radius: 8px; padding: 16px; }
.pd-zone .pd-legend { display: flex; flex-wrap: wrap; gap: 6px 20px; margin: 0 0 12px; font-size: .88em; }
.pd-zone .pd-legend-item { display: inline-flex; align-items: center; gap: 7px; }
.pd-zone .pd-chart { position: relative; min-height: 300px; }
.pd-zone .pd-chart svg { display: block; overflow: visible; }
.pd-zone .pd-tip { position: absolute; z-index: 2; pointer-events: none; max-width: 260px; background: #FFFFFF; color: var(--pd-ink); border: 1px solid var(--pd-line); border-radius: 6px; padding: 8px 10px; font-size: .82em; line-height: 1.45; box-shadow: 0 2px 8px rgba(30, 41, 37, .14); font-variant-numeric: tabular-nums; }
.pd-zone .pd-tip[hidden] { display: none; }
.pd-zone .pd-tip-titre { font-weight: 600; margin-bottom: 2px; }
.pd-zone .pd-tip-score { color: var(--pd-muted); margin-top: 2px; }
.pd-zone .pd-tablewrap { overflow-x: auto; background: var(--pd-panel); border: 1px solid var(--pd-line); border-radius: 8px; }
.bmt-results .pd-zone table.pd-table { min-width: 0; width: 100%; border-collapse: collapse; font-size: .92em; font-weight: 400; font-variant-numeric: tabular-nums; }
.bmt-results .pd-zone table.pd-table th, .bmt-results .pd-zone table.pd-table td { border: 0; border-bottom: 1px solid var(--pd-line); background: none; text-align: right; }
.bmt-results .pd-zone table.pd-table th { font-weight: 500; color: var(--pd-muted); padding: 10px 12px 8px; vertical-align: bottom; line-height: 1.3; }
.bmt-results .pd-zone table.pd-table td { padding: 8px 12px; white-space: nowrap; }
.bmt-results .pd-zone table.pd-table .pd-gauche, .bmt-results .pd-zone table.pd-table .pd-nom { text-align: left; }
.bmt-results .pd-zone table.pd-table tbody tr:last-child td { border-bottom: 0; }
'''

LISTES = {c: sorted({r[A['champs'].index(c)] for r in A['lignes']}) for c in ['modele', 'bras', 'statut']}
APPELS_JSON = json.dumps({'champs': A['champs'], 'listes': LISTES,
                          'lignes': [[LISTES[c].index(v) if c in LISTES else v for c, v in zip(A['champs'], r)] for r in A['lignes']]},
                         ensure_ascii=False, separators=(',', ':'))
DONNEES_TDB = {'recherche_par_methode': list(PAR_METHODE.values()), 'recherche_libre': PAR_MODELE}
CODE_TDB = TDB[TDB.index('<script>') + len('<script>'):TDB.rindex('</script>')]
assert "dash.draw('graphique-scores'" in CODE_TDB and "dash.draw('graphique-prix'" in CODE_TDB
JS = ('/* Graphiques et tableaux de l’étude pilote Codage CIM-11.\n'
      '   Écrit par scripts/build-codage-cim11.py : ne pas modifier à la main. Nécessite d3 (d3.min.js, chargé avant). */\n'
      '(() => {\n'
      'const COMPACT = ' + APPELS_JSON + ';\n'
      'const DONNEES = ' + json.dumps(DONNEES_TDB, ensure_ascii=False, separators=(',', ':')) + ';\n'
      'DONNEES.appels = COMPACT.lignes.map((l) => Object.fromEntries(COMPACT.champs.map((c, i) => [c, COMPACT.listes[c] ? COMPACT.listes[c][l[i]] : l[i]])));\n'
      '''const dash = (() => {
  const calculs = {}, memo = {}, dessins = {};
  return {
    calc(nom, def) { calculs[nom] = def; },
    data(nom) {
      if (!(nom in memo)) memo[nom] = nom in DONNEES ? DONNEES[nom] : calculs[nom].fn(...calculs[nom].inputs.map((i) => dash.data(i).data));
      return {status: 'ok', data: memo[nom]};
    },
    draw(nom, fn) { dessins[nom] = fn; },
    dessine(el) { const f = dessins[el.dataset.draw]; if (f) f(el); }
  };
})();
''' + CODE_TDB + '''
for (const el of document.querySelectorAll('.pd-zone [data-draw]')) dash.dessine(el);
const largeurs = new WeakMap();
const obs = new ResizeObserver((entrees) => {
  for (const e of entrees) {
    const w = Math.round(e.contentRect.width);
    if (largeurs.get(e.target) === w) continue;
    largeurs.set(e.target, w);
    dash.dessine(e.target);
  }
});
for (const el of document.querySelectorAll('.pd-zone .pd-chart')) { largeurs.set(el, el.clientWidth); obs.observe(el); }
})();
''')


# ---------------------------------------------------------------- tableaux annexes
rangs = ''
for m in MODELES:
    for b in BRAS:
        r = PM[(m, b)]
        rangs += (f'<tr><th scope="row">{m}</th><td>{NOM[b]}</td><td>{r["justes"]}</td><td>{r["faux"]}</td><td>{r["inexistants"]}</td>'
                  f'<td>{r["sans"]}</td><td>{d(r["cout"], 3)}</td><td>{n(r["tokens"])}</td></tr>\n')
rangs_rech = ''.join(f'<tr><th scope="row">{r["modele"]}</th><td>{r["reponses_avec_consultation"]}</td><td>{r["consultations"]}</td><td>{d(r["consultations_moyennes"], 2)}</td>'
                     f'<td>{r["commandes_avec_texte"]}</td><td>{r["limites_atteintes"]}</td><td>{d(r["code_vu_pct"])}{NB}%</td></tr>\n' for r in RECHERCHE)
ANNEXES = f'''<section class="bmt-figure" id="annexes" aria-labelledby="titre-annexes">
<h3 id="titre-annexes">Valeurs détaillées</h3>
<details class="bmt-more" id="valeurs">
<summary>Tableau des valeurs, par modèle et par condition</summary>
<div class="bmt-table-wrap"><table id="tableau"><thead><tr><th scope="col">Modèle</th><th scope="col">Condition</th><th scope="col">Codes exacts</th><th scope="col">Codes faux</th><th scope="col">dont codes inexistants</th><th scope="col">Sans code</th><th scope="col">Coût ($)</th><th scope="col">Jetons de sortie (médiane)</th></tr></thead>
<tbody>
{rangs}</tbody></table></div>
</details>
<details class="bmt-more" id="detail-recherche">
<summary>Recherche autonome, par modèle</summary>
<p>{t("Réponses précédées d’au moins une consultation, consultations exécutées, commandes suivies d’un texte inventé par le modèle, limites de quatre consultations atteintes, et part des codes rendus qui figuraient dans les résultats consultés.")}</p>
<div class="bmt-table-wrap"><table><thead><tr><th scope="col">Modèle</th><th scope="col">Réponses avec consultation</th><th scope="col">Consultations</th><th scope="col">Consultations par réponse</th><th scope="col">Commandes suivies de texte</th><th scope="col">Limites atteintes</th><th scope="col">Code rendu présent dans les résultats</th></tr></thead>
<tbody>
{rangs_rech}</tbody></table></div>
</details>
</section>
'''

RESUME = (f'<header class="bmt-summary"><h2 id="titre-resultats">Résultats</h2>\n'
    f'<p>Trois modèles, 150 diagnostics en deux formulations et trois conditions, soit {n(N_APPELS)} réponses. Analyse du <time datetime="{DATE}">14 décembre 2026</time>.</p>\n'
    '<dl class="bmt-highlights cim11-cles">\n'
    + ''.join(f'<div><dt>{NOM[b]}</dt><dd><strong>{pct[b]}</strong> <small>{TOT[b]["justes"]} codes exacts sur {TOT[b]["n"]}</small></dd></div>\n' for b in BRAS)
    + '</dl></header>\n')

MAIN = f'''<main id="contenu">
    <header class="bench-masthead" id="presentation">
      <p class="bench-edition"><a href="{URL}/benchmark/">Benchmark</a> · Étude pilote</p>
      <h1>{TITRE}</h1>
      <p class="bench-authors">Dr Charles Broutin</p>
    </header>
    <div class="bench-editorial">
      <div class="bench-opening">
        {OUVERTURE}
        <div class="bench-intro-links">
          <a class="bench-result-link" href="#resultats">Voir les résultats <span aria-hidden="true">↓</span></a>
          <a href="#citation">Données et citation</a>
          <a href="{URL}/benchmark/">Tous les benchmarks</a>
        </div>
      </div>
      <details class="bench-chapter" id="methode">
        <summary><h2 id="methode-titre">La méthode</h2></summary>
        <div class="bench-prose">
          {METHODE}
        </div>
      </details>
      <details class="bench-chapter" id="citation">
        <summary><h2>Données et citation</h2></summary>
        <div class="bench-prose">
          {CITATION}
        </div>
      </details>
    </div>
<section id="resultats" class="bmt-results" aria-labelledby="titre-resultats">
{RESUME}{DASH_HTML}{ANNEXES}</section>
</main>'''


# ---------------------------------------------------------------- assemblage
DESC = 'Trois modèles d’IA cherchent le code CIM-11 de 150 diagnostics : de mémoire, en choisissant entre deux rubriques, ou en consultant la classification. Scores, erreurs et coûts.'
debut = ANCIEN.index('<main'); fin_main = ANCIEN.index('</main>') + len('</main>')
tete, corps_debut, fin = ANCIEN[:ANCIEN.index('<body')], ANCIEN[ANCIEN.index('<body'):debut], ANCIEN[fin_main:]

tete = tete.replace(URL + '/benchmark/droit-lean/', URL + CHEMIN)
tete = re.sub(r'\s*<link rel="alternate" hreflang="en"[^>]*>', '', tete)
tete = re.sub(r'<title>.*?</title>', f'<title>{esc(TITRE_COURT)}</title>', tete, flags=re.S)
for motif in [r'(<meta name="description" content=")[^"]*', r'(<meta property="og:description" content=")[^"]*', r'(<meta name="twitter:description" content=")[^"]*']:
    tete = re.sub(motif, lambda m: m.group(1) + esc(DESC), tete)
for motif in [r'(<meta property="og:title" content=")[^"]*', r'(<meta name="twitter:title" content=")[^"]*']:
    tete = re.sub(motif, lambda m: m.group(1) + esc(TITRE_COURT), tete)
tete = re.sub(r'(<link rel="stylesheet" href="/benchmark/resultats\.css[^"]*">)(?:\s*<link rel="stylesheet" href="/benchmark/(?:droit-lean|codage-cim11)/[^"]*">)*',
              r'\1\n  <link rel="stylesheet" href="/benchmark/codage-cim11/cim11.css?v=1">', tete, count=1)
tete = re.sub(r'(?:\s*<script defer src="/benchmark/(?:droit-lean|codage-cim11)/[^"]*"></script>)+',
              '\n  <script defer src="/benchmark/droit-lean/d3.min.js?v=7.9.0"></script>\n  <script defer src="/benchmark/codage-cim11/cim11.js?v=1"></script>', tete, count=1)

LD = {"@context": "https://schema.org", "@type": "WebPage", "@id": f"{URL}{CHEMIN}#webpage", "url": f"{URL}{CHEMIN}",
      "name": TITRE_COURT, "inLanguage": "fr-FR", "datePublished": DATE, "dateModified": DATE, "isPartOf": {"@id": f"{URL}/#website"},
      "mainEntity": {"@type": "Dataset", "@id": f"{URL}{CHEMIN}#dataset", "name": "Codage CIM-11, étude pilote – Trois modèles d’IA en codage libre, en choix guidé ou avec recherche dans la classification",
          "alternateName": "Codage CIM-11",
          "description": "150 diagnostics, présentés seuls puis dans une note clinique, codés en CIM-11 MMS par trois modèles d’IA dans trois conditions : de mémoire, en choisissant entre deux rubriques, ou en consultant la classification. Le fichier donne les codes exacts, les erreurs et le coût des appels par modèle et par condition. Les diagnostics et leur corrigé ne sont pas publiés.",
          "creator": [{"@type": "Person", "name": "Charles Broutin", "@id": f"{URL}/a-propos/#person"}],
          "publisher": {"@type": "Organization", "@id": f"{URL}/#organization", "name": "IA & Santé au Travail"},
          "inLanguage": "fr-FR", "url": f"{URL}{CHEMIN}", "isAccessibleForFree": True,
          "distribution": [{"@type": "DataDownload", "name": "Résultats par modèle et par condition", "contentUrl": f"{URL}{CHEMIN}codage-cim11-modeles.csv", "encodingFormat": "text/csv", "inLanguage": "fr"}],
          "measurementTechnique": "Chaque réponse est comparée au code attendu, au caractère près, présentation tolérée. Tout le reste compte faux, absence de code comprise.",
          "variableMeasured": ["Codes exacts (nombre et %)", "Codes faux, codes inexistants et réponses sans code (nombre)", "Coût des appels (USD)"]},
      "description": DESC}
tete = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False, separators=(',', ':')) + '</script>', tete, count=1, flags=re.S)
assert tete.count('cim11.js') == 1 and tete.count('cim11.css') == 1 and 'campagne-2' not in tete and 'droit.css' not in tete
assert 'hreflang="en"' not in tete and 'droit-lean/"' not in tete

NAV = ('<nav class="page-nav" aria-label="Sommaire de la page"><div class="page-nav-inner"><span class="page-nav-label">Sur cette page</span><div class="page-nav-links">'
       '<a href="#methode">Méthode</a><a href="#composition">Composition des scores</a><a href="#budget">Tokens</a><a href="#prix">Prix</a>'
       '<a href="#methodes">Les trois méthodes</a><a href="#comparaison">La recherche face aux autres</a><a href="#detail">Par modèle</a><a href="#tableau">Tableau des valeurs</a>'
       '</div><span class="page-progress" aria-hidden="true"><i></i></span></div></nav>')
corps_debut = re.sub(r'<nav class="page-nav".*?</nav>', NAV, corps_debut, count=1, flags=re.S)
corps_debut = re.sub(r'<body class="[^"]*">', '<body class="page-headings benchmark-page cim11-page">', corps_debut, count=1)
page = tete + corps_debut + MAIN.replace(f'href="{URL}/', 'href="/') + fin

DOSSIER.mkdir(parents=True, exist_ok=True)
(DOSSIER / 'index.html').write_text(page, encoding='utf-8')
(DOSSIER / 'cim11.js').write_text(JS, encoding='utf-8')
(DOSSIER / 'cim11.css').write_text(CSS, encoding='utf-8')
tampon = io.StringIO()
w = csv.writer(tampon, lineterminator='\n')
w.writerow(['modele', 'condition', 'limite_sortie_jetons', 'effort', 'reponses', 'codes_exacts', 'codes_faux', 'dont_codes_inexistants', 'sans_code', 'cout_usd', 'jetons_sortie_medians'])
for m in MODELES:
    for b in BRAS:
        r = PM[(m, b)]
        w.writerow([m, NOM[b], REGLAGES[m]['limite_sortie'], REGLAGES[m]['effort'], r['n'], r['justes'], r['faux'], r['inexistants'], r['sans'], round(r['cout'], 4), r['tokens']])
(DOSSIER / 'codage-cim11-modeles.csv').write_text(tampon.getvalue(), encoding='utf-8')
print('page', len(page), 'octets ; script', len(JS), 'octets')
