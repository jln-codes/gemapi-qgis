# Recette interactive sous Linux

QField Desktop 4.4.0 « Euphrates » a ouvert le projet préparé avec QGIS Desktop 3.44.15. Le journal de QField indique que son moteur QGIS est la version 4.4.0 « Auckland ». L’AppImage Linux x86-64 officielle avait le SHA-256 `049cea2ec70d3cb87857a582b0e6e073bafcf72b2abdf4dd31e9289e48b79920`. Les clics, frappes et captures ont été réalisés sur un écran virtuel Xvfb 1024 × 768 dans un profil de test. Un filtre seccomp a refusé la création de sockets IPv4 et IPv6 pour QField et ses processus enfants. [Distribution officielle](https://github.com/opengisch/QField/releases/tag/v4.4.0)

## Ouverture directe de Montagny

Le laboratoire A/B ouvre la base de travail et affiche les objets de la carte. La couche physique générique `prestations` apparaît dans le sélecteur de numérisation avec une icône de table. En activant cette couche, en pressant le bouton d’ajout de sommets puis en déplaçant le curseur, nous avons obtenu un tracé provisoire. Le parcours essayé n’a pas abouti à une fiche enregistrée. Après l’essai, une connexion SQLite distincte a retrouvé les 100 prestations initiales. [Capture du mode de numérisation du laboratoire](laboratoire-direct.png)

## Créations par saisie sur la carte

Les trois créations ci-dessous ont été effectuées dans les formulaires de QField sur une copie de travail. Après chaque validation, un nouveau processus SQLite a relu la ligne de collecte. Le journal de QField présente trois événements `onCommittedFeaturesAdded`. Le fournisseur OGR a relu chaque géométrie avec sa dimension et ses sommets. Le fond de carte de cette recette était à une échelle territoriale, d’où les dimensions des tracés fictifs.

| Couche | Objet choisi | Géométrie conservée dans la collecte |
| --- | --- | --- |
| Saisie · Point | Digue de la vallée de l’Yzeron | MultiPoint, 1 point |
| Saisie · Ligne | Béal de Mons | MultiLineString, 1 partie et 3 sommets, 2 152,47 m |
| Saisie · Surface | Bassin des Vernières | MultiPolygon, 1 partie et 4 coordonnées avec fermeture, 264 680,76 m² |

Pour la ligne et la surface, des clics sur la carte de QField Desktop ont posé les sommets. La coche verte de numérisation a ouvert le formulaire. Le point, la ligne et la surface ont reçu le type « Curage », le prestataire « Atelier des Eaux » et un technicien de la démo. Le statut « En cours » et les dates du jour figuraient à l’ouverture du formulaire. Ces sélections ont été faites indépendamment sur les trois couches. [Légende](legende.png) · [Formulaire surfacique](formulaire-surface.png)

## Réouverture et modification du point

Après fermeture de l’application, le ZIP contenant les sources SpatiaLite en lecture seule a été extrait dans un nouveau dossier et le GeoPackage vierge y a été remplacé par celui des trois fiches. QField a ouvert ce projet hors connexion. Un clic sur la carte a identifié ensemble le point collecté, un cheminement, un cours d’eau, un site terrestre et les communes. La fiche du point a été rouverte, puis modifiée avec l’icône crayon.

En passant de « Digue » à « Cheminement », QField a vidé le sélecteur d’objet. Une tentative de validation a signalé un défaut de contrainte. Une lecture SQLite indépendante confirmait encore la famille « Digue » et son UUID de parent. Après sélection d’« Accès de fauche — Prairie de gestion extensive », la coche est devenue verte. Le changement de rattachement, l’intitulé corrigé, la description et l’unité ont été relus après sauvegarde. Dans l’onglet Détails du cheminement, la quantité, l’unité et la description étaient visibles. Le positionnement était masqué. [Refus de validation](refus-parent.png) · [Formulaire corrigé](changement-parent.png)

Les changements de famille ont ensuite été effectués sur le même point de test. L’identifiant de collecte `df9dcb5e-b731-434c-be26-f07eb8db7730` est resté stable. La lecture de contrôle a joint le sélecteur à `catalogue` sur la famille **et** l’UUID du parent dans une connexion distincte à chaque étape.

| Famille | Parent relu après validation |
| --- | --- |
| Cheminement | Accès de fauche — Prairie de gestion extensive |
| Ouvrage AH | Remblai aval de la Chalandraise — Prairie d’expansion de la Chalandraise |
| Section AH | Prairie d’expansion de la Chalandraise — section 9f4b02cf |
| Site terrestre | Bois de la Grande Rosière |
| Ouvrage particulier | Panneau d’accueil du parc — Parc arboré de suivi urbain |
| Ouvrage hydraulique | Vanne de régulation — Digue des Prés |
| Partie physique | Berge du Merdanson occidental — Digue du Merdanson occidental |
| Structure constitutive | Enrochement du remblai — Remblai1 RC Pré des Saules |
| Végétation | Boisement — Digue des Prés — section aval |
| Équipement de mesure | Échelle de suivi — Digue des Prés |

En comptant les trois créations et les rééditions, les treize familles ont donc donné un rattachement persistant dans le GeoPackage à travers le formulaire QField. La base de ce deuxième paquet a conservé le SHA-256 `f6cc60b5ae54ecec5eff36d7848ff89b4e3a273e1e45c91c1df2854045fd7802` pendant la consultation et après les sauvegardes. Une première version du projet avait laissé le fournisseur SpatiaLite écrire des métadonnées à l’ouverture. Les sources en lecture seule du paquet de distribution corrigent ce comportement.

Les essais interactifs ont porté sur une seule partie par géométrie. La capacité à dessiner plusieurs parties disjointes au doigt, la précision GNSS et le déclenchement de l’appareil photo restent à vérifier sur Android.
