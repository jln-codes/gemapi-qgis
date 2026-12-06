# C4 — Reconstruction de Montagny en 08B

**Résultat.** Les 621 identités de patrimoine, de suivi, de territoire et d’acteurs de Montagny 800 sont reprises dans une base neuve EPSG:2154. Huit UUID sont créés pour trois structures constitutives et cinq secteurs. La comparaison porte sur les colonnes de chaque fiche, les valeurs NULL, les FK, les révisions, les champs calculés, les mesures, les BLOB SpatiaLite et les clichés d’axes. Les valeurs des 21 nomenclatures sont qualifiées en C1.

La source est le fichier `dist/montagny.sqlite` du commit `d66cabe`, SHA-256 `d3a2316231c0ca2c6347433dbc677c092eae39e482fd0af9b1571536eb94df7e`. La reconstruction courante utilise les sources publiques de `demo/data`, les quatre GeoPackage territoriaux et les exports SQL versionnés. Elle peut être relancée hors ligne. La base 800 n’intervient que dans la recette comparative.

## Reclassements par identité

| Source 800 | Destination 900 | Décision |
|---|---|---|
| Dix tronçons | Dix parties physiques | Chaque partie garde son UUID, son dessin, son axe natif et sa digue. Les dix anciens champs constructifs retirés sont tous NULL sur ces dix objets. |
| Tron-07, `e61e3cf4-07e9-5137-8473-a74ae9f8f442` | Partie physique TALUS | L’ancien type signifie « Talus de risberme ». Le dessin continu des Saules est une bande de 37 943 m² le long d’un axe de 3 795,74 m et porte une emprise de voie d’entretien. Le nom de la classe désigne le talus. La forme en plan n’établit pas l’existence d’une banquette horizontale. RISBERME serait l’alternative si un profil en travers l’attestait. Aucun second objet déduit. |
| Six mobiliers PAN | Six ouvrages particuliers de type `RefOuvrageParticulier:8` | Conservation de la désignation, de la forme multiple, des visites et des prestations. |
| Ancien ouvrage particulier ESC, `6fde92b1-c157-5c08-874f-ee65acaa302b` | Cheminement ESC | La digue des Prés est le support direct. La visite `1ba9cf34-ce7c-5934-b48e-d6c03f537a40` suit l’escalier. Elle comporte zéro photo dans INIT-06. |
| Huit cheminements de type AUT | Huit cheminements IND | Application de la correspondance 08B. Le type ESC s’ajoute à ces huit fiches. |
| Huit liens vers une partie dans les tables composantes | Huit liens vers la digue de cette partie | Chaque parent est retrouvé par clé. Les incidents et interventions sur une partie physique restent attachés à la partie. Les anciens liens et identités fines sont recensés dans la matrice de convergence. [Correspondances par UUID](modele-physique/montagny.md) |

Les cinq digues fictives reçoivent une ligne propre documentée dans `source_trace`. L’examen des géométries natives INIT-06 montre que les extrémités des axes de partie ordonnés d’amont en aval sont jointives à un micromètre près. La construction reprend leurs sommets dans cet ordre. Chaque ligne est écrite indépendamment, sans lien dynamique à la rivière ou aux parties. Les cinq lignes sont simples, valides, de longueur positive et couvrent fidèlement les ouvrages attestés. Les deux digues des Prés restent séparées.

| Digue | Axe(s) physiques retenus | Longueur (m) | Distance minimale à son repère hydrographique (m) |
|---|---|---:|---:|
| Prés | Tron-01, Tron-02, Tron-03 | 2 817,535 | 8,976 |
| Prés aval | Tron-04, Tron-05, Tron-06 | 1 545,123 | 8,977 |
| Saules | Tron-07 | 3 795,743 | 8,976 |
| Vallée de l’Yzeron | Crête puis talus | 891,769 | 9,984 |
| Merdanson occidental | Berge du Merdanson occidental | 643,036 | 9,975 |

