# Modèle GEMAPI complet 918

Le [contrat métier canonique](../docs/CONTRAT-METIER-CANONIQUE.md) consolide les règles du modèle 918.

Les neuf familles à géométrie simple ou multiple disposent d’une colonne MultiPoint, MultiLineString ou MultiPolygon par dimension autorisée. Une seule contient une forme. La colonne virtuelle `geometry` expose la géométrie métier, y compris les multiples à une seule partie explicitement enregistrés.

[Construire un projet depuis l’extension installée](../plugin/gemapi_qgis/constructeur.md)

[Schéma canonique](schema.sql) · [Dictionnaire](dictionnaire.md) · [Mermaid](schema.mmd) · [Diagramme SVG](schema.svg) · [Signature du catalogue](catalogue.sha256)

Le SQL installe le catalogue 918 dans une base neuve avec SpatiaLite 5. Il comprend 52 tables, dont 50 tables métier et référentiels applicatifs et 2 tables techniques (`_ecriture` et `_qgis_types`), ainsi que les vues et déclencheurs associés. Les nomenclatures sont installées avant les règles de traçabilité. Les neuf fichiers SQL natifs sous `demo/sql/` définissent la démo en EPSG:2154. Les auteurs historiques de Montagny sont inconnus du référentiel et conservés comme NULL dans les clés étrangères. Leur provenance source figure dans le relevé de conversion.

Depuis la racine du clone, exécuter avec le Python de QGIS et une destination neuve :

```sh
python3 -m model.generer audits/complet.sqlite --demo
python3 -m model.dictionnaire audits/complet.sqlite model/dictionnaire.md
python3 -m model.diagrammes audits/complet.sqlite --sortie audits/diagrammes
```

Omettre `--demo` pour une installation vide avec référentiels. Conserver le PDF généré sous `audits/` avec les preuves. Seuls les diagrammes textuels Mermaid et SVG sont suivis. Le rendu des diagrammes requiert ReportLab 4.2.5 dans l’environnement de documentation. Le rendu, le MMD et le dictionnaire lisent les colonnes et les relations sur l’installation effective. La base contrôle les règles différées et les révisions. Les clés des relations métier sont des UUID ou des codes de référentiel tandis que les FID de QGIS sont locaux aux couches.

Le catalogue installé possède une signature SHA-256 dans `catalogue.sha256`. Elle porte sur les lignes `type`, `name`, `tbl_name`, `sql` de `sqlite_schema`, triées par `type,name`, hors objets internes `sqlite_%` et les valeurs sont séparées par une tabulation et les lignes par `\n` en UTF-8. `tests/model/verifier_distribution.py` la contrôle sur une reconstruction neuve. Les tables `contour_administratif` et `bassin_hydrographique` ont chacune un `nom TEXT` facultatif, sans valeur par défaut.

## Profils SQL 918

