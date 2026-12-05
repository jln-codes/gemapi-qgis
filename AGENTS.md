# GEMAPI-QGIS

Ce dépôt développe deux éditions autonomes pour QGIS Desktop et SpatiaLite. `development` porte l’édition complète, `main` sa version stable et `legacy` l’édition historique à 16 tables. Développer et qualifier chaque édition dans sa lignée. Promouvoir la complète de development vers main après qualification. Ne pas synchroniser automatiquement les branches. Préserver les historiques sans force-push.

Le SQL natif dans `model/schema.sql` définit le modèle de la branche. Régénérer dictionnaire et diagrammes depuis le catalogue installé. Conserver les UUID, les règles transactionnelles, les formulaires et les références photographiques relatives. Le plugin et les tests utilisent une base locale. La démo doit être reconstruite sur un clone propre avec les seules sources fictives et territoriales documentées.

Conserver intégralement les fichiers historiques CABBALR, leurs corpus et leur notice. Les exclure des distributions et de la recette courante. Préserver les licences, attributions et rapports historiques. Les fichiers de clés restent privés. Écrire les sorties temporaires sous audits/ et vérifier les fichiers indexés avant publication.

Chaque livraison comprend le ZIP installable et la démo autonome de sa propre édition. Tester leur extraction en profil QGIS vierge sous Linux, les chemins après déplacement, les photos, les transactions et les rendus PDF. Documenter les versions réellement testées. La qualification Windows reste reportée jusqu’à une recette sur poste Windows réel.
