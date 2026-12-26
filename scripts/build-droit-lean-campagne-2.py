"""Écrit la page française de l’étude Droit & santé au travail, deuxième campagne : /benchmark/droit-lean/.

Cinq modèles, 72 cas, quatre conditions (modèle seul, contexte seul, contexte + Lean, contexte + Légifrance),
passations des 12 et 13 décembre 2026. Les graphiques et les tableaux de résultats sont ceux du tableau de
bord d’analyse : leur HTML et leur code sont repris tels quels de
content/benchmark/droit-lean-campagne-2/tableau-de-bord.txt, et le code de dessin tourne sur les données
agrégées des appels (appels.json : modèle, condition, statut, jetons de sortie, limite, coût ; ni cas ni corrigé).

Entrées  : content/benchmark/droit-lean-campagne-2/ (chiffres.json, appels.json, lean_par_methode.json,
           lean_contexte.json, legifrance.json, tableau-de-bord.txt).
Sorties  : benchmark/droit-lean/index.html, campagne-2.js, campagne-2.css, droit-lean-campagne-2-modeles.csv.
           Le script garde l’en-tête, la navigation et le pied de la page existante ; d3.min.js (v7.9.0,
           licence ISC dans d3.LICENSE.txt) est hébergé à côté.

Le script scripts/build-droit-lean.py produit le détail de la première campagne en anglais.
Relancer build-benchmarks.py ensuite pour rétablir les tableaux des deux campagnes, les citations
et les métadonnées communes dans les deux langues.

Depuis la racine du dépôt, puis la chaîne du README (render-static-navigation, enforce-indexing-scope,
build-search-index, validate-site) :

    python3 scripts/build-droit-lean-campagne-2.py
    python3 -B scripts/build-benchmarks.py
"""
import csv, html, io, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENTREES = ROOT / 'content/benchmark/droit-lean-campagne-2'
DOSSIER = ROOT / 'benchmark/droit-lean'
D = json.loads((ENTREES / 'chiffres.json').read_text(encoding='utf-8'))
ANCIEN = (DOSSIER / 'index.html').read_text(encoding='utf-8')
URL = 'https://www.iasantetravail.com'
DATE = '2026-12-13'

NB = '&nbsp;'
def t(s):
    """Typographie française : espaces insécables avant : ; ? ! et %."""
    return re.sub(r' ([:;?!%])', NB + r'\1', s)
def n(v):
    s = f'{v:,}'.replace(',', NB)
    return s
def d(v, k=1):
    return f'{v:.{k}f}'.replace('.', ',')
def pts(v, k=1):
    return ('+' if v > 0 else '−' if v < 0 else '') + d(abs(v), k)
def usd(v, k=3):
    return d(v, k) + NB + '$'
esc = html.escape

BRAS = D['bras']                                  # Modèle seul, Contexte seul, Légifrance, Lean
NOM = {'Modèle seul': 'Modèle seul', 'Contexte seul': 'Contexte seul', 'Légifrance': 'Contexte + Légifrance', 'Lean': 'Contexte + Lean'}
CLS = {'Modèle seul': 'dl-modele', 'Contexte seul': 'dl-contexte', 'Légifrance': 'dl-legi', 'Lean': 'dl-lean'}
ORDRE = ['Modèle seul', 'Contexte seul', 'Lean', 'Légifrance']
MODELES = D['modeles']
INFO = {'GPT-6.1 Sol': ('GPT-6.1 Sol', 'OpenAI'), 'Amazon Ergo': ('Amazon Ergo', 'Amazon'),
        'DeepSeek V4.1 Flash 1017': ('DeepSeek V4.1 Flash 1017', 'DeepSeek'), 'Qwen4-35B-A3B': ('Qwen4-35B-A3B', 'Alibaba'),
        'Mistral: Mistral Small 4': ('Mistral Small 4', 'Mistral AI')}
