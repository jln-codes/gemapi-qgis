# Projet QGIS et édition du patrimoine v0.9.0

Le projet est construit à partir de [l’unique gabarit QGIS](../demo/projet/montagny.qgs.in). Le constructeur l’utilise pour Montagny et pour les bases personnelles. Les ressources embarquées, les chemins relatifs et les réglages de transaction suivent le même parcours que pour INIT-05.

## Lire la carte

Le groupe **Digues** distingue le tracé physique orienté, le repère sur le cours d’eau et les secteurs métriques calculés. Dans **Composants du patrimoine**, chacune des sept familles a trois couches cartographiques (points, lignes et polygones) et un catalogue incluant les objets sans géométrie. Un axe de repérage de partie physique possède sa propre couche linéaire. Les objets autonomes figurent dans les catalogues et, lorsqu’ils ont une géométrie, sur la carte.

Le groupe **Suivi du patrimoine** donne accès aux désordres, visites et photographies. Les nomenclatures sont disponibles dans **Tables et référentiels**. Les clés étrangères des fiches utilisent les relations entre couches du projet. Les trois vues de dimension d’une même famille exposent le même identifiant métier. Le fournisseur dispose en plus d’une clé entière pour les sélections.

## Éditer

- Dans le menu GEMAPI, choisir la création d’un objet lié pour ouvrir une fiche, même si sa famille est vide. Choisir la famille, son type, les attributs et, selon la famille, le support. Les ouvrages particuliers et équipements de mesure peuvent être autonomes.
- Pour modifier ou supprimer un objet, sélectionner l’entité de la carte ou du catalogue puis utiliser la commande d’ouverture de la fiche. Le formulaire vérifie la révision relue au moment de l’écriture. Pour les ouvrages hydrauliques, dont le catalogue 08B prévoit un horodatage de modification monotone, cet horodatage sert de jeton de concurrence. Les suppressions référencées sont refusées.
- La fiche permet de dessiner, redessiner ou compléter une géométrie en plusieurs parties. Le redessin est transformé dans le SCR de stockage. Une modification exclusivement attributaire conserve les octets de la géométrie. Les parties physiques disposent également de deux commandes indépendantes pour tracer et retirer leur axe.
- Sur une digue, ouvrir **Éditer le tracé et les secteurs…** pour modifier son tracé orienté, sa source et les bornes métriques. Confirmer la revérification des secteurs existants si le tracé change. La transaction conserve leurs UUID et valide le nouveau découpage. Une erreur laisse l’ancien découpage intact. Le support hydrographique se modifie dans la fiche de repère.
- Les actions d’entité permettent de signaler un désordre ou consigner une visite sur un objet, de consigner une observation sur un désordre et d’ajouter une photographie à une observation. Les fiches de suivi sont aussi accessibles depuis leurs catalogues.
- Les limites territoriales restent éditables par les commandes natives QGIS. Terminer l’édition native avant une écriture via une fiche métier dans la même base.

## Vérification

Sur une copie de la démonstration reconstruite, QGIS 3.44.15 Linux a ouvert les 80 couches et reconnu les 179 relations du gabarit. Les validations portent sur les fournisseurs, les clés, la lecture des objets et les relations résolues dans le projet. Les définitions se trouvent dans le QGS, le modèle canonique et les formulaires de l’extension.

La [recette des champs et supports](../plugin/tests/test_linked_contract.py) exerce les 30 couples famille–support et les deux cas autonomes avec une seconde connexion. La [recette des digues et sections AH](../plugin/tests/test_ah_sections.py) vérifie la création sans repère, l’attribution d’un repère à cette même digue, la revalidation et les conflits de révision.

Les parcours reproductibles utilisent [la recette Desktop du patrimoine](../plugin/tests/test_linked_desktop.py) et [la recette des limites et catalogues](../plugin/tests/test_init02.py). Les détails d’exécution, les limites de qualification et les produits retenus figurent dans le rapport global de convergence.

### Résultats Desktop sur le candidat Linux

Le ZIP 0.9.0 de SHA-256 `ded69f743ed57ca4b703f707ea5df2e592756ecb573bd0877a7d3e5b59f9263c` a été installé dans un profil neuf. La recette principale monte uniquement ses jeux jetables et les composants système dans Bubblewrap, avec un espace réseau isolé. Les écritures ont été relues depuis une seconde connexion SpatiaLite.

| Parcours | Résultat observé |
|---|---|
| Sept familles du patrimoine | Création par le menu, modification depuis la carte et depuis le catalogue, changement de parent, redessin et suppression. Les sept multiparties ont conservé leur géométrie lors d’une modification attributaire. Pour les sept familles, le test a constaté le refus d’un polygone auto-intersecté, de la suppression d’un objet référencé et d’une modification concurrente. La carte et le sélecteur de prestations ont reflété les écritures. |
| Base vierge | Création d’un ouvrage particulier et d’un équipement de mesure autonomes sans géométrie. Après saisie du premier site, création d’un ouvrage particulier, d’un cheminement et de la végétation rattachés au site. |
| Tracé et secteurs | Le nouveau tracé exige la confirmation du redécoupage. Les UUID des secteurs conservés ont été relus après écriture. Une tentative de chevauchement a laissé le découpage précédent intact. |
| Désordre, visites et photographie | Signalement sur ouvrage particulier, visite sur désordre et visite directe. Ajout d’une photographie sur une visite puis édition et suppression de sa fiche. Les UUID de rattachement et la révision de la photo ont été vérifiés indépendamment. |
| Repères et sections | La recette complémentaire a revalidé les cinq repères et cinq sections de Montagny. Les fractions, signatures et clichés sont restés identiques. Le cours d’eau anastomosé a été refusé comme support. Les axes de repérage des parties ont été contrôlés par interpolation en mètres. |
| Transactions natives et explorateur | Après déplacement du dossier, ajout et lecture des 161 observations depuis l’explorateur. Une tentative de créer un secteur sur une digue sans tracé a provoqué le refus de clôture du groupe. Correction puis nouvel enregistrement, et abandon dans un second essai, ont été vérifiés par un lecteur indépendant. |
| Widgets et expressions | 175 widgets de relation désignent chacun leur clé étrangère. Les 74 expressions d’affichage et les 10 champs calculés ont été vérifiés sur le catalogue. Le champ `capture_le` utilise le widget de date et heure sur les quatre couches de prestations. |

QGIS 3.44.15 utilise son éditeur de relation standard pour les contrôles intégrés sans identifiant de widget explicite. Ce choix par défaut produit un avertissement dans le journal lors de l’ouverture de certaines fiches natives. Ces fiches, leurs relations et leur enregistrement ont été exercés dans QGIS Desktop.

Le projet jetable final et les 14 captures des fiches de création et de modification sont produits dans `audits/GEMAPI-CONVERGENCE-C5/recette-isolee/`. L’archive `Projet-recette-C5.zip` contient le QGZ, la base de recette et les cinq JPEG.
