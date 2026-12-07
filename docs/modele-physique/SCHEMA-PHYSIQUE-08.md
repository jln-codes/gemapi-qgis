# SCHEMA-PHYSIQUE-08 — Modèle physique définitif, consolidation 08B

> Document historique du modèle 900. Le contrat courant 901 et les différences de catalogue sont décrits dans [GEMAPI-SIMPLIFICATION-01](../GEMAPI-SIMPLIFICATION-01.md).

**49 tables, 454 colonnes et 112 clés étrangères.** Sur une digue, les sept familles de composants se rattachent directement à la digue. En AH, chaque fiche identifie directement l’ouvrage, le stockage ou la section autorisés pour sa famille. Un suivi peut viser précisément le composant inspecté ou entretenu. Une prestation conserve la géométrie effectivement utilisée et ses mesures, même si le support évolue. Les secteurs de digue sont des intervalles métriques servant exclusivement au repérage et à l’analyse.

La conception est close sous réserve de la revue finale du gestionnaire. Pour engager la réalisation dans GEMAPI-QGIS puis GEMAPI-app, consulter la [passation applicative](lot08/passation.md).

| Pièce de conception | Contenu |
|---|---|
| [Dictionnaire physique](lot08/inventaire.md) | Les 49 tables, leur rôle, toutes les colonnes, types, nullabilités, clés, contraintes, expressions calculées, géométries, valeurs par défaut et origines. |
| [Matrice des FK et cardinalités](lot08/relations.md) | Une ligne par contrainte, rôles source et cible, deux sens de lecture, action de suppression, échéance. |
| [Correspondance de chaque colonne canonique](lot08/correspondances.md) | 453 entrées, y compris les colonnes techniques, les anciennes FK, les valeurs regroupées et les destinations conditionnelles. |
| [Catalogues actifs et valeurs historiques](lot08/referentiels.md) | Les 259 lignes des 21 nomenclatures cibles, suivies des 298 enregistrements sources complets et de leur disposition. |
| [Diagramme relationnel détaillé](lot08/08-relationnel.mmd) | Les 49 tables, leurs colonnes, les indicateurs PK/FK et les 112 relations. |

Les sept vues de domaine servent à la lecture métier. Un cadre contenant plusieurs familles regroupe des relations directes vérifiées individuellement. Les pointillés de la vue analytique indiquent des calculs à la demande. Le diagramme exhaustif sert à retrouver une colonne ou le rôle d’une FK.

| Domaine | Vue | Domaine | Vue |
|---|---|---|---|
| Patrimoine global | [01 · Patrimoine](lot08/01-patrimoine.mmd) | Systèmes d’endiguement | [02 · Digues](lot08/02-digues.mmd) |
| Aménagements hydrauliques | [03 · AH](lot08/03-amenagements.mmd) | Sites et cours d’eau | [04 · Milieux](lot08/04-sites-eau.mmd) |
| Parties et structures | [05 · Constitution](lot08/05-constitution.mmd) | Désordres, visites, prestations et photos | [06 · Suivi](lot08/06-suivi.mmd) |
| Repérage et analyse | [07 · Tronçons virtuels](lot08/07-troncons-virtuels.mmd) | | |

La [convergence depuis INIT-06](README.md) actualise le socle applicatif, le cas de l’escalier et les conditions de reprise de Montagny. Les jalons Git cités ci-dessous documentent l’origine de ces décisions.

## Sources et décompte

Le lot 08B part du HEAD `432f427` sur `experiment/schema-physique`. Les fichiers suivis étaient propres. L’archive non suivie `lot08/aneexes.zip` était déjà présente, hors du lot. Le catalogue de départ provient d’une installation en mémoire de model/schema.sql du commit expérimental, SHA-256 `c308814841272915c158c09cf880f44aa399864490601be35f29dd0484005e6f`. Le modèle GEMAPI-app v0.8.0, commit `54920cf`, comprend les 46 tables de `model/schema_v0.8.0.sql` et les deux tables de `model/territoires.sql`. Les 445 champs métier, les nomenclatures et les différences de représentation PostgreSQL/SpatiaLite sont documentés dans l’audit historique 05 (commit 42d3698).

