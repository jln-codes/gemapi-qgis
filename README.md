# GEMAPI-QGIS et SEAH-Suivi

GEMAPI-QGIS est une extension de QGIS pour les techniciens chargés de la gestion des milieux aquatiques et de la prévention des inondations (GEMAPI). Elle permet de cartographier le patrimoine, de suivre son état lors des visites, de documenter les désordres et de gérer les interventions, études et travaux. Les données et photographies sont conservées dans un dossier de projet local.

![Carte du patrimoine fictif de Montagny dans QGIS](docs/images/publication/carte.png)

## Choisir son édition

Les deux extensions sont autonomes, partagent les mêmes outils de suivi et peuvent coexister dans un même profil QGIS.

| Édition | Périmètre | Télécharger la version 0.9.71 |
| --- | --- | --- |
| **GEMAPI-QGIS** | Systèmes d’endiguement, aménagements hydrauliques, patrimoines secondaires, milieux naturels, bassin hydrographique et assistant IA facultatif. | [ZIP GEMAPI-QGIS](https://github.com/jln-codes/gemapi-qgis/releases/download/gemapi-925-0.9.71/gemapi-qgis-0.9.71.zip) |
| **SEAH-Suivi** | Systèmes d’endiguement et aménagements hydrauliques, leurs composants et leur suivi, avec le contour administratif. | [ZIP SEAH-Suivi](https://github.com/jln-codes/gemapi-qgis/releases/download/seah-suivi-925-0.9.71/seah-suivi-qgis-0.9.71.zip) |

Les deux éditions stables 0.9.71 utilisent le modèle SQLite correctif 925 et le format terrain 16. Les releases précédentes restent disponibles sur GitHub. Les notices et les empreintes des ZIP sont associées aux [pages des releases](https://github.com/jln-codes/gemapi-qgis/releases).

## Essayer en quelques minutes

1. Installer QGIS 3.44 (version minimale déclarée par l’extension). La suite de référence qualifiée est QGIS 3.44.15 sous Linux, SQLite 3.45.1 et SpatiaLite 5.1.0. Le fournisseur SpatiaLite et le module `mod_spatialite` doivent être disponibles (`libsqlite3-mod-spatialite` sous Ubuntu 24.04).
2. Télécharger le ZIP de l’édition choisie et le conserver tel quel.
3. Dans QGIS, ouvrir **Extensions → Installer/Gérer les extensions → Installer depuis un ZIP**. Sélectionner le ZIP et activer l’extension.
4. Cliquer sur son icône dans la barre d’outils, puis sur **Ouvrir la démo**. Une nouvelle copie fictive de Montagny est créée avec le projet, sa base et les photographies.
5. Explorer les objets sur la carte, ouvrir leurs fiches et parcourir les relations, observations, désordres, photographies et prestations. Le menu **Technicien actif…** permet de choisir un auteur avant les essais de saisie.

La démonstration est locale et temporaire. Pour conserver un travail ou effectuer un aller-retour terrain, utiliser une copie permanente. L’aide embarquée et le [guide Desktop](plugin/README.md) détaillent le démarrage, les sauvegardes et la création d'une base personnelle.

## Travailler dans QGIS

- Consulter, créer et modifier les patrimoines et leurs composants, selon les règles de chaque famille.
- Signaler un désordre et suivre son évolution au fil des observations et des photographies.
- Programmer et documenter les prestations, leurs emprises et objets associés.
- Produire des synthèses et rapports PDF, et utiliser les cartes patrimoniales A3 éditables dans le gestionnaire de mises en page de QGIS.

![Fiche de désordre et filiation dans QGIS](docs/images/publication/fiche.png)

## Collecter sur le terrain avec QField

Depuis QGIS, choisir **Extensions → gemapi-qgis / seah-suivi-qgis → Préparer un projet terrain…**. Sélectionner un périmètre complet ou ciblé, conserver la base et le bordereau de départ et transférer le ZIP de mission dans QField. À l’ouverture, autoriser l’extension QML de projet après vérification de sa provenance.

Sur le terrain, consulter les fiches et leurs historiques, numériser avec les outils natifs de QField, saisir les observations et prendre des photographies. De retour au bureau, utiliser **Réintégrer une collecte…** sur la base de départ pour contrôler et intégrer les modifications. Les missions fonctionnent hors connexion ; le fond OpenStreetMap nécessite une connexion lorsqu’il est activé. Chaque mission est propre à son édition.

| Consulter un historique illustré | Consigner une observation |
| --- | --- |
| ![Historique des observations et miniatures dans QField](docs/images/publication/historique-qfield.png) | ![Formulaire de collecte dans QField](docs/images/publication/collecte-qfield.png) |

Consulter la [notice terrain](plugin/gemapi_qgis/terrain/README.md) et le [guide de saisie des prestations](docs/NOTICE-QFIELD-PRESTATIONS.md). Les parcours QField sous Linux ont été exercés avec QField 4.4.0 lors de la qualification de la 0.9.65. Les rapports des releases 0.9.71 précisent les contrôles effectués pour cette version. Les réserves propres aux environnements restent indiquées dans la feuille de route.

## Versions, prérequis et licences

Les deux éditions 0.9.71 utilisent le modèle SQLite 925 et le format terrain 16. La [mise à niveau 924 → 925](docs/construction.md#reprise-ciblée-sqlite-924--925) s’effectue explicitement après sauvegarde. Elle préserve le QGZ et l’identité de la base. Les missions 924 au format 16 peuvent revenir sur leur base d’origine mise à niveau sur place en 925. L’assistant IA de GEMAPI-QGIS est facultatif et nécessite une clé Mistral privée et une connexion réseau. Les outils de gestion patrimoniale et la démonstration locale fonctionnent indépendamment de ce service. La [réserve d’intégrité SQLite 3.53.4](docs/GEMAPI-SQLITE-INTEGRITE-01.md) s’applique toujours. La qualification ciblée des chemins réseau Windows est documentée dans le [rapport Windows](docs/GEMAPI-WINDOWS-01B.md). Les réserves et la recette des autres parcours sont suivies dans la [feuille de route](ROADMAP.md).

Les extensions sont sous GPL-2.0-or-later. Montagny associe des données métier fictives, des illustrations photographiques synthétiques et des ressources géographiques attribuées. Les licences et attributions sont détaillées dans [LICENSE](LICENSE), [NOTICE](NOTICE) et les [sources de Montagny](demo/data/SOURCES.md). Les captures montrent la démonstration fictive.

## Développement et constructeurs externes

- [Contrat métier canonique](docs/CONTRAT-METIER-CANONIQUE.md), [architecture](docs/architecture-ecosysteme.md) et [ressources canoniques du candidat SQLite 926](model/README.md#ressources-officielles-du-modèle-926).
- [Construction et qualification](docs/construction.md), [publication](docs/publication.md) et [démonstration](demo/README.md).
- [Feuille de route](ROADMAP.md), [historique](docs/historique.md) et [signalement d’une anomalie](https://github.com/jln-codes/gemapi-qgis/issues).
