# Feuille de route GEMAPI-QGIS

Ordre retenu : RAPPORTS-01A → SURVEILLANCE-01 → RAPPORTS-01B → QFIELD-02 → QFIELD-03 → IMPORT-01.

## GEMAPI-RAPPORTS-01A — Recette Windows 0.9.9

Rationaliser les rapports de prestations : deux types, périmètres structurants et tronçons virtuels en présélection et regroupement. Conserver les véritables rattachements et les mesures historiques. [Livraison et qualification](GEMAPI-RAPPORTS-01A.md).

## GEMAPI-FORMULAIRES-03 — Recette Desktop 0.9.8, modèle 904

Enrichissement intelligent des fiches patrimoniales : synthèses proportionnées des digues et composantes AH, contexte hiérarchique des objets secondaires, historique des désordres, galerie photographique des observations et fiche de consultation des prestations. Les tableaux de bord SE et AH et l’édition native restent les références. [Livraison, mesures et limites](GEMAPI-FORMULAIRES-03.md).

Acquis : [FORMULAIRES-02](GEMAPI-FORMULAIRES-02.md) a supprimé les imbrications en cascade et introduit les synthèses administratives ; [PATRIMOINE-GLOBAL-01](GEMAPI-PATRIMOINE-GLOBAL-01.md) fournit la filiation indexée et les surfaces du modèle 904. La politique de sécurité des formulaires est documentée dans [FORMULAIRES-01B](GEMAPI-FORMULAIRES-01B.md). Main conserve sa version stable ; la recette 0.9.8 reste sur development.

## GEMAPI-SURVEILLANCE-01 — Recette Windows 0.9.10

Le module intégré propose signalement et modification d’un désordre, observations successives, visites directes, correction des observations et import de plusieurs photographies. Il réutilise la capture des Prestations, la filiation 904, les historiques et les galeries. Les écritures combinées disposent d’une transaction SQL et d’une compensation spécifique des fichiers. [Livraison, qualification et limites](GEMAPI-SURVEILLANCE-01.md). La recette humaine et la construction canonique Linux restent à effectuer.

- Signaler un désordre.
- Ajouter une observation à un désordre existant.
- Observer directement un patrimoine.
- Associer plusieurs photographies.

Les formulaires natifs QGIS restent l’interface principale de saisie des autres objets patrimoniaux. Ce module spécialisé n’est pas développé dans FORMULAIRES-03.

## GEMAPI-RAPPORTS-01B — Après SURVEILLANCE-01

Porter prioritairement les fiches de désordres de gemapi-app, jugées plus abouties par l’utilisateur, en examinant [desordre_pdf.py](https://github.com/jln-codes/gemapi-app/blob/development/webapp/backend/gemapi_webapp/desordre_pdf.py). Examiner également sirs-suite lorsque pertinent. Adapter les acquis à SQLite, SpatiaLite et QGIS ; reprendre la présélection patrimoniale de RAPPORTS-01A comme référence commune. Le registre historique des visites est un composant à examiner, sans présumer sa conservation comme produit. Aucun nouveau rapport de surveillance n’est livré dans RAPPORTS-01A.

## GEMAPI-QFIELD-02

Préparer les projets terrain et réintégrer les collectes depuis l’extension Desktop. Prévoir contrôles de lot, prévisualisation et gestion explicite des collisions et conflits, en conservant UUID, référentiels et transactions.

## GEMAPI-QFIELD-03

Étendre la collecte mobile aux familles pertinentes et à la surveillance. Reprendre les principes ergonomiques validés sur Android : sélection progressive du patrimoine, contexte lisible, suivi daté et médias à la demande. Les interfaces Desktop et mobiles peuvent employer des technologies différentes ; ne pas transposer artificiellement les tableaux de bord Qt vers QField.

## GEMAPI-IMPORT-01 — Ancien INIT-07, reporté en fin de développement

Faciliter l’initialisation d’une base par import massif de données vectorielles. Limiter principalement le périmètre initial aux contours administratifs, bassins versants, communes, cours d’eau, systèmes d’endiguement, digues, AH, sections, ouvrages et stockages AH, et sites terrestres.

Ne pas imposer l’import générique de toutes les familles secondaires, désordres, observations et prestations historiques. L’opportunité d’une extension QGIS séparée, hébergée dans ce dépôt, reste à examiner. Les outils externes de migration satisfont déjà les besoins personnels de reprise : cet assistant n’est pas prioritaire.

SURVEILLANCE-01 est livré en recette Windows. RAPPORTS-01B, QFIELD-02, QFIELD-03 et IMPORT-01 nécessitent leurs propres instructions et qualifications. Aucun de ces lots suivants n’est commencé.
