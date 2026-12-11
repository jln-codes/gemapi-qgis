# GEMAPI-MEDIAS-01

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
| Prototype QField historique | Les quatre emplacements sont conservés dans le scénario expérimental 902. |

[Convention de stockage et préparation de QField](convention-photographique.md) · [Transmission PostgreSQL](GEMAPI-MODELE-907-POSTGRESQL.md).

## Conversion contrôlée

Le ZIP 0.9.16 original est archivé localement dans `audits/medias-01` avec son SHA-256 `19921310b7f116d697a6576eaaa95d671e015f6c12626e4546cb5a4ec94bb7ba`. La reconstruction rapproche ses données de celles produites par le convertisseur sur la référence distribuée. Elle conserve les 100 prestations et les 161 observations. Les cinq fiches photo d’observation conservent leurs UUID, leur chemin et leurs métadonnées. Les 105 emplacements renseignés des prestations deviennent 105 fiches. On retrouve 85 chemins disponibles dans les cinq JPEG d’origine et 20 références volontairement absentes. Aucun commentaire seul n’est recensé dans la référence. Le convertisseur préserve aussi ces commentaires s’il en rencontre dans une autre base.

Pour convertir une base 906 fermée, travailler avec un dossier neuf et utiliser Python fourni avec QGIS. Le convertisseur lit la base d’origine, préserve le SCR et publie la base 907 après les contrôles d’intégrité. Il préserve les chemins mais laisse les fichiers médias à leur emplacement. Copier les anciens dossiers relatifs avec leur arborescence pour utiliser le nouveau projet de façon autonome.

```sh
/usr/bin/python3 -m model.convertir_906 dossier906/patrimoine.sqlite dossier907/patrimoine.sqlite
```

Dans QGIS 0.9.17, ouvrir la nouvelle base seule et laisser le constructeur créer son QGZ associé. Conserver le QGZ 906 avec l’ancienne distribution. L’ouverture d’une base ne lance aucune conversion.
