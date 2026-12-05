# GEMAPI-QGIS-SQLITE-04 — Qualification multi-versions sous Linux

La recette porte sur le plugin 0.8.9, le modèle v0.8.0 et le projet Montagny de `39f95e69432f388d92caa2881fe3dbc9883243e2`. Le témoin PostgreSQL est `032b288`. Les étapes précédentes ont qualifié le socle PostgreSQL, comparé les moteurs, transposé le modèle, puis porté le plugin et le projet. SYNC-01 (rapport historique externalisé) · SQLITE-01 (rapport historique externalisé) · [SQLITE-02](GEMAPI-QGIS-SQLITE-02.md) · SQLITE-03 (rapport historique externalisé)

## Environnements disponibles

Recette du 4 décembre 2026 sur un Latitude E5470, Ubuntu 24.04.5 x86-64, noyau natif 7.0.0-42-generic, session X11. Trois moteurs PyQGIS distincts ont chargé SpatiaLite. Les versions ci-dessous proviennent des modules et fonctions interrogés dans les processus de recette. Chaque environnement dispose d’une extraction indépendante des sources, de sa base, de son dossier photo et de ses profils de test.

| Distribution | QGIS chargé | Python | Qt chargé | SQLite | SpatiaLite | GDAL | GEOS | PROJ | Affichage Desktop testé |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ubuntu, paquets système `1:3.44.15+40noble` | 3.44.15 Solothurn | 3.12.3 | 5.15.13 | 3.45.1 | 5.1.0 | 3.8.4 | 3.12.1 | 9.4.0 | X11 du poste |
| Docker `local/qgis-desktop:3.40.15`, ID `38a8e5bd691b` | 3.40.15 Bratislava | 3.12.3 | 5.15.13 | 3.45.1 | 5.1.0 | 3.8.4 | 3.12.1 | 9.4.0 | QGIS Desktop sur Xvfb |
| Docker `local/qgis-desktop:3.34.15`, ID `c5b860bd6554` | 3.34.15 Prizren | 3.12.3 | 5.15.13 | 3.45.1 | 5.1.0 | 3.8.4 | 3.12.1 | 9.4.0 | QGIS Desktop sur Xvfb |

L’inventaire a couvert paquets Debian, exécutables système et utilisateur, répertoires d’installations isolées, profils multiversions, Snap, Flatpak, images et conteneurs Docker locaux. Les lanceurs `qgis-334` et `qgis-340` et les tags `local/qgis-oci` renvoient aux deux images ci-dessus. `qgis-344` utilise le système. Les fichiers de développement et bibliothèques de test de `qgis-perf06` visent la même 3.44.15 et sa bibliothèque core pointe vers le système. Les autres images et conteneurs inventoriés servent notamment les applications web, les fonds cartographiques et les bases serveur. Aucune autre distribution PyQGIS exécutable identifiée. La 3.44.16 de SQLITE-03 figure uniquement comme témoin WSL. Windows est reporté.

## Matrice de qualification

Les quadruplets indiquent, dans l’ordre, **réussis / échoués / ignorés / non exécutables**. Chaque méthode compte une fois, même si plusieurs sous-cas échouent. Les lignes thématiques précisent la couverture et recoupent les effectifs du plugin.

