# C1 — Qualification du catalogue GEMAPI v0.9.0

Le constructeur partagé par la CLI et l’extension installe une base vierge avec `application_id=1195724097` et `user_version=900`. Les essais recensés ici portent sur le catalogue SQLite et son comportement transactionnel. L’activation des interfaces métier, les produits de distribution et les parcours Desktop relèvent des qualifications suivantes.

## Méthode indépendante

Le test crée une base par projection via `model.generer.build`, puis ferme la connexion de construction. Il ouvre le fichier avec une nouvelle connexion SQLite/SpatiaLite en lecture seule. La référence de comparaison est installée en mémoire à partir du dictionnaire 08B, sans utiliser le DDL applicatif pour produire les valeurs attendues. Les opérations d’écriture et les contrôles R-tree se font sur une copie de chaque base vierge. Un second lecteur constate l’absence de données non commises, puis la persistance des valeurs commises. [Test reproductible](../tests/model/test_convergence_900.py) · [Dictionnaire de conception](modele-physique/lot08/inventaire.md) · [Valeurs des nomenclatures](modele-physique/lot08/referentiels.md)

```sh
/usr/bin/python3 -B docs/modele-physique/verifier_contrat.py
/usr/bin/python3 -B tests/model/test_convergence_900.py --sortie audits/GEMAPI-CONVERGENCE-C1/controle/recette-neuve -v
```

La destination doit être nouvelle. Sans `--sortie`, le test utilise un sous-dossier temporaire. La série conservée lors de la recette est `audits/GEMAPI-CONVERGENCE-C1/controle/serie-finale/`. Chaque fichier porte le nom `EPSG-<srid>.sqlite`.

| Contrôle sur chaque installation | Attendu 08B | Observé |
|---|---:|---:|
| Tables applicatives STRICT | 49 | 49 |
| Colonnes, y compris les colonnes générées | 454 | 454 |
| Clés primaires | 48 | 48 |
| Unicités hors PK | 22 | 22 |
| Clés étrangères | 112 | 112 |
| Contraintes CHECK | 248 | 248 |
| NOT NULL explicitement déclarés | 133 | 133 |
| Nomenclatures et valeurs actives | 21 / 259 | 21 / 259 |
| Colonnes spatiales enregistrées en XY | 23 | 20 métier et 3 de typage |
| FK techniques différées | 2 | `_ecriture.fermeture` et `prestations.controle_rattachement` |

Le contrôle par table inclut ordre et nom des colonnes, type, défaut, caractère obligatoire, mode calculé via `table_xinfo`, colonnes composant chaque unicité via `index_info`, source, destination et actions des FK via `foreign_key_list`. SQLite ne fournit pas de PRAGMA pour les expressions CHECK. Le test compare donc leurs jetons, y compris les littéraux SQL, et exerce des cas admis et refusés. Les valeurs des 259 lignes sont comparées champ par champ avec distinction des NULL, accents, identifiants et espaces en fin de libellé. Les autres tables sont vides après construction.

## Résultats par projection

| EPSG | Catalogue, références et intégrité | SRID, index et vues | Écritures et contrôles différés |
|---:|---|---|---|
| 2154 | Conforme | Conforme | Conforme |
| 3942 | Conforme | Conforme | Conforme |
| 3943 | Conforme | Conforme | Conforme |
| 3944 | Conforme | Conforme | Conforme |
| 3945 | Conforme | Conforme | Conforme |
| 3946 | Conforme | Conforme | Conforme |
| 3947 | Conforme | Conforme | Conforme |
| 3948 | Conforme | Conforme | Conforme |
| 3949 | Conforme | Conforme | Conforme |
| 3950 | Conforme | Conforme | Conforme |

Chaque base possède 18 index R-tree, vérifiés après écriture avec `CheckSpatialIndex`. Les deux limites à entité unique et la table de typage conservent leur organisation sans R-tree. Les 29 vues spatiales enregistrées dans C1 sont interrogeables sur une base vierge, avec clé de ligne, champ spatial et indicateur de lecture seule. Les 23 entrées de `geometry_columns` portent le SRID choisi et leurs types documentés. Les contrôles `integrity_check` et `foreign_key_check` renvoient respectivement `ok` et zéro violation.

## Transactions et limites de la qualification

- Le SQL refuse une écriture hors contexte. Un contexte `_ecriture` laissé ouvert interdit le COMMIT. Une prestation sans rattachement peut occuper un état intermédiaire de transaction, puis son COMMIT échoue. La tentative est intégralement annulée.
- Le jeu d’essai admet une structure rattachée à une digue, un ouvrage particulier autonome et une visite directe. Il refuse une structure sans support, deux supports existants, des cibles doubles du suivi, une clé étrangère inexistante, la suppression d’un parent référencé et l’attribution d’une géométrie dans un autre SRID.
- Le changement de description d’une structure incrémente sa révision. La relecture indépendante retrouve son auteur et un horodatage postérieur. Les opérations INSERT, UPDATE et DELETE ont en outre été préparées sur les 49 tables pour résoudre les noms de colonnes employés par leurs déclencheurs.
- Les coordonnées utilisées pour les essais de catalogue sont synthétiques. Le test détecte une mauvaise attribution de SRID. Le rendu cartographique, la reprojection d’affichage et les mesures de terrain exigent une recette fonctionnelle avec des témoins dans les zones concernées.
- L’installation C1 conserve la distinction entre la provenance, la date de capture et les mesures de la prestation. La revalidation de l’axe, le découpage analytique, la géométrie historique après modification du parent, le dessin depuis l’interface et la reconstruction des données de démonstration sont traités dans C2 à C5. Les anciennes assertions sur `troncons`, `mobilier`, les prestations à `geom` NULL, les 36 couches et 71 relations appartiennent à la recette 800. Les livraisons INIT-06 et leur base gardent leur commit de référence.

Environnement de cette recette : Ubuntu 24.04.5 LTS, Python 3.12.3, SQLite 3.45.1, SpatiaLite 5.1.0, GEOS 3.12.1, PROJ 9.4.0. La qualification Windows requiert l’exécution sur un poste Windows réel.
