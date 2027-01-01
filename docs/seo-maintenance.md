# Référencement et navigation statique

Les pages indexables sont déclarées par paires FR/EN dans `scripts/indexing-scope.mjs`. Chaque page conserve son URL canonique, ses trois liens de langue, un titre et une description propres.

Après une modification de page ou l’ajout d’une paire, suivre l’ordre décrit dans le README (« Maintenance du site ») :

```sh
node scripts/render-static-navigation.mjs
node scripts/build-home-latest.mjs        # après une nouvelle lecture
node scripts/build-chapter-toc.mjs        # après la réécriture d’un chapitre de Comprendre
node scripts/build-network-figure.mjs     # après une modification du script de la figure « réseau de neurones »
node scripts/create-redirects.mjs         # après le retrait ou le déplacement d’une page
node scripts/enforce-indexing-scope.mjs
node scripts/build-search-index.mjs
node scripts/validate-site.mjs
```

`update-social-metadata.mjs` et `sync-bilingual-indexing.mjs` ne servent qu’après un changement des images de partage ou des correspondances de langue.

La navigation et le pied de page utilisent une source unique, `assets/js/unified-navigation.js`, partagée entre la génération HTML et l’amélioration JavaScript. Ne pas modifier à la main les blocs générés. Ajouter les nouvelles correspondances de langue dans ce fichier et dans `docs/fr-en-route-map.json`. Préserver les sommaires propres à chaque page. Les pages indexables doivent être parcourables sans JavaScript, y compris sur mobile.

Les aperçus de partage sont réservés aux métadonnées et ne changent pas le visuel des pages. Pour les régénérer : `python3 scripts/build-social-cards.py` (Pillow nécessaire). Leurs polices sont celles déjà présentes dans `assets/fonts/`.

Les deux publications ont chacune une page détaillée et une traduction anglaise. Leur JSON-LD distingue le résumé publié sur ce site (`Article`) de l’article scientifique cité (`ScholarlyArticle`) : conserver les dates et les sources propres à chacun. Le preprint « La santé au travail, condition de la sécurité des modèles d’IA frontières » est publié en texte intégral, en français et en anglais ; la version anglaise est déposée sur Zenodo (doi:10.5281/zenodo.25873996). Depuis la version 2.1, les témoins n’y sont désignés que par un numéro et une fonction : ne remettre ni leurs noms, ni les liens dont l’adresse les contient, dans les pages, les données ou les PDF. Les deux PDF au nom de 2026 sont des copies des PDF de 2027, gardées pour les anciens liens. Le JSON-LD du preprint est un `ScholarlyArticle` dont `creativeWorkStatus` vaut `Preprint`, et ses figures conservent leur propre feuille de style, isolée sous `.viz`. La page Publications reste un aperçu, dans l’ordre preprint, étude INRS, puis revue sur les LLM et les risques psychosociaux. Les anciens liens vers ses sections restent valides.

Mettre à jour les dates de contenu uniquement après une révision réelle. Conserver les limitations et les niveaux de preuve dans les résumés. La ressource `/agents/` reste en `noindex`, hors du sitemap et de la recherche interne. Les anciennes notes `/research/` ont été fusionnées dans les Lectures en octobre 2026 : leurs adresses redirigent vers la lecture correspondante (`scripts/create-redirects.mjs`). Les demandes de liens externes et l’accès aux outils Search Console/Bing sont des démarches distinctes ; ces modifications techniques ne garantissent ni un classement ni une citation par un moteur génératif.

Le dossier CSE regroupe `/cse/` (référentiel), `/cse/jurisprudence/` et sa traduction `/en/cse/case-law/` (chronologie des décisions), `/cse/courrier-medecin-du-travail/` et `/risques-prevention/duerp/` (en français uniquement). Leurs blocs communs (encadré « En bref », cartes, tableau des décisions, journal des mises à jour) sont stylés par `assets/css/cse-reference.css`. Une décision de justice figure à quatre endroits : la liste courte de `/cse/` et de `/en/cse/`, et le tableau des deux pages de chronologie. Pour en ajouter une, compléter les quatre, indiquer la source réellement consultée, dater le journal des mises à jour de chaque page et mettre à jour `dateModified` ainsi que `lastmod` dans `scripts/indexing-scope.mjs`. La FAQ balisée (`FAQPage`) doit reprendre toutes les questions visibles.

Avant publication, vérifier les interactions dans les deux langues et les mises en page mobiles. La validation doit porter sur les fichiers de la version à publier, sans y inclure les brouillons locaux non suivis par Git.

## Visibilité dans les moteurs et les assistants

Le HTML présente les réponses, les auteurs, les sources et les limites sans dépendre de JavaScript. Les pages de chaque étude OccupationalHealthBench partagent un identifiant de jeu de données et les mêmes téléchargements CSV. Conserver un lien visible par fichier et mettre à jour les distributions JSON-LD en même temps que les données.

La génération des index de recherche reconstruit aussi `llms.txt` à partir des titres et descriptions des pages publiques. Les ressources complémentaires sont déclarées dans `scripts/resource-directory.mjs`. Ce répertoire est facultatif. Google utilise son index de recherche et ignore ce fichier pour le classement.