Le prototype 06 et sa recette inverse (a0a215c) servent de témoin sur les supports, les emprises et les photos. Le lot 07 (043f4b5) fournit la matrice des familles et les listes consolidées. La reprise SIRS v2.55 de digues-app (`ebd3568`, `digues_app/migration/structures_digue.py`) distingue nature, fonction et matériau pour chacun des rôles simple, haut et bas. Cette distinction permet de relire la constitution historique sans multiplier les objets.

| Catalogue | Tables métier, territoriales ou analytiques | Nomenclatures | Techniques QGIS | Total |
|---|---:|---:|---:|---:|
| GEMAPI-app v0.8.0 | 26 | 22 | 0 | 48 |
| GEMAPI-QGIS canonique | 26 | 22 | 2 | 50 |
| Prototype 06 | 32 | 22 | 2 | 56 |
| Cible 08B GEMAPI-QGIS | **26** | **21** | **2** | **49** |
| Équivalent cible GEMAPI-app | **26** | **21** | **0** | **47** |

Depuis le canonique QGIS, trois renommages conservent le nombre de tables (`troncons → parties_physiques`, `types_troncon → types_partie_physique`, `natures_structure → types_structure`). Ajouter les structures et les tronçons virtuels, absorber le mobilier et sa nomenclature, puis retirer la table des associations fonctionnelles donne 50 + 2 − 2 − 1 = **49**. Les deux tables techniques sont `_ecriture` et `_qgis_types`. Les 23 colonnes spatiales enregistrées comprennent 20 colonnes métier et trois colonnes de typage QGIS. La ligne des tronçons virtuels est dérivée.

Le catalogue documentaire compte **48 PK, 22 UNIQUE hors PK, 248 CHECK, 133 NOT NULL explicites et 112 FK**, soit 563 contraintes sous cette convention. La table vide de typage QGIS seule est sans PK. Les obligations implicites d’une PK, les index de mise en œuvre, les métadonnées et les déclencheurs internes SpatiaLite ne s’ajoutent pas à ce total. Les règles entre lignes (par exemple le non-chevauchement des secteurs) sont des obligations de réalisation distinctes. Parmi les 112 FK, 91 rôles admettent 0..1 parent et 0..n enfants, 18 exigent un parent et admettent 0..n enfants. Un repère exige une digue, qui admet 0..1 repère. Les deux autres FK contrôlent la transaction et le rattachement de la prestation au commit. L’exclusivité par fiche s’applique en plus de la cardinalité de chaque rôle. [Détail par relation](lot08/relations.md)

La différence avec 08 se vérifie aussi par retrait. Les neuf colonnes de l’association fonctionnelle disparaissent. Quatre FK de composants vers des parties sont retirées et une FK de partie vers la section AH est ajoutée. Deux indicateurs d’applicabilité et neuf colonnes descriptives redondantes disparaissent. La prestation perd le mode supplémentaire, le deuxième BLOB et l’indicateur de présence. Cela donne 26 colonnes de moins. Pour les FK, le retrait des sept liens de l’association et des neuf liens descriptifs, puis le solde de trois liens de support retirés, donnent 19 FK de moins.

## Convergence avec la gestion des projets QGIS

État de référence relevé en lecture seule lors de la coordination 08 sur `feat/gemapi-project-management`. Le repère communiqué `e11eebe` correspond à INIT-04, extension 0.8.14. Le HEAD alors observé était son successeur **`021e233` (INIT-05, extension 0.8.15)**, qui livre le constructeur de projets vierges dans l’extension. La comparaison porte sur les fichiers de ce commit. Le relevé signalait une modification locale à préserver sur `dist/montagny.sqlite`.

