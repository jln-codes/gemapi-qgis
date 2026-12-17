# Convention photographique des projets GEMAPI

Les nouvelles acquisitions Desktop et QField sont enregistrées sous `medias/`, à côté du projet QGIS et de la base SQLite. Chaque dossier emploie une famille technique et l’UUID d’un objet. Le dernier élément est l’UUID du fichier, suivi de l’extension de son format. Les séparateurs sont des `/`.

| Patrimoine direct ou structurant | Forme du dossier |
| --- | --- |
| Digue | `medias/digues/<digue>/` |
| Aménagement hydraulique | `medias/ah/<ah>/` |
| Section, ouvrage ou stockage AH | `medias/ah/<ah>/<famille>/<composant-AH>/` |
| Cours d’eau | `medias/cours_eau/<cours-eau>/` |
| Site terrestre | `medias/sites_terrestres/<site>/` |
| Composant secondaire | Dossier de son parent direct, suivi de `<famille>/<composant>/` |

Les familles de composants AH sont `ah_sections`, `ah_ouvrage` et `ah_stockage`. Les autres composants se répartissent entre `parties_physiques`, `structures_constitutives`, `ouvrages_hydrauliques`, `ouvrages_particuliers`, `equipements_mesure`, `cheminements` et `vegetation`. La digue constitue le premier niveau de classement, même lorsqu’elle appartient à un système d’endiguement.

Une prestation utilise exclusivement son patrimoine principal. Une observation directe utilise son patrimoine ; une observation sur un désordre utilise le patrimoine de ce désordre. Les associations secondaires, les sources d’emprise, les désignations libres et la proximité cartographique n’entrent pas dans le classement. Une filiation manquante ou incompatible bloque l’acquisition.

## Conservation des références

Une référence renseignée est unique. Deux acquisitions du même original produisent des références et des fichiers indépendants. Remplacer le fichier d’une fiche conserve l’UUID et les métadonnées de la fiche et attribue un nouveau chemin au fichier. Une correction descriptive ou un transfert ultérieur conserve le chemin enregistré à l’acquisition. Le retrait d’une référence conserve son fichier.

Les anciens chemins `photos/<uuid>.<extension>`, `photos/<famille>/<uuid>.<extension>` et les chemins relatifs historiques sous `medias/` restent lisibles. Un commentaire historique peut conserver une référence NULL. Un fichier inaccessible est signalé dans la galerie et dans le rapport. Déplacer ensemble le projet, la base et leurs dossiers de médias pour préserver la portabilité des références relatives.

## Acquisition, missions et récupération

Desktop vérifie le format et l’empreinte des fichiers et journalise la préparation sous `medias/import-<uuid>`. La publication se fait sans écrasement par lien physique sur le même système de fichiers. **Examiner les imports interrompus** inspecte aussi les anciens journaux `photos/import-*`. La compensation concerne uniquement les fichiers du lot qui n’ont aucune référence et dont la propriété a pu être vérifiée.

QField résout la filiation depuis le catalogue de la mission, y compris les objets créés sur place. Le widget Pièce jointe crée les dossiers nécessaires lors de la première acquisition. Au retour, le lecteur vérifie les racines, familles, UUID, formats et chemins des fichiers. Les chemins absolus, remontées, liens symboliques, collisions et archives incompatibles sont refusés à l’écriture. Les JPEG et autres formats acceptés conservent leurs octets.

En mission sélective, les trois modes d’export photographique restent disponibles. Un fichier laissé au bureau garde sa référence d’origine et reste distinct d’un fichier indisponible. Pour une référence historique dont le chemin ne peut pas circuler dans le ZIP, une copie temporaire peut être désignée par un chemin UUID compatible dans la mission ; le retour garde la référence canonique initiale.

Le candidat historique 915 **Desktop 0.9.35 / QField 0.8.0** prépare au **format 9**. Il accepte aussi les retours intacts au format 8 dont le bordereau et la base de départ sont au modèle 915. Les acquisitions de ces missions restent sous `photos/`. Terminer les missions des autres modèles avec leur base et leurs versions de départ. La distribution opérationnelle reste au modèle 911 et au format 6. [Qualification](historique.md)

## Classement et missions 916

Desktop 0.9.37 et gemapi-qfield 0.9.3 utilisent le format 10. Les anciens rangs photographiques sont archivés dans le relevé de conversion privé. Le nouveau tri s’effectue par date de prise de vue décroissante puis UUID croissant. Pour une date absente, substituer au seul moment du tri la date d’observation ou la date de fin de prestation. Ne pas inscrire ce repli dans les métadonnées. Le mode terrain intermédiaire privilégie le fichier disponible le plus récent de chaque fiche. Les rapports signalent les références choisies mais indisponibles.

Le détail de prestation offre zéro, une ou deux photos récentes. Le détail de désordre sélectionne à l’échelle du désordre puis replace chaque photo auprès de son observation. Les modes proposés sont aucune, N dernières, extrêmes chronologiques sans doublon et toutes. Les missions des formats 8 et 9 doivent revenir dans leur environnement d’origine avant la conversion 915 → 916.
