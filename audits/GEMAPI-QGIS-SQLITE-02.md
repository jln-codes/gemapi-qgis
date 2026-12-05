# GEMAPI-QGIS-SQLITE-02 — Modèle GEMAPI v0.8.0 sous SpatiaLite

Le fichier de Montagny contient les 48 tables du modèle qualifié, les six vues et les données fictives. Sous Linux, la comparaison ligne à ligne avec PostgreSQL passe pour les 1 005 lignes des tables et les 234 lignes des vues. Les 408 géométries non nulles comparées ont le même WKB. Le modèle et les calculs fonctionnent localement avec SQLite et SpatiaLite. La qualification d’exécution sur Windows et les décisions de la dernière section restent ouvertes.

La branche part de `7910dbf`. La comparaison utilise le socle PostgreSQL `032b288`, son installation Montagny en Lambert-93 et ses sept lots fictifs. Le plugin 0.8.8 et le QGZ historique continuent d’utiliser leur connexion PostgreSQL. Étude SQLITE-01 (rapport historique externalisé) · [Inventaire détaillé du témoin](../experiments/sqlite01/inventaire.tsv)

## Utiliser et reconstruire Montagny

Ouvrir la base avec le fournisseur **SpatiaLite** de QGIS. Pour un tronçon, choisir la colonne `geometry` ou `geometry_reperage` selon la couche voulue. Déplacer le fichier fermé et le dossier `photos/` ensemble pour conserver la résolution des chemins. Les 215 enregistrements photographiques et les deux colonnes photo des prestations conservent leurs clés textuelles. [Base distribuée](../demo/montagny.sqlite) · [Photos](../demo/photos)

Depuis la racine du clone, utiliser le Python de QGIS avec SQLite, JSON et le module chargeable SpatiaLite 5. Les commandes de génération attendent une destination neuve. La première construit le modèle avec ses 298 valeurs de référence, la deuxième y ajoute Montagny. La troisième produit le script d’installation SQL intégral, exécutable par un client SQLite ayant chargé SpatiaLite sur une base vide.

```sh
python -m model.spatialite.generer audits/modele.sqlite
python -m model.spatialite.generer audits/montagny.sqlite --demo
python -m model.spatialite.generer audits/installation.sql --sql
python -m model.spatialite.dictionnaire demo/montagny.sqlite audits/dictionnaire.md
python tests/model/test_spatialite.py -v
```

Le générateur lit les insertions de référentiels du schéma source et les lots fictifs versionnés. Il conserve les types Multi à une seule composante pendant la conversion EWKB. Il construit et contrôle la base dans un répertoire temporaire, puis la publie fermée. Sous Linux, ce dernier geste utilise un lien physique sur le même système de fichiers. Deux reconstructions indépendantes dans l’environnement qualifié ont donné le même fichier de 2 699 264 octets, de SHA-256 `ce200b2823b94112db113de5fc72a90ad2e9d301a23d5f692dcc03720411a639`. Les versions des bibliothèques peuvent changer l’empreinte physique. [Générateur](../model/spatialite/generer.py) · [Dictionnaire des 48 tables et des vues](../model/spatialite/dictionnaire.md)

## Contrat du modèle

