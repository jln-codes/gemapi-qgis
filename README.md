# GEMAPI-QGIS

**gemapi-qgis** est l’application bureautique autonome de gestion du patrimoine GEMAPI. QGIS Desktop ouvre le projet, lit et modifie une base SpatiaLite locale et résout les photographies à côté de cette base. Cette branche contient l’édition complète à 48 tables. La branche `legacy` porte l’édition historique distincte à 16 tables.

[Édition native 0.9.3](docs/GEMAPI-NATIVE-EDIT-01.md) · [Identité et correctif 0.9.2](docs/GEMAPI-IDENTITY-01.md) · [Rapport de simplification 901](docs/GEMAPI-SIMPLIFICATION-01.md) · [Convergence historique 900](docs/GEMAPI-CONVERGENCE-02.md)

## Créer un projet vierge

Installer l’extension 0.9.3, ouvrir le panneau gemapi-qgis puis choisir **Créer une base**, **Ouvrir une base** ou **Ouvrir la démo**. La démonstration temporaire inclut les cinq photographies originales et repart de la référence à chaque ouverture. Avec une base personnelle ou la démonstration ouverte, le panneau donne accès aux prestations, aux rapports et à l’assistant. Pour repartir de la démonstration initiale, choisir **Projet → Nouveau** dans QGIS puis **Ouvrir la démo**. [Guide du panneau](plugin/gemapi_qgis/help.md#accueil-gemapi) · [Recette INIT-06](docs/recette-init06.md)

## Installer Montagny

Depuis l’ancienne extension SQLite 0.9.1 : désinstaller manuellement celle-ci, fermer complètement QGIS, redémarrer QGIS, puis installer `gemapi-qgis-0.9.3.zip`. Le nouveau répertoire est `gemapi_qgis/`. Les paramètres sont indépendants : renseigner de nouveau l’auteur et, si nécessaire, le chemin du fichier de clé dans le nouveau panneau. Aucune migration ni suppression automatique de `gemapi_app` n’est effectuée ; cet identifiant est réservé à l’extension PostgreSQL.

1. Copier le dossier `dist/` complet et ouvrir [prestations_demo.qgz](dist/prestations_demo.qgz) dans QGIS. Garder la base et les photos à côté du projet.
2. Dans **Explorateur → Dossier du projet**, développer **montagny.sqlite** pour parcourir les données locales. Pour une entrée dédiée au profil, utiliser **SpatiaLite → Nouvelle connexion…** et choisir cette même base. [Guide fourni avec la démonstration](dist/LISEZ-MOI.txt)
3. Pour les commandes métier d’écriture, de repérage et de rapports, installer facultativement le [ZIP gemapi-qgis pour QGIS](dist/gemapi-qgis-0.9.3.zip) via **Extensions → Installer/Gérer les extensions → Installer depuis un ZIP**. Déclarer ensuite l’auteur dans **Extensions → gemapi-qgis → Auteur local…**. [Recette de l’explorateur et captures](docs/historique/montagny/hydro-05/rapport.md)

Pour les ouvertures successives de formulaires natifs sous Linux, consulter le [réglage du profil Montagny](plugin/README.md#formulaires-natifs-successifs-sous-linux). La recette a révélé un blocage avec la limite QGIS par défaut de quatre connexions.

Le minimum déclaré est QGIS 3.44 avec le fournisseur SpatiaLite et le module chargeable SpatiaLite 5 pour le Python de QGIS. La recette du modèle 902 utilise QGIS 3.44.15 sous Linux. Les tests Windows utilisent QGIS 3.44.13, Python 3.12.13, SQLite 3.53.4 et SpatiaLite 5.1.0, dont le parcours graphique automatisé ouvrage → observation → photo et sa fermeture. La recette interactive Desktop complète n’est pas revendiquée ; l’audio matériel Windows reste non qualifié. [Résultats et réserves Windows](docs/GEMAPI-STABILISATION-02.md). Le projet utilise le fichier local sans serveur de base de données. Le fond OSM, les cartes IGN et l’assistant IA utilisent leurs services réseau respectifs. [Installation, sauvegarde et limites](plugin/README.md)

Linux constitue l’environnement canonique de construction des distributions. L’identité binaire d’une reconstruction avec les dépendances Windows n’est pas exigée ; conserver les produits canoniques distribués. Pour reconstruire toute la distribution depuis la racine du clone sous Linux, avec le Python de QGIS et SpatiaLite 5, exécuter la commande suivante. [Sources, destination alternative et archive facultative](demo/README.md)

```sh
/usr/bin/python3 plugin/tools/build_plugin.py --distribution dist
```

[Construire un projet dans son SCR territorial](model/README.md#construire-un-projet-dans-le-scr-de-son-territoire) · [Recette multi-SCR INIT-04](docs/recette-init04.md) · [Recette INIT-03 et captures des objets liés](docs/historique/montagny/init-03/rapport.md) · [Recette INIT-02](docs/recette-init02.md) · [Architecture des projets et prochains lots](docs/architecture-projets.md)

[Documentation du modèle et diagrammes](model/README.md) · [Dictionnaire](model/dictionnaire.md) · [Recette et contrat d’écriture SQLite-02](audits/GEMAPI-QGIS-SQLITE-02.md)

Le texte Apache 2.0 accompagne les composants hérités du socle. L’extension est sous GPL-2.0-or-later. Les données géographiques ont leurs propres attributions et licences. [Texte Apache 2.0](LICENSE) · [Notices](NOTICE) · [Licence du plugin](plugin/gemapi_qgis/LICENSE) · [Sources géographiques](demo/data/SOURCES.md)

Les sources professionnelles et configurations institutionnelles se préparent dans un espace privé distinct. Le clone et la démonstration utilisent uniquement les ressources publiques livrées. Avant commit ou distribution, exécuter `python3 scripts/check_public_content.py` et `python3 tests/test_public_content.py`.
