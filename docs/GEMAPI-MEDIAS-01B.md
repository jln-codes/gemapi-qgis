# GEMAPI-MEDIAS-01B

L’extension 0.9.18 rétablit l’unicité de `photos.storage_key` dans le modèle SQLite 908. Une fiche sans fichier utilise NULL, y compris si elle porte un commentaire historique. Les octets de deux fichiers peuvent être identiques. La relation exclusive à une prestation ou à une observation, les UUID, l’ordre, la traçabilité et les révisions restent inchangés. [Convention photographique](convention-photographique.md) · [Transmission PostgreSQL](GEMAPI-MODELE-908-POSTGRESQL.md).

## Montagny

Le ZIP 0.9.17 de référence contient 110 fiches photographiques. Cinq chemins partagés résolvent 90 références et vingt chemins désignent des fichiers volontairement absents. Dans la reconstruction 908, le manifeste associe chacun des 90 UUID à son JPEG d’origine. La démonstration temporaire et son extraction autonome réalisent des copies ordinaires à partir des cinq JPEG embarqués. Le TAR protégé par une empreinte contient aussi la base, le QGZ et le manifeste. Les vingt chemins `absente-test-pdf` sont conservés dans le scénario de démonstration.

Prestations et Surveillance utilisent déjà le même service de publication. À chaque acquisition, ce service copie la source dans son lot temporaire et attribue un UUID inédit au fichier. Le lien utilisé pour publier sans écrasement relie la préparation à son unique destination pendant le lot. Une fois le lot terminé, les fichiers définitifs sont indépendants. La récupération utilise le journal existant et le retrait d’une référence conserve son fichier.

## Transition depuis 906 ou 907

Fermer l’ancien projet et disposer de sa base et de ses médias. Depuis le dépôt et avec Python et SpatiaLite disponibles, convertir vers un dossier neuf.

```sh
/usr/bin/python3 -m model.convertir_908 dossier-source/patrimoine.sqlite dossier-908
```

Ajouter `--racine-medias dossier-du-projet-source` si la base source se trouve dans un autre dossier que le QGZ et son dossier photos. L’outil travaille sur une lecture SQLite cohérente. Il accepte les chemins relatifs à la racine du projet sous `photos/`, les anciens noms relatifs au dossier photos et les chemins absolus lisibles sur le système source. Une référence relative sortant du dossier de photos est inscrite dans le relevé comme indisponible.

Les fichiers disponibles sont copiés sous leur UUID, y compris toutes les références d’un même ancien fichier. Chaque référence non vide indisponible conserve sa fiche et reçoit un chemin UUID réservé sans fichier correspondant. Le relevé `conversion-photographies.json` conserve le chemin d’origine, la destination et l’état. Le suffixe d’origine est conservé en minuscules lorsqu’il est exploitable. L’outil utilise `.bin` en l’absence d’un suffixe exploitable et conserve les octets. Les anciennes références vides deviennent NULL. À partir de 906, les UUID des emplacements historiques sont les mêmes que dans la reprise 907. Les commentaires seuls gardent leur fiche.

Ouvrir la SQLite convertie depuis gemapi-qgis 0.9.18 pour créer un nouveau QGZ. Déplacer ensemble le QGZ, la base et le dossier `photos/` pour conserver les chemins relatifs. Le relevé peut accompagner le dossier. Conserver l’ancien QGZ avec sa base et sa version d’extension. L’ouverture d’une base ne lance aucune conversion.

## Qualification

Le ZIP canonique a été construit sous Ubuntu 24.04 LTS avec QGIS Desktop 3.44.15 et Python 3.12.3, depuis un clone propre du commit source `4ef0cf8`. Son SHA-256 est `87a0eed5def343b4138f81ed3a7723fd47411b8a4a7efe550ac95ce2530f0782`. [ZIP installable](https://github.com/jln-codes/gemapi-qgis/blob/c1615aeb0cb0c2c97509c2f0ff88a133432b3647/dist/gemapi-qgis-0.9.18.zip).

| Archive installable | Taille |
| --- | ---: |
| 0.9.17 | 4 346 802 octets |
| 0.9.18 | 4 343 461 octets |

La nouvelle archive pèse 3 341 octets de moins, soit 0,077 %. Les 90 copies représentent 36 202 920 octets dans le dossier déployé. L’archive 0.9.17 d’origine est conservée localement sous `audits/medias-01b/` avec son empreinte SHA-256 `2c10cde5ea019278d5e93bff11544a781d4a8609d097febc7847d7a42d0089b4`.

La comparaison avec la référence 907 porte sur 45 tables métier. Les 110 fiches conservent leurs UUID, parents, ordres, commentaires et autres métadonnées. Seuls les chemins des fichiers disponibles sont modifiés dans la reconstruction Montagny. Les 90 JPEG obtenus ont des entrées de fichier distinctes et les mêmes octets que leurs originaux. Les conversions 906 et 907 de Montagny convergent vers les mêmes fiches 908. Le contrôle complémentaire couvre six cas de chemin historique, dont deux références à un même fichier manquant, un commentaire seul et un chemin hors du dossier autorisé.

Les 21 tests ciblés couvrent notamment le refus des chemins dupliqués, plusieurs fiches NULL et les copies issues d’un même original. Une collision forcée avec un fichier existant le préserve. Une collision avec une référence dont le fichier est absent maintient son indisponibilité. Les 18 tests PDF couvrent les images absentes et la limite de deux photos selon l’ordre. Une prestation réelle du scénario fictif affiche « Photographie indisponible » dans le PDF. Les exports de quatre cas comptant zéro, une, deux et quatre références ont été relus après génération. Le cycle 907 → 908 a aussi validé le nettoyage après fermeture et après interruption, avec rechargements de l’extension et maintien du verrou pendant l’utilisation d’une base.

En profil vierge, le ZIP a ouvert la démonstration temporaire, créé une base 908 vierge et reconstruit son QGZ associé. Les parcours graphiques ont importé le même original à plusieurs reprises depuis Prestations et Surveillance, contrôlé l’indépendance des fichiers, puis ouvert les galeries des quatre vues de prestations et d’une observation. La fiche de prestation a confirmé le changement d’ordre, la correction des métadonnées et le retrait d’une référence avec conservation du fichier. Après déplacement du dossier de qualification, QGIS a rouvert sa base et résolu les images au nouvel emplacement. Le processus d’export PDF a également été vérifié depuis QGIS Desktop.

Les qualifications QGIS ont été automatisées sous Linux. La recette interactive humaine, la qualification Windows et les parcours QField 908 restent à effectuer.
