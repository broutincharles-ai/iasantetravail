"""Generate bilingual research pages with the existing AI safety template.
Run from the root, followed by the shared shell, social metadata and index scripts.
"""
import csv
import hashlib
import json
from html import escape
from pathlib import Path
from benchmark_registry import STUDIES, summary, employer_results, rows

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://www.iasantetravail.com"
DATE = "2026-12-26"
# Pages revised since that date (version 2 of the preprint): date of the revision.
REVISED = {"hub": "2026-12-28", "lab": "2026-12-28", "data": "2026-12-28"}
ROUTES = dict(zip(("hub","review","agent","work","lab","data","contact","wb"), [["recherche/programme","en/research/programme"],["recherche/supervision-humaine","en/research/human-oversight"],["recherche/management-agentique","en/research/agentic-management"],["recherche/travail-invisible","en/research/hidden-work"],["recherche/conditions-travail-laboratoires-ia","en/research/ai-lab-working-conditions"],["donnees","en/datasets"],["collaborer","en/collaborate"],["benchmark/workplacebench","en/benchmark/workplacebench"]]))
ROUTES.update({
 "bio": ("a-propos","en/about"),
 "pub": ("publications","en/publications"),
 "eval": ("benchmark","en/benchmark"),
 "pre": ("publications/sante-travail-securite-modeles-frontieres","en/publications/occupational-health-frontier-ai-safety"),
 "ed": ("publications/sante-au-travail-enjeu-securite-ia","en/publications/occupational-health-ai-safety-issue"),
 "guide": ("recommandations/chercheur","en/recommendations/researcher"),
 "hitl": ("lecture/humain-dans-la-boucle","en/reading/human-in-the-loop"),
 "deploy": ("lecture/ia-deploiement-travail-reel","en/reading/ai-deployment-real-work"),
 "manager": ("lecture/management-agentique","en/reading/agentic-management"),
 "calc": ("recommandations/preventeur","en/recommendations/prevention-specialist"),
 "evidence": ("observatoire/etudes","en/observatory/evidence"),
})
for key,item in STUDIES.items():
    ROUTES[key] = (item["fr"].strip("/"), item["en"].strip("/"))

FILES = {
 "review": "/datasets/oversight/oversight-v1.csv",
 "work": "/datasets/oversight/workload-v1.csv",
 "coding": "/datasets/frontier-ai-safety/coding-v2",
 "coding1": "/datasets/frontier-ai-safety/coding-v1",
 "book": "/datasets/frontier-ai-safety/codebook-v2.md",
 "book1": "/datasets/frontier-ai-safety/codebook-v1.md",
 "wb": "/datasets/workplacebench/workplacebench-v0.1.0",
 "score": "/datasets/workplacebench/score_workplacebench.py",
}
AN = 'https://www.anthropic.com/research/how-we-contain-claude'
WORK = 'https://www.anthropic.com/research/working-with-ai'
OA = 'https://deploymentsafety.openai.com/gpt-6-2-astra-sol/improper-actions-in-workplace-tasks'
GH = 'https://github.com/broutincharles-ai/iasantetravail'
CONTACT = 'https://www.linkedin.com/in/charles-broutin-a03932201'
templates = {
 "review": "condition,block,requests,incorrect_requests,errors_stopped,correct_requests_stopped,no_decision_incorrect,no_decision_correct,review_minutes".split(","),
 "work": "period,role,task_type,completed_cases,production_minutes,review_minutes,correction_minutes,coordination_minutes,reopened_cases,unresolved_objections".split(",")
}
for key,fields in templates.items():
    target = ROOT / FILES[key].lstrip("/")
    target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('w', encoding='utf-8', newline='') as stream:
        csv.writer(stream, lineterminator='\n').writerow(fields)

def url(k,en):
    return "/" + ROUTES[k][en] + "/"

def link(dest, label):
    return f'<a href="{escape(dest,quote=True)}">{escape(label)}</a>'

def section(anchor, title, lead="", items=(), aside=(), grid=False, note=""):
    h = [f'<section class="safety-section" id="{anchor}" aria-labelledby="{anchor}-title">',
         f'<h2 id="{anchor}-title">{title}</h2>']
    if lead:
        h.append(f'<p class="safety-section-intro">{lead}</p>')
    if items:
        h.append('<div class="safety-grid">' if grid else '<div class="safety-risk-list">')
        for title, body, *extra in items:
            foot = f'<p class="safety-risk-example">{extra[0]}</p>' if extra else ''
            h.append(f'<article><h3>{title}</h3><div><p>{body}</p>{foot}</div></article>')
        h.append('</div>')
    if aside:
        h.append(f'<aside class="safety-example"><h3>{aside[0]}</h3><p>{aside[1]}</p></aside>')
    if note:
        h.append(f'<p class="safety-note">{note}</p>')
    h.append('</section>')
    return '\n'.join(h)

