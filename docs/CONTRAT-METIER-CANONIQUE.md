# Contrat métier canonique GEMAPI — modèle 917

Ce document consolide les règles métier validées au modèle 917 pour l’édition complète. Il s’applique indépendamment du moteur de stockage. Le schéma SQLite et le dictionnaire décrivent l’implémentation vérifiable. Les transmissions PostgreSQL décrivent les évolutions à reprendre et les points à qualifier sur ce moteur. [Schéma](../model/schema.sql) · [Dictionnaire des champs, contraintes et valeurs](../model/dictionnaire.md) · [Rapport 917](GEMAPI-REFERENTIELS-01.md)

Les documents numérotés restent les archives des décisions, migrations et qualifications de leur version. Pris isolément, ils ne constituent plus le contrat actuel. En particulier, le 908 remplace le partage de chemin photo admis en 907, le 909 sépare l’auteur de saisie du responsable métier, le 910 simplifie la validation de la section AH, le 913 admet les emprises associatives mixtes et le 914 réserve l’exclusivité aux **contributions à l’emprise**. La présence d’un lien ne commande plus à elle seule une capture. [Transmissions 905 à 917](#historique-des-transmissions)

## Périmètre du catalogue

Le catalogue canonique compte **48 tables**, réparties entre **46 tables métier et référentiels applicatifs** et **2 tables techniques**. Les extensions spatiales du moteur peuvent installer leurs propres métadonnées hors de ce périmètre. Les vues, projections cartographiques et index ne comptent pas comme tables métier.

| Ensemble | Nombre | Contenu |
| --- | ---: | --- |
| Inventaire d’objets | 20 | Seize familles patrimoniales, prestations, désordres, observations et photographies |
| Associations secondaires | 2 | `desordres_prestations`, `prestations_objets` |
| Périmètres territoriaux | 2 | `contour_administratif`, `bassin_hydrographique` |
| Référentiels applicatifs | 22 | Communes, techniciens, prestataires et dix-neuf nomenclatures |
| Tables techniques SQLite/QGIS | 2 | `_ecriture` pour encadrer les écritures, `_qgis_types` pour déclarer les types des projections cartographiques |

## Patrimoine et filiations

Les quatre racines sont les systèmes d’endiguement, les aménagements hydrauliques (AH), les cours d’eau et les sites terrestres. Les systèmes et AH sont des unités sans géométrie propre. La catégorie d’AH, facultative, est portée par l’AH. Les sections, ouvrages et stockages sont des composants structurants de l’AH. Dans le tableau, « principaux structurants » désigne les **cinq** familles suivantes : digues, sections AH, ouvrages AH, stockages AH et sites terrestres. Les **sept** familles secondaires sont détaillées dans les lignes allant des parties physiques à la végétation.

Chaque objet hors racine a exactement un parent dans l’ensemble admissible. Tout parent peut exister sans enfant. Un cours d’eau renseigné sur un AH ou une digue est une référence descriptive. Les périmètres et communes fournissent un contexte territorial. Les relations spatiales et les associations secondaires ne créent aucune filiation.

| Famille | Parent direct autorisé | Géométrie métier |
| --- | --- | --- |
| Système d’endiguement (`systemes`) | Racine | Sans géométrie |
| Aménagement hydraulique (`ah`) | Racine | Sans géométrie |
| Cours d’eau (`cours_eau`) | Racine | Multiligne |
| Site terrestre (`sites_terrestres`) | Racine | Multipolygone |
| Digue (`digues`) | Système d’endiguement | Ligne de longueur strictement positive |
| Tronçon virtuel (`troncons_virtuels`) | Digue | Sous-tracé calculé à partir de bornes métriques |
| Section AH (`ah_sections`) | AH | Ligne propre de longueur strictement positive |
| Ouvrage AH (`ah_ouvrage`) | AH | Ligne propre |
| Stockage AH (`ah_stockage`) | AH | Polygone propre |
| Partie physique (`parties_physiques`) | Digue, section AH ou ouvrage AH | Ligne ou surface |
| Structure constitutive (`structures_constitutives`) | Digue, section, ouvrage ou stockage AH | Ligne ou surface |
| Ouvrage hydraulique (`ouvrages_hydrauliques`) | Digue, section, ouvrage ou stockage AH | Point, ligne ou surface |
| Ouvrage particulier (`ouvrages_particuliers`) | Un des cinq principaux structurants | Point, ligne ou surface |
| Équipement de mesure (`equipements_mesure`) | Digue, section, ouvrage ou stockage AH | Point |
| Cheminement (`cheminements`) | Un des cinq principaux structurants | Ligne |
| Végétation (`vegetation`) | Un des cinq principaux structurants | Point, ligne ou surface |
| Désordre (`desordres`) | Un des cinq principaux structurants ou un secondaire | Point, ligne ou surface |
| Observation (`observations`) | Un désordre ou un des douze parents possibles d’un désordre | Sans géométrie propre |
| Prestation (`prestations`) | Un cours d’eau ou un des douze parents possibles d’un désordre | Capture obligatoire |
| Photographie (`photos`) | Une prestation ou une observation | Sans géométrie propre |

Les sept familles secondaires et les désordres admettent le simple et le multiple dans **une seule dimension** par objet. Le caractère multiple peut être conservé avec une seule partie. Les formes sont valides, non vides et en XY dans le SCR métrique de stockage. Cette édition qualifie Lambert-93 et les neuf projections coniques conformes (EPSG:2154 et 3942 à 3950). Le cours d’eau porte l’indication facultative de son sens. Sa validation calculée exige un sens confirmé et un seul tronçon géométrique. Le contour administratif et le bassin hydrographique sont des multipolygones, chacun limité à une fiche par base. Une commune est identifiée dans son référentiel par son code INSEE unique.

Pour les tronçons, les bornes respectent `0 ≤ début < fin ≤ longueur du tracé`. Des bornes adjacentes et des lacunes sont possibles. Les intérieurs ne se recouvrent pas sur une même digue. Une correction du tracé exige la revalidation explicite de ses bornes dans la même opération. Les tronçons servent à l’analyse et ne sont pas des parents de prestations. [Analyse des prestations par tronçon](historique.md)

## Identités, référentiels et écriture

- L’identité d’un objet est son UUID dans sa famille. Identités, codes stables de référentiel et désignations sont distincts. Un identifiant de couche ou de ligne cartographique n’est pas une identité métier. Une désignation explicite non vide est obligatoire pour un système, une digue, un AH, ses ouvrages, sections et stockages, un cours d’eau et un site terrestre. Un tronçon sans désignation s’identifie par ses bornes métriques. Les prestations, observations et photographies conservent leurs présentations propres.
- Les seize familles patrimoniales portent deux dates facultatives, « Début du suivi » et « Fin du suivi ». Si toutes deux existent, la fin ne précède pas le début. Ces dates ne datent ni l’intervention ni la saisie. Les tronçons et les deux périmètres territoriaux disposent de la trace de création et de modification et d’une révision. La conversion ne fabrique pas d’auteur ni d’instant historique.
- Les prestataires représentent les structures intervenantes. Les techniciens constituent le référentiel des personnes de suivi dans cette édition. Le technicien responsable d’une prestation se distingue de l’auteur de création ou de modification. En mobilité, l’auteur de la collecte et l’auteur de la réintégration restent distincts. Les champs historiques d’observateur et de photographe ont été retirés. Une attribution inconnue reste inconnue et sa provenance éventuelle se consigne dans un relevé privé.
- Les attributs de création des fiches tracées sont conservés lors d’une modification. Les attributs de modification et les révisions applicables servent à contrôler la provenance et les conflits. Dates métier, capture géométrique et dates de saisie ou d’intégration ont des significations distinctes. Les périodes respectent la chronologie lorsque les deux bornes sont renseignées. Les validations portent sur les fiches concernées. Les sections AH commencent non validées et peuvent être validées après création.
- Lors d’un transfert, contrôler la révision, le parent de départ et l’admissibilité du nouveau parent. Le transfert conserve l’UUID et s’applique atomiquement avec les éventuelles modifications dépendantes. Une opération en conflit ou invalide laisse l’état antérieur intact.
- Les dix-neuf nomenclatures couvrent catégories, types et statuts de prestation, catégories et types de désordre, côté, position, rive, fonctions, matériaux et types de structure, suites à apporter, urgences, types d’équipement de mesure, d’ouvrage hydraulique, d’ouvrage particulier, de partie physique et de cheminement, et familles de végétation. Le dictionnaire donne les codes et valeurs installés. Conserver les références et leurs clés. Quand le référentiel permet la désactivation, elle préserve l’interprétation des fiches existantes. Les nouvelles écritures utilisent un auteur actif selon le mécanisme d’habilitation de l’implémentation.

### Désignation à la création

Une désignation fournie est conservée. À défaut, enregistrer une désignation **préfixe-numéro** pour les sept familles secondaires et les désordres. Elle est modifiable. La série est propre à la famille, au préfixe et au patrimoine de rattachement remonté par filiation principale. Une digue forme une série indépendante des autres digues du même système. Les sections, ouvrages et stockages d’un même AH partagent le périmètre de cet AH. Un site terrestre a son propre périmètre. Un désordre indirect suit la même règle à travers son composant.

| Famille | Origine du préfixe | Exemple ou repli |
| --- | --- | --- |
| Partie physique | Type de partie | Talus-1 |
| Structure constitutive | Type de structure | Palplanches-1 |
| Ouvrage hydraulique | Type d’ouvrage hydraulique | Vanne-1 |
| Ouvrage particulier | Type d’ouvrage particulier | Barrière-1 |
| Équipement de mesure | Type d’équipement | Piézomètre-1 |
| Cheminement | Type de cheminement | Voie d’accès-1 |
| Végétation | Famille de végétation | Arbres-1, Herbacées-1, Buissons et arbustes-1 |
| Désordre | Code du type, unique et formé de trois lettres majuscules | EMB-1, TER-1, IFU-1, IND-1 |

Pour le type BAR « Barrière / chaîne », le préfixe est « Barrière ». Les autres composants utilisent le libellé du type ou le nom générique de leur famille en l’absence de type qualifié. Aucun code de nommage supplémentaire ne leur est attribué. Pour les désordres, l’absence de type et le type explicite « Indéfini » ont la même signification. Ils partagent le préfixe **IND** et une seule série par patrimoine principal. Sur une même digue, deux désordres non qualifiés reçoivent par exemple IND-1 puis IND-2, même si l’un est directement rattaché à un équipement. La catégorie ne subdivise pas cette série. Les anciens noms DES-n sont conservés comme tout nom renseigné. Ils ne réservent aucun numéro IND. **EMB** identifie Embâcle dans la catégorie existante des conditions d’entretien. Aucune reclassification historique n’en découle.

Prendre le plus grand suffixe décimal déjà occupé pour ce préfixe, y compris par un nom personnalisé, puis ajouter un. Commencer à 1. La suppression du maximum permet de réutiliser son numéro. Une suppression, un changement de type ou un transfert ne renumérote jamais les fiches. Les homonymes peuvent être départagés à l’affichage par un extrait de l’UUID. Seul l’UUID identifie la fiche. En conversion, réserver les noms renseignés avant de numéroter les fiches anonymes par UUID croissant. Au retour de deux missions concurrentes, refuser une nouvelle désignation automatique en conflit et demander une personnalisation explicite dans la mission. Conserver l’UUID.

### Localisation descriptive

La partie physique porte le côté. Les six autres familles secondaires, les désordres et les prestations portent le côté et la position. La rive est propre à la prestation et reste « Indéfini » sauf rattachement principal direct à un cours d’eau. Les autres familles n’héritent pas de ces valeurs par filiation. Les champs applicables sont obligatoires avec la valeur initiale `99` de leur référentiel.

| Référentiel | Codes et libellés |
| --- | --- |
| Côté | `RefCote:` + 1 Côté eau, 2 Côté terre, 5 Les deux côtés, 99 Indéfini |
| Position | `RefPosition:` + 11 Berge, 6 Talus, 8 Crête, 16 Risberme, 10 Franc-bord, 17 Lit, 7 Plusieurs parties, 18 Pied de talus, 19 Sommet de talus, 20 Corps de digue, 99 Indéfini |
| Rive | `RefRive:` + 1 Gauche, 2 Droite, 3 Les deux, 99 Indéfini |

La nature d’une partie physique relève de son type, distinct du vocabulaire de position. Les anciennes catégories supprimées et les valeurs composites ou ambiguës se traitent sur preuve lors d’une reprise. [Correspondances historiques](GEMAPI-MODELE-905-POSTGRESQL.md)

## Référentiels 917

Le [catalogue initial](../model/referentiels_917.csv) décrit les 293 entrées des 19 référentiels. Les types de prestations sont personnalisables. Les 60 types spécialisés se répartissent en six catégories métier. Le seul type Indéfini appartient à une catégorie de même nom pour respecter le rattachement obligatoire. Les 68 types de désordres relèvent de dix catégories. La catégorie filtre le choix et un changement écarte un type incompatible. Un désordre de type absent ou Indéfini garde la série IND indépendamment de la catégorie choisie.

Pied de talus, Sommet de talus et Corps de digue sont des positions. Les parties physiques conservent leurs sept types. La couverture végétale se décrit dans le patrimoine végétal. L’attribut obligatoire `vegetation.invasive` signifie « signalée comme invasive » quand il vaut 1. La valeur initiale 0 signifie « non signalée ». Le désordre VEI et cet attribut peuvent exister indépendamment. Aucun des deux ne crée ni ne renseigne automatiquement l’autre. La suite « Archivé » d’une observation ne clôt pas le désordre.

## Prestations et suivi du patrimoine

Une prestation décrit une intervention avec un type rattaché à une catégorie, un prestataire, un technicien responsable, un statut et des dates de début et de fin obligatoires. Les statuts codés sont `PLANIFIE`, `EN_COURS`, `TERMINE` et `ANNULE`. Désignation, description, localisation descriptive, quantité et unité accompagnent la fiche selon leurs règles propres. Chaque prestation a un seul patrimoine principal et une seule emprise métier, même si plusieurs représentations cartographiques sont nécessaires.

Un désordre décrit un phénomène localisé. Il porte sa propre géométrie, sa désignation, sa catégorie, son type, sa localisation descriptive et ses dates de début et de fin selon les renseignements disponibles. Catégorie et type sont facultatifs. Le parcours de saisie filtre les types selon la catégorie et refuse une catégorie incompatible avec le type renseigné. Le choix unique « Indéfini » reste disponible quelle que soit la catégorie. Les filtres et regroupements des rapports réunissent les deux représentations sous ce même libellé. Le stockage vérifie séparément l’existence de ces références. Le suivi distingue les désordres actifs, sans date de fin, et archivés, avec date de fin. Une observation exige une date métier et décrit soit le suivi d’un désordre, soit une visite directe du patrimoine. Une visite directe ne crée aucun désordre intermédiaire. Elle regroupe une désignation facultative, la date d’observation, l’urgence, le choix « Suite à apporter », un commentaire libre et les photographies associées.

L’urgence appartient à chaque observation. L’urgence est obligatoire. Le référentiel `RefUrgence:` propose 1 Faible, 3 Intermédiaire, 4 Élevée et 99 Indéfini, valeur initiale. Pour le désordre, les consommateurs de cette édition lisent l’urgence de sa dernière observation directe, par date d’observation décroissante puis UUID croissant à date égale. Cet ordre départage les fiches de façon stable. Une date identique reste insuffisante pour déduire une chronologie métier plus fine. Un désordre sans observation se distingue d’un désordre dont la dernière observation a une urgence indéfinie. [Rapports de surveillance](historique.md) · [Ordre partagé du suivi](../plugin/gemapi_qgis/suivi.py)

### Photographies

Un parent peut porter zéro à plusieurs fiches photographiques. Chaque fiche a un seul parent, un UUID indépendant du fichier, une date de prise de vue éventuelle, une désignation, un commentaire, une validation et une traçabilité. Le tri est décroissant par date de prise de vue ou, si elle manque, par date d’observation ou de fin de prestation. Départager par UUID croissant. Ne jamais écrire la date de repli dans la fiche.

Les prestations détaillées proposent zéro, une ou deux photos récentes par fiche (deux par défaut). Le synthétique reste sans photo. Pour chaque désordre, choisir aucune, les N dernières, la première et la dernière sans doublon ou toutes. Chaque image reste présentée avec son observation.

Un chemin renseigné est unique et non vide. Des originaux identiques peuvent donner des acquisitions et des chemins distincts. Un chemin absent peut représenter une fiche historique sans fichier. Une référence vers un fichier indisponible reste une référence et doit être signalée. La convention des projets locaux classe les nouvelles acquisitions sous `medias/` par filiation patrimoniale et UUID. Une prestation suit son patrimoine principal, une observation suit son patrimoine direct ou celui de son désordre. Les liens secondaires et l’origine de l’emprise sont sans incidence. Les projets conservent les chemins historiques compatibles, dont `photos/`. Corriger la fiche, changer son rattachement ou retirer sa référence ne déplace ni n’efface automatiquement le fichier. [Convention photographique](convention-photographique.md)

## Liens secondaires et emprise

Une prestation peut être liée explicitement à zéro à plusieurs désordres et, simultanément, à zéro à plusieurs composants secondaires, éventuellement de familles différentes. Un désordre ou un composant peut être lié à plusieurs prestations. Le lien en lui-même ne modifie ni l’état ni la validation des fiches ni leur filiation. Un désordre lié peut se trouver dans une autre branche. Un **nouveau lien de composant** exige que le composant appartienne directement au principal de la prestation, lequel doit être un des cinq principaux structurants. Le parcours privilégie le rattachement direct lorsqu’un composant unique est concerné. Le transfert ultérieur de ce composant préserve son lien historique. Pour changer le principal de la prestation elle-même, retirer explicitement les liens de composants avant le transfert, puis constituer les liens admissibles.

Chaque pivot porte son propre UUID, une prestation, exactement un objet lié et la trace de création. Le couple est unique dans son pivot, y compris par famille de composant. Les extrémités, l’identité et la création du lien sont immuables. Corriger une extrémité exige un retrait et une création. Un lien maintenu garde son UUID et peut changer de rôle. Les pivots ne portent ni révision individuelle ni journal des liens retirés. L’écriture vérifie l’état initial de la collection, avec ses rôles.

Le champ obligatoire `contribue_emprise` distingue le **lien informatif** (faux) de la **source géométrique** (vrai). Chaque contributeur est associé à la prestation. Une seule catégorie parmi composants et désordres peut contribuer dans l’état final.

| Mode choisi | Origine conservée | Sources contributrices |
| --- | --- | --- |
| Ensemble du patrimoine principal | `Patrimoine de rattachement` | Aucune. Copier la géométrie du principal lors de la capture. |
| Localisation saisie | `Prestation` | Aucune. Enregistrer la forme propre. |
| Géométrie des objets liés sélectionnés | `Composants associés` | Un ou plusieurs composants cochés. |
| Géométrie des objets liés sélectionnés | `Désordres associés` | Un ou plusieurs désordres cochés. |

Une capture porte une forme XY valide, non vide et son instant `capture_le`. Les modes propre et principal acceptent les formes simples et multiples usuelles dans une seule dimension. Une collection géométrique est réservée à l’origine associative. Une source unique conserve sa géométrie et son type, y compris un multiple à une partie. Pour plusieurs sources, unir les formes par dimension, dédupliquer les points et dissoudre les recouvrements linéaires ou surfaciques. Réunir ensuite les résultats des différentes dimensions sans union globale, afin de conserver les points ou lignes couverts par des surfaces. L’implémentation SQLite expose la forme des sources actuelles dans `v_emprises_associations`.

Le cliché enregistré et ses mesures font foi pour l’historique. Une correction descriptive ou photographique, le déplacement ou transfert d’une source et l’ajout ou retrait d’un lien informatif ne recapturent pas. Un changement effectif de l’ensemble contributif exige une nouvelle capture conforme dans la même transaction. Le retrait de la dernière source impose un mode non associatif explicite. Le filtre de sélection agit uniquement sur les résultats proposés et garde les fiches déjà liées visibles, même hors période. Il utilise la date de début métier, propose du début de prestation moins sept jours à la fin plus sept jours, accepte des bornes libres et une désactivation, et permet d’inclure les non datés. L’application du filtre aux composants est désactivée initialement.

## Mesures, quantités et restitution

- Les mesures historiques d’une prestation sont calculées sur son cliché, par dimension. Compter les points, mesurer les longueurs en mètres et les surfaces en mètres carrés, avec conversion des surfaces en hectares. Une dimension absente donne une valeur absente. Une capture mixte peut porter les trois mesures. Nombre de formes, nombre de liens, nombre de sources et quantité déclarée restent distincts.
- Une prestation possède au plus une quantité déclarée et une unité associée. La quantité est indépendante des mesures mesurées et du nombre d’objets concernés. Les bilans regroupent les quantités sommables par unité et identifient les valeurs non sommables. Une nouvelle quantité saisie doit être finie. Le stockage permet de conserver des valeurs historiques non finies, signalées à part dans les bilans.
- Les longueurs des sections AH et surfaces des stockages sont calculées sur leur géométrie actuelle. Le total de stockage par AH est la somme des surfaces de ses stockages, même en cas de recouvrement, avec zéro en leur absence. L’unité de référence du calcul est le mètre ou le mètre carré. Les surfaces sont aussi exposées en hectares ou kilomètres carrés selon la fiche. Ces mesures en cours ne réécrivent aucun cliché de prestation.
- Les fiches détaillées nomment les objets liés et distinguent leurs rôles. Les rapports synthétiques comptent chaque prestation par UUID et classent par principal. Plusieurs lignes cartographiques ou des liens multiples ne multiplient pas les mesures ni les quantités. Une restitution par tronçon peut compter une prestation dans plusieurs groupes. Le total général déduplique les UUID et distingue intersection et mesure historique. Il n’y a pas de proratisation automatique de la quantité déclarée.

## Conservation, suppression et échange

Toute référence obligatoire doit désigner un objet existant et admissible. Les suppressions sont restrictives pour les dépendances référencées. Retirer les liens secondaires explicitement avant suppression d’un objet lié. Conserver les observations et photographies dépendantes, ou traiter leur retrait ou réaffectation selon les règles de parent avant suppression. Une désactivation de référence ou un archivage métier conserve l’accès à l’historique. Le modèle ne prescrit pas de durée générale de conservation, ni de purge automatique des fichiers ou des liens.

Au retour terrain, comparer l’état au départ, le retour et l’état canonique. Les suppressions doivent être explicites. Une réintégration déjà appliquée ne produit pas de seconde écriture. Si un lien manque au périmètre d’une mission sélective, l’édition du principal, du mode, des liens et du cliché, ainsi que la suppression, restent verrouillées. Les corrections descriptives, de statut, de quantité et de photos restent possibles. Les liens non transférés, médias restés au bureau et captures historiques restent conservés. [Convention photographique et compatibilité des missions](convention-photographique.md)

Une base 913 conforme peut être convertie hors place. Ses liens existants étaient tous contributifs et reprennent ce rôle, avec les UUID, clichés et mesures conservés. Ce constat est propre aux bases conformes au modèle 913. Les 232 emprises projetées de la reprise CouchDB restent à qualifier individuellement. Les anciennes désignations concurrentes, identités incertaines ou emprises sans provenance documentée nécessitent un arbitrage sur les données sources. Le contrat ne fixe pas de règle de reclassement automatique pour ces cas. [Transmission CouchDB](GEMAPI-MODELE-914-COUCHDB.md)

## Historique des transmissions

| Modèle | Évolution documentée |
| --- | --- |
| [905](GEMAPI-MODELE-905-POSTGRESQL.md) | Filiations, désignations et localisation relative |
| [906](historique.md) | Désignation et longueur des sections AH |
| [907](historique.md) · [908](historique.md) | Fiches photographiques et unicité du chemin |
| [909](historique.md) · [910](historique.md) | Auteurs, techniciens et validation des sections AH |
| [911](historique.md) · [912](historique.md) | Pivots secondaires, rattachement principal et premières captures associatives |
| [913](historique.md) · [914](historique.md) | Captures mixtes et rôle contributif indépendant des liens |
| [915](historique.md) | Suppression de la référence externe des digues |
| [916](GEMAPI-MODELE-916-POSTGRESQL.md) | Suivi, nomenclatures, désignations enregistrées et tri chronologique des photographies |
| [917](GEMAPI-REFERENTIELS-01-MIGRATION.md) | Nomenclatures, qualification historique, signalement de végétation invasive et transmission PostgreSQL |