PM = {(r['modele'], r['bras']): r for r in D['par_modele']}
TOT = D['totaux']
E = {(e['x'], e['y'], e.get('groupe')): e for e in D['ecarts']}
LIM = {r['modele']: r['limite_sortie'] for r in D['reglages']}
EFF = {r['modele']: r['effort'] for r in D['reglages']}
N_APPELS = D['n_appels']
ZEROS = sum(TOT[b]['n'] - TOT[b]['justes'] for b in BRAS)
VIDES = sum(TOT[b]['vides'] for b in BRAS)
LEGI = D['legifrance']
RELANCES = sum(r['dont_sans_reponse_apres_recherche'] for r in LEGI)
ITEMS_RECH = (min(r['items_avec_recherche'] for r in LEGI), max(r['items_avec_recherche'] for r in LEGI))
CT = {r['x']: r for r in D['courbe_tokens']}
CP = D['courbe_prix']
REP_PRIX = next(r for r in CP if abs(r['x'] - 0.01) < 1e-12)

# contrôles : les chiffres cités dans les textes sont ceux des données
assert [TOT[b]['justes'] for b in BRAS] == [173, 294, 316, 317]
assert E[('Lean', 'Contexte seul', None)]['gains'] == 34 and E[('Lean', 'Contexte seul', None)]['pertes'] == 11
assert CT[1600]['Lean'] == 294 == TOT['Contexte seul']['justes'] and CT[5000]['Légifrance'] == 298
assert (ZEROS, VIDES, RELANCES, ITEMS_RECH) == (340, 202, 23, (3, 31)), (ZEROS, VIDES, RELANCES, ITEMS_RECH)
assert (REP_PRIX['Lean'], REP_PRIX['Contexte seul'], REP_PRIX['Légifrance'], REP_PRIX['Modèle seul']) == (316, 293, 224, 173)
assert sum(PM[(m, b)]['format'] for m in MODELES for b in BRAS) == 8 == sum(PM[('Qwen4-35B-A3B', b)]['format'] for b in BRAS)
assert D['tokens_max'] == 9307

# ---------------------------------------------------------------- textes
TITRE = 'Quel est le meilleur moyen d’améliorer la performance des modèles en réglementation de prévention et santé au travail&nbsp;?'
TITRE_COURT = 'Améliorer les modèles d’IA en réglementation de santé au travail'
pct = {b: d(TOT[b]['pct']) + NB + '%' for b in BRAS}

OUVERTURE = f'''<p>{t(f"Cinq modèles d’IA ont répondu à 72 cas juridiques dans quatre conditions : seuls, avec les articles de loi pertinents fournis en contexte, avec ce même contexte et sa formalisation en Lean, ou avec ce contexte et une recherche sur Légifrance. Seuls, ils rendent la bonne lettre dans {pct['Modèle seul']} des cas. Avec le contexte, {pct['Contexte seul']}. Avec le contexte et Lean, {pct['Lean']}. Avec le contexte et Légifrance, {pct['Légifrance']}.")}</p>
        <p>{t(f"Le contexte apporte l’essentiel du gain. Lean et Légifrance ajoutent ensuite chacun environ six points, pour des coûts très différents : {usd(TOT['Lean']['cout'], 2)} d’appels avec Lean, {usd(TOT['Légifrance']['cout'], 2)} avec Légifrance. GPT-6.1 Sol réussit les 72 cas dès qu’il dispose du contexte ; aucun autre modèle n’atteint ce niveau.")}</p>'''

