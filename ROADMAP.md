# GEMAPI-QGIS — Feuille de route active

**État au 20 décembre 2026 — socle de développement 921, extensions 0.9.53 et format terrain 15.**

Ce fichier est l'unique feuille de route du dépôt. Il décrit les travaux restants, les anomalies ouvertes, les dépendances et les arbitrages en attente. Il n'est ni un journal de développement, ni une archive de chantiers. Les règles permanentes relèvent d'[AGENTS.md](AGENTS.md), les décisions durables des contrats spécialisés et l'historique de Git.

**Entretien obligatoire.** Au début et à la fin de chaque mission, vérifier les statuts et appliquer les règles de rétention d'[AGENTS.md](AGENTS.md#entretien-de-la-feuille-de-route).

- **Prévu, en cours, en attente de validation, à arbitrer, différé, suspendu ou réserve ouverte** : conserver tant que le besoin demeure.
- **Clôturé le…** : conserver uniquement un rappel utile, daté de la clôture réelle, pendant 30 jours calendaires maximum ; retirer le rappel avant ce terme s'il devient inutile.
- **Référence courante** : actualiser le socle et les liens vers les contrats en vigueur.

Retirer les travaux abandonnés et les orientations remplacées. Les réserves non levées restent des sujets ouverts distincts. Les anomalies et demandes d'amélioration peuvent également être suivies dans [GitHub Issues](https://github.com/jln-codes/gemapi-qgis/issues). Une inscription dans cette feuille de route n'autorise pas à engager le chantier.

## 1. Socle de reprise — référence courante

- Deux éditions autonomes : GEMAPI-QGIS et SEAH-Suivi, avec un constructeur commun. La branche `development` constitue le socle de développement ; le modèle courant se construit à neuf.
- La politique géométrique 921 distingue dessins propres et héritages dynamiques. La longueur des digues est calculée sur le tracé. Le [contrat canonique](docs/CONTRAT-METIER-CANONIQUE.md), le [modèle SQL et ses ressources officielles](model/README.md#ressources-officielles-du-modèle-921) et la [doctrine de l'écosystème](docs/architecture-ecosysteme.md) constituent les références en vigueur.
- Les constructeurs externes de migration et de données professionnelles restent indépendants. Toute évolution métier canonique doit être coordonnée avec GEMAPI-app et les constructeurs concernés.

## 2. Évolutions à examiner

| Sujet | Statut | Travail restant / critères de clôture |
|---|---|---|
| Messages des opérations spécialisées depuis les fiches natives | Prévu | Harmoniser l'avertissement lorsque la même base est encore en édition QGIS : « Cette opération est gérée par l’extension. Terminez la session d’édition QGIS avant de poursuivre. » Vérifier notamment Gestion des tronçons et les autres commandes spécialisées soumises à la même protection. Conserver les protections transactionnelles, sans enregistrer, annuler ou fermer automatiquement les sessions d'édition. Aucun changement de modèle. |
| Disponibilité du choix du logo des rapports | Prévu | Harmoniser l’activation des cinq commandes du menu natif Extensions : griser « Choisir le logo des rapports… » lorsqu’aucune base compatible avec l’édition concernée n’est ouverte. Vérifier les deux éditions, les changements de projet et la coexistence dans un même profil. Conserver les logos séparés par édition, leur persistance dans le profil et les commandes de lancement. Aucun changement de modèle. |
| Présentation de la filiation lors du signalement d’un désordre | Prévu | Distinguer visuellement le sélecteur du patrimoine de rattachement du rappel de sa filiation : présenter une rubrique compacte intitulée « Filiation patrimoniale », à raison d’une ligne par niveau, de la racine au patrimoine sélectionné. Afficher la famille et la désignation de chaque objet avec une indentation légère selon la profondeur et mettre en évidence le dernier niveau, sans donner l’apparence d’une liste de sélection. Conserver la filiation complète, son affichage sans troncature, les rattachements admissibles et les éventuelles fonctions de navigation existantes. Adapter la hauteur au contenu et vérifier les deux éditions, y compris les filiations longues. Aucun changement de modèle. |
| Arrondi des longueurs et repères métriques | Prévu | Afficher les distances exprimées en mètres à l’unité près (arrondi au mètre le plus proche, sans décimales), notamment les longueurs des digues et tronçons, les bornes métriques de début et de fin des tronçons et les autres longueurs métier. Harmoniser fiches, tables attributaires, modales, QField et rapports PDF. Conserver intégralement la précision des géométries, mesures calculées et bornes stockées pour assurer la continuité des tronçons et éviter les erreurs cumulées. Aucun arrondi des données persistées, aucune modification du modèle canonique. |
| Cartes de synthèse A3 paysage des patrimoines principaux | Prévu | Proposer la génération automatique de cartes autonomes légendées au format A3 paysage, une par patrimoine principal structurant (digue, cours d’eau AH, ouvrage AH, zone de stockage AH, milieu naturel dans GEMAPI uniquement). Cadrer la carte sur son emprise avec une marge adaptée ; mettre les désordres au premier plan, y compris ceux rattachés indirectement via ses composants, en respectant les géométries effectives et la filiation. Prévoir une légende lisible, une échelle, une indication du nord et une identification du patrimoine, avec export PDF. Respecter la charte cartographique commune et conserver un contexte discret. Arbitrer avant implémentation les modalités de pagination ou de cadrage complémentaire des patrimoines très étendus, ainsi que les filtres de désordres (actifs, archivés, urgence). Aucun changement de modèle ; ne pas étendre aux prestations à ce stade. |
| Dates de suivi des tronçons | À arbitrer — validation explicite obligatoire | Réexaminer la pertinence de `date_debut` et `date_fin`. Les tronçons constituent un découpage analytique continu et interdépendant des digues ; leur archivage individuel ne permet pas de modifier valablement ce découpage. Étudier la suppression des deux champs et ses impacts sur les données, rapports, formulaires, échanges terrain et PostgreSQL, en préservant UUID, désignations, bornes, segmentation, révisions et traçabilité. **Redemander explicitement la validation de l'utilisateur avant toute suppression de champ ou de donnée.** En attendant, conserver les champs et leur comportement actuel. |

## 3. Qualification et recette — réserves ouvertes

- Achever la recette humaine des deux éditions sur les environnements cibles, notamment Android et Windows. Vérifier la numérisation manuelle des observations avec géométrie facultative, notamment lignes et surfaces, les emprises mixtes, le reclassement Desktop et les conflits de retour terrain.
- Maintenir les protections d'intégrité et la [réserve SQLite 3.53.4](docs/GEMAPI-SQLITE-INTEGRITE-01.md) tant qu'elle n'est pas levée.
- Attendre la recette humaine avant toute publication définitive. Transmettre les ressources figées du modèle aux constructeurs SQLite et PostgreSQL lors des évolutions autorisées et vérifier leur convergence sans migration professionnelle implicite.
