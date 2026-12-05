# GEMAPI-QGIS-DIST-01 — Stabilisation et distribution autonome

La distribution part du commit `9e72f44302bd1a09291c356950505eb379e032e1` de `gemapi-qgis-sqlite-04`. Elle associe l’extension **GEMAPI-App 0.8.9**, le modèle **SpatiaLite v0.8.0** et le projet Montagny. Le minimum déclaré par l’extension est **QGIS 3.44**. La recette de cette livraison porte sur **QGIS Desktop 3.44.15 Solothurn, Ubuntu Linux natif, X11**. Le support Windows attend une qualification sur poste réel. [Qualification multi-versions](GEMAPI-QGIS-SQLITE-04.md)

## Archives distribuées

| Livrable | Octets | SHA-256 |
| --- | ---: | --- |
| [Extension QGIS](../dist/gemapi-app-0.8.9.zip) | 1 375 084 | `f097f4d941008d6ea4a4419d6d94f381f587775a3f7fcc5e46c5b45f9a2d3180` |
| [Démonstration Montagny](../dist/montagny-spatialite-v0.8.0.zip) | 12 153 055 | `57a93650ec6d94a6d82e9aba905acb58ac919c715b96ee6a61820e46795773b5` |

Deux constructions indépendantes dans des dossiers distincts ont produit les mêmes octets pour chaque ZIP. Le premier contient le paquet `gemapi_app/` issu du manifeste de l’extension avec sa licence GPL. Le second regroupe sous `Montagny/` le QGZ, la base reconstruite, 220 JPEG référencés, la licence du socle, les notices et les sources géographiques. Le plugin prend le fichier privé de clé Mistral dans la configuration explicite du profil ou de l’environnement. [Installation, sauvegarde et déplacement](../plugin/README.md)

## Base et contenu

La base a été produite à neuf avec `model.spatialite.generer.build(..., demo=True)`. Son empreinte est `30b0f1d4254bc2cc907bb22d5653fafbfd19d22954ebc5021346520ba4e326d6`. Le catalogue SQL et les valeurs des 48 tables comparées dans les deux sens correspondent à la base de référence, y compris les UUID et les octets géométriques. Le fichier porte l’identifiant d’application 1195724097 et la version de schéma 800. Les tables de métadonnées spatiales des couches, des vues et des systèmes de coordonnées concordent. Les statistiques techniques de la copie de travail de SQLITE-03 et leur différence avec une base neuve sont décrites dans SQLITE-04.

Le contrôle sur l’archive extraite valide `integrity_check`, l’absence de violations de clés étrangères et de contexte d’écriture résiduel, les 22 colonnes géométriques XY en EPSG:2154, les géométries renseignées, les 17 index spatiaux et les 14 vues spatiales déclarées en lecture seule. La démo conserve les deux géométries des tronçons. Les contrôles Desktop relisent les chemins des 215 enregistrements photographiques et des photos de prestations depuis leur nouvel emplacement.

La liste des membres, leurs CRC, leurs noms et le contenu du QGZ imbriqué ont été vérifiés. Les 33 couches métier pointent sur `./montagny.sqlite`. Le seul autre fournisseur du projet charge les tuiles publiques OSM. Les JPEG, le QGZ et les notices sont identiques aux sources de démonstration et les JPEG ne contiennent aucune balise EXIF. La comparaison des données au témoin fictif et le manifeste fermé excluent le lot métier CABBALR. Les limites communales et le fond cartographique ont une provenance géographique publique indiquée dans les notices. La vérification recherche aussi les marqueurs de chemins locaux et d’identifiants privés dans les archives. Le démarrage sur une extraction extérieure au clone complète ces contrôles. [Vérificateur](../tests/model/verifier_distribution.py)

## Édition et retour utilisateur

Le plugin écoute `QgsTransactionGroup.commitError` sur le groupe de la base active et affiche le refus en niveau critique. L’invalidation du cache après une notification de couche ne déclenche aucun message de succès. Les messages des sections AH désignent la base locale. Le schéma, les contraintes d’intégrité et le stockage des photos restent ceux de la référence.

Sur le ZIP installé, un ajout natif de digue rattachée à un système valide mais dépourvue de repère est accepté par le tampon. L’action **Enregistrer les modifications** déclenche ensuite la FK différée. Pour chacun des deux refus, la recette a reçu un signal `commitError`, observé les messages critiques de QGIS (« Transaction ») et du plugin, et contrôlé au premier plan **GEMAPI-App — Enregistrement du groupe refusé** avec le détail `FOREIGN KEY constraint failed`. Aucun message de niveau succès n’a été ajouté pendant ces refus. Entre les essais, le premier message a été acquitté pour distinguer les deux notifications.

