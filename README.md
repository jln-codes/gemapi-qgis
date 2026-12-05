# GEMAPI-QGIS · édition historique
Le projet bureautique regroupe 16 tables métier en RGF93 / CC50 (EPSG:3950), 66 relations QGIS et l’extension 0.8.5. Le fichier SpatiaLite porte l'identifiant 1195724108 et le numéro de schéma 1.

## Utilisation
Dans un profil QGIS 3.44 dédié à legacy, installer le ZIP du plugin depuis le gestionnaire d’extensions. Extraire entièrement la démonstration dans un dossier inscriptible et ouvrir `prestations_demo.qgz`. Le projet, `legacy.sqlite` et les photos se déplacent ensemble. Fermer les sessions et QGIS avant de copier ou sauvegarder le dossier.

Les [sources du modèle](model/README.md), la [démonstration](demo/README.md), les [relations](docs/qgis_relations.md) et la [notice du plugin](plugin/README.md) décrivent cette édition. La qualification Windows est reportée. Les données historiques réelles CABBALR restent conservées séparément.

Les archives à installer sont le [plugin 0.8.5](dist/gemapi-legacy-0.8.5.zip) et la [démonstration SpatiaLite](dist/demonstration-legacy-spatialite.zip). La [recette Linux](audits/GEMAPI-QGIS-GIT-CLEAN-01-LEGACY.md) précise les scénarios de données, les contrôles d’intégrité et les limites des profils locaux.
