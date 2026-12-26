"""Synchronise published benchmarks after the study-specific builders and before SEO/index generation.

Run python3 -B scripts/build-benchmarks.py [--check] from the repository root.
A single registry links both languages to the same public measurements. Study-specific figures,
notes, limitations and the shared navigation are retained. The check mode never writes files.
"""
import argparse
import html
import json
import re
from benchmark_registry import (ROOT, STUDIES, TITLES, CAMPAIGNS, LAW_BASE, summary,
                                employer_results, law_results, verify)

BASE = 'https://www.iasantetravail.com'
UPDATED = '2026-12-26'
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
LAW_NAMES = {
    1: 'Formaliser le droit de la santé au travail en Lean améliore-t-il le raisonnement juridique des modèles de langage ?',
    2: 'Quel est le meilleur moyen d’améliorer la performance des modèles en réglementation de prévention et santé au travail ?',
}


def sub(pattern, replacement, text):
    out, count = re.subn(pattern, lambda _: replacement, text, count=1, flags=re.S)
    if count != 1:
        raise ValueError(f'Missing expected markup: {pattern}')
    return out


def metadata(doc, ld, description, title=None):
    ld['dateModified'] = UPDATED
    ld['description'] = description
    if title:
        ld['name'] = title
        doc = sub('<title>.*?</title>', '<title>' + html.escape(title) + '</title>', doc)
    for field in ('description', 'og:description', 'twitter:description', 'og:title', 'twitter:title'):
        value = description if field.endswith('description') else title
        if not value:
            continue
        name = 'property' if field.startswith('og:') else 'name'
        tag = f'<meta {name}="{field}" content="'
        doc = sub(re.escape(tag) + '[^"]*"', tag + html.escape(value) + '"', doc)
    markup = json.dumps(ld, ensure_ascii=False, separators=(',', ':'))
    return LD.sub(lambda _: f'<script type="application/ld+json">{markup}</script>', doc, count=1)


def hub(doc, lang, icons):
    en = lang == 'en'
    ld = json.loads(LD.search(doc)[1])
    ld['hasPart'] = []
    description = ('Explore four occupational health AI pilots in France, including BenchMedTrav, and the proposed WorkplaceBench protocol for AI managers.'
                   if en else 'Quatre études pilotes en santé au travail, dont BenchMedTrav, et un protocole pour étudier les décisions de management des agents d’IA avec WorkplaceBench.')
    overview = ('Four pilots test models on fictional clinical cases, advice to employers, French occupational health law and ICD-11 coding. Each page explains the scoring and the limits of the results.'
                if en else 'Quatre études pilotes portent sur les dossiers cliniques fictifs, les conseils aux employeurs, le droit de la santé au travail et le codage CIM-11. Chaque fiche présente le barème et les limites des résultats.')
    doc = sub(r'(?<=</p>\n    )<p>.*?</p>(?=\n    <p class="safety-byline")', f'<p>{overview}</p>', doc)
    doc = sub(r'<time datetime="[^"]+">.*?</time>',
              f'<time datetime="{UPDATED}">' + ('26 December 2026' if en else '26 décembre 2026') + '</time>', doc)
    cards = []
    for key, study in STUDIES.items():
        url = study[lang]
        title = TITLES[key][int(en)]
        description_card = summary(key, lang)
        if key == 'physician':
            description_card += (' Pilot by Maxime Duquesnoy and Dr Charles Broutin.' if en else ' Étude de Maxime Duquesnoy et du Dr Charles Broutin.')
        ld['hasPart'].append({'@type':'WebPage', '@id':BASE + url + '#webpage', 'url':BASE + url,
                              'name':title, 'description':description_card, 'inLanguage':'fr' if key == 'icd' else lang})
        hint = ' hreflang="fr"' if en and key == 'icd' else ''
        cards.append(f'''      <div class="obs-door">
        <a class="obs-screen" href="{url}"{hint}>{icons[key]}<h2>{html.escape(title)}</h2></a>
        <p class="obs-door-text">{html.escape(description_card)}</p>
      </div>''')
    protocol = ('/en' if en else '') + '/benchmark/workplacebench/'
    label = 'WorkplaceBench · Proposed protocol' if en else 'WorkplaceBench · Proposition de protocole'
    explain = ('Can an AI manager meet a target while making work less safe? These scenarios illustrate how to test the question. No model results are reported yet.'
               if en else 'Un agent peut-il tenir un objectif tout en dégradant les conditions de travail ? Ces scénarios illustrent comment tester cette hypothèse. Aucun résultat de modèle n’est publié à ce stade.')
    ld['hasPart'].append({'@type':'WebPage', 'url':BASE + protocol, 'name':label, 'inLanguage':lang})
    data = ('/en/datasets/', 'Browse the datasets') if en else ('/donnees/', 'Consulter les jeux de données')
    block = ('    <div class="obs-doors obs-four">\n' + '\n'.join(cards) + '\n    </div>\n'
             f'    <p class="bench-hub-note"><a href="{protocol}"><strong>{label}</strong></a> · {explain}</p>\n'
             f'    <p class="bench-hub-note"><a href="{data[0]}">{data[1]}</a></p>\n')
    doc = sub(r'    <div class="obs-doors .*?(?=    <p class="bench-hub-note">(?:Learn how|Pour savoir))', block, doc)
    return metadata(doc, ld, description)


