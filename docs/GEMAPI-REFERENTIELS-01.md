# Qualification de la référence SQLite 917

Le socle associe Desktop **0.9.38**, gemapi-qfield **0.9.4**, SQLite **917** et le format terrain **11**. Le catalogue neuf comprend 48 tables, dont deux techniques, et 293 entrées réparties dans 19 référentiels. Le dépôt actif fixe le modèle et les extensions dans son commit racine. [Commit 5278031](https://github.com/jln-codes/gemapi-qgis/commit/5278031da56d6463b1ce730005388f820edf70b4) · [Ressources officielles](../model/README.md#ressources-officielles-du-modèle-917)

La valeur de saisie **Visite de surveillance programmée (VSP)** désigne la visite courante programmée. Choisir **VTA** pour une visite technique approfondie. L’article emploie la formulation « visites de surveillance programmées ». Le sigle VSP relève du vocabulaire de saisie du projet. [Arrêté du 8 août 2022, article 3](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000051064362)

| Contrôle | Couverture |
| --- | --- |
| Catalogue neuf et végétation | Codes, libellés, identifiants, FK, catégories, empreinte et booléen `invasive` sous connexion protégée. [Tests du modèle](https://github.com/jln-codes/gemapi-qgis/blob/58cf867/tests/model/test_referentiels_917.py) |
| QGIS Desktop Linux | Formulaires, créations et réouvertures dans les dix SCR, réinstallation des ZIP dans une même session, rapports PDF et médias. [Qualification du dépôt actif](https://github.com/jln-codes/gemapi-qgis/actions/runs/50038362695) |
| Échanges sur banc PyQGIS | Catégorie et type, Haie invasive, Pied de talus, VEI et Hydrocurage. Missions complètes et sélectives, refus transactionnels et rejeu. [Banc des référentiels terrain](../plugin/tests/qualifier_referentiels_terrain.py) |
| QField graphique Linux | Le pilote local sous QField 4.4.0 a vérifié la remise à vide du type au changement de catégorie, une prestation associative et la réintégration de Haie-1 invasive et SUI-1. Les relectures SQLite indépendantes ont confirmé le retour sans doublon. |

Activer gemapi-qgis avant d’ouvrir les fiches du projet Desktop. Sous QGIS 3.44.15, le banc a reproduit un arrêt lors de l’ouverture du formulaire de végétation sans l’extension active. Les essais graphiques locaux dans QField ont signalé des avertissements OGR et QML sans perte observée dans les retours contrôlés. Les parcours Android restent à qualifier. [Procédure de qualification](construction.md) · [Réserve SQLite](GEMAPI-SQLITE-INTEGRITE-01.md)