- [ChatGPT Search](https://developers.openai.com/api/docs/bots) et [Perplexity](https://docs.perplexity.ai/docs/resources/perplexity-crawlers) utilisent respectivement `OAI-SearchBot` et `PerplexityBot`. Vérifier les règles de l’hébergeur en cas de réponse 403.
- [Google](https://developers.google.com/search/docs/fundamentals/gen-ai-controls) distingue Googlebot, le réglage de la recherche générative dans Search Console et Google-Extended. Ce dernier contrôle aussi certains usages d’entraînement. Les règles générales du site continuent de s’appliquer à Google-Extended.
- L’acceptation d’une notification IndexNow ne confirme ni l’indexation ni une citation.

### Mesure après publication

Comparer deux périodes complètes de 28 jours, de même durée et avec les mêmes filtres de langue, de pays et d’appareil. Après la publication du 11 décembre 2026, comparer par exemple le 13 novembre au 10 décembre avec le 12 décembre au 8 janvier 2027, une fois les données disponibles. Tenir compte des congés de fin d’année et de la refonte de l’accueil.

1. Dans Search Console, filtrer par page puis par requête. Relever les impressions, les clics, le taux de clic et la position. Suivre séparément la prévention, les risques psychosociaux, l’évaluation de projet, la stratégie et la formation en SPST, puis les requêtes anglaises sur la sécurité de l’IA et la santé au travail.
2. Examiner séparément le rapport sur les fonctionnalités génératives de la recherche Google, s’il est disponible pour la propriété.
3. Dans les données d’audience déjà recueillies avec consentement, comparer les pages d’entrée par source de session (`chatgpt.com`, `perplexity.ai`, `gemini.google.com`, sous-domaines compris). Un clic sans référent peut échapper à ce comptage. Le questionnaire sans mesure d’audience reste exclu.
4. Pour mesurer les citations sans clic, répéter les mêmes questions non orientées en français et en anglais, avec la recherche web activée. Conserver la date, le service, la langue, la question, les URL citées et l’exactitude des chiffres repris. Distinguer une mention du nom d’un lien effectif. Un échantillon de réponses ne donne pas une part de marché.

## IndexNow (Bing, Yandex and the engines that read it)

The verification file `771b506613ae4c649b15e86f9ea26044.txt` at the site root holds the IndexNow key. The key is public by design: search engines read that file to check that a submission comes from this site. After a publication, once GitHub Pages has deployed, send the canonical addresses that changed:

```
INDEXNOW_KEY=771b506613ae4c649b15e86f9ea26044 node scripts/submit-indexnow.mjs https://www.iasantetravail.com/evaluer/ https://www.iasantetravail.com/comprendre/
```

The workflow `.github/workflows/indexnow.yml` does this automatically: after each successful GitHub Pages deployment it compares the deployed commit with the previous deployment, keeps the changed pages that are listed in `sitemap.xml` (`scripts/indexnow-changed-urls.mjs`) and submits them. To resend a range by hand, run the workflow from the Actions tab with the commit to compare from. If the key changes, update the key file at the root and `INDEXNOW_KEY` in the workflow.

Google does not read IndexNow: for Google, use the URL inspection tool in Search Console, or wait for the sitemap to be read again.

## Short answers and FAQ blocks

`assets/css/page-answers.css` styles the short-answer panel (`.page-brief`), the FAQ (`.page-faq`), the table of axes (`.page-axes`) and the step lists of the audience pages (`.pa-steps`). It carries fallbacks for every colour and font, so it also works on guides that inline their tokens. When a visible FAQ changes, update the `FAQPage` node of the page's structured data so that both list the same questions.

## Pages that restate another page

Three groups of pages repeat content that is maintained elsewhere. When the source changes, update them in the same commit.

- **Short pages of the guide** (`/comprendre/llm/`, `/comprendre/ia-agentique/`, `/comprendre/hallucinations-ia/`, `/comprendre/benchmarks-ia/`, `/comprendre/agi/`): each one summarises a chapter of `/comprendre/`. The dated figures (benchmark leaders, METR time horizon, Remote Labor Index, statements about AGI) come from the guide: change them in both places and add a line to the page's update log.
- **Audience pages** (`/recommandations/medecin-du-travail/`, `/employeur/`, `/preventeur/`, `/salarie/`, `/chercheur/`): each one is the flowchart of `/recommandations/` in continuous reading. The questions, recommendations, legal references and sources must stay word for word those of the flowchart.
- **Fact-sheet table** on `/outils/fiches-prevention/` and its English page: the changes, warning signs and DUERP questions come from the six axes of the psychosocial-risk page.

`/recommandations/charte-ia/` draws on the SPST guide (Présanse charter, shadow AI), the flowcharts and the court-decision timeline: a new decision about a usage charter belongs there too.

Hub pages (`/parcours/…`) repeat the heading of each page they list, in the link, its `aria-label` and the `ItemList` structured data: change all three when a heading changes.
