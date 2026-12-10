# GEMAPI-SURVEILLANCE-01 — Module Surveillance 0.9.10

La version **0.9.10** de development propose les modules Prestations et Surveillance dans la même extension. Le modèle reste **904**. La base Montagny canonique, ses identités, ses données et les cinq JPEG sont conservés. Le ZIP est une **distribution de recette Windows** ; la construction canonique Linux et la recette interactive humaine restent à effectuer.

## Parcours livrés

L’accueil conserve ses boutons Prestations, rapports et assistant et ajoute **Surveillance du patrimoine**, sans icône supplémentaire dans la barre QGIS. La gestion du projet, des bases et de la démonstration demeure commune.

Le module permet de signaler un désordre, de modifier ses caractéristiques ou sa localisation, de consigner une nouvelle observation sur ce même désordre, de corriger une observation et d’y ajouter des photographies. **Consigner une visite** crée une observation directement sur un patrimoine, sans désordre fictif ni géométrie d’observation.

Les listes proposent les désordres ou les observations, avec recherche par désignation et filtre facultatif sur leur parent direct. Elles affichent cent résultats par page ; les identités sont des couples famille–UUID, indépendants des représentations géométriques. Le filtre direct est nommé explicitement. Les fiches enrichies restent accessibles pour consulter les relations, l’historique et les galeries.

Le signalement utilise des onglets : patrimoine et caractéristiques, localisation, observation initiale facultative, photographies à ajouter. Le formulaire de l’observation est partagé avec celui des visites et des corrections. L’urgence appartient uniquement à l’observation, avec **Indéfini / RefUrgence:99** par défaut. Les dates ont un calendrier ; les dates facultatives disposent d’une case « Renseignée ». Les commentaires, suites et évolutions sont multilignes. Les types de désordres sont filtrés par la catégorie réelle du référentiel ; les types sans catégorie restent disponibles et les valeurs anciennes incohérentes sont signalées, sans correction silencieuse.

Une seule fiche de saisie Surveillance est active à la fois. La liste de recherche et la fiche native d’origine s’effacent pendant cette saisie pour laisser accès à la carte, puis reviennent à sa fermeture si le contexte est toujours valide. Le bouton principal de l’extension permet de retrouver la saisie en cours.

Le rattachement ne présente que famille et objet. Les douze parents des désordres et les treize possibilités des observations proviennent des contrats existants et sont confrontés aux FK physiques dans les tests. Un changement de famille vide le choix d’objet ; les autres FK sont remises à NULL lors de l’écriture. Les objets ne sont jamais choisis par proximité. Le contexte utilise `patrimoine.py` et les désignations du modèle 904. Les listes de parents sont limitées par famille et recherche, avec chargement supplémentaire explicite.

Les actions enregistrées par l’extension permettent de démarrer depuis la carte. Les fiches patrimoniales proposent également des boutons de suivi, et les listes relationnelles réutilisent le même parcours avec parent prérempli. Les 61 anciennes actions Python de suivi ont été retirées du gabarit et du QGZ : les nouvelles actions ne nécessitent aucune modification des paramètres de sécurité. Les autres actions spécialisées historiques ne sont pas refondues.

## Capture, consultation et rafraîchissement

La capture réutilise `GeometryCapture`, la transformation du SCR d’affichage vers le SCR de stockage et `append_geometry_part` de `digitize.py`. Points, lignes, surfaces et géométries multiples restent explicites. Le dessin utilise les réglages QGIS d’accrochage et de tracé. Échap conserve la géométrie précédente. Une saisie de coordonnées X Y, un sommet par ligne, utilise le même validateur et la même transformation. Une modification exclusivement attributaire n’écrit pas les colonnes géométriques.

L’historique utilise `feature_details.history` ; la lecture de la dernière observation est partagée avec ce composant. Son urgence est présentée comme celle de cette observation. La galerie et la visionneuse sont celles de `photo_gallery.py`, paginées par douze images. La saisie charge seulement la miniature du fichier sélectionné. Les photographies existantes gardent leur accès à leur fiche propre ; leur modification et leur suppression éventuelle suivent les révisions et confirmations existantes. Aucun retrait d’association ne supprime automatiquement un fichier image.

Après validation, seules les couches Désordres, Observations et Photos concernées sont rechargées. Les composants de relations, historiques, galeries et synthèses déjà ouverts sont invités à relire les données validées. Les attributs en cours de saisie ne sont pas remplacés par ces actualisations. Les formulaires natifs et les transactions QGIS demeurent disponibles.

