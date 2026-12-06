# Modèle GEMAPI complet v0.8.0

[Schéma canonique](schema.sql) · [Dictionnaire](dictionnaire.md) · [Mermaid](schema.mmd) · [Diagramme SVG](schema.svg) · [Diagramme PDF](schema.pdf)

Le SQL installe les 48 tables métier et territoriales, les référentiels, les vues et les déclencheurs dans une base neuve avec SpatiaLite 5. Les 22 référentiels sont installés avant les règles de traçabilité. Les sept fichiers SQL natifs sous `demo/sql/` définissent la démo en EPSG:2154. La colonne de provenance des données fictives conserve l’auteur historique de leur génération.

Depuis la racine du clone, exécuter avec le Python de QGIS et une destination neuve :

```sh
python3 -m model.generer audits/complet.sqlite --demo
python3 -m model.dictionnaire audits/complet.sqlite model/dictionnaire.md
python3 -m model.diagrammes audits/complet.sqlite
```

Omettre `--demo` pour une installation vide avec référentiels. Le rendu des diagrammes requiert ReportLab 4.2.5 dans l’environnement de documentation. Le rendu, le MMD et le dictionnaire lisent les colonnes et les relations sur l’installation effective. La base contrôle les règles différées et les révisions. Les clés des relations métier sont des UUID ou des codes de référentiel ; les FID de QGIS sont locaux aux couches.

## Mettre à niveau les vues d’objets liés et les deux limites (INIT-02)

Installer l’extension de la nouvelle livraison. Depuis les sources de l’édition complète, utiliser le Python de QGIS. Fermer QGIS et les autres accès au dossier source, y compris les applications qui écrivent des photos. Choisir un projet autonome dont la base est référencée en relatif, avec les deux couches de limites et les douze couches des objets liés. Choisir un nom de dossier libre à côté du dossier d’origine.

```sh
python3 -m model.migrer_init02 "/projets/Ancien/projet.qgz" "/projets/Copie INIT-02"
```

Le script copie le dossier, adapte les neuf vues de lecture et les sources du QGZ et contrôle les clés étrangères et l’intégrité avant de publier la copie. Il refuse les vues métier divergentes, les filtres de site personnalisés à examiner, les destinations occupées et les journaux SQLite présents. Le schéma physique reste en version 800. L’éligibilité est vérifiée sur les définitions de vues. Les UUID, géométries, déclencheurs métier, images, identifiants de relation et styles du projet sont conservés. Une archive d’extension présente dans un ancien dossier reste un fichier de cette livraison historique. Installer le ZIP actuel séparément. Les données externes référencées par un projet personnalisé doivent être rendues portables en amont.

Ouvrir le QGZ de la copie, vérifier les couches et les relations, puis saisir une limite ou modifier une géométrie avec l’extension active. Pour conserver un état de travail, fermer le projet et les autres accès à la base, puis copier le dossier complet, photographies comprises.