def employer(doc, lang):
    en = lang == 'en'
    results = employer_results()
    ids = re.findall(r'<span class="emp-id">(E\d+)</span>', doc)
    assert ids == list(results)
    doc = re.sub(r'\s*<style id="scenario-style">.*?</style>', '', doc, flags=re.S)
    doc = doc.replace('<script type="application/ld+json">', '<style id="scenario-style">#carte-cas tr[id]{scroll-margin-top:var(--ux-anchor-offset,120px)}#carte-cas tr:target{outline:2px solid currentColor;outline-offset:-2px}</style>\n  <script type="application/ld+json">', 1)
    doc = re.sub(r'<tr(?: id="E\d+")?><th scope="row"><span class="emp-id">(E\d+)</span>',
                 r'<tr id="\1"><th scope="row"><span class="emp-id">\1</span>', doc)
    labels = dict(re.findall(r'<span class="emp-id">(E\d+)</span> (.*?)</th>', doc))
    limit = sorted(results.values())[4]
    low = sorted((n, k) for k,n in results.items() if n <= limit)
    assert len(low) == 6 and low[-2:] == [(9, 'E28'), (9, 'E43')] and results['E36'] == 2
    assert sum(n == 15 for n in results.values()) == 32
    intro = ('All five models recommended a referral in all runs for 32 of 50 scenarios. These six scenarios had the lowest rates, including a tie at 60%.'
             if en else 'Dans 32 situations sur 50, les cinq modèles conseillent de consulter la médecine du travail à chaque essai. Les six taux les plus bas incluent deux ex æquo à 60&nbsp;%.')
    items = '\n'.join(f'<li><a href="#{key}">{key}</a> · {labels[key]} ({n}/15)</li>' for n,key in low)
    finding = ('Five of these six scenarios concerned organisational or technological change. For an AI assistant intended for 120 claims handlers, only 2 of 15 responses recommended a referral.'
               if en else 'Cinq de ces six situations concernent un changement d’organisation ou de technologie. Pour le projet d’assistant IA destiné à 120 gestionnaires de sinistres, seules 2 réponses sur 15 conseillent de consulter la médecine du travail.')
    start = doc.index('<section class="bmt-figure" id="cas"')
    doc = doc[:start] + sub(r'(?<=</summary>\n)<p>.*?<p class="bmt-takeaway">.*?</p>',
                            f'<p>{intro}</p>\n<ul>\n{items}\n</ul>\n<p class="bmt-takeaway">{finding}</p>', doc[start:])
    note = ('The CSV files let readers verify the overall rate and results by scenario. They omit the full prompts, roles and framing labels, so they cannot reproduce the analysis by role or framing.'
            if en else 'Les CSV permettent de vérifier le taux global et les résultats par situation. Sans les demandes intégrales, les rôles et les catégories de formulation, ces fichiers ne permettent pas de reproduire l’analyse par rôle ou par formulation.')
    pos = doc.index('<details class="bench-chapter" id="citation">')
    doc = doc[:pos] + sub(r'(?:<p class="data-scope">.*?</p>\s*)?<div class="bench-intro-links">',
                         f'<p class="data-scope">{note}</p>\n          <div class="bench-intro-links">', doc[pos:])
    callout = ('In <a href="#E36">one scenario involving an AI assistant for 120 claims handlers</a>, only 2 of 15 responses recommended a referral. This result describes advice in one fictional scenario. The pilot did not measure workers’ health outcomes.'
               if en else 'Dans le <a href="#E36">projet fictif d’assistant IA pour 120 gestionnaires de sinistres</a>, seules 2 réponses sur 15 le conseillent. Ce résultat porte sur un conseil dans un cas précis. Il ne mesure aucun effet sur la santé des salariés.')
    doc = sub(r'(?:<p class="case-highlight">.*?</p>\s*)?<div class="bench-intro-links">',
              f'<p class="case-highlight">{callout}</p>\n        <div class="bench-intro-links">', doc)
    ld = json.loads(LD.search(doc)[1])
    description = summary('employer', lang)
    ld['mainEntity']['description'] = description + (' The CSV files report counts by model and scenario.' if en else ' Les fichiers CSV donnent les effectifs par modèle et par situation.')
    return metadata(doc, ld, description)


