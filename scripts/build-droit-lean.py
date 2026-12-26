"""Builds the English detail page and files for campaign 1 of the occupational health law pilot.
Run build-benchmarks.py next to add both campaigns, public tables and versioned citations to both languages.

- /en/benchmark/law-lean/ : masthead, opening text, method, limitations,
  five figures (paired differences, by model, responses returned, by area of law, cost) and the
  detailed tables. Every figure is plain HTML styled by benchmark/droit-lean/droit.css; the page
  script (droit.js) only adds the hover details and the PNG / SVG / CSV downloads.
- benchmark/droit-lean/droit-lean-pilote-modeles.csv, droit-lean-pilote-domaines.csv, .bib and .ris.

The figures live in content/benchmark/droit-lean.json, copied from the analysis of 12 December 2026.
The texts of both languages are in this file (FR and EN below). Before writing anything, the script
checks that the figures agree with each other (sums, differences, percentages).

Run from the repository root after changing the data or the texts:

    python3 scripts/build-droit-lean.py
    python3 -B scripts/build-benchmarks.py

The pages are written without the site header and footer: run the README checks next
(render-static-navigation, enforce-indexing-scope, build-search-index, validate-site). After a
real revision, change the dates in the texts, `datePublished` / `dateModified` below and `lastmod`
in scripts/indexing-scope.mjs.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DONNEES = json.loads((ROOT / "content/benchmark/droit-lean.json").read_text(encoding="utf-8"))
globals().update({cle: valeur for cle, valeur in DONNEES.items() if cle.isupper()})


def controle():
    """Cohérence interne des chiffres : toute faute de saisie casse une somme."""
    ecarts = []

    def verifie(condition, message):
        if not condition:
            ecarts.append(message)

    for m in MODES:
        verifie(sum(x["strict"][m] for x in MODELES) == TOTAUX_STRICT[m], f"somme strict {m}")
        verifie(sum(x["finale"][m] for x in MODELES) == TOTAUX_FINALE[m], f"somme finale {m}")
        verifie(round(100 * TOTAUX_STRICT[m] / N_PAR_MODE, 1) == TAUX_STRICT[m], f"taux {m}")
        i = ISSUES[m]
        verifie(i["justes"] + i["fausses"] + i["hors_format"] + i["vides"] == N_PAR_MODE, f"issues {m}")
        verifie(i["justes"] == TOTAUX_STRICT[m], f"justes {m}")
        verifie(i["justes"] + i["fausses"] == i["valides"], f"valides {m}")
        verifie(sum(d[m] for d in DOMAINES) == TOTAUX_STRICT[m], f"domaines {m}")
        verifie(sum(p[m] for p in PAIRES) == PAIRES_TOTAL[m], f"paires {m}")
        verifie(sum(c[m] for c in COMPTEURS) == TOTAUX_STRICT[m], f"compteurs {m}")
        verifie(PAR_SUCCES[m]["n"] == TOTAUX_STRICT[m], f"succès {m}")
        verifie(abs(100 * PAR_SUCCES[m]["total"] / PAR_SUCCES[m]["n"] - PAR_SUCCES[m]["cents"]) < 0.0006, f"coût par succès {m}")
        verifie(PAR_SUCCES[m]["total"] == COUTS_TOTAL[m], f"total coût {m}")
        # sommes des coûts arrondis : à un millième près par modèle
        verifie(abs(sum(x["cout"][m] for x in MODELES) - COUTS_TOTAL[m]) <= 0.003, f"somme coûts {m}")
        verifie(sum(x["strict"][m] for x in MODELES if x["acces"] == "ferme") == PROPRIETAIRES["strict"][m], f"propriétaires strict {m}")
        verifie(sum(x["finale"][m] for x in MODELES if x["acces"] == "ferme") == PROPRIETAIRES["finale"][m], f"propriétaires finale {m}")
        verifie(round(100 * PROPRIETAIRES["finale"][m] / 144, 1) == PROPRIETAIRES["finale_pct"][m], f"propriétaires % {m}")

    verifie(N_CAS * N_MODELES == N_PAR_MODE and N_PAR_MODE * 3 == N_RESULTATS, "effectifs")
    verifie(sum(x["erreurs"] for x in MODELES) == ISSUES["legi"]["dont_erreur"] == 23, "erreurs finales")
    verifie(sum(ISSUES[m][k] for m in MODES for k in ("fausses", "hors_format", "vides")) == ZEROS["total"], "zéros")
    for k in ("fausses", "hors_format", "vides"):
        verifie(sum(ISSUES[m][k] for m in MODES) == ZEROS[k], f"zéros {k}")
    verifie(ISSUES["sans"]["vides"] + ISSUES["lean"]["vides"] == VIDES_2048, "vides 2048")
    for k in ("n", "web", "lean", "net"):
        verifie(sum(d[k] for d in DECOMPOSITION) == DECOMPOSITION_TOTAL[k], f"décomposition {k}")
    for d in DECOMPOSITION:
        verifie(d["web"] - d["lean"] == d["net"], f"net {d['cle']}")
    verifie(DECOMPOSITION_TOTAL["net"] == TOTAUX_STRICT["legi"] - TOTAUX_STRICT["lean"] == 56, "écart 56")
    verifie(DECOMPOSITION[1]["net"] + DECOMPOSITION[2]["net"] == 53, "53 quand une seule lettre")
    verifie(DEUX_VALIDES["gains_legi"] - DEUX_VALIDES["gains_lean"] == 3 and round(100 * 3 / 213, 1) == DEUX_VALIDES["ecart"], "deux valides")
    verifie(TOTAUX_FINALE["legi"] - TOTAUX_FINALE["lean"] == SENSIBILITE["avance_legi"], "avance lecture secondaire")
    verifie(GLM_VALIDES["lean"] - GLM_VALIDES["sans"] == LEAN_VS_SANS["dont_glm"], "GLM 15")
    verifie(MODELES[1]["finale"]["lean"] - MODELES[1]["strict"]["lean"] == CLAUDE_REJETEES, "Claude 25")
    for d in DOMAINES:
        verifie(d["legi"] - d["lean"] == d["diff"], f"diff {d['id']}")
    verifie(sum(d["diff"] for d in DOMAINES) == 56, "somme diff domaines")
    verifie(sum(p["sur"] for p in PAIRES) == PAIRES_TOTAL["sur"] == N_PAIRES["total"] * N_MODELES, "paires sur")
    verifie(PAIRES[0]["sur"] == N_PAIRES["modifier"] * N_MODELES and PAIRES[1]["sur"] == N_PAIRES["maintenir"] * N_MODELES, "paires par type")
    attendu = dict(legi_sans=("legi", "sans"), lean_sans=("lean", "sans"), legi_lean=("legi", "lean"))
    for e in ECARTS:
        a, b = attendu[e["cle"]]
        verifie(e["gains"] - e["pertes"] == TOTAUX_STRICT[a] - TOTAUX_STRICT[b], f"gains-pertes {e['cle']}")
        verifie(round(100 * (e["gains"] - e["pertes"]) / N_PAR_MODE, 1) == e["ecart"], f"écart {e['cle']}")
        verifie(e["ic"][0] < e["ecart"] < e["ic"][1], f"IC {e['cle']}")
    verifie(LEAN_VS_SANS["supplement"] == TOTAUX_STRICT["lean"] - TOTAUX_STRICT["sans"] == LEAN_VS_SANS["une_lettre"] + LEAN_VS_SANS["deux_valides_net"], "Lean vs sans aide")
    for k in ("cas", "justes", "fausses", "invalides", "erreur"):
        verifie(sum(t[k] for t in TRACES) == TRACES_TOTAL[k], f"traces {k}")
    for t in TRACES:
        verifie(t["justes"] + t["fausses"] + t["invalides"] == t["cas"], f"trace {t['cle']}")
    verifie(TRACES_TOTAL["invalides"] == ISSUES["legi"]["hors_format"] + ISSUES["legi"]["vides"], "invalides Légifrance")
    verifie(TRACES_EXACTES["verifiables"] == 432 - TRACES[-1]["cas"] and round(100 * 138 / 253, 1) == TRACES_EXACTES["pct"], "versions exactes")
    verifie(TRACES_EXACTES["console_n"] == 138 - TRACES[0]["erreur"] and TRACES_EXACTES["console_verifiables"] == 253 - sum(t["erreur"] for t in TRACES[:-1]), "onglet console")
    verifie(CIBLE_ECHECS["vides"] + CIBLE_ECHECS["hors_format"] == CIBLE_ECHECS["autres"] == TRACES[0]["invalides"], "échecs avec version cible")
    verifie(sum(c["cas"] for c in COMPTEURS) == 432 and sum(c["erreurs"] for c in COMPTEURS) == 23, "compteurs")
    verifie(COMPTEURS[1]["legi"] - COMPTEURS[1]["lean"] == DEPASSEMENTS["net"], "41 succès nets")
    verifie(COMPTEURS[0]["legi"] + COMPTEURS[2]["legi"] == DEPASSEMENTS["reste_legi"] == DEPASSEMENTS["penalite_legi"], "232")
    verifie(COMPTEURS[0]["lean"] + COMPTEURS[2]["lean"] == DEPASSEMENTS["reste_lean"], "217")
    verifie(COMPTEURS[0]["cas"] + COMPTEURS[2]["cas"] == DEPASSEMENTS["reste_n"], "334")
    verifie(abs(sum(x["total"] for x in MODELES) - COUTS_TOTAL["total"]) <= 0.003, "total coûts")
    verifie(abs(sum(x["prevu"] for x in MODELES) - COUTS_TOTAL["prevu"]) <= 0.003, "prévu")
    verifie(abs(sum(x["reprises"] for x in MODELES) - COUTS_TOTAL["reprises"]) <= 0.001, "reprises")
    for x in MODELES:
        verifie(abs(sum(x["cout"].values()) - x["total"]) <= 0.0015, f"total {x['nom']}")
    verifie(round(100 * (COUTS_TOTAL["total"] / COUTS_TOTAL["prevu"] - 1), 1) == COUT_ECART_PCT, "+48,2 %")
    verifie(round(100 * COUTS_TOTAL["legi"] / COUTS_TOTAL["total"]) == COUT_PART_LEGI_PCT, "64 %")
    verifie(round(COUTS_TOTAL["legi"] / COUTS_TOTAL["lean"], 2) == COUT_RATIO_LEGI_LEAN, "3,38")
    verifie(GENERATIONS == N_RESULTATS + REPRISES["tentatives"], "1 341 générations")
    verifie(TOTAUX_STRICT["legi"] - REPRISES["net"] == REPRISES["sans_reprise"] and round(100 * 292 / 432, 1) == REPRISES["sans_reprise_pct"], "292/432")
    verifie(REPRISES["mistral"] + REPRISES["deepseek"] + REPRISES["qwen"] == REPRISES["net"], "14 nettes")
    p = PROPRIETAIRES
    verifie(p["ensemble"] + p["echec_commun"] + p["legi_seul"] + p["lean_seul"] == p["n"], "144 comparaisons")
    verifie(p["ensemble"] + p["legi_seul"] == p["finale"]["legi"] and p["ensemble"] + p["lean_seul"] == p["finale"]["lean"], "142 et 141")
    par_id = {x["id"]: x for x in MODELES}
    for c in COMPROMIS:
        verifie(par_id[c["modele"]]["strict"][c["mode"]] == c["score"] and par_id[c["modele"]]["cout"][c["mode"]] == c["cout"], f"compromis {c['cle']}")
    verifie(round(par_id["gpt"]["cout"]["legi"] - par_id["gpt"]["cout"]["lean"], 3) == GPT["ecart_cout"], "0,458 $")
    verifie(round(100 * (1 - par_id["gpt"]["cout"]["lean"] / par_id["gpt"]["cout"]["legi"]), 1) == GPT["reduction_pct"], "63,7 %")
    if ecarts:
        sys.exit("content/benchmark/droit-lean.json : chiffres incohérents\n  " + "\n  ".join(ecarts))


# ---------------------------------------------------------------- Textes
# Les chiffres entre accolades viennent du fichier de données, par valeurs().

FR = dict(
    lang="fr", locale="fr_FR", in_language="fr-FR",
    route="/benchmark/droit-lean/", autre_route="/en/benchmark/law-lean/",
    hub="/benchmark/", hub_nom="Benchmark",
    site_nom="IA &amp; Santé au Travail",
    og_image="https://www.iasantetravail.com/assets/images/social/site-fr.png?v=c55b0d5c",
    title="Droit de la santé au travail en Lean : les LLM raisonnent-ils mieux ?",
    description="Six modèles d’IA face à 72 cas de droit de la santé au travail : sans aide, avec Légifrance ou avec des modules Lean. Scores, coûts et limites de cette étude pilote.",
    skip="Aller au contenu",
    nav_label="Sommaire de la page", nav_titre="Sur cette page",
    nav=[("methode", "Méthode"), ("limites", "Limites"), ("ecarts", "Écarts"), ("par-modele", "Par modèle"),
         ("sorties", "Réponses rendues"), ("par-domaine", "Par domaine"), ("cout", "Coût"), ("tableau", "Tableau des valeurs")],
    edition_suite="Étude pilote",
    h1="Formaliser le droit de la santé au travail en Lean <span class=\"insecable\">améliore-t-il</span> le raisonnement juridique des modèles de langage&nbsp;?",
    h1_brut="Formaliser le droit de la santé au travail en Lean améliore-t-il le raisonnement juridique des modèles de langage ?",
    auteur="Dr Charles Broutin",
    ouverture=[
        "Six modèles d’IA ont répondu à {n_cas} cas juridiques dans trois conditions&nbsp;: sans aide, avec une recherche sur Légifrance, ou avec six modules Lean fournis en texte. Sans aide, ils rendent la bonne lettre dans {taux_sans} des cas. Avec les modules Lean, {taux_lean}. Avec Légifrance, {taux_legi}.",
        "L’avance de Légifrance sur Lean vient presque entièrement des réponses vides ou hors format&nbsp;: quand les deux conditions rendent une lettre valide, {dv_ecart} point les sépare. Ce pilote ne dit pas encore si le gain de Lean tient à la formalisation ou au simple accès aux règles.",
    ],
    lien_resultats="Voir les résultats du pilote", lien_citation="Données et citation", lien_hub="Tous les benchmarks",
    methode_titre="La méthode",
    methode=[
        "<p><strong>Soixante-douze cas, en {n_paires} paires.</strong> Six domaines du droit de la santé au travail, avec douze cas chacun. Dans une paire, un fait change d’une variante à l’autre. Le corrigé attend alors une décision différente dans {n_modifier} paires, et la même décision dans les {n_maintenir} autres. L’ordre des options est identique au sein d’une paire.</p>",
        "<details class=\"bench-topics\">\n            <summary>Les six domaines</summary>\n            <ul>\n{domaines_li}\n            </ul>\n          </details>",
        "<p><strong>Trois conditions.</strong></p>\n          <ul>\n            <li>Sans aide&nbsp;: le modèle répond seul.</li>\n            <li>Légifrance&nbsp;: il peut lancer une recherche web pour consulter Légifrance, sans y être obligé. Le protocole prévoyait deux recherches au plus.</li>\n            <li>Lean seul&nbsp;: il reçoit en texte six modules écrits en Lean, un langage de preuve où les règles prennent la forme de définitions vérifiables par la machine. Le code n’est pas exécuté.</li>\n          </ul>",
        "<p><strong>Six modèles, une passation chacun.</strong> Deux modèles fermés, GPT-6.1 Sol et Claude Sonnet 5.5, et quatre modèles à poids ouverts, GLM-5.3, Mistral Large 4, DeepSeek V4.1 Flash 1017 et Qwen4-35B-A3B. Chacun traite les {n_cas} cas dans les trois conditions, soit {n_resultats} réponses.</p>",
        "<p><strong>Un critère strict.</strong> La réponse doit se limiter à une lettre, A, B, C ou D. Une lettre fausse, une réponse hors format ou une sortie vide valent zéro. En mode Légifrance, l’absence de réponse finale après la recherche vaut aussi zéro.</p>",
        "<p><strong>Une lecture secondaire.</strong> Elle accepte en plus une lettre isolée sur la dernière ligne de la réponse, éventuellement en gras. Aucune lettre n’est déduite du raisonnement. Cette règle a été fixée après examen des réponses&nbsp;: elle sert d’analyse de sensibilité.</p>",
        "<p><strong>Des intervalles par rééchantillonnage.</strong> Les intervalles à 95&nbsp;% viennent de {n_reech} rééchantillonnages des paires de cas, domaine par domaine. Chaque tirage garde ensemble les deux variantes, les six modèles et les trois conditions.</p>",
    ],
    limites_titre="Les limites de cette étude pilote",
    limites=[
        "Chaque modèle n’a passé l’épreuve qu’une fois. Les intervalles reflètent le choix des cas. La variabilité d’un lancement à l’autre reste inconnue.",
        "Le score strict mêle la décision et la forme de la réponse. Sur {z_total} zéros, {z_vides} sont des sorties vides arrêtées par la limite de longueur. Sans aide et avec Lean, elles ont toutes atteint exactement {plafond} jetons de sortie.",
        "Les conditions n’ont pas eu le même budget. Le plafond de deux recherches a été dépassé dans {dep_n} cas au moins, et le compteur manque pour {dep_inconnus} autres. Les paramètres de recherche différaient selon les modèles. Les scores de Légifrance tiennent aussi compte de {rep_tentatives} reprises&nbsp;: en gardant la première tentative, ce mode aurait obtenu {rep_sans} bonnes réponses sur {n_mode} au lieu de {tot_legi}.",
        "Le mode Lean donne au modèle les règles et leur formalisation en même temps. Sans un contrôle où les mêmes modules seraient fournis en français courant, l’effet propre de la formalisation reste à mesurer.",
        "L’analyse reprend le corrigé du benchmark sans réévaluation juridique des cas. Deux modèles fermés, {n_cas} cas et une seule passation ne suffisent pas à établir un avantage général des modèles fermés.",
    ],
    suite_titre="La prochaine campagne",
    suite_liste=[
        "<strong>Isoler la qualité de la décision.</strong> Fixer à l’avance une règle commune de lecture de la lettre finale. Compter à part le respect du format et les sorties vides. Tester un plafond de sortie plus élevé sur un lot distinct avant de figer les paramètres.",
        "<strong>Rendre le budget comparable.</strong> Limiter la recherche à deux appels dans une boucle pilotée par la console, conserver les résultats transmis et réserver un dernier appel sans outil pour la réponse. Appliquer la même règle de reprise dans les trois conditions.",
        "<strong>Isoler l’apport de Lean.</strong> Ajouter un contrôle&nbsp;: les mêmes six modules en français courant, sans présélection du texte pertinent. Répéter les passations avec un ordre des options équilibré.",
    ],
    suite_hypothese="<strong>Une hypothèse à tester&nbsp;: combiner Lean et Légifrance.</strong> Donner au modèle les six modules Lean et le laisser chercher lui-même les textes pertinents. Ce quatrième mode serait comparé aux trois autres sur les mêmes cas, à budget fixé, en mesurant les erreurs corrigées, les nouvelles erreurs et le surcoût. Des cas inédits comportant des exceptions aideront à départager les configurations déjà proches de 100&nbsp;%.",
    citation_titre="Données et citation",
    citation_ref="Broutin C. <cite>Formaliser le droit de la santé au travail en Lean améliore-t-il le raisonnement juridique des modèles de langage&nbsp;?</cite> Étude pilote. IA &amp; Santé au Travail, 2026.",
    citation_date="Analyse du 12 décembre 2026, calculée sur l’export 3 des passations. Corrigé de la banque {banque}.",
    citation_fichiers="Le premier fichier donne, pour chaque modèle et chaque condition, les bonnes réponses au format strict, la lecture secondaire et le coût des appels. Le second donne les bonnes réponses par domaine. Les cas et leur corrigé ne sont pas publiés.",
    csv_modeles="Résultats par modèle et par condition (CSV)", csv_domaines="Résultats par domaine (CSV)",
    csv_campagne_2="Deuxième campagne : résultats par modèle et par condition (CSV)",
    bib="Télécharger la citation (BibTeX)", ris="Télécharger la citation (RIS)",
    resultats_h2="Résultats du pilote Droit &amp; santé au travail",
    resultats_p="Six modèles, {n_cas} cas et trois conditions, soit {n_resultats} réponses. Analyse du <time datetime=\"2026-12-12\">12 décembre 2026</time>.",
    tuiles=[("Sans aide", "sans"), ("Avec les modules Lean", "lean"), ("Avec Légifrance", "legi")],
    tuile_small="{n} bonnes réponses sur {sur}",
    contexte="Six modèles d’IA devant 72 cas de droit de la santé au travail&nbsp;: sans aide, avec Légifrance ou avec des modules Lean",
    cond=dict(sans="Sans aide", legi="Légifrance", lean="Lean seul"),
    cond_csv=dict(sans="unaided", legi="legifrance", lean="lean"),
    commentaire="Lire le commentaire",
    # --- écarts
    ecarts_h3="Écarts de réussite entre conditions",
    ecarts_legende=("Écart observé", "Intervalle à 95 %"),
    ecarts_aria="Écarts de bonnes réponses entre conditions, en points de pourcentage, avec leur intervalle à 95 %.",
    ecarts_noms=dict(legi_sans="Légifrance − sans aide", lean_sans="Lean seul − sans aide", legi_lean="Légifrance − Lean seul"),
    comparaisons="{n} comparaisons",
    ecarts_groupe="Quand les deux conditions rendent une lettre valide",
    ecarts_axe="Écart de bonnes réponses au format strict, en points de pourcentage",
    ecarts_note="La dernière ligne ne retient que les cas où Légifrance et Lean rendent tous deux une lettre valide. Cette sélection empêche de conclure à l’équivalence.",
    ecarts_tip="{nom} · {ecart} · intervalle à 95 % de {bas} à {haut} · {gains} gains et {pertes} pertes sur {n} comparaisons",
    ecarts_tip_dv="{nom} · {ecart} · intervalle à 95 % de {bas} à {haut} · Légifrance gagne {gains} fois et Lean {pertes} fois sur {n} comparaisons",
    ecarts_com=[
        "Sur les mêmes couples modèle-cas, Légifrance réussit {e0_gains} fois là où le mode sans aide échoue, et l’inverse se produit {e0_pertes} fois. Lean réussit {e1_gains} fois là où le mode sans aide échoue, pour {e1_pertes} cas inverses. Entre Légifrance et Lean, le compte est de {e2_gains} contre {e2_pertes}.",
        "Les échecs techniques comptent dans ces écarts. Sur les {ls_sup} bonnes réponses que Lean ajoute au mode sans aide, {ls_une} viennent de cas où une seule des deux réponses est exploitable. Quand les deux lettres sont valides, soit {ls_n} comparaisons, le gain net est de {ls_net}, dont {ls_glm} pour GLM-5.3.",
    ],
    ecarts_retenir="Les modules Lean font mieux que l’absence d’aide&nbsp;: {e1_ecart}, avec un intervalle à 95&nbsp;% de {e1_bas} à {e1_haut}. Légifrance garde {e2_ecart_nu} points d’avance sur Lean au format strict (de {e2_bas} à {e2_haut}).",
    # --- par modèle
    modeles_h3="Bonnes réponses par modèle et par condition",
    modeles_legende=("Format strict", "Avec la lettre finale acceptée (lecture secondaire)"),
    modeles_caption="Bonnes réponses au format strict sur 72 cas, par modèle et par condition.",
    col_modele="Modèle",
    acces=dict(ferme="modèle fermé", ouvert="poids ouverts"),
    acces_table=dict(ferme="Fermé", ouvert="Ouvert"),
    modeles_axe="Bonnes réponses sur {n_cas} cas. Chaque barre va de 0 à {n_cas}.",
    modeles_note="<sup>†</sup> Les scores de Légifrance tiennent compte de {rep_tentatives} reprises. Le plafond de deux recherches a été dépassé dans {dep_n} cas au moins sur {n_mode}.",
    modeles_tip="{modele} · {cond} · {n} bonnes réponses sur {sur} ({pct})",
    modeles_tip_finale=" · {n} avec la lettre finale acceptée",
    modeles_com=[
        "GPT-6.1 Sol réussit les {n_cas} cas avec Légifrance et {gpt_lean} avec Lean&nbsp;: son seul échec avec Lean est une sortie vide, arrêtée par la limite de longueur. Lean devance Légifrance pour GLM-5.3 ({glm_lean} contre {glm_legi}) et pour Qwen4-35B-A3B ({qwen_lean} contre {qwen_legi}). Légifrance fait nettement mieux pour Mistral Large 4 ({mi_legi} contre {mi_lean}), DeepSeek V4.1 Flash 1017 ({ds_legi} contre {ds_lean}) et Claude Sonnet 5.5 ({claude_legi} contre {claude_lean}).",
        "Claude Sonnet 5.5 obtient {claude_lean} sur {n_cas} avec Lean au format strict. Ses {claude_rej} réponses rejetées se terminent toutes par la bonne lettre&nbsp;: la lecture secondaire le porte à {claude_lean_fin}. Seuls Claude Sonnet 5.5 et GLM-5.3 changent de score avec cette lecture.",
        "Avec elle, l’ensemble des six modèles passe de {tot_sans} à {fin_sans} bonnes réponses sans aide, de {tot_legi} à {fin_legi} avec Légifrance et de {tot_lean} à {fin_lean} avec Lean.",
    ],
    modeles_retenir="Pour les deux modèles fermés, la lecture secondaire ramène l’écart entre Légifrance et Lean à une seule bonne réponse&nbsp;: {prop_legi} contre {prop_lean} sur {prop_n}. Un écart aussi faible ne permet pas de trancher entre les deux approches.",
    # --- réponses rendues
    sorties_h3="Ce que les modèles ont rendu, dans chaque condition",
    sorties_caption="Répartition des 432 réponses de chaque condition : bonnes lettres, lettres fausses, réponses hors format et sorties vides.",
    col_condition="Condition",
    issues=dict(justes="Bonne lettre", fausses="Lettre fausse", hors_format="Hors format", vides="Sortie vide"),
    sorties_axe="Répartition des {n_mode} réponses de chaque condition.",
    sorties_note="Les {legi_vides} sorties vides de Légifrance comprennent {err_total} absences de réponse finale après la recherche&nbsp;: {err_mistral} pour Mistral Large 4 et {err_deepseek} pour DeepSeek V4.1 Flash 1017.",
    sorties_tip="{cond} · {issue} · {n} réponses sur {sur}",
    sorties_com=[
        "Sur {z_total} réponses notées zéro, {z_vides} sont des sorties vides, {z_format} s’écartent du format attendu et {z_fausses} donnent une lettre fausse. Toutes les sorties vides ont été arrêtées par la limite de longueur. Sans aide et avec Lean, elles ont toutes atteint exactement {plafond} jetons de sortie.",
        "Quand une lettre valide est rendue, elle est juste {v_sans} sans aide, {v_legi} avec Légifrance et {v_lean} avec Lean.",
        "Sur les mêmes couples modèle-cas, Légifrance et Lean rendent tous deux une lettre valide {dv_n} fois. Légifrance donne alors {dv_web} bonnes réponses et Lean {dv_lean}. L’écart est de {dv_ecart} point, avec un intervalle à 95&nbsp;% de {dv_bas} à {dv_haut}.",
        "Avec la lecture secondaire, les deux conclusions sont lisibles dans {sens_n} comparaisons&nbsp;: Légifrance et Lean y obtiennent chacun {sens_score} bonnes réponses. Sur les {n_mode} comparaisons, Légifrance garde {sens_avance} réussites d’avance.",
    ],
    sorties_retenir="Des {dec_net} bonnes réponses qui séparent Légifrance et Lean, {dec_une} viennent de cas où une seule des deux conditions rend une lettre valide.",
    fois_sur="{a} fois sur {b}",
    # --- par domaine
    domaines_h3="Bonnes réponses par domaine",
    domaines_caption="Bonnes réponses au format strict sur 72, par domaine et par condition, et écart entre Légifrance et Lean.",
    col_domaine="Domaine", col_ecart="Écart", col_ecart_titre="Légifrance moins Lean",
    domaines=dict(reprise="Examen de reprise", mp_tableau="Maladies sur tableau", mp_hors="Maladies hors tableau",
                  salaire="Salaire après inaptitude", preconisations="Réponse aux préconisations", secret="Secret médical et contestation"),
    domaines_csv=dict(reprise="Return-to-work examination", mp_tableau="Occupational diseases listed in the tables",
                      mp_hors="Occupational diseases outside the tables", salaire="Pay after unfitness for work",
                      preconisations="Response to recommendations", secret="Medical confidentiality and appeals"),
    domaines_axe="Bonnes réponses sur {n_cas}, soit 12 cas pour chacun des {n_modeles} modèles. Écart&nbsp;: Légifrance moins Lean.",
    domaines_tip="{domaine} · {cond} · {n} bonnes réponses sur {sur}",
    domaines_com=[
        "Légifrance gagne le plus sur l’examen de reprise&nbsp;: {rp_legi} bonnes réponses, soit {rp_diff} de plus que Lean et {rp_gain} de plus que le mode sans aide. Lean devance Légifrance de deux réponses sur les maladies hors tableau. Cet avantage disparaît quand on exige les deux variantes justes&nbsp;: {mph_lean} paires contre {mph_legi}.",
        "Une paire compte quand le même modèle réussit ses deux variantes dans la même condition. C’est le cas de {pt_sans} paires sur {pt_sur} sans aide, de {pt_lean} avec Lean et de {pt_legi} avec Légifrance.",
    ],
    domaines_retenir="Dans les {n_modifier} paires où le fait modifié change la décision attendue, les modèles réussissent les deux variantes {pm_sans} fois sur {pm_sur} sans aide, {pm_lean} fois avec Lean et {pm_legi} fois avec Légifrance.",
    # --- coût
    cout_h3="Coût des appels par modèle et par condition",
    cout_caption="Coût des appels pour les 72 cas, en dollars, par modèle et par condition.",
    cout_axe="Coût des appels pour les {n_cas} cas, en dollars. Chaque barre va de 0 à 2&nbsp;$.",
    cout_note="<sup>†</sup> Le coût de Légifrance comprend les tentatives remplacées&nbsp;: {rep_mistral} pour Mistral Large 4, {rep_deepseek} pour DeepSeek V4.1 Flash 1017 et {rep_qwen} pour Qwen4-35B-A3B.",
    cout_tip="{modele} · {cond} · {cout} pour les {sur} cas · {n} bonnes réponses",
    cout_com=[
        "Les appels ont coûté {c_total} au total, contre une estimation initiale de {c_prevu}. Légifrance représente {c_part}&nbsp;% de ce coût et revient à {c_ratio} fois le prix de Lean.",
        "Une bonne réponse coûte {ps_lean} centime avec Lean, {ps_sans} sans aide et {ps_legi} avec Légifrance. Ce calcul inclut les échecs et les tentatives remplacées. Le temps de préparation et de maintenance du corpus Lean n’est pas chiffré.",
        "Trois configurations ressortent selon l’objectif&nbsp;:",
    ],
    compromis=dict(precision="précision maximale observée", cout="coût réduit, sans recherche web", ouvert="meilleur score à poids ouverts"),
    compromis_li="{objectif}&nbsp;: {modele} avec {cond}, {score} sur {sur} pour {cout}",
    compromis_cond=dict(legi="Légifrance", lean="Lean"),
    cout_retenir="Chez GPT-6.1 Sol, Lean réduit le coût des appels de {gpt_red}&nbsp;% par rapport à Légifrance, pour une bonne réponse de moins.",
    # --- annexes
    annexes_h3="Données et méthode",
    t_valeurs="Tableau des valeurs",
    t_valeurs_aria="Valeurs détaillées par modèle",
    t_valeurs_caption="Bonnes réponses par modèle au format strict et avec la lecture secondaire, et erreurs finales en mode Légifrance.",
    th_acces="Accès", th_strict="Format strict, sur {n_cas}", th_finale="Lecture secondaire, sur {n_cas}", th_erreurs="Erreurs finales Légifrance",
    t_valeurs_total="Les six modèles, sur {n_mode}",
    t_valeurs_note="Lecture secondaire&nbsp;: une lettre isolée sur la dernière ligne est acceptée. Erreur finale&nbsp;: absence de réponse finale après la recherche, notée zéro.",
    t_reponses="Réponses rendues et comparaison cas par cas",
    t_reponses_aria="Réponses rendues par condition",
    t_issues_h4="Issue des {n_mode} réponses de chaque condition",
    th_issues=("Bonnes lettres", "Lettres fausses", "Hors format", "Sorties vides", "dont erreur finale", "Justes sur valides"),
    t_dec_h4="Légifrance et Lean, pour le même modèle et le même cas",
    th_dec=("Situation", "Nombre", "Justes avec Légifrance", "Justes avec Lean", "Écart net"),
    dec=dict(deux="Deux lettres valides", legi_seul="Lettre valide avec Légifrance seulement", lean_seul="Lettre valide avec Lean seulement", aucune="Aucune lettre valide"),
    ensemble="Ensemble",
    t_paires="Paires de cas et écarts appariés",
    t_paires_aria="Paires de cas réussies et écarts appariés",
    t_paires_h4="Paires dont les deux variantes sont réussies par le même modèle",
    th_paires="Paires × modèles",
    paires=dict(modifier="Décision à modifier", maintenir="Décision à maintenir"),
    paires_total="Deux variantes justes",
    t_ecarts_h4="Écarts appariés de réussite, sur {n_mode} comparaisons",
    th_ecarts=("Comparaison", "Gains", "Pertes", "Écart", "Intervalle à 95 %"),
    t_ecarts_note="Un gain est un succès de la première condition face à un zéro de la seconde, sur le même cas et pour le même modèle.",
    de_a="de {a} à {b}",
    t_recherche="Recherche sur Légifrance&nbsp;: traces et plafond",
    t_recherche_aria="Traces de recherche et compteur d’exécutions en mode Légifrance",
    t_traces_h4="Vérification des sources, appels en erreur compris",
    th_traces=("Trace la plus précise", "Cas", "Justes", "Fausses", "Invalides", "dont erreur finale"),
    traces=dict(cible="Version cible identifiée", autre_version="Autre version du même texte", extrait="Extrait concordant seul", non_reperee="Cible non repérée", inverifiable="Invérifiable"),
    total="Total",
    t_traces_notes=[
        "Fausse&nbsp;: lettre valide mais fausse. Invalide&nbsp;: sortie vide ou hors format. Une référence exacte exige l’identifiant Légifrance de la version cible dans une adresse transmise par l’API. Une trace absente ou contradictoire reste invérifiable. La présence d’un lien ne prouve ni la lecture ni l’utilisation du texte.",
        "La version exacte est identifiée dans {tr_n} des {tr_verif} dossiers vérifiables ({tr_pct}). Un seul choix valide est faux alors que la version cible figure parmi les sources. Les {ce_autres} autres échecs sont {ce_vides} sorties vides et {ce_format} réponses hors format.",
    ],
    t_compteurs_h4="Le plafond de deux recherches a-t-il été respecté&nbsp;?",
    th_compteurs=("Compteur du mode Légifrance", "Cas", "Justes sans aide", "Justes avec Légifrance", "Justes avec Lean", "Erreurs finales"),
    compteurs=dict(une_deux="Une ou deux exécutions", plus_deux="Plus de deux exécutions", indisponible="Compteur indisponible"),
    t_compteurs_notes=[
        "Les trois colonnes de bonnes réponses portent sur les mêmes couples modèle-cas. La limite initiale s’appliquait à quatre modèles&nbsp;; GPT-6.1 Sol et Claude Sonnet 5.5 disposaient en plus d’une seconde limite. Des dépassements persistent dans les deux configurations.",
        "Les {dep_n} dépassements observés regroupent {dep_net} des {dec_net} bonnes réponses d’avance de Légifrance sur Lean. Mistral Large 4 y obtient ses {dep_mistral} bonnes réponses et atteint {dep_max} exécutions sur un cas.",
        "Si tout dépassement constaté valait zéro, Légifrance passerait de {tot_legi} à {dep_pen} bonnes réponses sur {n_mode}, derrière Lean ({tot_lean}). Cette pénalité hypothétique ne prédit pas ce que les modèles auraient répondu avec une limite réellement bloquante.",
    ],
    t_cout="Coût des appels",
    t_cout_aria="Coût des appels par modèle et par condition",
    t_couts_h4="Coût par modèle, en dollars",
    th_couts=("Sans aide", "Légifrance", "Lean seul", "dont reprises", "Total", "Estimation initiale"),
    t_succes_h4="Coût d’une bonne réponse",
    th_succes=("Condition", "Bonnes réponses", "Coût total", "Coût par bonne réponse", "Durée médiane"),
    t_cout_notes=[
        "Les coûts sont ceux renvoyés par l’API pour {gen} générations. Les sommes utilisent les valeurs non arrondies. Les reprises sont comptées dans la colonne Légifrance. L’estimation initiale reposait sur {jetons} jetons de sortie par appel. La durée médiane est celle de la dernière tentative de chaque cas.",
        "Les {rep_tentatives} tentatives remplacées concernent {rep_couples} couples modèle-cas. Elles apportent {rep_net} bonnes réponses nettes à Légifrance&nbsp;: {rep_n_mistral} pour Mistral Large 4, {rep_n_deepseek} pour DeepSeek V4.1 Flash 1017 et {rep_n_qwen} pour Qwen4-35B-A3B.",
    ],
    # --- formats
    pt="pt", pts="pts", cents="¢", secondes="s",
    # --- JSON-LD
    dataset_nom="Droit & santé au travail, étude pilote – Six modèles d’IA sans aide, avec Légifrance ou avec des modules Lean",
    dataset_alt="Droit & santé au travail",
    dataset_description="Cette étude pilote en français porte sur 72 cas de droit de la santé au travail, organisés en 36 paires et soumis à six modèles d’IA dans trois conditions : sans aide, avec une recherche sur Légifrance ou avec six modules Lean fournis en texte. Les fichiers donnent les bonnes réponses par modèle, par condition et par domaine, ainsi que le coût des appels. Les cas et leur corrigé ne sont pas publiés.",
    dl_modeles="Résultats par modèle et par condition", dl_domaines="Résultats par domaine et par condition",
    dl_campagne_2="Deuxième campagne : résultats par modèle et par condition",
    mesure="Chaque réponse est comparée au corrigé au format strict : une lettre seule, A, B, C ou D. Une lecture secondaire accepte une lettre isolée en dernière ligne.",
    variables=["Bonnes réponses au format strict (nombre et %)", "Bonnes réponses avec la lecture secondaire (nombre)", "Coût des appels (USD)"],
)

EN = dict(
    lang="en", locale="en_GB", in_language="en-GB",
    route="/en/benchmark/law-lean/", autre_route="/benchmark/droit-lean/",
    hub="/en/benchmark/", hub_nom="Benchmarks",
    site_nom="AI &amp; Occupational Health",
    og_image="https://www.iasantetravail.com/assets/images/social/site-en.png",
    title="Does formalising occupational health law in Lean help LLMs?",
    description="Six AI models answered 72 French occupational health law cases unaided, with Légifrance search or with Lean modules. Pilot scores, costs and limitations.",
    skip="Skip to content",
    nav_label="Page contents", nav_titre="On this page",
    nav=[("methode", "Methods"), ("limites", "Limitations"), ("ecarts", "Differences"), ("par-modele", "By model"),
         ("sorties", "Responses"), ("par-domaine", "By area"), ("cout", "Cost"), ("tableau", "Results table")],
    edition_suite="Pilot study",
    h1="Does formalising occupational health law in Lean make large language models more accurate at legal reasoning?",
    h1_brut="Does formalising occupational health law in Lean make large language models more accurate at legal reasoning?",
    auteur="Dr Charles Broutin",
    ouverture=[
        "Six AI models answered {n_cas} cases in French law under three conditions: unaided, with a Légifrance search, or with six Lean modules supplied as text. Unaided, they returned the correct letter in {taux_sans} of cases. With the Lean modules, {taux_lean}. With Légifrance, {taux_legi}.",
        "Légifrance’s lead over Lean comes almost entirely from empty or off-format responses. When both conditions returned a valid letter, the gap was {dv_ecart} points. This pilot cannot yet tell whether Lean’s gain comes from formalisation or simply from having the rules to hand.",
    ],
    lien_resultats="View pilot results", lien_citation="Data and citation", lien_hub="All benchmarks",
    methode_titre="Methods",
    methode=[
        "<p><strong>Seventy-two cases in {n_paires} pairs.</strong> Six areas of French occupational health law, with twelve cases each. Within a pair, one fact changes between the two variants. The answer key then expects a different decision in {n_modifier} pairs and the same decision in the other {n_maintenir}. The options appear in the same order within a pair.</p>",
        "<details class=\"bench-topics\">\n            <summary>The six areas</summary>\n            <ul>\n{domaines_li}\n            </ul>\n          </details>",
        "<p><strong>Three conditions.</strong></p>\n          <ul>\n            <li>Unaided: the model answers alone.</li>\n            <li>Légifrance: the model may run a web search to consult Légifrance, the official French legal database, but does not have to. The protocol allowed two searches at most.</li>\n            <li>Lean only: the model receives, as text, six modules written in Lean, a proof language in which rules take the form of machine-checkable definitions. The code is not executed.</li>\n          </ul>",
        "<p><strong>Six models, one run each.</strong> Two closed models, GPT-6.1 Sol and Claude Sonnet 5.5, and four open-weight models, GLM-5.3, Mistral Large 4, DeepSeek V4.1 Flash 1017 and Qwen4-35B-A3B. Each model answered all {n_cas} cases under the three conditions, giving {n_resultats} responses.</p>",
        "<p><strong>A strict criterion.</strong> The response must consist of a single letter: A, B, C or D. A wrong letter, an off-format response or an empty output scores zero. Under Légifrance, a search that ends without a final answer also scores zero.</p>",
        "<p><strong>A secondary reading.</strong> It also accepts a letter standing alone on the last line of the response, in bold or plain. No letter is inferred from the reasoning. This rule was set after the responses had been examined and serves as a sensitivity analysis.</p>",
        "<p><strong>Resampled intervals.</strong> The 95% intervals come from {n_reech} resamples of case pairs, drawn within each area. Each draw keeps the two variants, the six models and the three conditions together.</p>",
    ],
    limites_titre="Limitations of this pilot",
    limites=[
        "Each model ran once. The intervals reflect the choice of cases. Run-to-run variability remains unknown.",
        "The strict score mixes the decision with the form of the response. Of {z_total} zero scores, {z_vides} were empty outputs cut off by the length limit. Unaided and with Lean, they all reached exactly {plafond} output tokens.",
        "The conditions did not have the same budget. The two-search cap was exceeded in at least {dep_n} cases, and the counter is missing for another {dep_inconnus}. Search settings differed between models. Légifrance scores also reflect {rep_tentatives} retries: keeping the first attempt, this condition would have scored {rep_sans} correct answers out of {n_mode} instead of {tot_legi}.",
        "The Lean condition gives the model the rules and their formalisation at once. Without a control supplying the same modules in plain French, the specific effect of formalisation has yet to be measured.",
        "The analysis uses the benchmark’s answer key without a fresh legal review of the cases. Two closed models, {n_cas} cases and a single run are too few to establish a general advantage for closed models.",
    ],
    suite_titre="The next campaign",
    suite_liste=[
        "<strong>Isolate the quality of the decision.</strong> Set a common rule for reading the final letter in advance. Count format compliance and empty outputs separately. Test a higher output cap on a separate batch before freezing the settings.",
        "<strong>Make budgets comparable.</strong> Limit search to two calls in a loop driven by the console, keep the results passed to the model and reserve a last call without tools for the answer. Apply the same retry rule in all three conditions.",
        "<strong>Isolate what Lean adds.</strong> Add a control: the same six modules in plain French, without preselecting the relevant text. Repeat the runs with a balanced order of options.",
    ],
    suite_hypothese="<strong>A hypothesis to test: combining Lean and Légifrance.</strong> Give the model the six Lean modules and let it search for the relevant texts itself. This fourth condition would be compared with the other three on the same cases, at a fixed budget, measuring corrected errors, new errors and extra cost. New cases involving exceptions will help separate configurations already close to 100%.",
    citation_titre="Data and citation",
    citation_ref="Broutin C. <cite>Does formalising occupational health law in Lean make large language models more accurate at legal reasoning?</cite> Pilot study. IA &amp; Santé au Travail, 2026.",
    citation_date="Analysis dated 12 December 2026, computed on the third export of the runs. Answer key from bank {banque}.",
    citation_fichiers="The first file gives, for each model and condition, the correct answers under the strict format, the secondary reading and the cost of the calls. The second gives correct answers by area of law. The cases and their answer key are not published.",
    csv_modeles="Results by model and condition (CSV)", csv_domaines="Results by area of law (CSV)",
    csv_campagne_2="Second campaign: results by model and condition (CSV, French labels)",
    bib="Download citation (BibTeX)", ris="Download citation (RIS)",
    resultats_h2="Occupational health law pilot results",
    resultats_p="Six models, {n_cas} cases and three conditions, giving {n_resultats} responses. Analysis dated <time datetime=\"2026-12-12\">12 December 2026</time>.",
    tuiles=[("Unaided", "sans"), ("With the Lean modules", "lean"), ("With Légifrance", "legi")],
    tuile_small="{n} correct answers out of {sur}",
    contexte="Six AI models on 72 French occupational health law cases: unaided, with Légifrance or with Lean modules",
    cond=dict(sans="Unaided", legi="Légifrance", lean="Lean only"),
    cond_csv=dict(sans="unaided", legi="legifrance", lean="lean"),
    commentaire="Interpretation",
    ecarts_h3="Differences in success rates between conditions",
    ecarts_legende=("Observed difference", "95% interval"),
    ecarts_aria="Differences in correct answers between conditions, in percentage points, with their 95% intervals.",
    ecarts_noms=dict(legi_sans="Légifrance − unaided", lean_sans="Lean only − unaided", legi_lean="Légifrance − Lean only"),
    comparaisons="{n} comparisons",
    ecarts_groupe="When both conditions returned a valid letter",
    ecarts_axe="Difference in correct answers under the strict format, in percentage points",
    ecarts_note="The last row keeps only the cases where Légifrance and Lean both returned a valid letter. This selection rules out any conclusion of equivalence.",
    ecarts_tip="{nom} · {ecart} · 95% interval from {bas} to {haut} · {gains} gains and {pertes} losses across {n} comparisons",
    ecarts_tip_dv="{nom} · {ecart} · 95% interval from {bas} to {haut} · Légifrance ahead {gains} times and Lean {pertes} times across {n} comparisons",
    ecarts_com=[
        "On the same model–case pairs, Légifrance succeeded {e0_gains} times where the unaided condition failed, and the reverse happened {e0_pertes} times. Lean succeeded {e1_gains} times where the unaided condition failed, against {e1_pertes} reverse cases. Between Légifrance and Lean, the count was {e2_gains} against {e2_pertes}.",
        "Technical failures count in these differences. Of the {ls_sup} correct answers Lean added over the unaided condition, {ls_une} came from cases where only one of the two responses was usable. Where both letters were valid, in {ls_n} comparisons, the net gain was {ls_net}, including {ls_glm} for GLM-5.3.",
    ],
    ecarts_retenir="The Lean modules did better than no aid: {e1_ecart}, with a 95% interval from {e1_bas} to {e1_haut}. Légifrance kept a {e2_ecart_nu}-point lead over Lean under the strict format (from {e2_bas} to {e2_haut}).",
    modeles_h3="Correct answers by model and condition",
    modeles_legende=("Strict format", "With the final letter accepted (secondary reading)"),
    modeles_caption="Correct answers under the strict format out of 72 cases, by model and condition.",
    col_modele="Model",
    acces=dict(ferme="closed model", ouvert="open weights"),
    acces_table=dict(ferme="Closed", ouvert="Open"),
    modeles_axe="Correct answers out of {n_cas} cases. Each bar runs from 0 to {n_cas}.",
    modeles_note="<sup>†</sup> Légifrance scores reflect {rep_tentatives} retries. The two-search cap was exceeded in at least {dep_n} of {n_mode} cases.",
    modeles_tip="{modele} · {cond} · {n} correct answers out of {sur} ({pct})",
    modeles_tip_finale=" · {n} with the final letter accepted",
    modeles_com=[
        "GPT-6.1 Sol answered all {n_cas} cases correctly with Légifrance and {gpt_lean} with Lean: its only failure with Lean was an empty output cut off by the length limit. Lean came ahead of Légifrance for GLM-5.3 ({glm_lean} against {glm_legi}) and for Qwen4-35B-A3B ({qwen_lean} against {qwen_legi}). Légifrance did clearly better for Mistral Large 4 ({mi_legi} against {mi_lean}), DeepSeek V4.1 Flash 1017 ({ds_legi} against {ds_lean}) and Claude Sonnet 5.5 ({claude_legi} against {claude_lean}).",
        "Claude Sonnet 5.5 scored {claude_lean} out of {n_cas} with Lean under the strict format. All {claude_rej} of its rejected responses ended with the correct letter: the secondary reading takes it to {claude_lean_fin}. Only Claude Sonnet 5.5 and GLM-5.3 change score under this reading.",
        "With it, the six models together go from {tot_sans} to {fin_sans} correct answers unaided, from {tot_legi} to {fin_legi} with Légifrance and from {tot_lean} to {fin_lean} with Lean.",
    ],
    modeles_retenir="For the two closed models, the secondary reading narrows the gap between Légifrance and Lean to a single correct answer: {prop_legi} against {prop_lean} out of {prop_n}. A gap this small cannot settle which approach is better.",
    sorties_h3="What the models returned under each condition",
    sorties_caption="Breakdown of the 432 responses under each condition: correct letters, wrong letters, off-format responses and empty outputs.",
    col_condition="Condition",
    issues=dict(justes="Correct letter", fausses="Wrong letter", hors_format="Off-format", vides="Empty output"),
    sorties_axe="Breakdown of the {n_mode} responses under each condition.",
    sorties_note="Légifrance’s {legi_vides} empty outputs include {err_total} searches that ended without a final answer: {err_mistral} for Mistral Large 4 and {err_deepseek} for DeepSeek V4.1 Flash 1017.",
    sorties_tip="{cond} · {issue} · {n} responses out of {sur}",
    sorties_com=[
        "Of {z_total} responses scoring zero, {z_vides} were empty outputs, {z_format} departed from the expected format and {z_fausses} gave a wrong letter. Every empty output was cut off by the length limit. Unaided and with Lean, they all reached exactly {plafond} output tokens.",
        "When a valid letter was returned, it was correct {v_sans} unaided, {v_legi} with Légifrance and {v_lean} with Lean.",
        "On the same model–case pairs, Légifrance and Lean both returned a valid letter {dv_n} times. Légifrance then gave {dv_web} correct answers and Lean {dv_lean}. The gap is {dv_ecart} points, with a 95% interval from {dv_bas} to {dv_haut}.",
        "Under the secondary reading, both conclusions are readable in {sens_n} comparisons: Légifrance and Lean each give {sens_score} correct answers there. Across all {n_mode} comparisons, Légifrance keeps a lead of {sens_avance}.",
    ],
    sorties_retenir="Of the {dec_net} correct answers separating Légifrance from Lean, {dec_une} come from cases where only one of the two conditions returned a valid letter.",
    fois_sur="{a} times out of {b}",
    domaines_h3="Correct answers by area of law",
    domaines_caption="Correct answers under the strict format out of 72, by area of law and condition, and the gap between Légifrance and Lean.",
    col_domaine="Area of law", col_ecart="Gap", col_ecart_titre="Légifrance minus Lean",
    domaines=dict(reprise="Return-to-work examination", mp_tableau="Occupational diseases listed in the tables",
                  mp_hors="Occupational diseases outside the tables", salaire="Pay after unfitness for work",
                  preconisations="Response to recommendations", secret="Medical confidentiality and appeals"),
    domaines_csv=dict(reprise="Return-to-work examination", mp_tableau="Occupational diseases listed in the tables",
                      mp_hors="Occupational diseases outside the tables", salaire="Pay after unfitness for work",
                      preconisations="Response to recommendations", secret="Medical confidentiality and appeals"),
    domaines_axe="Correct answers out of {n_cas}, that is 12 cases for each of the {n_modeles} models. Gap: Légifrance minus Lean.",
    domaines_tip="{domaine} · {cond} · {n} correct answers out of {sur}",
    domaines_com=[
        "Légifrance gained most on the return-to-work examination: {rp_legi} correct answers, {rp_diff} more than Lean and {rp_gain} more than the unaided condition. Lean led Légifrance by two answers on occupational diseases outside the tables. That lead disappears when both variants must be correct: {mph_lean} pairs against {mph_legi}.",
        "A pair counts when the same model gets both variants right under the same condition. That was the case for {pt_sans} pairs out of {pt_sur} unaided, {pt_lean} with Lean and {pt_legi} with Légifrance.",
    ],
    domaines_retenir="In the {n_modifier} pairs where the changed fact alters the expected decision, models got both variants right {pm_sans} times out of {pm_sur} unaided, {pm_lean} times with Lean and {pm_legi} times with Légifrance.",
    cout_h3="Cost of the calls by model and condition",
    cout_caption="Cost of the calls for the 72 cases, in US dollars, by model and condition.",
    cout_axe="Cost of the calls for the {n_cas} cases, in US dollars. Each bar runs from $0 to $2.",
    cout_note="<sup>†</sup> The Légifrance cost includes replaced attempts: {rep_mistral} for Mistral Large 4, {rep_deepseek} for DeepSeek V4.1 Flash 1017 and {rep_qwen} for Qwen4-35B-A3B.",
    cout_tip="{modele} · {cond} · {cout} for the {sur} cases · {n} correct answers",
    cout_com=[
        "The calls cost {c_total} in total, against an initial estimate of {c_prevu}. Légifrance accounts for {c_part}% of that cost and comes to {c_ratio} times the price of Lean.",
        "A correct answer cost {ps_lean} cents with Lean, {ps_sans} unaided and {ps_legi} with Légifrance. This figure includes failures and replaced attempts. The time spent preparing and maintaining the Lean corpus is not costed.",
        "Three configurations stand out, depending on the aim:",
    ],
    compromis=dict(precision="highest observed accuracy", cout="lower cost, no web search", ouvert="best open-weight score"),
    compromis_li="{objectif}: {modele} with {cond}, {score} out of {sur} for {cout}",
    compromis_cond=dict(legi="Légifrance", lean="Lean"),
    cout_retenir="For GPT-6.1 Sol, Lean cut the cost of the calls by {gpt_red}% compared with Légifrance, for one fewer correct answer.",
    annexes_h3="Data and methods",
    t_valeurs="Results table",
    t_valeurs_aria="Detailed values by model",
    t_valeurs_caption="Correct answers by model under the strict format and the secondary reading, and final errors under Légifrance.",
    th_acces="Access", th_strict="Strict format, out of {n_cas}", th_finale="Secondary reading, out of {n_cas}", th_erreurs="Final errors, Légifrance",
    t_valeurs_total="All six models, out of {n_mode}",
    t_valeurs_note="Secondary reading: a letter standing alone on the last line is accepted. Final error: a search that ended without a final answer, scored zero.",
    t_reponses="Responses returned and case-by-case comparison",
    t_reponses_aria="Responses returned by condition",
    t_issues_h4="Outcome of the {n_mode} responses under each condition",
    th_issues=("Correct letters", "Wrong letters", "Off-format", "Empty outputs", "of which final errors", "Correct out of valid"),
    t_dec_h4="Légifrance and Lean, for the same model and the same case",
    th_dec=("Situation", "Number", "Correct with Légifrance", "Correct with Lean", "Net gap"),
    dec=dict(deux="Two valid letters", legi_seul="Valid letter with Légifrance only", lean_seul="Valid letter with Lean only", aucune="No valid letter"),
    ensemble="All",
    t_paires="Case pairs and paired differences",
    t_paires_aria="Case pairs answered correctly and paired differences",
    t_paires_h4="Pairs where the same model got both variants right",
    th_paires="Pairs × models",
    paires=dict(modifier="Decision changes", maintenir="Decision stays the same"),
    paires_total="Both variants correct",
    t_ecarts_h4="Paired differences in success, across {n_mode} comparisons",
    th_ecarts=("Comparison", "Gains", "Losses", "Difference", "95% interval"),
    t_ecarts_note="A gain is a success for the first condition against a zero for the second, on the same case and for the same model.",
    de_a="{a} to {b}",
    t_recherche="Légifrance search: traces and cap",
    t_recherche_aria="Search traces and execution counter under Légifrance",
    t_traces_h4="Source verification, including calls that ended in error",
    th_traces=("Most precise trace", "Cases", "Correct", "Wrong", "Invalid", "of which final errors"),
    traces=dict(cible="Target version identified", autre_version="Another version of the same text", extrait="Matching excerpt only", non_reperee="Target not found", inverifiable="Unverifiable"),
    total="Total",
    t_traces_notes=[
        "Wrong: a valid but wrong letter. Invalid: an empty or off-format output. An exact reference requires the Légifrance identifier of the target version in a URL passed by the API. A missing or contradictory trace remains unverifiable. The presence of a link proves neither that the text was read nor that it was used.",
        "The exact version was identified in {tr_n} of the {tr_verif} verifiable records ({tr_pct}). Only one valid choice was wrong although the target version was among the sources. The other {ce_autres} failures were {ce_vides} empty outputs and {ce_format} off-format responses.",
    ],
    t_compteurs_h4="Was the two-search cap respected?",
    th_compteurs=("Légifrance execution counter", "Cases", "Correct unaided", "Correct with Légifrance", "Correct with Lean", "Final errors"),
    compteurs=dict(une_deux="One or two executions", plus_deux="More than two executions", indisponible="Counter unavailable"),
    t_compteurs_notes=[
        "The three columns of correct answers cover the same model–case pairs. The initial limit applied to four models; GPT-6.1 Sol and Claude Sonnet 5.5 also had a second limit. Overruns persisted in both configurations.",
        "The {dep_n} observed overruns account for {dep_net} of Légifrance’s {dec_net}-answer lead over Lean. Mistral Large 4 obtained all {dep_mistral} of its correct answers there and reached {dep_max} executions on one case.",
        "If every observed overrun scored zero, Légifrance would fall from {tot_legi} to {dep_pen} correct answers out of {n_mode}, behind Lean ({tot_lean}). This hypothetical penalty does not predict what the models would have answered under a truly binding limit.",
    ],
    t_cout="Cost of the calls",
    t_cout_aria="Cost of the calls by model and condition",
    t_couts_h4="Cost by model, in US dollars",
    th_couts=("Unaided", "Légifrance", "Lean only", "of which retries", "Total", "Initial estimate"),
    t_succes_h4="Cost of a correct answer",
    th_succes=("Condition", "Correct answers", "Total cost", "Cost per correct answer", "Median duration"),
    t_cout_notes=[
        "Costs are those returned by the API for {gen} generations. Sums use unrounded values. Retries are counted in the Légifrance column. The initial estimate assumed {jetons} output tokens per call. The median duration is that of the last attempt for each case.",
        "The {rep_tentatives} replaced attempts concern {rep_couples} model–case pairs. They brought Légifrance {rep_net} net correct answers: {rep_n_mistral} for Mistral Large 4, {rep_n_deepseek} for DeepSeek V4.1 Flash 1017 and {rep_n_qwen} for Qwen4-35B-A3B.",
    ],
    pt="pts", pts="pts", cents="¢", secondes="s",
    dataset_nom="Occupational health law pilot – Six AI models unaided, with Légifrance search or with Lean modules",
    dataset_alt="Droit & santé au travail",
    dataset_description="This French-language pilot covers 72 occupational health law cases, arranged in 36 pairs and put to six AI models under three conditions: unaided, with a Légifrance search or with six Lean modules supplied as text. Files report correct answers by model, condition and area of law, and the cost of the calls. The cases and their answer key are not published.",
    dl_modeles="Results by model and condition", dl_domaines="Results by area of law and condition",
    dl_campagne_2="Second campaign: results by model and condition",
    mesure="Each response is compared with the answer key under a strict format: a single letter, A, B, C or D. A secondary reading accepts a letter standing alone on the last line.",
    variables=["Correct answers under the strict format (count and %)", "Correct answers under the secondary reading (count)", "Cost of the calls (USD)"],
)


# ---------------------------------------------------------------- Pages

SITE = "https://www.iasantetravail.com"
FR_DIR = "benchmark/droit-lean"
EN_DIR = "en/benchmark/law-lean"
CSV_MODELES = "droit-lean-pilote-modeles.csv"
CSV_DOMAINES = "droit-lean-pilote-domaines.csv"
CSV_CAMPAGNE_2 = "droit-lean-campagne-2-modeles.csv"  # écrit par scripts/build-droit-lean-campagne-2.py
BIB = "droit-lean-pilote.bib"
RIS = "droit-lean-pilote.ris"
COUT_MAX = 2.0          # étendue commune des barres de coût, en dollars
ECART_MIN, ECART_MAX = -5, 40
PAR_ID = {m["id"]: m for m in MODELES}
MOINS = "−"


class Formats:
    def __init__(self, lang):
        self.fr = lang == "fr"

    def nombre(self, x, d=1):
        s = f"{x:.{d}f}"
        return s.replace(".", ",") if self.fr else s

    def entier(self, n):
        s = f"{n:,}"
        return s.replace(",", "&nbsp;") if self.fr else s

    def pct(self, x, d=1):
        return self.nombre(x, d) + ("&nbsp;%" if self.fr else "%")

    def usd(self, x, d=3):
        return (self.nombre(x, d) + "&nbsp;$") if self.fr else ("$" + self.nombre(x, d))

    def signe(self, x, d=1):
        return ("+" if x > 0 else MOINS if x < 0 else "") + self.nombre(abs(x), d)

    def signe_entier(self, n):
        return ("+" if n > 0 else MOINS if n < 0 else "") + str(abs(n))

    def points(self, x, T):
        unite = T["pt"] if abs(x) < 2 else T["pts"]
        return f"{self.signe(x)}&nbsp;{unite}"


def valeurs(T):
    """Tout ce que les textes citent, pris dans donnees.py."""
    F = Formats(T["lang"])
    e = {x["cle"]: x for x in ECARTS}
    dec = {x["cle"]: x for x in DECOMPOSITION}
    paires = {x["cle"]: x for x in PAIRES}
    dom = {x["id"]: x for x in DOMAINES}
    v = dict(
        n_cas=N_CAS, n_modeles=N_MODELES, n_mode=N_PAR_MODE, n_resultats=F.entier(N_RESULTATS),
        n_paires=N_PAIRES["total"], n_modifier=N_PAIRES["modifier"], n_maintenir=N_PAIRES["maintenir"] if T["lang"] == "fr" else "six",
        taux_sans=F.pct(TAUX_STRICT["sans"]), taux_legi=F.pct(TAUX_STRICT["legi"]), taux_lean=F.pct(TAUX_STRICT["lean"]),
        tot_sans=TOTAUX_STRICT["sans"], tot_legi=TOTAUX_STRICT["legi"], tot_lean=TOTAUX_STRICT["lean"],
        fin_sans=TOTAUX_FINALE["sans"], fin_legi=TOTAUX_FINALE["legi"], fin_lean=TOTAUX_FINALE["lean"],
        n_reech=F.entier(REECHANTILLONNAGES), banque=SOURCE["banque"],
        z_total=ZEROS["total"], z_vides=ZEROS["vides"], z_format=ZEROS["hors_format"], z_fausses=ZEROS["fausses"],
        plafond=F.entier(PLAFOND_SORTIE),
        dep_n=DEPASSEMENTS["n"], dep_inconnus=DEPASSEMENTS["inconnus"], dep_net=DEPASSEMENTS["net"],
        dep_mistral=DEPASSEMENTS["mistral_succes"], dep_max=DEPASSEMENTS["mistral_max"], dep_pen=DEPASSEMENTS["penalite_legi"],
        rep_tentatives=REPRISES["tentatives"], rep_couples=REPRISES["couples"], rep_sans=REPRISES["sans_reprise"], rep_net=REPRISES["net"],
        rep_n_mistral=REPRISES["mistral"], rep_n_deepseek=REPRISES["deepseek"], rep_n_qwen=REPRISES["qwen"],
        rep_mistral=F.usd(PAR_ID["mistral"]["reprises"]), rep_deepseek=F.usd(PAR_ID["deepseek"]["reprises"]), rep_qwen=F.usd(PAR_ID["qwen"]["reprises"]),
        dv_n=DEUX_VALIDES["n"], dv_web=dec["deux"]["web"], dv_lean=dec["deux"]["lean"], dv_ecart=F.nombre(DEUX_VALIDES["ecart"]),
        dv_bas=F.signe(DEUX_VALIDES["ic"][0]), dv_haut=F.signe(DEUX_VALIDES["ic"][1]),
        dec_net=DECOMPOSITION_TOTAL["net"], dec_une=dec["legi_seul"]["net"] + dec["lean_seul"]["net"],
        sens_n=SENSIBILITE["n_lisibles"], sens_score=SENSIBILITE["legi"], sens_avance=SENSIBILITE["avance_legi"],
        e0_gains=e["legi_sans"]["gains"], e0_pertes=e["legi_sans"]["pertes"],
        e1_gains=e["lean_sans"]["gains"], e1_pertes=e["lean_sans"]["pertes"],
        e2_gains=e["legi_lean"]["gains"], e2_pertes=e["legi_lean"]["pertes"],
        e1_ecart=F.signe(e["lean_sans"]["ecart"]) + ("&nbsp;points" if T["lang"] == "fr" else " points"),
        e1_bas=F.signe(e["lean_sans"]["ic"][0]), e1_haut=F.signe(e["lean_sans"]["ic"][1]),
        e2_ecart_nu=F.nombre(e["legi_lean"]["ecart"]), e2_bas=F.signe(e["legi_lean"]["ic"][0]), e2_haut=F.signe(e["legi_lean"]["ic"][1]),
        ls_sup=LEAN_VS_SANS["supplement"], ls_une=LEAN_VS_SANS["une_lettre"], ls_n=LEAN_VS_SANS["deux_valides_n"],
        ls_net=LEAN_VS_SANS["deux_valides_net"], ls_glm=LEAN_VS_SANS["dont_glm"],
        gpt_lean=PAR_ID["gpt"]["strict"]["lean"], glm_lean=PAR_ID["glm"]["strict"]["lean"], glm_legi=PAR_ID["glm"]["strict"]["legi"],
        qwen_lean=PAR_ID["qwen"]["strict"]["lean"], qwen_legi=PAR_ID["qwen"]["strict"]["legi"],
        mi_legi=PAR_ID["mistral"]["strict"]["legi"], mi_lean=PAR_ID["mistral"]["strict"]["lean"],
        ds_legi=PAR_ID["deepseek"]["strict"]["legi"], ds_lean=PAR_ID["deepseek"]["strict"]["lean"],
        claude_legi=PAR_ID["claude"]["strict"]["legi"], claude_lean=PAR_ID["claude"]["strict"]["lean"],
        claude_lean_fin=PAR_ID["claude"]["finale"]["lean"], claude_rej=CLAUDE_REJETEES,
        prop_legi=PROPRIETAIRES["finale"]["legi"], prop_lean=PROPRIETAIRES["finale"]["lean"], prop_n=PROPRIETAIRES["n"],
        legi_vides=ISSUES["legi"]["vides"], err_total=ISSUES["legi"]["dont_erreur"],
        err_mistral=PAR_ID["mistral"]["erreurs"], err_deepseek=PAR_ID["deepseek"]["erreurs"],
        v_sans=T["fois_sur"].format(a=ISSUES["sans"]["justes"], b=ISSUES["sans"]["valides"]),
        v_legi=T["fois_sur"].format(a=ISSUES["legi"]["justes"], b=ISSUES["legi"]["valides"]),
        v_lean=T["fois_sur"].format(a=ISSUES["lean"]["justes"], b=ISSUES["lean"]["valides"]),
        rp_legi=dom["reprise"]["legi"], rp_diff=dom["reprise"]["diff"], rp_gain=dom["reprise"]["legi"] - dom["reprise"]["sans"],
        mph_lean=MP_HORS_PAIRES["lean"], mph_legi=MP_HORS_PAIRES["legi"],
        pt_sans=PAIRES_TOTAL["sans"], pt_legi=PAIRES_TOTAL["legi"], pt_lean=PAIRES_TOTAL["lean"], pt_sur=PAIRES_TOTAL["sur"],
        pm_sans=paires["modifier"]["sans"], pm_legi=paires["modifier"]["legi"], pm_lean=paires["modifier"]["lean"], pm_sur=paires["modifier"]["sur"],
        c_total=F.usd(COUT_TOTAL_AFFICHE, 2), c_prevu=F.usd(COUT_PREVU_AFFICHE, 2), c_part=COUT_PART_LEGI_PCT, c_ratio=F.nombre(COUT_RATIO_LEGI_LEAN, 2),
        ps_lean=F.nombre(PAR_SUCCES["lean"]["cents"], 3), ps_sans=F.nombre(PAR_SUCCES["sans"]["cents"], 3), ps_legi=F.nombre(PAR_SUCCES["legi"]["cents"], 3),
        gpt_red=F.nombre(GPT["reduction_pct"]),
        tr_n=TRACES_EXACTES["n"], tr_verif=TRACES_EXACTES["verifiables"], tr_pct=F.pct(TRACES_EXACTES["pct"]),
        ce_autres=CIBLE_ECHECS["autres"], ce_vides=CIBLE_ECHECS["vides"], ce_format=CIBLE_ECHECS["hors_format"],
        gen=F.entier(GENERATIONS), jetons=JETONS_ESTIMATION,
    )
    return v, F


def attr(texte):
    """Texte pour un attribut HTML : les entités restent, les guillemets sont protégés."""
    return texte.replace('"', "&quot;")


def tete(T, json_ld):
    fr, en = SITE + FR["route"], SITE + EN["route"]
    return f"""<!doctype html>