Les couches digues et systèmes restent éditables et la digue refusée reste visible dans la session. Une connexion indépendante ouverte en lecture seule confirme son absence dans le fichier. Au premier essai, le retrait de cette insertion du tampon puis l’enregistrement d’un commentaire valide sur le système ont réussi dans la même session, avec l’auteur attendu. Au second, l’abandon du groupe a fermé l’édition et conservé le commentaire précédemment validé. Après chaque opération, la seconde connexion a retrouvé des FK valides et un contexte d’écriture vide. Le scénario initial de la recette vérifie aussi l’abandon par le dialogue natif après une modification de formulaire.

### Endurance des formulaires et limite du profil d’usine

Le test alterne les formulaires natifs `ah_ouvrage`, `prestations-points` et `prestations_fiches`. Chaque fenêtre est affichée, fermée individuellement et détruite. La recette rend la main à la boucle d’événements Desktop avant d’ouvrir la suivante.

| Profil Linux 3.44.15 | Résultat observé |
| --- | --- |
| Réglage d’usine, 4 connexions, après édition | Les deux refus, le réessai et l’abandon aboutissent. L’endurance échoue dès les premiers formulaires. |
| Profil dédié, 16 connexions, deux essais avec destruction forcée par le harnais | 36/36 en 533,4 s puis 36/36 en 429,1 s. Le premier essai a attendu la confirmation de sortie. Le deuxième a échoué à l’arrêt de QGIS sur le signal 11. |
| Profil dédié, 16 connexions, fermeture gérée par Qt et attente du signal de destruction | **36/36 en 525,0 s (8 min 45 s)**. Les deux refus de commit, le réessai, l’abandon et la sortie normale du processus Desktop (code 0) ont été vérifiés dans la même session. |

À quatre connexions, le parcours a attendu dans `iface.getFeatureForm` sur `prestations-points`, y compris après fermeture explicite du curseur de sélection. Une série sur les tables métier a aussi atteint la limite de 800 secondes sur `digues`. Un essai modal a rencontré le blocage sur `prestations_fiches`. Le témoin sans édition préalable a été interrompu par SIGTERM au deuxième formulaire et n’est pas compté comme une réussite.