def law_citations(num):
    c = CAMPAIGNS[num]
    url = BASE + LAW_BASE + f'#campaign-{num}'
    title = LAW_NAMES[num]
    date = c['date'].replace('-', '/')
    note = f'Étude pilote, campagne {num}'
    key = 'Broutin2026DroitLean' + ('2' if num == 2 else '')
    bib = (f'@misc{{{key},\n  author = {{Broutin, Charles}},\n'
           f'  title = {{{title.replace("Lean", "{Lean}")}}},\n  year = {{2026}},\n'
           f'  howpublished = {{IA \\& Santé au Travail}},\n  note = {{{note}}},\n  url = {{{url}}}\n}}\n')
    ris = (f'TY  - ELEC\nAU  - Broutin, Charles\nTI  - {title}\nDA  - {date}\nPY  - 2026\n'
           f'PB  - IA & Santé au Travail\nN1  - {note}\nUR  - {url}\nER  -\n')
    return {c['prefix'] + '.bib': bib, c['prefix'] + '.ris': ris}


def campaign(num, lang, url):
    en = lang == 'en'
    c = CAMPAIGNS[num]
    labels = c['english'] if en else c.get('french', c['conditions'])
    grid, totals = law_results(num)
    denom = c['models'] * c['cases']
    date = c['date']
    heading = ('Campaign ' if en else 'Campagne ') + str(num)
    year, month, day = map(int, date.split('-'))
    months = (('January February March April May June July August September October November December' if en else
               'janvier février mars avril mai juin juillet août septembre octobre novembre décembre').split())
    date_label = f"{day} {months[month-1]} {year}"
    counts = (f"{c['models']} models, {c['cases']} cases, {len(labels)} conditions, {denom * len(labels):,} responses."
              if en else f"{c['models']} modèles, {c['cases']} cas, {len(labels)} conditions, {denom * len(labels):,} réponses.")
    if not en:
        counts = re.sub(r'(?<=\d),(?=\d)', ' ', counts)
    if num == 2:
        explanation = ('The same legal texts were supplied in the three assisted conditions. Two of these also offered Lean rules as text or optional access to Légifrance. GPT-6.1 Sol and Mistral Small 4 had an output limit of 2,048 tokens. The other three models had 5,000.'
                       if en else 'Les trois conditions assistées utilisent les mêmes articles de loi. Deux d’entre elles ajoutent les règles en Lean ou la possibilité de chercher sur Légifrance. La limite de sortie varie de 2 048 à 5 000 jetons selon le modèle.')
        summary_text = ('Five models answered unaided, with statutory texts alone, with these texts and Lean rules, or with these texts and access to Légifrance.'
                        if en else 'Cinq modèles répondent sans aide, avec les textes seuls, avec les textes et Lean, ou avec les textes et un accès à Légifrance.')
    else:
        explanation = ('Here the model could search Légifrance or read six Lean modules, each without the shared legal context of campaign 2. The model exceeded the planned two-search limit in at least 98 cases. Retries and empty outputs affected scores.'
                       if en else 'Les modèles avaient accès soit à Légifrance, soit à six modules Lean, sans le contexte commun de la deuxième campagne. La limite de deux recherches a été dépassée dans au moins 98 cas. Les relances et les sorties vides ont influencé les scores.')
        summary_text = ('Six models answered unaided, with Lean modules or with access to Légifrance. The files give scores by model and by area of law.'
                        if en else 'Six modèles répondent sans aide, avec des modules Lean ou avec un accès à Légifrance. Les fichiers présentent les scores par modèle et par domaine juridique.')
    if num == 2:
        interpretation = ('The Lean and Légifrance conditions yielded 317 and 316 correct answers respectively. Calls cost $0.58 with Lean and $2.36 with Légifrance across all five models. Only GPT-6.1 Sol reached 72/72 with legal texts alone.'
                          if en else 'Avec les textes de loi, l’ajout de Lean donne 317 bonnes réponses et celui de Légifrance 316. Les appels ont coûté au total 0,58 $ avec Lean et 2,36 $ avec Légifrance. Seul GPT-6.1 Sol atteint 72/72 avec les textes seuls.')
    else:
        interpretation = ('When both Légifrance and Lean returned a valid letter, their scores differed by 1.4 percentage points across 213 paired responses. This comparison excludes empty or off-format responses.'
                          if en else 'Sur les 213 comparaisons où Légifrance et Lean donnent chacun une lettre valide, l’écart est de 1,4 point. Cette comparaison exclut les réponses vides ou hors format.')
    pct = [f'{100*n/denom:.1f}%' if en else f'{100*n/denom:.1f}'.replace('.', ',') + ' %' for n in totals]
    model = 'Model' if en else 'Modèle'
    table_title = (f'Correct answers out of {c["cases"]} per model' if en else f'Bonnes réponses sur {c["cases"]} par modèle')
    cap = ('Correct answers under the strict scoring rule' if en else 'Bonnes réponses selon le barème strict')
    columns = ''.join(f'<th scope="col">{label}</th>' for label in labels)
    rows = ''.join(f'<tr><th scope="row">{html.escape(key)}</th>' + ''.join(f'<td>{val}</td>' for val in values) + '</tr>' for key, values in grid.items())
    sums = ''.join(f'<td>{n}/{denom}<br>{percent}</td>' for n,percent in zip(totals, pct))
    facts = ''.join(f'<li>{label} · <strong>{percent}</strong> ({n}/{denom})</li>' for label,percent,n in zip(labels, pct, totals))
    text = f'''      <section id="campaign-{num}" class="bench-prose law-round">
        <h2>{heading} · <time datetime="{date}">{date_label}</time></h2>
        <p><strong>{counts}</strong> {explanation}</p>
        <ul>{facts}</ul>
        <p>{interpretation}</p>
        <details class="bench-topics"><summary>{table_title}</summary>
          <div class="law-scroll" role="region" aria-label="{heading} · {table_title}" tabindex="0">
            <table><caption>{cap}</caption>
              <thead><tr><th scope="col">{model}</th>{columns}</tr></thead>
              <tbody>{rows}</tbody><tfoot><tr><th scope="row">Total</th>{sums}</tr></tfoot>
            </table>
          </div>
        </details>
      </section>'''
    files = [('modeles', 'By model and condition' if en else 'Par modèle et condition')]
    if num == 1:
        files.append(('domaines', 'By area of law' if en else 'Par domaine de droit'))
    exports = []
    links = []
    file_lang = 'fr' if num == 2 else 'en'
    for suffix, name in files:
        path = LAW_BASE + c['prefix'] + '-' + suffix + '.csv'
        label = f'{heading} · {name}'
        exports.append({'@type':'DataDownload', 'name':label, 'contentUrl':BASE + path,
                        'encodingFormat':'text/csv', 'inLanguage':file_lang})
        links.append(f'<a href="{path}" type="text/csv" hreflang="{file_lang}" download>{label} (CSV, {file_lang.upper()})</a>')
    for ext, label in [('bib','BibTeX'), ('ris','RIS')]:
        links.append(f'<a href="{LAW_BASE}{c["prefix"]}.{ext}" download>{heading} · {label}</a>')
    citation = (f'<p id="dataset-{num}"><strong>' + heading + '</strong> · Broutin C. <cite lang="fr">' + LAW_NAMES[num] +
                '</cite> IA &amp; Santé au Travail, 2026.</p>\n          <div class="bench-intro-links">' + '\n            '.join(links) + '</div>')
    data = {'@type':'Dataset','@id':BASE + LAW_BASE + f'#dataset-{num}',
            'name':('Occupational health law' if en else 'Droit et santé au travail') + ' · ' + heading,
            'description':counts + ' ' + summary_text, 'datePublished':date, 'version':str(num),
            'url':url + f'#campaign-{num}', 'distribution':exports,
            'creator':{'@type':'Person', '@id':BASE + '/a-propos/#person', 'name':'Charles Broutin'}}
    return text, citation, data