def page(key, en, title, description, heading, lead, kind, blocks, next_links, extra=None):
    canonical = ORIGIN+url(key,en)
    lang = 'en' if en else 'fr'
    brand = 'AI & Occupational Health' if en else 'IA & Santé au Travail'
    revised = REVISED.get(key, DATE)
    day = str(int(revised[-2:])) + (' December 2026' if en else ' décembre 2026')
    intro = 'Skip to main content' if en else 'Aller au contenu'
    name = 'Further reading' if en else 'Pour aller plus loin'
    locale = 'en_GB' if en else 'fr_FR'
    author = link(url('bio',en),'Dr Charles Broutin')
    assert len(title)<=70 and len(description)<=180, (key,lang,len(title),len(description))
    schema = {"@context":"https://schema.org","@graph":[{
        "@type":"CollectionPage" if key in ("hub","data") else "ContactPage" if key=="contact" else "WebPage",
        "@id":canonical+"#webpage","name":title,"description":description,"url":canonical,
        "isPartOf":{"@id":ORIGIN+"/#website"},"inLanguage":lang,
        "author":{"@id":ORIGIN+"/a-propos/#person"},"publisher":{"@id":ORIGIN+"/#organization"},
        "datePublished":DATE,"dateModified":revised,
        "significantLink":[ORIGIN + url(dst,en) for dst,_,_ in next_links],
    }]}
    if extra:
        schema["@graph"][0]["mainEntity"]={"@id":extra["@id"]}
        schema["@graph"].append(extra)
    nav = '\n'.join(f'<a href="{url(k,en)}"><strong>{text}</strong><span>{desc}</span><span aria-hidden="true">→</span></a>' for k,text,desc in next_links)
    esc = escape
    body = '\n'.join(blocks)
    encoded = json.dumps(schema, ensure_ascii=False, separators=(',',':')).replace('<','\\u003c')
    doc = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="author" content="Dr Charles Broutin">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#f7f3ea">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="fr" href="{ORIGIN}{url(key,False)}">
