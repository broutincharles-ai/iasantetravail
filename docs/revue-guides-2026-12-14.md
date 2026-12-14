# Revue des guides de « Prévenir » — 14 décembre 2026

Périmètre : les pages liées depuis la section « Guides et ressources » de `/parcours/prevenir/`, en français, et les pages du même gabarit (fiches courtes de Comprendre, pages CSE, DUERP, repères du médecin du travail). Cette passe porte sur les redites, la présentation et la clarté ; elle ne remplace pas une vérification des sources.

## Conventions retenues

**Bandeau.** Dans cet ordre : rubrique parente (un lien, seulement quand la page a une page parente), titre, chapeau, signature (« Par le Dr Charles Broutin, médecin du travail · Mis à jour le … »), puis un bouton au plus, réservé à un outil ou à la version interactive. Plus de fil d’Ariane au-dessus du bandeau ni de surtitre qui redit le titre. Les tailles sont fixées dans `assets/css/interior.css` pour tous les gabarits (`.artwork-free-hero`, `.rc-hero`, `.eval-hero`, `.article-masthead`, `.chapter-hero`).

**Premier bloc.** « L’essentiel » partout (plus de « En bref » ni d’étiquette « Réponse directe »). La réponse courte est un paragraphe d’ouverture, sans encadré.

**Sections.** Titres en Newsreader 40 px, surtitres en capitales 11 px, mêmes marges entre sections (`assets/css/interior-guides.css`, `interior-tools.css`). Un surtitre ne reste que s’il apporte une information (numéro d’étape, sujet) ; ceux qui paraphrasaient le titre ont été retirés.

**Encadrés.** Aucune barre latérale de couleur : le fond ou un filet fin suffit.

**Fin de page.** Dans cet ordre : « Questions fréquentes » (intitulé unique, toutes repliées), note de portée, « Journal des mises à jour » replié (`<details class="update-log">`), puis « Pour aller plus loin » : six liens au plus, sans doublon avec les liens déjà donnés dans la page. Les gabarits sans grille de liens utilisent `.page-next-links` (`interior.css`) dans une section de leur propre classe.

**Questions fréquentes.** Elles sont conservées avec leur balisage `FAQPage`. Une question déjà posée en titre dans la même page est retirée de la liste ; l’entrée JSON-LD reprend alors le texte visible sous ce titre.

**Dates.** « Mis à jour le » et `dateModified` passent au 14 décembre 2026 sur les pages dont le contenu a changé ; `scripts/indexing-scope.mjs` porte la même date pour le sitemap.

## Relevé page par page

| Page | Intervention |
| --- | --- |
| `/recommandations/` | Surtitre et source périmée des principes retirés (« Accueil d’iasantetravail.com… » renvoyait à l’ancien accueil) ; signature et titre des questions fréquentes alignés. |
| `/recommandations/employeur/`, `salarie/`, `chercheur/`, `medecin-du-travail/`, `preventeur/` | « À faire quelle que soit la situation » résumé en une phrase (le détail reste dans le parcours) ; « Outils et ressources » et « Pour aller plus loin » réunis en six liens ; un seul bouton vers le logigramme ou le calculateur. |
| `/recommandations/charte-ia/` | Titre de « L’essentiel » : « Qu’est-ce que le shadow IA ? » ; la même question est retirée des questions fréquentes ; six liens en fin de page. |
| `/cse/` | « En bref » devient « L’essentiel », une seule date ; note « Jurisprudence 2025-2026 » retirée (elle redisait la chronologie) ; question déjà posée en titre retirée ; six liens. |
| `/risques-prevention/psychosociaux/` | Fil d’Ariane remplacé par le lien « Risques et prévention » ; thèse centrale et chaîne système → santé remontées avant les six axes ; un seul renvoi vers l’outil d’évaluation, en fin de page ; signature répétée en bas retirée, date de vérification gardée avec les sources. |
| `/droit-gouvernance/` | « En bref » devient « L’essentiel » ; date de vérification des sources unique (27 août 2026, celle du bloc Sources) ; phrase répétée sur « la marque du logiciel » retirée ; carte d’auteur remplacée par « Pour aller plus loin ». |
| `/ia-en-spst/` | Titres 01, 07, 08 et 09 reformulés (la question en titre, la formule dans l’introduction) ; questions fréquentes en accordéon ; « Pour aller plus loin » ajouté. |
| `/ia-en-spst/strategie/`, `formation/` | Boutons de défilement retirés ; titre de « L’essentiel » de la page Formation explicité, question en double retirée. |
| `/evaluer/` | Fil d’Ariane remplacé par le lien « Outils » ; « Aide gratuite, sans inscription » passe dans la ligne sous les boutons ; le surtitre « Pour aller plus loin » de la méthode devient « Suivi et méthode ». |
| `/comprendre/hallucinations-ia/` et les quatre autres fiches | « / Fiche courte » retiré du surtitre ; un bouton vers le chapitre du guide ; six liens (les autres fiches, le guide, les recommandations). |
| `/parcours/comprendre/`, `/parcours/ia-sante-travail/` | Fil d’Ariane et surtitre remplacés par le lien « Prévenir ». |
| Lectures | Citation en exergue sans barre latérale (feuille commune à toutes les lectures) ; textes inchangés. |

Les pages anglaises reçoivent les styles communs (bandeau, encadrés, titres) ; leur contenu n’a pas été modifié.

## Contrôles

- 120 pages capturées à 1440 px avant et après ; les pages hors périmètre ne changent que par le bandeau commun.
- Pages du périmètre vérifiées à 1440 et 390 px : aucun débordement, aucune erreur en console ; onglets, checklist, calculateur, matrice et questionnaire testés.
- `node scripts/validate-site.mjs` sans erreur.
