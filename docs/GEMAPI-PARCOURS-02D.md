# GEMAPI-PARCOURS-02D

La version 0.9.16 compacte le panneau principal et permet de choisir le patrimoine de rattachement sur la carte depuis un signalement ou une observation. L’écran de gestion porte sur les fiches existantes. Le modèle SQLite 906 et les données de Montagny sont conservés.

## Sélection cartographique

Le clic temporaire utilise le même outil QGIS et la même conversion vers le SCR de stockage que dans Prestations. La recherche interroge les index spatiaux par dimension puis applique la distance à la géométrie propre de chaque objet. Le rayon commence à 500 m et peut être ajusté. Les candidats sont triés par distance et affichent leur famille, leur désignation et leur distance. Une confirmation reporte un seul couple famille–UUID dans les sélecteurs existants. Un signalement propose douze familles patrimoniales. Une observation propose aussi les désordres.

Échap rend la main à l’outil précédent. Un changement explicite d’outil conserve l’outil nouvellement choisi. Annuler la liste conserve l’intégralité de la saisie. Le clic de rattachement ne numérise pas la géométrie du désordre. Prestations conserve son rayon, ses filtres, son fonctionnement après le clic et ses choix hydrographiques.

## Informations enregistrées

Le bandeau, les fiches enrichies, les synthèses, les historiques et les galeries se mettent à jour au changement d’entité ou d’onglet et après les écritures concernées. Les fiches masquées sont relues à leur réouverture. Les écritures spécialisées et le COMMIT natif utilisent un point de notification commun. Les actualisations de synthèse sont regroupées par une minuterie ponctuelle Qt, sans interrogation périodique ni remplacement des attributs d’un brouillon. Les miniatures et historiques restent chargés à la demande.

La gestion des prestations conserve la commande textuelle « Actualiser les données » pour relire les changements effectués en dehors du parcours courant et résoudre une liste devenue obsolète. La commande relance la lecture des options de filtrage et des résultats. Les icônes de rechargement Qt ont été retirées des fiches. Le bouton de localisation du transfert recentrait seulement la carte sur l’objet déjà ouvert. Les choix de destination sont désormais au-dessus de la zone défilante de consultation.

## Qualification

La référence est le ZIP original 0.9.15 du commit `2a3dbd6`, archivé localement avec l’empreinte SHA-256 `ea83993cbaf87f388c68cd2584d3c57da577b926806b855c4adb4acf7cf1acd3`.

Construction canonique sur Ubuntu 24.04.5 LTS depuis le clone propre du commit source `be321ea`. Le catalogue SQLite porte toujours la version 906. La comparaison binaire du paquet Montagny embarqué retrouve exactement le même SQLite, le même QGZ et les cinq JPEG de la 0.9.15. [ZIP installable](../dist/gemapi-qgis-0.9.16.zip).

Les parcours graphiques utilisent QGIS Desktop 3.44.15 natif, des profils vierges, la politique Python habituelle et quatre connexions par pool, le réglage par défaut. La réserve historique du pool documentée par PARCOURS-02C demeure. [Rapport PARCOURS-02C](GEMAPI-PARCOURS-02C.md).

À espace, police et échelle Qt identiques, le panneau passe de **279 × 406** à **228 × 406 pixels**, soit **51 pixels de largeur gagnés**. [Panneau 0.9.15](recette-parcours-02d/panneau-0915.png) · [Panneau 0.9.16](recette-parcours-02d/panneau-0916.png).

Les tests ciblés vérifient un point, une ligne, un polygone et une géométrie multipartie dans le même index de recherche. Le résultat indexé est comparé à la distance calculée directement sur une copie de la base. Les 18 tests de transfert et de Surveillance ainsi que les six tests PDF détaillés passent. Le parcours du dialogue Rapports lance également son processus PDF. Le contrôle de distribution retrouve 31 colonnes géométriques, 26 index spatiaux, 65 couches locales et cinq JPEG. L’intégrité SQLite et les clés étrangères sont contrôlées à la relecture.

Les six candidats de Prestations obtenus au même clic sont identiques dans les deux ZIP. Dans Surveillance, la recette graphique contrôle l’annulation par Échap, l’annulation de la liste, le changement d’outil et la fermeture du formulaire pendant la sélection. Elle enregistre une observation rattachée à un désordre, relit la ligne depuis une connexion indépendante et la retrouve dans l’historique. Le transfert confirmé actualise le libellé de la fiche. Une actualisation lancée pendant une édition native conserve le brouillon, puis l’annulation rétablit l’état enregistré.

| Hauteur disponible | Signalement, observation et onglets de saisie | Gestion des fiches | Correction photo |
| --- | ---: | ---: | ---: |
| 600 px | 552 px | 552 px | 470 px |
| 740 px | 690 px | 670 px | 470 px |
| 900 px | 690 px | 670 px | 470 px |

Les commandes de validation restent visibles. Le parcours de gestion vérifie les corrections, l’ajout d’une observation à un désordre existant, les métadonnées et le retrait des références photographiques, ainsi que le refus d’une suppression avec descendants. L’installation en profil vierge vérifie l’ouverture de Montagny, la création d’un projet vide et le nettoyage de la démonstration temporaire. [Résultats de qualification](recette-parcours-02d/qualification.json).

La qualification est automatisée sous Linux avec Python 3.12.3, Qt 5.15.13, SQLite 3.45.1 et SpatiaLite 5.1.0. La recette interactive humaine de 0.9.16 et les essais Windows restent à réaliser.

[Choix cartographique d’un parent](recette-parcours-02d/candidats-signalement.png) · [Gestion des fiches de surveillance](recette-parcours-02d/gestion-surveillance.png) · [Transfert à l’ouverture](recette-parcours-02d/transfert-initial.png) · [Correction des métadonnées photographiques](recette-parcours-02d/metadonnees-photo.png).
