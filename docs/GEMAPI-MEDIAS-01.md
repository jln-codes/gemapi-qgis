# GEMAPI-MEDIAS-01

Ce rapport décrit la livraison 0.9.17. À partir de 0.9.18, utiliser la conversion et la convention mises à jour. [MEDIAS-01B](GEMAPI-MEDIAS-01B.md).

GEMAPI-QGIS 0.9.17 introduit une photothèque commune aux prestations et observations dans le modèle SQLite 907. Les fiches de photographie ont leur propre UUID et peuvent partager un fichier. Prestations et Surveillance utilisent un éditeur de brouillon commun et une galerie paginée. Les rapports détaillés conservent leur mise en page et lisent les deux premières références dans l’ordre enregistré.

## Audit de départ

| Usage 906 | Adaptation 907 |
| --- | --- |
| Création, modification et gestion Prestations | Les quatre champs fixes sont retirés des services et du formulaire. Ajouts, ordre, métadonnées et retraits sont validés avec la fiche. |
| Surveillance | La préparation de lot et la récupération sont mutualisées. L’observation garde son historique et l’accès à une galerie. |
| Galeries et projet | La galerie lit les fiches enfant par ordre, UUID et page. Le projet expose les relations Prestations–Photos et Observations–Photos. |
| Rapports et processus PDF | Le contrat interne à deux couples est alimenté depuis `photos` par requêtes indexées. |
| Assistant IA | Le brouillon conserve le contrat d’attributs métier. Les fichiers sont sélectionnés localement dans l’éditeur. |
| Constructeur et sources fictives | Les quatre colonnes sont retirées des données de prestation. Les références reprises alimentent les fixtures de suivi. |
| Prototype QField historique | Les deux emplacements et leurs commentaires sont conservés dans le scénario expérimental 902. |

[Convention de stockage et préparation de QField](convention-photographique.md) · [Transmission PostgreSQL](GEMAPI-MODELE-907-POSTGRESQL.md).

## Conversion contrôlée

Le ZIP 0.9.16 original est archivé localement dans `audits/medias-01` avec son SHA-256 `19921310b7f116d697a6576eaaa95d671e015f6c12626e4546cb5a4ec94bb7ba`. La reconstruction rapproche ses données de celles produites par le convertisseur sur la référence distribuée. Elle conserve les 100 prestations et les 161 observations. Les cinq fiches photo d’observation conservent leurs UUID, leur chemin et leurs métadonnées. Les 105 emplacements renseignés des prestations deviennent 105 fiches. On retrouve 85 chemins disponibles dans les cinq JPEG d’origine et 20 références volontairement absentes. Aucun commentaire seul n’est recensé dans la référence. Le convertisseur préserve aussi ces commentaires s’il en rencontre dans une autre base.

Pour convertir une base 906 fermée, travailler avec un dossier neuf et utiliser Python fourni avec QGIS. Le convertisseur lit la base d’origine, préserve le SCR et publie la base 907 après les contrôles d’intégrité. Il préserve les chemins mais laisse les fichiers médias à leur emplacement. Copier les anciens dossiers relatifs avec leur arborescence pour utiliser le nouveau projet de façon autonome.

```sh
/usr/bin/python3 -m model.convertir_906 dossier906/patrimoine.sqlite dossier907/patrimoine.sqlite
```

Dans QGIS 0.9.17, ouvrir la nouvelle base seule et laisser le constructeur créer son QGZ associé. Conserver le QGZ 906 avec l’ancienne distribution. L’ouverture d’une base ne lance aucune conversion.

[Résultat de comparaison des 45 tables métier](recette-medias-01/conservation.json). La qualification compare chaque ligne dans la conversion et dans les fixtures reconstruites, y compris les mesures, les BLOB géométriques et la traçabilité. Les cinq JPEG sont également comparés octet pour octet.

## Utiliser la photothèque

Dans une prestation ou une observation, ouvrir la section « Photographies », ajouter les originaux, puis sélectionner chaque ligne pour consulter ou corriger ses métadonnées. « Monter » et « Descendre » modifient l’ordre proposé. Enregistrer la fiche pour appliquer ensemble les changements. « Retirer la référence » enlève la fiche photo lors de la validation et conserve l’original sur disque. La galerie des fiches enregistrées charge une page à la fois et permet d’agrandir une image. Pour une prestation, placer en tête les deux photographies à faire apparaître sur le PDF.

