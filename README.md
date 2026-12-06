# GEMAPI-QGIS

**gemapi-qgis** est l’application bureautique autonome de gestion du patrimoine GEMAPI. QGIS Desktop ouvre le projet, lit et modifie une base SpatiaLite locale et résout les photographies à côté de cette base. Cette branche contient l’édition complète à 48 tables. La branche `legacy` porte l’édition historique distincte à 16 tables.

## Installer Montagny

1. Extraire entièrement la [démonstration Montagny](dist/montagny-spatialite-v0.8.0.zip) et ouvrir **Montagny/prestations_demo.qgz** dans QGIS. Garder la base et les photos à côté du projet.
2. Dans **Explorateur → Dossier du projet**, développer **montagny.sqlite** pour parcourir les données locales. Pour une entrée dédiée au profil, utiliser **SpatiaLite → Nouvelle connexion…** et choisir cette même base. [Guide fourni avec la démonstration](demo/LIRE-MOI.txt)
3. Pour les commandes métier d’écriture, de repérage et de rapports, installer facultativement le [ZIP GEMAPI-App pour QGIS](dist/gemapi-app-0.8.11.zip) via **Extensions → Installer/Gérer les extensions → Installer depuis un ZIP**. Déclarer ensuite l’auteur dans **Extensions → GEMAPI-App → Auteur local…**. [Recette de l’explorateur et captures](demo/recette/hydro-05/rapport.md)

Pour les ouvertures successives de formulaires natifs sous Linux, consulter le [réglage du profil Montagny](plugin/README.md#formulaires-natifs-successifs-sous-linux). La recette a révélé un blocage avec la limite QGIS par défaut de quatre connexions.

Le minimum déclaré est QGIS 3.44 avec le fournisseur SpatiaLite et le module chargeable SpatiaLite 5 pour le Python de QGIS. La recette porte sur **QGIS 3.44.15 sous Linux natif**. La validation sur poste Windows réel reste à effectuer. Le projet utilise le fichier local sans serveur de base de données. Le fond OSM, les cartes IGN et l’assistant IA utilisent leurs services réseau respectifs. [Installation, sauvegarde et limites](plugin/README.md)

Pour reconstruire la base de démonstration, utiliser le Python de QGIS avec le module chargeable SpatiaLite 5 et une destination neuve.

```sh
python -m model.generer audits/montagny.sqlite --demo
```

[Documentation du modèle et diagrammes](model/README.md) · [Dictionnaire](model/dictionnaire.md) · [Recette et contrat d’écriture SQLite-02](audits/GEMAPI-QGIS-SQLITE-02.md)

Les licences et attributions du socle, du plugin et des données territoriales accompagnent leurs sources. [Licence du socle](LICENSE) · [Notices](NOTICE) · [Licence du plugin](plugin/gemapi_app/LICENSE) · [Sources géographiques](demo/data/SOURCES.md)

Les sources professionnelles et configurations institutionnelles se préparent dans un espace privé distinct. Le clone et la démonstration utilisent uniquement les ressources publiques livrées. Avant commit ou distribution, exécuter `python3 scripts/check_public_content.py` et `python3 tests/test_public_content.py`.