METHODE = f'''<p><strong>Soixante-douze cas, en 36 paires.</strong> {t("Ce sont les cas de la première campagne : six domaines du droit de la santé au travail, douze cas chacun. Dans une paire, un fait change d’une variante à l’autre, et le corrigé attend une décision différente dans 30 paires sur 36.")}</p>
          <details class="bench-topics">
            <summary>Les six domaines</summary>
            <ul>
              <li>Examen de reprise</li>
              <li>Maladies sur tableau</li>
              <li>Maladies hors tableau</li>
              <li>Salaire après inaptitude</li>
              <li>Réponse aux préconisations</li>
              <li>Secret médical et contestation</li>
            </ul>
          </details>
          <p><strong>Quatre conditions.</strong></p>
          <ul>
            <li>{t("Modèle seul : le modèle répond sans aide.")}</li>
            <li>{t("Contexte seul : il reçoit les articles du code du travail, du code de la sécurité sociale et du code de la santé publique qui touchent à la santé au travail, vectorisés et fournis en contexte.")}</li>
            <li>{t("Contexte + Lean : il reçoit le même contexte et la formalisation de ces articles en Lean, un langage de preuve où les règles prennent la forme de définitions vérifiables par la machine. Ce bloc, d’environ 1 600 jetons, est le même pour tous les cas. Le code n’est pas exécuté.").replace('1 600', '1' + NB + '600')}</li>
            <li>{t("Contexte + Légifrance : il reçoit le même contexte et peut lancer une recherche web sur Légifrance, sans y être obligé. Le protocole prévoyait deux recherches au plus.")}</li>
          </ul>
          <p><strong>Cinq modèles, une passation chacun.</strong> {t(f"GPT-6.1 Sol, Amazon Ergo, DeepSeek V4.1 Flash 1017, Qwen4-35B-A3B et Mistral Small 4 traitent les 72 cas dans les quatre conditions, soit {n(N_APPELS)} réponses. GPT-6.1 Sol et Mistral Small 4 disposent de {n(2048)} jetons de sortie. Amazon Ergo, DeepSeek et Qwen, souvent coupés à cette limite lors d’un premier essai, ont été repassés avec {n(5000)} jetons.")}</p>
          <p><strong>Un critère strict.</strong> {t("La réponse doit se limiter à une lettre, A, B, C ou D. Tout le reste vaut zéro : lettre fausse, réponse hors format, sortie vide. Accepter la lettre écrite en gras ajouterait 8 bonnes réponses, toutes de Qwen4-35B-A3B.")}</p>
          <p><strong>Des intervalles par rééchantillonnage.</strong> {t("Les intervalles à 95 % viennent de 20 000 rééchantillonnages des 72 cas. Chaque tirage garde ensemble les cinq modèles et les quatre conditions. L’export des passations ne donne pas les paires : le tirage se fait cas par cas.").replace('20 000', '20' + NB + '000')}</p>'''

CITATION = f'''<p>Broutin C. <cite>{TITRE}</cite> Étude pilote, deuxième campagne. IA &amp; Santé au Travail, 2026.</p>
          <p>{t("Analyse du 13 décembre 2026, calculée sur le second export des passations. Le corrigé est celui de la console d’évaluation.")}</p>
          <p>{t("Le fichier donne, pour chaque modèle et chaque condition, les bonnes réponses au format strict, les lettres fausses, les réponses hors format, les sorties vides et le coût des appels. Les cas et leur corrigé ne sont pas publiés.")}</p>
          <div class="bench-intro-links">
            <a href="/benchmark/droit-lean/droit-lean-campagne-2-modeles.csv" type="text/csv" download>Résultats par modèle et par condition (CSV)</a>
            <a href="/benchmark/droit-lean/droit-lean-pilote-modeles.csv" type="text/csv" download>Première campagne : résultats par modèle (CSV)</a>
            <a href="/benchmark/droit-lean/droit-lean-pilote-domaines.csv" type="text/csv" download>Première campagne : résultats par domaine (CSV)</a>
          </div>'''


# ---------------------------------------------------------------- graphiques et tableaux repris tels quels du tableau de bord
TDB = (ENTREES / 'tableau-de-bord.txt').read_text(encoding='utf-8')
def bloc_tdb(debut, fin):
    s = TDB[TDB.index(debut):TDB.index(fin)]
    s = s.replace(' dash-skeleton', '').replace(' data-embeddable', '')
    s = re.sub(r'<h2 class="pd-h2"( id="[^"]+">)(.*?)</h2>', r'<h3\1\2</h3>', s)
    return s
DASH_HTML = ('<div class="pd-zone">\n' + bloc_tdb('<section id="composition">', '<section id="portee">') + '</div>\n')
for i in ['composition', 'budget', 'prix', 'methodes', 'comparaison', 'lean']:
    assert f'<section id="{i}">' in DASH_HTML, i
assert 'pd-h2' not in DASH_HTML and 'portee' not in DASH_HTML

