# GEMAPI-SQLITE-INTEGRITE-01 — Qualification transactionnelle sous WSL

**Verdict du 14 décembre 2026 — favorable sous conditions.** L’environnement WSL2 testé avec le SQLite système **3.45.1** est qualifié pour construire une base 913 par le chemin contrôlé décrit ci-dessous. Le constructeur MIG-SQLITE-07C reste à réaliser et à qualifier sur lots fictifs. L’écriture SQL native avec SQLite **3.53.4 reste non qualifiée**, y compris sous Linux. La réserve Windows reste ouverte. Aucune migration professionnelle n’a été engagée.

## Référence et périmètre

Le dépôt local était sur `main` à `29a9891` (906). Après passage à `development`, HEAD, `origin/development` et la référence distante vérifiée concordent à `c529c19a7e330d3fe9f0f3768d8c782677e1ca55`. Le [contrat 913](historique.md) et le [rapport précédent](historique.md) portent sur le candidat Desktop 0.9.29. La CI antérieure et les parcours QGIS de cette livraison restent distincts de cette qualification WSL.

La réserve précédente concernait le `COMMIT` natif après report global puis désactivation, déjà observé sur le schéma 912. Les essais suivants utilisent uniquement des bases fictives locales. Aucun changement de schéma, de code applicatif, de test existant ou de distribution. Aucun essai Windows, parcours graphique ou recette utilisateur.

| Composant | Environnement effectivement exercé |
|---|---|
| Système | WSL2 x86_64, Ubuntu 24.04.5 LTS, noyau 6.18.33.2-microsoft-standard-WSL2 |
| Python | `/usr/bin/python3` 3.12.3, module standard `sqlite3` |
| SQLite de référence | 3.45.1, paquet `libsqlite3-0` 3.45.1-1ubuntu2.12, `/usr/lib/x86_64-linux-gnu/libsqlite3.so.0.8.6` |
| Extension spatiale | `mod_spatialite` 5.1.0, GEOS 3.12.1-CAPI-1.18.1, PROJ 9.4.0 |
| QGIS | Aucun Desktop ou PyQGIS système initialement. PyQGIS Ubuntu 3.34.4-Prizren extrait localement pour les imports des tests. La version minimale du candidat Desktop est 3.44. |
| Comparaison isolée | SQLite 3.53.4 compilé sous WSL et chargé uniquement pour les processus de comparaison. Même Python, mêmes bibliothèques spatiales et même PyQGIS. |

Les premiers lancements bloqués à l’import de PyQGIS puis de `libOpenCL.so.1` sont exclus des résultats. Les paquets utilisés ont été vérifiés avec les SHA-256 du catalogue APT et extraits sous `audits/`, sans installation système. Les versions ont été lues dans les processus de test ou de contrôle par `sqlite_version()`, `sqlite_source_id()`, `spatialite_version()`, `geos_version()`, `proj4_version()` et `Qgis.QGIS_VERSION`. La bibliothèque chargée a été vérifiée dans `/proc/self/maps`.

## Diagnostic SQLite sans GEMAPI

Le [diagnostic minimal](../tests/model/diagnostic_fk_sqlite.py) crée une base en mémoire par essai, sans SpatiaLite. Il active les FK, ouvre une transaction explicite, introduit une référence impossible et relève `foreign_key_check` avant la tentative de validation puis après validation ou annulation. Le cas « fermeture » reprend le seul mécanisme de la colonne générée de `_ecriture`.

| Contrainte | Séquence dans la transaction | 3.45.1 | 3.53.4 |
|---|---|---|---|
| Immédiate | Insertion, report global inactif | INSERT refusé | INSERT refusé |
| Différée par le schéma ou fermeture | Insertion seule | COMMIT refusé | COMMIT refusé |
| Les trois formes | ON, insertion, report maintenu | COMMIT refusé | COMMIT refusé |
| Les trois formes | ON, insertion, OFF | **Orphelin validé** | **Orphelin validé** |
| Différée par le schéma ou fermeture | Insertion, ON, OFF | COMMIT refusé | **Orphelin validé** |
| Différée par le schéma ou fermeture | Insertion, OFF seul | COMMIT refusé | **Orphelin validé** |
| Fermeture | Insertion, suppression du contexte | COMMIT accepté, 0 violation | COMMIT accepté, 0 violation |

