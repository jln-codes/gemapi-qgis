# GEMAPI-MODELE-905

L’extension 0.9.12 utilise le modèle SQLite 905. Chaque objet de l’inventaire possède une désignation et chaque descendant rejoint une des quatre familles racines par ses seuls liens patrimoniaux. Le gestionnaire peut créer un enfant depuis son parent ou transférer un objet depuis sa fiche. Le dialogue de transfert présente les caractéristiques en lecture seule et les deux rattachements avant confirmation.

## Contrat et reprise de Montagny

Le [tableau des champs, des identifiants et des correspondances](GEMAPI-MODELE-905-POSTGRESQL.md) documente la matrice complète, les anciennes valeurs supprimées et les choix propres à Montagny. Le [dictionnaire](../model/dictionnaire.md) et le [diagramme](../model/schema.mmd) proviennent du catalogue installé.

La comparaison porte sur la base de l’archive 0.9.11 du commit b985fdd. Elle retrouve 548 identités et 429 liens directs. Les six ouvrages particuliers et les deux équipements de mesure possèdent déjà leur parent. Les quatre systèmes ont un libellé et une désignation vide. La reconstruction reprend leur libellé. Les cinq sections AH et les cinq tronçons conservent leur identification calculée, avec une désignation personnelle facultative. Les contours administratif et hydrographique sont des couches territoriales et conservent leur champ facultatif `nom`.

Les anciens côtés et positions des dix parties physiques, trois structures, deux équipements et cent désordres sont tous NULL. La typologie est NULL sur les dix parties physiques. La suppression de leur rive retire trois anciennes références renseignées (une gauche, deux droites) et sept NULL. Dans les 100 prestations, les anciennes positions sont Berge (3), Crête (1) et Indéfini (96). Les anciennes rives sont Gauche (2), Droite (2) et Indéfinie (96). La reprise conserve les deux rives renseignées sur cours d’eau et ramène à Indéfini les deux autres. Les cinq photographies sources et les références absentes du scénario PDF sont conservées.

Le transfert des sept familles secondaires écrit les FK en une instruction après vérification de la révision. La création depuis le parent garde son préremplissage. Le contrôle différé existant des prestations exige un parent à la validation de la transaction et vérifie la rive. Les règles de capture et de calcul des mesures historiques sont reprises. Les vues de prestations restent consultatives. L’extension construit les nouveaux projets et la démonstration depuis les sources 905.

## Utilisation avec une base existante

L’extension 0.9.12 ouvre les bases du modèle 905. Une base personnelle 904 reste utilisable avec la version 0.9.11. Le constructeur crée une nouvelle base ou une nouvelle démonstration. La reprise documentée ici concerne uniquement les sources fictives de Montagny. Les correspondances ambiguës des anciennes nomenclatures et le choix d’une désignation institutionnelle devront être arbitrés sur les données concernées.

## Qualification

Le contrôle indépendant compare les inventaires et liens 904/905, puis les colonnes communes de chaque famille, y compris les géométries binaires, les mesures et la traçabilité. Il vérifie les quatre racines, les FK de localisation, les valeurs par défaut, les référentiels, l’intégrité SQLite et les clés étrangères. Pour le rejouer, extraire le témoin depuis le ZIP 0.9.11 avec son constructeur et lancer la commande suivante.

```sh
/usr/bin/python3 tests/model/qualifier_modele_905.py audits/904/montagny.sqlite audits/905/montagny.sqlite
```

Les contrôles ont été exécutés sous Ubuntu 24.04.5 LTS avec QGIS Desktop 3.44.15, Python 3.12.3, SQLite 3.45.1 et SpatiaLite 5.1.0. Les essais d’écriture utilisent des copies temporaires et une seconde connexion pour relire les données validées.