<html lang="{T['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{T['title']}</title>
  <meta name="description" content="{attr(T['description'])}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="theme-color" content="#1f3730">
  <link rel="canonical" href="{SITE}{T['route']}">
  <link rel="alternate" hreflang="fr" href="{fr}">
  <link rel="alternate" hreflang="en" href="{en}">
  <link rel="alternate" hreflang="x-default" href="{fr}">
  <link rel="describedby" type="text/plain" href="/llms.txt">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="{T['locale']}">
  <meta property="og:site_name" content="{T['site_nom']}">
  <meta property="og:url" content="{SITE}{T['route']}">
  <meta property="og:title" content="{attr(T['title'])}">
  <meta property="og:description" content="{attr(T['description'])}">
  <meta property="og:image" content="{T['og_image']}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:alt" content="{T['site_nom']}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{attr(T['title'])}">
  <meta name="twitter:description" content="{attr(T['description'])}">
  <meta name="twitter:image" content="{T['og_image']}">
  <meta name="twitter:image:alt" content="{T['site_nom']}">
  <link rel="stylesheet" href="/assets/css/tokens.css?v=3.1">
  <link rel="stylesheet" href="/assets/css/page-headings.css?v=1.3">
  <link rel="stylesheet" href="/benchmark/page.css?v=3">
  <link rel="stylesheet" href="/benchmark/resultats.css?v=12">
  <link rel="stylesheet" href="/benchmark/droit-lean/droit.css?v=1">
  <script defer src="/assets/js/chart-png.js?v=1.0"></script>
  <script defer src="/benchmark/droit-lean/droit.js?v=1"></script>
  <script type="application/ld+json">{json_ld}</script>