## Composants et garanties d’écriture

- `surveillance.py` : accueil, parcours de saisie, actions enregistrées, protection du contexte et actualisation des composants existants.
- `surveillance_widgets.py` : sélecteur commun, attributs issus des champs et nomenclatures existants, dates et liste des photos en attente.
- `surveillance_data.py` : contrôles de rattachement, révisions et opération combinée ; réutilisation de `transaction`, `insert` et `physical_values`.
- `surveillance_media.py` : import des originaux, empreintes, compensation et examen des lots interrompus.
- `suivi.ouvrir` : point d’entrée historique redirigé vers le module pour désordres et observations ; les outils des métadonnées photographiques restent disponibles.

Le service réserve l’écriture avec `BEGIN IMMEDIATE`, utilise le contexte d’auteur existant et laisse les déclencheurs assurer révisions et traçabilité. Désordre, observation initiale et lignes photographiques sont enregistrés dans une seule transaction. Une erreur de référence ou d’insertion annule toutes ces lignes. Une modification exige l’UUID et la révision lus à l’ouverture ; un conflit refuse l’écrasement. Les enregistrements successifs d’observations possèdent des UUID distincts et ne remplacent pas le désordre.

Avant toute écriture spécialisée, les sessions d’édition natives de la même base doivent être terminées par l’utilisateur. Le module ne les valide ni ne les annule. Le changement de projet, de couche, de source ou d’identité du fichier rend la fiche périmée. À la désactivation de l’extension ou à la fermeture du projet, un brouillon reste lisible à l’écran avec l’écriture désactivée ; il n’est pas automatiquement transféré à une nouvelle base. Ce brouillon n’est pas un enregistrement durable : copier les informations utiles avant de fermer sa fenêtre.

## Transaction des médias et interruptions

Les fichiers externes sont validés avec le lecteur d’images Qt. Les originaux restent inchangés, sans compression ni conversion. Chaque opération crée exclusivement son propre dossier `photos/surveillance-UUID/` et des fichiers nommés par UUID, avec une extension correspondant au format. Les références inscrites sont relatives au projet. Une collision de dossier ou de fichier est refusée ; aucun fichier préexistant n’est écrasé.

Avant les copies, le lot écrit `pending.json`, contenant les noms relatifs et empreintes des fichiers attendus. Journal et fichiers sont vidés vers le système avec `fsync`. Les copies sont préparées avant l’insertion SQL ; aucune copie n’est effectuée lors d’une simple sélection ou annulation du formulaire. Après commit, le journal est retiré. Un échec de retrait du journal ne transforme pas un commit réussi en échec métier.

En cas d’erreur maîtrisée, la transaction SQL est annulée. La compensation vérifie les références photographiques et retire seulement les fichiers créés par ce lot qui ne sont pas référencés. Les fichiers sources, partagés ou préexistants sont conservés. Si le contrôle des références ou le nettoyage échoue, le journal demeure.

**SQLite ne rend pas les copies de fichiers atomiques.** Une interruption brutale peut laisser un lot préparé sans lignes SQL, un journal après un commit réussi, un fichier partiel ou un dossier vide créé avant le journal. Le module signale les journaux présents et propose **Examiner les imports interrompus**, avec confirmation explicite. Sous réservation d’écriture SQLite, il conserve les fichiers référencés et retire seulement les copies intactes non référencées. Un fichier modifié, incomplet, un journal invalide ou un chemin ambigu est conservé pour examen manuel. Aucune suppression récursive n’est employée. La résistance à une panne matérielle du stockage, la synchronisation de répertoires et les modifications simultanées par des programmes extérieurs ne sont pas garanties par cette procédure.

## Qualification exécutée

Windows, QGIS Desktop **3.44.13**, Python **3.12.13**, SQLite **3.53.4**, SpatiaLite **5.1.0**. Commandes lancées avec cmd.exe. Données fictives de Montagny et copies sous `audits/` ; aucune donnée professionnelle.

Les tests automatisés contrôlent depuis une connexion indépendante les douze et treize rattachements, leur exclusivité, les six types géométriques, les modifications attributaires et géométriques, les changements de parent, les révisions concurrentes, les observations successives et les visites directes. Ils simulent un échec SQL combiné, un échec de copie, une source absente ou illisible, une collision, des interruptions avant et après commit, ainsi qu’un fichier modifié et une référence partagée. Les lignes et les fichiers sont contrôlés après chaque scénario. Les tests de capture, d’accrochage, de tracé, de cycle de vie, de rapports, de fiches et d’accueil sont réutilisés. [Résultats ciblés](recette-surveillance-01/tests.txt).