CSS = '''/* Écrit par scripts/build-droit-lean-campagne-2.py : ne pas modifier à la main. */
.bmt-highlights.dl-quatre-cles { grid-template-columns: repeat(auto-fit, minmax(min(100%, 190px), 1fr)); }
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
.pd-zone .pd-tip { position: absolute; z-index: 2; pointer-events: none; max-width: 240px; background: #FFFFFF; color: var(--pd-ink); border: 1px solid var(--pd-line); border-radius: 6px; padding: 8px 10px; font-size: .82em; line-height: 1.45; box-shadow: 0 2px 8px rgba(30, 41, 37, .14); font-variant-numeric: tabular-nums; }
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

A = json.loads((ENTREES / 'appels.json').read_text(encoding='utf-8'))
LISTES = {c: sorted({r[A['champs'].index(c)] for r in A['lignes']}) for c in ['modele', 'bras', 'statut']}
APPELS_JSON = json.dumps({'champs': A['champs'], 'listes': LISTES,
                          'lignes': [[LISTES[c].index(v) if c in LISTES else v for c, v in zip(A['champs'], r)] for r in A['lignes']]},
                         ensure_ascii=False, separators=(',', ':'))
assert len(A['lignes']) == N_APPELS
DONNEES_TDB = {k: json.loads((ENTREES / f'{k}.json').read_text(encoding='utf-8')) for k in ['lean_par_methode', 'lean_contexte', 'legifrance']}
CODE_TDB = TDB[TDB.index('<script>') + len('<script>'):TDB.rindex('</script>')]
assert "dash.draw('graphique-scores'" in CODE_TDB and "dash.draw('graphique-prix'" in CODE_TDB
JS = ('/* Graphiques et tableaux de la deuxième campagne Droit & santé au travail.\n'
      '   Écrit par scripts/build-droit-lean-campagne-2.py : ne pas modifier à la main. Nécessite d3 (d3.min.js, chargé avant). */\n'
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


# Tableau des valeurs
rangs = ''
for m in MODELES:
    for b in ORDRE:
        r = PM[(m, b)]
        rangs += (f'<tr><th scope="row">{INFO[m][0]}</th><td>{NOM[b]}</td><td>{r["justes"]}</td><td>{r["fausses"]}</td><td>{r["format"]}</td>'
                  f'<td>{r["vides"]}</td><td>{d(r["cout"], 3)}</td><td>{n(r["tokens_medians"])}</td></tr>\n')
rangs_legi = ''.join(f'<tr><th scope="row">{INFO[r["modele"]][0]}</th><td>{r["items_avec_recherche"]}</td><td>{r["recherches"]}</td><td>{r["appels_relances"]}</td>'
                     f'<td>{r["tentatives_echouees"]}</td><td>{esc(r["fournisseurs"])}</td><td>{esc(r["fournisseurs_autres_bras"])}</td></tr>\n' for r in LEGI)
ANNEXES = f'''<section class="bmt-figure" id="annexes" aria-labelledby="titre-annexes">
<h3 id="titre-annexes">Valeurs détaillées</h3>
<details class="bmt-more" id="valeurs">
<summary>Tableau des valeurs, par modèle et par condition</summary>
<div class="bmt-table-wrap"><table id="tableau"><thead><tr><th scope="col">Modèle</th><th scope="col">Condition</th><th scope="col">Bonnes</th><th scope="col">Fausses</th><th scope="col">Hors format</th><th scope="col">Vides</th><th scope="col">Coût ($)</th><th scope="col">Jetons de sortie (médiane)</th></tr></thead>
<tbody>
{rangs}</tbody></table></div>
</details>
<details class="bmt-more" id="detail-recherche">
<summary>Recherche Légifrance, par modèle</summary>
<p>{t("Cas où la recherche a été lancée, recherches exécutées, appels relancés et fournisseurs, pour le mode contexte + Légifrance.")}</p>
<div class="bmt-table-wrap"><table><thead><tr><th scope="col">Modèle</th><th scope="col">Cas avec recherche</th><th scope="col">Recherches</th><th scope="col">Appels relancés</th><th scope="col">Tentatives échouées</th><th scope="col">Fournisseurs du mode</th><th scope="col">Fournisseurs des autres modes</th></tr></thead>
<tbody>
{rangs_legi}</tbody></table></div>
</details>
</section>
'''

RESUME = (f'<header class="bmt-summary"><h2 id="titre-resultats">Résultats de la deuxième campagne</h2>\n'
    f'<p>Cinq modèles, 72 cas et quatre conditions, soit {n(N_APPELS)} réponses. Analyse du <time datetime="2026-12-13">13 décembre 2026</time>.</p>\n'
    '<dl class="bmt-highlights dl-quatre-cles">\n'
    + ''.join(f'<div><dt>{NOM[b]}</dt><dd><strong>{pct[b]}</strong> <small>{TOT[b]["justes"]} bonnes réponses sur 360</small></dd></div>\n' for b in ORDRE)
    + '</dl></header>\n')

MAIN = f'''<main id="contenu">
    <header class="bench-masthead" id="presentation">
      <p class="bench-edition"><a href="{URL}/benchmark/">Benchmark</a> · Étude pilote, deuxième campagne</p>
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
DESC = 'Cinq modèles d’IA face à 72 cas de droit de la santé au travail : seuls, avec les articles en contexte, avec leur formalisation en Lean ou avec Légifrance. Scores et coûts.'
TITRE_TXT = html.unescape(re.sub(r'<[^>]+>', '', TITRE))
debut = ANCIEN.index('<main'); fin_main = ANCIEN.index('</main>') + len('</main>')
tete, corps_debut, fin = ANCIEN[:ANCIEN.index('<body')], ANCIEN[ANCIEN.index('<body'):debut], ANCIEN[fin_main:]

