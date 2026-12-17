# Construire et qualifier le modèle 917

Utiliser Linux et le Python de QGIS. La référence de qualification est QGIS 3.44.15 avec SQLite 3.45.1 et SpatiaLite 5.1.0. La [CI](../.github/workflows/qualification.yml) épingle la suite de paquets QGIS LTR et contrôle les versions installées.

Utiliser un clone propre de la branche d’intégration. Les deux éditions partagent le modèle 917, les versions Desktop 0.9.39 et QField 0.9.5 et le format terrain 11. Le constructeur GEMAPI-QGIS conserve les 48 tables. [La composition SEAH-Suivi](../plugin/tools/seah.py) installe le SQL spécialisé à 46 tables avec marqueurs de SCR. Elle sélectionne les modules, commandes, familles et styles dans un espace temporaire. Elle reconstruit les relations, les options de formulaire et les données de démonstration avant la fabrication des ZIP. Le contrôle final examine également les archives imbriquées.

## Qualification coordonnée

Depuis la racine, exécuter les mêmes commandes que la CI.

```sh
/usr/bin/python3 scripts/check_public_content.py
/usr/bin/python3 tests/test_public_content.py
/usr/bin/python3 -m unittest tests.test_distribution_manifest tests.test_seah
/usr/bin/python3 scripts/qualifier_editions.py
```

Le répertoire imprimé sous `audits/` conserve les journaux, les copies de travail et les preuves. Les phases `reference`, `desktop`, `graphique`, `terrain` et `reinstallation` s’exécutent depuis l’arbre correspondant. Une fois les deux lots qualifiés, le script déplace le précédent sous ce répertoire de travail puis installe les candidats dans `dist/gemapi/` et `dist/seah-suivi/`. Chaque dossier contient les deux extensions, les missions complète et sélective, les notices, les licences, `QUALIFICATION.md` et le manifeste SHA-256 portant la révision Git. Contrôler chaque manifeste depuis son dossier avec `sha256sum -c manifeste-917.sha256`. Les deux arborescences de travail et de livraison sont ignorées intégralement.

## Construction isolée

Pour un essai local, choisir des chemins neufs. La construction seule ne remplace aucun lot courant.

```sh
export QT_QPA_PLATFORM=offscreen QGIS_PREFIX_PATH=/usr PYTHONDONTWRITEBYTECODE=1
/usr/bin/python3 plugin/tools/build_plugin.py --edition gemapi --distribution audits/essai/gemapi --revision "$(git rev-parse HEAD)"
/usr/bin/python3 plugin/tools/build_plugin.py --edition seah-suivi --sources audits/essai/sources --distribution audits/essai/seah-suivi --revision "$(git rev-parse HEAD)"
bash scripts/qualifier_distribution.sh audits/essai/gemapi audits/essai/gemapi-preuves reference
bash audits/essai/sources/scripts/qualifier_distribution.sh audits/essai/seah-suivi audits/essai/seah-preuves reference
```

Pour poursuivre, rappeler les mêmes scripts avec les autres phases dans l’ordre indiqué. L’option `--sources` conserve un arbre de qualification interne. Ne jamais le distribuer. Les seuls livrables sont les fichiers du manifeste et le manifeste lui-même.

Le ZIP Desktop embarque la démonstration autonome. La commande `--demo` reconstruit son dossier et `--extraire` l’extrait d’un ZIP dans un dossier neuf. Les missions complète et sélective sont préparées depuis cette même démo. Leurs identités de collecte et certains instants métier diffèrent entre constructions.

Les tests hors interface couvrent le modèle, les connexions protégées, les rapports et la réintégration de missions dans les dix SCR. Les bancs graphiques QGIS vérifient les projets dans un profil vierge, les formulaires et la réinstallation des ZIP dans une même session. Le [rapport des référentiels](GEMAPI-REFERENTIELS-01.md) décrit les essais de la livraison d’origine. La [réserve SQLite 3.53.4](GEMAPI-SQLITE-INTEGRITE-01.md) continue de s’appliquer.

Sur une machine sans variable `DISPLAY`, les bancs QGIS Desktop utilisent `xvfb-run`. Installer `xvfb` et `xauth` sur cet environnement. Le banc des tables ouvre un profil distinct pour les statuts. Le scénario des projets vierges vérifie par défaut les dix SCR. Après une interruption locale, la variable `GEMAPI_RECETTE_SCR` permet de reprendre des codes EPSG précis séparés par des espaces. Relever les SCR effectivement vérifiés.

La CI conserve temporairement les preuves pendant 14 jours et les candidats pendant 30 jours. Attendre la recette utilisateur et SEAH-01C avant [publication](publication.md).