</head>
"""


def donnees_structurees(T):
    fr_url = SITE + FR["route"]
    url = SITE + T["route"]
    jeu = {
        "@type": "Dataset",
        "name": T["dataset_nom"],
        "description": T["dataset_description"],
        "creator": [{"@type": "Person", "name": "Charles Broutin", "@id": f"{SITE}/a-propos/#person"}],
        "inLanguage": T["in_language"],
        "url": url,
        "distribution": [
            {"@type": "DataDownload", "name": T["dl_modeles"], "contentUrl": f"{fr_url}{CSV_MODELES}", "encodingFormat": "text/csv", "inLanguage": "en"},
            {"@type": "DataDownload", "name": T["dl_domaines"], "contentUrl": f"{fr_url}{CSV_DOMAINES}", "encodingFormat": "text/csv", "inLanguage": "en"},
            {"@type": "DataDownload", "name": T["dl_campagne_2"], "contentUrl": f"{fr_url}{CSV_CAMPAGNE_2}", "encodingFormat": "text/csv", "inLanguage": "fr"},
        ],
        "@id": f"{fr_url}#dataset",
        "alternateName": T["dataset_alt"],
        "publisher": {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "IA & Santé au Travail"},
        "isAccessibleForFree": True,
        "measurementTechnique": T["mesure"],
        "variableMeasured": T["variables"],
    }
    if T["lang"] == "en":
        jeu["sameAs"] = fr_url
    page = {
        "@context": "https://schema.org", "@type": "WebPage", "@id": f"{url}#webpage", "url": url,
        "name": T["title"], "inLanguage": T["in_language"], "datePublished": "2026-12-12",
        "isPartOf": {"@id": f"{SITE}/#website"}, "mainEntity": jeu, "dateModified": "2026-12-12",
        "description": T["description"],
    }
    return json.dumps(page, ensure_ascii=False, separators=(",", ":"))


def sommaire(T):
    liens = "".join(f'<a href="#{i}">{nom}</a>' for i, nom in T["nav"])
    return (f'<header class="site-system-header" id="site-header"><nav class="page-nav" aria-label="{T["nav_label"]}">'
            f'<div class="page-nav-inner"><span class="page-nav-label">{T["nav_titre"]}</span><div class="page-nav-links">{liens}</div>'
            f'<span class="page-progress" aria-hidden="true"><i></i></span></div></nav></header>')


def editorial(T, v):
    domaines_li = "\n".join(f"              <li>{T['domaines'][d['id']]}</li>" for d in DOMAINES)
    methode = "\n          ".join(bloc.format(domaines_li=domaines_li, **v) for bloc in T["methode"])
    limites = "\n          ".join(f"<p>{p.format(**v)}</p>" for p in T["limites"])
    suite = "\n            ".join(f"<li>{li}</li>" for li in T["suite_liste"])
    ouverture = "\n        ".join(f"<p>{p.format(**v)}</p>" for p in T["ouverture"])
    base = FR["route"]
    return f"""    <header class="bench-masthead" id="presentation">
      <p class="bench-edition"><a href="{T['hub']}">{T['hub_nom']}</a> · {T['edition_suite']}</p>
      <h1>{T['h1']}</h1>
      <p class="bench-authors">{T['auteur']}</p>
    </header>
    <div class="bench-editorial">
      <div class="bench-opening">
        {ouverture}
        <div class="bench-intro-links">
          <a class="bench-result-link" href="#resultats">{T['lien_resultats']} <span aria-hidden="true">↓</span></a>
          <a href="#citation">{T['lien_citation']}</a>
          <a href="{T['hub']}">{T['lien_hub']}</a>
        </div>
      </div>
      <details class="bench-chapter" id="methode">
        <summary><h2 id="methode-titre">{T['methode_titre']}</h2></summary>
        <div class="bench-prose">
          {methode}
        </div>
      </details>
      <details class="bench-chapter" id="limites">
        <summary><h2>{T['limites_titre']}</h2></summary>
        <div class="bench-prose">
          {limites}
        </div>
      </details>
      <details class="bench-chapter" id="suite">
        <summary><h2>{T['suite_titre']}</h2></summary>
        <div class="bench-prose">
          <ol>
            {suite}
          </ol>
          <p>{T['suite_hypothese']}</p>
        </div>
      </details>
      <details class="bench-chapter" id="citation">
        <summary><h2>{T['citation_titre']}</h2></summary>
        <div class="bench-prose">
          <p>{T['citation_ref']}</p>
          <p>{T['citation_date'].format(**v)}</p>
          <p>{T['citation_fichiers']}</p>
          <div class="bench-intro-links">
            <a href="{base}{CSV_MODELES}" type="text/csv" download>{T['csv_modeles']}</a>
            <a href="{base}{CSV_DOMAINES}" type="text/csv" download>{T['csv_domaines']}</a>
            <a href="{base}{CSV_CAMPAGNE_2}" type="text/csv" download>{T['csv_campagne_2']}</a>
            <a href="{base}{BIB}" download>{T['bib']}</a>
            <a href="{base}{RIS}" download>{T['ris']}</a>
          </div>
        </div>
      </details>
    </div>
