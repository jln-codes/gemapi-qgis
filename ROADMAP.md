# GEMAPI-QGIS — Feuille de route active

**État au 26 décembre 2026 — releases publiques 0.9.65 ; candidat 0.9.68 en consolidation, publication suspendue ; modèle SQLite correctif 925, format terrain 16, proposition cartographique 0.1.2-draft.2.**

Ce fichier est l'unique feuille de route du dépôt. Il décrit les travaux restants, les anomalies ouvertes, les dépendances et les arbitrages en attente. Il n'est ni un journal de développement, ni une archive de chantiers. Les règles permanentes relèvent d'[AGENTS.md](AGENTS.md), les décisions durables des contrats spécialisés et l'historique de Git.

**Entretien obligatoire.** Relire la feuille de route au début d'un lot ; actualiser les statuts en fin de lot ou lors d'un arbitrage ou blocage significatif et appliquer les règles de rétention d'[AGENTS.md](AGENTS.md#entretien-de-la-feuille-de-route).

- **Prévu, en cours, en attente de validation, à arbitrer, différé, suspendu ou réserve ouverte** : conserver tant que le besoin demeure.
- **Clôturé le…** : conserver uniquement un rappel utile, daté de la clôture réelle, pendant 30 jours calendaires maximum ; retirer le rappel avant ce terme s'il devient inutile.
- **Référence courante** : actualiser le socle et les liens vers les contrats en vigueur.

Retirer les travaux abandonnés et les orientations remplacées. Les réserves non levées restent des sujets ouverts distincts. Les anomalies et demandes d'amélioration peuvent également être suivies dans [GitHub Issues](https://github.com/jln-codes/gemapi-qgis/issues). Une inscription dans cette feuille de route n'autorise pas à engager le chantier.

## 1. Socle de reprise — référence courante