| Recette | 3.34.15 Docker | 3.40.15 Docker | 3.44.15 Linux natif |
| --- | --- | --- | --- |
| Modèle, 10 méthodes | 10 / 0 / 0 / 0 | 10 / 0 / 0 / 0 | 10 / 0 / 0 / 0 |
| Plugin, 261 méthodes | **210 / 14 / 0 / 37** | **261 / 0 / 0 / 0** | **261 / 0 / 0 / 0** |
| 11 scripts autonomes hors écran, supplémentaires | 8 / 3 / 0 / 0 | 11 / 0 / 0 / 0 | 11 / 0 / 0 / 0 |
| Projet déplacé, couches et relations | 33/33 et 71/71 | 33/33 et 71/71 | 33/33 et 71/71 |
| Édition et transactions natives PyQGIS, relecture indépendante, 4 méthodes | 4/4 | 4/4 | 4/4 |
| Assistant avec réponses simulées, résolution des photos | Réussis | Réussis | Réussis |
| Fiche avec photos et registre des 100 prestations | Réussis | Réussis | Réussis |
| PDF via worker et dialogue avec fond IGN connecté | 2/2 | 2/2 | 2/2 |
| ZIP installable, contenu et empreinte | Vérifié | Vérifié | Vérifié |
| Sessions, verrou, auteur, déplacement et reconstruction | Réussis | Réussis | Réussis |
| QGIS Desktop, parcours complet de saisie et d’annulation | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 |

Les trois modules PDF natifs (`test_demo_ah_reports`, `test_detailed_report`, `test_synthetic_report`) ont dépassé les 240 secondes de la première passe avec des recettes concurrentes. Leurs reprises complètes aboutissent respectivement à 2/2, 6/6 et 1/1. Pour les deux images, la reprise des six tests détaillés a été complétée par la méthode de vérification des photos avec `pdfimages`. Le rendu supplémentaire des 30 prestations avec photos donne 61 pages dans chaque environnement. En 3.40 et 3.44, la première tentative de cet export a dépassé 360 secondes sous charge et sa reprise a terminé. Les échecs de dialogue X11 avant correction du cookie sont consignés séparément des effectifs du plugin.

Le minimum du manifeste est QGIS 3.44. Sur la 3.34.15, neuf méthodes de `test_capture_lifecycle` et une de `test_patrimony_map_identify` échouent sur l’argument flottant de `QgsRubberBand.setIconSize()`. Les trois recettes autonomes de prévisualisation, d’accrochage et de tracé rencontrent la même exception. L’image 3.34 ne fournit pas `qgis.PyQt.QtMultimedia`. Les 37 méthodes de `test_voice` ne peuvent donc pas être importées et les quatre tests de stabilité échouent dans leurs sous-processus. Les 37 méthodes et les quatre scénarios passent sous 3.40.15. Les contrôles de l’assistant avec réponses simulées s’exécutent indépendamment de la dictée réelle.

Les deux images ne fournissent pas les exécutables Poppler nécessaires à certains contrôles. Les reprises avec les utilitaires de lecture du poste distinguent la génération du PDF de la vérification de son texte, de ses images et de sa pagination. Les deux parcours `report_worker` et `report_dialog_export` demandent explicitement le fond IGN. Leurs premières exécutions isolées du réseau s’arrêtent sur l’indisponibilité du fond. Les colonnes finales prennent en compte les reprises avec accès à la Géoplateforme. Les recettes locales de registre, de fiche et de photos ont leur propre résultat.

Le contrôle de portabilité ouvre le QGZ copié dans un chemin accentué avec espaces, lit les 33 couches SpatiaLite, leurs entités et les deux géométries de tronçon, vérifie la validité des 71 relations ainsi que les widgets contrôlés par la recette. Les couches cartographiques répartissent les 100 prestations en 34 points, 33 lignes et 33 polygones. Les contrôles photo relisent les clés de 215 enregistrements et les chemins des prestations. Le parcours de l’assistant utilise des réponses simulées. Les rapports locaux contrôlent le registre de 100 prestations et le texte de la fiche détaillée. Les tests de capture, d’édition, d’annulation et les comparaisons utilisent des copies indépendantes de la base.

Le ZIP reconstruit dans les trois environnements a la même empreinte SHA-256 que celui de SQLITE-03, `6b6490083dc21cb4c3b5dab7df669ffd600ba0cc528bbedfbbdd14c7354323c7`. Le constructeur vérifie le CRC, le manifeste et chaque contenu. La recette Desktop extrait ce ZIP, initialise le plugin dans une vraie instance QGIS, ouvre ses formulaires natifs et sa table attributaire, édite deux couches du groupe via `iface`, puis relit la base depuis une autre connexion. Cette initialisation explicite permet une sonde sur les versions antérieures au minimum déclaré dans le gestionnaire d’extensions. Xvfb fournit un serveur X11 virtuel aux images. Les autres tests PyQGIS utilisent Qt hors écran.