| Contrôle | Résultat observé |
| --- | --- |
| Catalogue et géométries | Signature du catalogue conforme, intégrité SQLite « ok », aucune violation de FK. Les 31 colonnes géométriques et les 26 index spatiaux sont vérifiés. |
| Filiation et données | Les 548 couples famille–UUID ont la même désignation affichée et les 429 liens correspondent aux FK physiques. Chaque descendant remonte à une des quatre familles racines. Les 100 prestations, 100 désordres, 161 observations et 5 fiches photographiques sont conservés. |
| Référentiels | Les contrôles portent sur les clés et libellés des 4 côtés, 8 positions et 4 rives. Une localisation NULL, une clé inexistante et une rive renseignée sur un autre parent sont refusées. |
| Transfert | Les sept familles secondaires conservent leurs autres attributs, leur géométrie binaire et leurs descendants lors d’un changement de parent. Les essais couvrent un changement de famille, un changement dans la même famille, un conflit de révision et une cible incompatible. |
| Comparaison historique | Les témoins Montagny 901, 902, 903 et 904 passent la comparaison avec la reconstruction 905. Les deux catalogues remaniés sont contrôlés séparément. |
| Installation | Dans un profil de test, activation de l’extension, ouverture et nettoyage de la démonstration temporaire, création d’une base et d’un projet vierges. Les 66 couches et 181 relations du projet sont valides. |

### Parcours graphiques Linux

Les parcours ont été automatisés dans l’exécutable QGIS avec des profils isolés. Le gestionnaire crée un équipement depuis la fiche « Digue des Prés ». Les sélecteurs proposent initialement « Indéfini ». Après un clic sur la carte et un clic sur Enregistrer, la relecture SQL retrouve le point, la digue, « Côté terre » et « Talus ». [Capture de la création d’un équipement](recette-modele-905/equipement-localisation.png).

Dans le module Prestations, la création sur cours d’eau enregistre « Côté terre », « Talus » et « Gauche ». La modification suivante de la désignation est relue depuis la base. Les quatre vues de consultation partagent les mêmes onglets. La navigation entre deux fiches, la visionneuse et le refus d’édition sont vérifiés. Dans la fiche d’une partie physique, l’annulation du transfert conserve le parent initial et la confirmation enregistre le nouveau parent. Une modification native de désignation est ensuite annulée dans QGIS. [Saisie d’une prestation](recette-modele-905/prestation-localisation.png) · [Transfert depuis la fiche](recette-modele-905/transfert-partie-physique.png).

Dans Surveillance, le scénario enregistre un désordre, deux observations successives et quatre photographies, puis consulte l’historique et la galerie. Le dialogue Rapports lance son processus d’export et produit un PDF. La vérification des photographies de la distribution retrouve les cinq JPEG originaux, 85 références de prestation résolues et les vingt références volontairement absentes. [Résultats des parcours](recette-modele-905/qualification.json).

Les contrôles complémentaires de l’hydrographie et des rapports AH ont passé sept tests. Une exécution combinée des deux suites PDF a interrompu le processus QGIS de test. Rejouées chacune dans son propre processus, les deux suites passent les six tests PDF détaillés et les sept tests PDF synthétiques. Ils vérifient notamment les libellés de localisation et « Photographie indisponible ». L’export exhaustif optionnel des cent prestations en une seule passe reste hors de ces résultats. Le contrôle de paquetage a comparé deux constructions et vérifié le démarrage de l’extension installée.

La désignation de « Digue des Prés » a également été modifiée dans son formulaire natif. Une connexion indépendante retrouve l’ancienne valeur avant le COMMIT et la nouvelle après le COMMIT. La géométrie reste identique octet par octet. [Capture de l’édition native](recette-modele-905/digue-edition-native.png).

### Distribution et recette humaine

Le ZIP installable contient le projet, la base et les photographies de Montagny. Il a été construit depuis le commit source `01059b6` dans un clone propre sous Linux. Son SHA-256 est `778d79aedc81d889a4d0dd37f24d99bdc912320775fa29ee32559943ca2fcbfe`. [Télécharger gemapi-qgis 0.9.12](../dist/gemapi-qgis-0.9.12.zip).

Windows était indisponible dans cet environnement. Sa qualification doit utiliser le même ZIP dans un profil vierge de QGIS 3.44. Ouvrir la démonstration, créer un enfant depuis une digue, vérifier ses sélecteurs, annuler puis confirmer un transfert, créer une prestation sur cours d’eau, changer de parent et rouvrir la fiche. Terminer par un signalement accompagné de photos, un export PDF et une création de projet vierge. La recette interactive humaine reste à effectuer.