Dans chaque validation fautive, la violation reste visible avant et après le `COMMIT`. Un refus de `COMMIT` laisse la transaction ouverte. Le diagnostic effectue alors un `ROLLBACK` et retrouve zéro violation.

**La chronologie est décisive.** En 3.45.1, une FK déclarée différée et déjà en défaut avant la bascule bloque toujours le commit. Si l’insertion se produit sous report global, les trois formes deviennent vulnérables à sa désactivation. En 3.53.4, même réaffecter OFF alors que la valeur vaut déjà zéro suffit à perdre le suivi de la violation antérieure. La [documentation SQLite](https://www.sqlite.org/pragma.html#pragma_defer_foreign_keys) avertit du risque. Dans le [code source officiel 3.53.4](https://www.sqlite.org/releaselog/3_53_4.html), `sqlite3.c` lignes 145969–145973, la branche de désactivation de `SQLITE_DeferFKs` remet à zéro `nDeferredImmCons` et `nDeferredCons`. Les lignes en base restent inchangées.

La reproduction sans extension puis sur le même WSL avec les deux moteurs suffit à écarter une explication propre à QGIS Windows ou aux géométries mixtes. Elle ne détermine ni la première version concernée ni le comportement de toutes les compilations.

## Résultats sur le catalogue 913

Empreinte du catalogue installé en EPSG:2154, contrôlée sur les deux moteurs selon [le vérificateur de distribution](../tests/model/verifier_distribution.py) et conforme à [la référence](../model/catalogue.sha256) — `9c80f6698e42387eec7318bfae61befe33c1d07d6af47c46693bf7ebb0e27699`.

| Tests automatisés | SQLite système 3.45.1 | Comparaison 3.53.4 |
|---|---:|---:|
| [Contrat mixte, y compris les tests hérités](../tests/model/test_prestations_mixtes_913.py) | 15/15 | 14/15 |
| [Conversion fictive 912 → 913](historique.md) | 1/1 | 1/1 |
| [Connexion contrôlée](../tests/model/test_integrite_913.py) | 4/4 | 4/4 |
| [SQL natif avec OFF seul](../tests/model/test_integrite_913.py) | 1/1 | 0/1 |
| **Total** | **21/21** | **19/21** |

Le test existant `test_native_sql_cannot_skip_closure_or_forge_capture` reste inchangé. Sur 3.53.4, seule son assertion de refus du `COMMIT` échoue. Le nouveau test `test_off_alone_cannot_commit_open_context` isole l’affectation OFF sans activation préalable. Les deux échecs bloquent la qualification de 3.53.4. Les tests de captures couvrent notamment les dix SCR, l’exclusivité des associations, la conservation des clichés historiques et la recapture explicite.

### Ce que garantit le catalogue

Dans [schema.sql](../model/schema.sql), `_ecriture.id` vaut 1 et sa colonne générée `fermeture` référence 2, cible impossible. Avec le suivi des FK actif, la référence différée empêche de valider tant que le contexte existe. Les déclencheurs vérifient l’auteur, les paramètres d’intégrité à l’ouverture et à la fermeture, ainsi que l’absence de report global pour les écritures d’associations. Les contrôles enregistrés dans `captures_associations` ne peuvent être retirés. À la suppression du contexte, `verifier_captures_associees` contrôle les origines et compare les WKB aux emprises attendues pour les prestations concernées.

Sur les deux moteurs, en SQL natif, l’ajout d’un lien sous report global, l’effacement du registre et la fermeture après ajout sans recapture sont refusés. Un refus par `RAISE(ABORT)` arrête l’instruction. L’appelant reste responsable de l’annulation du lot. Aucun déclencheur du catalogue ne surveille chaque affectation de PRAGMA ou le `COMMIT` lui-même.

Une seconde connexion a relu chaque scénario sur fichier. Sans bascule, les deux moteurs refusent la validation du contexte ouvert. Après OFF seul ou ON puis OFF, 3.45.1 refuse encore et, après annulation, il reste zéro contexte et zéro lien. En 3.53.4, la validation fautive laisse **un contexte, un lien et l’origine antérieure « Prestation »**. `integrity_check` renvoie pourtant `ok` et `foreign_key_check` signale `('_ecriture', 1, '_ecriture', 0)`. Le témoin valide sur les deux moteurs conserve un lien, l’origine « Composants associés », zéro contexte et zéro violation.

### Ce qu’ajoute la connexion contrôlée

- [connect et protect](../plugin/gemapi_qgis/spatialite.py) configurent et vérifient les FK, les déclencheurs récursifs et les CHECK. À la réouverture d’une base existante, `connect` vérifie les identifiants de modèle et le SCR puis installe l’authorizer. Les affectations des PRAGMA protégés, y compris ON et OFF, sont rejetées avec `SQLITE_AUTH`. La lecture reste possible. Les essais couvrent aussi la suppression du déclencheur de fermeture, ATTACH et les modifications directes du registre et des mesures.
- `connect(create=True)` laisse l’installation sans authorizer. Sur une base neuve, OFF est accepté avant `protect(db)`, puis refusé après son installation. L’authorizer est propre à la connexion. Il ne couvre ni les autres connexions ni les appels Python capables de le remplacer. Il laisse possibles les commandes transactionnelles et le DELETE légitime de fermeture.
- `transaction(db)` prend `BEGIN IMMEDIATE`, vérifie l’auteur actif, ouvre le contexte, exécute le lot, supprime le contexte et valide. Toute exception propagée après le début entraîne un rollback, y compris en fermeture et au commit. On a observé la séquence DELETE, COMMIT, ROLLBACK quand le principal de la prestation manque et que sa FK différée échoue. Un commit anticipé avec contexte ouvert est aussi refusé après le rejet de OFF par l’authorizer.
- L’omission de capture et la falsification du WKB échouent à la fermeture. Après chaque échec testé, la connexion sort de transaction et un lecteur indépendant retrouve les lignes initiales complètes des trois tables touchées, BLOB, mesures et révisions compris. Le contexte est vide et les deux contrôles d’intégrité passent. Un lot correct suivant est invisible au lecteur avant commit et persiste ensuite.
- Un essai complémentaire avec le Python système sans PyQGIS a construit une base neuve, amorcé le premier technicien, annulé un ajout après `SQLITE_AUTH` et validé un second ajout, seul présent à la réouverture.

## Conditions d’écriture de MIG-SQLITE-07C

1. **Identifier le moteur dans le processus constructeur.** Consigner versions, `sqlite_source_id()`, SCR, version 913, application_id 1195724097 et empreinte du catalogue attendu pour ce SCR. La référence WSL SQLite est `2024-01-30 16:01:20 e876e51a0ed5c5b3126f52e532044363a014bc594cfefa87ffb5b82257ccalt1`. Rejouer les tests négatifs sur la pile réelle à chaque changement de moteur ou de bibliothèque. Ne pas déduire la qualification du seul nom Linux.
2. **Isoler la construction.** Créer une base neuve dans un dossier de travail privé sur le système de fichiers Linux, avec [build_database](../plugin/gemapi_qgis/database_builder.py), sans fixtures ni restauration avant les gardes. Fermer la connexion d’installation. Réouvrir par `connect` et réserver l’amorçage anonyme au premier technicien sur référentiel vide. Utiliser ensuite un auteur actif et une connexion contrôlée pour toute écriture métier.
3. **Vérifier sans réaffecter.** Exiger, en lecture, `foreign_keys=1`, `recursive_triggers=1`, `ignore_check_constraints=0`, `defer_foreign_keys=0` et aucun contexte résiduel au départ. En cas d’écart, arrêter. Ne jamais écrire `defer_foreign_keys`, même pour le remettre à zéro. Conserver l’authorizer, les contraintes et tous les déclencheurs.
4. **Délimiter les lots.** Employer `with transaction(db):` pour chaque lot atomique. Utiliser des requêtes paramétrées. Exclure les commits intermédiaires, `executescript`, la manipulation directe du contexte, les modes installation ou bootstrap en régime normal et les erreurs absorbées dans le bloc. Laisser toute exception sortir du gestionnaire. Vérifier la sortie de transaction, arrêter la construction et ne rien publier après un rejet. Un rollback de lot ne retire pas les lots déjà validés.
5. **Respecter le [handover métier](GEMAPI-PATRIMOINE-MULTIPLE-02-COUCHDB.md).** Charger les référentiels, auteurs, patrimoines et désordres avant les prestations. Conserver les UUID et les liens attestés, le principal unique, le parent direct commun des composants et l’exclusivité composants/désordres. Utiliser des géométries XY valides dans le SCR de stockage. Après les liens, copier le BLOB et l’origine de `v_emprises_associations` et renseigner la date effective de capture dans la même transaction. Préserver les clichés historiques et documenter les arbitrages en privé.
6. **Contrôler la cible fermée.** Après chaque lot, vérifier l’absence de contexte résiduel et de violation FK depuis une seconde connexion. Avant publication, rouvrir en lecture seule et exiger aussi `PRAGMA integrity_check` égal à la seule ligne `ok`, le catalogue attendu et la concordance des effectifs, UUID, liens, géométries, mesures, origines, dates, révisions et médias relatifs avec le relevé privé. Comparer les nouvelles captures à leurs sources au moment du lot. Une comparaison systématique des anciens clichés aux sources actuelles produirait de faux rejets. Publier l’ensemble fermé, base et médias, vers une destination neuve uniquement après validation complète.

## Qualification continue et proposition technique

La [CI du modèle 913](../.github/workflows/qualification.yml) exécute `tests.model.test_integrite_913` avec les suites du contrat et de conversion sur le moteur du runner Ubuntu. Les tests natifs et les tests des connexions protégées sont tous bloquants. Les quatre succès applicatifs sur 3.53.4 attestent l’efficacité des protections testées sur ces connexions. Les deux échecs natifs maintiennent la réserve sur ce moteur. La comparaison avec 3.53.4 reste un essai local distinct de la CI.

En défense supplémentaire, évaluer séparément un contrôle explicite du nombre de contextes supprimés en mode métier et un `foreign_key_check` **après** fermeture, **avant** commit dans le gestionnaire. Avant fermeture, la référence impossible est intentionnelle. Mesurer le coût sur de grands lots et distinguer l’installation qui n’ouvre pas de contexte. Cette évolution protégerait les seuls appels passant par le gestionnaire. Elle ne réparerait pas l’écriture native 3.53.4. Aucune refonte n’est appliquée ici.

## Reproduction

Depuis la racine, le diagnostic minimal requiert seulement Python et SQLite. Il décrit les résultats observés. Les assertions bloquantes sont dans les tests unitaires.

```sh
export TMPDIR="$PWD/audits/sqlite-integrite-01" PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
/usr/bin/python3 tests/model/diagnostic_fk_sqlite.py
```

La suite complète requiert les imports PyQGIS. Avec les paquets extraits de cette session, utiliser dans un sous-shell les chemins suivants. Avec un PyQGIS système utilisable, omettre les deux exports de chemins.

```sh
(
  export PYTHONPATH="$TMPDIR/qt/usr/lib/python3/dist-packages"
  export LD_LIBRARY_PATH="$TMPDIR/qt/usr/lib:$TMPDIR/qt/usr/lib/x86_64-linux-gnu:$TMPDIR/qt/usr/lib/x86_64-linux-gnu/pulseaudio"
  /usr/bin/python3 -m unittest -v tests.model.test_prestations_mixtes_913 \
    tests.model.test_conversion_913 tests.model.test_integrite_913
)
```

Pour la comparaison uniquement, le fichier `sqlite3.c` de [l’amalgame officiel 3.53.4](https://www.sqlite.org/2026/sqlite-amalgamation-3530400.zip) a été vérifié avec le SHA3-256 publié `67f423e9ebbbdc473cbc4772c872ee6b89f31fde4ed0279a5c25d5f65c043a16`. La compilation a été effectuée dans le répertoire d’audit.

```sh
mkdir -p "$TMPDIR/comparison"
gcc -shared -fPIC -DSQLITE_ENABLE_RTREE -DSQLITE_ENABLE_COLUMN_METADATA \
  -DSQLITE_ENABLE_FTS5 -DSQLITE_ENABLE_MATH_FUNCTIONS -Wl,-soname,libsqlite3.so.0 \
  -o "$TMPDIR/comparison/libsqlite3.so.0" "$TMPDIR/sqlite3.c" -lpthread -ldl -lm
```

Pour rejouer ce témoin, préfixer le chemin de bibliothèques du sous-shell par `$TMPDIR/comparison:` et vérifier la version chargée. Les journaux locaux `versions.log`, `minimal.log`, `qualification.log` et `persistance.log` sont sous `audits/sqlite-integrite-01/` pour le système et dans son sous-dossier `comparison/` pour 3.53.4. Le test complémentaire sans PyQGIS est consigné dans `sans-qgis.log`.
