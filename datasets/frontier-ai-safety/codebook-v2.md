# Conditions de travail et sécurité de l’IA / Working conditions and AI safety

Version 2 · Charles Broutin · 28 décembre 2026 / 28 December 2026  
[Prépublication](https://www.iasantetravail.com/publications/sante-travail-securite-modeles-frontieres/#tabA1) · [Preprint](https://www.iasantetravail.com/en/publications/occupational-health-frontier-ai-safety/#tabA1)  
[CSV](https://www.iasantetravail.com/datasets/frontier-ai-safety/coding-v2.csv) · [JSON](https://www.iasantetravail.com/datasets/frontier-ai-safety/coding-v2.json)  
Version 1 : [CSV](https://www.iasantetravail.com/datasets/frontier-ai-safety/coding-v1.csv) · [JSON](https://www.iasantetravail.com/datasets/frontier-ai-safety/coding-v1.json) · [MD](https://www.iasantetravail.com/datasets/frontier-ai-safety/codebook-v1.md)

## Périmètre

Une ligne correspond à un témoignage du tableau A1. Le corpus réunit 73 témoignages publics de chercheurs et d’ingénieurs parus de janvier 2024 à décembre 2026. La sélection est ciblée, sans tirage aléatoire. Les résultats décrivent les récits retenus et ne permettent d’estimer ni une prévalence ni un effet causal. Les 16 documents de contexte du tableau A2 et les 14 incidents du tableau 1 sont distincts et ne figurent pas dans ces fichiers.

Les fichiers contiennent les codes des six dimensions du rapport Gollac et ceux des effets rapportés sur la qualité du travail. Ils excluent noms, extraits et données de santé. Les identifiants renvoient à des sources publiques et ne garantissent donc pas l’anonymat. Pour consulter la justification d’un code, suivre l’identifiant correspondant dans le tableau A1, par exemple [T01](https://www.iasantetravail.com/publications/sante-travail-securite-modeles-frontieres/#row-T01). Citer la version de la prépublication et respecter les droits des sources originales.

## Scope

Each row represents one of 73 public accounts by researchers and engineers published between January 2024 and December 2026, as listed in Table A1. The targeted sample supports neither prevalence estimates nor causal inference. The 16 background documents in Table A2 and the 14 incidents in Table 1 are separate and excluded.

These files provide codes for the six dimensions of the Gollac framework and reported effects on work quality. Names, quotations and health data are excluded. The identifiers map to public sources, so anonymity is not guaranteed. To verify the rationale and source for each code, follow the corresponding identifier in Table A1, for example [T01](https://www.iasantetravail.com/en/publications/occupational-health-frontier-ai-safety/#row-T01). Cite the preprint version and respect the rights of the original sources.

## Changements depuis la version 1

34 témoignages ajoutés (T40 à T73), dont 15 parus avant le 30 septembre 2026. T33 recodé après la publication de la déclaration sous serment du témoin : intensité E, autonomie S, rapports sociaux E, qualité E, famille secu. Les autres codes de la version 1 sont inchangés. Convention ajoutée : le rythme de développement du secteur, invoqué seul comme raison d’un départ, n’est pas codé comme intensité du travail dans les témoignages ajoutés.

## Changes since version 1

34 accounts added (T40 to T73), 15 of which had been published by September 30, 2026. T33 recoded after the publication of the witness’s sworn declaration: intensity E, autonomy S, social relations E, quality E, family secu. All other version 1 codes are unchanged. Convention added: the pace of development across the sector, given alone as a reason for leaving, is not coded as work intensity in the added accounts.

## Champs / Fields

| Champ / Field | Français | English |
| --- | --- | --- |
| id | Identifiant du témoignage, de T01 à T73 | Account identifier, T01 through T73 |
| int | Intensité et temps de travail | Work intensity and working time |
| emo | Exigences émotionnelles | Emotional demands |
| aut | Autonomie et marges de manœuvre | Autonomy and room for maneuver |
| rap | Rapports sociaux au travail | Social relations at work |
| val | Conflits de valeurs | Value conflicts |
| ins | Insécurité de la situation de travail | Insecurity of the work situation |
| quality | Effet défavorable rapporté sur la qualité du travail, E ou S | Reported adverse impact on work quality, E or S |
| family | Famille principale de cet effet, attribuée après codage | Primary impact category assigned after coding |
| added_in_version | Version de l’étude où le témoignage a été ajouté, 1 ou 2 | Version of the study in which the account was added, 1 or 2 |

## Codes

| Code | Français | English |
| --- | --- | --- |
| E | Facteur ou effet explicite | Explicit factor or effect |
| S | Facteur ou effet suggéré par le récit | Factor or effect suggested by the account |
| R | Ressource protectrice sur un axe de Gollac | Protective resource on a Gollac dimension |
| CSV vide / JSON null | Non codé, sans preuve d’absence | Uncoded, which does not establish absence |

## Familles / Impact categories

| Code | Français | English |
| --- | --- | --- |
| secu | Sécurité des systèmes | System safety |
| rech | Recherche et publication | Research and publication |
| prod | Produit et technique | Product and engineering |
| comp | Compétences | Skills |
| coop | Coopération et créativité | Cooperation and creativity |
| np | Effet non précisé (version 1 seulement) | Unspecified impact (version 1 only) |

## Vérification / Checks

Pour compter les situations à risque sur un axe, additionner E et S. Les ressources R sont comptées séparément. Pour les conflits de valeurs, 48 E et 13 S donnent 61 témoignages sur 73. La qualité du travail est en cause dans 46 témoignages, dont 29 portent sur la sécurité des systèmes.

For each dimension, count E and S together and report R separately. Value conflicts appear in 61 of 73 accounts, with 48 E and 13 S. Of the 46 accounts reporting impaired work quality, 29 concern system safety.

## Citation

Broutin C. Occupational health as a condition for frontier AI safety. Preprint, version 2, 28 December 2026, Table A1. IA & Santé au Travail. [Coding data, version 2](https://www.iasantetravail.com/en/publications/occupational-health-frontier-ai-safety/#coding-data).
