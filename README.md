# GEMAPI-QGIS

**gemapi-qgis** est l’application bureautique autonome de gestion du patrimoine GEMAPI. QGIS Desktop ouvre le projet, lit et modifie une base SpatiaLite locale et résout les photographies à côté de cette base. **gemapi-app** est le projet distinct qui réunit l’application web et le client QGIS connectés à PostgreSQL/PostGIS. [Dépôt gemapi-app](https://github.com/jln-codes/gemapi-app)

## Installer Montagny

1. Télécharger le [ZIP de l’extension GEMAPI-App 0.8.9](dist/gemapi-app-0.8.9.zip) et la [démonstration Montagny v0.8.0](dist/montagny-spatialite-v0.8.0.zip). Les deux archives sont directement utilisables. Le rapport donne leurs empreintes SHA-256. [Recette de distribution](audits/GEMAPI-QGIS-DIST-01.md)
2. Dans QGIS, ouvrir **Extensions → Installer/Gérer les extensions → Installer depuis un ZIP**, sélectionner le ZIP de l’extension, puis vérifier que **GEMAPI-App** est cochée dans les extensions installées.
3. Extraire entièrement la démonstration dans un dossier local accessible en écriture. Ouvrir **Montagny/prestations_demo.qgz**. Le fichier `montagny.sqlite` et le dossier `photos/` doivent se trouver à côté du projet.
4. Choisir **Extensions → GEMAPI-App → Auteur local…** pour définir le nom inscrit lors des modifications. Le technicien d’une prestation reste un attribut métier distinct.

Pour les ouvertures successives de formulaires natifs sous Linux, consulter le [réglage du profil Montagny](plugin/README.md#formulaires-natifs-successifs-sous-linux). La recette a révélé un blocage avec la limite QGIS par défaut de quatre connexions.

Le minimum déclaré est QGIS 3.44 avec le fournisseur SpatiaLite et le module chargeable SpatiaLite 5 pour le Python de QGIS. La recette porte sur **QGIS 3.44.15 sous Linux natif**. La validation sur poste Windows réel reste à effectuer. Le projet utilise le fichier local sans serveur de base de données. Le fond OSM, les cartes IGN et l’assistant IA utilisent leurs services réseau respectifs. [Installation, sauvegarde et limites](plugin/README.md)

Pour reconstruire la base de démonstration, utiliser le Python de QGIS avec le module chargeable SpatiaLite 5 et une destination neuve.

```sh
python -m model.spatialite.generer audits/montagny.sqlite --demo
```

[Schéma SpatiaLite](model/spatialite/schema.sql) · [Dictionnaire](model/spatialite/dictionnaire.md) · [Recette et contrat d’écriture SQLite-02](audits/GEMAPI-QGIS-SQLITE-02.md) · [Portage du plugin et du QGZ](audits/GEMAPI-QGIS-SQLITE-03.md)

Le lot réel `cabbalr/` et ses outils sont propres à ce dépôt. Son projet et ses exports ciblent le schéma historique `milieux`. La recette courante porte sur le projet fictif `demo/`. [Inventaire et qualification GEMAPI-QGIS-SYNC-01](audits/GEMAPI-QGIS-SYNC-01.md)

Les licences et attributions du socle, du plugin et des données territoriales accompagnent leurs sources. [Licence du socle](LICENSE) · [Notices](NOTICE) · [Licence du plugin](plugin/gemapi_app/LICENSE) · [Sources géographiques](demo/data/SOURCES.md)
