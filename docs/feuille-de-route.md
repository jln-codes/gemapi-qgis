# Feuille de route GEMAPI-QGIS

Chaque jalon livre une extension installable et utilisable. Un seul chantier fonctionnel est engagé à la fois. La qualification multiplateforme fait partie de la livraison et distingue les tests automatisés, les parcours graphiques automatisés et la recette interactive humaine. QGIS constitue la cible commune à Linux et Windows. La construction canonique se fait sous Linux. Les outils complémentaires viennent après la consolidation du cœur métier.

## 1. Finalisation Desktop

La recette Desktop 0.9.11 a établi le transfert confirmé. Le modèle 905 harmonise les désignations et la localisation relative. L’[audit PARCOURS-01](GEMAPI-PARCOURS-01.md) conduit aux trois lots suivants. [RECETTE-01](GEMAPI-RECETTE-01.md) · [Modèle 905](GEMAPI-MODELE-905.md).

### PARCOURS-02A — Formulaires et navigation

La version 0.9.13 rationalise les synthèses consultatives, les relations directes, les onglets et les points d’entrée opérationnels. Les listes natives permettent la consultation sérielle des enfants ; le contexte hiérarchique reste informatif. [Livraison et qualification](GEMAPI-PARCOURS-02A.md).

### PARCOURS-02B — Éditeurs patrimoniaux concurrents

La version 0.9.14, modèle 906, corrige les fiches de prestations et unifie l’identification des sections AH. La création depuis le parent utilise le formulaire natif, avec choix de la dimension géométrique. Les écritures natives sont qualifiées ; le retrait intégral de LinkedDialog et LinearDialog reste différé, car une fiche native antérieure à une modification concurrente ne garantit pas le même contrôle de révision. Les éditeurs de modification, le transfert atomique et l’éditeur tracé–tronçons sont conservés. [Résultats et réserve précise](GEMAPI-PARCOURS-02B.md). Attendre la validation utilisateur de 0.9.14 avant le lot suivant.

### PARCOURS-02C — Finalisation Desktop

La version 0.9.15 conserve le modèle 906. Les interfaces LinkedDialog et LinearDialog sont retirées au profit des capacités natives qualifiées dans PARCOURS-02B ; le transfert atomique et l’éditeur tracé–tronçons restent spécialisés. Surveillance couvre les suppressions explicites et les métadonnées photographiques ; les couches opérationnelles Desktop deviennent consultatives après qualification des services. Le menu distingue Prestations et Surveillance.

Chaque utilisateur possède sa base SQLite ; la combinaison ultérieure nécessitera un traitement explicite des conflits. Les garanties locales sont conservées. Les essais réalisés avec quatre connexions ne reproduisent pas le blocage historique ; ils ne prouvent pas sa correction. Le poste de travail est Windows ; les essais Ubuntu utilisent un conteneur Docker et un affichage virtuel, sans recette humaine Linux. [Résultats et réserves](GEMAPI-PARCOURS-02C.md).

### PARCOURS-02D — Correctifs ergonomiques Desktop

La version 0.9.16 compacte le panneau, simplifie la gestion des fiches de surveillance et partage la recherche cartographique métrique des prestations avec la saisie des désordres et observations. Les commandes de validation restent séparées du contenu défilant. [Qualification Linux et captures](GEMAPI-PARCOURS-02D.md).

La trajectoire Desktop s’appuie sur les synthèses administratives, la hiérarchie du modèle 904, les fiches contextuelles, les rapports structurants et la surveillance intégrée. [FORMULAIRES-02](GEMAPI-FORMULAIRES-02.md) · [PATRIMOINE-GLOBAL-01](GEMAPI-PATRIMOINE-GLOBAL-01.md) · [FORMULAIRES-03](GEMAPI-FORMULAIRES-03.md) · [RAPPORTS-01A](GEMAPI-RAPPORTS-01A.md) · [SURVEILLANCE-01](GEMAPI-SURVEILLANCE-01.md).

## 2. MEDIAS-01B

La version 0.9.18 impose un chemin unique par acquisition et matérialise les photos de Montagny à partir des cinq originaux embarqués. La convention relative prépare les échanges terrain. Les essais Android font partie de la qualification de ces échanges. [MEDIAS-01B](GEMAPI-MEDIAS-01B.md) · [Unification initiale MEDIAS-01](GEMAPI-MEDIAS-01.md).

## 3. QFIELD-02B

GEMAPI Terrain 0.1.0 prépare le projet complet de prestations et réintègre les changements et photographies dans la base 908 de départ. Le bilan protège contre les écritures concurrentes incompatibles. Le paquet Montagny permet la recette sur téléphone. [Cycle et qualification](GEMAPI-QFIELD-02B.md).

### IDENTITE-01 — Identités métier et traçabilité

Le modèle 909 et gemapi-qgis 0.9.19 utilisent le référentiel techniciens pour la traçabilité Desktop. GEMAPI Terrain 0.1.1 fixe l’auteur de la collecte au départ et consigne séparément le technicien qui réintègre. La conversion 908 s’exécute vers un dossier neuf et produit un relevé privé. La recette Android de ce cycle reste distincte de la qualification QField Linux. [Livraison IDENTITE-01](GEMAPI-IDENTITE-01.md)

### QFIELD-02B2 — Parcours bureau-terrain

GEMAPI Terrain 0.1.2 prépare les missions dans le projet Desktop et associe automatiquement les retours QField à leur bordereau. La copie permanente de Montagny conserve les écritures enregistrées. Les captures patrimoniales, la suppression explicite et les retours par ZIP sont détaillés avec les limites du modèle 909. [Livraison et qualification](GEMAPI-QFIELD-02B2.md)

### QFIELD-02B3 — Derniers correctifs ergonomiques

GEMAPI Terrain 0.1.3 et gemapi-qgis 0.9.20 conservent le modèle 909 et le format de mission de Terrain 0.1.2. Montagny permet de reprendre une copie permanente ou d’en préparer une nouvelle en sauvegardant l’ancienne et ses missions. Les dates et le responsable sont proposés à la création. La validation des photographies terrain relève du bureau. Les fiches individuelles agrandissent l’image et indiquent le module correspondant à leur parent. [Livraison et qualification](GEMAPI-QFIELD-02B3.md)

## 4. QFIELD-03

Étendre le cycle bureau-terrain à la surveillance et à l’édition du patrimoine utile sur le terrain, notamment les AH, leurs composants, les sites terrestres et le patrimoine secondaire. Les contours territoriaux, les communes et les cours d’eau restent consultatifs. L’édition des digues reste à arbitrer.

## 5. QFIELD-02A

Préparer des dossiers terrain par export sélectif du patrimoine et des photographies nécessaires à la mission.

## 6. RAPPORTS-01B

Reprendre en priorité les fiches de désordres de gemapi-app après la finalisation du cœur QGIS/QField.

## 7. IMPORT-01

Faciliter l’import de données vectorielles territoriales et patrimoniales structurantes au moyen d’une extension complémentaire.

## 8. LiDAR et outils environnementaux

Développer en fin de parcours l’outillage LiDAR HD et les autres compléments retenus. Les extensions complémentaires pourront partager une barre d’outils GEMAPI.
