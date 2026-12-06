# Recette GEMAPI-QGIS-INIT-02

La livraison 0.8.12 de l’édition complète a été qualifiée sous Linux avec QGIS Desktop et PyQGIS 3.44.15, SQLite 3.45.1, SpatiaLite 5.1.0 et GDAL 3.8.4. Les essais portent sur Montagny en EPSG:2154, sur une base vierge construite depuis le schéma canonique et sur une copie de la livraison précédente. La qualification Windows attend un poste réel.

| Essai exécuté | Résultat observé |
|---|---|
| Première saisie du contour administratif et du bassin versant | Dans chacune des deux couches initialement vides, le fournisseur accepte la création depuis QGIS, avec la clé 1. Une seconde connexion relit le SRID 2154 et une aire de 50 m². Un deuxième objet est refusé. Après modification, l’aire passe à 100 m². Une annulation conserve 100 m². La suppression enregistrée laisse la table vide et le contexte d’écriture est libéré. |
| Contraintes et écriture native | Les quatre pragmas des deux sources permettent leur participation au groupe de transactions. Sur profil Desktop vierge avec le ZIP installé, un refus de clé étrangère est signalé, le tampon reste corrigeable et l’abandon est possible. Les tests du modèle couvrent également les règles géométriques, les transactions et la concurrence. |
| Objets liés de Montagny | Les trois catalogues et la réunion des neuf couches géographiques restituent exactement les mêmes 20 UUID que les tables physiques, une fois chacun. Le mobilier en compte 6, les cheminements 8 et la végétation 6. Les types géométriques restent distincts et les emprises des couches renseignées couvrent les objets. |
| Cinq parents dans les parcours métier | Pour chacune des trois familles, les données de recette exercent site terrestre, tronçon, ouvrage AH, stockage AH et section AH. Les recherches autour d’un point de chaque objet le retrouvent. Les listes de sélection, les requêtes de l’assistant et les options de rapport couvrent les UUID attendus. Les lignes de rapport retrouvent le type, l’identité et le libellé du parent pour les prestations concernées. |
| Mise à niveau d’un projet existant | Sur le couple officiel 0.8.11 copié dans un nouveau dossier, seules neuf définitions du catalogue SQL changent. Les lignes des tables STRICT et tous les médias sont conservés. Le QGZ déplacé ouvre ses 36 couches et ses 71 relations valides. Les catalogues affichent les désignations. Le rejeu et le refus d’une destination occupée ont été vérifiés. Les empreintes de toute la source sont identiques avant et après. |
| Distribution et rapports | Le contrôle de distribution retrouve 48 tables, 22 colonnes géométriques, 17 index spatiaux, 14 vues spatiales en lecture seule et 220 JPEG référencés. Le projet comprend 35 couches locales et son fond de carte. L’extension installable, les formulaires Desktop, l’assistant et les parcours de gestion ont été exercés. Les tests PDF produisent les rapports synthétique et détaillé. |
| Documents du modèle | La régénération du dictionnaire et des diagrammes depuis le catalogue reconstruit retrouve les documents versionnés. |

## Reproduire les contrôles principaux

Depuis la racine des sources, avec le Python de QGIS, choisir un dossier neuf sous `audits/`. Pour l’essai de mise à niveau, fournir le QGZ de l’ancienne distribution extraite et fermée. La procédure détaillée figure dans le [guide du modèle](../model/README.md).

```sh
/usr/bin/python3 plugin/tools/build_plugin.py --distribution audits/recette-init02
PYTHONPATH=. /usr/bin/python3 tests/model/verifier_distribution.py audits/recette-init02
QT_QPA_PLATFORM=offscreen PYTHONPATH=.:plugin /usr/bin/python3 -m unittest -v plugin.tests.test_init02
QT_QPA_PLATFORM=offscreen PYTHONPATH=. /usr/bin/python3 -m tests.model.qualifier_init02 "/chemin/Montagny-0.8.11/prestations_demo.qgz"
/usr/bin/python3 plugin/tests/test_ah_sections_desktop.py --distribution audits/recette-init02 --transactions-seules
```

La base de livraison provient d’une reconstruction séparée du fichier de travail local. Le couple à utiliser pour la recette est celui d’une même livraison extraite. Pour un projet existant, la mise à niveau s’effectue sur une copie complète après fermeture de tous les accès.

Le panneau à deux états, l’ouverture automatique d’une démo temporaire, la création de projets en dix SCR et les actions métier de modification des objets liés ont leurs propres étapes et critères de recette. [Architecture et plan des lots](architecture-projets.md)
