# GEMAPI-QGIS

Sous Windows, exécuter les commandes exclusivement avec `cmd.exe`. Ne jamais utiliser PowerShell.

Sur development, appliquer la [doctrine de l’écosystème QGIS, extension et QField](docs/architecture-ecosysteme.md) et la [feuille de route](docs/feuille-de-route.md). Le prochain chantier est GEMAPI-FORMULAIRES-01 ; sa documentation ne vaut pas démarrage. Les développements QField expérimentaux restent hors de main.

Ce dépôt développe deux éditions autonomes pour QGIS Desktop et SpatiaLite. `development` porte l’édition complète, `main` sa version stable et `legacy` l’édition historique à 16 tables. Développer et qualifier chaque édition dans sa lignée. Promouvoir la complète de development vers main après qualification. Ne pas synchroniser automatiquement les branches. Préserver les historiques sans force-push.

Le SQL natif dans `model/schema.sql` définit le modèle de la branche. Régénérer dictionnaire et diagrammes depuis le catalogue installé. Conserver les UUID, les règles transactionnelles, les formulaires et les références photographiques relatives. Le plugin et les tests utilisent une base locale. La démo doit être reconstruite sur un clone propre avec les seules sources fictives et territoriales documentées.

Les sources publiques contiennent exclusivement du logiciel générique et des données fictives ou géographiques publiques redistribuables. Conserver les données institutionnelles, corpus métier et configurations privées hors du dépôt. Exécuter le contrôle de contenu public avant chaque commit et chaque distribution. Préserver les licences et attributions. Conserver les rapports historiques génériques et externaliser ceux qui contiennent des données professionnelles. Les fichiers de clés restent privés. Écrire les sorties temporaires sous audits/ et vérifier les fichiers indexés avant publication.

Chaque livraison comprend le ZIP installable et la démo autonome de sa propre édition. Linux est l’environnement canonique de construction des distributions ; l’identité binaire entre constructions Linux et Windows n’est pas exigée. Tester leur extraction en profil QGIS vierge sous Linux, les chemins après déplacement, les photos, les transactions et les rendus PDF. Documenter les versions réellement testées et distinguer tests automatisés, parcours graphiques automatisés et recette utilisateur. Les qualifications Windows et leurs réserves sont décrites dans les rapports GEMAPI-STABILISATION ; l’audio matériel Windows reste non qualifié.

Montagny comprend cinq JPEG originaux et vingt prestations de recette portant chacune une référence photographique volontairement introuvable. Garder absents les vingt fichiers nommés selon la convention documentée dans [le scénario PDF](demo/README.md#photographies-et-cas-de-recette-pdf). Vérifier que le rapport détaillé affiche « Photographie indisponible » et contrôler toute autre référence manquante.
