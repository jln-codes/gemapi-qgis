# GEMAPI-IDENTITY-01 — gemapi-qgis 0.9.2

Livraison du 7 décembre 2026 sur `feat/gemapi-schema-08b`, à partir de `127470d` et `e613acd`. L’arbre initial était propre et synchronisé avec cette branche distante. Le modèle reste **901**. Le dépôt gemapi-app, les bases professionnelles et INIT-07 sont hors de ce chantier. Aucune fusion vers development ou main.

## Livraison et transition

- [ZIP installable gemapi-qgis-0.9.2.zip](https://github.com/jln-codes/gemapi-qgis/blob/5411d3361b237152c2cbb6c83c0da9a6853af03b/dist/gemapi-qgis-0.9.2.zip), paquet et répertoire QGIS `gemapi_qgis/`.
- [Projet QGZ](https://github.com/jln-codes/gemapi-qgis/blob/5411d3361b237152c2cbb6c83c0da9a6853af03b/dist/prestations_demo.qgz), [base Montagny](https://github.com/jln-codes/gemapi-qgis/blob/5411d3361b237152c2cbb6c83c0da9a6853af03b/dist/montagny.sqlite), cinq JPEG originaux et notices dans `dist/`.
- [Résultats et empreintes comparatives SHA-256](GEMAPI-IDENTITY-01-resultats.json).

La transition depuis l’ancienne extension SQLite 0.9.1 est manuelle : désinstaller celle-ci, fermer complètement QGIS, redémarrer QGIS, puis installer le nouveau ZIP. Renseigner à nouveau les préférences locales. Le code ne migre aucun ancien paramètre et ne supprime jamais une extension `gemapi_app`. Cet identifiant, ainsi que gemapi-app et gemapi.app, est réservé au produit PostgreSQL/webapp.

`dist/` contient uniquement la livraison 0.9.2 ; l’ancien ZIP 0.9.1 en est retiré. Les anciennes sources et livraisons restent accessibles dans Git. Les archives intermédiaires de recette restent sous `audits/`, hors suivi Git.

## Identité et isolation

| Élément | Identité livrée |
|---|---|
| Nom QGIS, menus, fenêtres et messages du produit | `gemapi-qgis` |
| Paquet, imports statiques/dynamiques, widget promu Qt, processus PDF | `gemapi_qgis` |
| Actions Python du QGZ | imports de `gemapi_qgis.ah_sections`, `.digues`, `.plugin`, `.secteurs`, `.suivi` |
| Préférences locales | `gemapi_qgis/local_author`, `gemapi_qgis/mistral_key_path`, `gemapi_qgis/spoken_responses` |
| Gestionnaire persistant dans qgis.utils | `_gemapi_qgis_demo_lifetime` |
| Barre et panneau d’aide | `gemapi_qgis_toolbar`, `gemapi_qgis_help` |
| Journal | `gemapi-qgis`, sous-catégories patrimoine et performances |
| Variables de diagnostic, de ressources et de clé | préfixe `GEMAPI_QGIS_` |
| Connexions nommées dans l’explorateur | préfixe `gemapi-qgis —` |
| Fichiers temporaires | préfixes `gemapi-qgis-` et `.gemapi-qgis-` |

Le registre temporaire `gemapi-qgis-demos` et sa signature `GEMAPI-QGIS/1`, déjà propres à cette édition, sont conservés pour permettre la reprise du nettoyage. Les états internes aux modules restent confinés au nouveau paquet. Les scripts de modèle, de construction, de distribution et de qualification importent le nouveau paquet. Les références historiques utiles sont conservées dans les anciens rapports ; leurs liens vers les guides courants sont actualisés.

Les identifiants du modèle (APPLICATION_ID, user_version, UUID, tables, colonnes et relations) restent inchangés. Le QGZ conserve **67 couches et 168 relations**. La comparaison de ses membres décompressés avec e613acd prouve que seule la cible des imports Python a changé : styles, légende, relations et identifiants sont identiques.

## BUG-DEMO-UPDATE-01

Le singleton conservé dans qgis.utils est comparé à la classe DemoLifetime du module actuellement importé, par identité Python. Après une mise à jour ou un rechargement, une nouvelle instance reprend les objets QLockFile existants, les ouvertures préparées et le collecteur vivant. Aucun bail n’est déverrouillé puis repris pendant cette passation.

L’ancien gestionnaire arrête ses deux timers, déconnecte les signaux du projet et de fermeture, puis est détruit par Qt. Le nouveau gestionnaire est ensuite activé. Aucun traitement d’événement n’intervient entre le transfert et cette activation. Les préparations suivantes utilisent ainsi le code demo_storage et les constantes de la version installée.

Un collecteur encore vivant est réutilisé, y compris à la fermeture. Les nouveaux collecteurs ont une fenêtre de reprise de 90 secondes ; un ticket restant est repris lors d’une session ultérieure. Le nettoyage conserve ses contrôles de propriété, de bail et de fichiers utilisés. SHA-256 et contrôle de taille restent obligatoires.

Le [test de mise à jour](../plugin/tests/test_demo_update.py) construit une version précédente simulée **du nouveau paquet**, à partir de l’ancienne logique de gestionnaire conservée dans e613acd. Son QGZ diffère, son archive et son empreinte sont cohérentes. Deux ZIP sont réellement extraits successivement dans le même répertoire et chargés par qgis.utils dans un seul processus QGIS. Ce scénario ne prétend pas migrer automatiquement l’ancien paquet gemapi_app.

Le test vérifie le désaccord de l’ancien vérificateur avec la nouvelle archive, le remplacement du module utilisé, la conservation par identité des baux et du collecteur, une démo ouverte et une ouverture préparée. Trois reloadPlugin supplémentaires gardent un seul gestionnaire, deux timers de gestionnaire, un nombre total de timers constant et les mêmes effectifs de connexions aux signaux. Les archives altérées sont refusées. Un fournisseur indépendant empêche la suppression tant qu’il reste ouvert ; sa libération permet la collecte. Une interruption de processus et une fermeture normale de QGIS sont également couvertes.

## Qualification exécutée

Environnement : **Windows, QGIS 3.44.13-Solothurn, Python 3.12.13**, Qt en mode offscreen ; SQLite 3.53.4 et SpatiaLite 5.1.0 de l’environnement QGIS. Les tests utilisent des profils et copies dédiés sous audits, sans modifier le profil QGIS de travail.

| Contrôle | Résultat |
|---|---|
| ZIP, imports, classFactory, widget Qt, activation/désactivation et accueil dans un profil vierge | OK |
| Démo ouverte par le bouton du panneau ; 67 couches et 168 relations valides | OK |
| 71 actions QGZ : résolution des imports ; six actions métier exécutées sans enregistrement | OK |
| Sections, digues, tronçons virtuels, désordres, visites et prestations : ouverture des formulaires depuis les actions | OK |
| Formulaire de cheminement, panneau rapports et assistant | OK |
| Construction d’une base 901 en EPSG:2154, ouverture, reconstruction du QGZ associé à une base seule | OK |
| Sentinelles ancien module, singleton, barre et paramètres conservées intactes | OK |
| Données métier de la démo conservées après consultation des formulaires | OK |
| Mise à jour du même paquet, trois rechargements, baux, timers, signaux et collecteurs | OK |
| Nettoyage après fermeture effective du processus QGIS ; reprise après interruption | OK |
| Tests ciblés assistant/paramètres, auteur, explorateur, performances, photos et moteur Python PDF | 50 tests OK |
| Protocole vocal avec services simulés | 37 tests OK ; aucun test matériel audio |
| Processus PDF autonome : imports, progression, PDF avec polices et gestion des erreurs | OK |
| Reconstruction du ZIP | deux productions identiques, puis 12 fichiers identiques depuis un clone propre de 5411d33 |

QGIS peut recalculer les statistiques internes SpatiaLite sur les copies temporaires utilisées pendant la recette. Les contrôles de données métier sont donc distincts des comparaisons binaires des livrables. La base distribuée et la base embarquée restent strictement identiques à celles de e613acd. Les widgets du banc sont détruits avant les fournisseurs QGIS ; la collecte est observée depuis un processus externe après la fermeture complète. Le collecteur détaché peut produire un ResourceWarning Python à la sortie du processus parent : sa suppression différée est ensuite vérifiée, sans second collecteur lancé.

Limites : pas de qualification interactive du gestionnaire graphique d’installation QGIS dans ce lot ; extraction et chargement natif du ZIP testés automatiquement. Pas de coexistence réelle qualifiée avec une extension PostgreSQL, qui n’est pas installée : les sentinelles vérifient seulement l’isolation. Linux, audio Windows et appels réels aux services IA ne sont pas requalifiés. pdftotext est absent de l’environnement de cette recette : le test du processus PDF vérifie la structure et les polices, pas une extraction textuelle exhaustive. Les qualifications géométriques 901 ne sont pas répétées puisque le modèle et les données restent inchangés.

## Conservation et empreintes

Les comparaisons incluent la base de 3 403 776 octets, les cinq JPEG, les icônes PNG/SVG et le SQL source/embarqué. Elles garantissent notamment la conservation des 100 prestations, observations, désordres, UUID, relations, dates, révisions et mesures historiques. Les photographies intentionnellement absentes ne sont pas créées.

| Produit | SHA-256 |
|---|---|
| Base Montagny avant et après | `38dfc28030dab2d40b125271ac21fa592b8e34d2e754554764a54c60be8ff0c9` |
| Icône PNG avant et après | `05fe8677e52d3ce84c8598a77bdbc440e422a6efd45b88aec78c0bbdfb1ecde2` |
| QGZ 0.9.2 | `09c2abdd320f6fb92d5a01182cb83e0c34c5a6118f523dfb8d64fcc780373b47` |
| TAR embarqué 0.9.2, 5 539 840 octets | `b87b5cd00c8af132f9a5cb2f23e34d1884c426dc71f733df1e381c9354fb85d3` |
| ZIP installable 0.9.2, 4 225 158 octets | `e43f92519930f5747fefe01fb52a2adf7e3c941c939f084d3f90118b7e324a56` |

Les empreintes avant/après des cinq photographies, du SVG, du SQL et du QGZ figurent dans le [résultat structuré](GEMAPI-IDENTITY-01-resultats.json). L’empreinte précédente du TAR était `871448da5449d8f9ff32653fe129bba8bdd8caa2fbf1b171a45afc78d5d160e4` ; elle change exclusivement parce que les actions du QGZ importent désormais le nouveau paquet.

La reconstruction complète depuis un clone propre du commit 5411d33 reproduit les 12 fichiers de dist octet pour octet, y compris le ZIP, la base, le QGZ, les photos et les notices. Le contrôle de contenu public et ses tests passent avant commit et distribution.

## Rejouer les contrôles ciblés

Depuis la racine du dépôt, avec le Python et l’environnement de QGIS/SpatiaLite (sous Windows, cmd.exe préparé par OSGeo4W) :

```text
python plugin/tools/build_plugin.py --distribution audits/identity-rebuild
python plugin/tests/qualifier_identity_artifacts.py dist audits/identity-artifacts.json
python plugin/tests/qualifier_identity_092.py dist/gemapi-qgis-0.9.2.zip audits/identity-ui
python plugin/tests/test_demo_update.py --new-zip dist/gemapi-qgis-0.9.2.zip --output audits/identity-update
python -m unittest plugin.tests.test_package
python -m unittest plugin.tests.test_assistant plugin.tests.test_session_data plugin.tests.test_browser_connection plugin.tests.test_perf plugin.tests.test_photo_paths plugin.tests.test_pdf_runtime
python -m unittest discover -s plugin/tests -p test_voice.py
python plugin/tests/test_report_worker.py
python scripts/check_public_content.py
python tests/test_public_content.py
```

Le test comparatif et la version précédente simulée utilisent le commit e613acd, conservé dans l’historique. Aucun accès au dépôt gemapi-app n’est nécessaire.
