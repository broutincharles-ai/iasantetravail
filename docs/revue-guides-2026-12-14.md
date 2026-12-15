# Revue des guides de « Prévenir » — 14 et 15 décembre 2026

Périmètre : les pages liées depuis la section « Guides et ressources » de `/parcours/prevenir/`, en français, et les pages du même gabarit (fiches courtes de Comprendre, pages CSE, DUERP, repères du médecin du travail). Cette passe porte sur les redites, la présentation et la clarté ; elle ne remplace pas une vérification des sources.

## Forme commune

Les guides reprennent la forme des pages refaites en décembre 2026 (Sécurité de l’IA, Prévenir, IA et risques psychosociaux, IA et emploi).

**Bandeau.** Dans cet ordre : rubrique parente (un lien, seulement quand la page a une page parente hors du menu), titre, chapeau, signature (« Par le Dr Charles Broutin, médecin du travail · Mis à jour le … »), puis un bouton au plus, réservé à un outil ou à la version interactive. Plus de fil d’Ariane au-dessus du bandeau ni de surtitre qui redit le titre. Les mesures sont celles de Sécurité de l’IA ; elles sont fixées dans `assets/css/interior.css` pour tous les gabarits (`.artwork-free-hero`, `.rc-hero`, `.eval-hero`, `.article-masthead`, `.chapter-hero`).

**Sections.** Fond uni, filet fin de la largeur de la colonne entre deux sections, titre en Newsreader 40 px puis introduction en dessous. Les surtitres de section (« 01 / Cadre », « Enjeux »…) restent dans le HTML mais ne sont plus affichés. Seul « L’essentiel » reste visible au-dessus du premier bloc (`.cse-kicker.is-essentiel`).

**Libellés.** En sans-serif et en casse normale, 14 px, graisse 600. Plus de police à chasse fixe ni de petites capitales dans les guides : la variable `--mono` est ramenée à la police sans-serif sur ces pages.

**Encarts.** Bord fin et fond clair, sans damier ni barre latérale de couleur. Les colonnes ouvertes portent un filet foncé au-dessus.

**Fin de page.** Dans cet ordre : « Questions fréquentes » (intitulé unique, toutes repliées), note de portée, « Journal des mises à jour » replié (`<details class="update-log">`), puis « Pour aller plus loin » : six liens au plus, sans doublon avec les liens déjà donnés dans la page. Les gabarits sans grille de liens utilisent `.page-next-links` (`interior.css`).

**Questions fréquentes.** Elles sont conservées avec leur balisage `FAQPage`. Une question déjà posée en titre dans la même page est retirée de la liste ; l’entrée JSON-LD reprend alors le texte visible sous ce titre.

**Dates.** « Mis à jour le » et `dateModified` passent au 15 décembre 2026 sur les pages dont le contenu a changé ; `scripts/indexing-scope.mjs` porte la même date pour le sitemap.

### Où sont les règles

| Feuille | Contenu |
| --- | --- |
| `assets/css/interior.css` | Bandeau commun, grille « Pour aller plus loin ». Toutes les pages intérieures, français et anglais. |
| `assets/css/interior-guides.css` | Réponse courte, notes, journal replié, questions fréquentes, puis le bloc « Forme des pages refaites » (entre les repères `FORME-DEBUT` et `FORME-FIN`). |
| `assets/css/interior-tools.css` | Même bloc pour `/evaluer/` : surtitres retirés et libellés en casse normale autour de l’outil. |
| `assets/css/rps-refresh.css` | IA et risques psychosociaux (page refaite à part, non modifiée ici). |

Le bloc « Forme des pages refaites » est limité à `body:lang(fr)`. Les pages anglaises gardent leur présentation ; elles ne reçoivent que le bandeau commun et les encadrés sans barre latérale.

## Relevé page par page

