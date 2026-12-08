# GEMAPI-QFIELD-01 · Saisir une prestation à Montagny avec QField

**Actualisation lors de GEMAPI-STABILISATION-02.** Le prototype a reçu une première validation ergonomique utilisateur très positive sous Android ; les formulaires sont jugés très simples à utiliser. Ce retour porte sur l’expérience utilisateur et ne vaut pas validation détaillée de tous les contrôles matériels ci-dessous. Le prototype est intégré à development uniquement ; main conserve Desktop stable. La réintégration reste explicite vers une nouvelle copie de Montagny, sans synchronisation multiagent industrialisée. [Consolidation et réserves](GEMAPI-STABILISATION-02.md) · [Doctrine](architecture-ecosysteme.md) · [Prochains chantiers](feuille-de-route.md)

Le [ZIP Android](../experiments/qfield/montagny_terrain.zip) contient le projet local `montagny_terrain.qgz`, une copie de Montagny 902, les cinq photographies de la démo, le raccourci de projet `montagny_terrain.qml`, le fichier de saisie `collecte.gpkg` et les notices de provenance. Son SHA-256 est `54efa81e5a29dc57ceebfaa437378147bfc14611bad1b0c9dfa3ba8874a1616f`. Le lot initial contient 100 prestations historiques et aucune prestation terrain. Une saisie dans QField alimente le GeoPackage. La création d’une ligne dans la table GEMAPI `prestations` intervient au retour, lors de l’intégration explicite dans une nouvelle copie de Montagny.

## Installer et essayer sur Android

