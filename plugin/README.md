# GEMAPI-App 0.8.9 pour QGIS

Cette extension utilise le modèle v0.8.0 et le projet fictif de référence. Le menu, les formulaires, le contexte d’auteur local, les parcours d'édition, les rapports et l’assistant sont décrits dans [l’aide distribuée dans le ZIP](gemapi_app/help.md). L’IA et la voix utilisent leurs paramètres privés de poste.

## Installation et dépendances

Depuis la racine du dépôt, exécuter `python3 plugin/tools/build_plugin.py`, puis installer
`plugin/dist/gemapi-app-0.8.9.zip` dans **Extensions > Installer/Gérer les
extensions > Installer depuis un ZIP**. Le plugin n'ajoute aucune dépendance
Python externe. Il utilise PyQGIS, Qt via qgis.PyQt, le module SQLite chargeable SpatiaLite 5, les liaisons GDAL de QGIS et la bibliothèque standard. Le script
contrôle les fonctions requises et vérifie que chaque fichier du ZIP correspond
aux sources, sans transformation de namespace.

Après installation, redémarrer QGIS et consulter **Vue > Panneaux > Messages du
journal**, rubrique **GEMAPI-App** : le plugin affiche sa version et le chemin
du fichier `plugin.py` réellement chargé. Sous Windows, vérifier le profil actif
dans `%APPDATA%\QGIS\QGIS3\profiles\` ; un ZIP présent dans `plugin/dist/` ne
met pas à jour automatiquement l'extension déjà installée.

Le moteur PDF utilise la plateforme Qt native sous Windows et `offscreen` sous
Linux. Il choisit une police réellement visible par son processus et écrit dans
le journal QGIS la liste des polices, la substitution effective et les caractères
non couverts si l'export échoue.

Dans le formulaire, les cours d'eau de même nom sont proposés ensemble lorsque
leurs tronçons se suivent par une extrémité sans jonction ambiguë. Les homonymes
séparés restent distincts. Un groupe sélectionne ses
UUID individuels ; un groupe partiellement associé à une prestation est signalé
« partiel » et reste partiel tant que l'utilisateur ne le sélectionne pas
explicitement. Les filtres et les rapports continuent à lire les associations
par UUID.

## Projet de démonstration

Ouvrir `demo/prestations_demo.qgz` avec `demo/montagny.sqlite` et `demo/photos/` dans le même dossier. Le projet comprend 33 couches SpatiaLite, un fond OSM et 71 relations. Le groupe Digues affiche les digues du système d’endiguement sélectionné. [Données et reconstruction de Montagny](../demo/README.md)

Le plugin ouvre la base des couches de prestations du projet. Les permissions du fichier déterminent l’accès en écriture. Le nom du compte du poste sert d’auteur local par défaut. **Extensions → GEMAPI-App → Auteur local…** permet de le modifier dans le profil QGIS.

Les tables éditables utilisent les transactions automatiques groupées de QGIS. On peut enregistrer et annuler depuis les outils natifs, avec le plugin actif pour fournir le contexte d’auteur sur la transaction. Terminer l’édition native avant une commande du plugin qui écrit sur le même fichier. Les prestations cartographiques et les couches par dimension des enfants de site sont des vues de consultation. Les actions de carte ouvrent la fiche métier correspondante.

Pour produire une seconde copie du projet dans le dossier contenant sa base et ses photos, utiliser une destination neuve.

```sh
/usr/bin/python3 plugin/tools/projet_qgis.py --generer demo/mon_projet.qgz
```

La commande suivante compare les réglages sur deux copies compatibles. L’option `--appliquer` reporte les modifications après sauvegarde de la destination.

```sh
/usr/bin/python3 plugin/tools/projet_qgis.py --simuler --source demo/prestations_demo.qgz demo/mon_projet.qgz
```

## Sections hydrographiques AH

Les actions de couche donnent accès aux sections et aux repères de digue. Les commandes contrôlent les révisions et valident ensemble le parent, le référencement et l’auteur de la modification. Les enfants de sites sont directement rattachés par les widgets relationnels. Les conditions de qualification du support et de calcul de la géométrie figurent dans [la documentation démo](../demo/README.md).

Les rapports utilisent le logo fictif « Bassin pilote – Service des eaux », livré dans `gemapi_app/assets/logo_institutionnel.webp`.

## Licence du plugin

Le ZIP contient la notice GPL-2.0-or-later et le texte intégral de la GPL version 2. Les bibliothèques de l’installation QGIS ont leurs propres licences. [Notice du plugin](gemapi_app/LICENSE) · [Texte de la GPL](gemapi_app/COPYING) · [Notices et provenance](../NOTICE)

### Relations et widgets

Pour contrôler une relation, rapprocher les identifiants des couches et les couples de champs du QGZ des colonnes de départ et d’arrivée retournées par `PRAGMA foreign_key_list(la_table)`. Une même FK peut relier plusieurs représentations cartographiques. Les vues de fiches et de consolidation disposent de relations QGIS de navigation.

Les identifiants internes sont aussi utilisés par les éléments `attributeEditorRelation`, les options `RelationReference` et les widgets. Les étiquettes visibles peuvent évoluer indépendamment. Les enfants de sites du projet de référence sont mobilier, cheminements et végétation. Les styles et les formulaires sont embarqués dans le projet. Cette méthode de vérification reprend la documentation opérationnelle `docs/qgis_relations.md` du donneur.