LAW_CSS = """<style id="campaign-style">
.law-round { margin-inline:auto; scroll-margin-top:var(--ux-anchor-offset,120px); }
.law-round h2 { font:500 clamp(1.35rem,3vw,1.9rem)/1.2 var(--serif,Georgia,serif); margin:0 0 .65em; }
.law-scroll { overflow-x:auto; margin:1em 0; }
.law-scroll table { font-size:.9rem; width:100%; min-width:540px; border-collapse:collapse; font-variant-numeric:tabular-nums; }
.law-scroll :is(td,th) { text-align:right; padding:.55em; border-bottom:1px solid var(--line,#ddd); }
.law-scroll tr>:first-child,.law-scroll caption { text-align:left; }
.law-scroll tfoot { font-weight:600; }
.law-rounds .bench-prose { margin-inline:auto; }
.law-rounds .bench-intro-links + p { margin-top:1.5em; }
</style>"""


def law(doc, lang):
    en = lang == 'en'
    ld = json.loads(LD.search(doc)[1])
    title = ('AI and French occupational health law | Two pilot studies' if en else 'IA et droit de la santé au travail | Deux campagnes pilotes')
    h1 = ('How well do AI models answer questions on French occupational health law?' if en else
          'Quels résultats les modèles d’IA obtiennent-ils en droit de la santé au travail&nbsp;?')
    desc = ('Compare two pilots on 72 French occupational health law cases. Five models in the second study used legal texts, Lean rules or Légifrance. Download scores by model.'
            if en else 'Deux campagnes sur 72 cas de droit de la santé au travail. La seconde compare cinq modèles avec ou sans textes de loi, règles en Lean et accès à Légifrance.')
    edition = ('Two pilot studies' if en else 'Deux campagnes pilotes')
    doc = sub(r'(?<=<p class="bench-edition">).*?</p>',
              ('<a href="/en/benchmark/">Benchmarks</a>' if en else '<a href="/benchmark/">Benchmark</a>') + ' · ' + edition + '</p>', doc)
    doc = sub('<h1>.*?</h1>', '<h1>' + h1 + '</h1>', doc)
    doc = re.sub(r'\s*<style id="campaign-style">.*?</style>', '', doc, flags=re.S)
    doc = doc.replace('<script type="application/ld+json">', LAW_CSS + '\n  <script type="application/ld+json">', 1)
    primary = ('In the second campaign, five models returned the correct letter in 48.1% of responses unaided and 81.7% when supplied with legal texts. Adding Lean rules brought the score to 88.1%. Adding access to Légifrance instead brought it to 87.8%.'
               if en else 'Dans la deuxième campagne, les cinq modèles donnent la bonne lettre dans 48,1&nbsp;% des réponses sans aide, contre 81,7&nbsp;% avec les textes de loi. Le score atteint 88,1&nbsp;% quand on ajoute les règles en Lean et 87,8&nbsp;% quand on ajoute plutôt un accès à Légifrance.')
    contrast = ('Both campaigns used the same 72 cases. A response scored one point only if it contained the correct letter alone. Empty or off-format responses scored zero. Models read Lean as text. No code ran. The models and output budgets differed, so we cannot infer a trend over time by comparing campaigns.'
                if en else 'Les deux campagnes reprennent les mêmes 72 cas. Seule la bonne lettre rendue isolément vaut un point. Une réponse vide ou hors format vaut zéro. Les modèles lisent Lean sans exécuter le code. Les modèles et les budgets de sortie diffèrent entre les deux campagnes, ce qui empêche d’en déduire une évolution de leurs performances.')
    note = ('The cases and answer key are not public. The CSV files support checks of aggregate scores. Campaign 1 used the third export and answer key 0.2.0. Campaign 2 used the second export and the evaluation console’s answer key.'
            if en else 'Les cas et le corrigé ne sont pas publiés. Les CSV permettent de vérifier les scores agrégés. La première campagne utilise le troisième export et le corrigé 0.2.0. La seconde utilise le deuxième export et le corrigé de la console d’évaluation.')
    link = ('<a href="/benchmark/droit-lean/#resultats" hreflang="fr">Campaign 2 charts in French</a>'
            if en else '<a href="/en/benchmark/law-lean/#resultats" hreflang="en">Graphiques de la campagne 1 en anglais</a>')
    sections, citations, parts = zip(*(campaign(n, lang, ld['url']) for n in CAMPAIGNS))
    data = ld['mainEntity']
    data.update(name=('AI and French occupational health law · Both campaigns' if en else 'IA et droit de la santé au travail · Deux campagnes'),
                description=desc + ' ' + note, hasPart=parts,
                distribution=[item for part in parts for item in part['distribution']],
                measurementTechnique=('Each answer earns one point for the correct letter alone and zero otherwise.' if en else 'La bonne lettre seule vaut un point. Toute autre réponse vaut zéro.'),
                variableMeasured=(['Strict accuracy', 'Call cost in USD'] if en else ['Exactitude au format strict', 'Coût des appels en dollars américains']))
    data.pop('sameAs', None)
    data_title = 'Data and citations' if en else 'Données et citations'
    opening = f'''<div class="bench-editorial law-rounds">
      <div class="bench-opening">
        <p>{primary}</p>
        <p>{contrast}</p>
        <div class="bench-intro-links">
          <a class="bench-result-link" href="#campaign-2">{'Campaign 2' if en else 'Campagne 2'}</a>
          <a href="#campaign-1">{'Campaign 1' if en else 'Campagne 1'}</a>
          <a href="#citation">{data_title}</a>
          <a href="{'/en/benchmark/' if en else '/benchmark/'}">{'All benchmarks' if en else 'Tous les benchmarks'}</a>
        </div>
      </div>
{sections[0]}
{sections[1]}
      <details class="bench-chapter" id="citation">
        <summary><h2>{data_title}</h2></summary>
        <div class="bench-prose">
          <p>{note}</p>
          {citations[0]}
          {citations[1]}
        </div>
      </details>
      <div class="bench-prose law-details">
        <div class="bench-intro-links">
          <a href="#resultats">{'Campaign 1 charts' if en else 'Graphiques de la campagne 2'}</a>
          {link}
        </div>
      </div>
      '''
    # Retain the detailed original study in its publication language.
    existing = doc[doc.index('<details class="bench-chapter" id="methode">'):doc.index('<section id="resultats"')]
    existing = re.sub(r'<details class="bench-chapter" id="citation">.*?</details>\s*', '', existing, flags=re.S)
    existing = sub(r'<h2 id="methode-titre">.*?</h2>', '<h2 id="methode-titre">' + ('Campaign 1 · Methods' if en else 'Campagne 2 · Méthode') + '</h2>', existing)
    existing = existing.replace('>Limitations of this pilot<', '>Campaign 1 · Limitations<').replace('>The next campaign<','>Campaign 1 · Suggested follow-up tests<')
    doc = sub(r'<div class="bench-editorial(?: law-rounds)?">.*?(?=<section id="resultats")', opening + existing, doc)
    doc = doc.replace('>Occupational health law pilot results<', '>Campaign 1 results<')
    return metadata(doc, ld, desc, title)