| Élément PostgreSQL | Implémentation et portée |
| --- | --- |
| 46 tables patrimoniales et deux territoriales | 48 tables SQLite STRICT, 445 champs métier, 48 PK et mêmes identifiants. Les UUID sont du texte canonique minuscule. Les codes textuels et les identifiants territoriaux entiers gardent leur domaine. Le ROWID sert au fournisseur QGIS, l’UUID ou la clé métier sert aux relations. |
| 107 FK, 25 UNIQUE, 182 champs obligatoires, 63 CHECK de référence | FK natives avec leurs colonnes et politiques de suppression, unicités et contrôles de domaines en base. Les booléens sont bornés à 0 ou 1. Les dates civiles ont le format ISO. Les contraintes portent aussi sur les formes, types et dimensions géométriques. |
| Rattachement des désordres et prestations | Le désordre a exactement une des douze cibles. La prestation a au plus un des dix parents à chaque instruction. Une colonne virtuelle de contrôle référencée par FK différée exige exactement un parent et une position/rive compatible au commit. L’obligation de géométrie propre et le type Multi sur site sont contrôlés dès l’instruction. |
| Digue et repère, ouvrage lié à une berge | Une FK inverse différée exige un repère pour chaque digue au commit. Une FK unique du repère vers la digue interdit les doublons. La FK composite différée vérifie l’identité du tronçon et le type BERGE. Le test part aussi de la table des objets liés, vide dans le jeu fictif, pour vérifier les deux issues du commit. |
| Deux colonnes numeric | `prestations.quantite` et `ah_stockage.surface_ha` conservent les chiffres en texte décimal. Le CHECK accepte les nombres au format JSON et les trois valeurs spéciales PostgreSQL. Fournir une chaîne préserve la précision dès l’entrée. Un tri par défaut est lexical. Pour un calcul exact ou un tri numérique de précision arbitraire, le client doit interpréter la valeur comme décimale. |
| Colonnes calculées et index | Les quatre colonnes calculées métier gardent leurs expressions adaptées. Les 19 géométries XY dans 18 tables sont enregistrées en EPSG:2154. Les deux géométries de tronçon figurent sur la même ligne. Les 17 GiST deviennent des R-tree SpatiaLite. Le DDL conserve 71 index B-tree explicites, dont les 54 partiels. |
| Six vues de consultation | `prestations_carte` et `prestations_fiches` donnent chacune 100 lignes, `digues_carte` et `ah_sections_carte` trois chacune, `prestations__ah` 20 et `prestations__sites_terrestres` huit. Les UUID dérivés des liens utilisent la même entrée MD5 que le témoin. Les écritures portent sur les tables, comme dans le modèle qualifié. |
| Version physique | Le connecteur vérifie les deux en-têtes `application_id=1195724097` et `user_version=800`. Le générateur les renseigne après installation des règles. La table de contexte et les vues internes `_axes` et `_mesures` sont techniques. |

Le DDL contient les contraintes et les vues. Les déclencheurs répétitifs sont construits depuis les colonnes et clés réellement installées, puis persistés dans le fichier. L’export SQL permet de relire toutes leurs définitions et d’installer le même catalogue. [Schéma](../model/spatialite/schema.sql) · [Déclencheurs](../model/spatialite/regles.py)

### Transposition des 17 routines et de leurs déclencheurs

| Routines du témoin | Exécution locale |
| --- | --- |
| `assert_prestation_relations`, `prestation_relations_complete`, `assert_digue_repere`, `digue_repere_complete` | Les FK différées et les CHECK ci-dessus contrôlent l’état final et les états intermédiaires autorisés. |
| `cours_eau_qualification`, `cours_eau_reference_admissible` | Un changement de tracé invalide la direction. La vue `_axes` évalue la qualification du support, extrait la ligne et calcule la signature sur l’EWKB en hexadécimal minuscule. |
| `digues_reperes_prepare`, `ah_sections_prepare`, `prestations_section_admissible` | SQLite ne peut affecter les champs NEW comme PL/pgSQL. La commande prépare la sous-ligne et la signature en SQL spatial avant écriture. Les triggers contrôlent ces valeurs, l’immuabilité, les fractions, l’auteur de validation de la section et la progression des révisions. Une modification ultérieure du support laisse la géométrie de référence figée et change son état de conformité. |
| `digue_enregistrer`, `digue_supprimer`, `ah_sections_candidates` | Des commandes sur une connexion unique contrôlent le jeton du parent, la signature et la révision. La proposition de sections emploie intersection, extraction des parties, localisation et sous-ligne en SQL SpatiaLite. Elle reste en lecture seule. |
| `stamp_modification`, `avancer_version_ressource` | L’auteur et l’heure viennent du contexte de transaction. Le jeton de modification augmente d’au moins une microseconde pour deux modifications successives d’une même ligne. La date de création est immuable sur les tables concernées. Les dix ressources versionnées avancent d’une unité. |
| `mesures07_resoudre`, `mesures07_preparer`, `mesures07_parent` | La vue `_mesures` donne la priorité à la géométrie propre, puis au parent admissible. Les triggers maintiennent type, origine, nombre de points, longueur et surface. La colonne générée convertit les m² en hectares. Un recalcul dû uniquement au parent conserve l’auteur et la date de la prestation. |