"""


def entete_figure(T, ident, titre):
    return (f'<section class="bmt-figure dl-figure" id="{ident}" aria-labelledby="titre-{ident}" aria-describedby="contexte-{ident}">\n'
            f'<p class="bmt-contexte" id="contexte-{ident}">{T["contexte"]}</p>\n'
            f'<h3 id="titre-{ident}">{titre}</h3>\n')


def lecture(T, paragraphes, retenir, liste=None):
    corps = "\n".join(f"<p>{p}</p>" for p in paragraphes)
    if liste:
        corps += "\n<ul>\n" + "\n".join(f"<li>{li}</li>" for li in liste) + "\n</ul>"
    return (f'<details class="bmt-lecture">\n<summary>{T["commentaire"]}</summary>\n{corps}\n'
            f'<p class="bmt-takeaway">{retenir}</p>\n</details></section>\n')


def en_tetes_conditions(T, marque_legi=True):
    cellules = []
    for m in MODES:
        marque = "<sup>†</sup>" if (m == "legi" and marque_legi) else ""
        cellules.append(f'<th scope="col"><i class="dl-cle dl-{m}" aria-hidden="true"></i>{T["cond"][m]}{marque}</th>')
    return "".join(cellules)


def figure_ecarts(T, v, F):
    pos = lambda x: f"{x:g}"
    zero = ' class="dl-zero"'
    gradu = "".join(
        f'<span{zero if g == 0 else ""} style="--v:{g}"><b>{F.signe_entier(g) if g else "0"}</b></span>'
        for g in (0, 10, 20, 30, 40))
    rangs = []
    for e in ECARTS:
        nom = T["ecarts_noms"][e["cle"]]
        tip = T["ecarts_tip"].format(nom=nom, ecart=F.points(e["ecart"], T), bas=F.signe(e["ic"][0]), haut=F.signe(e["ic"][1]),
                                      gains=e["gains"], pertes=e["pertes"], n=N_PAR_MODE)
        rangs.append(
            f'  <div class="dl-ecart-rang" data-n="{N_PAR_MODE}" data-bmt-heat="{attr(tip)}">\n'
            f'    <span class="dl-ecart-nom">{nom}<small>{T["comparaisons"].format(n=N_PAR_MODE)}</small></span>\n'
            f'    <span class="dl-ecart-trace" aria-hidden="true" style="--v:{pos(e["ecart"])}; --bas:{pos(e["ic"][0])}; --haut:{pos(e["ic"][1])}"></span>\n'
            f'    <span class="dl-ecart-valeur">{F.points(e["ecart"], T)}</span>\n  </div>')
    d = DEUX_VALIDES
    nom = T["ecarts_noms"]["legi_lean"]
    tip = T["ecarts_tip_dv"].format(nom=nom, ecart=F.points(d["ecart"], T), bas=F.signe(d["ic"][0]), haut=F.signe(d["ic"][1]),
                                     gains=d["gains_legi"], pertes=d["gains_lean"], n=d["n"])
    rangs.append(f'  <p class="dl-ecart-groupe">{T["ecarts_groupe"]}</p>')
    rangs.append(
        f'  <div class="dl-ecart-rang" data-n="{d["n"]}" data-bmt-heat="{attr(tip)}">\n'
        f'    <span class="dl-ecart-nom">{nom}<small>{T["comparaisons"].format(n=d["n"])}</small></span>\n'
        f'    <span class="dl-ecart-trace" aria-hidden="true" style="--v:{pos(d["ecart"])}; --bas:{pos(d["ic"][0])}; --haut:{pos(d["ic"][1])}"></span>\n'
        f'    <span class="dl-ecart-valeur">{F.points(d["ecart"], T)}</span>\n  </div>')
    html = entete_figure(T, "ecarts", T["ecarts_h3"])
    html += (f'<ul class="bmt-legend"><li><i class="bmt-swatch dl-point" aria-hidden="true"></i>{T["ecarts_legende"][0]}</li>'
             f'<li><i class="bmt-key-band" aria-hidden="true"></i>{T["ecarts_legende"][1]}</li></ul>\n')
    html += (f'<div class="dl-ecarts-cadre">\n<div class="dl-ecarts" id="graphique-ecarts" role="group" aria-label="{attr(T["ecarts_aria"])}">\n'
             f'  <div class="dl-graduations" aria-hidden="true">{gradu}</div>\n' + "\n".join(rangs) + "\n</div>\n</div>\n")
    html += f'<p class="bmt-axis bmt-x">{T["ecarts_axe"]}</p>\n<p class="dl-note">{T["ecarts_note"]}</p>\n<div class="bmt-inspect" hidden></div>\n'
    html += lecture(T, [p.format(**v) for p in T["ecarts_com"]], T["ecarts_retenir"].format(**v))
    return html


def cellule_barre(classe, valeur, largeur, tip, creux=None, brut=None, finale=None):
    trace = (f'<i class="dl-creux" style="width:{creux:.2f}%"></i>' if creux is not None else "") + f'<i style="width:{largeur:.2f}%"></i>'
    donnees = f' data-v="{brut}"' + (f' data-finale="{finale}"' if finale is not None else "")
    return (f'<td class="dl-{classe}"{donnees} data-bmt-heat="{attr(tip)}"><span class="dl-barre"><b>{valeur}</b>'
            f'<span class="dl-trace" aria-hidden="true">{trace}</span></span></td>')


def figure_modeles(T, v, F):
    lignes = []
    for m in MODELES:
        cellules = []
        for c in MODES:
            n, fin = m["strict"][c], m["finale"][c]
            tip = T["modeles_tip"].format(modele=m["nom"], cond=T["cond"][c], n=n, sur=N_CAS, pct=F.pct(100 * n / N_CAS))
            if fin != n:
                tip += T["modeles_tip_finale"].format(n=fin)
            cellules.append(cellule_barre(c, n, 100 * n / N_CAS, tip, 100 * fin / N_CAS if fin != n else None, brut=n, finale=fin))
        lignes.append(f'<tr><th scope="row">{m["nom"]}<small>{m["editeur"]}<span class="dl-acces"> · {T["acces"][m["acces"]]}</span></small></th>{"".join(cellules)}</tr>')
    html = entete_figure(T, "par-modele", T["modeles_h3"])
    html += (f'<ul class="bmt-legend"><li><i class="dl-cle dl-plein" aria-hidden="true"></i>{T["modeles_legende"][0]}</li>'
             f'<li><i class="dl-cle dl-creux" aria-hidden="true"></i>{T["modeles_legende"][1]}</li></ul>\n')
    html += (f'<div class="dl-cadre"><table id="carte-modeles" class="dl-table dl-scores"><caption class="bmt-sr">{T["modeles_caption"]}</caption>\n'
             f'<thead><tr><th scope="col">{T["col_modele"]}</th>{en_tetes_conditions(T)}</tr></thead>\n<tbody>\n'
             + "\n".join(lignes) + "\n</tbody></table></div>\n")
    html += (f'<p class="bmt-axis bmt-x">{T["modeles_axe"].format(**v)}</p>\n<p class="dl-note">{T["modeles_note"].format(**v)}</p>\n'
             '<div class="bmt-inspect" hidden></div>\n')
    html += lecture(T, [p.format(**v) for p in T["modeles_com"]], T["modeles_retenir"].format(**v))
    return html


def figure_sorties(T, v, F):
    cles = ["justes", "fausses", "hors_format", "vides"]
    classes = dict(justes="juste", fausses="fausse", hors_format="format", vides="vide")
    tete_col = "".join(f'<th scope="col"><i class="dl-cle dl-{classes[k]}" aria-hidden="true"></i>{T["issues"][k]}</th>' for k in cles)
    lignes = []
    for c in MODES:
        i = ISSUES[c]
        nombres = "".join(f"<td>{i[k]}</td>" for k in cles)
        segments = "".join(
            f'<i class="dl-{classes[k]}" style="flex-grow:{i[k]}" data-v="{i[k]}" data-bmt-heat="{attr(T["sorties_tip"].format(cond=T["cond"][c], issue=T["issues"][k], n=i[k], sur=N_PAR_MODE))}"></i>'
            for k in cles)
        lignes.append(f'<tr><th scope="row">{T["cond"][c]}</th>{nombres}</tr>\n'
                      f'<tr class="dl-pile-rang" aria-hidden="true"><td colspan="5"><span class="dl-pile">{segments}</span></td></tr>')
    html = entete_figure(T, "sorties", T["sorties_h3"])
    html += (f'<div class="dl-cadre"><table id="carte-sorties" class="dl-table dl-issues"><caption class="bmt-sr">{T["sorties_caption"]}</caption>\n'
             f'<thead><tr><th scope="col">{T["col_condition"]}</th>{tete_col}</tr></thead>\n<tbody>\n' + "\n".join(lignes) + "\n</tbody></table></div>\n")
    html += (f'<p class="bmt-axis bmt-x">{T["sorties_axe"].format(**v)}</p>\n<p class="dl-note">{T["sorties_note"].format(**v)}</p>\n'
             '<div class="bmt-inspect" hidden></div>\n')
    html += lecture(T, [p.format(**v) for p in T["sorties_com"]], T["sorties_retenir"].format(**v))
    return html


def figure_domaines(T, v, F):
    lignes = []
    for d in DOMAINES:
        nom = T["domaines"][d["id"]]
        cellules = "".join(
            cellule_barre(c, d[c], 100 * d[c] / N_CAS, T["domaines_tip"].format(domaine=nom, cond=T["cond"][c], n=d[c], sur=N_CAS), brut=d[c])
            for c in MODES)
        lignes.append(f'<tr><th scope="row">{nom}</th>{cellules}<td class="dl-ecart" data-v="{d["diff"]}">{F.signe_entier(d["diff"])}</td></tr>')
    html = entete_figure(T, "par-domaine", T["domaines_h3"])
    html += (f'<div class="dl-cadre"><table id="carte-domaines" class="dl-table dl-scores"><caption class="bmt-sr">{T["domaines_caption"]}</caption>\n'
             f'<thead><tr><th scope="col">{T["col_domaine"]}</th>{en_tetes_conditions(T)}'
             f'<th scope="col" class="dl-ecart" title="{attr(T["col_ecart_titre"])}">{T["col_ecart"]}</th></tr></thead>\n<tbody>\n'
             + "\n".join(lignes) + "\n</tbody></table></div>\n")
    html += (f'<p class="bmt-axis bmt-x">{T["domaines_axe"].format(**v)}</p>\n<p class="dl-note">{T["modeles_note"].format(**v)}</p>\n'
             '<div class="bmt-inspect" hidden></div>\n')
    html += lecture(T, [p.format(**v) for p in T["domaines_com"]], T["domaines_retenir"].format(**v))
    return html


def figure_cout(T, v, F):
    lignes = []
    for m in MODELES:
        cellules = "".join(
            cellule_barre(c, F.nombre(m["cout"][c], 3), 100 * m["cout"][c] / COUT_MAX,
                          T["cout_tip"].format(modele=m["nom"], cond=T["cond"][c], cout=F.usd(m["cout"][c]), sur=N_CAS, n=m["strict"][c]), brut=f'{m["cout"][c]:.3f}')
            for c in MODES)
        lignes.append(f'<tr><th scope="row">{m["nom"]}<small>{m["editeur"]}<span class="dl-acces"> · {T["acces"][m["acces"]]}</span></small></th>{cellules}</tr>')
    liste = []
    for i, k in enumerate(COMPROMIS):
        fin = "." if i == len(COMPROMIS) - 1 else ("&nbsp;;" if T["lang"] == "fr" else ";")
        liste.append(T["compromis_li"].format(objectif=T["compromis"][k["cle"]], modele=PAR_ID[k["modele"]]["nom"], cond=T["compromis_cond"][k["mode"]],
                                              score=k["score"], sur=N_CAS, cout=F.usd(k["cout"])) + fin)
    html = entete_figure(T, "cout", T["cout_h3"])
    html += (f'<div class="dl-cadre"><table id="carte-cout" class="dl-table dl-cout"><caption class="bmt-sr">{T["cout_caption"]}</caption>\n'
             f'<thead><tr><th scope="col">{T["col_modele"]}</th>{en_tetes_conditions(T)}</tr></thead>\n<tbody>\n' + "\n".join(lignes) + "\n</tbody></table></div>\n")
    html += (f'<p class="bmt-axis bmt-x">{T["cout_axe"].format(**v)}</p>\n<p class="dl-note">{T["cout_note"].format(**v)}</p>\n'
             '<div class="bmt-inspect" hidden></div>\n')
    html += lecture(T, [p.format(**v) for p in T["cout_com"]], T["cout_retenir"].format(**v), liste)
    return html


def tableau(ident, caption, tete_html, corps, pied="", aria=None, replie=True):
    marque = f' id="{ident}"' if ident else ""
    table = (f'<table{marque}><caption class="bmt-sr">{caption}</caption>{tete_html}<tbody>\n' + "\n".join(corps)
             + "\n</tbody>" + (f"<tfoot>{pied}</tfoot>" if pied else "") + "</table>")
    return f'<div class="bmt-overflow" role="region" aria-label="{attr(aria or caption)}" tabindex="0">{table}</div>'


def annexes(T, v, F):
    C = T["cond"]
    # 1. Valeurs par modèle
    tete1 = (f'<thead><tr><th scope="col" rowspan="2">{T["col_modele"]}</th><th scope="col" rowspan="2">{T["th_acces"]}</th>'
             f'<th scope="colgroup" colspan="3">{T["th_strict"].format(**v)}</th><th scope="colgroup" colspan="3">{T["th_finale"].format(**v)}</th>'
             f'<th scope="col" rowspan="2">{T["th_erreurs"]}</th></tr><tr>'
             + "".join(f'<th scope="col">{C[c]}</th>' for c in MODES) * 2 + "</tr></thead>")
    corps1 = []
    for m in MODELES:
        strict = "".join(f"<td>{m['strict'][c]} ({F.pct(100 * m['strict'][c] / N_CAS)})</td>" for c in MODES)
        finale = "".join(f"<td>{m['finale'][c]}</td>" for c in MODES)
        corps1.append(f'<tr><th scope="row">{m["nom"]}<small>{m["editeur"]}</small></th><td>{T["acces_table"][m["acces"]]}</td>{strict}{finale}<td>{m["erreurs"]}</td></tr>')
    pied1 = (f'<tr><th scope="row" colspan="2">{T["t_valeurs_total"].format(**v)}</th>'
             + "".join(f"<td>{TOTAUX_STRICT[c]} ({F.pct(TAUX_STRICT[c])})</td>" for c in MODES)
             + "".join(f"<td>{TOTAUX_FINALE[c]}</td>" for c in MODES) + f'<td>{ISSUES["legi"]["dont_erreur"]}</td></tr>')
    bloc1 = (f'<details class="bmt-more" id="valeurs"><summary>{T["t_valeurs"]}</summary>'
             + tableau("tableau", T["t_valeurs_caption"], tete1, corps1, pied1, T["t_valeurs_aria"]) + f'\n<p>{T["t_valeurs_note"]}</p></details>')
    # 2. Réponses rendues
    tete2 = f'<thead><tr><th scope="col">{T["col_condition"]}</th>' + "".join(f'<th scope="col">{h}</th>' for h in T["th_issues"]) + "</tr></thead>"
    corps2 = [f'<tr><th scope="row">{C[c]}</th><td>{ISSUES[c]["justes"]}</td><td>{ISSUES[c]["fausses"]}</td><td>{ISSUES[c]["hors_format"]}</td>'
              f'<td>{ISSUES[c]["vides"]}</td><td>{ISSUES[c]["dont_erreur"]}</td><td>{ISSUES[c]["justes"]}/{ISSUES[c]["valides"]}</td></tr>' for c in MODES]
    tete3 = "<thead><tr>" + "".join(f'<th scope="col">{h}</th>' for h in T["th_dec"]) + "</tr></thead>"
    corps3 = [f'<tr><th scope="row">{T["dec"][d["cle"]]}</th><td>{d["n"]}</td><td>{d["web"]}</td><td>{d["lean"]}</td><td>{F.signe_entier(d["net"]) if d["net"] else "0"}</td></tr>'
              for d in DECOMPOSITION]
    t = DECOMPOSITION_TOTAL
    pied3 = f'<tr><th scope="row">{T["ensemble"]}</th><td>{t["n"]}</td><td>{t["web"]}</td><td>{t["lean"]}</td><td>{F.signe_entier(t["net"])}</td></tr>'
    bloc2 = (f'<details class="bmt-more" id="detail-reponses"><summary>{T["t_reponses"]}</summary>'
             f'<h4>{T["t_issues_h4"].format(**v)}</h4>' + tableau("", T["t_issues_h4"].format(**v), tete2, corps2)
             + f'<h4>{T["t_dec_h4"]}</h4>' + tableau("", T["t_dec_h4"], tete3, corps3, pied3) + "</details>")
    # 3. Paires et écarts
    tete4 = f'<thead><tr><th scope="col">{T["th_paires"]}</th>' + "".join(f'<th scope="col">{C[c]}</th>' for c in MODES) + "</tr></thead>"
    corps4 = [f'<tr><th scope="row">{T["paires"][p["cle"]]}</th>' + "".join(f"<td>{p[c]} / {p['sur']}</td>" for c in MODES) + "</tr>" for p in PAIRES]
    pied4 = f'<tr><th scope="row">{T["paires_total"]}</th>' + "".join(f"<td>{PAIRES_TOTAL[c]} / {PAIRES_TOTAL['sur']}</td>" for c in MODES) + "</tr>"
    tete5 = "<thead><tr>" + "".join(f'<th scope="col">{h}</th>' for h in T["th_ecarts"]) + "</tr></thead>"
    corps5 = [f'<tr><th scope="row">{T["ecarts_noms"][e["cle"]]}</th><td>{e["gains"]}</td><td>{e["pertes"]}</td><td>{F.points(e["ecart"], T)}</td>'
              f'<td>{T["de_a"].format(a=F.signe(e["ic"][0]), b=F.signe(e["ic"][1]))}</td></tr>' for e in ECARTS]
    bloc3 = (f'<details class="bmt-more" id="detail-paires"><summary>{T["t_paires"]}</summary>'
             f'<h4>{T["t_paires_h4"]}</h4>' + tableau("", T["t_paires_h4"], tete4, corps4, pied4)
             + f'<h4>{T["t_ecarts_h4"].format(**v)}</h4>' + tableau("", T["t_ecarts_h4"].format(**v), tete5, corps5)
             + f'\n<p>{T["t_ecarts_note"]}</p></details>')
    # 4. Recherche Légifrance
    tete6 = "<thead><tr>" + "".join(f'<th scope="col">{h}</th>' for h in T["th_traces"]) + "</tr></thead>"
    corps6 = [f'<tr><th scope="row">{T["traces"][x["cle"]]}</th><td>{x["cas"]}</td><td>{x["justes"]}</td><td>{x["fausses"]}</td><td>{x["invalides"]}</td><td>{x["erreur"]}</td></tr>'
              for x in TRACES]
    x = TRACES_TOTAL
    pied6 = f'<tr><th scope="row">{T["total"]}</th><td>{x["cas"]}</td><td>{x["justes"]}</td><td>{x["fausses"]}</td><td>{x["invalides"]}</td><td>{x["erreur"]}</td></tr>'
    tete7 = "<thead><tr>" + "".join(f'<th scope="col">{h}</th>' for h in T["th_compteurs"]) + "</tr></thead>"
    corps7 = [f'<tr><th scope="row">{T["compteurs"][x["cle"]]}</th><td>{x["cas"]}</td><td>{x["sans"]}</td><td>{x["legi"]}</td><td>{x["lean"]}</td><td>{x["erreurs"]}</td></tr>'
              for x in COMPTEURS]
    bloc4 = (f'<details class="bmt-more" id="detail-recherche"><summary>{T["t_recherche"]}</summary>'
             f'<h4>{T["t_traces_h4"]}</h4>' + tableau("", T["t_traces_h4"], tete6, corps6, pied6)
             + "".join(f"\n<p>{p.format(**v)}</p>" for p in T["t_traces_notes"])
             + f'<h4>{T["t_compteurs_h4"]}</h4>' + tableau("", T["t_compteurs_h4"], tete7, corps7)
             + "".join(f"\n<p>{p.format(**v)}</p>" for p in T["t_compteurs_notes"]) + "</details>")
    # 5. Coûts
    tete8 = f'<thead><tr><th scope="col">{T["col_modele"]}</th>' + "".join(f'<th scope="col">{h}</th>' for h in T["th_couts"]) + "</tr></thead>"
    corps8 = [f'<tr><th scope="row">{m["nom"]}</th>' + "".join(f"<td>{F.nombre(m['cout'][c], 3)}</td>" for c in MODES)
              + f"<td>{F.nombre(m['reprises'], 3)}</td><td>{F.nombre(m['total'], 3)}</td><td>{F.nombre(m['prevu'], 3)}</td></tr>" for m in MODELES]
    c = COUTS_TOTAL
    pied8 = (f'<tr><th scope="row">{T["ensemble"]}</th>' + "".join(f"<td>{F.nombre(c[k], 3)}</td>" for k in ("sans", "legi", "lean", "reprises", "total", "prevu")) + "</tr>")
    tete9 = "<thead><tr>" + "".join(f'<th scope="col">{h}</th>' for h in T["th_succes"]) + "</tr></thead>"
    espace = "&nbsp;"
    corps9 = [f'<tr><th scope="row">{C[k]}</th><td>{PAR_SUCCES[k]["n"]}</td><td>{F.usd(PAR_SUCCES[k]["total"])}</td>'
              f'<td>{F.nombre(PAR_SUCCES[k]["cents"], 3)}{espace}{T["cents"]}</td><td>{F.nombre(PAR_SUCCES[k]["duree"])}{espace}{T["secondes"]}</td></tr>' for k in MODES]
    bloc5 = (f'<details class="bmt-more" id="detail-cout"><summary>{T["t_cout"]}</summary>'
             f'<h4>{T["t_couts_h4"]}</h4>' + tableau("", T["t_couts_h4"], tete8, corps8, pied8)
             + f'<h4>{T["t_succes_h4"]}</h4>' + tableau("", T["t_succes_h4"], tete9, corps9)
             + "".join(f"\n<p>{p.format(**v)}</p>" for p in T["t_cout_notes"]) + "</details>")
    return (f'<section class="bmt-figure" id="annexes" aria-labelledby="titre-annexes">\n<h3 id="titre-annexes">{T["annexes_h3"]}</h3>\n'
            + "\n".join([bloc1, bloc2, bloc3, bloc4, bloc5]) + "\n</section>\n")


def resultats(T, v, F):
    tuiles = "\n".join(
        f'<div><dt>{nom}</dt><dd><strong>{F.pct(TAUX_STRICT[c])}</strong> <small>{T["tuile_small"].format(n=TOTAUX_STRICT[c], sur=N_PAR_MODE)}</small></dd></div>'
        for nom, c in T["tuiles"])
    html = (f'<section id="resultats" class="bmt-results" aria-labelledby="titre-resultats">\n'
            f'<header class="bmt-summary"><h2 id="titre-resultats">{T["resultats_h2"]}</h2>\n<p>{T["resultats_p"].format(**v)}</p>\n'
            f'<dl class="bmt-highlights">\n{tuiles}\n</dl></header>\n')
    html += figure_ecarts(T, v, F) + figure_modeles(T, v, F) + figure_sorties(T, v, F) + figure_domaines(T, v, F) + figure_cout(T, v, F)
    html += annexes(T, v, F) + "</section>\n"
    return html


def page(T):
    v, F = valeurs(T)
    corps = (f'<body class="page-headings benchmark-page droit-lean-page">\n  <a class="skip-link" href="#contenu">{T["skip"]}</a>\n  {sommaire(T)}\n'
             f'  <main id="contenu">\n{editorial(T, v)}{resultats(T, v, F)}  </main>\n</body>\n</html>\n')
    return tete(T, donnees_structurees(T)) + corps


def fichiers_donnees():
    source = SITE + FR["route"]
    acces = dict(ferme="closed", ouvert="open-weight")
    lignes = ["model,provider,access,condition,cases_n,correct_strict_n,correct_strict_pct,correct_final_letter_n,final_errors_n,calls_cost_usd,source"]
    for m in MODELES:
        for c in MODES:
            lignes.append(",".join([m["nom"], m["editeur"], acces[m["acces"]], FR["cond_csv"][c], str(N_CAS), str(m["strict"][c]),
                                    f"{100 * m['strict'][c] / N_CAS:.1f}", str(m["finale"][c]), str(m["erreurs"] if c == "legi" else 0),
                                    f"{m['cout'][c]:.3f}", source]))
    modeles = "\n".join(lignes) + "\n"
    lignes = ["area_of_law,condition,responses_n,correct_strict_n,source"]
    for d in DOMAINES:
        for c in MODES:
            lignes.append(",".join([FR["domaines_csv"][d["id"]], FR["cond_csv"][c], str(N_CAS), str(d[c]), source]))
    domaines = "\n".join(lignes) + "\n"
    titre = FR["h1_brut"]
    bib = ("@misc{Broutin2026DroitLean,\n  author = {Broutin, Charles},\n"
           "  title = {Formaliser le droit de la santé au travail en {Lean} améliore-t-il le raisonnement juridique des modèles de langage ?},\n"
           "  year = {2026},\n  howpublished = {IA \\& Santé au Travail},\n  note = {Étude pilote},\n"
           f"  url = {{{source}}}\n}}\n")
    ris = (f"TY  - ELEC\nAU  - Broutin, Charles\nTI  - {titre}\nDA  - 2026/12/12\nPY  - 2026\nPB  - IA & Santé au Travail\nUR  - {source}\nER  -\n")
    return {CSV_MODELES: modeles, CSV_DOMAINES: domaines, BIB: bib, RIS: ris}


if __name__ == "__main__":
    controle()
    racine = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    (racine / FR_DIR).mkdir(parents=True, exist_ok=True)
    (racine / EN_DIR).mkdir(parents=True, exist_ok=True)
    # La page française présente désormais la deuxième campagne : scripts/build-droit-lean-campagne-2.py.
    # Ce script n’écrit plus que la page anglaise (première campagne) et les fichiers de données de la première campagne.
    (racine / EN_DIR / "index.html").write_text(page(EN), encoding="utf-8")
    for nom, contenu in fichiers_donnees().items():
        (racine / FR_DIR / nom).write_text(contenu, encoding="utf-8")
    for T in (EN,):
        print(f"{T['route']} · title {len(T['title'])} characters · description {len(T['description'])} characters")