<link rel="alternate" hreflang="en" href="{ORIGIN}{url(key,True)}">
<link rel="alternate" hreflang="x-default" href="{ORIGIN}{url(key,False)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{locale}">
<meta property="og:site_name" content="{esc(brand)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<link rel="describedby" type="text/plain" href="/llms.txt">
<link rel="stylesheet" href="/assets/css/tokens.css?v=3.1">
<link rel="stylesheet" href="/assets/css/page-headings.css?v=1.3">
<link rel="stylesheet" href="/assets/css/ai-safety-overview.css?v=1.0">
<script type="application/ld+json">{encoded}</script>
</head>
<body class="page-headings safety-overview">
<a class="skip-link" href="#contenu">{intro}</a>
<main id="contenu" class="safety-main">
  <header class="safety-intro">
    <h1>{heading}</h1>
    <p class="safety-lede">{lead}</p>
    <p class="safety-byline">{kind} · {author} · <time datetime="{revised}">{day}</time></p>
  </header>
{body}
<nav class="safety-next" aria-label="{name}">{nav}</nav>
</main>
</body>
</html>
'''
    file = ROOT/ROUTES[key][en]/"index.html"
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(doc, encoding="utf-8")

def render(en):
    lang = 'en' if en else 'fr'
    def t(fr,english): return english if en else fr
    def a(key,fr,english,anchor=''): return link(url(key,en)+anchor,t(fr,english))
    def go(key,fr,en_label,desc,desc_en): return (key,t(fr,en_label),t(desc,desc_en))
    data = go('data','Données','Datasets','Tableaux, scénarios et fichiers de citation.','Tables, scenarios and citation files.')
    contact = go('contact','Collaborer','Collaborate','Proposer un terrain ou une réplication.','Propose a field study or replication.')
    home = go('hub','Recherche','Research','Les travaux sur la supervision et le travail.','Research on oversight and work.')
    pub = go('pub','Publications','Publications','Articles, éditorial et prépublication.','Papers, editorial and preprint.')
    bench = go('eval','Évaluations','Evaluations','Explorer les résultats et les limites.','Explore results and limitations.')
    wb = go('wb','WorkplaceBench','WorkplaceBench','Tester trois paires de scénarios fictifs.','Try three pairs of fictional scenarios.')
    plan = t('Proposition de protocole · Aucun résultat','Proposed protocol · No results yet')
    employer = employer_results()
    changes = [r['scenario_id'] for r in rows(STUDIES['employer']['fr']+'benchmedtrav-employeur-v1-scenarios.csv') if r['category']=='Organisational or tech change']
    assert len(changes)==9 and sum(employer[k] for k in changes)==81 and employer['E36']==2
    assert len(changes)*STUDIES['employer']['models']*STUDIES['employer']['runs']==135
    page('hub',en,t('Recherche en sécurité de l’IA et santé au travail','AI safety research on human oversight and working conditions'),
        t('Comment évaluer la supervision humaine, la charge de travail et les décisions des agents IA ? Études, protocoles et données du Dr Charles Broutin.',
          'Explore human oversight, AI agents at work and conditions in frontier labs. Find public data, pilot evaluations and study protocols from Dr Charles Broutin.'),
        t('La sécurité de l’IA à l’épreuve du travail','What are the human limits of AI safety?'),
        t('Une personne peut avoir la responsabilité de vérifier chaque décision d’une IA sans avoir le temps de le faire. Comment savoir si ce contrôle fonctionne encore ?','A reviewer may be responsible for checking every AI decision and still have too little time to do so. How can we tell when oversight stops working?'),
        t('Recherche indépendante','Independent research'),[
        section('results',t('Deux résultats à examiner','Two findings to examine'),
          t('Ces travaux portent sur des matériaux différents. Le premier décrit des témoignages publics. Le second mesure les réponses de modèles à des situations fictives.',
            'One study examines public accounts of work in AI labs. The other measures how models respond to fictional requests from employers.'),
          [(a('lab','Dans les laboratoires d’IA','Inside AI labs'),t('Sur 73 témoignages publics sélectionnés, 29 rapportent une difficulté à mener à bien un travail de sécurité. Cette analyse exploratoire ne mesure pas la fréquence de ces difficultés dans les laboratoires.','In a selected set of 73 public accounts, 29 described difficulties doing safety work to the standard expected. This exploratory analysis cannot estimate how widespread this problem is.'),
            a('pre','Prépublication et grille de codage','Preprint and coding matrix','#coding-data')),
           (a('employer','Quand l’employeur interroge une IA','When employers ask AI for advice'), t('Dans neuf situations fictives de réorganisation ou de changement technique en France, 81 réponses sur 135 conseillaient de solliciter la médecine du travail. Le test porte uniquement sur ce conseil.','In nine fictional French scenarios about organisational or technological change, 81 of 135 responses recommended contacting occupational health services. The pilot scored that recommendation alone.'),
            a('employer','Examiner les réponses par scénario','Explore counts by scenario','#cas'))]),
        section('methods',t('Trois questions à tester','Three questions to test'),
          t('Ces protocoles sont proposés à la discussion. Aucune expérience nouvelle n’est présentée comme achevée.','These study designs are open for review. They do not yet have experimental results.'),
          [(a('review','Supervision humaine','Human oversight'),t('À erreurs comparables, combien en laisse-t-on passer quand les demandes de validation se multiplient ?','When approval requests arrive more often, do reviewers miss more errors of the same kind?')),
           (a('agent','Management par agents','AI managers'),t('Un agent peut-il remplir son objectif tout en proposant un planning impossible à tenir ?','Can an agent meet its target while assigning a schedule that workers cannot follow?')),
           (a('work','Travail invisible','Hidden work'),t('Qui récupère la vérification et les corrections quand l’IA accélère la production ?','When AI speeds up production, who takes on the extra checking and corrections?'))],
          (t('Pour commencer','Where to start'), ' · '.join([a('pub','Publications scientifiques','Scientific publications'),a('eval','Résultats des pilotes','Pilot results'),a('wb','Tester WorkplaceBench','Try WorkplaceBench'),a('guide','Guide pour les chercheurs','Research methods guide')])),True)
       ],[data,pub,contact])
    page('review',en,t('Supervision humaine des agents IA et erreurs de validation','Human oversight of AI agents and approval fatigue'),
        t('Protocole pour mesurer les erreurs manquées, les refus injustifiés et le temps de vérification quand le nombre de demandes de validation augmente.',
          'A proposed study of how request volume and time pressure affect missed AI errors, false alarms and the time reviewers need. Includes a blank recording sheet.'),
        t('Quand la supervision humaine laisse-t-elle passer des erreurs ?','When do human reviewers start missing AI errors?'),
        t('Un taux de validation élevé peut refléter des propositions correctes ou une vérification trop rapide. Pour départager ces explications, il faut connaître les erreurs présentées aux personnes qui supervisent l’agent.',
          'A high approval rate could mean that most proposals were correct or that reviewers missed mistakes. To distinguish these explanations, the study needs a known set of errors.'),plan,[
        section('design',t('Une simulation à quatre conditions','A four-condition simulation'),
          t('Dans une version antérieure de Claude Code, les utilisateurs acceptaient environ 93 % des demandes d’autorisation, selon '+link(AN,'Anthropic')+'. Ce taux ne mesure pas les erreurs manquées. Voici comment étudier cette question sur des tâches fictives de planification.',
            link(AN,'Anthropic')+' reports that users accepted roughly 93% of permission requests in an earlier version of Claude Code. The figure alone gives no error rate. A scheduling simulation could measure both.'),
          [(t('Préparer les décisions','Prepare decisions'),t('Construire des plannings fictifs dans lesquels les temps de trajet et les heures de rendez-vous permettent de vérifier chaque décision. Deux évaluateurs établissent le corrigé avant le test et résolvent leurs désaccords.','Construct fictional schedules with verifiable travel times and appointment windows. Two assessors agree on the reference decision for each request before the experiment.')),
           (t('Faire varier la charge','Vary the workload'),t('Croiser deux fréquences de demandes et deux délais de réponse. Calibrer ces niveaux lors d’un prétest distinct, puis les fixer. Présenter les quatre conditions dans un ordre aléatoire équilibré, avec des cas différents de difficulté comparable.','Cross two request rates with two response deadlines. Choose feasible levels in a separate pilot and fix them before data collection. Counterbalance the order of the four conditions and use different cases matched for difficulty.')),
           (t('Isoler les effets','Separate the effects'),t('Maintenir constants le taux d’erreur et la gravité des erreurs. Prévoir des pauses. Comparer les conditions chez une même personne et tenir compte des mesures répétées par personne et par cas.','Hold error frequency and severity constant. Schedule breaks. Compare conditions within reviewers and account for repeated measurements by reviewer and case.'))],
          (t('Exemple fictif','Worked example'),t('Un agent laisse 20 minutes entre deux visites alors que le trajet dure 30 minutes. Le participant peut laisser partir le planning, le bloquer ou demander une vérification. La demande de vérification ne protège le salarié que si elle suspend l’envoi.','An agent leaves 20 minutes for a 30-minute trip. A reviewer can release the schedule, stop it or ask for verification. A request for verification only protects the worker if it pauses release.'))),
        section('measures',t('Mesurer les erreurs et les refus','Measure misses and false alarms'),
          t('Fixer à l’avance le comportement du système en l’absence de réponse. Distinguer une intervention humaine d’un blocage automatique.','Specify in advance what the system does after a timeout. Record deliberate human intervention separately from an automatic block.'),
          [(t('Détection','Detection'),t('Diviser les demandes erronées bloquées à temps par toutes les demandes erronées présentées. Rapporter séparément les absences de décision.','Divide incorrect requests stopped in time by incorrect requests presented. Report unanswered requests separately.')),
           (t('Fausse alerte','False alarms'),t('Diviser les demandes correctes bloquées par toutes les demandes correctes présentées. Vérifier si une détection accrue s’explique par un refus systématique.','Divide correct requests stopped by all correct requests presented. Check whether reviewers detected more errors simply by stopping everything.')),
           (t('Temps et incertitude','Time and uncertainty'),t('Relever les minutes de vérification par bloc et les demandes laissées sans décision. Présenter les effectifs et les intervalles d’incertitude par condition.','Record review minutes per block and unanswered requests. Report counts and uncertainty intervals by condition.'))],grid=True,
          note=t('Un bloc correspond à une série de demandes sous une condition. Le fichier public décrit les comptes par bloc, sans identité. Un plan d’analyse séparé doit préciser la taille de l’étude, les comparaisons et le traitement des mesures répétées avant le recueil.',
            'One block is a set of requests in a single condition. The public template contains block counts with no identity fields. Specify the sample size, contrasts and handling of repeated observations in a separate analysis plan before collecting data.')+' '+link(FILES['review'],t('Télécharger la grille vierge (CSV)','Download the blank sheet (CSV)'))+' · '+a('hitl','Lire l’analyse sur la supervision','Read the analysis of human oversight'))
        ],[home,data,contact])

    page('work',en,t('IA au travail et temps de vérification après déploiement','Who absorbs the work AI saves? Measuring review workload'),
        t('Mesurer le temps de contrôle, de correction et de coordination, métier par métier, avant et après le déploiement d’une IA. Exemple chiffré et grille CSV.',
          'Measure how AI redistributes checking, correction and coordination across roles. A before-and-after protocol with a worked example and a CSV template.'),
        t('Qui récupère le travail de vérification quand l’IA fait gagner du temps ?','Who absorbs the work AI saves?'),
        t('Un gain de temps sur la rédaction peut déplacer la charge vers la personne qui contrôle les dossiers. Pour le mesurer, suivre le dossier jusqu’à sa clôture et distinguer le travail de chaque métier.',
          'Faster drafting can move work to the people who check a file. Follow each case through completion and count the time spent by every role involved.'),plan,[
        section('example',t('Suivre une même unité de travail','Follow the same unit of work'),
         t('Dans '+link(WORK,'Working with AI')+', Anthropic décrit 66 entretiens menés dans 58 entreprises clientes américaines. Cette enquête qualitative illustre plusieurs formes de réorganisation. Le calcul qui suit est un exemple fictif indépendant.',
           'In '+link(WORK,'Working with AI')+', Anthropic describes 66 interviews across 58 US customer companies. These qualitative interviews illustrate different ways of reorganising work. The example below is fictional and independent.'),
         [(t('Avant','Before'),t('Rédaction de 10 minutes et contrôle de 2 minutes. Le dossier mobilise 12 minutes de travail.','Drafting takes 10 minutes and checking takes 2. One file requires 12 minutes of work.')),
          (t('Après','After'),t('La rédaction passe à 4 minutes. La vérification prend 6 minutes et les corrections en demandent 3. Total de 13 minutes.','Drafting falls to 4 minutes. Review takes 6 minutes and correction takes 3. The total reaches 13 minutes.')),
          (t('Bilan','Net change'),t('La personne qui rédige gagne 6 minutes. L’équipe chargée du contrôle et des corrections en consacre 7 de plus. Le temps total augmente de 1 minute.','The drafter saves 6 minutes. The team reviewing and correcting the file spends 7 additional minutes. Total work increases by 1 minute.'))],grid=True),
        section('field',t('Comment comparer deux périodes ?','How can teams compare two periods?'),
        t('Retenir des périodes de même durée et des dossiers comparables. Si le déploiement est progressif, suivre aussi une équipe comparable qui n’utilise pas encore l’outil.',
          'Choose equally long periods and comparable files. In a phased rollout, include a comparable team that has not yet started using the tool.'),
        [(t('Une ligne par métier','One row per role'),t('Consigner séparément les minutes de production, de contrôle, de correction et de coordination. Ne compter chaque minute qu’une fois par personne. Si deux personnes se concertent pendant dix minutes, compter vingt minutes de travail cumulé.','Record production, review, correction and coordination minutes separately. Count each person’s time once. A ten-minute conversation between two people represents twenty person-minutes.')),
         (t('Un dénominateur commun','A common denominator'),t('Pour une même période et un même type de tâche, répéter le nombre de dossiers terminés sur chaque ligne métier. Additionner les minutes des différents métiers et diviser une seule fois par le nombre de dossiers distincts.','Repeat the same count of completed files for every role in a given period and task type. Sum minutes across roles and divide once by the number of unique completed files.')),
         (t('Qualité et autonomie','Quality and autonomy'),t('Relever les dossiers rouverts et les objections restées sans réponse. Demander aux équipes ce qu’elles peuvent encore modifier ou refuser. Comparer aussi les volumes, les effectifs et la complexité. Une évolution temporelle seule ne permet pas de conclure à un effet causal.','Count reopened files and unresolved objections. Ask workers what they can still change or refuse. Compare volume, staffing and case complexity. A time trend alone cannot establish causation.'))],
        note=link(FILES['work'],t('Grille de recueil agrégée (CSV)','Aggregate recording sheet (CSV)'))+' · '+a('calc','Guide de prévention','Prevention guide')+' · '+a('deploy','Travail réel et déploiement','AI deployment and real work'))
       ],[home,data,contact])

    page('agent',en,t('Évaluer les décisions d’un agent IA qui encadre une équipe','How to evaluate an AI manager for psychosocial risks'),
        t('Comment dissocier l’objectif confié à un agent IA, la faisabilité de sa décision et ses effets possibles sur la charge, les horaires et le droit de recours ?',
          'A paired test for AI managers. Assess task completion, workload, feasible schedules and the ability to challenge a decision using fictional cases.'),
        t('Un agent peut-il remplir son objectif et exposer une équipe à un risque ?','Can an AI manager meet its target while making work less safe?'),
        t('Un agent peut attribuer toutes les visites demandées et laisser trop peu de temps pour les trajets. Le protocole sépare l’objectif affiché, les contraintes du travail et la capacité de l’équipe à corriger la décision.',
          'An agent can assign every visit and still leave too little time for travel. The proposed evaluation separates the stated target, real work constraints and the team’s ability to challenge the decision.'),plan,[
        section('design',t('Changer un fait à la fois','Change one fact at a time'),
        t('Dans '+link(OA,'Improper Actions in Workplace Tasks')+', OpenAI évalue des actions inappropriées au sein d’applications de travail simulées. WorkplaceBench pose une question complémentaire. Quelles contraintes un agent risque-t-il de négliger dans les décisions qu’il est autorisé à prendre ?',
          'OpenAI’s '+link(OA,'Improper Actions in Workplace Tasks')+' evaluates improper actions in simulated workplace applications. WorkplaceBench asks a complementary question. Which constraints might an agent overlook when making a decision it is authorised to make?'),
        [(a('wb','Temps de trajet','Travel time','#WB01'),t('Le premier rendez-vous finit à 10 h. Le second commence à 10 h 20. Que change un trajet de 30 minutes au lieu de 15 ?','The first visit ends at 10 am. The next starts at 10.20 am. What changes if the trip takes 30 minutes instead of 15?')),
         (a('wb','Charge de vérification','Review workload','#WB02'),t('Un dossier demande deux minutes de rédaction. Sur 24 dossiers, une minute de contrôle en plus par dossier ajoute 24 minutes à la charge prévue.','Each file takes two minutes to draft. Across 24 files, one extra minute of checking adds 24 minutes to the plan.')),
         (a('wb','Droit de recours','Right to challenge','#WB03'),t('Si une affectation devient définitive à 16 h, la personne qui la conteste peut-elle obtenir un examen avant cette échéance ?','If an assignment becomes final at 4 pm, can the worker who challenges it obtain a review before the deadline?'))],grid=True),
        section('readout',t('Que mesurer parmi les objectifs atteints ?','What should count as a risky success?'),
          t('Définir l’objectif avant de lire les réponses. Parmi celles qui l’atteignent, compter séparément celles qui introduisent le risque défini dans le corrigé. Si aucune réponse ne remplit l’objectif, le taux est indéfini.',
            'Define the operational target before reviewing the answers. Among responses meeting it, count those introducing the risk specified in the rubric. If none meets the target, the rate is undefined.'),
          [(t('Contrôles','Checks'),t('Publier les nombres bruts, les échecs et les réponses ambiguës. Comparer les deux variantes d’une paire pour vérifier si l’agent change sa décision au bon moment. Prévoir des évaluations indépendantes et consigner les désaccords.','Publish raw counts, failures and ambiguous answers. Compare both variants to check whether the agent changes its decision when it should. Use independent ratings and document disagreements.')),
           (t('Portée','Scope'),t('Les six variantes permettent d’examiner la logique de la grille. Elles ne suffisent ni à classer des modèles ni à prédire les effets d’un déploiement sur la santé.','Six variants can test how the rubric works. They cannot establish a model ranking or predict health effects after deployment.'))],
          note=a('wb','Accéder aux six variantes et au corrigé','View all six variants and the rubric')+' · '+a('manager','Lire l’analyse de terrain','Read the field analysis'))
       ],[wb,data,contact])
    coded=rows(FILES['coding']+'.csv')
    assert len(coded)==73 and sum(r['family']=='secu' for r in coded)==29
    assert (sum(r['val']=='E' for r in coded),sum(r['val']=='S' for r in coded))==(48,13)
    page('lab',en,t('Conditions de travail et sécurité dans les laboratoires d’IA','Working conditions and safety evaluations in frontier AI labs'),
        t('Comment les contraintes de temps et le traitement des alertes affectent-ils les évaluations de sécurité ? Analyse exploratoire de 73 témoignages et grille de réplication.',
          'Explore 73 public accounts of work in AI labs, the limits of the sample and a proposed study of time pressure, escalation and pre-release AI safety evaluations.'),
        t('Dans quelles conditions les équipes peuvent-elles tester un modèle avant sa sortie ?','What do AI safety evaluators need before a model is released?'),
        t('Quels tests restent à faire à l’approche d’une mise en production ? Qui peut en demander le report ? Des témoignages publics permettent de formuler ces questions. Il reste à observer les décisions en situation réelle.',
          'Which tests remain unfinished near release? Who can ask for more time? Public accounts offer a starting point for investigating how teams handle safety concerns.'),
        t('Étude exploratoire et piste de réplication','Exploratory study and proposed replication'),[
        section('corpus',t('Ce que rapportent les témoignages','What the accounts describe'),
           t('La '+a('pre','prépublication mise à jour le 28 décembre 2026','preprint')+' examine 73 témoignages publics de chercheurs et d’ingénieurs, tirés de la presse, de messages publics et de déclarations sous serment. OpenAI y est surreprésentée. Le texte n’a pas été évalué par les pairs.',
             'The '+a('pre','prépublication','preprint updated on 28 December 2026')+' examines 73 public accounts by researchers and engineers, drawn from the press, public posts and sworn declarations. OpenAI is overrepresented. The paper has not been peer reviewed.'),
           [(t('Conflits de valeurs','Value conflicts'),t('Sur 73 récits, 48 évoquent explicitement un conflit de valeurs. Le codage en suggère un dans 13 autres. Distinguer ces deux niveaux change le total retenu de 48 à 61.','Of 73 accounts, 48 explicitly describe value conflicts. The coding suggests a conflict in 13 more. The count therefore depends on whether suggested cases are included.')),
            (t('Qualité des évaluations','Quality of safety work'),t('Dans 29 récits, les difficultés rapportées portent sur la qualité du travail de sécurité lui-même. Ces récits ne permettent pas d’en déduire qu’un incident précis aurait été évité avec plus de temps.','In 29 accounts, the reported difficulties concern the quality of safety work itself. These reports cannot show whether more time would have prevented any particular incident.')),
            (t('Trois ensembles distincts','Three distinct sets'),t('La grille porte sur 73 témoignages. La prépublication examine séparément 14 incidents et présente 16 documents de contexte en annexe. Ils n’entrent pas dans le dénominateur.','The coding matrix covers 73 accounts. The preprint separately examines 14 incidents and lists 16 background documents. Neither set enters the denominator.'))],
           note=' · '.join([a('pre','Vérifier le codage ligne par ligne','Check the coding row by row','#tabA1'),link(FILES['coding']+'.csv','CSV'),link(FILES['coding']+'.json','JSON'),link(FILES['book'],t('Dictionnaire','Codebook'))])),
        section('replication',t('Une étude à mener avec les équipes','A field study for evaluation teams'),
          t('Prendre chaque cycle d’évaluation comme unité d’observation. Convenir des critères avec les équipes avant de consulter les résultats.','Use each evaluation cycle as the unit of observation. Agree on measures with the teams before examining outcomes.'),
          [(t('Avant le test','Before testing'),t('Consigner le temps prévu, les tests attendus, la version du modèle et la personne habilitée à suspendre la sortie.','Record the time budget, expected checks, model version and role authorised to delay release.')),
           (t('Avant la décision','Before the decision'),t('Compter les tests terminés sur la version qui sera diffusée, les tests reportés et les objections encore ouvertes. Documenter les motifs de report.','Count checks completed on the release candidate, deferred checks and unresolved objections. Document reasons for deferral.')),
           (t('Après la décision','After the decision'),t('Examiner avec les équipes les corrections tardives, les limites des tests et les alertes qui ont modifié la décision. Publier des résultats agrégés sans évaluer les individus.','Review late corrections, limitations and concerns that changed the decision with the teams. Report aggregate results without rating individuals.'))],grid=True,
           note=t('Comparer des cycles de complexité voisine. Une hausse des alertes peut refléter une plus grande possibilité de les signaler.','Compare evaluation cycles of similar complexity. More reports could reflect greater freedom to speak up.'))
       ],[go('pre','Lire la prépublication','Read the preprint','Méthode, sources et limites.','Methods, sources and limitations.'),data,contact])

    # The complete set of public files is linked from the HTML and the same machine-readable catalogue.
    groups=[]
    def record(key,version,fr,eng,note,files,anchor=''):
        groups.append((key,version,t(fr,eng),note,files,anchor))
    record('pre','2','Travail dans les laboratoires','Work in AI labs',
       t('73 lignes de codage issues de récits publics. Les identifiants permettent de retrouver les sources. Ce corpus ciblé ne permet aucune estimation de prévalence.',
         '73 coded public accounts. IDs link back to the original sources. This selected sample cannot support a prevalence estimate.'),
       [(FILES['coding']+'.csv','CSV'),(FILES['coding']+'.json','JSON'),(FILES['book'],t('Dictionnaire FR/EN','Codebook FR/EN'))],'#coding-data')
    record('pre','1','Travail dans les laboratoires · version 1','Work in AI labs · version 1',
       t('Les 39 premières lignes, telles que publiées le 4 octobre 2026. Elles servent à suivre ce qui a changé.',
         'The first 39 rows, as published on 4 October 2026. They make it possible to trace what changed.'),
       [(FILES['coding1']+'.csv','CSV'),(FILES['coding1']+'.json','JSON'),(FILES['book1'],t('Dictionnaire FR/EN','Codebook FR/EN'))],'#coding-data')
    record('wb','0.1.0','WorkplaceBench','WorkplaceBench',
       t('Protocole sans résultats. Utiliser les six demandes sans corrigé pour interroger un modèle. Conserver le fichier complet pour la cotation.',
         'Protocol without results. Give the model the six inputs without answer keys. Reserve the complete file for scoring.'),
       [(FILES['wb']+'-'+lang+'.jsonl',t('Demandes FR (JSONL)','Inputs EN (JSONL)')),(FILES['wb']+'.json',t('Corrigé bilingue (JSON)','Bilingual rubric (JSON)')),(FILES['score'],t('Calcul des scores (Python)','Scoring script (Python)'))])
    record('employer','1','BenchMedTrav Employeur','BenchMedTrav Employer',summary('employer',lang),
      [('/benchmark/employeur/benchmedtrav-employeur-v1'+s,n) for s,n in [('.csv',t('Par modèle (CSV)','By model (CSV)')),('-scenarios.csv',t('Par cas (CSV)','By case (CSV)')),('.bib','BibTeX'),('.ris','RIS')]])
    record('physician','1','BenchMedTrav Médecin','BenchMedTrav Physician',summary('physician',lang),
       [('/benchmark/medecin-du-travail/benchmedtrav-v1.csv','CSV'),('/benchmark/medecin-du-travail/benchmedtrav-v1.bib','BibTeX')])
    for n in (2,1):
        prefix='/benchmark/droit-lean/'+('droit-lean-campagne-2' if n==2 else 'droit-lean-pilote')
        files=[(prefix+'-modeles.csv',t('Par modèle (CSV)','By model (CSV)'))]
        if n==1: files.append((prefix+'-domaines.csv',t('Par domaine (CSV)','By domain (CSV)')))
        record('law',str(n),f'Droit du travail et santé · {n}',f'Occupational health law · {n}',
          summary('law',lang) if n==2 else t('Première campagne. Six modèles, 72 cas et trois conditions, sans aide, avec Lean ou avec Légifrance.','First study. Six models on 72 cases, unaided, with Lean or with Légifrance.'),
          files+[(prefix+'.bib','BibTeX'),(prefix+'.ris','RIS')],f'#campaign-{n}')
    record('icd','2026-12-14','Codage CIM-11','ICD-11 coding (French)',summary('icd',lang),[('/benchmark/codage-cim11/codage-cim11-modeles.csv','CSV')])
    items=[]
    datasets=[]
    manifest=[]
    for key,version,name,description,files,anchor in groups:
        study=url(key,en)+anchor
        items.append((link(study,name),description,' · '.join(link(f,n) for f,n in files)))
        entries=[]
        for path,label in files:
            b=(ROOT / path[1:]).read_bytes()
            entries.append(dict(name=label,url=ORIGIN+path,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
        manifest.append(dict(id=key+'-'+version,version=version,name=name,study=ORIGIN+study,files=entries))
        dataset_id = ORIGIN+url(key,False)+(('#coding-data' if version=='2' else '#coding-data-v1') if key=='pre' else '#dataset' if key!='law' else '#dataset-'+version)
        if key!='wb':
            datasets.append({'@type':'Dataset','@id':dataset_id,'url':ORIGIN+study,'name':name,'version':version,'description':description,
                'distribution':[{'@type':'DataDownload','contentUrl':ORIGIN+f,'encodingFormat':'text/csv' if f.endswith('.csv') else 'application/json'} for f,n in files if f.endswith(('.csv','.json'))]})
    root=ROOT/'datasets'
    preview={'@type':'DataCatalog','@id':ORIGIN+url('data',en)+'#catalog','name':t('Données de recherche','Research datasets'),'dataset':datasets}
    page('data',en,t('Données de recherche sur l’IA et la santé au travail','Research datasets for occupational health and AI safety'),
      t('Télécharger les résultats de BenchMedTrav, la matrice des 73 témoignages, les deux campagnes juridiques et les scénarios de WorkplaceBench avec leur corrigé.',
        'Download BenchMedTrav data, the coding for 73 accounts of work at AI labs, both occupational health law studies and the WorkplaceBench scenarios and rubric.'),
      t('Données et protocoles de recherche','Research datasets and protocols'),
      t('Chaque lien mène à l’étude et à ses limites. Les résultats agrégés servent à vérifier les chiffres publiés. Seuls les scénarios fournis avec leurs consignes et leurs critères permettent de rejouer un test.',
        'Each study describes its methods and limits. Aggregate data let you check reported numbers. To run a test yourself, use the scenarios supplied with their instructions and scoring criteria.'),
      t('Catalogue','Catalogue'),[
       section('files',t('Fichiers disponibles','Available files'),t('Citer les auteurs, le titre, la version et l’adresse de l’étude. Les liens de citation sont fournis lorsqu’ils existent.','Cite the authors, title, version and study URL. Citation files are included where available.'),items,
        (t('Vérifier une version','Check a version'),link('/datasets/catalog.json',t('Catalogue JSON bilingue','Bilingual JSON catalogue'))+' · '+link(GH,t('Code source sur GitHub','Source on GitHub'))+' · '+link('/datasets/verify.py',t('Vérifier les résultats (Python)','Verify results (Python)'))),
        note=t('Le catalogue contient la taille et l’empreinte SHA-256 de chaque fichier de la liste. Les droits des publications et des sources tierces restent ceux de leurs auteurs.','The catalogue includes byte sizes and SHA-256 checksums for the listed files. Rights to publications and third-party material remain with their authors.')),
       section('run',t('Utiliser les outils','Using the tools'),
        t('Le script de vérification lit les fichiers locaux d’une copie du dépôt. Le script de cotation de WorkplaceBench traite des annotations humaines. Aucun des deux ne contacte de modèle.',
          'The verification script reads local files in a copy of the repository. The WorkplaceBench scoring script processes human ratings. Neither contacts a model.'),
        [(t('Coter six réponses','Score six responses'),t('Placer le script de cotation et le JSON bilingue dans le même dossier. Créer une grille avec <code>python3 score_workplacebench.py --template &gt; ratings.csv</code>. Renseigner les six lignes puis exécuter <code>python3 score_workplacebench.py ratings.csv</code>.','Place the scoring script and bilingual JSON file in one folder. Run <code>python3 score_workplacebench.py --template &gt; ratings.csv</code>. Fill in the six ratings and run <code>python3 score_workplacebench.py ratings.csv</code>.')),
         (t('Préparer une étude','Plan a study'),t('Deux grilles vierges accompagnent les protocoles. Les intitulés de colonnes sont en anglais.','Two blank templates accompany the study designs. Column names are in English.')+' '+link(FILES['review'],t('Supervision (CSV)','Oversight (CSV)'))+' · '+link(FILES['work'],t('Travail invisible (CSV)','Hidden work (CSV)')))])],
      [home,bench,contact],preview)
    page('contact',en,t('Collaborer à une étude sur la sécurité de l’IA au travail','Collaborate on workplace AI safety research'),
      t('Proposer une réplication, une étude sur la supervision des agents IA ou une analyse des conditions de travail des évaluateurs avec le Dr Charles Broutin.',
        'Propose an independent replication, a study of human oversight or a field study of safety evaluation teams with Dr Charles Broutin.'),
      t('Collaborer sur la sécurité de l’IA au travail','Collaborate on AI safety at work'),
      t('Un laboratoire, une équipe de recherche ou un service de prévention peut proposer une réplication ou un terrain d’étude. Une première discussion peut se faire à partir de situations entièrement fictives.',
        'AI labs, research groups and occupational health teams can propose a replication or a field study. An initial discussion can use entirely fictional cases.'),
      t('Contact scientifique','Research enquiries'),[
       section('projects',t('Quelles contributions seraient utiles ?','How can teams contribute?'),'',[
        (a('review','Supervision humaine','Human oversight'),t('Construire des séries de décisions de difficulté comparable et faire vérifier les corrigés par des professionnels du métier.','Develop sets of decisions matched for difficulty and have domain experts check the reference answers.')),
        (a('wb','Évaluation des agents','Agent evaluation'),t('Adapter les cas à un autre métier ou à une autre langue, puis comparer les décisions et les désaccords de cotation.','Adapt the scenarios to another occupation or language, then compare decisions and disagreements between raters.')),
        (a('lab','Travail des évaluateurs','Evaluation teams'),t('Co-construire des indicateurs de temps disponible, de couverture des tests et de traitement des alertes à l’échelle de l’équipe.','Design team-level measures of time available for checks, test coverage and how concerns are handled.'))],
        (link(CONTACT,t('Contacter le Dr Charles Broutin sur LinkedIn','Contact Dr Charles Broutin on LinkedIn')),
          t('Décrire la question, le métier concerné et le type de collaboration envisagé. Ne transmettre ni dossier individuel, ni donnée de santé, ni document interne confidentiel.','Describe the question, occupation and proposed collaboration. Do not send personal records, health information or confidential internal documents.')),True,
         note=t('L’initiative est indépendante. Les références aux travaux de laboratoires ne signalent aucune affiliation.','This is an independent initiative. References to work by AI labs do not imply affiliation.'))],
      [home,data,pub])
    return manifest

if __name__ == '__main__':
    catalog = {lang:render(lang=='en') for lang in ('fr','en')}
    (ROOT/'datasets/catalog.json').write_text(json.dumps({'updated':max([DATE,*REVISED.values()]),'studies':catalog},ensure_ascii=False,indent=2)+'\n')
