# Démonstration historique GEMAPI
Le projet `prestations_demo.qgz` charge les couches depuis le fichier voisin `legacy.sqlite`. Les couches métiers conservent leurs identifiants, leurs champs et les 66 relations de navigation. Les 14 lots sous `sql/` alimentent le jeu fictif, dont 100 prestations, 58 cours d’eau, 3 digues et 1 section AH. Le modèle installe les catégories et les statuts. Trois repères historiques sont figés sur deux cours d’eau dont le sens final est inconnu.

Fermer QGIS pour déplacer ou sauvegarder le dossier entier, y compris les photos. La base conserve des références textuelles. Les cinq images de démonstration ont des proportions différentes pour les rapports.

## Cas photographiques

Parmi 85 champs photo renseignés, 75 renvoient à cinq JPEG fictifs et dix à des fichiers volontairement absents. Trois prestations à photo unique perdent cette photo, deux prestations à deux photos ont leurs deux références cassées et trois prestations à deux photos conservent une image disponible. Les 50 prestations sans photo permettent aussi de distinguer une absence de saisie d’un fichier manquant.

| Prestation | Champ | Chemin fictif absent |
| --- | --- | --- |
| 7896aa15-feba-5a78-b04c-b46306cdb996 | photo_1 | photos/absente_01.jpg |
| 79b4d2c9-33fb-5103-992e-a4a97b5f3926 | photo_1 | photos/absente_02.jpg |
| 79ccd34e-2a6c-58c8-9406-222e64628ff5 | photo_1 | photos/absente_03.jpg |
| 493ce959-3160-59b6-9e7b-260edae29f4d | photo_1 | photos/absente_04.jpg |
| 493ce959-3160-59b6-9e7b-260edae29f4d | photo_2 | photos/absente_05.jpg |
| 4a079ac0-64e4-566d-8670-4d5f03d84d68 | photo_1 | photos/absente_06.jpg |
| 4a079ac0-64e4-566d-8670-4d5f03d84d68 | photo_2 | photos/absente_07.jpg |
| 4e4257c3-e27e-5596-ae24-ea8f83619e1b | photo_1 | photos/absente_08.jpg |
| 4e95deaf-0aaf-5227-8e78-fde150092e16 | photo_2 | photos/absente_09.jpg |
| 569609f4-22fd-5136-8aa4-8df7e416ffd8 | photo_2 | photos/absente_10.jpg |

Les lecteurs réseau et les photographies réelles sont exclus de la distribution. Les références originales sont conservées exclusivement dans la sauvegarde historique privée.

Les six prestataires fictifs utilisent des UUID déterministes propres à la démonstration ; leurs rattachements sont reconstruits depuis les lots SQL natifs.