[Commandes transactionnelles et référencement linéaire](../model/spatialite/operations.py)

## Écriture, concurrence et intégrité

Le connecteur exige un auteur et vérifie à chaque ouverture `foreign_keys=ON`, `recursive_triggers=ON` et `ignore_check_constraints=OFF`. Il interdit à l’appelant de désactiver ces protections. Une opération multitable réserve l’écriture avec `BEGIN IMMEDIATE` avant la lecture des jetons. Toute erreur, y compris au commit différé, annule l’opération. Un autre lecteur voit la dernière version validée. Un autre écrivain attend le verrou ou reçoit une erreur à expiration du délai. [Connecteur et gestionnaire de transaction](../model/spatialite/connexion.py)

Un client SQL natif peut suivre le même protocole après chargement de SpatiaLite. Les déclencheurs consultent une ligne de contexte privée à la transaction de l’unique écrivain. Sa FK différée pointe vers un identifiant impossible, ce qui empêche de valider la transaction avec le contexte encore ouvert. L’exemple modifie une copie de travail.

```sql
PRAGMA foreign_keys=ON;
PRAGMA recursive_triggers=ON;
PRAGMA ignore_check_constraints=OFF;
BEGIN IMMEDIATE;
INSERT INTO _ecriture(id,auteur,instant)
VALUES (1,'recette',strftime('%Y-%m-%dT%H:%M:%f000+00:00','now'));
UPDATE systemes SET commentaire='Recette locale'
WHERE id=(SELECT id FROM systemes ORDER BY id LIMIT 1);
DELETE FROM _ecriture;
COMMIT;
```

Les 144 gardes des tables métier couvrent INSERT, UPDATE et DELETE. Une collision sur une clé primaire, une autre clé unique, une clé composite ou le ROWID interrompt aussi `INSERT OR REPLACE` et `UPDATE OR REPLACE` avant la suppression implicite. Un NULL explicite dans un champ obligatoire muni d’un défaut est refusé. Pour enregistrer une révision, le client utilise INSERT ou UPDATE et vérifie les jetons attendus. Après une erreur, il doit faire ROLLBACK. Un client qui avale une erreur de ligne peut encore décider de valider d’autres instructions réussies. Les requêtes directes qui modifient le schéma ou manipulent les pragmas hors du connecteur relèvent des permissions du propriétaire du fichier.

## Recette et comparaison

Le test de référence initialise un cluster jetable avec PostgreSQL 16.15 et PostGIS 3.4.2 accessible uniquement par socket Unix, charge le schéma et les sept lots du dépôt, puis compare les relations ordonnées par clé métier. Cette vérification est la seule à nécessiter PostgreSQL, ses outils locaux et psycopg2. Sur le poste Linux qualifié, lancer depuis la racine du clone la commande suivante. [Comparateur](../tests/model/test_spatialite_reference.py)

```sh
/usr/bin/python3 tests/model/test_spatialite_reference.py demo/montagny.sqlite
```