**61 tests ciblés réussis**, puis **un test complémentaire de déplacement réussi** : les nouvelles références sont relues dans la base déplacée et les images sont ouvertes par le résolveur et la miniature de la galerie réelle. Le contrôle d’installation confirme 67 couches, 184 relations, 49 tables métier inchangées, la création et l’ouverture d’une base vierge et le déchargement. Le contrôle de mise à jour 0.9.9 → 0.9.10 vérifie trois rechargements, les baux de démonstration temporaire et la reprise après interruption. [Installation](recette-surveillance-01/installation.json). Les lanceurs de ces deux tests émettent un `ResourceWarning` de sous-processus avant leur contrôle différé de fermeture ; les contrôles finaux réussissent.

Le banc de distribution existant crée des projets vierges dans **EPSG:2154 et EPSG:3942 à 3950**, vérifie les couches et les 184 relations, puis enregistre un désordre et son observation après transformation depuis EPSG:4326. Les écritures sont relues séparément. Il contrôle aussi la reproductibilité du ZIP Windows, l’identité de Montagny et des JPEG, et le PDF des vingt références volontairement absentes. Les 169 avertissements d’extraction PDF déjà connus restent présents ; aucun changement du moteur PDF n’est introduit. [Distribution](recette-surveillance-01/distribution.json).

Le parcours graphique automatisé installe le ZIP dans un profil vierge et utilise la politique Python habituelle. Il capture réellement sur le canevas avec SCR d’affichage différent, enregistre un désordre et trois photos, ajoute une seconde observation au même désordre, corrige la première et ajoute une quatrième photo, puis consigne une visite directe. Il vérifie annulation, refus d’un parent absent et blocage pendant une édition native. Les entrées par fiche et relation, la correction des métadonnées d’une photo, l’ajout d’une partie, la capture linéaire et surfacique et Échap sont exercés. Désactivation/réactivation passent par le gestionnaire QGIS, avec une nouvelle instance et sans doublon d’actions. **Zéro demande Python observée.** La fermeture suit l’action normale QGIS.

Un premier essai du banc appelait directement `unload` puis `initGui` sur la même instance ; sa fermeture a échoué avec code 3. Le banc utilise désormais le cycle réel de désactivation et réactivation de QGIS et laisse terminer les événements Qt avant la fermeture. Les passages corrigés se ferment normalement. Cette correction du banc ne constitue pas une refonte du plugin.

Ces essais sont une **recette graphique automatisée**, pas une validation interactive humaine. [Parcours et mesures Montagny](recette-surveillance-01/desktop.json) · [Copie avec charge fictive](recette-surveillance-01/volume.json).

## Interfaces réelles et performances

[Accueil](recette-surveillance-01/accueil.png) · [Surveillance](recette-surveillance-01/surveillance.png) · [Sélection du patrimoine](recette-surveillance-01/selection-patrimoine.png) · [Signalement](recette-surveillance-01/signalement.png) · [Capture sur la carte](recette-surveillance-01/capture-geometrique.png).

[Observation initiale](recette-surveillance-01/observation-initiale.png) · [Photos multiples](recette-surveillance-01/photographies-multiples.png) · [Observer un désordre existant](recette-surveillance-01/observer-desordre-existant.png) · [Visite directe](recette-surveillance-01/visite-directe.png) · [Historique actualisé](recette-surveillance-01/historique-actualise.png) · [Galerie actualisée](recette-surveillance-01/galerie-actualisee.png) · [Entrées depuis une fiche](recette-surveillance-01/fiche-patrimoine-entrees.png).

Les mesures brutes distinguent ouverture du module, chargement des patrimoines, ouverture du formulaire, préparation photographique, enregistrement combiné, sélection et actualisation de l’historique. Chaque valeur correspond à un passage mesuré sur machine partagée ; elle ne constitue pas une garantie de temps maximal. Le scénario de charge ajoute 3 000 désordres et 5 000 observations uniquement dans une copie. Les historiques et listes restent paginés ; aucune galerie globale n’est chargée.

| Opération mesurée | Montagny (ms) | Copie enrichie (ms) |
|---|---:|---:|
| Ouverture du module | 702,3 | 143,5 |
| Chargement des patrimoines | 89,0 | 89,6 |
| Construction du formulaire | 471,5 | 275,7 |
| Préparation de trois photographies | 866,2 | 69,7 |
| Enregistrement combiné et rafraîchissement | 354,4 | 293,6 |
| Sélection des désordres | 31,9 | 55,3 |
| Actualisation du petit historique créé | 1,8 | 1,6 |