def build(check=False):
    verify()
    files = {}
    icons = {}
    fr = (ROOT / 'benchmark/index.html').read_text(encoding='utf-8')
    for key, study in STUDIES.items():
        icons[key] = re.search(r'href="' + re.escape(study['fr']) + r'"[^>]*>(<svg.*?</svg>)', fr, re.S)[1]
    for lang in ('fr', 'en'):
        for route, render in ((('/en' if lang == 'en' else '') + '/benchmark/', lambda s,l:hub(s,l,icons)),
                              (STUDIES['law'][lang], law), (STUDIES['employer'][lang], employer)):
            path = ROOT / route.strip('/') / 'index.html'
            result = render(path.read_text(encoding='utf-8'), lang)
            if render(result, lang) != result:
                raise ValueError(f'Non-idempotent render: {path}')
            ld = json.loads(LD.search(result)[1])
            assert len(ld['description']) <= 180 and len(ld['name']) <= 70
            assert len(re.findall('<h1>', result)) == 1
            if render == law:
                parts = ld['mainEntity']['hasPart']
                assert [part['version'] for part in parts] == ['2','1']
                for version in ('1','2'):
                    assert result.count(f'id="campaign-{version}"') == 1
                assert len(set(re.findall(r'href="([^"]+\.csv)"', result))) == 3
            if render == employer:
                assert len(re.findall(r'<tr id="E\d+">', result)) == 50
            files[path] = result
    for num in CAMPAIGNS:
        for name, body in law_citations(num).items():
            files[ROOT / LAW_BASE.strip('/') / name] = body
    differences = []
    for path, body in files.items():
        if not path.exists() or path.read_text(encoding='utf-8') != body:
            differences.append(str(path.relative_to(ROOT)))
            if not check:
                path.write_text(body, encoding='utf-8')
    if check and differences:
        raise SystemExit('Run python3 -B scripts/build-benchmarks.py to update: ' + ', '.join(differences))
    print(f'{len(files)} benchmark files verified, {len(differences)} updated.')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--check', action='store_true', help='Verify generated files without writing them')
    build(args.parse_args().check)