| Domaine | Mécanisme réutilisable | Adaptation requise pour le modèle 08B |
|---|---|---|
| SCR et constructeur | La CLI et l’extension partagent le constructeur et le SQL canonique paramétré par `/*storage_srid*/2154`. Le stockage accepte EPSG:2154 et EPSG:3942 à 3950. | EPSG:2154 est le SCR du témoin 08. À l’intégration, appliquer le paramètre aux déclarations spatiales et aux contrôles de SRID, y compris au tracé de digue et à l’emprise figée de prestation. Calculer les abscisses sur le tracé dans le SCR de stockage, indépendamment du SCR d’affichage. |
| Carte et édition | Pour les objets liés, les vues cartographiques restent en lecture seule. La fiche écrit par UUID dans la table physique. | Rebrancher les actions des anciennes couches de mobilier sur `ouvrages_particuliers`. Distinguer à la sélection partie, structure et secteur calculé. Le FID d’affichage ne peut servir de clé de rattachement. |
| Révisions et transactions | Les modifications et suppressions des objets liés vérifient la révision lue. La transaction porte l’auteur et l’instant dans `_ecriture` et permet le rollback. | Étendre ces contrôles aux familles modifiées. Vérifier ensemble la révision de l’objet et son changement de FK. Adapter le contrôle digue–repère au repère facultatif et préserver la validation différée de la cible d’une prestation. |
| QGZ et restitutions | Le constructeur assemble le QGZ depuis le gabarit et les styles embarqués, résout les chemins relatifs et vérifie les couches, les relations et leurs champs. | Réviser ensemble gabarit, relations QGIS, formulaires, catalogues de sélection et jointures des rapports. La fusion doit donner un seul ouvrage dans les bilans. Une visite directe de digue doit apparaître même sans désordre. |
| Reconnaissance du modèle | `inspect_source` vérifie en lecture seule `application_id`, `user_version`, le SCR et la conformité au catalogue attendu. L’extension 0.8.15 reconnaît le modèle SQLite 800. | Attribuer une version de modèle distincte au schéma définitif avant intégration. Accorder l’inspection, l’ouverture et les chemins d’écriture sur le contrat de chaque version pour éviter d’appliquer les nouvelles FK à une base 800. |
| Montagny et imports | La reconstruction actualisée s’appuie sur les lots JSON patrimoine, prestations et suivi, les sept exports SQL en 2154 et les correspondances d’UUID. | Reconstruire le scénario fictif selon les supports directs. Pour un import réel, relever le SCR d’entrée, transformer les géométries vers le stockage, qualifier les anciens parents et contrôler les UUID et les liens de suivi. |

Les références à `021e233` figurent dans `docs/recette-init04.md`, `docs/recette-init05.md`, `docs/historique/montagny/init-03/rapport.md`, `plugin/gemapi_app/project_service.py` et `demo/data/SOURCES.md`.

## Rattachement des objets patrimoniaux

| Famille | Digue | Ouvrage AH | Stockage AH | Section AH | Site terrestre | Cours d’eau ordinaire | Supports par fiche |
|---|---|---|---|---|---|---|---|
| Parties physiques | Oui | Oui | Non | Oui | Non | Non | 1 |
| Structures constitutives | Oui | Oui | Oui | Oui | Non | Non | 1 |
| Ouvrages hydrauliques | Oui | Oui | Oui | Oui | Non | Non | 1 |
| Ouvrages particuliers | Oui | Oui | Oui | Oui | Oui | Non | 0..1 |
| Équipements de mesure | Oui | Oui | Oui | Oui | Non | Non | 0..1 |
| Cheminements | Oui | Oui | Oui | Oui | Oui | Non | 1 |
| Végétation | Oui | Oui | Oui | Oui | Oui | Non | 1 |
| Tronçons virtuels | Oui | Non | Non | Non | Non | Non | 1 |

Sur chaque fiche, les FK de support sont alternatives. Un ouvrage particulier ou un instrument historiquement autonome peut garder tous ses parents NULL. Un composant n’a pour parent ni un autre composant, ni un SE, ni un AH générique, ni un secteur analytique. Le SE porte la digue. L’AH porte ses ouvrages, stockages et sections, chacun avec son identité. Un AH peut avoir plusieurs zones de stockage. La position d’un panneau sur une risberme ou d’une structure sur une berge peut être étudiée ultérieurement par intersection, inclusion, proximité ou projection. Elle n’ajoute aucune appartenance patrimoniale.

### Parties physiques, structures et référentiels

