"""Writes the <main> of both homepages (index.html, en/index.html) and their page metadata.

Sections: bandeau, actualités, programmes (logos), évaluations, observatoire (radar),
publications et interventions, initiative. Styles: assets/css/home-v5.css.
Edit the texts and links below, then run:  python3 scripts/build-home.py
then the usual chain (render-static-navigation, enforce-indexing-scope, build-search-index, validate-site).
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.iasantetravail.com"
MODIFIED = "2026-12-14"

ICONS = {
    "shield": '<path d="M50 8 86 22v26c0 22-16 38-36 46C30 86 14 70 14 48V22Z"/><circle cx="50" cy="48" r="9"/><path d="M50 57v14M41 48H30M59 48h11"/>',
    "crowd": '<circle cx="30" cy="38" r="12"/><circle cx="70" cy="38" r="12"/><circle cx="50" cy="28" r="12"/><path d="M8 88c2-18 12-28 22-28M92 88c-2-18-12-28-22-28M26 92c2-20 12-30 24-30s22 10 24 30"/>',
    "check": '<path d="M22 6h40l18 18v70H22Z"/><path d="M62 6v18h18"/><path d="M34 58l10 10 20-22"/><path d="M34 36h20"/>',
    "bars": '<path d="M10 90h80"/><path d="M20 90V60M40 90V38M60 90V50M80 90V18"/><path d="M14 46 40 24l20 14 26-26"/>',
    "globe": '<circle cx="50" cy="50" r="40"/><ellipse cx="50" cy="50" rx="18" ry="40"/><path d="M10 50h80M16 30h68M16 70h68"/>',
    "book": '<path d="M50 22C40 14 24 12 8 14v66c16-2 32 0 42 8 10-8 26-10 42-8V14c-16-2-32 0-42 8Z"/><path d="M50 22v66"/>',
}
RADAR_POS = ["top:24%;left:58%", "top:52%;left:14%", "top:68%;left:56%", "top:36%;left:30%"]

FR = {
    "file": "index.html",
    "lang": "fr",
    "url": SITE + "/",
    "title": "IA et santé au travail | Recherche et prévention des risques",
    "description": "Initiative indépendante de sécurité de l’IA : évaluations de modèles, observatoire de l’IA au travail et questionnaire gratuit pour prévenir les risques.",
    "hero": {
        "h1": "La santé au travail est un enjeu de sécurité de l’IA.",
        "p": "Des études et des outils pour comprendre comment l’intelligence artificielle transforme le travail et préserver la santé et l’autonomie des salariés.",
        "buttons": [("Explorer les recherches", "/publications/"), ("Évaluer un projet d’IA", "/evaluer/#outil")],
        "author": ('<a href="/a-propos/">Dr Charles Broutin</a>, médecin du travail · Référent IA de la Société française de santé au travail'),
    },
    "news_label": "Actualités",
    "news": [
        ("BenchMedTrav", "Étude pilote Employeur : 750 réponses de 5 modèles analysées", "/benchmark/employeur/"),
        ("Évaluation", "Droit de la santé au travail en Lean : deuxième campagne publiée", "/benchmark/droit-lean/"),
        ("Observatoire", "Usages de l’IA au travail comparés par pays", "/observatoire/metriques-macroeconomiques/"),
        ("Outil", "Questionnaire gratuit en 18 questions pour le document unique", "/evaluer/#outil"),
        ("Enquête", "Remontées du terrain : questionnaire ouvert à tous", "/observatoire/remontees-du-terrain/#questionnaire"),
        ("Presse", "Bulletin Joly Travail : dossier sur les systèmes d’IA", "/actions/#bulletin-joly-travail"),
    ],
    "programs_kicker": "Programmes de recherche",
    "programs_h2": "Nos travaux sur l’IA au travail",
    "programs_p": "Les évaluations de modèles nourrissent les outils de prévention ; les observations de terrain orientent la recherche.",
    "programs": [
        ("shield", "Sécurité de l’IA", "Santé au travail et modèles frontières", "/securite-ia/", "Pourquoi la santé des équipes et des salariés conditionne la sécurité des systèmes d’IA les plus avancés.", "Comprendre l’enjeu", "/securite-ia/", False),
        ("crowd", "Risques collectifs", "Équipes et organisations", "/parcours/risques-collectifs/", "Charge, autonomie, sens du travail : ce que l’IA change dans le travail réel.", "Explorer les risques", "/parcours/risques-collectifs/", False),
        ("check", "Prévenir", "Risques de l’IA et document unique", "/parcours/prevenir/", "18 questions pour comparer la situation avant et après un déploiement, puis intégrer les risques au DUERP.", "Commencer les 18 questions", "/evaluer/#outil", True),
        ("bars", "Benchmark", "Modèles testés en santé au travail", "/benchmark/", "Droit, codage CIM-11, conseils aux employeurs : où les modèles se trompent, et dans quelles situations.", "Voir les évaluations", "/benchmark/", False),
        ("globe", "Observatoire", "Usages de l’IA par pays", "/observatoire/", "Une carte mondiale, une veille mensuelle et les remontées du terrain.", "Consulter l’Observatoire", "/observatoire/", False),
        ("book", "Lectures", "Analyses santé au travail et RPS", "/lecture/", "Articles et travaux récents relus par un médecin du travail.", "Toutes les analyses", "/lecture/", False),
    ],
    "free": "Gratuit",
    "evals_kicker": "Benchmark",
    "evals_h2": "Dernières évaluations de modèles",
    "evals_p": "Chaque évaluation est reproductible et publiée avec sa méthode et ses limites.",
    "evals": [
        ("Codage", "2026-12-14", "14 décembre 2026", "Codage CIM-11 des pathologies par les modèles de langage", "Trois modèles cherchent le code CIM-11 de 150 diagnostics : de mémoire, en choisissant entre deux rubriques ou en consultant la classification.", "/benchmark/codage-cim11/", None),
        ("Droit", "2026-12-12", "12 décembre 2026", "Formaliser le droit de la santé au travail en Lean améliore-t-il le raisonnement juridique des modèles ?", "Cinq modèles face à 72 cas : seuls, avec les articles en contexte, avec leur formalisation en Lean ou avec Légifrance.", "/benchmark/droit-lean/", None),
        ("BenchMedTrav", "2026-12-06", "6 décembre 2026", "Quand l’IA conseille-t-elle de consulter la médecine du travail ?", "Sur 750 réponses à 50 demandes fictives d’employeurs, la part des conseils de recours varie de 75,3 % à 96,7 % selon le modèle.", "/benchmark/employeur/", None),
    ],
    "evals_read": "Lire l’évaluation",
    "evals_more": ("Toutes les évaluations", "/benchmark/"),
    "obs_kicker": "Observatoire",
    "obs_h2": "Ce qui change quand l’IA arrive dans une équipe",
    "obs_p": "Les remontées du terrain complètent les données de l’observatoire. Un questionnaire d’une page permet de signaler les effets observés sur la charge, l’autonomie ou les compétences.",
    "obs_buttons": [("Répondre au questionnaire", "/observatoire/remontees-du-terrain/#questionnaire"), ("Consulter l’Observatoire", "/observatoire/")],
    "obs_sub": 'Ouvert à tous : salariés, employeurs, managers, RH, élus CSE · Aucune donnée de santé collectée · <a href="/observatoire/remontees-du-terrain/#notice">Notice d’information</a>',
    "radar_label": "Études de l’observatoire par risque",
    "radar": [
        ("Intensification", "/observatoire/etudes/?risk=intensity"),
        ("Autonomie", "/observatoire/etudes/?risk=autonomy"),
        ("Surveillance", "/observatoire/etudes/?risk=monitoring"),
        ("Compétences", "/observatoire/etudes/?risk=skills"),
    ],
    "research_kicker": "Sélection",
    "research_h2": "Publications scientifiques et interventions",
    "research_p": "Articles, rapports et prises de parole de l’initiative.",
    "pubs_h": "Publications",
    "pubs": [
        ("JOEM", "Occupational Health Is an AI Safety Issue", "Éditorial avec Pouran D. Faghri · 10 novembre 2026", "/publications/sante-au-travail-enjeu-securite-ia/", "en"),
        ("Prépublication", "La santé au travail des équipes qui évaluent les modèles d’IA frontières", "4 octobre 2026 · Sans évaluation par les pairs", "/publications/sante-travail-securite-modeles-frontieres/", None),
        ("INRS", "L’IA peut-elle améliorer la formulation des préconisations médicales ?", "Étude expérimentale · Juin 2026", "/publications/ia-preconisations-medicales/", None),
        ("Revue", "LLM et risques psychosociaux au travail", "Archives des maladies professionnelles et de l’environnement · 2025", "/publications/llm-risques-psychosociaux/", None),
    ],
    "pubs_more": ("Toutes les publications", "/publications/"),
    "talks_h": "Interventions et presse",
    "talks": [
        ("EDF", "L’IA en santé au travail aux Journées des SPST d’EDF", "Novembre 2026 · Site de Paris-Saclay", "/actions/#edf-novembre-2026"),
        ("SFST", "L’IA en santé au travail à la Journée de la SFST", "9 octobre 2026 · 46e Journée scientifique", "/actions/#journee-sfst-octobre-2026"),
        ("Joly Travail", "L’intelligence artificielle, la santé au travail et les risques psychosociaux", "Novembre 2026 · Bulletin Joly Travail", "/actions/#bulletin-joly-travail"),
        ("Les Echos", "L’IA au travail et la santé des salariés", "6 octobre 2026 · Entretien", "/actions/#les-echos-octobre-2026"),
        ("Lille", "Un cours sur l’IA pour les internes de médecine du travail", "Octobre 2026 · Faculté de médecine", "/actions/#cours-internes-lille"),
    ],
    "talks_more": ("Toutes les interventions", "/actions/"),
    "about_kicker": "À propos",
    "about_name": "Dr Charles Broutin",
    "about_tagline": "Santé au travail et sécurité de l’IA.",
    "about_img_alt": "Portrait du Dr Charles Broutin",
    "about_p": [
        "Je suis médecin du travail, référent IA de la Société française de santé au travail et responsable de la cellule Formation &amp; Méthodes du SPSTN.",
        "J’étudie ce qui change pour les personnes qui utilisent l’IA ou qui la testent. De combien de temps disposent-elles pour vérifier une réponse ? Peuvent-elles faire corriger une erreur ou demander l’arrêt d’un outil ?",
    ],
    "about_axes_label": "Mes axes de travail",
    "about_axes": [
        ("Prévenir les risques liés à l’IA", "Évaluer les effets des usages de l’IA sur la charge de travail, l’autonomie et les compétences, avec les personnes concernées."),
        ("Préserver le pouvoir d’agir", "Étudier les pertes de capacité à comprendre, décider et contester, signaux possibles d’un affaiblissement plus large du pouvoir humain."),
        ("Examiner le travail de sécurité", "Comprendre dans quelles conditions les équipes développent, évaluent et supervisent l’IA : moyens, charge de vérification, possibilité de signaler un problème."),
    ],
    "about_buttons": [("Parcours et travaux", "/a-propos/"), ("Me contacter sur LinkedIn ↗", "https://www.linkedin.com/in/charles-broutin-a03932201")],
    "follow_h": "Suivre mes analyses",
    "follow_links": [
        ("Mes notes sur Substack", "https://substack.com/@charlesbroutin", "Les études et les analyses sur l’IA et la santé au travail."),
        ("La newsletter IA de la SFST", "https://www.societefrancaisedesanteautravail.fr/page-93/ia-en-sante-au-travail", "Coécrite avec le Dr Sara Trinh."),
    ],
    "sections": [("Programmes de recherche", "programmes"), ("Dernières évaluations de modèles", "evaluations"), ("Observatoire", "observatoire"), ("Publications scientifiques et interventions", "recherche"), ("À propos", "a-propos")],
    "about": ["Intelligence artificielle au travail", "Santé au travail", "Risques psychosociaux", "Sécurité de l’IA", "Évaluation des modèles de langage"],
    "audience": ["Professionnels de santé au travail et de la prévention", "Employeurs, équipes RH et représentants du personnel", "Chercheurs en sécurité de l’IA"],
    "in_lang": "fr-FR",
}

EN = {
    "file": "en/index.html",
    "lang": "en",
    "url": SITE + "/en/",
    "title": "AI & Occupational Health | Research and workplace AI safety",
    "description": "Independent AI safety initiative: model evaluations in occupational health, an observatory of AI at work and a free 18-question workplace risk assessment.",
    "hero": {
        "h1": "Occupational health is an AI safety issue.",
        "p": "Studies and tools to understand how artificial intelligence is changing work and to protect employees’ health and autonomy.",
        "buttons": [("Explore the research", "/en/publications/"), ("Assess an AI project", "/en/evaluate/#outil")],
        "author": '<a href="/en/about/">Dr Charles Broutin</a>, occupational physician · AI lead, French Society of Occupational Health (SFST)',
    },
    "news_label": "News",
    "news": [
        ("BenchMedTrav", "Employer pilot: 750 responses from 5 models analysed", "/en/benchmark/employer/"),
        ("Evaluation", "Occupational health law in Lean: pilot study", "/en/benchmark/law-lean/"),
        ("Observatory", "AI use at work compared by country", "/en/observatory/macroeconomic-metrics/"),
        ("Tool", "Free 18-question workplace risk assessment", "/en/evaluate/#outil"),
        ("Evidence", "Studies and work situations, filtered by risk", "/en/observatory/evidence/"),
        ("Press", "Bulletin Joly Travail: special report on AI systems", "/en/actions/#bulletin-joly-travail"),
    ],
    "programs_kicker": "Research programmes",
    "programs_h2": "Our work on AI at work",
    "programs_p": "Model evaluations feed into prevention tools; observations from the field shape the research.",
    "programs": [
        ("shield", "AI safety", "Occupational health and frontier models", "/en/ai-safety/", "Why the health of teams and employees is a condition for the safety of the most advanced AI systems.", "Understand the issue", "/en/ai-safety/", False),
        ("crowd", "Collective risks", "Teams and organisations", "/en/pathways/collective-risks/", "Workload, autonomy, meaning at work: what AI changes in real work.", "Explore the risks", "/en/pathways/collective-risks/", False),
        ("check", "Prevent", "AI risks and risk assessment", "/en/pathways/prevent/", "18 questions to compare the situation before and after a rollout, then add the risks to the employer’s written risk assessment.", "Start the 18 questions", "/en/evaluate/#outil", True),
        ("bars", "Benchmark", "Models tested in occupational health", "/en/benchmark/", "Law, ICD-11 coding, advice to employers: where models go wrong, and in which situations.", "See the evaluations", "/en/benchmark/", False),
        ("globe", "Observatory", "AI use by country", "/en/observatory/", "A world map, a monthly watch and a tracker of studies and work situations.", "Visit the Observatory", "/en/observatory/", False),
        ("book", "Reading", "Occupational health and psychosocial risks", "/en/reading/", "Recent articles and research, read by an occupational physician.", "All insights", "/en/reading/", False),
    ],
    "free": "Free",
    "evals_kicker": "Benchmark",
    "evals_h2": "Latest model evaluations",
    "evals_p": "Each evaluation is reproducible and published with its methods and limitations.",
    "evals": [
        ("Coding", "2026-12-14", "14 December 2026", "ICD-11 coding of diseases by language models", "Three models look for the ICD-11 code of 150 diagnoses: from memory, by choosing between two categories, or by searching the classification.", "/benchmark/codage-cim11/", "fr"),
        ("Law", "2026-12-12", "12 December 2026", "Does formalising occupational health law in Lean improve the legal reasoning of language models?", "Models answer 72 French occupational health law cases unaided, with Légifrance search or with Lean modules.", "/en/benchmark/law-lean/", None),
        ("BenchMedTrav", "2026-12-06", "6 December 2026", "When does AI advise contacting occupational health services?", "Across 750 responses to 50 fictional employer requests, the share advising a referral ranges from 75.3% to 96.7% depending on the model.", "/en/benchmark/employer/", None),
    ],
    "evals_read": "Read the evaluation",
    "evals_fr": " (in French)",
    "evals_more": ("All evaluations", "/en/benchmark/"),
    "obs_kicker": "Observatory",
    "obs_h2": "What changes when AI arrives in a team",
    "obs_p": "Field observations complement the Observatory’s data. Studies and real work situations are classified by risk: work intensification, loss of autonomy, algorithmic monitoring and deskilling.",
    "obs_buttons": [("Explore the evidence", "/en/observatory/evidence/"), ("Visit the Observatory", "/en/observatory/")],
    "obs_sub": 'Field survey for workers in France, in French: <a href="/observatoire/remontees-du-terrain/" hreflang="fr" lang="fr">Remontées du terrain</a> · No health data collected',
    "radar_label": "Observatory evidence by risk",
    "radar": [
        ("Intensification", "/en/observatory/evidence/?risk=intensity"),
        ("Autonomy", "/en/observatory/evidence/?risk=autonomy"),
        ("Monitoring", "/en/observatory/evidence/?risk=monitoring"),
        ("Skills", "/en/observatory/evidence/?risk=skills"),
    ],
    "research_kicker": "Selection",
    "research_h2": "Scientific publications and talks",
    "research_p": "Articles, reports and public talks from the initiative.",
    "pubs_h": "Publications",
    "pubs": [
        ("JOEM", "Occupational Health Is an AI Safety Issue", "Editorial with Pouran D. Faghri · 10 November 2026", "/en/publications/occupational-health-ai-safety-issue/", None),
        ("Preprint", "Working conditions and the safety of frontier AI models", "4 October 2026 · Not peer reviewed", "/en/publications/occupational-health-frontier-ai-safety/", None),
        ("INRS", "Can AI improve the wording of occupational health recommendations?", "Experimental study · June 2026", "/en/publications/ai-medical-recommendations/", None),
        ("Review", "LLMs and psychosocial risks at work", "Archives des maladies professionnelles et de l’environnement · 2025", "/en/publications/llm-psychosocial-risks/", None),
    ],
    "pubs_more": ("All publications", "/en/publications/"),
    "talks_h": "Talks and press",
    "talks": [
        ("EDF", "AI in occupational health at EDF’s occupational health service days", "November 2026 · Paris-Saclay site", "/en/actions/#edf-novembre-2026"),
        ("SFST", "AI in occupational health at the SFST Scientific Day", "9 October 2026 · 46th Scientific Day", "/en/actions/#journee-sfst-octobre-2026"),
        ("Joly Travail", "Artificial intelligence, occupational health and psychosocial risks", "November 2026 · Bulletin Joly Travail", "/en/actions/#bulletin-joly-travail"),
        ("Les Echos", "AI at work and employees’ health", "6 October 2026 · Interview", "/en/actions/#les-echos-octobre-2026"),
        ("Lille", "A course on AI for occupational medicine residents", "October 2026 · Faculty of Medicine", "/en/actions/#cours-internes-lille"),
    ],
    "talks_more": ("All talks", "/en/actions/"),
    "about_kicker": "About",
    "about_name": "Dr Charles Broutin",
    "about_tagline": "Occupational health and AI safety.",
    "about_img_alt": "Portrait of Dr Charles Broutin",
    "about_p": [
        "I am an occupational physician, AI lead for the French Society of Occupational Health and head of the Training &amp; Methods Unit at SPSTN.",
        "I study what changes for people who use AI or test it. How much time do they have to check an answer? Can they get an error corrected or ask for a tool to be taken out of use?",
    ],
    "about_axes_label": "What I work on",
    "about_axes": [
        ("Prevent AI-related risks", "Assess how AI use affects workload, autonomy and skills, with the people concerned."),
        ("Preserve human agency", "Study losses in the ability to understand, decide and challenge, as possible early signs of broader human disempowerment."),
        ("Examine safety work", "Understand the conditions in which teams develop, evaluate and oversee AI: resources, verification workload and the ability to raise concerns."),
    ],
    "about_buttons": [("Background and work", "/en/about/"), ("Contact me on LinkedIn ↗", "https://www.linkedin.com/in/charles-broutin-a03932201")],
    "follow_h": "Follow my analyses",
    "follow_links": [
        ("My notes on Substack", "https://substack.com/@charlesbroutin", "Studies and analyses on AI and occupational health."),
        ("The SFST AI newsletter (in French)", "https://www.societefrancaisedesanteautravail.fr/page-93/ia-en-sante-au-travail", "Co-written with Dr Sara Trinh."),
    ],
    "sections": [("Research programmes", "programmes"), ("Latest model evaluations", "evaluations"), ("Observatory", "observatoire"), ("Scientific publications and talks", "recherche"), ("About", "a-propos")],
    "about": ["Artificial intelligence at work", "Occupational health", "Psychosocial risks", "AI safety", "Evaluation of language models"],
    "audience": ["Occupational health and prevention professionals", "Employers, HR teams and employee representatives", "AI safety researchers"],
    "in_lang": "en-GB",
}


def e(text):
    """Escape plain text (texts with intended markup are written as-is)."""
    return escape(text, quote=False)


def main_html(d):
    h = d["hero"]
    out = []
    out.append(f'''<main id="contenu">
<section class="hv-hero" aria-labelledby="hv-title">
  <div class="hv-wrap">
    <h1 id="hv-title">{e(h["h1"])}</h1>
    <p>{e(h["p"])}</p>
    <div class="hv-pair">
      <a class="hv-btn hv-paper" href="{h["buttons"][0][1]}">{e(h["buttons"][0][0])}</a>
      <a class="hv-btn hv-line" href="{h["buttons"][1][1]}">{e(h["buttons"][1][0])}</a>
    </div>
    <p class="hv-author">{h["author"]}</p>
  </div>
</section>
<nav class="hv-news" aria-label="{d["news_label"]}"><div class="hv-wrap"><ul>''')
    for k, t, href in d["news"]:
        out.append(f'<li><a href="{href}"><b>{e(k)}</b><span>{e(t)}</span></a></li>')
    out.append(f'''</ul></div></nav>
<section class="hv-section" id="programmes" aria-labelledby="programmes-title">
  <div class="hv-wrap">
    <div class="hv-head">
      <div><p class="hv-kicker">{e(d["programs_kicker"])}</p><h2 id="programmes-title">{e(d["programs_h2"])}</h2></div>
      <p>{e(d["programs_p"])}</p>
    </div>
    <div class="hv-programs">''')
    for icon, name, sub, href, text, link, link_href, free in d["programs"]:
        badge = f'<span class="hv-free">{d["free"]}</span>' if free else ""
        out.append(f'''
      <article class="hv-program">
        <a class="hv-screen" href="{href}"><svg viewBox="0 0 100 100" aria-hidden="true" focusable="false">{ICONS[icon]}</svg><h3>{e(name)}</h3><span>{e(sub)}</span></a>
        {badge}<p>{e(text)}</p>
        <a class="hv-under" href="{link_href}">{e(link)}</a>
      </article>''')
    out.append(f'''
    </div>
  </div>
</section>
<section class="hv-section hv-evals" id="evaluations" aria-labelledby="evaluations-title">
  <div class="hv-wrap">
    <div class="hv-head">
      <div><p class="hv-kicker">{e(d["evals_kicker"])}</p><h2 id="evaluations-title">{e(d["evals_h2"])}</h2></div>
      <p>{e(d["evals_p"])}</p>
    </div>''')
    for kind, iso, date, title, text, href, other in d["evals"]:
        attrs = f' hreflang="{other}"' if other else ""
        read = d["evals_read"] + (d.get("evals_fr", "") if other == "fr" else "")
        out.append(f'''
    <a class="hv-row" href="{href}"{attrs}>
      <div><span class="hv-type">{e(kind)}</span><time class="hv-meta" datetime="{iso}">{e(date)}</time></div>
      <div><h3>{e(title)}</h3><p>{e(text)}</p></div>
      <span class="hv-under">{e(read)}</span>
    </a>''')
    out.append(f'''
    <p class="hv-more"><a class="hv-under" href="{d["evals_more"][1]}">{e(d["evals_more"][0])}</a></p>
  </div>
</section>
<section class="hv-section hv-obs" id="observatoire" aria-labelledby="observatoire-title">
  <div class="hv-wrap">
    <div>
      <p class="hv-kicker">{e(d["obs_kicker"])}</p>
      <h2 id="observatoire-title">{e(d["obs_h2"])}</h2>
      <p>{e(d["obs_p"])}</p>
      <div class="hv-pair">
        <a class="hv-btn hv-paper" href="{d["obs_buttons"][0][1]}">{e(d["obs_buttons"][0][0])}</a>
        <a class="hv-btn hv-line" href="{d["obs_buttons"][1][1]}">{e(d["obs_buttons"][1][0])}</a>
      </div>
      <p class="hv-sub">{d["obs_sub"]}</p>
    </div>
    <nav class="hv-radar" aria-label="{e(d["radar_label"])}">''')
    for (label, href), pos in zip(d["radar"], RADAR_POS):
        out.append(f'<a href="{href}" style="{pos}">{e(label)}</a>')
    out.append(f'''</nav>
  </div>
</section>
<section class="hv-section" id="recherche" aria-labelledby="recherche-title">
  <div class="hv-wrap">
    <div class="hv-head">
      <div><p class="hv-kicker">{e(d["research_kicker"])}</p><h2 id="recherche-title">{e(d["research_h2"])}</h2></div>
      <p>{e(d["research_p"])}</p>
    </div>
    <div class="hv-cols">
      <div>
        <h3 class="hv-col">{e(d["pubs_h"])}</h3>''')
    for kind, title, meta, href, lang in d["pubs"]:
        lang_attr = f' lang="{lang}"' if lang else ""
        out.append(f'''
        <a class="hv-item" href="{href}"><span class="hv-type">{e(kind)}</span><span><strong{lang_attr}>{e(title)}</strong><span class="hv-meta">{e(meta)}</span></span></a>''')
    out.append(f'''
        <a class="hv-under" href="{d["pubs_more"][1]}">{e(d["pubs_more"][0])}</a>
      </div>
      <div>
        <h3 class="hv-col">{e(d["talks_h"])}</h3>''')
    for kind, title, meta, href in d["talks"]:
        out.append(f'''
        <a class="hv-item" href="{href}"><span class="hv-type">{e(kind)}</span><span><strong>{e(title)}</strong><span class="hv-meta">{e(meta)}</span></span></a>''')
    about_buttons = "\n".join(
        f'        <a class="hv-btn {"hv-dark" if i == 0 else "hv-outline"}" href="{href}"'
        + (' target="_blank" rel="noopener noreferrer"' if href.startswith("http") else "")
        + f'>{e(label)}</a>'
        for i, (label, href) in enumerate(d["about_buttons"]))
    about_paras = "\n".join(f'      <p>{text}</p>' for text in d["about_p"])
    about_axes = "\n".join(
        f'        <li><h3>{e(title)}</h3><p>{e(text)}</p></li>' for title, text in d["about_axes"])
    follow = "\n".join(
        f'        <li><a href="{href}" target="_blank" rel="noopener noreferrer">{e(label)} <span aria-hidden="true">↗</span></a><p>{e(note)}</p></li>'
        for label, href, note in d["follow_links"])
    out.append(f'''
        <a class="hv-under" href="{d["talks_more"][1]}">{e(d["talks_more"][0])}</a>
      </div>
    </div>
  </div>
</section>
<section class="hv-section hv-init" id="a-propos" aria-labelledby="a-propos-title">
  <div class="hv-wrap">
    <div class="hv-about">
      <div class="hv-about-head">
        <img src="/assets/images/charles-broutin-linkedin-800.webp" width="800" height="800" alt="{e(d["about_img_alt"])}" loading="lazy" decoding="async">
        <div>
          <p class="hv-kicker">{e(d["about_kicker"])}</p>
          <h2 id="a-propos-title">{e(d["about_name"])}</h2>
          <p class="hv-about-tagline">{e(d["about_tagline"])}</p>
        </div>
      </div>
{about_paras}
      <h3 class="hv-about-axes-label">{e(d["about_axes_label"])}</h3>
      <ul class="hv-about-axes">
{about_axes}
      </ul>
      <div class="hv-pair">
{about_buttons}
      </div>
    </div>
    <div class="hv-letter">
      <h3>{e(d["follow_h"])}</h3>
      <ul class="hv-follow">
{follow}
      </ul>
    </div>
  </div>
</section>
</main>''')
    return "\n".join(out)


def french_spacing(html):
    """Non-breaking spaces before ? ! ; : and % in text nodes (French typography)."""
    def fix(text):
        text = re.sub(r" ([?!;:])", "\u202f\\1", text)
        return re.sub(r"(\d) %", "\\1\u00a0%", text)
    return re.sub(r">([^<]+)<", lambda m: ">" + fix(m.group(1)) + "<", html)


def update_jsonld(html, d):
    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', html, re.S)
    data = json.loads(m.group(2))
    graph = data["@graph"]
    page = next(n for n in graph if n.get("@type") == "WebPage")
    page["name"] = d["title"]
    page["description"] = d["description"]
    page["dateModified"] = MODIFIED
    page["about"] = [{"@type": "Thing", "name": a} for a in d["about"]]
    page["audience"] = [{"@type": "Audience", "audienceType": a} for a in d["audience"]]
    page["significantLink"] = [SITE + p[3] for p in d["programs"]]
    lst = next(n for n in graph if n.get("@type") == "ItemList")
    lst["numberOfItems"] = len(d["sections"])
    lst["itemListElement"] = [
        {"@type": "ListItem", "position": i + 1, "name": name, "url": f'{d["url"]}#{anchor}'}
        for i, (name, anchor) in enumerate(d["sections"])
    ]
    # Programmes and latest evaluations as their own lists, linked to the page.
    graph[:] = [n for n in graph if n.get("@id") not in (d["url"] + "#programmes-list", d["url"] + "#evaluations-list")]
    graph.append({
        "@type": "ItemList", "@id": d["url"] + "#programmes-list", "name": d["programs_h2"],
        "numberOfItems": len(d["programs"]),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": p[1], "description": p[4], "url": SITE + p[3]}
            for i, p in enumerate(d["programs"])
        ],
    })
    graph.append({
        "@type": "ItemList", "@id": d["url"] + "#evaluations-list", "name": d["evals_h2"],
        "numberOfItems": len(d["evals"]),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {
                "@type": "CreativeWork", "name": ev[3], "description": ev[4],
                "url": SITE + ev[5], "datePublished": ev[1],
                "author": {"@id": SITE + "/a-propos/#person"},
                **({"inLanguage": "fr-FR"} if ev[6] == "fr" else {})}}
            for i, ev in enumerate(d["evals"])
        ],
    })
    page["hasPart"] = [{"@id": d["url"] + "#programmes-list"}, {"@id": d["url"] + "#evaluations-list"}]
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return html[:m.start(2)] + text + html[m.end(2):]


def set_meta(html, d):
    t, desc = escape(d["title"], quote=True), escape(d["description"], quote=True)
    html = re.sub(r"<title>.*?</title>", f"<title>{t}</title>", html, count=1, flags=re.S)
    for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        html = re.sub(rf'<meta content="[^"]*" {attr}/>', f'<meta content="{desc}" {attr}/>', html)
    for attr in ('property="og:title"', 'name="twitter:title"'):
        html = re.sub(rf'<meta content="[^"]*" {attr}/>', f'<meta content="{t}" {attr}/>', html)
    return html


def build(d):
    path = ROOT / d["file"]
    html = path.read_text(encoding="utf-8")
    # Page assets: the new stylesheet replaces the former chart's stylesheet and scripts.
    html = re.sub(r'[ \t]*<script defer src="/assets/js/(?:chart-png|research-home)\.js[^"]*"></script>\n?', "", html)
    html = re.sub(r'<link rel="stylesheet" href="/assets/css/(?:research-home|home-v5)\.css[^"]*">',
                  '<link rel="stylesheet" href="/assets/css/home-v5.css?v=1.1">', html)
    html = re.sub(r'<body class="[^"]*"', '<body class="ai-safety-home research-home home-v5"', html, count=1)
    main = main_html(d)
    if d["lang"] == "fr":
        main = french_spacing(main)
    html = re.sub(r"<main id=\"contenu\">.*?</main>", lambda _: main, html, count=1, flags=re.S)
    # The former study panel lived after </main>; drop any leftover dialog.
    html = re.sub(r'<dialog id="studyPanel"[\s\S]*?</dialog>\n?', "", html)
    html = set_meta(html, d)
    html = update_jsonld(html, d)
    path.write_text(html, encoding="utf-8")
    print("wrote", d["file"])


if __name__ == "__main__":
    for d in (FR, EN):
        build(d)
