# Modèle 905 · Correspondance métier pour PostgreSQL

> Cette transmission documente l’évolution de sa version. Les règles en vigueur sont consolidées dans le [contrat métier canonique 914](CONTRAT-METIER-CANONIQUE.md).

Le contrat ci-dessous décrit la reconstruction SQLite de Montagny. Les identifiants de localisation sont des clés textuelles. Chaque colonne applicable est une FK obligatoire dont la valeur par défaut est la clé 99 de son propre référentiel.

| Famille | cote_id | position_id | rive_id |
| --- | --- | --- | --- |
| parties_physiques | oui | | |
| structures_constitutives, ouvrages_hydrauliques, ouvrages_particuliers, equipements_mesure, cheminements, vegetation | oui | oui | |
| desordres | oui | oui | |
| prestations | oui | oui | oui |
| observations, photos, quatre familles racines, digues, troncons_virtuels et composantes AH | | | |

Pour une prestation, une rive définie exige un parent direct dans `cours_eau`. Un changement de parent réévalue cette règle. Côté et Position se renseignent indépendamment de la famille du parent et de ses propres valeurs.

## Clés et correspondances

Dans les deux premières tables, préfixer le numéro par `RefCote:` ou `RefPosition:`. La troisième utilise `RefRive:`. Le libellé et la clé sont deux attributs distincts.

| Ancien côté | Nouveau numéro | Libellé | Traitement |
| --- | --- | --- | --- |
| 1 Rivière, 3 Etang/Canal, 4 Mer | 1 | Côté eau | Regroupement |
| 2 Terre | 2 | Côté terre | Direct |
| 5 Deux côtés de la digue | 5 | Les deux côtés | Direct |
| 99 Indéfini ou NULL dans une colonne conservée | 99 | Indéfini | Normalisation |
| 6 Crête, 7 Amont, 8 Aval | | | Supprimés. Examiner chaque usage réel avant reprise |

| Ancienne position | Nouveau numéro | Libellé | Traitement |
| --- | --- | --- | --- |
| 11 Berge | 11 | Berge | Direct |
| 6 Talus digue | 6 | Talus | Généralisation |
| 8 Crête | 8 | Crête | Direct |
| | 16 | Risberme | Nouvelle entrée |
| 10 Franc-bord | 10 | Franc-bord | Direct |
| | 17 | Lit | Nouvelle entrée |
| 7 Plusieurs parties de la digue | 7 | Plusieurs parties | Généralisation |
| 99 Indéfini ou NULL dans une colonne conservée | 99 | Indéfini | Normalisation |
| 3 Pied de digue, 4 Talus risberme, 5 Sommet risberme, 9 Hors de la digue, 12 Talus/Risberme/Pied de digue, 13 Coursier, 14 Pied de Coursier, 15 Fossé | | | Supprimés. Aucun reclassement automatique défini |

« Pied d’ouvrage » est absent du référentiel SQLite 904 distribué. Une source externe employant ce terme demande une analyse métier.

| Ancienne rive | Clé définitive | Libellé |
| --- | --- | --- |
| Gauche | RefRive:1 | Gauche |
| Droite | RefRive:2 | Droite |
| Les deux | RefRive:3 | Les deux |
| Indéfinie, Indéfini ou NULL | RefRive:99 | Indéfini |

Les anciennes chaînes de prestation « Berge », « Crête » et « Indéfini » deviennent respectivement les positions 11, 8 et 99 avec le côté 99. « Talus côté rivière / stockage » devient position 6 et côté 1. « Talus côté terre » devient position 6 et côté 2. Les deux valeurs composites sont absentes de Montagny. La rive hors cours d’eau devient 99. Les colonnes `type_rive_id`, `position_id` et `typologie_troncon_id` disparaissent de `parties_physiques`. Le catalogue `typologies_troncon` est retiré. La nature d’une partie physique continue de dépendre de `type_partie_id`. La nature d’une structure continue de dépendre de `types_structure`.

## Filiation et désignation

Les racines sont `systemes`, `ah`, `cours_eau` et `sites_terrestres`. Chacun des autres objets exige un parent unique parmi ses FK patrimoniales préexistantes. Les ouvrages particuliers admettent digue, ouvrage AH, stockage AH, section AH ou site terrestre. Les équipements de mesure admettent les quatre premiers. Un cours d’eau descriptif sur un AH ou une digue reste une localisation. Le transfert présente les deux parents, contrôle la révision, puis remplace ensemble les FK dans une transaction. Tout échec conserve la filiation antérieure.

| Enfant | Parents patrimoniaux autorisés, exactement un par objet |
| --- | --- |
| Digue | Système d’endiguement |
| Tronçon virtuel | Digue |
| Section, ouvrage ou stockage AH | Aménagement hydraulique |
| Partie physique | Digue, section AH, ouvrage AH |
| Structure constitutive, ouvrage hydraulique, équipement de mesure | Digue, section AH, ouvrage AH, stockage AH |
| Ouvrage particulier, cheminement, végétation | Digue, section AH, ouvrage AH, stockage AH, site terrestre |
| Désordre | Digue, section AH, ouvrage AH, stockage AH, site terrestre ou une des sept familles secondaires |
| Observation | Les douze parents possibles d’un désordre, ou un désordre |
| Prestation | Les douze parents possibles d’un désordre, ou un cours d’eau |
| Photographie de surveillance | Observation |

Les vingt familles de l’inventaire disposent de `designation`, libellé « Désignation ». Pour `ah`, `ah_ouvrage`, `ah_stockage`, `digues`, `cours_eau` et `sites_terrestres`, il reprend `nom`. Pour `prestations`, il reprend `intitule`. Les sections AH et tronçons virtuels disposent d’une désignation facultative, avec un libellé calculé en son absence. Les systèmes conservent dans Montagny leurs quatre anciens `libelle`. Le choix entre un libellé et une désignation historiques tous deux renseignés relève de la migration institutionnelle. Les nomenclatures, prestataires, techniciens, communes et contours territoriaux conservent leurs conventions.

Les vues QGIS, le contexte d’écriture SpatiaLite et le contrôle différé de la prestation sont des choix d’implémentation locaux. Les vérifications effectuées et les conditions de recette se trouvent dans le [rapport SQLite](historique.md).