Le profil par défaut `gemapi` conserve le modèle complet. Pour installer ou exporter le profil spécialisé, utiliser un chemin neuf. Voir les [ressources officielles du modèle 918](#ressources-officielles-du-modèle-918).

```sh
mkdir -p audits/seah-01a/exemple
python3 -m model.generer audits/seah-01a/exemple/base.sqlite --profil seah-suivi --srid 2154
python3 -m model.generer audits/seah-01a/exemple/schema.sql --profil seah-suivi --srid 2154 --sql
python3 -m model.dictionnaire audits/seah-01a/exemple/base.sqlite audits/seah-01a/exemple/dictionnaire.md
python3 -m model.diagrammes audits/seah-01a/exemple/base.sqlite --sortie audits/seah-01a/exemple
```

L’option `--demo` de ce générateur construit la démonstration GEMAPI. La chaîne de distribution prépare aussi une démonstration SEAH-Suivi dans son arbre de construction. Le [différentiel](profils.py) s'applique avant installation. Toute évolution du SQL exige de comparer les catalogues neufs et de contrôler les [empreintes par profil et SCR](catalogues_918.csv) avant de revoir leurs valeurs de référence. Ne pas régénérer les témoins automatiquement au cours des tests.

## Intégrité des écritures 918

La [note d’intégrité SQLite](../docs/GEMAPI-SQLITE-INTEGRITE-01.md) distingue les contrôles du catalogue SQL et ceux des connexions applicatives. La construction est qualifiée sous conditions avec SQLite 3.45.1, SpatiaLite 5.1.0 et les connexions protégées par `connect` et `transaction`. Ne jamais affecter `defer_foreign_keys`, même à OFF. L’écriture SQL native avec SQLite 3.53.4 reste non qualifiée sous Windows et sous Linux.

Les deux tables associatives exigent `contribue_emprise` (0 ou 1). Les liens peuvent coexister. Choisir les sources dans une seule catégorie. Conserver les UUID et réutiliser la capture historique tant que les sources et le mode restent identiques. La modification d’un lien informatif ne justifie aucun recalcul.

## Construire un projet dans le SCR de son territoire

Avec le Python de QGIS, choisir EPSG:2154 (valeur par défaut) ou l’une des neuf zones CC42 à CC50 (EPSG:3942 à EPSG:3950). Depuis la racine des sources, l’exemple suivant crée un territoire vide en CC50. Utiliser des noms de sortie libres.

```sh
mkdir -p "audits/Territoire CC50/photos"
/usr/bin/python3 -m model.generer "audits/Territoire CC50/Patrimoine.sqlite" --srid EPSG:3950
/usr/bin/python3 plugin/tools/projet_qgis.py --generer --base "audits/Territoire CC50/Patrimoine.sqlite" "audits/Territoire CC50/Territoire.qgz"
```

Ouvrir le QGZ puis installer l’extension pour les opérations métier. Le QGZ utilise un chemin relatif à son dossier. Déplacer ensemble la base, le QGZ et `photos/` après fermeture des accès au projet. Le SCR d’affichage peut être choisi ensuite dans QGIS. Pour obtenir le SQL d’installation autonome du même modèle, utiliser `python3 -m model.generer installation-cc50.sql --sql --srid 3950`. L’exécution de ce SQL requiert une base neuve avec SpatiaLite chargé. La création de Montagny utilise `--demo` avec le stockage EPSG:2154. [Construction et qualification](../docs/construction.md)

Pour utiliser depuis les sources le même service de création en une opération que l’extension installée, initialiser PyQGIS avec le Python de QGIS. Cet exemple s’exécute depuis la racine du dépôt et utilise un nom de sortie libre.

```sh
QT_QPA_PLATFORM=offscreen /usr/bin/python3 - <<'PYTHON'
from qgis.core import QgsApplication
from plugin.gemapi_qgis.project_service import create_project

app = QgsApplication([], False)
app.initQgis()
try:
    print(create_project("Vallée CC46", "audits", 3946))
finally:
    app.exitQgis()
PYTHON
```

## Ressources officielles du modèle 918

Le constructeur externe crée une base neuve. Les cinq ressources sont liées à la même révision Git. Les noms de fichiers et leurs octets sont contractuels. Le profil SEAH-Suivi compte 50 tables. Les deux profils installent 22 nomenclatures totalisant 324 entrées, en plus du prestataire Indéfini.

| Référence | SHA-256 |
| --- | --- |
| [SQL source](schema.sql) | `4d12b7e91fc3bb18e2360f3ab970e0157699dd275dfb78b60eb268cf49e496b2` |
| [Catalogue installé](catalogue.sha256), SCR de référence EPSG:2154 | `9b3ff5bfbfdc869fb0b30c93fa5ee3299385f62a18db1b867a53eeaefb1d2385` |
| [Valeurs initiales](referentiels_918.csv) | `33f2ea78d3051c398e61f0f31c684bd23a9e2dbab308d6a7240e7aa178858a69` |
| [Correspondances 916 → 918](correspondances_916_918.csv) | `b386aa5abdae47f7462485d1e555d08ff85665293a3ab597c3dc44325e306cb1` |
| [Prestations SIRS v2 documentées](correspondances_sirs_v2_918.csv) | `7a7d805a6446be6c203d8249852f0d267ac8b5e5279a7150d6d9e1589ce12bd0` |

Le fichier `catalogue.sha256` lui-même a pour SHA-256 `69f21501c184c07ba716e099434a4ef6c94524f93c8d07313d413c8aadb0209d`. La valeur donnée dans le tableau est celle du catalogue **installé** en EPSG:2154. Les CSV utilisent UTF-8 et des clés textuelles.

Vérifier la révision source et les cinq empreintes, reconstruire une base vierge dans le SCR choisi et contrôler les référentiels, les clés étrangères et l’intégrité. Le [banc 918](../tests/model/test_referentiels_918.py) vérifie le catalogue et les références en EPSG:2154. Chaque constructeur externe valide sa propre provenance Git et qualifie son chargement sur des données fictives. Les règles de reprise de données relèvent du projet de migration.

## Chargement externe

Pour SQLite et PostgreSQL, figer le SHA des sources, contrôler les empreintes ci-dessus et [celles des deux profils](catalogues_918.csv). Construire à neuf dans le SCR métrique retenu. Le SQL spécialisé est issu de `model.profils` et exclut le bassin hydrographique et les sites terrestres. Garder les identifiants d’application respectifs 1195724097 et 1397047624. Le [contrat métier](../docs/CONTRAT-METIER-CANONIQUE.md) s’applique aux deux moteurs.

- Inventorier par digue les intervalles historiques, notamment les lacunes, recouvrements, sens inversés, bornes dupliquées et extrémités manquantes. Faire arbitrer les écarts avant chargement. Supprimer une fin historique sans contrôle pourrait attribuer une lacune au mauvais tronçon. Conserver les UUID et débuts validés. Contrôler zéro et la stricte croissance dans [0, longueur[. `v_bornes_troncons` et `qgis_troncons_virtuels_carte` exposent les fins et la sous-ligne orientée. Reproduire les contrôles de fin de transaction, y compris lors de la restauration de données avant installation des gardes.
- Isoler toute observation patrimoniale avec urgence explicite pour examen avant chargement. Seul un désordre permet une urgence autre que `RefUrgence:99`. Conserver l’observation sans géométrie et ses photos.
- Revoir les bornes BRE des ouvrages particuliers (`RefOuvrageParticulier:15`) vers `reseaux_equipements`, nature BOR. Choisir AEP uniquement sur preuve de distribution d’eau potable, sinon IND. Les trois tables `natures_reseau`, `services_reseau` et `implantations_reseau` ont pour clé leur code. Distinguer une simple présence patrimoniale d’une anomalie réelle pour CAT, CAL, CHS et RUP. Conserver ces types et traiter chaque fiche individuellement sans reclassement automatique.
- Préserver UUID, désignations, dates de suivi, traçabilité, révisions et filiation unique. Contrôler toutes les clés dépendantes, observations, désordres, photographies et chemins, les deux catégories de liens, leurs UUID et rôles, ainsi que les captures historiques, instants et mesures sans recalcul. Contrôler les effectifs et les orphelins avant et après chargement.
