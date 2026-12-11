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