La ligne des Prés reste à 119,442 m du Torrent Béal de Mons. La ligne des Prés aval reste à 104,554 m du Béal du Rival. Les cinq anciens repères et les cinq sections AH conservent leurs fractions, géométries natives, références signées et révisions. La recette compare aussi chaque section à la portion linéaire entière du cours dans son stockage fictif, avec une tolérance d’un micromètre. Le couple section/stockage est identifié pour le scénario à partir de leur AH commun.

## Nouveaux objets fictifs

Les trois structures ont un nouveau UUID déterministe. Chaque commentaire indique expressément la création fictive 08B. Deux tracés courts reprennent une portion de la ligne du support, le troisième longe la limite du bassin.

| UUID | Fiche | Support |
|---|---|---|
| `f7dadf6f-bad5-58ea-86f5-2687cf45df02` | Perré du pied de digue | Digue des Prés |
| `5ece0f77-e006-58e3-b3da-e86888dd052c` | Enrochement du remblai | Ouvrage AH « Remblai1 RC Pré des Saules » |
| `f36c3920-aad7-5866-b518-f3dff9048852` | Gabions de ceinture du bassin | Stockage du RC Pré des Saules |

Les trois secteurs des Prés couvrent 0–550 m, 550–900 m et 1 200 m jusqu’au dernier point de la digue. Les deux secteurs du Merdanson occidental couvrent 0–400 m puis 400 m jusqu’au dernier point. Au Merdanson, la prestation `f07037cb-e87e-5e61-a4e7-c3384555ff15` traverse la limite de 400 m. Aux Prés, `00221c14-259e-51c7-94b6-4c3cbc66fb9d` franchit la borne de 550 m. Les 160 m géométriques de ce dernier dessin et ses 180 m déclarés restent distincts.

## Historique et médias

Les 88 dessins propres sont conservés octet pour octet. Pour les douze interventions dont le dessin était emprunté, le BLOB est identique à la géométrie brute du parent trouvé par la FK initiale (un panneau, un cheminement, dix végétations). Les 100 fiches enregistrent les deux provenances attendues et l’instant UTC effectif de la reprise, `2026-12-06T22:57:04.095026+00:00`. Cette date stable a été enregistrée lors de la lecture de la référence. Elle date la récupération même pour les 88 dessins déjà présents, sans présumer la date de leur premier dessin. Les dates d’intervention, quantités, unités, mesures et données de suivi antérieures sont conservées.

Les cinq originaux JPEG ont été vérifiés par empreinte. Les 85 emplacements valides et les vingt références volontairement introuvables dans vingt prestations sont conservés à leur rang. Les 161 observations conservent leurs pièces respectives (158 sans photo, une avec une, deux avec deux). Les cinq clés de la table photos se résolvent dans le dossier photos.

## Reproduire le contrôle

Depuis la racine du dépôt, choisir un dossier neuf et utiliser le Python de QGIS avec GDAL et SpatiaLite.

```sh
mkdir -p audits/c4-verification
git show d66cabe:dist/montagny.sqlite > audits/c4-verification/init06.sqlite
/usr/bin/python3 -B demo/data/generer_patrimoine.py --verifier
/usr/bin/python3 -B -m model.generer audits/c4-verification/montagny.sqlite --demo
/usr/bin/python3 -B tests/model/test_montagny_900.py audits/c4-verification/init06.sqlite audits/c4-verification/montagny.sqlite demo/photos --correspondances audits/c4-verification/identites.csv
```

Deux constructions neuves ont produit des fichiers identiques sur Linux avec SQLite 3.45.1, SpatiaLite 5.1.0, GEOS 3.12.1 et PROJ 9.4.0. Deux reconstructions avec les déclencheurs C2/C3 et le dernier contrôle de validité sur les géométries facultatives ont donné la même empreinte SHA-256, `d282e3547e13cf1b8425c8cd17cae13a92391f47126de6b50a9770596c22ada9`. Les vérifications d’intégrité et de clés étrangères réussissent. La sortie CSV donne le trajet de chacune des 621 identités, puis les huit créations. Les bases et le CSV de recette de ce lot sont dans `audits/GEMAPI-CONVERGENCE-C4/`. L’empreinte du fichier physique peut changer avec l’installation de nouveaux déclencheurs. La comparaison par UUID reste applicable lors du conditionnement final.
