# Doctrine architecturale de GEMAPI-QGIS

Gemapi-qgis constitue un écosystème autonome associant QGIS Desktop, l’extension métier gemapi-qgis, QField, SQLite/SpatiaLite et les outils de préparation et de réintégration des données terrain. Son objectif est une expérience métier aussi fonctionnelle et fluide que gemapi-app, autant que possible, sans infrastructure serveur obligatoire. Les services réseau facultatifs conservent leurs propres dépendances.

## Contrat métier commun, implémentations adaptées

Le modèle métier canonique reste commun avec PostgreSQL. Les implémentations physiques peuvent être adaptées aux contraintes de chaque écosystème ; la convergence physique absolue n’est pas exigée. Préserver les principes d’aplatissement du modèle historique, les UUID, les nomenclatures, les relations, l’intégrité et les captures historiques. La stabilisation 0.9.3 utilise le modèle 902. Sur development, [FORMULAIRES-02](GEMAPI-FORMULAIRES-02.md) introduit le modèle 903 pour la catégorie des AH, la surface des stockages et l’urgence des observations.

Le modèle 904 sur development expose l’inventaire par famille et UUID, les liens de filiation métier et les surfaces calculées. Les tableaux de bord exploitent ces liens pour suivre le sous-arbre d’une unité. [Contrats et exemples SQL](GEMAPI-PATRIMOINE-GLOBAL-01.md).

Gemapi-qgis et gemapi-app disposent d’architectures techniques indépendantes. La WebApp et sa PWA peuvent devenir les interfaces métier principales de gemapi-app, QGIS y jouant un rôle complémentaire de cartographie et d’analyse. Aucune parité des interfaces, extensions, vues SQL ou mécanismes statistiques n’est imposée. FORMULAIRES-03 ne nécessite aucune modification PostgreSQL ni transmission technique détaillée vers cet écosystème.

Les fiches Desktop adaptent leur contenu à la vocation de l’objet : pilotage administratif, patrimoine structurant, inventaire secondaire, suivi ou documentation. Une fiche simple conserve son édition native et un contexte compact. Les synthèses exploitent les parcours existants, sans seconde infrastructure statistique. [Composants et qualification 0.9.8](GEMAPI-FORMULAIRES-03.md).

L’ergonomie exploite pleinement QGIS, QField et Qt : PyQGIS, PyQt, QML, JavaScript, widgets personnalisés, expressions et formulaires natifs enrichis. Aucune technologie n’est exclue par principe lorsqu’elle apporte un bénéfice ergonomique démontré. Les choix se qualifient sur des gestes métier observables, avec correction d’une erreur de rattachement et conservation des identités et médias après retour au bureau.

## Une base SQLite par utilisateur

Chaque utilisateur travaille sur sa propre base SQLite. Les bases individuelles ont vocation à être combinées a posteriori. Le Desktop ne cherche pas à organiser des écritures simultanées sophistiquées de plusieurs utilisateurs dans une même base.

Les contraintes, transactions atomiques, possibilités d’annulation, UUID, traçabilité, révisions et verrouillages standards SQLite restent obligatoires. Les services spécialisés refusent les opérations incompatibles avec une session native en cours, sans la valider ni l’annuler implicitement. La combinaison future devra détecter et traiter les conflits ; elle n’est pas développée dans PARCOURS-02C.

Dans le projet Desktop 0.9.15, le patrimoine demeure éditable nativement, y compris ses catalogues physiques. Prestations, désordres, observations et photographies sont consultatifs ; les modules métier réalisent leurs écritures. Cette politique de couches ne verrouille pas les tables physiques et ne s’applique pas aux futurs projets QField.

## Produits et branches

Main distribue la version Desktop stable avec son ZIP installable, sa base Montagny et son QGZ autonome. Development ajoute le cycle des prestations dans l’extension GEMAPI Terrain, distribuée séparément de Desktop. Legacy conserve l’édition historique à 16 tables, sans synchronisation automatique. Linux est l’environnement canonique de construction des distributions ; l’identité binaire de constructions entre Linux et Windows n’est pas exigée.

Le prototype QField 902 reste la référence historique de l’ergonomie Android. Le cycle 908 reprend le catalogue patrimonial, « Depuis cet objet » et les formulaires natifs. Le lot terrain porte les changements des prestations et de leurs photographies sur le projet d’origine après revue d’un bilan. Les conflits non résolus bloquent la réintégration. La mise à disposition de patrimoines nouvellement saisis sur le terrain relève de QFIELD-03. [Cycle 908](GEMAPI-QFIELD-02B.md).

Les bases personnelles et médias restent locaux. Les données institutionnelles et configurations privées restent hors du dépôt public ; les recettes utilisent uniquement les données fictives et géographiques publiques documentées. Les rapports distinguent automatisation, parcours graphiques et validations humaines.

[Rapport du prototype](GEMAPI-QFIELD-01.md) · [Stabilisation](GEMAPI-STABILISATION-02.md) · [Prochains chantiers](feuille-de-route.md) · [Architecture des projets et historique des lots](architecture-projets.md)
