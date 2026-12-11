# Rapports du modèle 900

Ce rapport décrit la qualification historique C6. Depuis [RAPPORTS-01A, version 0.9.9](GEMAPI-RAPPORTS-01A.md), le dialogue utilisateur conserve uniquement les fiches et le rapport synthétique. Les tronçons deviennent des critères de présélection et de regroupement ; les mécanismes analytiques historiques restent conservés pour référence.

Le dialogue **Éditer un rapport** propose les fiches de prestations, le registre cartographique synthétique, les visites du patrimoine et le bilan des secteurs de digue. Pour travailler hors ligne, choisir **Sans fond (hors ligne)** dans les rapports cartographiques. Les emprises restent visibles. Les deux inventaires analytiques portent sur l’ensemble de la base ouverte.

## Lecture des résultats

- Les fiches et le registre utilisent la géométrie enregistrée dans la prestation, les mesures conservées, la provenance et la date de capture. Une carte peut également situer un site terrestre dans son état actuel. L’unité et la quantité déclarées figurent séparément. Chaque prestation compte une seule fois dans le total général, quel que soit le nombre de groupes.
- Les sélecteurs et regroupements couvrent les nouvelles familles, les trois supports AH et les objets autonomes. La reconnaissance géographique indirecte d’une intervention sur cours d’eau exige une intersection avec une section AH conforme. Les appartenances comptables restent distinctes des preuves géographiques.
- Le rapport des visites inclut les visites directes sur chaque famille et les visites d’un désordre. Chaque ligne restitue la date, l’observateur renseigné, le bien, la visite et son nombre de photos.
- Le bilan d’une digue comprend les prestations sur la digue et celles des composants qui lui sont rattachés. Les mesures proviennent des emprises enregistrées. Les quantités sont additionnées séparément par unité, une seule fois par UUID. Les valeurs décimales non finies sont signalées à part.
- Les colonnes de secteur restituent les prestations distinctes, les contacts ponctuels et la longueur de l’intersection avec le tracé du secteur. Les contacts ponctuels suivent la convention de borne de 08B. Une surface traversée donne une longueur sur le tracé. Une même prestation peut figurer dans plusieurs secteurs. Un intervalle découvert laisse le total de la digue intact.

## Qualification Linux

La recette a utilisé PyQGIS 3.44.15 sous Linux en rendu hors écran et deux connexions SQLite indépendantes pour l’exemple analytique. Le contrôle par Poppler a extrait le texte des PDF et rendu leurs pages en images. Les preuves locales sont dans `audits/GEMAPI-CONVERGENCE-C6/rapports/`.

| Contrôle | Résultat observé |
|---|---|
| Montagny C4, données lues | 100 UUID distincts de prestation. 88 emprises de provenance Prestation, 12 de provenance Patrimoine de rattachement. Tous les sélecteurs interrogent la base reconstruite. |
| Photos | 85 références lisibles. Respectivement 5, 50, 10, 15 et 5 occurrences en 16:9, 4:3, 1:1, 3:4 et 9:16. 20 références absentes distinctes selon la convention de recette. |
| Fiches PDF | 24 fiches sélectionnées couvrent ces cinq formats et les 20 références manquantes. Le texte extrait contient exactement 20 mentions « Photographie indisponible ». Emprises, images, cellules d’indisponibilité, descriptions et dates contrôlées sur le rendu. |
| Synthèse | 3 pages et deux cartes. L’échantillon contient un UUID répété. Le total général affiche quatre prestations distinctes. |
| Visites | 161 lignes d’UUID distincts, 5 associations photo. Rendu sur 10 pages. Une base de test contient une visite directe de digue sans désordre ni prestation au moment de la saisie. |
| Secteurs Montagny | 5 digues sur une page, dont trois sans secteur. Les emprises enregistrées des prestations restent comptées dans les cinq bilans. |
| Exemple indépendant CC46 | Ligne de 300 m, déclaration de 320 m et prestation multiponctuelle de deux points. Les trois secteurs produisent 50, 250 et 0 m, puis les deux nouveaux secteurs produisent 150 et 150 m. Un point de borne commune et le point terminal sont comptés chacun une fois. L’essai avec une lacune conserve les deux prestations au bilan. |

Les quatre produits sont `fiches.pdf`, `synthese.pdf`, `visits.pdf` et `sectors.pdf`. Les planches de contrôle sont `controle-fiches.jpg` et `controle-analyses.jpg`.

## Rejouer

Depuis le dépôt, exécuter `QT_QPA_PLATFORM=offscreen PYTHONPATH=plugin:. /usr/bin/python3 -m unittest discover -s plugin/tests -p 'test_report*.py'`. Le test de redécoupage construit sa propre base vierge. Pour l’essai sur une copie de la démonstration, passer au script une base reconstruite, le QGZ qui permet de résoudre le dossier photos et un répertoire pour les PDF.

```sh
QT_QPA_PLATFORM=offscreen /usr/bin/python3 plugin/tests/qualifier_rapports_900.py \
    dist/montagny.sqlite dist/prestations_demo.qgz audits/recette-rapports-900
```

En profil installé, `GEMAPI_PLUGIN_PARENT` désigne le répertoire `python/plugins` de ce profil. Le script vérifie le chemin réellement importé. La recette C6 de développement a lu la base reconstruite hors de `dist/`. Les résultats du profil isolé relèvent de C7. La qualification Windows et les services IGN en ligne demandent des essais séparés.
