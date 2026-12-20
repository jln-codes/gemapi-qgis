# GEMAPI-QGIS — Feuille de route active

**État au 20 décembre 2026 — modèle SQLite 920, extensions unifiées 0.9.52, format terrain 14.**

Ce fichier est l'unique feuille de route du dépôt. Il décrit les travaux restants, les anomalies ouvertes, les dépendances et les arbitrages en attente. Il n'est ni un journal de développement, ni une archive de chantiers. Les règles permanentes relèvent d'[AGENTS.md](AGENTS.md), les décisions durables des contrats spécialisés et l'historique de Git.

**Entretien obligatoire.** Au début et à la fin de chaque mission, vérifier les statuts et appliquer les règles de rétention d'[AGENTS.md](AGENTS.md#entretien-de-la-feuille-de-route).

- **Prévu, en cours, en attente de validation, à arbitrer, différé, suspendu ou réserve ouverte** : conserver tant que le besoin demeure.
- **Clôturé le…** : conserver uniquement un rappel utile, daté de la clôture réelle, pendant 30 jours calendaires maximum ; retirer le rappel avant ce terme s'il devient inutile.
- **Référence courante** : actualiser le socle et les liens vers les contrats en vigueur.

Retirer les travaux abandonnés et les orientations remplacées. Les réserves non levées restent des sujets ouverts distincts. Les anomalies et demandes d'amélioration peuvent également être suivies dans [GitHub Issues](https://github.com/jln-codes/gemapi-qgis/issues). Une inscription dans cette feuille de route n'autorise pas à engager le chantier.

## 1. Socle de reprise — référence courante

- Deux éditions autonomes : GEMAPI-QGIS et SEAH-Suivi, avec un constructeur commun. La branche `development` constitue le socle de développement ; le modèle courant se construit à neuf.
- Le [contrat canonique](docs/CONTRAT-METIER-CANONIQUE.md), le [modèle SQL et ses ressources officielles](model/README.md#ressources-officielles-du-modèle-920) et la [doctrine de l'écosystème](docs/architecture-ecosysteme.md) constituent les références en vigueur.
- Les constructeurs externes de migration et de données professionnelles restent indépendants. Toute évolution métier canonique doit être coordonnée avec GEMAPI-app et les constructeurs concernés.

## 2. Évolutions à examiner

| Sujet | Statut | Travail restant / critères de clôture |
|---|---|---|
| Messages des opérations spécialisées depuis les fiches natives | Prévu | Harmoniser l'avertissement lorsque la même base est encore en édition QGIS : « Cette opération est gérée par l’extension. Terminez la session d’édition QGIS avant de poursuivre. » Vérifier notamment Gestion des tronçons et les autres commandes spécialisées soumises à la même protection. Conserver les protections transactionnelles, sans enregistrer, annuler ou fermer automatiquement les sessions d'édition. Aucun changement de modèle. |
| Longueur calculée des digues | Prévu — prochaine évolution de schéma autorisée | Ajouter à `digues` un champ automatique `longueur_m` (mètres), dérivé du tracé de la digue et non éditable. Prendre pour référence le champ généré existant d'`ah_sections`, examiner sa compatibilité avec SQLite/SpatiaLite, QGIS et les échanges terrain. Calculer à partir de la géométrie de référence, non des tronçons ; actualiser après toute modification du tracé. Afficher la longueur dans la fiche et la table attributaire, vérifier les dix SCR métriques et harmoniser le modèle PostgreSQL. Ne pas modifier le modèle 920 dans le cadre de cette inscription. |
| Arrondi des longueurs et repères métriques | Prévu | Afficher les distances exprimées en mètres à l’unité près (arrondi au mètre le plus proche, sans décimales), notamment les longueurs des digues et tronçons, les bornes métriques de début et de fin des tronçons et les autres longueurs métier. Harmoniser fiches, tables attributaires, modales, QField et rapports PDF. Conserver intégralement la précision des géométries, mesures calculées et bornes stockées pour assurer la continuité des tronçons et éviter les erreurs cumulées. Aucun arrondi des données persistées, aucune modification du modèle 920. |
| Politique géométrique des désordres, observations et prestations | À arbitrer — priorité de conception, décision différée | Auditer conjointement les trois objets : le modèle 920 impose un dessin propre aux désordres, permet l’héritage dynamique pour les observations sans dessin propre et conserve une capture historique pour les prestations utilisant leur parent ou des objets associés. Examiner l’harmonisation vers un héritage dynamique (préférence exprimée, non validée), une capture figée ou des différences justifiées métier. Une géométrie propre reste indépendante du parent ; distinguer explicitement localisation dessinée, héritée et capturée. Rendre le mode et les conséquences d’une modification du parent intelligibles à la création et à la consultation. Évaluer les emprises et mesures historiques des prestations, les observations liées aux désordres, la filiation, le reclassement, les rapports, les échanges terrain et les migrations. Définir un contrat commun SQLite/PostgreSQL et soumettre le choix à validation explicite avant toute évolution. Conserver intégralement le modèle 920 et les captures existantes dans l’intervalle. |
| Dates de suivi des tronçons | À arbitrer — validation explicite obligatoire | Réexaminer la pertinence de `date_debut` et `date_fin`. Les tronçons constituent un découpage analytique continu et interdépendant des digues ; leur archivage individuel ne permet pas de modifier valablement ce découpage. Étudier la suppression des deux champs et ses impacts sur les données, rapports, formulaires, échanges terrain et PostgreSQL, en préservant UUID, désignations, bornes, segmentation, révisions et traçabilité. **Redemander explicitement la validation de l'utilisateur avant toute suppression de champ ou de donnée.** En attendant, conserver les champs et leur comportement actuel. |

## 3. Qualification et recette — réserves ouvertes

- Achever la recette humaine des deux éditions sur les environnements cibles, notamment Android et Windows. Vérifier la numérisation manuelle des observations avec géométrie facultative, notamment lignes et surfaces, les emprises mixtes, le reclassement Desktop et les conflits de retour terrain.
- Maintenir les protections d'intégrité et la [réserve SQLite 3.53.4](docs/GEMAPI-SQLITE-INTEGRITE-01.md) tant qu'elle n'est pas levée.
- Attendre la recette humaine avant toute publication définitive. Transmettre les ressources figées du modèle aux constructeurs SQLite et PostgreSQL lors des évolutions autorisées et vérifier leur convergence sans migration professionnelle implicite.
