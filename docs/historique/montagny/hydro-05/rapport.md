# Montagny · DEMO-HYDRO-05

**Le QGZ seul donne accès à la base par Explorateur → Dossier du projet → montagny.sqlite.** Extraire tout le dossier, ouvrir le projet, développer la base puis double-cliquer sur la table voulue. Le raccourci Ctrl+2 affiche le panneau Explorateur. QGIS résout le dossier depuis le QGZ ouvert, y compris après déplacement. [Projet métier](https://github.com/jln-codes/gemapi-qgis/blob/4b29f40187454c9815bf36bcbc1873f06c95c25d/dist/prestations_demo.qgz) · [Démonstration autonome](https://github.com/jln-codes/gemapi-qgis/blob/261755434ac5a21db9fadc9ecd37ae2df398aa26/dist/montagny-spatialite-v0.8.0.zip) · [Guide inclus dans le ZIP](https://github.com/jln-codes/gemapi-qgis/blob/4b29f40187454c9815bf36bcbc1873f06c95c25d/dist/LISEZ-MOI.txt)

## Trois accès dans QGIS 3.44

| Accès | Où le trouver | Conservation et déplacement |
|---|---|---|
| QGZ seul | **Dossier du projet → montagny.sqlite** | Chemins relatifs et dossier de base du QGZ. Fonctionne à la première ouverture dans un profil vierge et suit le dossier déplacé. Le navigateur de fichiers utilise le fournisseur OGR. |
| Connexion SpatiaLite native | **SpatiaLite → clic droit → Nouvelle connexion…**. Sélectionner la base située à côté du QGZ. Dans le profil vierge, son nom est **montagny.sqlite**. | QGIS mémorise le fichier dans le profil actif. L’entrée persiste à la réouverture. Si le fichier déménage, sélectionner sa nouvelle adresse ou utiliser Dossier du projet. |
| Extension QGIS facultative | **SpatiaLite → GEMAPI — montagny**. Le menu **Extensions → GEMAPI-App → Afficher la base dans l’explorateur** ouvre le panneau. | À l’activation, à la lecture du projet ou à l’ajout de couches, la version 0.8.11 vérifie la base effectivement utilisée. Elle réutilise la connexion au même fichier. Un nom déjà pris reçoit un suffixe pour la nouvelle adresse. [Extension distribuée](../../../../plugin/README.md) |

**Un projet QGIS 3.44 ne peut pas déclarer une connexion nommée sous SpatiaLite.** Le fournisseur lit les noms et chemins dans les paramètres `SpatiaLite/connections/<nom>/sqlitepath` du profil. Le QGZ enregistre les sources de ses couches et le dossier de projet. Le dossier par défaut des deux QGZ livrés est celui du fichier projet lui-même. Aucune macro n’est nécessaire. [Manuel QGIS 3.44 — Explorateur](https://docs.qgis.org/3.44/en/docs/user_manual/introduction/browser.html) · [Lecture des paramètres du fournisseur SpatiaLite](https://fossies.org/dox/QGIS-final-3_44_14/qgsspatialiteconnection_8cpp_source.html)

### Pourquoi le poste ne montrait pas la connexion

Lors du diagnostic Linux, la session ouverte utilisait le profil `test`, dépourvu de l’extension GEMAPI. Le profil `default` contenait la version 0.8.4, antérieure à l’enregistrement automatique. La recette précédente utilisait un profil temporaire dans lequel la version 0.8.10 était installée. Une connexion créée dans ce profil de recette appartient à ce profil. Les vérifications du poste ont été effectuées en lecture seule.

Dans 0.8.10, la création relevait bien du fournisseur SpatiaLite. L’actualisation intervenait seulement après la création d’une entrée et si le modèle du navigateur était déjà initialisé. La recette interrogeait ce modèle puis utilisait l’API d’ajout de couche. Le nouveau parcours vérifie les lignes du panneau visible et envoie un double-clic dans sa vue. La version facultative 0.8.11 initialise le navigateur et actualise également une liste déjà peuplée qui omet une connexion enregistrée.

## Parcours vérifiés sur une copie déplacée

- **Sans extension installée**, profil vierge et démarrage avec `--noplugins`. À l’ouverture et après déplacement du dossier, le profil ne comporte aucune connexion SpatiaLite précréée. Dans **Dossier du projet**, l’ouverture de la table `observations` par double-clic affiche ses 161 lignes. Le fournisseur OGR peut également charger sa table liée `photos` de 215 lignes.
- **Sous SpatiaLite**, création avec le menu contextuel natif et le sélecteur de fichiers de QGIS. Retrait de **Bassin versant** du projet, puis double-clic sur `bassin_hydrographique` dans la connexion. La nouvelle couche possède un nouvel identifiant QGIS et lit l’unique bassin dans le fichier attendu. Un second double-clic ajoute la table `observations`, initialement absente. La lecture depuis la base reprend le nom et le style du fournisseur. Le projet distribué conserve le style noir épais, la position dans le groupe Territoire et la visibilité par défaut de sa couche d’origine.
- **Avec extension**, essais dans un autre profil jetable. Ouvertures successives, puis déplacement du dossier. Une entrée par chemin, ancienne adresse conservée, accès à la nouvelle par **GEMAPI — montagny (2)**. Les collisions de noms et la réutilisation d’une connexion personnelle au même fichier sont également testées.
- **Recette Linux** avec QGIS Desktop 3.44.15, Ubuntu 24.04, SpatiaLite 5.1.0. La visibilité des connexions et le sélecteur de fichiers Windows restent à qualifier sur un poste Windows réel.

![Le fichier SQLite développé dans Dossier du projet sans extension](dossier-projet.png)

![La connexion montagny.sqlite créée dans la rubrique native SpatiaLite sans extension](connexion.png)

![La table du bassin dans l’explorateur et la couche réajoutée au projet](reajout.png)

## Arborescence et couleurs

**Objets liés** réunit les neuf représentations de Mobilier, Cheminements et Végétation. La couche `sites_terrestres` figure séparément à la racine. Les groupes Territoire, Prestations, Aménagements hydrauliques, Digues et Tables et référentiels ont été vérifiés avec leurs contenus. Le modèle et les relations restent ceux de DEMO-HYDRO-04.

| Famille du projet métier | Point | Ligne | Polygone | Bord des symboles |
|---|---|---|---|---|
| Mobilier | `#BC5A16` | `#A94A13` | `#D9914E`, opacité 59 % | Point crème `#FFF1D8`, polygone brun `#774019` |
| Cheminements | `#685589` | `#5B5384` | `#9587B1`, opacité 59 % | Point clair `#F2EEFF`, polygone violet foncé `#453B60` |
| Végétation | `#33A02C` | `#33A02C` | `#3B965A`, opacité 49 % | Styles de DEMO-HYDRO-04 conservés |

Les points restent à 3,6 mm et les lignes à 0,85 mm dans le projet métier. La vérification compare les symboles chargés depuis le QGZ sur un fond clair et sur un extrait aérien réel du secteur de Lyon. Les symboles de la planche sont des échantillons de légende. [Orthophotographies IGN](https://geoservices.ign.fr/bdortho)

![Arborescence du projet métier et déclinaisons des trois familles](legende.png)

![Comparaison des symboles sur fond clair et photographie aérienne](couleurs.png)

## Intégrité et régénération

Le générateur du projet métier reproduit le QGZ de référence à l’identique. Le générateur cartographique de revue reproduit les couleurs des 22 couches. La comparaison des rendus XML avec le commit de départ `f89b17f` limite les différences aux six rendus Mobilier et Cheminements du projet métier et aux deux rendus correspondants du projet de revue. Les rendus Végétation sont identiques dans les deux comparaisons.

La base livrée dans le ZIP est identique octet pour octet à celle du commit de DEMO-HYDRO-04. Son SHA-256 est `bc79ea34b9cf9287781131767c9c884f3c3c4915e326102726ba758abf7cfdf9`. Contrôles sur 48 tables, 100 prestations, 161 observations, 215 lignes photos et 220 fichiers JPEG distincts. La recette de non-régression couvre aussi les formulaires, les transactions natives, les repères, les sections et les exports PDF.

| Archive | SHA-256 |
|---|---|
| montagny-spatialite-v0.8.0.zip | `1fd82537043ced1eb45a6f158a243d90d45ca28512d167da3e7160c05e76f9e7` |
| gemapi-app-0.8.11.zip | `877acc7fb74c00658bcd2491b416c5d899a45ba6786001a31805d3f910d621ff` |

Pour reproduire les captures sous Linux dans un profil temporaire, se placer à la racine du dépôt.

```sh
xvfb-run -a python3 plugin/tests/test_ah_sections_desktop.py --distribution dist --captures-explorateur audits/captures-natives --sans-extension
xvfb-run -a python3 plugin/tests/test_ah_sections_desktop.py --distribution dist --captures-explorateur audits/captures-extension --connexions 16
```
