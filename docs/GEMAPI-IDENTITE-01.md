# GEMAPI-IDENTITE-01 — Identités métier et traçabilité

gemapi-qgis **0.9.19** et GEMAPI Terrain **0.1.1** utilisent le modèle SQLite **909**. Le technicien de suivi et le prestataire restent des attributs des prestations. Le technicien actif détermine l’auteur des écritures.

## Modèle et écriture

Les deux colonnes d’auteur des 24 tables déjà tracées sont des clés étrangères nullable vers `techniciens.id`, avec suppression restrictive. Les dates, UUID et révisions sont conservés. Les types et statuts de prestation reçoivent aussi `cree_le`, laissé à NULL pour les dates historiques inconnues.

| Familles | Tables tracées |
| --- | --- |
| Référentiels et territoire | `types_prestations`, `statuts_prestations`, `techniciens`, `prestataires`, `communes` |
| Patrimoine structurant | `systemes`, `digues`, `ah`, `ah_sections`, `ah_ouvrage`, `ah_stockage`, `cours_eau`, `sites_terrestres` |
| Patrimoine secondaire | `parties_physiques`, `structures_constitutives`, `ouvrages_hydrauliques`, `ouvrages_particuliers`, `equipements_mesure`, `cheminements`, `vegetation` |
| Interventions et surveillance | `prestations`, `desordres`, `observations`, `photos` |

Les déclencheurs attribuent les auteurs depuis `_ecriture` et rendent l’auteur et la date de création immuables après insertion. Le même contexte est utilisé par le fournisseur natif QGIS et les écritures spécialisées. Son identité reste fixée jusqu’à validation ou annulation. La clé différée assure sa fermeture avant le commit. Les lignes du référentiel sont consultables après désactivation. La dernière identité active ne peut pas être désactivée, afin de laisser une voie de gestion du référentiel.

Sur une base neuve, la commande **Technicien actif…** crée le premier technicien avec une transaction d’amorçage restreinte. Les auteurs de son enregistrement restent NULL. La sélection est ensuite mémorisée par chemin de base dans le profil QGIS et la présence du technicien actif est vérifiée dans la base avant toute écriture. La sélection est déclarative. Les lectures restent accessibles sans choix préalable.

Les onglets Traçabilité affichent les noms et prénoms y compris pour les techniciens désactivés. Les champs `observations.observateur`, `photos.photographe` et `techniciens.login` ont été retirés. Les rapports de prestations conservent le technicien de suivi et utilisent le nom du technicien actif lorsque le rédacteur est renseigné. [Conversion et conservation des données](GEMAPI-IDENTITE-01-CONVERSION.md) · [Handover PostgreSQL](GEMAPI-MODELE-909-POSTGRESQL.md)

## Terrain

1. Installer les deux extensions, ouvrir une base 909 dans un dossier durable et sélectionner le technicien actif. Choisir **GEMAPI Terrain → Préparer un projet terrain…** puis conserver le bordereau de réception sur le poste du bureau.
2. Transférer le ZIP vers Android et l’importer comme projet local dans QField. Le paquet Montagny téléchargeable sert à la saisie fictive. Pour essayer l’aller-retour, préparer son propre départ depuis une extraction durable de la démonstration Desktop.
3. Modifier ou créer une prestation et enregistrer ses photographies. Exporter le dossier complet de collecte depuis QField, puis choisir **Réintégrer une collecte…** dans le projet Desktop ayant servi à la préparation. Sélectionner le bordereau de départ et examiner le bilan avant confirmation.

Le GeoPackage renseigne automatiquement l’UUID du technicien du départ sur les prestations et photographies. Le bordereau et l’état initial vérifient la provenance. À la réintégration, la transaction canonique applique le lot au nom de l’auteur terrain. Les objets préexistants conservent `cree_par`. Le journal consigne séparément `technicien_import`, l’auteur terrain, les instants terrain de chaque opération et l’instant de réintégration. La révision canonique prend la date de la transaction d’intégration. La date de capture reste celle du terrain. Le lot est refusé si l’auteur terrain est désormais absent ou désactivé, si l’importateur n’est pas actif ou si un conflit est détecté.

Le prototype 902 reste sur sa branche expérimentale. Le commit `c1615ae` conserve les distributions Desktop 0.9.18, Terrain 0.1.0 et le paquet 908. Le bordereau et le paquet constituent une paire de même génération.

