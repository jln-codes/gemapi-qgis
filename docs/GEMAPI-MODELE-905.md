# GEMAPI-MODELE-905

L’extension 0.9.12 utilise le modèle SQLite 905. Chaque objet de l’inventaire possède une désignation et chaque descendant rejoint une des quatre familles racines par ses seuls liens patrimoniaux. Le gestionnaire peut créer un enfant depuis son parent ou transférer un objet depuis sa fiche. Le dialogue de transfert présente les caractéristiques en lecture seule et les deux rattachements avant confirmation.

## Contrat et reprise de Montagny

Le [tableau des champs, des identifiants et des correspondances](GEMAPI-MODELE-905-POSTGRESQL.md) documente la matrice complète, les anciennes valeurs supprimées et les choix propres à Montagny. Le [dictionnaire](../model/dictionnaire.md) et le [diagramme](../model/schema.mmd) proviennent du catalogue installé.

La comparaison porte sur la base de l’archive 0.9.11 du commit b985fdd. Elle retrouve 548 identités et 429 liens directs. Les six ouvrages particuliers et les deux équipements de mesure possèdent déjà leur parent. Les quatre systèmes ont un libellé et une désignation vide. La reconstruction reprend leur libellé. Les cinq sections AH et les cinq tronçons conservent leur identification calculée, avec une désignation personnelle facultative. Les contours administratif et hydrographique sont des couches territoriales et conservent leur champ facultatif `nom`.

Les anciens côtés et positions des dix parties physiques, trois structures, deux équipements et cent désordres sont tous NULL. La typologie est NULL sur les dix parties physiques. La suppression de leur rive retire trois anciennes références renseignées (une gauche, deux droites) et sept NULL. Dans les 100 prestations, les anciennes positions sont Berge (3), Crête (1) et Indéfini (96). Les anciennes rives sont Gauche (2), Droite (2) et Indéfinie (96). La reprise conserve les deux rives renseignées sur cours d’eau et ramène à Indéfini les deux autres. Les cinq photographies sources et les références absentes du scénario PDF sont conservées.

Le transfert des sept familles secondaires écrit les FK en une instruction après vérification de la révision. La création depuis le parent garde son préremplissage. Le contrôle différé existant des prestations exige un parent à la validation de la transaction et vérifie la rive. Les règles de capture et de calcul des mesures historiques sont reprises. Les vues de prestations restent consultatives. L’extension construit les nouveaux projets et la démonstration depuis les sources 905.

## Qualification

Le contrôle indépendant compare les inventaires et liens 904/905, puis les colonnes communes de chaque famille, y compris les géométries binaires, les mesures et la traçabilité. Il vérifie les quatre racines, les FK de localisation, les valeurs par défaut, les référentiels, l’intégrité SQLite et les clés étrangères. Pour le rejouer, extraire le témoin depuis le ZIP 0.9.11 avec son constructeur et lancer la commande suivante.

```sh
/usr/bin/python3 tests/model/qualifier_modele_905.py audits/904/montagny.sqlite audits/905/montagny.sqlite
```

La qualification Windows doit utiliser le même ZIP dans un profil vierge de QGIS 3.44. Ouvrir la démonstration, créer un enfant depuis une digue, vérifier ses sélecteurs, annuler puis confirmer un transfert, créer une prestation sur cours d’eau, changer de parent et rouvrir la fiche. Terminer par un signalement accompagné de photos, un export PDF et une création de projet vierge. La recette interactive humaine reste à effectuer.
