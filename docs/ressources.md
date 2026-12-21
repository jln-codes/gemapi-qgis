# Ressources de construction

Le fichier [ressources-publiables.sha256](../scripts/ressources-publiables.sha256) fixe les empreintes des fichiers binaires et cartographiques revus. Toute modification demande une nouvelle vérification de contenu, d’origine et de droits.

| Ressources | Origine et usage |
| --- | --- |
| Trois GeoPackage de communes et contours | Extrait OpenStreetMap 2022 et contours dérivés. Attribution ODbL 1.0, entrées et empreintes décrites dans les [sources de Montagny](../demo/data/SOURCES.md). |
| GeoPackage de cours d’eau | Sélection publique de la BD TOPAGE, IGN et OFB. 105 entités, identifiants canoniques et provenance dans les [sources de Montagny](../demo/data/SOURCES.md). |
| 36 JPEG | Illustrations fictives générées par IA pour Montagny. Le constructeur matérialise 123 copies d’après le manifeste. Les vingt fichiers volontairement absents servent à la recette PDF. |
| Quatre captures de la notice QField | Parcours sur le scénario fictif de Montagny. Les libellés de qualification figurant dans ces captures datent de la version utilisée pour la notice. |
| Quatre illustrations du README public | Captures documentaires réalisées sous QGIS 3.44.15 et QField Linux 4.4.0 avec Montagny enrichi, extension 0.9.61. Carte hors ligne, fiche de désordre, historique avec miniatures et formulaire de collecte. Les ressources géographiques et photographiques conservent leurs attributions. |
| Icônes, styles, visuel générique des rapports et diagrammes | Ressources du projet. Le diagramme est généré depuis le catalogue. |

Les exceptions du `.gitignore` nomment chaque ressource qualifiée. Le [contrôle de contenu](../scripts/check_public_content.py) vérifie les empreintes des sources recensées et ouvre les ZIP et TAR générés, y compris les conteneurs internes. Les scénarios de démonstration doivent rester exclusivement fictifs ou issus de ressources géographiques redistribuables. Conserver les données de travail, rapports privés, clés et fichiers d’accès sur un espace distinct.