## Qualification

Ubuntu 24.04.5 LTS, SQLite 3.45.1 et SpatiaLite 5.1.0.

- SQL 909 et conversion sur deux copies fictives. Amorçage, auteurs immuables, désactivation avec lecture historique, refus de suppression d’un auteur référencé, annulation et intégrité contrôlés depuis une connexion indépendante.
- QGIS Desktop **3.44.15-Solothurn** sous Linux natif, profil vierge, pool par défaut de quatre connexions et politique Python normale. Création du premier technicien, mémorisation par base, édition native, refus de changer d’auteur pendant l’édition, rendu des noms, création et modification d’une prestation, observation avec photos, quatre galeries et projet déplacé. Six tests PDF ciblés et vingt tests complémentaires de session, médias et Surveillance.
- Les deux ZIP installés côte à côte dans un second profil QGIS vierge ont partagé une barre d’outils. La préparation a repris l’UUID du technicien actif dans le paquet et le bordereau. Le bilan a reconnu la collecte intacte et la préparation a refusé une session d’édition native en cours.
- Qualification automatisée des retours. Créations, modifications et suppressions canonisées, conservation des modifications du bureau, conflits, collisions d’UUID, parent modifié ou disparu, reprise et réimportation, photographie absente ou invalide, rollback, deux collectes depuis le même état et préparation en EPSG:2154 et EPSG:3948.
- QField **4.4.0** Linux, binaire officiel et accès réseau bloqué. Le banc QML de recette a persisté 13 prestations couvrant les trois dimensions et deux références photographiques. Une prestation existante a aussi été modifiée via le formulaire natif, puis le projet a été rouvert. Une connexion indépendante a contrôlé les 16 opérations réintégrées avec un technicien de bureau différent, leurs deux horodatages et l’absence de doublons à la réimportation. QField a journalisé des avertissements GDAL lors de comptages de couches de référence. Les formulaires testés ont chargé leurs valeurs et les écritures ont persisté. [API QField utilisée par le banc de recette](https://raw.githubusercontent.com/opengisch/QField/v4.4.0/src/core/utils/qflayerutils.h)
- Le paquet Android est fourni pour la recette humaine. Les parcours Linux et les tests automatisés sont les seules qualifications de cette livraison.

### Captures QGIS et QField

[Traçabilité d’un site terrestre avec deux auteurs résolus](recette-identite-01/tracabilite-noms.png) · [Éditeur photographique d’une prestation](recette-identite-01/prestation-photographies.png) · [Photographies d’une observation](recette-identite-01/observation-photographies.png) · [Prestation modifiée dans QField Linux](recette-identite-01/prestation-qfield-909.png)

## Distribution

Les trois ZIP ont été construits sous Linux depuis le clone propre du commit source `224d384`. Le catalogue de la base embarquée correspond à la signature 909. L’extraction vérifie les cinq originaux et leurs 90 copies indépendantes. Les vingt fichiers de recette PDF restent absents.

- [gemapi-qgis 0.9.19](https://github.com/jln-codes/gemapi-qgis/blob/565842e/dist/gemapi-qgis-0.9.19.zip)
- [GEMAPI Terrain 0.1.1](https://github.com/jln-codes/gemapi-qgis/blob/565842e60c38d67481478578449b4c1574225753/dist-terrain/gemapi-terrain-0.1.1.zip)
- [Montagny 909 pour QField](https://github.com/jln-codes/gemapi-qgis/blob/565842e60c38d67481478578449b4c1574225753/dist-terrain/montagny-terrain-909.zip)

| ZIP | SHA-256 |
| --- | --- |
| `gemapi-qgis-0.9.19.zip` | `fc2d03f8078b95761ec4fe19042c44736ecc43ec8d929ff55ac9c94f3d58424c` |
| `gemapi-terrain-0.1.1.zip` | `09c65893bbd103cac6a1a6e450085c84f057126c2b67110ca5b0a56da7acd028` |
| `montagny-terrain-909.zip` | `85c82961cf32cf2c7464f88bc5214224e7d9aa0379ac0089a6cf86541fe06c80` |

Les trois ZIP d’origine et leur manifeste SHA-256 ont été archivés localement sous `audits/identite-01/original/`.
