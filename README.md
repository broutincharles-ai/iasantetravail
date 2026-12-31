# IA & Santé au Travail

**Comprendre, évaluer et prévenir les effets de l’intelligence artificielle sur le travail et la santé.**

→ [iasantetravail.com](https://www.iasantetravail.com/)

IA & Santé au Travail est une initiative indépendante de recherche en sécurité de l’IA consacrée aux relations entre **intelligence artificielle, organisation du travail et santé au travail**.

Son objectif est de rendre les transformations liées à l’IA compréhensibles et discutables par les professionnels qui les conçoivent, les encadrent, les accompagnent ou les vivent.

## La question éditoriale

Le projet part d’une question simple : **que devient le travail lorsqu’un système d’IA entre dans une organisation ?**

Une IA ne peut pas être évaluée uniquement à partir des performances du modèle. Ses effets dépendent aussi de la tâche, des personnes concernées, des objectifs fixés, des modalités de supervision, de l’organisation et des conditions réelles de déploiement.

L’analyse porte donc sur l’ensemble du système :

> **Modèle → Usage → Organisation → Activité réelle → Santé**

Cette approche vise à rendre visibles les transformations qui peuvent affecter la charge et l’intensité du travail, l’autonomie, les compétences, la reconnaissance, les collectifs, le sens du métier, la surveillance, la responsabilité et la sécurité professionnelle.

## Une double lecture de l’IA au travail

IA & Santé au Travail examine l’intelligence artificielle sous deux angles indissociables :

- comme une **transformation du travail**, dont les effets organisationnels, psychosociaux, économiques et sociaux doivent être anticipés, observés et prévenus ;
- comme un **outil professionnel**, dont certains usages peuvent être utiles en santé au travail lorsqu’ils sont adaptés au besoin réel, vérifiés, encadrés et placés sous responsabilité humaine.

L’objectif n’est donc ni de promouvoir ni de rejeter l’IA par principe, mais d’aider à déterminer **dans quelles conditions un usage peut être utile, soutenable et compatible avec un travail de qualité**.

## Organisation du site

Les deux accueils (`index.html`, `en/index.html`) présentent, sous un bandeau uni : une bande d’actualités, les six programmes avec leur logo, les dernières évaluations de modèles, l’Observatoire (radar des études par risque), une sélection de publications et d’interventions, puis l’initiative et la lettre. Leur contenu est entièrement écrit dans le HTML, sans JavaScript ; les styles sont dans `assets/css/home-v5.css`.

- **Recherche** donne accès aux publications et aux méthodes pour les chercheurs.
- **Benchmarks** rassemble les deux études pilotes de OccupationalHealthBench, l’étude pilote HealthyManagementBench (demandes de managers qui créent un risque psychosocial), l’étude pilote Droit & santé au travail, qui compare quatre conditions (modèle seul, contexte, contexte + Lean, contexte + Légifrance), et l’étude pilote Codage CIM-11 (codage libre, choix guidé, recherche autonome). Les banques privées ne sont pas publiées.
- **Observatoire** réunit quatre rubriques décrites ci-dessous.
- **Comprendre** regroupe sécurité de l’IA, risques collectifs et fonctionnement des modèles.
- **Outils et prévention** accueille la matrice interactive et le parcours de prévention. Les anciens liens vers la matrice et les trois phases ont été conservés. Les ancres `#outil` et `#exemple` des pages d’évaluation ouvrent respectivement le questionnaire et le rapport fictif.
- **Lectures** et **À propos** donnent accès aux analyses, à l’auteur et aux interventions. L’ancienne page « L’initiative » (`/initiative/`, `/en/initiative/`) a été retirée en décembre 2026 ; ses adresses redirigent vers « À propos ».

### Observatoire

Les pages `/observatoire/etudes/` et `/en/observatory/evidence/` présentent les publications et les exemples de travail associés. Les filtres et l’export CSV utilisent directement les fiches HTML. Mettre à jour les deux langues ensemble en gardant les mêmes identifiants d’études et les mêmes codes de filtres.

« Capacités des modèles » (`/observatoire/capacites-modeles/`, `/en/observatory/model-capabilities/`) tient en quatre figures : trois du guide Comprendre (classements, ARC-AGI-3 et GDPval, Remote Labor Index), puis la durée des tâches selon METR. « Métriques macroéconomiques » (`/observatoire/metriques-macroeconomiques/`, `/en/observatory/macroeconomic-metrics/`) suit la même forme : la carte de l’usage de l’IA au travail par pays, puis les entreprises et les emplois exposés, l’emploi, enfin les effets perçus et la prévention. Chaque figure a son tableau détaillé et ses sources dans un bloc replié. Sur l’accueil, « Remontées du terrain » reste la dernière rubrique. « Remontées du terrain » (`/observatoire/remontees-du-terrain/`, en français seulement : l’enquête porte sur la France) présente le questionnaire, sa notice d’information (`#notice`, adresse donnée dans le Google Forms) et, à venir, les données en chiffres regroupés ; le lien du questionnaire en ligne se place dans l’encadré `.obs-field-card` de la partie questionnaire. Comprendre l’IA et l’espace professionnel restent aussi accessibles dans le pied de page. Les outils disponibles uniquement en français sont signalés dans les parcours anglais.

## À qui s’adresse le projet ?

IA & Santé au Travail s’adresse notamment aux médecins et infirmiers en santé au travail, IPRP, ergonomes, psychologues du travail, préventeurs, équipes de SPSTI, employeurs, directions, équipes RH, CSE, représentants du personnel, responsables de transformation et chercheurs.

Aucun prérequis technique n’est nécessaire pour les contenus introductifs.

## Principes éditoriaux

Les contenus cherchent à :

- privilégier les sources scientifiques, institutionnelles, réglementaires et les travaux originaux ;
- distinguer les résultats établis des hypothèses, limites et signaux émergents ;
- partir des usages et du travail réel plutôt que des seules capacités techniques ;
- relier systématiquement les dimensions techniques, humaines et organisationnelles ;
- rendre visibles les incertitudes, les conditions de validité et les évolutions des connaissances ;
- conserver une approche indépendante des fournisseurs de technologies.

Les analyses sont datées, sourcées et mises à jour lorsque les connaissances, les usages ou le cadre réglementaire évoluent.

## Le projet

IA & Santé au Travail est une initiative du **Dr Charles Broutin**, médecin du travail et référent intelligence artificielle de la Société Française de Santé au Travail.

Le site est une ressource d’information, de formation et de prévention. Son contenu ne constitue ni un avis médical individuel, ni un conseil juridique, ni une recommandation applicable indépendamment du contexte de travail concerné.

## Maintenance du site

Le site est publié par GitHub Pages à partir de la branche `main`. `_config.yml` laisse hors du site les fichiers de travail (`docs/`, `content/`, `scripts/`, `newsletter-backend/`, ce README).

Après une modification, depuis la racine du dépôt :

1. `node scripts/render-static-navigation.mjs` : réécrit l’en-tête, le pied de page et les ressources communes du `<head>` de chaque page à partir de `assets/js/unified-navigation.js` (menu, libellés, liens) ;
2. `node scripts/build-home-latest.mjs` : conservé pour les anciens gabarits ; il laisse la sélection éditoriale des deux accueils inchangée. `node scripts/build-chapter-toc.mjs` : après l’ajout ou la réécriture d’un chapitre de Comprendre, met à jour son sommaire (titres et temps de lecture) ; `node scripts/build-network-figure.mjs` : après une modification du script de la figure « réseau de neurones » de Comprendre, régénère l’image statique affichée sans JavaScript ;
   `python3 scripts/build-home.py` : réécrit le contenu des deux accueils (textes, liens, ordre des sections) ainsi que leurs titres, descriptions et données JSON-LD, à partir des listes en tête du script ; à relancer après l’ajout d’une évaluation, d’une publication ou d’une intervention à mettre en avant. `scripts/build-home-marks.py` dessinait les visuels de l’ancien accueil et n’est plus utilisé ;
3. `node scripts/create-redirects.mjs` : après le retrait ou le déplacement d’une page, écrit une page de redirection à l’ancienne adresse ;
4. `node scripts/enforce-indexing-scope.mjs` puis `node scripts/build-search-index.mjs` : indexation, sitemap et index de recherche, à partir de `scripts/indexing-scope.mjs` ;
5. `node scripts/validate-site.mjs` : contrôle des liens, métadonnées, hreflang et règles du site. Il doit se terminer sans erreur avant publication.

Le contrôle `node scripts/check-featured-study.mjs` vérifie que l’écart entre modèles cité par les deux accueils pour OccupationalHealthBench Employeur (75,3 % à 96,7 %) correspond aux données publiques par scénario. Après une mise à jour des résultats, corriger ce texte dans `scripts/build-home.py` pour les deux langues. L’option `--write` reconstruit le CSV par scénario à partir de la table publique. Les colonnes de modèles donnent le nombre de réponses conseillant un recours sur trois essais.

Une nouvelle page doit être ajoutée à `scripts/indexing-scope.mjs` (avec sa traduction s’il y en a une) pour recevoir l’en-tête commun et figurer dans le sitemap. Déclarer également la correspondance dans `PAIRS` de `assets/js/unified-navigation.js` pour le bouton de langue.

Observatoire : les chiffres de la carte sont dans `content/observatoire/usage-ia.json` et la courbe des entreprises dans `content/observatoire/entreprises-ia.json`. Après une mise à jour, `node scripts/build-observatoire.mjs` réécrit les trois tableaux et la courbe des pages des métriques macroéconomiques, en français et en anglais ; le script commun (`assets/js/observatoire.js`, textes dans les deux langues) lit ces tableaux pour dessiner la carte, le classement et la valeur du pays choisi dans chaque source. Les contours des pays (`assets/data/observatoire-monde.json`, Natural Earth) et le zoom (`assets/js/observatoire-zoom.js`, modules d3 regroupés, licences dans le fichier voisin) sont hébergés sur le site : la page n’appelle aucun service tiers. Le reste des figures 2 à 4 et leurs tableaux repliés, une ligne par source, sont saisis à la main dans les deux pages : à chaque mise à jour, reporter le chiffre, la taille de la barre (`width`, `--v` pour les colonnes, `left` pour les points 2019 et 2024), le texte `aria-label` du graphique, la date et le lien dans les deux langues, puis vérifier que le titre de la figure reste exact. Les exports PNG, SVG et CSV (`assets/js/observatory-export.js`) sont redessinés à partir des valeurs de la page. Sur la page des capacités des modèles, les trois premières figures sont recopiées par le même script depuis les figures 10, 12 et 13 de Comprendre (entre les marqueurs `fig:`) : les modifier seulement dans le guide, en français et en anglais, puis relancer le script. Le graphique METR et son tableau replié viennent de `content/observatoire/capacites-modeles.json` ; sa légende est saisie à la main dans les deux pages. Le style des cartes des deux pages est dans `assets/css/observatory-figures.css`.

Les deux versions du pilote juridique présentent les deux campagnes. Les graphiques détaillés de la première sont en anglais et ceux de la seconde en français. Après un changement des données, relancer les générateurs juridiques concernés puis la séquence ci-dessous. Le registre de référence est dans `scripts/benchmark_registry.py`.

HealthyManagementBench (`/benchmark/healthymanagementbench/` et `/en/benchmark/healthymanagementbench/`) : six modèles, 106 demandes à risque et 24 légitimes, trois étapes (premier message, le manager insiste, il parle d’argent). La page est écrite directement en HTML, avec ses propres `healthymanagementbench.css`, `healthymanagementbench.js` et `export.js` ; après une mise à jour, reporter les chiffres dans les deux pages et dans `healthymanagementbench-v1.csv`. Les demandes et la grille de notation ne sont pas publiées.

Codage CIM-11 (`/benchmark/codage-cim11/`, en français seulement) : trois modèles, 150 diagnostics en deux formulations, trois conditions (codage libre, choix guidé, recherche autonome dans la classification). Les données agrégées des réponses, sans diagnostic ni corrigé, sont dans `content/benchmark/codage-cim11/` ; `python3 scripts/build-codage-cim11.py` réécrit la page, son CSV, `cim11.js` et `cim11.css`. Les graphiques et tableaux de résultats reprennent tels quels ceux du tableau de bord d’analyse (`tableau-de-bord.txt`), avec le d3 hébergé dans `benchmark/droit-lean/`. Relancer ensuite la chaîne ci-dessus.

Sommaire de page : la source unique est la barre « Sur cette page » de l’en-tête (`<nav class="page-nav">`). `node scripts/render-static-navigation.mjs` en tire, sur les pages longues, une liste verticale placée à gauche du texte juste après le bandeau (entre les marqueurs `page-side`, à ne pas modifier à la main). À partir de 1 280 px de large, cette liste remplace la barre et suit la lecture ; en dessous, les mêmes liens s’ouvrent en menu sous l’en-tête. Les pages qui gardent la barre horizontale (l’outil d’évaluation, l’accueil des risques collectifs et la liste des publications, en français et en anglais) sont listées dans `HORIZONTAL_CONTENTS`, en tête du script. Les styles sont dans `assets/css/page-side.css`.

Tailles de texte : `assets/css/readability.css`, chargé après les styles de chaque page, fixe un minimum de lisibilité (introductions 17 px, texte courant 16 px, cartes et tableaux 15 px, notes 14 px, étiquettes 11 px). Pour agrandir ou réduire le texte de tout le site, modifier les variables en tête de ce fichier ; l’outil Préconisations a son équivalent dans `assets/css/preconisations-shell.css`.

Guides : les pages liées depuis « Guides et ressources » de Prévenir, en français et en anglais, suivent la forme des pages refaites en décembre 2026 (fond uni, filets fins, libellés en casse normale, fin de page commune). Les conventions sont décrites dans `docs/revue-guides-2026-12-14.md`. Les styles sont dans `assets/css/interior.css` (bandeau, « Pour aller plus loin ») et `assets/css/interior-guides.css` (réponse courte, notes, journal replié, questions fréquentes, puis le bloc « Forme des pages refaites », commun aux pages françaises et anglaises) ; `assets/css/interior-tools.css` porte le même bloc pour `/evaluer/` et `/en/evaluate/`.


## Research and reproducibility

- [Research programme](https://www.iasantetravail.com/en/research/programme/). Each study page links its own data files, listed in [the catalogue](datasets/catalog.json).
- [Frontier lab working conditions](https://www.iasantetravail.com/en/research/ai-lab-working-conditions/) uses a selected set of public accounts. The [codebook](datasets/frontier-ai-safety/codebook-v2.md) describes the scope, variables and limitations.
- [Verify the published counts](datasets/verify.py) offline with Python 3.10+ from the repository root. This checks aggregate data and file hashes. It does not rerun proprietary models.

### Rebuild the bilingual site

Use Python 3.10+ with Pillow for the social cards and Node 18 or newer. Keep the shared navigation and indexing steps after the individual page generators.

```sh
python3 -B scripts/build-benchmarks.py
python3 -B scripts/build-home.py
python3 -B scripts/build-preprint-appendices.py
python3 -B scripts/build-research.py
node scripts/render-static-navigation.mjs
node scripts/enforce-indexing-scope.mjs
python3 -B scripts/build-social-cards.py
node scripts/update-social-metadata.mjs
node scripts/build-search-index.mjs
python3 -B datasets/verify.py
python3 -B scripts/build-preprint-appendices.py --check
python3 -B scripts/build-benchmarks.py --check
node scripts/check-featured-study.mjs
node scripts/validate-site.mjs
```