Le calcul et la production HTML de la première page d’un historique de 5 000 observations prennent **8,9 ms** dans la copie enrichie. Ce chiffre n’inclut pas le rendu Qt. Les mesures d’ouverture s’arrêtent au retour de la méthode ; elles n’incluent pas nécessairement le dernier rafraîchissement du gestionnaire de fenêtres. Les écarts entre les deux passages reflètent notamment les caches et la charge concurrente de la machine ; ils ne démontrent pas une accélération avec le volume.

Les captures ont été inspectées visuellement : champs, texte, miniatures portrait et paysage et liens restent visibles dans les fenêtres de recette. La capture cartographique conserve un avertissement QGIS d’échec de téléchargement de la police Open Sans : le profil de test bloque volontairement le réseau. Cet avertissement n’est pas une autorisation Python et n’a pas bloqué les opérations.

## Distribution, limites et suite

Le gabarit `demo/projet/montagny.qgs.in`, le QGZ distribué, les ressources du constructeur et le ZIP sont actualisés ensemble. La modification du gabarit retire les anciennes actions de suivi ; elle ne modifie pas les formulaires métier, leurs champs ni la structure de la base. Les fonctions de Prestations, leurs deux photos, leurs géométries historiques et leurs rapports restent inchangés. Le prototype QField reste inchangé.

Reproduction : environnement Python QGIS, `plugin/` et `plugin/tests/` dans PYTHONPATH. Les tests ciblés utilisent `python -m unittest test_surveillance test_record test_digitize_trace test_digitize_snapping test_capture_lifecycle test_report_scope_904 test_report_data test_report_dialog_export test_feature_details test_photo_paths test_home_layout`. Le banc graphique est `plugin/tests/qualifier_surveillance_01.py ZIP SORTIE_NEUVE --qgis EXECUTABLE_QGIS`, avec `--volume` pour la copie enrichie. Le banc de distribution est `plugin/tests/qualifier_distribution_03.py SORTIE_NEUVE --surveillance`.

Construire la recette par `python plugin/tools/build_plugin.py --reference-demo dist`. Sous Linux, reprendre les mêmes sources depuis un clone propre, construire la distribution canonique, extraire le ZIP dans un profil vierge et rejouer les parcours. Cette étape Linux n’a pas été exécutée dans le présent chantier. L’audio matériel Windows reste une réserve connue, hors périmètre. La validation humaine doit notamment apprécier la sélection patrimoniale, les champs de nomenclature, les transitions entre localisation et observation et la saisie des commentaires photographiques.

Ubuntu 24.04 est présent sous WSL, mais aucun exécutable QGIS n’est installé à `/usr/bin/qgis` ; cet environnement n’a pas été utilisé pour revendiquer une construction canonique. Le [ZIP 0.9.10 de recette Windows](https://github.com/jln-codes/gemapi-qgis/blob/465d5a549271d4862dc934937be1a1556dced75c/dist/gemapi-qgis-0.9.10.zip) réutilise la base canonique existante. Les [empreintes et contrôles de conservation](recette-surveillance-01/integrite.json) prouvent également que le QGZ ne change, sémantiquement, que par le retrait des 61 actions de suivi. Après les parcours graphiques, une ligne vide finale a été retirée de l’aide Markdown : la [comparaison exhaustive des entrées ZIP](recette-surveillance-01/archive-finale.json) confirme que tous les autres fichiers sont identiques. Les mesures graphiques conservent l’empreinte de l’archive effectivement testée ; le contrôle de reproductibilité porte sur le ZIP livré.

Départ : development `f759a38`. Publication sur development uniquement. Main et legacy sont conservées ; AGENTS.md est modifié uniquement dans son contexte. Aucun fichier gemapi-app n’est modifié. Les données de qualification ne sont pas incorporées à Montagny.

Les contrats réutilisables sur mobile sont : identité famille–UUID, rattachement exclusif, distinction désordre/observation/visite, observations successives, photographies multiples relatives, révision et transaction combinée. Les composants Qt ne sont pas imposés à QField. La suite est **RAPPORTS-01B**, avec étude prioritaire du [générateur de fiches de désordres de gemapi-app](https://github.com/jln-codes/gemapi-app/blob/development/webapp/backend/gemapi_webapp/desordre_pdf.py), puis QFIELD-02, QFIELD-03 et IMPORT-01. Aucun de ces lots n’est commencé et aucun générateur PDF de surveillance n’est livré ici.
