# GEMAPI-NOM-TERRITOIRES-01 — Distribution Montagny

## Livraison

La distribution `dist/` a été reconstruite depuis le schéma 902 et les sources fictives de Montagny. Les colonnes facultatives `nom TEXT` de `contour_administratif` et `bassin_hydrographique` y sont présentes et valent `NULL`. Le projet QGIS expose `nom` dans le formulaire et la table attributaire de chaque couche. La section de légende du QGZ retouché a été reportée dans le gabarit source ; les chemins absolus créés lors de l'enregistrement par QGIS n'ont pas été repris. Le ZIP installable contient la même démonstration reconstruite.

Les libellés de légende restent génériques. Le champ `nom` ne pilote pas encore ces libellés. Aucune migration d'une base existante n'a été ajoutée.

## Contrôles Linux

Environnement : QGIS 3.44.15-Solothurn, SQLite 3.45.1, SpatiaLite 5.1.0.

- Reconstruction de `dist/` et contrôle de contenu public : réussis.
- Catalogue installé : 852 objets, signature conforme ; les 48 tables sont comparées à Montagny SQLite 901 sur leurs colonnes communes. Les deux colonnes nouvelles sont facultatives et à `NULL`.
- Vérification de distribution : intégrité SQLite, clés étrangères, index spatiaux, 66 couches SpatiaLite et cinq JPEG conformes. Une écriture de `nom` sans contexte GEMAPI est refusée ; une écriture dans une transaction autorisée persiste après réouverture.
- Après déplacement du dossier complet, ouverture du QGZ avec un profil PyQGIS neuf : 67 couches valides et les deux champs visibles dans les formulaires et tables attributaires.
- Rapports PDF : quatre exports réussis ; cinq photographies disponibles et vingt références volontairement indisponibles vérifiées.

La recette graphique automatisée de QGIS Desktop n'a pas abouti sur ce poste : le processus QGIS s'est arrêté sur un signal 11 au lancement sous Xvfb et avec le pilote Qt hors écran. La validation interactive de l'affichage et de la saisie dans QGIS Desktop reste à effectuer par l'utilisateur.