Les **sept** types de partie sont admis sur chacune des digues, des ouvrages AH et des sections AH. Une berge, un talus ou une crête peut ainsi appartenir directement à une section. Le stockage n’admet aucune partie physique. Il peut porter une structure si elle existe. Les **douze** types de structure sont admis sur leurs quatre supports. Leur classement constructif est unique. Fonction, matériau principal facultatif, position et source décrivent la structure identifiée. Aucun indicateur d’applicabilité ni aucune correspondance type–matériau ne sont à gérer. La compatibilité technique type–matériau est reportée.

La digue, l’ouvrage AH et la partie physique ne portent aucun triplet de description sommaire de constitution, fonction et matériau. Les autres attributs canoniques retenus pour une partie, dont ses propres côté, position, rive, typologie, source et axe de repérage, gardent leur sens. La restriction canonique de champs sur la crête et les contrôles de validité de forme portent sur la description de la fiche. Ils ne restreignent pas le choix du support.

| Ancien champ de `troncons` | Destination lors d’une reprise réelle |
|---|---|
| Identité, géométrie, désignation, commentaire, dates, validation, version, attribution | Reprendre sur l’occurrence physique attestée. Un talus décrit comme enroché peut conserver son unique UUID et ses suivis. Son descriptif seul ne crée aucune seconde fiche. |
| `type_troncon_id`, typologie, rive, côté, position, source, `geometry_reperage` | Conserver les attributs retenus de la partie, dont sa ligne de repérage native distincte de sa géométrie. Pour une ancienne structure autonome, instruire les champs propres au profil qui n’ont pas d’équivalent. |
| `nature_id`, `fonction_id`, `materiau_id` | Si la source décrit réellement une structure autonome, qualifier respectivement son type constructif, sa fonction et son matériau. Une simple description sur la partie relève de l’information historique utile à l’import. |
| Valeurs hautes et basses des trois dimensions, `num_couche` | Garder les valeurs sources utiles avec l’UUID et leur rôle précis dans le travail de reprise. Aucun éclatement haut/bas, aucune couche ou géométrie nouvelle déduite. |

Les listes actives comprennent aussi **25 matériaux, 23 types d’ouvrage hydraulique, 13 types d’ouvrage particulier et 10 types de cheminement**. PNT signifie « Pont / passerelle ». Les regroupements de matériaux sont GRA/CON → CON, LIM/SIL → LIM, ROD/ROA/MOE → ROC, BET/PBJ/DEB → BET et VET/VGE/VGA/VGB → VET. NAT, TUY, MAD, PJK, GRI et LSB sont retirés sans équivalence. La géométrie d’un objet ou le retrait d’un code ne suffit pas à choisir IND. Les références sources conservent leur libellé et leur précision d’origine dans la [correspondance des catalogues](lot08/referentiels.md).

### Sections AH et digues

**Montagny, scénario fictif.** Pour générer une section, retenir toute la portion linéaire du cours d’eau située dans le stockage identifié, de l’entrée à la sortie. Projeter ces deux extrémités sur le cours orienté. Aucune réduction arbitraire des fractions. Une section enregistre un seul intervalle continu. Si le cours sort du bassin puis y rentre, conserver les portions disjointes comme intervalles distincts lorsque leurs limites sont identifiables. Un simple contact ponctuel ne forme pas une section. Un cas ambigu appelle une vérification du scénario. Ne jamais réunir des portions en traçant une ligne à travers la lacune.

**Données réelles.** Le gestionnaire choisit de créer une section et en fixe les limites sur le cours d’eau. La section porte les FK obligatoires vers l’AH et le cours d’eau, les deux fractions ordonnées, le cliché de la ligne, sa signature, la révision, le validateur et la date. La validation est explicite. Le stockage n’est ni une FK ni une condition d’intersection. L’intersection complète de Montagny reste une règle de génération de ce jeu fictif.

**Digue.** La digue garde son tracé propre facultatif et son repère hydrographique facultatif et unique. Les interruptions aux confluences relèvent des géométries de démonstration. La reconstruction doit respecter les interruptions effectivement dessinées, sans inventer de continuité. Si un tracé interrompu ne peut être rendu fidèlement par la ligne simple retenue, qualifier le dessin fictif et laisser le tracé propre absent tant qu’il est indéterminé. Un repère sur rivière ne le remplace pas. Une dégradation réelle peut faire l’objet d’un désordre. Aucune table de portions ou règle de confluence n’est nécessaire.

