# INIT-03 · Édition du mobilier, des cheminements et de la végétation

La version 0.8.13 ajoute une fiche commune aux trois familles. Les trois catalogues et les neuf couches géographiques conservent leurs sources et leur lecture seule. L’extension enregistre par UUID sur la table physique. Le QGZ de la version 0.8.12 bénéficie des actions dès que le ZIP est installé. Pour un ancien couple QGZ/SQLite qui filtre les objets par site, appliquer d’abord la [mise à niveau INIT-02](../../../../model/README.md).

## Utiliser la fiche

Dans **Extensions → GEMAPI-App → Créer un objet lié…**, choisir la famille, son type et son parent, puis dessiner la géométrie. Un premier objet peut être saisi dès qu’un parent existe dans la base. Pour ouvrir une fiche existante, utiliser l’action **Ouvrir la fiche de l’objet lié…** dans l’identification QGIS. Depuis un catalogue, sélectionner une ligne puis choisir **Ouvrir l’objet lié sélectionné…** dans le menu de l’extension. La fiche présente l’UUID, la révision, l’auteur et la date de modification. Une base ouverte en lecture seule permet la consultation.

La capture reprend l’accrochage, la transformation du canevas vers la base et l’annulation par Échap des prestations. **Ajouter une partie** complète la géométrie existante. **Redessiner** remplace toutes ses parties dans le brouillon. Une modification attributaire ou un changement de parent conserve le BLOB géométrique en base. Les mises à jour et suppressions vérifient la révision dans une transaction d’écriture. La suppression demande confirmation et les clés étrangères protègent les objets référencés.

| Fiche | Création | Modification |
|---|---|---|
| Mobilier | [Dessin multipoint](mobilier-creation.png) | [Changement de parent](mobilier-edition.png) |
| Cheminements | [Dessin multiligne](cheminements-creation.png) | [Passage de l’ouvrage au stockage AH](cheminements-edition.png) |
| Végétation | [Dessin multipolygone](vegetation-creation.png) | [Passage de la section AH au site terrestre](vegetation-edition.png) |

## Qualification sous Linux

QGIS Desktop 3.44.15, SQLite 3.45.1 et SpatiaLite 5.1.0. Le scénario installe le ZIP dans un profil neuf. Il ouvre un dossier Montagny temporaire puis un projet sur modèle vierge. Les contrôles de persistance relisent les lignes sur une connexion SQLite distincte de celle du formulaire.

| Parcours exécuté | Contrôle |
|---|---|
| Création dans chaque famille | Saisie des champs et des dates, validation, deux parties dessinées sur le canevas, UUID créé, révision 1 et auteur local relus. Présence dans le catalogue et la vue de la dimension choisie. |
| Modification depuis la carte | Changement de désignation et de parent. Les cinq parents sont exercés. Même UUID, révision 2, horodatage postérieur, ancienne clé étrangère libérée et nouvelle clé renseignée. Les octets WKB des géométries multiples restent identiques. |
| Redessin depuis la sélection du catalogue | Le multipoint devient une ligne, la multiligne devient un polygone et le multipolygone devient un point. La révision passe à 3. Chaque objet quitte l’ancienne vue et apparaît dans la nouvelle. |
| Validité géométrique | La capture d’un polygone auto-intersecté est refusée. Une tentative SQL d’enregistrement d’un polygone invalide est également rejetée. La géométrie et la révision persistées sont protégées. |
| Prestations et rapports | Le sélecteur d’une fiche de prestation déjà ouverte retrouve la création, la nouvelle désignation et la suppression. Pour chaque famille, une prestation reliée à l’objet ressort de la requête du rapport avec le libellé actualisé et le nouveau parent. Les tests de rapport génèrent aussi les PDF détaillé et synthétique. |
| Suppression et concurrence | Tant qu’une prestation référence l’objet, la suppression échoue, l’objet conserve sa révision et la fiche reste ouverte. Une édition concurrente rend la fiche périmée. Après retrait de la relation dans la copie et réouverture de la fiche, la suppression réussit. Les vues, le catalogue et le sélecteur sont actualisés. |
| Projet vierge | Le formulaire de création s’ouvre sur une famille vide. Sans parent, l’enregistrement est refusé. Après création du premier site, les premiers mobilier, cheminement et objet de végétation sont enregistrés avec des géométries simples et relus depuis une autre connexion. |

Le projet de recette contient les 20 objets de référence et trois exemples supplémentaires dont la désignation commence par « Recette ». Les 220 JPEG sont ceux de la démonstration. La recette vérifie les clés étrangères, l’intégrité SQLite et la libération du contexte d’écriture. Le scénario suivant reproduit le projet de recette et les six captures à partir d’une livraison reconstruite, depuis la racine des sources dans une session graphique Linux.

```sh
/usr/bin/python3 plugin/tools/build_plugin.py --distribution audits/init03-livraison
/usr/bin/python3 plugin/tests/test_linked_desktop.py audits/init03-livraison audits/init03-recette
```

Ouvrir `Montagny/prestations_demo.qgz` après extraction de `Projet-recette-INIT-03.zip`. Les fichiers ZIP installables restent disponibles dans le dossier du projet et dans [la distribution](../../../../dist/gemapi-app-0.8.13.zip).

**Non-régression.** La recette a aussi exercé les deux limites territoriales, les 20 objets de référence, les sections AH et digues, les prestations, le cycle de capture, les identifications cartographiques, l’assistant, les rapports et les six tests du panneau existant. Les suites qui initialisent et arrêtent QGIS ont été rejouées dans des processus distincts. La sortie de Desktop a été testée par sa commande native.

**Lecture seule au chargement.** Sur la copie de recette rendue physiquement non inscriptible avant lecture du QGZ, les catalogues permettent de consulter les trois fiches. QGIS 3.44.15 signale toutefois cinq vues géographiques vides comme invalides. Le phénomène se reproduit sur une copie de la base de référence protégée avant sa première ouverture. Sur le projet de recette normalement inscriptible, les 36 couches sont valides et les couches cartographiques restent protégées par leur propriété de lecture seule.

La qualification fonctionnelle porte sur Linux et EPSG:2154. Le comportement observé sur projet QGIS générique vierge est inscrit dans la [future recette du panneau d’accueil](../../../architecture-projets.md).