tete = re.sub(r'<title>.*?</title>', f'<title>{esc(TITRE_COURT)}</title>', tete, flags=re.S)
for motif in [r'(<meta name="description" content=")[^"]*', r'(<meta property="og:description" content=")[^"]*', r'(<meta name="twitter:description" content=")[^"]*']:
    tete = re.sub(motif, lambda m: m.group(1) + esc(DESC), tete)
for motif in [r'(<meta property="og:title" content=")[^"]*', r'(<meta name="twitter:title" content=")[^"]*']:
    tete = re.sub(motif, lambda m: m.group(1) + esc(TITRE_COURT), tete)
tete = re.sub(r'\s*<script defer src="/assets/js/chart-png\.js[^"]*"></script>', '', tete)
tete = re.sub(r'<script defer src="/benchmark/droit-lean/(droit|d3\.min|campagne-2)\.js[^"]*"></script>',
              '<script defer src="/benchmark/droit-lean/d3.min.js?v=7.9.0"></script>\n  <script defer src="/benchmark/droit-lean/campagne-2.js?v=1"></script>', tete, count=1)
tete = re.sub(r'\s*<script defer src="/benchmark/droit-lean/campagne-2\.js\?v=1"></script>(?=[\s\S]*campagne-2\.js)', '', tete)
tete = re.sub(r'<link rel="stylesheet" href="/benchmark/droit-lean/(droit|campagne-2)\.css[^"]*">', '<link rel="stylesheet" href="/benchmark/droit-lean/droit.css?v=1">\n  <link rel="stylesheet" href="/benchmark/droit-lean/campagne-2.css?v=1">', tete, count=1)
tete = re.sub(r'\s*<link rel="stylesheet" href="/benchmark/droit-lean/campagne-2\.css\?v=1">(?=[\s\S]*campagne-2\.css)', '', tete)
assert tete.count('campagne-2.js') == 1 and tete.count('campagne-2.css') == 1 and 'droit.js' not in tete