| Vérification réalisée | Résultat |
| --- | --- |
| Catalogue comparé au serveur | 48 tables, 445 champs, six vues, 48 PK, 107 FK, 25 UNIQUE et 182 obligations de présence concordent. |
| Jeu complet et résultats calculés | 1 005 lignes de tables et 234 lignes de vues. 22 291 valeurs égales après décodage des types et 321 réels conformes aux tolérances absolue 10⁻⁸ et relative 10⁻¹². Les champs de rattachement et les UUID font partie de la comparaison. |
| Géométries et référencement | 408 valeurs géométriques non nulles, tables et projections comprises. WKB identiques, y compris pour les sous-lignes interpolées. Pour les trois AH, mêmes deux propositions au total, mêmes supports, fractions à 10⁻¹² près, mêmes signatures et géométries. |
| Horodatages d’installation | 1 619 occurrences, projections comprises. Le témoin emploie l’horloge de son installation. Le fichier reproductible fixe ces champs au 1er janvier 2026 à 00:00 UTC. Le test vérifie leur présence et leur fuseau côté PostgreSQL et l’instant fixé côté SQLite. Les dates métier du jeu suivent la comparaison ordinaire. |
| Recette locale | Dix tests réussis sous Linux avec QGIS 3.44.15, SQLite 3.45.1, SpatiaLite 5.1.0, GEOS 3.12.1 et PROJ 9.4.0. Installation SQL autonome, contrôle des domaines et des parents, FK composite, collisions REPLACE, écriture SQL native, invalidation/revalidation, recalcul, deux connexions concurrentes et rollback multitable. |
| Ouverture et portabilité QGIS | Le fournisseur SpatiaLite lit les deux couches de tronçons, les prestations et les photos sur une copie déplacée dans un chemin accentué avec espaces. L’édition d’une photo dans le tampon natif sans contexte d’auteur échoue au commit. Les chemins des 215 photos et les cinq chemins distincts des prestations se résolvent après copie. |

[Tests de qualification locale](../tests/model/test_spatialite.py)

### Environnement QGIS Windows

Le manifeste OSGeo4W x64 de QGIS LTR 3.44.16-1 déclare la chaîne de dépendances `qgis-ltr → qgis-ltr-common → libspatialite`. L’archive officielle 5.1.0-9 contrôlée fait 5 205 825 octets et son MD5 correspond au manifeste. Elle contient `bin/mod_spatialite.dll` et `bin/spatialite.dll`. Le module est au format PE x86-64 et exporte `sqlite3_modspatialite_init`. [Manifeste OSGeo4W](https://download.osgeo.org/osgeo4w/v2/x86_64/setup.ini) · [Archive binaire contrôlée](https://download.osgeo.org/osgeo4w/v2/x86_64/release/libspatialite/libspatialite-5.1.0-9.tar.bz2)

La machine de recette exécute Linux. La présence du module dans le paquet est vérifiée. Le chargement effectif par le Python livré avec QGIS, le fournisseur natif, les dépendances DLL et la libération des verrous restent à qualifier sur Windows x64. Depuis le shell OSGeo4W de QGIS 3.44, lancer les commandes de génération et les dix tests locaux ci-dessus. La sonde affiche les versions réellement chargées et fait échouer la recette si une fonction spatiale, une couche ou une écriture contrôlée a un comportement inattendu.

## Points soumis à validation avant SQLITE-03

1. **Unicité immédiate du repère.** PostgreSQL permet deux repères pour la même digue pendant une transaction, sous réserve de rétablir l’unicité avant le commit. SQLite impose l’unicité à chaque instruction. Un remplacement doit supprimer l’ancien repère avant d’insérer le nouveau dans la même transaction. L’état final conserve exactement un repère.
2. **Identité locale et droits.** L’auteur est déclaré par la connexion. Les rôles individuels PostgreSQL, les droits par schéma/table, les fonctions SECURITY DEFINER et `session_user` n’ont pas d’équivalent d’authentification dans un fichier que l’utilisateur peut modifier. La diffusion suppose des permissions de fichier adaptées au poste. Le technicien métier garde son identité distincte.
3. **Protocole des éditeurs et des horloges.** La réservation SQLite sérialise les écrivains du fichier. Les conflits fonctionnels emploient version, signature et jeton du parent. L’instant UTC est fourni par transaction avec monotonie par ligne. Le futur parcours QGIS doit utiliser une connexion d’écriture sous ce contrat. Les écritures ordinaires du fournisseur sans contexte sont refusées.
4. **Représentation physique.** Les UUID en minuscules, les dates ISO et les deux décimaux textuels imposent une normalisation à la saisie. Les clients doivent l’appliquer avant de comparer ou trier ces valeurs. Les dates civiles étendues de PostgreSQL, ses formes d’entrée libres et ses opérations arithmétiques sur numeric ne sont pas un contrat portable du fichier.
5. **Diffusion Windows.** La validation sur une installation QGIS Windows effective reste requise avant généralisation. La décision sur SQLITE-03 doit tenir compte de cette recette et des quatre écarts précédents.