## Suivi et prestations

Les désordres, visites directes et prestations admettent les douze cibles suivantes : digue, ouvrage AH, stockage AH, section AH, site terrestre, partie physique, structure constitutive, ouvrage hydraulique, ouvrage particulier, équipement de mesure, cheminement et végétation. Un désordre a exactement une cible. Une observation vise soit un de ces objets, soit un désordre. Une prestation admet en plus un cours d’eau ordinaire et possède une seule cible au commit. Un suivi ne peut pas viser un tronçon virtuel. Une observation conserve sa propre date et son UUID, sans nouvelle géométrie. Les photos de visite restent liées à l’observation. Les deux emplacements de photo de prestation et leurs commentaires restent sur la prestation.

**Une seule géométrie de prestation.** À l’enregistrement, la transaction conserve dans `prestations.geom` la forme effectivement utilisée, obligatoire, et dans `origine_mesures` l’une des deux provenances suivantes.

| Provenance | Valeur de `geom` | Mesures |
|---|---|---|
| `Prestation` | Géométrie propre de la prestation | Calculées sur ce dessin et arrêtées sur la fiche. |
| `Patrimoine de rattachement` | Copie de la géométrie récupérée sur l’objet explicitement ciblé | Calculées sur cette copie et arrêtées sur la même fiche. |

`capture_le` date la récupération effective de la géométrie. Pour une saisie courante, il correspond à l’enregistrement. À l’import, une forme retrouvée sur le parent à la date d’extraction porte cet instant réel. Elle n’atteste pas la forme du parent à la date ancienne de l’intervention. Pour chaque famille, résoudre la géométrie propre au bien ciblé, par exemple la ligne validée d’une section AH ou le tracé propre d’une digue. Si le support existe sans géométrie, le dessin propre reste possible. Si aucune forme n’est récupérable, la fiche ne satisfait pas le contrat courant : la saisir avec une forme attestée ou la qualifier en amont d’un import.

La fiche utilise un seul BLOB spatial et un seul discriminant de provenance. La présence de la géométrie découle de son caractère obligatoire. Elle demeure indépendante de la géométrie actuelle du parent. Les modifications de ce dernier ne réactualisent ni la copie ni ses mesures. `nombre_points`, `longueur_m`, `surface_m2`, `surface_ha` et les types géométriques se lisent selon la dimension de la forme enregistrée. Conserver la quantité décimale déclarée et son unité, même lorsqu’elles diffèrent du type ou de la mesure de la géométrie. Une discordance réelle entre anciennes mesures publiées et forme aujourd’hui récupérable doit être documentée avant reprise.

## Tronçons virtuels de digue

`troncons_virtuels(id, digue_id, debut_m, fin_m)` décrit un secteur par ses deux abscisses curvilignes sur le tracé orienté de la digue. Pour une longueur métrique L, afficher la ligne calculée par `ST_Line_Substring(digues.geom, debut_m/L, fin_m/L)`. La digue peut rester sans secteur, et des intervalles peuvent rester découverts. Lorsqu’un secteur existe, le tracé doit être exploitable et les limites doivent satisfaire **0 ≤ début < fin ≤ L**.

