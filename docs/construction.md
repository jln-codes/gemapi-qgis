# Construire et qualifier le modèle 917

Utiliser Linux et le Python de QGIS. La référence de qualification est QGIS 3.44.15 avec SQLite 3.45.1 et SpatiaLite 5.1.0. La [CI](../.github/workflows/qualification.yml) épingle la suite de paquets QGIS LTR et contrôle les versions installées.

Depuis la racine des sources, choisir un dossier neuf pour le lot.

```sh
export QT_QPA_PLATFORM=offscreen QGIS_PREFIX_PATH=/usr PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=.:plugin
python3 scripts/check_public_content.py
python3 tests/test_public_content.py
python3 -m unittest tests.test_distribution_manifest
lot=dist/lot
preuves=audits/qualification-917
/usr/bin/python3 plugin/tools/build_plugin.py --distribution "$lot"
bash scripts/qualifier_distribution.sh "$lot" "$preuves" reference
bash scripts/qualifier_distribution.sh "$lot" "$preuves" desktop
bash scripts/qualifier_distribution.sh "$lot" "$preuves" graphique
bash scripts/qualifier_distribution.sh "$lot" "$preuves" terrain
bash scripts/qualifier_distribution.sh "$lot" "$preuves" reinstallation
```

La commande produit les deux ZIP installables, les deux missions de démonstration, les notices et `manifeste-917.sha256`. Le lot est contrôlé avant sa mise à disposition. Le manifeste hache tous les fichiers livrables et porte le SHA Git fourni par la CI. Une construction locale sans historique inscrit un tiret comme référence de source.

Le ZIP Desktop embarque la démonstration autonome. La commande `--demo` reconstruit son dossier et `--extraire` l’extrait d’un ZIP dans un dossier neuf. Les missions complète et sélective sont préparées depuis cette même démo. Leurs identités de collecte et certains instants métier diffèrent entre constructions.

Les tests hors interface couvrent le modèle, les connexions protégées, les rapports et la réintégration de missions dans les dix SCR. Les bancs graphiques QGIS vérifient les projets dans un profil vierge, les formulaires et la réinstallation des ZIP dans une même session. Le [rapport des référentiels](GEMAPI-REFERENTIELS-01.md) décrit les essais de la livraison d’origine. La [réserve SQLite 3.53.4](GEMAPI-SQLITE-INTEGRITE-01.md) continue de s’appliquer.

Sur une machine sans variable `DISPLAY`, les bancs QGIS Desktop utilisent `xvfb-run`. Installer `xvfb` et `xauth` sur cet environnement. Le banc des tables ouvre un profil distinct pour les statuts. Le scénario des projets vierges vérifie par défaut les dix SCR. Après une interruption locale, la variable `GEMAPI_RECETTE_SCR` permet de reprendre des codes EPSG précis séparés par des espaces. Relever les SCR effectivement vérifiés.

Le lot courant et son manifeste restent dans `dist/lot/`. Placer le rapport final de qualification à côté de ce dossier, sous `dist/`, afin de préserver la liste fermée du manifeste. En cas de remontage, utiliser un dossier neuf sous `audits/` pour vérifier la construction et remplacer le lot courant après qualification. Garder les journaux, captures et preuves de test sous `audits/`. Les deux répertoires sont intégralement ignorés par Git. La CI relève les preuves pendant 14 jours et le lot candidat pendant 30 jours. La qualification de la CI et la [publication durable](publication.md) correspondent à deux opérations distinctes.