- Deux éditions autonomes : GEMAPI-QGIS et SEAH-Suivi, constructeur commun, branche `development` ; le modèle courant se construit à neuf.
- Dernière révision technique qualifiée de la candidate : `16586da1ca5bd5d53951f380eb1fec4e01e7e9b7` ([CI 51628837529](https://github.com/jln-codes/gemapi-qgis/actions/runs/51628837529)). Les anomalies de recette humaine suspendent la publication ; 0.9.65 reste publique.
- Modèle SQLite correctif 925 et format terrain 16 pour la consolidation 0.9.68. La [reprise ciblée 924 → 925](docs/construction.md#reprise-ciblée-sqlite-924--925) préserve les données, le QGZ et le retour des missions de la base d’origine. Convergence métier avec PostgreSQL 911, qualifié localement côté App, avec numérotations physiques indépendantes. La politique géométrique distingue dessins propres et héritages dynamiques ; la longueur des digues est calculée sur le tracé. Références : [contrat canonique](docs/CONTRAT-METIER-CANONIQUE.md), [modèle SQL et ressources officielles](model/README.md#ressources-officielles-du-modèle-925), [doctrine de l'écosystème](docs/architecture-ecosysteme.md).
- Les constructeurs externes de migration et de données professionnelles restent indépendants. Toute évolution métier canonique doit être coordonnée avec GEMAPI-App et les constructeurs concernés. Aucun travail sur les données professionnelles dans la consolidation.
- La candidate de consolidation emploie la proposition 0.1.2-draft.2, issue de la charte approuvée 0.1.1. Les rapports PDF constituent un chantier dédié, suivi séparément.

## 2. P0 — Stabilisation et critères de publication de la 0.9.68

La réalisation est organisée en lots cohérents, indépendamment des identifiants individuels de suivi ci-dessous. Regrouper les modifications et mutualiser les environnements, les essais pertinents et les qualifications des éditions. Un seul cycle complet de qualification et de préparation des distributions est prévu après les lots 1 et 2. Les points 3 à 6 sont ultérieurs, sauf arbitrage explicite. Les validations de conception et de sécurité ne sont pas supprimées.

### 2.1 Lot 1 — Pérennité des projets et édition native

**Statut : retour aux groupes de la 0.9.65 et correctif SQL 925 intégrés. Qualification consolidée en cours.**

#### GEMAPI-PERENNITE-PROJETS-01 — Architecture maître/dérivé (QGIS-01 à 03)

**Statut : architecture maître/dérivé validée, arborescence 0.9.65 rétablie.** Les noms exacts des groupes intégrables et les identifiants canoniques font partie du contrat du maître. L’ordre de rendu reste indépendant. Le précédent essai 01A avait montré la perte de 37 des 75 couches intégrées et de la référence Digues dans l’atlas après le renommage des groupes. Dans QGIS 3.44.15, le même dérivé conserve ses 75 couches initiales et charge trois fonds supplémentaires après remplacement du maître au même chemin. Digues reste référencée dans l’atlas, les photographies et la fiche native s’ouvrent, le patrimoine est en lecture seule et la couche personnelle reste éditable. Le QGZ dérivé n’a pas été réécrit.

Le projet maître reste régénérable depuis SQLite. Les couches métier intégrées sont en lecture seule et les commandes métier d’écriture demandent de revenir au maître. Les couches personnelles restent éditables. QGIS ne recopie pas automatiquement les relations métier du maître dans le dérivé. L’actualisation explicite reste disponible.

- Stabiliser les identifiants canoniques des couches et relations et les noms uniques des groupes intégrables reconnus. Prévoir un remplacement explicite, sûr et réversible du maître (construction temporaire, validation, sauvegarde, contrôle des sessions d'édition, remplacement au même chemin). Aucune écriture silencieuse ni régénération systématique à l'ouverture. Préserver les QGZ mixtes existants et leurs personnalisations ; proposer si nécessaire une transition ciblée et réversible, sans transfert automatique supposé universel.
- Écriture native depuis un projet dérivé : lors de la recette, le collage géométrique dans Structures constitutives (lignes) suivi du formulaire a été rejeté à l'enregistrement avec « Connexion GEMAPI avec intégrité active requise », contrairement au maître. Reproduire sur base fictive, confirmer l'identification des couches et le comportement de la connexion SpatiaLite native (AutomaticGroups, contexte d'auteur et garde-fous d'intégrité). L'orientation validée n'est pas d'autoriser l'écriture du patrimoine depuis le dérivé : informer clairement et appliquer la lecture seule aux couches GEMAPI intégrées et aux commandes d'écriture métier concernées, sans limiter les couches personnelles. Interdire l'engagement d'une saisie vouée à l'échec ; le maître conserve collage natif, UUID propres, formulaires et transactions protégées.
- Si l'essai est concluant, proposer une simplification autour de « Régénérer le projet maître… » et « Créer un projet depuis une base existante… ». Supprimer uniquement, après validation explicite, les mécanismes de maintenance rendus inutiles. Si la régénération casse des références, qualifier le correctif minimal ou conserver temporairement la maintenance ciblée. Le traitement des anciens groupes résiduels, les sauvegardes et la non-régression des projets existants restent nécessaires ; ne pas effacer de groupes ou couches personnels sur la seule foi de leur nom. Documenter les limites des dérivés et actualiser les contrats permanents après arbitrage et qualification.
- Clôture : pas de rupture de références, pas de groupe standard vide injustifié ni couche métier orpheline, conservation de l'atlas et des relations personnelles, consultation des couches intégrées et interdiction d'écriture préventive, édition protégée fonctionnelle du maître, restauration possible de la sauvegarde, recette humaine des deux éditions. Contrat métier et format terrain inchangés.

#### GEMAPI-EDITION-GEOMETRIQUE-01 — Modifications successives (QGIS-11)

**Statut : corrigé dans le modèle 925, essais natifs ciblés réussis dans les deux éditions.** L’attribution du cours d’eau repart de l’horodatage courant de la ligne après la réinitialisation de la direction. Les ajouts, déplacements et suppressions de sommets, l’accrochage, l’annulation, le rétablissement et l’enregistrement final en une seule session AutomaticGroups ont été vérifiés sur Montagny. Le verrou des bornes d’une digue continue de s’appliquer.

La reprise explicite vérifie le catalogue 924, sauvegarde la base puis remplace le déclencheur et son numéro de modèle sous transaction. Un retour 924 au format 16 a été réintégré sur sa base d’origine passée en 925 dans chaque édition. Une copie est refusée et le rejeu reste sans effet. PostgreSQL 911 calcule la direction dans la ligne en cours d’écriture et évite la mise à jour imbriquée à l’origine du défaut SQLite.

### 2.2 Lot 2 — Cartographie et lisibilité

**Statut : corrections intégrées à la proposition de consolidation. Recette des réglages typographiques requise.**

#### GEMAPI-CARTOGRAPHIE-02B — Consolidation de la charte et des fonds

**Statut : techniquement qualifié, recette humaine incomplète ; correction des fonds et des défauts de légende avant publication.**

- Charte corrective 0.1.1 : ouvrages hydrauliques gris `#929292` dans les trois dimensions, cheminements en pointillés noirs, digues/tronçons/SE orange `#FF9F48`, emprises SE en contours pointillés avec remplissage transparent de même couleur. Préserver variantes clair/sombre et par urgence, statuts des prestations et rouge générique des missions sélectives si leur historique complet est incertain. Légende, couches gérées et ordre de rendu standard cohérents avec la charte, sans modifier les couches personnelles.
- Fonds IGN Épuré, Plan raster et orthophotographies : opacité de couche à 100 % par défaut, sans modifier transparences intrinsèques ou NoData des rasters complémentaires ; conserver les fonds personnels. Vérifier projet neuf, démo et régénération/actualisation selon l'arbitrage du lot 1.
- Les derniers commits rendent portables les polices du Plan Épuré, mais ne démontrent pas la correction de la densité des labels (QGIS-04). La charte typographique métier (QGIS-07) et la densité des labels IGN (QGIS-04) sont intégrées au même lot de consolidation. Évaluer les limites propres aux fonds fournis : toute réserve non corrigeable localement est documentée et soumise à arbitrage, sans réécriture disproportionnée du moteur cartographique.
- Qualifier les deux éditions et les rendus Desktop/QField concernés. Transmettre les corrections communes versionnées à GEMAPI-App dans le cadre de CARTOGRAPHIE-02C.

#### GEMAPI-CARTOGRAPHIE-TYPOGRAPHIE-01 — Étiquettes métier (QGIS-07)

**Statut : proposé dans la charte 0.1.2-draft.2, recette humaine requise.** Arial Black pour les patrimoines secondaires, avec repli DejaVu Sans gras puis sans sérif gras. Points 8,5 pt, lignes 8 pt et surfaces 9 pt, placements adaptés, halos ajustés et seuils 1:15 000 ou 1:20 000 selon la géométrie. Comparaison QGIS sur Montagny en fonds clair et sombre. La transcription dans GEMAPI-App reste différée.

#### GEMAPI-CARTOGRAPHIE-FONDS-02 — Densité des étiquettes IGN (QGIS-04)

**Statut : adaptation QGIS mesurée sur deux cadres Montagny, recette humaine requise.** La source de tuiles et les 123 règles du style officiel concordent. GEMAPI-App utilise des tuiles WebP rendues avec MapLibre Native. QGIS applique le placement PAL en direct. L’adaptation QGIS aligne le zoom natif maximal sur 18 et espace les répétitions. À emprise identique, QGIS est passé de 989 à 888 étiquettes au zoom 14 et de 2 259 à 2 124 au zoom 16. Les fonds IGN gérés sont opaques par défaut. Les étiquettes déjà rendues par le fournisseur dans une tuile raster suivent le rendu du fournisseur.

### 2.3 Consolidation commune des lots 1 et 2 — GEMAPI-ERGONOMIE-02 — Recette consolidée et publication

**Statut : candidat 0.9.68 sur modèle 925 en qualification consolidée, publication suspendue, recette humaine requise.** Préserver les acquis. Un seul cycle complet de qualification des deux éditions et des distributions à l'issue des lots 1 et 2, sur une même révision candidate ; tests locaux ciblés en cours de développement. Ne reconstruire les ZIP qu'à ce jalon (sauf nécessité technique démontrée), sans incrémenter les versions intermédiaires :

- Sélection, recherche cartographique des observations, filtres et pagination sans présélection ni perte du rattachement, modification/transfert/reclassements déjà autorisés, confirmation du passage à urgence Indéfini ; maintien du contexte cartographique, sélection, fiche et onglet, conservation des brouillons natifs et remise au premier plan des fiches masquées bloquantes. UUID visibles uniquement en traçabilité. Préserver les contributions à l'emprise des prestations, leurs liens et captures.
- **GEMAPI-PHOTOS-NAVIGATION-01 — candidat 0.9.68, recette humaine requise.** Galeries Desktop paginées et catégories QField à partir des propriétaires réels : observations et prestations propres, observations des désordres, photographies du suivi direct du patrimoine, prestations principales/secondaires y compris informatives. Liens vers désordre, observation propriétaire ou prestation ; conserver historiques, listes et retours contextuels, aucune remontée récursive arbitraire ni nouveau rattachement.
- **Arrondi des longueurs et repères métriques — candidat 0.9.68, recette humaine requise.** Présentation au mètre entier (demi-unités en s'éloignant de zéro), préserver valeurs exactes, bornes du découpage, géométries, quantités et autres mesures ; saisie exacte dans les tronçons, présentation PDF et champs consultatifs des missions nouvelles.
- Maintenir les protections d'édition et les contrôles transactionnels ; qualifier commandes natives et de l'extension, annulations et refus explicites. Les parcours fonctionnels de section 3 ne sont pas déjà réalisés au seul motif que la CI est verte.
- **Publication 0.9.68 — suspendue.** Après résolution des blocages et accord sur le périmètre, construire les deux éditions depuis une seule révision exacte, qualifier lots et empreintes ; recette humaine consolidée. Publication de `main` et des releases seulement sur autorisation explicite. Modèle correctif 925 et format terrain 16. Aucune intervention sur les données professionnelles.

## 3. P1 — Lots fonctionnels ultérieurs de priorité haute

Ces lots sont à examiner après stabilisation 0.9.68. Aucun lancement automatique ; conserver les identifiants individuels pour la traçabilité, mutualiser les validations de non-régression pertinentes et les distributions lors du prochain jalon de publication.

### 3.1 Lot 3 — Correction et reclassement des objets

**Statut : prévu, conception ciblée et coordination avec GEMAPI-App avant les mutations à risque.**

#### GEMAPI-MUTATIONS-PATRIMOINE-01 — Dimension géométrique (QGIS-06)

**Statut : prévu après stabilisation de la 0.9.68, priorité haute.** Rattrapage principalement destiné à GEMAPI-QGIS. Dans GEMAPI-App, l’éditeur remplace déjà la géométrie d’un objet existant par un type autorisé pour sa famille, en conservant son identité et en contrôlant sa révision. L’ajout de parties aux géométries multiples est pris en charge. Des tests couvrent notamment le passage d’une prestation ponctuelle à une prestation linéaire.

- Couvrir les lignes et surfaces pour les parties physiques et structures constitutives, puis les points, lignes et surfaces pour les ouvrages hydrauliques, ouvrages particuliers, végétation, réseaux et équipements, selon le contrat canonique. Conserver les dimensions des autres familles.
- Préserver UUID, attributs, désignation, filiations, prestations, désordres, observations, photographies, traçabilité et héritages géométriques. Valider le remplacement dans une opération atomique, avec annulation ou refus sans effet résiduel.
- Étudier la réutilisation des parcours QGIS de prestations, désordres et observations. Tenir compte du stockage PostgreSQL/PostGIS et SQLite/SpatiaLite. Côté App, vérifier les parcours existants et la conservation des rattachements, puis traiter les seules lacunes constatées.

#### GEMAPI-RECLASSEMENT-SUIVI-01 — Observation ↔ désordre (QGIS-05)

**Statut : à cadrer après stabilisation de la 0.9.68, priorité haute.** Évolution métier commune. GEMAPI-App prend déjà en charge le reclassement entre familles secondaires, désordre → patrimoine secondaire et le transfert distinct vers un autre patrimoine support. Ces parcours prévisualisent les conséquences et contrôlent les dépendances, révisions et attributs spécifiques tout en conservant l’UUID. La conversion bidirectionnelle observation ↔ désordre reste à définir.

- Comparer les mécanismes transactionnels des deux applications et réutiliser les mécanismes pertinents. Distinguer les deux conversions du rattachement d’une observation à un désordre.
- Définir la conservation des données et des identités, les transformations admissibles et les motifs de refus. Traiter les observations multiples, l’urgence, les dates, les géométries propres ou héritées, les prestations associées et les photographies. Appliquer les validations et la traçabilité canoniques.
- Étudier la pertinence de patrimoine secondaire → désordre en conception. Son implémentation relève d’un arbitrage distinct.

Le cadrage s’appuie sur GEMAPI-App à la révision `260c04375d3eef9f4da1bb19871b3dd696ebfc65`, notamment le contrat `docs/GEMAPI-MUTATIONS.md`, `editing.py`, `reorganisation.py`, `map-geometry-editor.js`, `test_pg02.py` et `gemapi-geometries.spec.js`.

### 3.2 Lot 4 — Cycle de vie des objets : GEMAPI-CYCLE-DE-VIE-01 — Dépendances et opérations descendantes (QGIS-10)

**Statut : audit et conception prioritaires ; suppression haute, archivage/validation à arbitrer, médias faibles.** La suppression d'un désordre dupliqué a échoué malgré le détachement des prestations et de références photo : l'observation dépendante n'était pas accessible au détachement. Le sujet antérieurement différé des suppressions contextuelles depuis les fiches natives est intégré à cette étude, pas à un second parcours indépendant.

- 01A — Cartographier exhaustivement filiations métier, associations secondaires, dépendances techniques, références partagées et relations spatiales calculées. Déterminer ce qui dépend réellement d'un objet et ce qui peut rester autonome, notamment les prestations à liens multiples ; distinguer contraintes SQL des cascades métier. Ne pas supprimer un objet simplement situé dans une emprise ou visible dans un rapport.
- 01B — Suppression : interface unifiée d'analyse des dépendances, plan explicite (conserver/détacher, transférer, supprimer seulement les dépendances exclusives lorsque justifié), récapitulatif et confirmation, exécution transactionnelle avec contrôle des révisions et autres rattachements, annulation totale en cas d'échec. Pas de cascade silencieuse ni perte d'objet partagé, ni désactivation des protections SQL. Étudier le rôle de la fusion de doublons et les mécanismes de transfert existants ; ne pas l'implémenter sans arbitrage.
- 01C — Archivage/désarchivage descendants : évaluer la propagation sélective aux filiations pertinentes et le maintien des objets partagés ; ne pas déduire automatiquement la disponibilité d'un objet de celle d'un seul parent.
- 01D — Validation descendante : examiner une validation explicite des descendants sélectionnés ; conserver les règles valid pour collecte terrain, import, reclassement et saisie bureau. Ni association spatiale, ni simple validation du parent ne doit valider implicitement un suivi non contrôlé.
- 01E — Médias, priorité faible : analyser les références de fichiers, missions hors ligne et synchronisations en attente ; comparer conservation, quarantaine ou réconciliation/nettoyage périodique. Diagnostic des fichiers orphelins et références sans fichier d'abord, aucune suppression physique automatique sans décision et vérification de toutes les références. Ne pas assimiler suppression d'une fiche photo à suppression du fichier.
- Définir la politique commune avec GEMAPI-App en conservant les différences techniques PostgreSQL/SQLite. Qualification des deux éditions, cas de doublon avec observations et photos, objets exclusifs et partagés, échecs et annulations. Tout changement du modèle ou de format terrain est soumis à autorisation distincte.

### 3.3 Lot 5 — Ergonomie des créations

**Statut : prévu ; regrouper l'investigation des créations contextuelles de suivi et l'amélioration de la numérisation native depuis les fiches parentes.**

#### GEMAPI-CREATION-CONTEXTUELLE-01 — Objets de suivi (QGIS-09)

**Statut : investigation haute, réimplémentation à arbitrer.** Retrouver dans l'historique Git et les contrats les raisons du retrait de la gestion native des prestations/désordres/observations. Le parcours « Créer depuis cette fiche… » pour une prestation directe depuis une structure constitutive fonctionne lorsque l'édition native est terminée ; en édition, l'action affiche l'avertissement de protection. L'intérêt est de présélectionner le patrimoine support sans le rechercher.

- Distinguer une fiche native qui déclenche un processus métier de l'extension et une édition native de l'objet de suivi. Si maintien/rétablissement autorisé, réutiliser un processus unique de l'extension pour les trois familles (contexte présélectionné depuis la fiche, et sélection autonome depuis l'extension).
- Vérifier le parcours autonome dans les deux éditions avant et après toute modification, indépendamment de la création contextuelle : géométrie, sélection/rattachement, photos, validation, annulation, enregistrement et gestion des sessions natives actives. Ne jamais valider ni annuler implicitement une édition étrangère ; annoncer ou désactiver les actions incompatibles avant le clic. Préserver transactions et parcours terrain. Aucun retour à une gestion native redondante sans décision explicite.

#### GEMAPI-CREATION-CONTEXTUELLE-02 — Numérisation depuis une fiche parente (QGIS-08)

**Statut : prévu, priorité moyenne au sein du lot 5.** Les créations AH→cours d'eau AH, ouvrage AH, stockage AH et SE→digue fonctionnent : la carte attend la numérisation en arrière-plan, masquée par la fiche, particulièrement sur petit écran. Rendre l'étape visible et le retour/annulation explicites, par réduction ou masquage temporaire sûr de la fiche et restauration du contexte/actualisation des relations. Ne pas réimplémenter la création, préserver le dessin natif et la création depuis l'extension. Vérifier sous QGIS réel.

## 4. P2 — Améliorations de priorité moyenne et travaux déjà prévus/différés

Les statuts et dépendances des travaux préexistants sont maintenus ; leur présence en P2 n'autorise pas leur lancement ni ne fixe une échéance.

| Sujet | Statut | Travail restant / critères de clôture |
|---|---|---|
| GEMAPI-QFIELD-PATRIMOINE-01 — Création des digues et restriction des AH sur le terrain | Différé — non bloquant pour la consolidation 0.9.68, lancement soumis à autorisation | Permettre la création d’une digue depuis QField, rattachée à un système d’endiguement existant admissible dans la mission, avec numérisation manuelle ou acquisition GPS native, calcul automatique de sa longueur et validation différée au bureau selon la politique de valid. Maintenir en consultation les systèmes d’endiguement et tronçons ; ne pas autoriser la modification du tracé d’une digue existante sans arbitrage distinct, compte tenu des tronçons, repères métriques et héritages géométriques. Interdire la création de l’entité principale AH (ah), sans restreindre les parcours existants de collecte de ses ouvrages, stockages, cours d’eau et patrimoines secondaires ; ne pas modifier implicitement les droits de modification des AH existants. Examiner l’adaptation des couches actuellement consultatives, les missions complètes et sélectives, les contrôles de filiation, concurrence, validation et réintégration transactionnelle dans les deux éditions, y compris les refus et rejeux. Privilégier la conservation du modèle courant et du format terrain 16 ; soumettre toute nécessité de changement de modèle ou de format à validation préalable. Préserver les parcours de collecte et de consultation qualifiés. Aucun lancement avant autorisation. |
| GEMAPI-FORMULAIRES-COMPOSITES-01 — Création avec confirmation unique | Différé — non bloquant pour la consolidation 0.9.68, lancement soumis à autorisation | Examiner la faisabilité ciblée d’un formulaire métier composite Desktop et QField regroupant patrimoine admissible ou désordre, observation initiale et photographies facultatives avant une seule confirmation finale. Préserver les outils natifs de numérisation, les cardinalités, les protections transactionnelles, les annulations et la gestion cohérente des fichiers temporaires, sans enregistrement implicite d’éditions étrangères. Privilégier les composants natifs et les mécanismes applicatifs existants ; ne pas assimiler une suppression compensatoire à une transaction atomique. Conserver les parcours 01D tant que la solution n’est pas validée. Coordonner l’ergonomie avec GEMAPI-app ; privilégier un modèle et un format terrain inchangés, soumettre toute évolution structurelle à arbitrage explicite. |
| GEMAPI-QFIELD-FONDS-01 — Fonds cartographiques hors connexion | Différé, lancement soumis à autorisation | Préparer des fonds autonomes par périmètre de mission, privilégier la cohérence avec les fonds IGN de GEMAPI-App et examiner les solutions OpenStreetMap conformément aux conditions des fournisseurs. Étudier marges, niveaux de détail, volumes et réutilisation. Réutiliser les acquis de GEMAPI-QFIELD-RASTERS-01 et privilégier le maintien du modèle et du format terrain. |
| GEMAPI-COMPAT-QGIS-01 — Compatibilité jusqu’à QGIS 3.34 | Prévu, lancement soumis à autorisation | Examiner les trois environnements Docker Linux, API, couches, relations, formulaires, photos, transactions, rapports et projets existants. Minimum déclaré 3.44 conservé jusqu’à qualification spécifique. |
| GEMAPI-SUITE-01 — Harmonisation de la suite logicielle | Prévu, lancement soumis à autorisation | GEMAPI-QGIS, GEMAPI-QField, SEAH-QGIS (remplacement de SEAH-Suivi), SEAH-QField et GEMAPI-LiDAR (nom envisagé pour LiDAR HD 2026). Barre QGIS commune, installation, activation et désactivation indépendantes sans doublons ni suppression des commandes d’autres extensions. Distinguer noms commerciaux, distributions, identifiants techniques, préférences et contrats métier. Préparer la transition des installations et préserver projets et missions. |
| GEMAPI-EMPRISES-02 — Reprise professionnelle des emprises | Différé, soumis à autorisation | Le passage professionnel au modèle 924 est rapporté comme effectué ; vérifier le périmètre du renseignement des emprises et le statut des missions dans le chantier professionnel distinct, sans publier de données ni déclencher de reprise implicite. Conserver les projets et missions non repris sur leur socle de départ jusqu’à arbitrage. |
| Évolutions PDF complémentaires | Différé, arbitrage requis | Les évolutions de composition restent distinctes de la consolidation 0.9.68. |

## 5. P3 — Évolutions prospectives et de faible urgence

### 5.1 GEMAPI-CARTOGRAPHIE-03 — Personnalisation commune et moteur App

**Statut : différé, stratégique, dépendant des opérations prioritaires déjà validées et du redéploiement App.**

- 03A (pilotage QGIS) : exporter les styles élaborés dans QGIS dans un profil JSON versionné compatible avec la charte commune en vigueur, en incluant progressivement les paramètres d'étiquetage pertinents. Personnaliser couleurs, formes, dimensions, contours, motifs et remplissages en préservant familles, classifications, filtres, organisation des légendes et ordre de rendu ; cohérence Desktop/terrain/cartes imprimées. QGIS reste l'atelier d'édition ; étudier conversion QML/JSON sans exiger les bibliothèques QGIS en production App.
- 03B (suivi App après 03A et validation du contrat) : import, prévisualisation, validation, stockage hors Git et restauration de la charte officielle. MapLibre est déjà utilisé côté App pour la rasterisation de fonds vectoriels mis en cache. Étudier le passage à un moteur cartographique MapLibre unique pour géométries et étiquettes, sans imposer les fonds vectoriels : préserver la possibilité de fonds raster/cache rapides, la PWA hors ligne, l'édition, la sélection, la capture GPS et les cartes PDF. Ne pas acter la migration de Leaflet ni réécrire les outils sans audit et validation distincte. Tenir compte des différences de placement et de polices/glyphes ; ne pas promettre une reproduction intégrale du moteur d'étiquetage QGIS. Aucun changement de modèle et format terrain dans le contrat des styles.

### 5.2 Lot 6 — Extension du modèle GEMA/PI (conception commune)

Les deux sujets ci-dessous relèvent d'une même réflexion de modèle à long terme. Leur regroupement n'autorise ni migration ni évolution du schéma sans arbitrage explicite commun.

#### GEMAPI-COURS-EAU-01 — Commentaire (QGIS-12)

**Statut : prospectif, priorité faible.** Envisager le rétablissement du champ commentaire des cours d'eau lors d'une future évolution commune SQLite/PostgreSQL, avec formulaires, échanges et récupération des éventuelles données historiques. Préciser le périmètre, sans migration dédiée urgente.

#### GEMAPI-HYDROGRAPHIE-01 — Couverture GEMA/PI (QGIS-13)

**Statut : conception à long terme ; objectif de simplification, modèle non arbitré.** Étudier la suppression à terme de la famille `ah_sections` (« Cours d'eau AH »), redondante géométriquement avec les cours d'eau. Promouvoir `cours_eau` au rang de patrimoine structurant pleinement exploitable avec rattachements directs des familles secondaires pertinentes (structures de berge, ouvrages hydrauliques, mesures, réseaux, végétation, etc.), désordres/observations et prestations. Éviter la multiplication de parents à saisir : préserver un parent patrimonial principal unique, les associations secondaires et les prestations selon leur contrat. Conserver les filiations physiques utiles des SE/AH et des digues, ouvrages et stockages ; ne pas imposer de cours d'eau aux digues littorales ou retenues collinaires.

- Réunir les données dans les rapports du cours d'eau et dans ceux des AH/SE intéressés, sans recopier la géométrie ni compter deux fois une même identité au sein d'un rapport. Les prestations directes du cours d'eau et celles associées à ses patrimoines secondaires doivent être retrouvables, avec distinction du périmètre spatial/quantités concernées, des coûts non répartis automatiquement et des rattachements fonctionnels explicites.
- Utiliser en priorité les emprises physiques existantes des SE/AH, distinctes des zones protégées, comme base de sélection. Examiner leur éventuelle obligation de renseignement et les vues spatiales/relations de restitution sur PostGIS et SpatiaLite. La simple intersection n'est pas universelle : les SE sur une seule rive sont une configuration courante, et l'axe du cours d'eau peut ne pas intersecter l'emprise ; comparer projection, proximité qualifiée et emprise hydrographique complémentaire ajustable, y compris équipements hors emprise et confluences. Ne pas choisir automatiquement la branche la plus proche comme relation fonctionnelle. Les cours d'eau anastomosés/multiparties doivent rester admissibles, sans retour obligatoire à une ligne continue orientée ni au repérage par fraction. Le référencement linéaire reste facultatif pour des besoins métriques précis.
- Comparer sur données fictives représentatives les sections et patrimoines effectivement restitués dans les rapports, l'héritage des associations et les cas historiques (tracé/emprise évolutifs). Les relations de restitution, spatiales ou fonctionnelles, ne constituent pas des filiations de cycle de vie et ne déclenchent aucune cascade. Étudier une migration explicite qui préserve toutes les informations historiques et les rattachements, sans modifier le modèle 924 ni le 911 avant conception, qualification de faisabilité et validation communes. Aucun chantier professionnel engagé par cette inscription.

## 6. Convergence, dépendances externes et réserves techniques ouvertes

| Sujet | Statut | Travail restant / critères de clôture |
|---|---|---|
| GEMAPI-EMPRISES-01 — Spatialisation des patrimoines racines | Volet QGIS clôturé le 23 décembre 2026, PostgreSQL 911 qualifié localement, recette humaine App à confirmer | Emprises facultatives SE/AH du modèle 924, reprise fictive 923 vers 924 et actualisation explicite des deux couches des QGZ qualifiées. Recette humaine consolidée validée, livraison 0.9.65. Référence fictive commune et preuves sous audits/emprises-01/. |
| GEMAPI-RAPPORTS-02B — Mise en œuvre dans les deux moteurs PDF | Volet QGIS clôturé le 23 décembre 2026, volet GEMAPI-App à confirmer | Recette humaine consolidée validée, livraison 0.9.65. Révision initiale qualifiée 048df27, [CI réussie](https://github.com/jln-codes/gemapi-qgis/actions/runs/51202429102), ZIP CI identiques aux ZIP testés, modèle 923 et format terrain 16 conservés. Rapports témoins et transmission sous `audits/rapports-02b/`. Qualification des deux éditions sur QGIS 3.44.15, dont Plan Épuré et orthophotographies IGN tournés, historiques multipages et logos. Coordonner avec [GEMAPI-App](https://github.com/jln-codes/gemapi-app/blob/development/ROADMAP.md). Composition commune, bleu GEMAPI-QGIS et SEAH, vert App, couleurs cartographiques métier préservées, logos proportionnés et adaptatifs. Deux photos par défaut, nombre pair personnalisé ou toutes les admissibles. Section masquée et carte agrandie sans photo, centrage de l’image seule ou du reliquat impair, quatre en grille si possible, rangées et pagination mesurées sans plafond fixe par page, légendes et visites propriétaires conservées. Registre des désordres avec commune dans le bloc territorial/patrimonial et date/urgence de la dernière observation directe selon l’ordre canonique. Pour chaque registre, carte facultative de la sélection globale ou de chaque groupe terminal, sans répétition sur la suite. Cartes synthétiques de 78 à 80 mm, aucune réduction liée au logo, adapter les tableaux et reprises. Orientation automatique des cartes détaillées et synthétiques sur l’enveloppe convexe des géométries cibles projetées (0–170° par 10°, affinement ±10° par 1°, gain linéaire ≥10 % sinon nord en haut, rotation minimale à efficacité égale). Marges et proportions réelles, un seul rendu final, échelle graphique, nord vrai, carte de contexte indépendante du calcul. Qualifier le moteur GEMAPI-App à partir des mêmes témoins de Montagny. |
| GEMAPI-CARTOGRAPHIE-02C — Application GEMAPI-App | Autorisé, suivi dans GEMAPI-App | Référence initiale 0.1.0 commune transmise. Le correctif 0.1.1 et les corrections de légende font l'objet d'une intégration et d'une validation distinctes côté App ; ne pas présumer leur déploiement. Qualification App indépendante. |

- **Réserve ouverte — intégrité SQLite.** Maintenir les protections d’intégrité et la [réserve SQLite 3.53.4](docs/GEMAPI-SQLITE-INTEGRITE-01.md) tant qu’elle n’est pas levée.
- **Réserve ouverte — QField Linux.** Vérifier les avertissements OGR observés pendant la qualification terrain 01B. La recette humaine de la version 0.9.61 est validée.
- **Réserve ouverte — fermeture QGIS.** Incident observé lors de la fermeture des processus de capture de carte après enregistrement des captures (preuve locale `audits/publication-01/BILAN.md`). La cause et la portée restent à déterminer. Le téléchargement de la police Open Sans a également échoué pendant la réinstallation de qualification (rapports `QUALIFICATION.md`).
- **Réserve ouverte — chemins Windows très longs.** Dépassement lors de la création du journal terrain avant transaction, retour avec nom court qualifié. Voir le rapport Windows 01B.
- **Réserve ouverte — test historique des groupes.** test_groupes_et_couleurs_par_geometrie comporte des attentes contradictoires pour Milieux naturels dans GEMAPI. Réserve indépendante du correctif UNC.
- **Réserve ouverte — qualification technique des autres environnements.** Les rapports de qualification retracent les essais Linux automatisés et graphiques. Le correctif UNC est qualifié sur le périmètre Windows 01B. Les autres parcours Windows, Android sur appareil et audio matériel restent à qualifier selon les environnements utilisés. La validation humaine globale de la release est acquise.

Lors des évolutions autorisées, transmettre les ressources figées du modèle aux constructeurs SQLite et PostgreSQL et vérifier leur convergence sans migration professionnelle implicite.


## 7. Rappels de clôture utiles

Les rappels suivants sont conservés temporairement pour le suivi des réserves et de la convergence. Les autres clôtures antérieures restent disponibles dans Git ; ne pas les rouvrir sans besoin identifié.

| Sujet | Statut | Travail restant / critères de clôture |
|---|---|---|
| GEMAPI-PUBLICATION-02 — Publication consolidée | Clôturé le 23 décembre 2026 | Recette humaine consolidée validée. Releases [GEMAPI-QGIS 0.9.65](https://github.com/jln-codes/gemapi-qgis/releases/tag/gemapi-924-0.9.65) et [SEAH-Suivi 0.9.65](https://github.com/jln-codes/gemapi-qgis/releases/tag/seah-suivi-924-0.9.65), tags et main sur `35532086a708cf1f6706b40a9971ffcc7efce7c1`, [CI réussie](https://github.com/jln-codes/gemapi-qgis/actions/runs/51233467415). Quatorze actifs publics vérifiés, modèle 924 et format 16. |
| GEMAPI-CARTOGRAPHIE-02A — Charte cartographique commune | Clôturé le 24 décembre 2026 | Conception 0.1.0 validée par l’utilisateur, référence commune figée au commit `53da6248be8bb9e63137e74020d8a28b7a167150`, tag interne `v0.1.0`. La qualification technique des adaptateurs reste distincte. |
| GEMAPI-QFIELD-RASTERS-01 — Rasters complémentaires hors ligne | Clôturé le 23 décembre 2026 | Sélection facultative des GeoTIFF autonomes et mosaïques VRT déclaratives, union des périmètres et tampon 0–100 m (25 m par défaut). Copie des tuiles entières nécessaires, mutualisation, conservation de la grille, des fenêtres, du rendu et du NoData. Diagnostic de couverture géométrique et du poids avant export, lacunes signalées. Les emprises NULL sont exclues et signalées. Les rasters sont au-dessus d’OpenStreetMap et sous les couches métier. Les contours de contexte laissent les rasters et les lacunes NoData visibles. Aucun retour raster en base, aucun téléchargement. Modèle 924 et format 16 conservés. Configurations complexes, sources distantes et dépendances annexes indispensables hors périmètre. Cycles fictifs complets et sélectifs, portabilité, retour, rejeu, rendu QGIS 3.44.15 et QField Linux 4.4.0 qualifiés. Preuves sous `audits/qfield-rasters-01/`. Recette humaine consolidée validée, livraison 0.9.65. Qualification Android distinctement ouverte. |
| GEMAPI-WINDOWS-01C — Réintégration multiplateforme | Clôturé le 23 décembre 2026 | Correctif UNC du commit 47eba60 réintégré par 5dc2b99, qualification Linux et recette humaine consolidée validées, livraison 0.9.65. Réserves Windows distinctes maintenues. |