Vérifier sur l’état final de l’édition que les intérieurs des intervalles d’une même digue ne se chevauchent pas. L’unicité de (digue, début) ne suffit pas à ce contrôle. Appliquer la convention **[début, fin[**, avec inclusion de la dernière borne si elle coïncide avec l’extrémité finale de la digue. Un point sur une limite commune compte une seule fois. Une correction ou inversion du tracé exige la revalidation des limites sur le tracé orienté résultant. Le redécoupage ne modifie ni les objets patrimoniaux ni leurs suivis. Les intersections, projections et bilans sont calculés à la demande. Les interfaces de création, de modification et de suppression seront étudiées dans GEMAPI-QGIS puis GEMAPI-app.

**Exemple.** Une prestation de 350 à 650 m sur une digue de 1 000 m déclare 320 m de travaux. Des limites à 0, 400, 700 et 1 000 m donnent deux longueurs d’intersection, 50 et 250 m. Après redécoupage à 0, 500 et 1 000 m, elles deviennent 150 et 150 m. Dans les deux cas, le bilan de la digue compte une prestation, 300 m géométriques et 320 m déclarés.

## Reconstruction fictive et imports réels

Le mobilier est absorbé par `ouvrages_particuliers`. BAT/CAV/MOU convergent vers BAT, AUT vers IND. BOR/BOK/BRE et CLO/BAR/POR/OBS gardent chacun leur sens. ESC peut rejoindre les cheminements, PAS les ouvrages hydrauliques comme passe à poissons. OUA, dont le sigle CIC demeure inexpliqué, reste hors du catalogue actif. Une occurrence éventuelle demande qualification lors de l’import.

| Situation | Conduite à tenir |
|---|---|
| Ancienne démonstration | Le panneau sur risberme peut recevoir un support autorisé à la reconstruction. L’ancien escalier peut devenir un cheminement directement porté par la digue. Conserver l’identité de l’escalier et sa visite. Les deux photos de cette visite appartenaient à un scénario antérieur. INIT-06 en compte zéro sur cette visite. Aucun lien permanent panneau–risberme ou cheminement–crête. |
| Ancienne association fonctionnelle | `ouvrages_hydrauliques__objets_lies` sort intégralement de la cible, avec ses clés, ses index et la contrainte de BERGE typée. Le témoin canonique de Montagny ne contient aucune ligne dans cette table. Si une source réelle en contient, relever l’identité de l’association, son propriétaire, sa cible et son rôle. En apprécier l’utilité avec le gestionnaire dans le dossier d’import. Aucune relation métier de substitution. |
| Suivi d’un objet reclassé | Conserver l’UUID de l’objet et celui du suivi, identifier la famille d’arrivée puis renseigner la FK précise. Un désordre sur une partie physique reste sur cette partie reconnue. Une intersection ou l’élimination d’un ancien parent ne suffit pas à réaffecter un suivi à la digue entière. |
| Données effectivement reprises | Comparer les UUID, géométries natives et SCR, clés sources et classes regroupées, visites, prestations et preuves hydrographiques. Vérifier la clé relative, le crédit, le commentaire, la position et le contenu du fichier pour chacune des associations photographiques. Une quantité déclarée reste indépendante de la mesure spatiale. En cas d’ambiguïté, garder les faits source utiles et soumettre le cas au gestionnaire avant import. |

La correspondance de colonnes couvre la source entière, y compris les colonnes d’associations supprimées et les valeurs hautes/basses sans destination courante. Elle sert à instruire les imports. Le modèle actif ne comporte ni archive, ni registre générique d’exceptions SIRS, ni obligation de conserver artificiellement les relations d’une démo fictive.

## Contrôle documentaire et clôture

Au commit historique e59c24f, la commande ci-dessous installe les catalogues en mémoire, contrôle les FK de chaque famille, les nomenclatures et les rattachements de suivi, puis compare les quatre annexes et les huit sources Mermaid à leur définition.

```sh
python3 -B experiments/schema-physique/lot08/documenter.py --verifier
```

Le contrôle indépendant a confronté les cellules de la matrice aux FK installées et les 453 colonnes sources à la correspondance. Les essais en mémoire ont admis les 21 couples type de partie/support et les 48 couples type de structure/support, ainsi que les deux provenances de prestation. Ils ont refusé les doubles cibles et une prestation sans géométrie. Les huit sources ont été rendues avec Mermaid CLI 12.0.0 (Mermaid 12.2.0). La relecture du SVG relationnel retrouve 49 tables, 454 attributs et 112 liens.

La qualification porte sur la définition documentaire. Les contrôles interlignes des secteurs, la copie transactionnelle de la géométrie de prestation, les parcours d’édition, la validation d’un import et les recettes applicatives relèvent du chantier suivant. Les données réelles sans forme de prestation récupérable et les dessins fictifs disjoints sont des difficultés de données identifiées. Elles ne demandent aucun arbitrage supplémentaire sur le schéma.