| Page | Intervention |
| --- | --- |
| `/recommandations/` | Surtitre et source périmée des principes retirés (« Accueil d’iasantetravail.com… » renvoyait à l’ancien accueil) ; signature et titre des questions fréquentes alignés. |
| `/recommandations/employeur/`, `salarie/`, `chercheur/`, `medecin-du-travail/`, `preventeur/` | « À faire quelle que soit la situation » résumé en une phrase (le détail reste dans le parcours) ; « Outils et ressources » et « Pour aller plus loin » réunis en six liens ; un seul bouton vers le logigramme ou le calculateur. Page préventeur : la mention « fictif » des exemples passe du surtitre au texte. |
| `/recommandations/charte-ia/` | Titre de « L’essentiel » : « Qu’est-ce que le shadow IA ? » ; la même question est retirée des questions fréquentes ; six liens en fin de page ; le titre des réflexes nomme les salariés. |
| `/cse/` | « En bref » devient « L’essentiel », une seule date ; note « Jurisprudence 2025-2026 » retirée (elle redisait la chronologie) ; question déjà posée en titre retirée ; la dernière étape de la méthode reprend l’encart des autres ; six liens. |
| `/cse/courrier-medecin-du-travail/` | Deux titres complétés (« Un modèle prêt à adapter. », « Ce que le comité peut attendre de la réponse. ») : ils s’appuyaient sur le surtitre. |
| `/risques-prevention/psychosociaux/` | Page refaite à part (publication du 14 décembre). Quatre retouches pour l’aligner : signature courte, « Questions fréquentes », questions toutes repliées, « Pour aller plus loin ». |
| `/droit-gouvernance/` | « En bref » devient « L’essentiel » ; date de vérification des sources unique (27 août 2026, celle du bloc Sources) ; phrase répétée sur « la marque du logiciel » retirée ; carte d’auteur remplacée par « Pour aller plus loin » ; libellés saisis en capitales remis en casse normale. |
| `/ia-en-spst/` | Titres des sections Usages, Prioriser, Pilote et Responsabilités reformulés en questions ; trois introductions nomment leur objet (les enquêtes, l’étude publiée par l’INRS, la charte IA de Présanse) ; questions fréquentes en accordéon ; « Pour aller plus loin » ajouté. |
| `/ia-en-spst/strategie/`, `formation/` | Boutons de défilement retirés ; titre de « L’essentiel » de la page Formation explicité, question en double retirée. |
| `/evaluer/` | Fil d’Ariane remplacé par le lien « Outils » ; « Aide gratuite, sans inscription » passe dans la ligne sous les boutons ; surtitres de section retirés ; les écrans de l’outil gardent leurs repères, en sans-serif. |
| `/comprendre/hallucinations-ia/` et les quatre autres fiches | « / Fiche courte » retiré du surtitre ; un bouton vers le chapitre du guide ; six liens (les autres fiches, le guide, les recommandations). Fiche AGI et fiche Benchmarks : une introduction et un titre complétés. |
| `/parcours/comprendre/`, `/parcours/ia-sante-travail/` | Fil d’Ariane et surtitre remplacés par le lien « Prévenir ». Même gabarit que Prévenir : présentation inchangée. |
| Lectures | Citation en exergue sans barre latérale (feuille commune à toutes les lectures) ; textes inchangés. |

Non traités : le guide `/comprendre/` et l’accueil `/risques-prevention/` gardent leur présentation (ils ne sont pas liés depuis « Guides et ressources ») ; les pages anglaises.

## Contrôles

- 120 pages capturées à 1440 px sur `main` et sur la branche : 50 pages identiques, dont l’accueil, Sécurité de l’IA, Prévenir, IA et emploi, Benchmark et Observatoire. Les autres pages hors périmètre (lectures, pages anglaises) ne changent que par le bandeau commun.
- 26 pages du périmètre vérifiées à 1440, 1100, 820, 390 et 320 px : aucun débordement, aucune erreur en console.
- Aucun libellé en capitales ou à chasse fixe ne reste visible dans les guides en français, hors rubrique parente du bandeau et écrans de l’outil d’évaluation.
- Onglets, checklist, calculateur, matrice et questionnaire testés.
- `node scripts/validate-site.mjs` sans erreur.