### Diagnostic de la recette Desktop

La recette de SQLITE-03 fermait les formulaires et appelait `deleteLater()` plusieurs fois dans un seul rappel Python. Sous charge, le premier enregistrement restait lisible depuis la connexion indépendante, mais l’arrêt d’édition se bloquait après le clic sur « Abandonner ». Le délai porté à 600 secondes n’a pas suffi. Sous 3.44.15, la pile du thread principal relevée avec GDB enchaîne `QgsVectorLayerCache::setFullCache`, `QgsCachedFeatureWriterIterator`, `QgsVectorLayer::getFeatures`, le fournisseur SpatiaLite et `QSemaphore::acquire`. Le pool QGIS est configuré par défaut à quatre connexions concurrentes. L’essai qui détruisait globalement les objets différés a une fois validé toutes les assertions puis terminé avec le signal 11. Cette tentative a échoué malgré la persistance correcte des données. La matrice indique l’issue de la recette livrée. [Pool QGIS 3.44.15](https://github.com/qgis/QGIS/blob/final-3_44_15/src/core/qgsconnectionpool.h#L102)

La recette livrée ferme et détruit individuellement chaque fenêtre qu’elle a ouverte avant de passer à la suivante. Elle laisse Qt présenter la boîte de confirmation, actionne le bouton d’abandon, puis relit la valeur précédemment validée depuis une connexion indépendante. La réussite exige aussi la sortie normale du processus Desktop. Deux exécutions natives successives sur des profils neufs ont terminé avec le code 0. Un témoin distinct qui demandait une fermeture à vide une seconde après le démarrage a affiché « Active Tasks » et a été arrêté. Les paramètres du pool, le projet, le plugin et le modèle utilisés sont ceux de la référence. QGIS signale un repli vers son widget de relation « basic » sur certains formulaires. La recette vérifie la présence des widgets de rattachement AH. Les 71 relations sont validées dans le projet et les tests Desktop portent sur les formulaires explicitement ouverts. [Recette Desktop](../plugin/tests/test_ah_sections_desktop.py)

## Anomalies du fournisseur et de la transaction

Les trois exécutions donnent le même couple de FID (1 annoncé, 6 persisté) et le même retour de commit (vrai, digue absente). Le premier écart concerne le fournisseur SpatiaLite et les vues avec déclencheur. Le second concerne la propagation des erreurs du groupe automatique. Aucun changement de modèle ni de fournisseur n’a été nécessaire pour reproduire les deux cas.

1. **FID après INSERT dans une vue.** Le prototype crée une vue jetable avec un déclencheur INSTEAD OF INSERT. La vérification utilise l’UUID nouvellement créé pour chercher le ROWID réel dans la table source depuis une autre connexion. Les trois sources du fournisseur attribuent à la nouvelle entité le résultat de `sqlite3_last_insert_rowid()`. SQLite rétablit la valeur précédente de la connexion à la sortie du déclencheur. La couche peut donc annoncer l’identifiant d’une autre ligne. Le ticket 41672 décrit une mauvaise sélection de FID dans une vue et constitue un cas voisin. [Fournisseur 3.34.15](https://github.com/qgis/QGIS/blob/final-3_34_15/src/providers/spatialite/qgsspatialiteprovider.cpp#L4352) · [3.40.15](https://github.com/qgis/QGIS/blob/final-3_40_15/src/providers/spatialite/qgsspatialiteprovider.cpp#L4297) · [3.44.15](https://github.com/qgis/QGIS/blob/final-3_44_15/src/providers/spatialite/qgsspatialiteprovider.cpp#L4303) · [Sémantique SQLite](https://sqlite.org/c3ref/last_insert_rowid.html) · [QGIS 41672](https://github.com/qgis/QGIS/issues/41672)
2. **Commit de couche et commit du groupe.** L’ajout d’une digue dont le système existe réussit au niveau de la couche. Sa FK différée exige aussi un repère au commit. Les trois implémentations de `QgsTransactionGroup::onBeforeCommitChanges` signalent l’échec par `commitError` et redémarrent la transaction. La méthode appelée sur le signal retourne void. `QgsVectorLayer::commitChanges()` calcule ensuite son booléen à partir du tampon d’édition. La sonde vérifie que la digue est absente dans la seconde connexion et qu’après rollback le contexte est vide et les FK valides. Ce mécanisme relève du groupe automatique QGIS. La recette utilise SpatiaLite, l’extension à d’autres fournisseurs reste une inférence de lecture du code. Le ticket 68414 décrit sous QGIS 4.2.3 un CHECK refusé suivi de sauvegardes perdues avec verrou persistant. Le déclencheur et la séquence de ce ticket diffèrent de la FK différée de Montagny. [Groupe 3.34.15](https://github.com/qgis/QGIS/blob/final-3_34_15/src/core/qgstransactiongroup.cpp#L118) · [3.40.15](https://github.com/qgis/QGIS/blob/final-3_40_15/src/core/qgstransactiongroup.cpp#L119) · [3.44.15](https://github.com/qgis/QGIS/blob/final-3_44_15/src/core/qgstransactiongroup.cpp#L119) · [Retour de la couche](https://github.com/qgis/QGIS/blob/final-3_44_15/src/core/vector/qgsvectorlayer.cpp#L4022) · [QGIS 68414](https://github.com/qgis/QGIS/issues/68414)

## Minimum qualifié et limites

**QGIS 3.44.15 est la plus ancienne version effectivement qualifiée ici pour le plugin tel que distribué sous Linux natif.** C’est la seule installation native de la série 3.44 sur ce poste. La 3.44.0 n’a pas été testée. **QGIS 3.40.15** est la plus ancienne version à réussir les 261 méthodes du plugin et le parcours Desktop avec chargement explicite du ZIP dans une image Linux. Son installation par le gestionnaire d’extensions reste hors du minimum déclaré 3.44. **QGIS 3.34.15** valide le modèle, le projet déplacé et le parcours Desktop exercé, mais les écarts de capture et de voix empêchent de qualifier le plugin complet. Les deux images avertissent à l’ouverture que le projet a été enregistré sous une version plus récente.

Le périmètre démontré couvre le parcours Desktop automatisé (X11 natif ou virtuel selon la colonne), l’intégrité locale et les opérations décrites. L’usage prolongé au-delà de la session mesurée, la dictée réelle et Windows restent à qualifier. Les deux anomalies de persistance reproduites sous WSL restent présentes sur les trois installations Linux. La relecture par UUID et le signal d’erreur du groupe restent nécessaires pour interpréter le résultat d’une écriture.

## Sessions, reproductibilité et performances

La sonde complémentaire reconstruit Montagny deux fois, déplace le projet avec ses photos et ouvre trois fois le QGZ. Chaque ouverture effectue 60 changements de commentaire dans le même groupe natif. La première session est maintenue ouverte au moins une minute. Avant chaque validation, une seconde connexion tente de réserver une écriture et rencontre le verrou attendu. Après validation, cette connexion relit le dernier commentaire et l’auteur, réserve l’écriture à son tour et vérifie que le contexte technique se ferme. Il s’agit d’un essai borné à 180 changements par moteur. Les tests de refus immédiat et différé, d’undo et de rollback complètent cette sonde. [Sonde reproductible](../tests/model/qualifier_sqlite04.py)

Les reconstructions à neuf donnent `30b0f1d4254bc2cc907bb22d5653fafbfd19d22954ebc5021346520ba4e326d6`. Le fichier livré par SQLITE-03 porte `d13eadb477576e9bffc866831b629fe91ee58fcde1785e57f78f2dada65c2afe`. Le catalogue SQL et les valeurs des 48 tables métier concordent dans les deux sens, géométries comprises. Les différences observées portent sur les statistiques SpatiaLite des tables et vues, leurs informations de champs et les entrées de `views_geometry_columns_auth`. Le fichier livré comporte 14 entrées dans cette dernière table, toutes avec `hidden=0`, la reconstruction zéro. Le test d’édition prolongée utilise précisément la reconstruction neuve.

| Environnement et charge | Liste de gestion (ms) | Rapport avec géométries (ms) | Proximité à 300 m (ms) | Trois ouvertures du QGZ (s) |
| --- | ---: | ---: | ---: | --- |
| WSL 3.44.16, référence SQLITE-03 | 0,20 | 98 | 0,66 | 5,7 (une mesure) |
| Linux natif 3.44.15, recettes simultanées | 8,685 | 4 684,383 | 83,992 | 27,168 / 21,729 / 18,062 |
| Docker 3.40.15, recettes simultanées | 12,407 | 3 231,231 | 92,408 | 19,685 / 10,399 / 13,419 |
| Docker 3.34.15, recettes simultanées | 7,745 | 2 649,705 | 43,515 | 11,949 / 15,886 / 10,879 |

Chaque valeur SQL est la médiane de 25 exécutions après une chauffe, résultats entièrement lus. Le point de la sonde est en Lambert-93. La première série partage les quatre processeurs logiques avec les exports PDF et les autres recettes. La pression CPU du noyau dépassait 80 % et la fréquence instantanée relevée était de 800 MHz. Le matériel, la charge et la version de QGIS diffèrent du témoin WSL. Ces temps décrivent l’attente observée sur ce poste et ne permettent pas d’attribuer l’écart au moteur spatial ou à Docker.

La seconde série utilise une copie du fichier distribué. Les processus s’exécutent successivement après les exports et les suites du plugin, sur le même poste qui continue à exécuter ses autres applications.

| Médianes successives (ms) | Liste | Rapport avec géométries | Proximité |
| --- | ---: | ---: | ---: |
| 3.44.15 native | 2,467 | 944,342 | 57,518 |
| 3.40.15 Docker | 1,913 | 946,811 | 11,536 |
| 3.34.15 Docker | 2,078 | 1 268,672 | 35,233 |

Sur le poste natif, la seconde série ramène la requête du rapport de 4,68 s à 0,94 s. Le témoin WSL était à 0,098 s. Une reprise indépendante de la reconstruction et des sessions natives a ouvert le QGZ en 5,311, 2,275 et 2,446 s. La première ouverture est proche des 5,7 s de SQLITE-03. Les deux séries montrent la sensibilité à la charge et au cache.

## Reproduire sur des copies

L’inventaire peut être repris avec les commandes suivantes. La sonde de recette imprime ensuite les versions effectivement chargées dans chaque interpréteur.

```bash
type -a qgis qgis-334 qgis-340 qgis-344
dpkg-query -W qgis qgis-providers python3-qgis libsqlite3-mod-spatialite
snap list qgis
command -v flatpak && flatpak list --app
docker image ls --no-trunc
docker ps -a --format '{{.Image}} {{.Names}} {{.Status}}'
```

Depuis la racine du dépôt, avec une destination neuve propre à chaque runtime, préparer les copies depuis le commit de qualification pour inclure la sonde. Les sorties restent sous `audits/`. Sous Linux natif, exécuter ensuite dans la copie les commandes suivantes.

```bash
mkdir -p audits/recette04
git archive HEAD | tar -x -C audits/recette04
cd audits/recette04
export PYTHONPATH="$PWD:$PWD/plugin:$PWD/plugin/tests"
export QT_QPA_PLATFORM=offscreen DEMO_AH_PDFS=1
export QGIS_CUSTOM_CONFIG_PATH="$PWD/audits/profil"
export XDG_CONFIG_HOME="$PWD/audits/config" XDG_DATA_HOME="$PWD/audits/data"
export XDG_CACHE_HOME="$PWD/audits/cache"
/usr/bin/python3 plugin/tools/build_plugin.py
/usr/bin/python3 tests/model/test_spatialite.py -v
for t in plugin/tests/test_*.py; do
  case "$t" in *test_ah_sections_desktop.py) continue ;; esac
  if grep -Eq '^    def test_' "$t"; then
    /usr/bin/python3 -m unittest discover -s plugin/tests -p "${t##*/}" -v || echo "Échec $t"
  else
    /usr/bin/python3 "$t" || echo "Échec $t"
  fi
done
/usr/bin/python3 tests/model/qualifier_sqlite04.py
/usr/bin/python3 tests/model/qualifier_sqlite04.py --performances
env -u QGIS_CUSTOM_CONFIG_PATH QT_QPA_PLATFORM=xcb GEMAPI_DESKTOP_TIMEOUT=600 \
  /usr/bin/python3 plugin/tests/test_ah_sections_desktop.py
```

Pour chaque image, monter uniquement sa copie sous `/work`, utiliser le Python de l’image et conserver les mêmes chemins relatifs. Exemple de sonde de persistance sur l’une des deux images déjà présentes. Remplacer le tag par `3.34.15` pour l’autre copie.

```bash
docker run --rm --pull=never --network none --user "$(id -u):$(id -g)" \
  -v "$PWD:/work" -w /work -e HOME=/work/audits/home \
  -e PYTHONPATH=/work:/work/plugin:/work/plugin/tests -e QT_QPA_PLATFORM=offscreen \
  --entrypoint /usr/bin/python3 local/qgis-desktop:3.40.15 \
  -m unittest discover -s plugin/tests -p test_mod_geom_project.py -v
```

Les outils `pdftotext`, `pdfinfo` et `pdfimages` d’Ubuntu ont été montés en lecture seule sous `/usr/local/bin` pour les contrôles PDF supplémentaires dans les images. Pour le parcours Desktop conteneurisé, démarrer Xvfb avec `xvfb-run -a` sur l’hôte, transmettre DISPLAY, donner au conteneur le nom d’hôte du serveur X (`--hostname "$(hostname)"`) pour faire correspondre le cookie local, monter son socket `/tmp/.X11-unix/Xn` et son fichier XAUTHORITY en lecture seule, fixer `QT_QPA_PLATFORM=xcb`, `QT_X11_NO_MITSHM=1` et exécuter la même recette Desktop. Chaque processus utilise son propre profil. Pour les deux recettes IGN, autoriser le réseau du conteneur et exécuter `plugin/tests/test_report_worker.py` puis `plugin/tests/test_report_dialog_export.py` avec le même interpréteur. La dictée et les appels réels au service IA sortent du périmètre des simulations. Les mesures du témoin WSL proviennent de SQLITE-03.

Exemple Desktop conteneurisé depuis la copie de recette, avec authentification limitée au serveur Xvfb éphémère. Le nom de l’image peut être remplacé par le tag 3.34.15.

```bash
mkdir -p audits/home-desktop
xvfb-run -a -s '-screen 0 1280x900x24 -nolisten tcp' bash -c '
  n=${DISPLAY#:}
  docker run --rm --pull=never --network none --hostname "$(hostname)" \
    --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
    -v "/tmp/.X11-unix/X$n:/tmp/.X11-unix/X$n:ro" -v "$XAUTHORITY:/tmp/desktop-auth:ro" \
    -v "$PWD:/work" -w /work -e DISPLAY -e XAUTHORITY=/tmp/desktop-auth \
    -e QT_QPA_PLATFORM=xcb -e QT_X11_NO_MITSHM=1 -e HOME=/work/audits/home-desktop \
    -e GEMAPI_DESKTOP_TIMEOUT=600 --entrypoint /usr/bin/python3 \
    local/qgis-desktop:3.40.15 plugin/tests/test_ah_sections_desktop.py'
```