LD = {"@context": "https://schema.org", "@type": "WebPage", "@id": f"{URL}/benchmark/droit-lean/#webpage", "url": f"{URL}/benchmark/droit-lean/",
      "name": TITRE_COURT, "inLanguage": "fr-FR", "datePublished": "2026-12-12", "dateModified": DATE, "isPartOf": {"@id": f"{URL}/#website"},
      "mainEntity": {"@type": "Dataset", "@id": f"{URL}/benchmark/droit-lean/#dataset", "name": "Droit & santé au travail, étude pilote, deuxième campagne – Cinq modèles d’IA seuls, avec le contexte, avec Lean ou avec Légifrance",
          "alternateName": "Droit & santé au travail",
          "description": "72 cas de droit de la santé au travail soumis à cinq modèles d’IA dans quatre conditions : modèle seul, articles fournis en contexte, contexte et formalisation Lean, contexte et recherche sur Légifrance. Le fichier donne les bonnes réponses, les erreurs et le coût des appels par modèle et par condition. Les cas et leur corrigé ne sont pas publiés.",
          "creator": [{"@type": "Person", "name": "Charles Broutin", "@id": f"{URL}/a-propos/#person"}],
          "publisher": {"@type": "Organization", "@id": f"{URL}/#organization", "name": "IA & Santé au Travail"},
          "inLanguage": "fr-FR", "url": f"{URL}/benchmark/droit-lean/", "isAccessibleForFree": True,
          "distribution": [{"@type": "DataDownload", "name": "Résultats par modèle et par condition", "contentUrl": f"{URL}/benchmark/droit-lean/droit-lean-campagne-2-modeles.csv", "encodingFormat": "text/csv", "inLanguage": "fr"},
                           {"@type": "DataDownload", "name": "Première campagne : résultats par modèle et par condition", "contentUrl": f"{URL}/benchmark/droit-lean/droit-lean-pilote-modeles.csv", "encodingFormat": "text/csv", "inLanguage": "en"},
                           {"@type": "DataDownload", "name": "Première campagne : résultats par domaine et par condition", "contentUrl": f"{URL}/benchmark/droit-lean/droit-lean-pilote-domaines.csv", "encodingFormat": "text/csv", "inLanguage": "en"}],
          "measurementTechnique": "Chaque réponse est comparée au corrigé au format strict : une lettre seule, A, B, C ou D. Tout le reste compte faux, absence de réponse comprise.",
          "variableMeasured": ["Bonnes réponses au format strict (nombre et %)", "Réponses fausses et absences de réponse (nombre)", "Coût des appels (USD)"]},
      "description": DESC}
tete = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False, separators=(',', ':')) + '</script>', tete, count=1, flags=re.S)

NAV = ('<nav class="page-nav" aria-label="Sommaire de la page"><div class="page-nav-inner"><span class="page-nav-label">Sur cette page</span><div class="page-nav-links">'
       '<a href="#methode">Méthode</a><a href="#composition">Composition des scores</a><a href="#budget">Tokens</a><a href="#prix">Prix</a>'
       '<a href="#methodes">Les quatre méthodes</a><a href="#comparaison">Lean face aux autres</a><a href="#lean">Par modèle</a><a href="#tableau">Tableau des valeurs</a>'
       '</div><span class="page-progress" aria-hidden="true"><i></i></span></div></nav>')
corps_debut = re.sub(r'<nav class="page-nav".*?</nav>', NAV, corps_debut, count=1, flags=re.S)
page = tete + corps_debut + MAIN.replace(f'href="{URL}/', 'href="/') + fin

(DOSSIER / 'index.html').write_text(page, encoding='utf-8')
(DOSSIER / 'campagne-2.js').write_text(JS, encoding='utf-8')
(DOSSIER / 'campagne-2.css').write_text(CSS, encoding='utf-8')
tampon = io.StringIO()
w = csv.writer(tampon, lineterminator='\n')
w.writerow(['modele', 'condition', 'limite_sortie_jetons', 'effort', 'bonnes_reponses', 'lettres_fausses', 'hors_format', 'sorties_vides', 'cout_usd', 'dont_tentatives_echouees_usd', 'jetons_sortie_medians'])
for m in MODELES:
    for b in ORDRE:
        r = PM[(m, b)]
        w.writerow([INFO[m][0], NOM[b], LIM[m], EFF[m], r['justes'], r['fausses'], r['format'], r['vides'], r['cout'], r['cout_tentatives'], r['tokens_medians']])
(DOSSIER / 'droit-lean-campagne-2-modeles.csv').write_text(tampon.getvalue(), encoding='utf-8')
print('page', len(page), 'octets ; script', len(JS), 'octets')
