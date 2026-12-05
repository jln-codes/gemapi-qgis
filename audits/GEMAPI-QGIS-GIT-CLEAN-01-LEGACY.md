# GEMAPI-QGIS-GIT-CLEAN-01 · édition legacy

La branche part directement du modèle historique à 16 tables de `f4b1bf9`. L’extension conserve la version 0.8.5 et le projet son système de coordonnées RGF93 / CC50 (EPSG:3950). Le fichier SQLite déclare `application_id=1195724108` et `user_version=1`. Les deux éditions nécessitent des profils QGIS distincts.

## Modèle et démonstration

Le schéma canonique installe les catégories, les statuts, les contraintes métier et les six vues historiques. Les quatorze lots SQL natifs alimentent les autres tables. Le dictionnaire et les diagrammes Mermaid, SVG et PDF proviennent du catalogue installé. Le projet comporte 25 couches SpatiaLite et un fond cartographique distant facultatif. Ses 66 relations sont valides dans QGIS 3.44.15.

Les 16 tables et six vues ont été confrontées par UUID aux résultats de la reconstruction du témoin historique. Les effectifs, attributs métier, rattachements, géométries comparées en WKB et mesures concordent. Les trois digues conservent leurs repères historiques figés. Les différences observées portent sur les dates de modification et de validation auparavant déterminées lors de l’import, désormais fixées pour la démonstration, et sur les 40 références photographiques de 25 prestations. Les commentaires des photos restent associés à leur emplacement original.

Parmi les 100 prestations de la démo, 85 champs photo sont renseignés. Les 75 références valides résolvent cinq JPEG fictifs. Dix chemins relatifs fictifs sont volontairement cassés sur huit prestations. Trois prestations ont une photo unique manquante, deux ont les deux photos manquantes et trois conservent une photo disponible sur deux. La liste des UUID et des champs concernés figure dans la [notice de démonstration](../demo/README.md).

## Qualification Linux

- Les dix tests du modèle couvrent le catalogue, les sept rattachements exclusifs, la géométrie des zones, le référencement linéaire, les révisions, la cardinalité digue/repère, l’auteur, les profils, les conflits, l’annulation de transaction et la requête des rapports.
- La recette Desktop installe le ZIP dans un profil vierge et déplace la démonstration. Elle ouvre les formulaires natifs et relit une modification validée via une connexion indépendante. Les huit fiches du plugin affichent « Photographie indisponible » aux dix emplacements attendus. Le texte extrait du PDF contient ces dix indications et les dix noms de fichiers.
- Dans le projet distribué, les prestations sont saisies via le plugin. Les vues cartographiques restent en lecture seule. La recette PyQGIS vérifie les restrictions des trois profils et le retour en consultation, y compris les refus d’ouverture en édition.
- La lecture seule durable relève des droits du fichier. Les profils Prestations et Patrimoine s’appliquent dans le plugin. Une personne habilitée à écrire sur le fichier peut aussi le modifier avec un autre client. L’auteur enregistré est déclaratif. La qualification Windows est reportée.
- Les cartes avec fond IGN nécessitent l’accès au service cartographique. La base, les formulaires et les rapports détaillés sans fond distant se testent localement.

| Archive | SHA-256 |
| --- | --- |
| gemapi-legacy-0.8.5.zip | `8a84b475261651ae3e359cdcbd1e3ae4ca412b814fdff154eaf601f17bb6d1f6` |
| demonstration-legacy-spatialite.zip | `a6bce197bd9dcdd53cb0efae60757f10aaef447d3f92613d15951b1a5ad2c35f` |

## Reproduire sous Linux

Utiliser le Python de QGIS avec mod_spatialite et Poppler. Le générateur écrit dans un nouveau fichier.

```sh
/usr/bin/python3 -m model.generer audits/nouvelle.sqlite --demo
/usr/bin/python3 -m model.dictionnaire audits/nouvelle.sqlite audits/dictionnaire.md
/usr/bin/python3 -m model.diagrammes audits/nouvelle.sqlite --sortie audits
PYTHONPATH=. /usr/bin/python3 tests/model/test_legacy.py
QT_QPA_PLATFORM=offscreen /usr/bin/python3 tests/model/qualifier_profils.py
/usr/bin/python3 plugin/tools/build_plugin.py --distribution dist
QT_QPA_PLATFORM=xcb /usr/bin/python3 tests/model/qualifier_desktop.py dist/gemapi-legacy-0.8.5.zip dist/demonstration-legacy-spatialite.zip
```
