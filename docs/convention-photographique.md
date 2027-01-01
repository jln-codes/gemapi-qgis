# Convention photographique des projets GEMAPI

**État : convention validée le 30 décembre 2026 et appliquée depuis la version 0.9.71.** Le candidat SQLite 926 resserre la portabilité des nouvelles acquisitions. La régularisation des fichiers existants relève de GEMAPI-MEDIAS-REGULARISATION-01 dans la [feuille de route](../ROADMAP.md).

## Convention cible validée

Une seule racine photographique opérationnelle, `medias/`, relative au projet et à sa base SQLite, au bureau comme en mission. Les dossiers structurants sont nommés par désignation (à rendre portable sans changer l'identité métier), les familles techniques sont les noms de répertoires ci-dessous, et les fichiers portent un UUID et l'extension d'origine. Les séparateurs sont des `/`. Créer uniquement les dossiers nécessaires. Les UUID restent les identités internes et des noms de fichiers, jamais des dossiers patrimoniaux dans cette convention.

### Dossier de référence structurant

| Patrimoine structurant | Dossier de référence | Familles secondaires admises |
| --- | --- | --- |
| Digue | `medias/digues/<designation-digue>/` | Les huit familles |
| Ouvrage AH | `medias/ah/<designation-AH>/ah_ouvrage/` | Les huit familles |
| Cours d'eau AH | `medias/ah/<designation-AH>/ah_sections/` | Les huit familles |
| Zone de stockage AH | `medias/ah/<designation-AH>/ah_stockage/` | Les sept familles hors parties physiques |
| Cours d'eau générique | `medias/cours_eau/<designation-cours-eau>/` | Aucune actuellement ; prestations seulement |
| Milieu naturel | `medias/milieux_naturels/<designation-milieu>/` | Ouvrages particuliers, réseaux et équipements, cheminements, végétation (édition complète) |

Les huit répertoires de familles sont `parties_physiques`, `structures_constitutives`, `ouvrages_hydrauliques`, `ouvrages_particuliers`, `reseaux_equipements`, `equipements_mesure`, `cheminements` et `vegetation`. Toutes les entités d'une même famille de composants AH au sein du même AH partagent le dossier de référence de leur famille, même s'il existe plusieurs ouvrages, sections ou stockages. La digue constitue le premier niveau nommé, indépendamment du système d'endiguement auquel elle appartient. Les SE, AH parents et tronçons analytiques ne portent pas directement de suivi photographique au modèle 925.

### Priorité de la nature du suivi

| Rattachement de la photo | Destination, à partir du dossier structurant |
| --- | --- |
| Observation directement rattachée au patrimoine structurant | Dossier de référence lui-même |
| Observation directement rattachée à un patrimoine secondaire | Dossier de référence + famille technique du secondaire |
| Observation rattachée à un désordre (du structurant ou d'un secondaire) | Dossier de référence + `desordres/` |
| Prestation (du structurant ou d'un secondaire) | Dossier de référence + `prestations/` |

Une prestation suit exclusivement son patrimoine principal. Une observation liée à un désordre remonte au patrimoine de ce désordre puis au structurant. Les associations secondaires, les sources d'emprise et la proximité cartographique ne déterminent jamais le classement. Une filiation manquante ou incompatible bloque l'acquisition. Il n'existe ni dossier `observations/`, ni dossier par objet secondaire, désordre ou prestation, ni subdivision métier sous un dossier de famille secondaire : ces dossiers ne contiennent que les photos d'observations directes.

Par exemple, pour une digue fictive :

```text
medias/digues/Digue-test/
├── <uuid>.jpg
├── prestations/
│   └── <uuid>.jpg
├── desordres/
│   └── <uuid>.jpg
└── ouvrages_hydrauliques/
    └── <uuid>.jpg
```

Une photo d'un désordre d'ouvrage hydraulique est sous `desordres/`, une photo d'une prestation sur l'ouvrage sous `prestations/` (pas dans le dossier `ouvrages_hydrauliques/`). La même règle vaut à chaque dossier structurant AH et pour les milieux naturels. Le fonds `troncons_historiques/`, lorsqu'il existe, contient des photographies non classées : il est exclu de la régularisation et reste intégralement inchangé. Les répertoires de journaux d'opérations techniques ne constituent pas des dossiers patrimoniaux.

### Noms portables

Au modèle 926, le segment d’une nouvelle acquisition conserve la désignation sous forme NFC, accents et casse compris. Le bureau refuse une désignation incompatible avec un segment portable, y compris les espaces extérieurs, les points finaux, les noms réservés et les segments de plus de 60 caractères. Pour une prestation sur un cours d’eau générique, arbitrer le dossier en cas d’homonymie avant l’acquisition. Lorsqu’une désignation ancienne est réutilisée, le bureau bloque une nouvelle acquisition si une référence enregistrée sous ce nom relève d’un autre patrimoine. Le renommage du patrimoine ne déplace aucun fichier.

Les missions calculent le segment d’une digue ou d’un milieu naturel créé en cours de collecte à partir de sa désignation saisie. Les contrôles de portabilité s’appliquent avant la création du chemin. Au retour, le bureau résout la filiation et applique la normalisation NFC à la destination définitive.

Les références historiques conservent leurs noms enregistrés. Pour transporter une copie en mission, le format 16 peut employer un alias temporaire issu des règles de portabilité de la 0.9.71. Cet alias n’écrase jamais le chemin du fichier au bureau. L’UUID distingue les acquisitions et une destination existante bloque la copie.

Les renommages, reclassements et changements de filiation s’appliquent aux acquisitions suivantes. L’enregistrement d’une correction descriptive conserve le chemin existant. Un remplacement explicite publie un nouveau fichier dans le dossier correspondant à la filiation actuelle. Les références déjà enregistrées sont conservées lors des exportations et des retours sans changement de fichier.

## Conservation des références

Une référence renseignée est unique. Deux acquisitions du même original produisent des références et des fichiers indépendants. Remplacer le fichier d’une fiche conserve l’UUID et les métadonnées de la fiche et attribue un nouveau chemin au fichier. Le retrait d’une référence conserve son fichier.

Les chemins relatifs historiques sous `photo/`, `photos/` et `medias/` restent lisibles. Le candidat 0.9.70 embarque les originaux historiques de Montagny sous `photos/` ; une copie Desktop conserve ces références historiques. Une mission produit uniquement des chemins de transport sous `medias/`. Un commentaire historique peut conserver une référence NULL. Un fichier inaccessible est signalé dans la galerie et dans le rapport. Déplacer ensemble le projet, la base et leurs dossiers de médias pour préserver la portabilité des références relatives.

## Diagnostic des références existantes

Sur une copie fictive, exécuter `python3 scripts/auditer_chemins_photographiques.py /chemin/vers/base.sqlite` avec l’environnement Python et SpatiaLite du constructeur. Le rapport JSON sur la sortie standard rapproche les références présentes des dossiers calculés à partir de la filiation actuelle. Lorsqu’il reconnaît l’UUID du fichier, il propose aussi un chemin complet. Il signale les fichiers manquants ou partagés, les collisions et les liens symboliques, relève les empreintes SHA-256 et liste les archives et bordereaux détectés dans `terrain/`. Recenser séparément les missions conservées ailleurs.

La filiation peut avoir changé depuis l’acquisition. Un écart de chemin ne suffit pas à conclure à une erreur ou à autoriser un déplacement. Le diagnostic n’écrit ni dans SQLite ni dans les médias. Une régularisation complète des classements non conformes est prévue après validation de la correction applicative : inventaire des chemins et des octets, preuve des filiations, plan de déplacement, contrôle des collisions et des missions en circulation, sauvegarde couplée, mise à jour contrôlée des références et vérification après reprise. Exclure intégralement `troncons_historiques/`, ne pas renommer les fichiers ni rejouer le migrateur CouchDB. Toute écriture professionnelle reste soumise à une autorisation distincte après examen du plan. Les contrats App imposent une clé relative unique, la vérification des octets et la cohérence de l’association lors de la publication des médias ; leur stockage est indépendant de l’arborescence QGIS.

## Acquisition, missions et récupération

Desktop vérifie le format et l’empreinte des fichiers et journalise la préparation sous `medias/import-<uuid>`. La publication se fait sans écrasement par lien physique sur le même système de fichiers. **Examiner les imports interrompus** inspecte aussi les anciens journaux `photos/import-*`. La compensation concerne uniquement les fichiers du lot qui n’ont aucune référence et dont la propriété a pu être vérifiée.

Les deux éditions rattachent une photographie à une observation ou à une prestation. Le suivi d’un patrimoine ou d’un désordre passe par une observation. Sur Desktop, **Ajouter des photographies…** sélectionne des fichiers et **Retirer la référence** conserve le fichier physique. Les onglets **Photographies** et **Galerie enregistrée** donnent accès aux images selon la fiche ouverte.

Dans QField, **Enregistrer** valide la fiche seule. **Enregistrer et prendre une photo** valide la fiche puis ouvre la caméra du widget natif. Un signalement propose cette action uniquement avec une première observation. Chaque ajout a sa propre validation. Enchaîner les prises avec **Prendre une autre photo** puis **Revenir à la fiche**. Une annulation de la photo conserve les saisies déjà validées. La galerie native **Photographies** présente les images enregistrées. Pour retirer la référence, ouvrir le menu de la vignette et choisir **Supprimer l’entité** dans QField. Cette commande native correspond à **Retirer la référence** sur Desktop. Conserver les fichiers. Le retour ne purge aucun original.

QField résout la filiation depuis le catalogue de la mission, y compris les objets créés sur place. Le widget Pièce jointe crée les dossiers nécessaires lors de la première acquisition. Au retour, le lecteur vérifie les racines, familles, UUID, formats et chemins des fichiers. Les missions déjà produites au format 16 restent lisibles. Un fichier acquis sur le terrain est classé d’après la filiation effective au bureau, sous la transaction de retour. Les chemins absolus, remontées, liens symboliques, collisions et archives incompatibles sont refusés à l’écriture. Les JPEG et autres formats acceptés conservent leurs octets.

En mission sélective, les trois modes d’export photographique restent disponibles. Un fichier laissé au bureau garde sa référence d’origine et reste distinct d’un fichier indisponible. Pour une référence historique dont le chemin ne peut pas circuler dans le ZIP, une copie temporaire peut être désignée par un chemin UUID compatible dans la mission ; le retour garde la référence canonique initiale.


## Classement et rapports

Le tri s’effectue par date de prise de vue décroissante puis UUID croissant. Pour une date absente, substituer au seul moment du tri la date d’observation ou la date de fin de prestation. Ne pas inscrire ce repli dans les métadonnées. Le mode terrain intermédiaire copie le fichier disponible le plus récent de chaque observation ou prestation. La mission conserve les fiches photographiques retenues par le périmètre, y compris celles dont le fichier reste au bureau. Les rapports signalent les références choisies mais indisponibles.

Le détail de prestation offre zéro, une ou deux photos récentes. Le détail de désordre sélectionne à l’échelle du désordre puis replace chaque photo auprès de son observation. Les modes proposés sont aucune, N dernières, extrêmes chronologiques sans doublon et toutes.
