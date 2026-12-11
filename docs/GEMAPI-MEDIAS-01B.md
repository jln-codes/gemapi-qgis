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