1. Installer QField depuis la distribution officielle. Copier le ZIP entier dans les téléchargements du téléphone. Dans QField, ouvrir **Projets et jeux de données locaux**, toucher **+**, choisir **Importer un projet depuis un ZIP**, puis ouvrir **Montagny — Prestations terrain**. À la première ouverture, autoriser l’extension de projet pour activer le bouton **Depuis cet objet**. Le formulaire de saisie reste accessible si l’autorisation est refusée. QField travaille dans le dossier importé. Avant toute réimportation du même nom, exporter le dossier contenant les saisies. [Installation](https://docs.qfield.org/) · [Projets locaux et transfert](https://docs.qfield.org/fieldwork/general/projects/)
2. Passer en mode avion. Vérifier que les communes, le réseau hydrographique et le patrimoine restent visibles. Activer le groupe d’historique pour consulter les emprises enregistrées. Toucher un objet patrimonial pour voir sa fiche et ses prestations associées. La carte présente le scénario de Montagny en Lambert-93. Si l’essai se déroule ailleurs, centrer le dessin manuellement sur Montagny.
3. Si vous avez identifié le parent sur la carte, ouvrir sa fiche, toucher **Depuis cet objet**, puis choisir la dimension. Le formulaire reprend le parent après le dessin. Pour commencer directement par un dessin, dans **Saisir une prestation**, choisir **Saisie · Point**, **Saisie · Ligne** ou **Saisie · Surface**. Activer la numérisation (crayon), placer le point ou les sommets et valider le dessin. Une ligne requiert au moins deux sommets, une surface au moins trois sommets distincts.
4. Dans **Prestation**, vérifier le parent prérempli ou choisir une famille puis un objet dans la liste filtrée. Renseigner type, intitulé, prestataire et technicien. Contrôler le statut et les deux dates préremplis. Dans **Détails**, saisir quantité, unité et description. La rive et la position concernent les cours d’eau, digues, ouvrages AH et sections AH. Dans **Photos**, prendre deux images et commenter chaque emplacement. Valider la fiche.
5. Pour la recette, saisir un point, une ligne et une surface. Modifier un intitulé, puis remplacer le parent d’une fiche. Passer d’une digue à un stockage AH et choisir un objet de la nouvelle famille. Vérifier la disparition du positionnement. Essayer de valider sans parent et avec une date de fin antérieure au début. Fermer puis rouvrir le projet en mode avion et retrouver les dessins et les images.
6. Fermer le projet avant le retour au bureau. Exporter le **dossier importé complet**, avec sa base de collecte et tous les médias. Par USB ou depuis le gestionnaire de projets locaux, récupérer la copie de travail modifiée. Conserver le ZIP de départ pour recommencer une recette vierge. [Export et partage](https://docs.qfield.org/fieldwork/general/projects/)

## Décision sur l’écriture directe

La branche expérimentale part de `10bdead` (extension 0.9.3). Le banc utilise une copie binaire de `dist/montagny.sqlite` et les fournisseurs natifs. Aucun passage par QFieldSync ni conversion des tables GEMAPI dans ce test. Les deux fournisseurs conduisent à des échecs différents, reproductibles avec [probe_direct.py](../experiments/qfield/probe_direct.py).

| Chemin essayé sous PyQGIS 3.44.15 | Observation à l’écriture | Contrôle indépendant |
| --- | --- | --- |
| SpatiaLite, table physique, six filtres simples/multiples | 100 entités lisibles. Type de couche générique `Unknown`, y compris avec type demandé dans l’URI. L’ajout en tampon réussit puis le commit refuse le type géométrique. | Les six UUID essayés sont absents. |
| SpatiaLite, ajout directement par le fournisseur | Le déclencheur exige la connexion GEMAPI avec intégrité active. | Base avec 100 prestations, contexte vide. |
| OGR, même fichier, couche typée par `geometrytype` | Le type est exposé. L’insertion envoyée par GDAL vise aussi la colonne générée `controle_rattachement`. SQLite refuse l’opération. | Aucune prestation ajoutée, pour les six types. |
| SQL avec attributs et géométrie d’une ligne valide, sans contexte d’écriture | Le déclencheur refuse l’insertion. | Contrôles SQLite et FK réussis après réouverture. |

Le modèle stocke une seule géométrie XY en EPSG:2154, obligatoire, valide et non vide. Il accepte les versions simples et multiples de point, ligne et polygone. Un seul des treize parents doit être renseigné à la fin de la transaction. Un contrôle différé interdit zéro parent et vérifie aussi la compatibilité rive/position. Les quatre références d’intervention et les dates sont obligatoires. L’horodatage de capture, l’origine des mesures et les mesures historiques appartiennent à la ligne enregistrée.

Le protocole d’écriture impose les FK, les déclencheurs récursifs et les CHECK actifs, plus une ligne temporaire dans `_ecriture` sur la **même transaction**. La fermeture de ce contexte avant commit fait elle-même partie du contrat. Un défaut de formulaire ne peut pas fournir ce cycle transactionnel. Le SQL canonique et le code 0.9.3 définissent ces garanties. [Schéma](../model/schema.sql) · [Transactions](../plugin/gemapi_qgis/spatialite.py) · [Validation et capture](../plugin/gemapi_qgis/record.py)

## Rattachement et formulaire

| Approche | Expérience et décision |
| --- | --- |
| A · Sélecteurs conditionnels sur la table physique | Le [laboratoire A/B](../experiments/qfield/laboratoire_direct.py) place le choix de famille dans une table jointe séparée et conditionne treize groupes à cette valeur. Changer la famille masque l’ancienne FK. La contrainte peut signaler sa présence, mais le seul masquage ne l’efface pas. Obliger à retrouver puis vider l’ancienne liste complique une correction sur téléphone. |
| B · Depuis le parent | Le laboratoire relie les treize tables parentes à la prestation par leurs UUID. Cela permet de retrouver les enfants et définit la FK à transmettre à la création. Même avec le parent connu, la couche physique conserve sa géométrie générique et son contrat d’écriture. Le projet livré utilise cette relation pour consulter les prestations existantes. |
| C · Catalogue commun | Le GeoPackage contient un instantané des désignations et UUID de la démo. Les trois couches de saisie utilisent le même formulaire, une famille et **un seul** champ de parent, filtré par `current_value('famille')`. L’association famille/UUID est contrôlée dans le formulaire et à l’écriture du GeoPackage. Un changement vers une famille hors positionnement ramène rive et position aux valeurs canoniques. |
| D · Extension QML/JavaScript | QField sait charger un QML de projet portant le nom du QGZ et sollicite une autorisation d’exécution. Le raccourci livré reprend le parent affiché et propose point, ligne ou surface. À la fin du dessin, il renseigne la famille et l’UUID du parent dans le formulaire natif. Le dessin reste celui de la prestation et l’utilisateur peut corriger son rattachement. Depuis la Digue des Prés, le point a été enregistré et relu avec le bon UUID de parent. La création ordinaire suivante a présenté des champs de rattachement vides. Après réouverture, « Annuler le rattachement » a aussi laissé les deux sélecteurs vides. L’annulation du formulaire a conservé le nombre de fiches. [Menu dans QField](../experiments/qfield/qualification/depuis-cet-objet.png) · [Raccourci livré](../experiments/qfield/montagny_terrain.qml) · [Capture de la fiche préremplie](../experiments/qfield/qualification/rattachement-depuis-digue.png). [Extensions de projet](https://docs.qfield.org/how-to/advanced-how-tos/plugins/) |

Le projet comprend 28 couches, dont trois couches de saisie, quatre couches d’historique, quinze couches patrimoniales, les communes et cinq couches masquées de catalogue ou de référence. Les requêtes sur Montagny sont en lecture seule (`query_only=ON`). Quinze relations donnent accès à l’historique depuis les couches cartographiques. Le catalogue contient 168 objets. Les comptages proviennent des UUID de Montagny au moment de la construction.

| Famille | Objets | Famille | Objets |
| --- | ---: | --- | ---: |
| Cours d’eau | 105 | Digue | 5 |
| Ouvrage AH | 6 | Section AH | 5 |
| Stockage AH | 5 | Site terrestre | 5 |
| Ouvrage particulier | 6 | Cheminement | 9 |
| Partie physique | 10 | Structure constitutive | 3 |
| Ouvrage hydraulique | 1 | Équipement de mesure | 2 |
| Végétation | 6 | | |

Les listes d’intervention proviennent des requêtes métier sur la démo. Les dates prennent le jour de saisie et le statut initial correspond au code `EN_COURS`. Le formulaire propose la réutilisation du prestataire et du technicien. Les identifiants, les mesures et la traçabilité restent hors de la saisie manuelle. Les deux photographies ont chacune leur commentaire. Le fond de carte, le catalogue et les référentiels sont locaux. [Formulaires, contraintes et expressions](https://docs.qfield.org/how-to/project-setup/attributes-form/) · [Relations](https://docs.qfield.org/how-to/project-setup/relation-reference-widget/) · [Pièces jointes](https://docs.qfield.org/how-to/project-setup/pictures/) · [Formats de données](https://docs.qfield.org/reference/data-format/) · [Numérisation](https://docs.qfield.org/how-to/data-collection/digitize/)

## Résultats dans QField Desktop réel

L’AppImage Linux officielle **QField 4.4.0 « Euphrates »** a relu le projet créé avec **QGIS 3.44.15 « Solothurn »**. Le journal de l’application indique **QGIS embarqué 4.4.0 « Auckland »**. La session en français utilisait un écran Xvfb de 1024 × 768 et un profil isolé. Le processus QField avait interdiction d’ouvrir des sockets IPv4/IPv6 pendant la recette hors connexion. [Distribution officielle](https://github.com/opengisch/QField/releases/tag/v4.4.0) · [Journal de recette interactive et captures](../experiments/qfield/qualification/recette-linux.md)

| Essai | Résultat observé |
| --- | --- |
| Table GEMAPI dans QField | Les objets de la carte sont consultables. La couche physique générique ne conduit pas à une création enregistrée depuis l’interface. Le banc QML de l’application a aussi tenté les trois dimensions par chacun des deux fournisseurs. Aucune des six identités n’a persisté après fermeture, y compris lorsque l’API indiquait succès dans le tampon. |
| Trois créations dans le formulaire | Point sur la Digue de la vallée de l’Yzeron, ligne sur le Béal de Mons, surface sur le Bassin des Vernières. Trois validations dans QField et trois lignes relues depuis SQLite, une dans chaque couche du GeoPackage. Après intégration de ce retour réel, une autre connexion a retrouvé **103 prestations** dans la copie Desktop, dont 1 point, une ligne de 2 152,47 m et une surface de 264 680,76 m². |
| Réouverture et modification | Après fermeture et transfert du GeoPackage, les trois dessins sont retrouvés. En remplaçant « Digue » par « Cheminement », QField vide le parent et refuse l’enregistrement avant le nouveau choix. L’intitulé et le parent corrigés persistent sous le même UUID. Les treize familles ont été exercées dans le formulaire, par créations et modifications successives. |
| Historique depuis la carte | Depuis la Sévenne, le panneau relationnel propose les huit prestations attendues. La fiche de curage affiche les intervenants et donne accès aux onglets Capture et Photos. Un compteur peut brièvement afficher zéro au chargement. [Capture de l’historique](../experiments/qfield/qualification/historique-sevenne.png) |
| Deux pièces jointes | Sur une fiche de recette, les commandes QField « Joindre un fichier » ont associé deux JPEG distincts et les deux commentaires. Une photo extérieure au projet a été copiée sous un nom UUID dans `photos/`. Une connexion SQLite indépendante a relu les deux chemins relatifs et leurs commentaires. Les fichiers désignés sont identiques aux originaux de recette. Après réouverture avec le moteur OpenGL, QField a affiché les deux photos et leurs commentaires. Sous Xvfb, le clic pour ouvrir la photo en plein écran a arrêté l’AppImage avec chacun des deux moteurs testés (Qt Quick logiciel et OpenGL). Les vignettes étaient grises uniquement avec le moteur logiciel forcé. Les deux fichiers et leurs commentaires étaient déjà enregistrés. La visionneuse plein écran doit être vérifiée sur Android. [Photos après réouverture](../experiments/qfield/qualification/photos-apres-reouverture.png) |
| Géométries multiparties | Dans le véritable moteur QField, un banc QML temporaire a produit treize fiches couvrant toutes les familles et les trois dimensions. Cinq multipoints, quatre multilignes et quatre multipolygones ont été relus et intégrés dans une copie à 113 prestations. Les créations manuelles ont chacune une seule partie. Le geste d’ajout de partie supplémentaire reste à essayer au téléphone. |
| ZIP déplacé et rapports | Une extraction sous un autre chemin, dans un profil PyQGIS neuf, a retrouvé les 28 couches valides et les 100 prestations. Les cinq JPEG résolvent 85 références historiques. Les vingt autres références correspondent exactement aux absences volontaires. Les vingt fiches PDF affichent chacune « Photographie indisponible ». |

Les bancs [d’écriture directe](../experiments/qfield/qualification/banc_direct.qml) et [de création multipartie](../experiments/qfield/qualification/banc_collecte.qml) sont réservés aux copies jetables. Pour les rejouer, placer **un seul** banc à côté du QGZ d’essai, sous le même nom de base et avec l’extension `.qml`, puis autoriser son exécution à l’ouverture. Ils sont distincts du raccourci utilisateur livré dans l’archive.

**Contrôles Android détaillés restant à documenter.** Malgré le premier essai ergonomique positif, la validation précise de la prise de vue et des permissions Android, des aperçus et de la galerie, du GPS sur site, du mode portrait, du geste multipartie, de l’import système du ZIP et de la récupération du dossier modifié via USB reste à consigner. La recette Linux couvre le transfert et la réouverture des fichiers. Aucun de ces contrôles matériels n’est déclaré acquis sur la seule appréciation des formulaires.

## Intégrer le retour terrain au bureau

Depuis la racine du dépôt sous Linux, après fermeture du projet, exécuter la commande suivante. Le premier chemin désigne le dossier rapatrié du téléphone. Le second doit être neuf et extérieur au premier.

```bash
/usr/bin/python3 experiments/qfield/import_collecte.py \
    audits/retour-telephone audits/montagny-integre --auteur "Recette Montagny"
```

Ouvrir ensuite `audits/montagny-integre/prestations_demo.qgz` dans QGIS Desktop avec l’extension 0.9.3. L’import repart de la démo distribuée. Il recopie les photos et conserve l’UUID terrain, l’heure de capture avec son fuseau et les coordonnées binaires. Il appelle la validation et la transaction existantes. L’insertion explicite préserve les valeurs du terrain que la fonction de création Desktop aurait générées au bureau. Les déclencheurs canoniques attribuent l’auteur, calculent les mesures et datent l’intégration. Le lot entier est vérifié après fermeture et réouverture avant de rendre le dossier de sortie visible. Un lot invalide échoue dans son ensemble. Cette opération constitue une démonstration de retour vers une copie indépendante. La fusion avec un patrimoine ayant évolué, les suppressions, les conflits et la synchronisation multiappareil restent à concevoir. [Importeur](../experiments/qfield/import_collecte.py)

Les essais automatisés ont intégré 13 prestations portant sur les 13 familles dans une base passée de 100 à 113 lignes. Les témoins multiparties donnent respectivement 2 points, 15 m et 18 m². Les coordonnées binaires, les UUID, les deux médias, leurs commentaires et la date de capture ont été relus. Le schéma SQLite est identique, `integrity_check` retourne `ok`, `foreign_key_check` est vide et `_ecriture` est refermée. Un lot contenant une collision d’UUID ou un chemin photo extérieur est refusé. [Tests d’intégration](../experiments/qfield/test_integration.py)

**Géométrie héritée.** Le test de l’API métier Desktop capture la géométrie d’un stockage AH, déplace ensuite le stockage et relit le cliché. Géométrie, origine, date et mesure restent celles de la capture. Sur le terrain, le parcours livré demande de dessiner la prestation. Une future commande « Copier la géométrie du parent » devrait capturer le dessin et la date au moment du choix, gérer les géométries multiparties et conserver l’origine « Patrimoine de rattachement » jusqu’à l’import.

## Reproduire les essais

Les scripts utilisent Python système, PyQGIS 3.44, GDAL/OGR, `mod_spatialite` et Poppler sous Linux. Les répertoires passés aux constructeurs doivent être neufs.

```bash
/usr/bin/python3 experiments/qfield/laboratoire_direct.py audits/laboratoire-ab
QT_QPA_PLATFORM=offscreen /usr/bin/python3 experiments/qfield/probe_direct.py
/usr/bin/python3 experiments/qfield/build.py audits/terrain-neuf --zip audits/terrain-neuf.zip
/usr/bin/python3 experiments/qfield/test_formulaire.py audits/terrain-neuf
/usr/bin/python3 experiments/qfield/test_integration.py
/usr/bin/python3 experiments/qfield/verifier_paquet.py audits/terrain-neuf.zip
```

## Choix d’ergonomie pour la suite

La référence fonctionnelle est le geste accompli par l’agent dans gemapi-app. Pour ce prototype, il s’agit de reconnaître un objet sur la carte, le rattacher sans connaître sa table, décrire l’intervention et la retrouver au bureau avec ses images. Le dessin, l’accrochage, la gestion du SCR et la consultation cartographique s’appuient sur QGIS et QField. Tout le parcours fonctionne avec des fichiers locaux.

Pour comparer deux parcours lors de la recette Android, partir du même objet, mesurer le temps jusqu’à l’enregistrement, compter les sélections répétées et vérifier que l’agent sait corriger un mauvais parent sans assistance. Faire l’essai sur une digue, puis sur un ouvrage particulier dont le nom seul est ambigu. Vérifier également qu’une photographie et son commentaire restent associés après retour au bureau. Ces observations décideront de l’intérêt d’un sélecteur spécialisé, d’une galerie ou d’une interface QML plus guidée. Une interface Qt Designer/PyQt sur Desktop peut répondre à d’autres besoins avec les mêmes identités, nomenclatures et relations.

| Évolution à évaluer | Bénéfice attendu | Conséquences et preuve attendue |
| --- | --- | --- |
| Raccourci QML livré | Réutiliser le parent déjà reconnu sur la carte et éviter une nouvelle recherche dans le catalogue. | Mesurer le gain par rapport à la sélection manuelle et vérifier le positionnement du bouton en portrait sur Android. |
| Retour de collecte dans l’extension Desktop | Remplacer la commande d’intégration par un choix de dossier et une prévisualisation des fiches, conflits et photos. | La transaction de lot doit rester atomique. Un second import du même UUID doit être explicite. |
| Dans un modèle ultérieur, interface d’écriture typée par dimension | Offrir au fournisseur SIG une géométrie annoncée et des champs éditables compatibles, tout en stockant le cliché canonique. | Prototyper trois vues ou tables d’adaptation avec des clés stables. Vérifier annonce de capacité, ajout, modification, identité de l’auteur, cycle transactionnel, géométrie multipartie et rollback dans chaque fournisseur. Les vues de lecture et les couches OGR typées essayées ici ne suffisent pas à assurer ces garanties. |
| Copie de géométrie patrimoniale sur le terrain | Saisir une intervention qui couvre exactement son support en un geste. | Distinguer une géométrie copiée d’une géométrie redessinée. Préserver la capture en XY, son heure, son origine et ses mesures après tout changement de parent. |

Le raccourci utilise les objets d’interface QField `featureForm`, `dashBoard` et `overlayFeatureFormDrawer`. Une mise à jour de QField appelle un essai du bouton, de l’annulation et de la saisie ordinaire dans la nouvelle version.

Le modèle 902 peut déjà recevoir une collecte qualifiée au retour. Une adaptation physique ultérieure de SQLite se justifierait par un gain mesuré sur le parcours et une garantie d’intégrité équivalente. Les UUID, les nomenclatures, les relations, l’aplatissement du patrimoine et les captures historiques demeurent le contrat sémantique commun avec PostgreSQL.