Ce résultat établit l’effet du réglage sur le parcours testé. Il est cohérent avec l’attente dans le pool du fournisseur capturée dans SQLITE-04. Il ne garantit pas que toute attente de formulaire dans QGIS ait cette cause. La distribution conserve le profil choisi par l’utilisateur. Le réglage testé et sa remise à la valeur d’usine sont documentés pour un profil dédié. [Configuration du profil](../plugin/README.md#formulaires-natifs-successifs-sous-linux)

Après les 36 fermetures de la deuxième série, QGIS a confirmé la sortie du projet temporaire puis a terminé sur le signal 11. Le harnais a bien classé cette exécution en échec malgré la réussite préalable des assertions métier. Une nouvelle connexion à la copie après le signal a retrouvé `integrity_check=ok`, zéro violation de FK, zéro contexte d’écriture, le commentaire du réessai et aucune des digues refusées.

La pile du processus natif montre un fil secondaire dans `QgsExpression::evaluate` et `QgsExpressionFunction::run` au moment du premier signal, puis le gestionnaire de plantage de QGIS. Cette observation situe le défaut pendant l’arrêt de Desktop. Elle ne permet pas de l’attribuer au fournisseur SpatiaLite. La dernière version du test demande à Qt de détruire chaque fenêtre à sa fermeture et attend le signal `destroyed` avant d’ouvrir la suivante.

Les deux anomalies du fournisseur et de QGIS persistent dans le périmètre décrit par SQLITE-04. Une insertion dans une vue spatiale typée peut annoncer un FID différent du ROWID réel. Les vues cartographiques du projet restent donc en consultation. Le booléen de commit d’une couche peut aussi être vrai quand la transaction du groupe a été refusée. La seconde connexion tranche sur la persistance. [Sondes de persistance](../plugin/tests/test_mod_geom_project.py)

## Recette Linux

Les suites utilisent des copies issues des deux ZIP, le Python de QGIS et des configurations Qt/QGIS isolées. Les modules du plugin sont lancés fichier par fichier pour isoler leur état Qt. `DEMO_AH_PDFS=1` active la recette explicite des PDF. Le parcours Desktop extrait les deux archives dans un dossier temporaire à l’extérieur du dépôt, place le plugin dans le répertoire standard d’un profil vierge, l’active dans ce profil et ouvre le QGZ déplacé. QGIS charge lui-même l’extension. Le test vérifie l’origine du module chargé. Comme dans SQLITE-04, le rendu continu du canevas est suspendu pendant la manipulation des formulaires. L’assistant est testé avec réponses simulées. Les chemins de développement et les variables de remplacement des photos et du projet sont retirés de l’environnement du processus.

| Suite exécutée sur les ressources extraites | Réussis | Échoués | Ignorés |
| --- | ---: | ---: | ---: |
| Modèle SpatiaLite | 10 | 0 | 0 |
| Plugin, 34 modules unittest | 261 | 0 | 0 |

Le parcours Desktop d’édition sur profil d’usine s’est terminé avec le code 0. À la sortie, QGIS a demandé confirmation pour les couches qu’il classe comme temporaires dans le dossier d’extraction de la recette. Les premiers essais attendaient sur cette boîte après la dernière assertion. Le harnais acquitte désormais cette confirmation après les contrôles de persistance. Le dialogue et ses deux boutons ont été identifiés dans le code de la version testée. QGIS signale également un repli vers son widget de relation « basic » sur certains formulaires, déjà observé dans SQLITE-04. [Code QGIS 3.44.15, contrôle des couches temporaires](https://github.com/qgis/QGIS/blob/final-3_44_15/src/app/qgisapp.cpp#L13669-L13703)

La première exécution de `test_watercourse_labels` signalait deux fichiers témoins absents de l’environnement de tests. La reprise complète de ce module a réussi après extraction, dans le seul dossier de recette, du QGZ et du GeoPackage de cours d’eau historiques de CABBALR. Le test ouvre ces témoins en lecture seule. Le ZIP Montagny et le profil utilisateur n’en contiennent aucun.

## Reproduction

Depuis la racine du dépôt, utiliser le Python de QGIS équipé de SpatiaLite. La construction de contrôle peut utiliser un dossier neuf sous `audits/` pour comparer les résultats aux ZIP livrés.

```bash
/usr/bin/python3 plugin/tools/build_plugin.py --distribution audits/distribution
sha256sum dist/*.zip audits/distribution/*.zip
export PYTHONPATH="$PWD:$PWD/plugin:$PWD/plugin/tests"
QT_QPA_PLATFORM=offscreen /usr/bin/python3 tests/model/verifier_distribution.py dist
QT_QPA_PLATFORM=xcb GEMAPI_DESKTOP_TIMEOUT=800 /usr/bin/python3 plugin/tests/test_ah_sections_desktop.py --distribution dist --transactions-seules
QT_QPA_PLATFORM=xcb GEMAPI_DESKTOP_TIMEOUT=1600 /usr/bin/python3 plugin/tests/test_ah_sections_desktop.py --distribution dist --connexions 16
```

Pour reproduire le blocage sur le réglage d’usine après deux refus, lancer la commande Desktop avec `--distribution dist` seul et conserver le délai de 800 secondes. Pour isoler l’endurance dès l’ouverture du projet, ajouter `--formulaires-seuls` à la commande Desktop. Pour choisir les tables de l’essai, utiliser par exemple `--formulaires ah_ouvrage digues "Systèmes d’endiguement"`. L’option `--connexions 16` permet de répéter le parcours avec cette limite dans le seul profil temporaire. Le test affiche la limite effectivement chargée par QGIS.

Pour exécuter les suites sur le contenu des ZIP, préparer une destination neuve. Le projet et les modules d’extension utilisés dans cette copie proviennent des deux archives. Les sources auxiliaires servent au générateur et au harnais de tests.

```bash
work=$(mktemp -d "$PWD/audits/dist01-recette-XXXXXX")
mkdir -p "$work/audits"
git archive HEAD plugin/tests plugin/tools tests model demo/data demo/sql demo/gpkg gemapi tools \
  cabbalr/gpkg/cours_eau.gpkg cabbalr/prestations_cabbalr.qgz | tar -x -C "$work"
unzip -q dist/gemapi-app-0.8.9.zip -d "$work/plugin"
unzip -q dist/montagny-spatialite-v0.8.0.zip -d "$work"
cp -a "$work/Montagny/." "$work/demo/"
cd "$work"
export PYTHONPATH="$PWD:$PWD/plugin:$PWD/plugin/tests"
export QT_QPA_PLATFORM=offscreen DEMO_AH_PDFS=1
export QGIS_CUSTOM_CONFIG_PATH="$PWD/audits/profil" XDG_CONFIG_HOME="$PWD/audits/config"
export XDG_DATA_HOME="$PWD/audits/data" XDG_CACHE_HOME="$PWD/audits/cache"
/usr/bin/python3 tests/model/test_spatialite.py -v
for t in plugin/tests/test_*.py; do
  if grep -q '^    def test_' "$t"; then
    /usr/bin/python3 -m unittest discover -s plugin/tests -p "${t##*/}" -v || exit 1
  fi
done
```
