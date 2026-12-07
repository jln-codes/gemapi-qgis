# INIT-06 · Accueil adaptatif et démonstration temporaire

La livraison 0.8.16 rend le constructeur INIT-05 accessible depuis le panneau compact de GEMAPI-App. Le modèle SQLite reste celui de l’édition complète. [Mode d’emploi du panneau](../plugin/gemapi_qgis/help.md#accueil-gemapi)

## Reconnaissance et opérations sur le projet

La session, les commandes métier, l’explorateur et le panneau partagent la qualification des fichiers. Les sources SpatiaLite et les sources SQLite locales ouvertes par OGR sont résolues dans le dossier du projet. Les fichiers étrangers sont ignorés. Deux fichiers GEMAPI distincts, même s’ils ont les mêmes UUID, imposent le retour au menu de démarrage. Le jeu de couches peut être partiel. La lecture du catalogue INIT-05 vérifie l’identité d’application, la version du modèle, ses objets SQL et son SCR de stockage. Le résultat est mis en cache par fichier. Les changements de projet, de couches, de source ou de disponibilité du fichier déclenchent une actualisation groupée.

Le formulaire de création appelle directement `create_project`. Pour une base ouverte seule, `inspect_source` recherche les QGZ voisins par leur URI. `create_associated_project` intervient après confirmation. Le contrôle préalable du document QGIS précède la demande native de remplacement du projet. Les boîtes de sauvegarde et d’annulation appartiennent à QGIS. Une session révoquée refuse les nouveaux accès. Les captures sont arrêtées, les requêtes de l’assistant annulées et les processus de rapport terminés au changement de contexte. Une fiche de prestation dont la saisie n’a pas été abandonnée explicitement peut rester visible en consultation.

## Référence et cycle de vie

Le ZIP installable contient les modules de l’extension, le SQL, le gabarit QGIS et les styles INIT-05, ainsi que `gemapi_app/resources/montagny.tar.xz`. Cette référence contient le QGZ, la base et cinq JPEG originaux. À chaque ouverture, le plugin vérifie la taille et le SHA-256 du TAR décompressé avant de créer sept fichiers ordinaires indépendants. L’empreinte du TAR est `2fb8d2c428e9abdd414488186d48ef1bec42441bc532af45840c7c1fc03fa615`.

L’ouverture extrait de vrais fichiers dans un nouveau dossier du temporaire système. Un ticket privé identifie le nom, le périphérique et l’inode du dossier. Chaque QGIS consommateur tient un verrou Qt distinct. Le projet, ses sources et la copie en cours d’ouverture comptent comme usages. Enregistrer le QGZ ailleurs prolonge donc la durée de vie de sa base temporaire tant que des couches la référencent. Le suivi survit au déchargement du plugin. Les connexions SpatiaLite de démonstration sont exclues de l’inscription permanente dans l’explorateur.

Après libération, un processus séparé obtient le verrou de coordination et contrôle chaque fichier avant la première suppression. Sous Linux, il demande un bail exclusif au noyau sur chaque fichier ordinaire, y compris les JPEG et les journaux SQLite. Sous Windows, le chemin prévu utilise des handles qui excluent les lecteurs et les rédacteurs. Une entrée liée, un montage, un fichier occupé ou une primitive système refusée diffèrent le nettoyage. Un prochain passage le reprend. La sortie normale lance une dernière collecte différée afin de laisser QGIS libérer ses fournisseurs. Après un arrêt brutal, le prochain lancement examine les tickets et les verrous des autres processus. L’ancienneté du dossier n’intervient pas.

## Reproduire sur Linux

Utiliser le Python de QGIS, Bubblewrap et Xvfb. Choisir un dossier de recette neuf.

```sh
/usr/bin/python3 plugin/tests/test_adaptive_desktop.py dist/gemapi-app-0.8.16.zip audits/recette-init06
```

Le scénario installe le ZIP dans deux profils distincts. Il conserve son propre système temporaire, sans montage du dépôt et sans route réseau. Lorsque le noyau du bac à sable refuse de matérialiser les fichiers anonymes de Qt, le pilote de test demande le repli de Qt sur les fichiers temporaires nommés. Le plugin distribué utilise les primitives normales du poste.

## Procédure sur Windows réel

1. Installer le ZIP dans deux profils QGIS 3.44 vierges sur un volume NTFS. Vérifier dans la console Python QGIS que `import lzma, tarfile` réussit. Déconnecter le réseau, ouvrir le panneau dans un projet vide, puis dans un projet personnel. Créer et déplacer des projets 2154, 3946 et 3950. Comparer les 36 couches et 71 relations de cette édition.
2. Essayer une base étrangère, une version incompatible, deux bases conformes, une base en lecture seule et une base sans QGZ. Vérifier la boîte de sauvegarde native, son annulation et la consultation des fiches. Ouvrir puis retirer les couches avec les commandes natives.
3. Ouvrir la démo, modifier un objet, afficher sa photographie et exporter un rapport. Enregistrer le QGZ ailleurs, décharger et recharger l’extension. Vérifier que les couches et les photographies encore utilisées restent accessibles. Ouvrir la même copie dans la seconde instance.
4. Fermer puis remplacer le projet pendant que la seconde instance, un lecteur SQLite ou un lecteur de JPEG tient le fichier ouvert. Contrôler que les sept fichiers de référence de la copie restent présents. Libérer le dernier accès et relever le délai de nettoyage.
5. Ouvrir deux nouvelles copies, arrêter brutalement une instance de recette dans le Gestionnaire des tâches, puis relancer QGIS. Vérifier la disparition de la copie abandonnée, l’intégrité de celle du processus survivant, la conservation de fichiers voisins et le nettoyage à la sortie normale. Comparer l’empreinte de la référence installée avant et après.

La qualification Windows reste ouverte jusqu’à cette exécution sur poste réel. Un système de fichiers qui refuse le contrôle exclusif peut conserver une copie temporaire. Après la fermeture du dernier processus, la prochaine ouverture de QGIS permet une nouvelle tentative.

## Résultats sous QGIS Desktop 3.44.15, Linux

Le ZIP 0.8.16 a été extrait dans des profils QGIS vierges. Les processus de recette disposaient des bibliothèques système, d’un répertoire de résultats et d’un temporaire commun aux instances de l’essai. Le pilote a vérifié depuis QGIS que le dépôt était inaccessible et que la table de routage IPv4 était vide.

| Parcours | Observation |
|---|---|
| Démarrage et commandes natives | Quatre boutons au démarrage et dans un projet personnel avec une couche GeoJSON. Une base compatible ajoutée par une couche suffit à faire apparaître les cinq commandes métier. Le retrait de la dernière source rétablit le panneau de démarrage. |
| Identification | Un SQLite étranger contenant une table `prestations` et une base GEMAPI privée d’un déclencheur ont chacun été refusés. Une base déplacée pendant l’ouverture de sa couche a été signalée indisponible, puis reconnue à son retour. Deux bases conformes distinctes ont affiché le diagnostic d’ambiguïté. |
| Session et saisie | Une capture de prestation active s’est arrêtée au changement de base. L’ancienne session a refusé la reconnexion. Après fermeture native, la saisie non enregistrée d’une fiche est restée visible en consultation. L’utilisateur a pu annuler son abandon, puis le confirmer. |
| Créer et ouvrir | Les projets créés en EPSG:2154, 3946 et 3950, dans des chemins accentués avec espaces, ont ouvert chacun 36 couches et 71 relations valides. Une collision a conservé le projet courant. L’ouverture a réussi pour un QGZ, un SQLite avec un projet associé unique, un SQLite avec deux projets au choix et un SQLite seul après accord pour construire son QGZ voisin. |
| Annuler | Le bouton Annuler de la boîte de sauvegarde native a conservé le projet courant et son état modifié. La copie de démonstration préparée a été collectée. QGIS peut également demander confirmation à la fermeture d’un projet contenant des couches temporaires. |
| Lecture seule | Sur une base vierge rendue accessible en lecture seule, QGIS a présenté son dialogue de couches indisponibles. En conservant ces couches dans le projet, le panneau métier et la gestion en consultation sont restés accessibles, avec le bouton de création désactivé. Les 14 vues vides concernées étaient les trois dimensions des prestations, les neuf vues des objets liés, `ah_sections_carte` et `digues_carte`. |
| Écritures et médias | Dans une copie temporaire, une modification de mobilier depuis sa fiche et une modification transactionnelle de système ont été relues depuis des connexions indépendantes. La fiche de prestation a affiché sa photographie. Le rapport détaillé a été exporté sur fond cartographique local. La recette photographique contrôle aussi chaque page des prestations ayant une référence introuvable. |
| Deux copies successives | Un champ modifié dans la première copie a repris sa valeur de référence dans la deuxième. Les chemins étaient distincts et le SHA-256 de la référence installée est resté identique. |
| Déchargement et Enregistrer sous | Le déchargement puis le rechargement du plugin ont conservé la démo ouverte. Après enregistrement du QGZ ailleurs, la base temporaire est restée protégée et les photographies accessibles par leur chemin relatif. |
| Deux instances et arrêt brutal | Deux instances ont d’abord ouvert le même QGZ. Chaque instance a ensuite ouvert une démo distincte. Un arrêt forcé du second QGIS a entraîné la collecte de sa dernière copie par l’instance survivante. La copie du survivant et l’ancienne copie encore utilisée par un lecteur SQLite et JPEG sont restées intactes. La libération du lecteur a permis le nettoyage de cette dernière. |
| Sortie normale | Dans un essai dédié, QGIS a quitté son projet de démonstration après la confirmation native. Un observateur indépendant a attendu la fin du processus Desktop et vérifié la disparition du répertoire de la dernière copie. |
| Fichier ouvert par un tiers | Un QGZ, une connexion SQLite et un JPEG ont chacun été tenus ouverts séparément. La copie entière a été conservée, puis supprimée après libération. Un répertoire voisin portant le même préfixe et dépourvu de ticket est resté intact. |

| Projet vide ou personnel | Base GEMAPI compatible |
|---|---|
| ![Les quatre boutons de démarrage](recette-init06/accueil-demarrage.png) | ![Les cinq boutons métier](recette-init06/accueil-metier.png) |

Les fiches et le nettoyage à la sortie peuvent être vérifiés individuellement dans deux profils vierges.

```sh
/usr/bin/python3 plugin/tests/test_adaptive_desktop.py dist/gemapi-app-0.8.16.zip audits/recette-init06-fiches --fiches
/usr/bin/python3 plugin/tests/test_adaptive_desktop.py dist/gemapi-app-0.8.16.zip audits/recette-init06-sortie --sortie
```

## Conditionnement et taille

| Mesure en octets | INIT-05 | INIT-06 livré |
|---|---:|---:|
| Somme des fichiers du dossier de distribution | 16 449 526 | 9 750 793 |
| Fichiers JPEG du dossier photos | 11 299 588 | 2 000 905 |
| ZIP installable | 1 556 307 | 4 249 334 |

Le premier assemblage INIT-06 avec 220 JPEG pesait 13 806 285 octets. Sur les mêmes 222 fichiers, un essai à compression commune XZ niveau 6 a ramené le paquet à 4 775 207 octets. Les 222 fichiers étaient identiques à la livraison initiale sur chacune des sept extractions. Le temps médian de décompression et d’écriture Linux était de 1,306 s en lecture TAR séquentielle, contre 0,290 s pour le premier conditionnement.

Après réduction à cinq JPEG, les mêmes essais, à code de mesure identique, ont donné 4 639 847 octets et 0,023 s pour le conditionnement ZIP, contre 4 248 883 octets et 0,369 s pour TAR/XZ niveau 6. Les sept fichiers ont été relus et contrôlés par SHA-256 après chaque extraction. Ces chiffres de comparaison portent sur les ressources et la copie des fichiers, hors ouverture du projet QGIS. Le ZIP final intègre en plus les adaptations du code d’extraction. Sur le ZIP final installé, sept préparations ont aussi inclus la lecture du fichier XZ, le contrôle d’empreinte et la création exclusive des sept fichiers. Leur médiane était de 1,66 s sous charge, pendant les recettes Desktop concurrentes. Chaque fichier avait un inode distinct et un seul lien. La référence XZ de 2 682 784 octets est stockée directement dans le ZIP installable. Le SHA-256 du ZIP installable est `6794c75be31cb99729c7cf54c9c2f61c77c3182cea0bb7a909977dc813a4c58f`.

Sous Linux, la décompression utilise le module `lzma` du Python de QGIS. Sous Windows, l’index OSGeo4W x86_64 déclare `python3-core` comme dépendance de QGIS LTR. Le paquet officiel 3.12.16-1 inspecté contient `DLLs/_lzma.pyd`, `Lib/lzma.py` et `Lib/tarfile.py`. L’exécution et le nettoyage sur un poste Windows réel restent à qualifier. [Index OSGeo4W](https://download.osgeo.org/osgeo4w/v2/x86_64/setup.ini) · [Paquet Python inspecté](https://download.osgeo.org/osgeo4w/v2/x86_64/release/python3/python3-core/python3-core-3.12.16-1.tar.bz2)

## Données de démonstration

Les cinq JPEG correspondent octet pour octet aux originaux. Le modèle SQL, le catalogue, les géométries, les UUID conservés, les 85 références photographiques préexistantes des prestations et leurs légendes ont été comparés à INIT-05. Les changements portent sur les associations photographiques fictives et sur vingt emplacements auparavant libres de prestations. Parmi les 161 observations, 158 sont sans photo, une en possède une et deux en possèdent deux.

Les vingt prestations comportant une référence volontairement introuvable servent à qualifier le PDF détaillé. Dix ont une photo disponible dans la première case et le fichier absent dans la seconde. Les dix autres ont le fichier absent dans la première case et la seconde vide. Le manifeste contrôle les références par UUID et numéro de case. Les autres fichiers référencés doivent tous être présents. [Identification des cas et requête SQL](../demo/README.md#photographies-et-cas-de-recette-pdf)

La recette PDF a sélectionné les vingt prestations concernées et trois prestations supplémentaires pour couvrir les cinq formats. Elle a contrôlé, page par page, le libellé et le nom du fichier absent dans le texte exporté, ainsi que les dimensions des images disponibles dans le PDF. Les pages avec une photographie lisible à gauche et une photographie indisponible à droite conservent les deux emplacements. L’export utilise les cartes du rapport et fonctionne hors ligne.

L’archive autonome complète pèse 7 326 965 octets. Ses douze fichiers ont été extraits à un autre emplacement et comparés à la distribution intermédiaire. Les dix tests du modèle SpatiaLite ont réussi sur des copies de la base reconstruite. Le contrôle de distribution retrouve les 48 tables, 22 colonnes géométriques, 17 index spatiaux, 14 vues spatiales en lecture seule et les cinq JPEG.

La base de livraison reconstruite a pour SHA-256 `d3a2316231c0ca2c6347433dbc677c092eae39e482fd0af9b1571536eb94df7e`. Le fichier local préexistant a gardé son SHA-256 `fa062272c35213e002522a7979a240f66c06a576f80936d412d1a055f3d6cab5`. Ce fichier de travail garde ses anciennes associations aux 215 images retirées. Ouvrir la démonstration du ZIP installé ou l’archive autonome livrée pour retrouver le jeu qualifié.