Les nouveaux fichiers sont publiés à partir d’un lot temporaire contrôlé. En cas d’échec, seuls les fichiers du lot dont l’identité est vérifiée et qui ne sont référencés par aucune fiche peuvent être compensés. Le journal permet de reprendre cette vérification au prochain accès après une interruption. La suppression d’une prestation ou d’une observation avec des fiches photo est refusée par le modèle. Après retrait explicite de ces références, leurs fichiers restent disponibles.

## Qualification Linux

Le ZIP a été construit depuis le commit source `c18bff3` dans un clone propre sous Linux. Son SHA-256 est `2c10cde5ea019278d5e93bff11544a781d4a8609d097febc7847d7a42d0089b4`. Le catalogue de la distribution, ses 31 colonnes géométriques, ses 26 index spatiaux, l’intégrité SQLite et les clés étrangères ont été contrôlés. [ZIP installable](../dist/gemapi-qgis-0.9.17.zip).

Les 28 tests ciblés couvrent notamment les prestations à zéro, une, deux et quatre références, l’ordre et les deux premiers commentaires transmis au PDF. Ils vérifient les parents inexistants, l’exclusivité, le partage d’un chemin et la conservation des originaux après retrait. Les tests de Surveillance contrôlent les écritures conjointes, le déplacement de projet et la reprise d’un lot interrompu. Les exports PDF détaillés couvrent aussi « Photographie indisponible ».

Quatre PDF détaillés ont été générés depuis des prestations comportant respectivement zéro, une, deux et quatre références. Le texte des fichiers a été relu avec `pdftotext` pour contrôler les commentaires effectivement exportés.

Sous QGIS Desktop 3.44.15 et Python 3.12.3, les parcours graphiques automatisés sur le ZIP final ont ouvert la démonstration temporaire, créé une base vierge et reconstruit son projet associé. L’installation a contrôlé 66 couches et 182 relations. Avec le pool QGIS par défaut et la politique Python habituelle, la recette a vérifié la saisie et l’ordre des photos, la correction des métadonnées, le retrait d’une référence avec conservation de son fichier et l’ouverture de la galerie dans les quatre vues de prestations. Les écritures ont été relues depuis une connexion indépendante. [Résultat graphique](recette-medias-01/qualification.json) · [Installation en profil vierge](recette-medias-01/profil-vierge.json).

| Galerie de 2 500 références mixtes, dont 2 498 pointent vers le même JPEG | Première page | Page à l’offset 1 200 | Dernière page |
| --- | ---: | ---: | ---: |
| Candidat initial | 6 427 ms | 3 928 ms | 738 ms |
| ZIP livré | 479 ms | 396 ms | 414 ms |

Les durées comprennent la lecture et la construction de la page, avec au plus douze références affichées. Ce scénario mesure notamment la réutilisation d’une miniature pour plusieurs références à un même fichier. Il ne représente pas une galerie équivalente de fichiers tous différents.

Les parcours Surveillance, PDF et PARCOURS-02D ont aussi été exécutés sur le candidat précédent. Le seul fichier différent dans le ZIP final est le code de la galerie consultative, où une image partagée est décodée une seule fois par page. Les parcours existants ont confirmé la correction et le retrait des références d’observation, la conservation des fichiers, la recherche cartographique, la reprise des brouillons et le transfert patrimonial.

[Éditeur photo d’une prestation](recette-medias-01/prestation-photographies.png) · [Galerie d’une prestation](recette-medias-01/galerie-prestation.png) · [Éditeur photo d’une observation](recette-medias-01/observation-photographies.png).

## Réserves

Les essais graphiques ont été pilotés automatiquement sur Linux. La recette interactive humaine et la qualification Windows de 0.9.17 restent à faire. La convention QField a été examinée et l’expression de nommage a été évaluée sous QGIS Desktop. La capture et l’évaluation de cette expression sur Android restent à qualifier. Le scénario mobile historique est documenté pour le modèle 902.
