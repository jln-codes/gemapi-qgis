# Contrat métier canonique GEMAPI — modèle 925

Ce document consolide les règles métier validées au modèle 925 pour l’édition complète. Il s’applique indépendamment du moteur de stockage. Le schéma SQLite et le dictionnaire décrivent l’implémentation vérifiable. [Schéma](../model/schema.sql) · [Dictionnaire des champs, contraintes et valeurs](../model/dictionnaire.md) · [Référentiels et ressources 925](../model/README.md#ressources-officielles-du-modèle-925)

Les éditions et bancs s’appuient sur les règles du modèle courant.

## Périmètre du catalogue

Le catalogue canonique compte **51 tables**, réparties entre **49 tables métier et référentiels applicatifs** et **2 tables techniques**. Les extensions spatiales du moteur peuvent installer leurs propres métadonnées hors de ce périmètre. Les vues, projections cartographiques et index ne comptent pas comme tables métier.

| Ensemble | Nombre | Contenu |
| --- | ---: | --- |
| Inventaire d’objets | 21 | Dix-sept familles patrimoniales, prestations, désordres, observations et photographies |
| Associations secondaires | 1 | `prestations_objets` |
| Périmètres territoriaux | 2 | `contour_administratif`, `bassin_hydrographique` |
| Référentiels applicatifs | 25 | Communes, techniciens, prestataires et vingt-deux nomenclatures |
| Tables techniques SQLite/QGIS | 2 | `_ecriture` pour encadrer les écritures, `_qgis_types` pour déclarer les types des projections cartographiques |

## Patrimoine et filiations

Les cours d’eau possèdent un texte libre facultatif **source** pour l’origine de la donnée dans Traçabilité. Les dates de suivi ne leur sont pas applicables.

Les quatre racines sont les systèmes d’endiguement, les aménagements hydrauliques (AH), les cours d’eau et les milieux naturels. Les systèmes et AH peuvent disposer d’une emprise géographique propre, facultative, de type MultiPolygon XY. La catégorie d’AH, facultative, est portée par l’AH. Les sections, ouvrages et stockages sont des composants structurants de l’AH. Dans le tableau, « principaux structurants » désigne les **cinq** familles suivantes : digues, cours d’eau AH, ouvrages AH, zones de stockage AH et milieux naturels. Les **huit** familles secondaires sont détaillées dans les lignes allant des parties physiques à la végétation.

Une emprise SE ou AH renseignée est valide, non vide et dans le SCR de stockage. Elle peut comprendre plusieurs parties disjointes. Elle est définie indépendamment des enfants et des zones protégées, sans calcul automatique, contrainte de containment, égalité ni obligation de renseignement. Les familles admissibles aux rattachements des désordres, observations et prestations demeurent inchangées.

Chaque objet hors racine a exactement un parent dans l’ensemble admissible. Tout parent peut exister sans enfant. Un cours d’eau renseigné sur un AH ou une digue est une référence descriptive. Les périmètres et communes fournissent un contexte territorial. Les relations spatiales et les associations secondaires ne créent aucune filiation.

| Famille | Parent direct autorisé | Géométrie métier |
| --- | --- | --- |
| Système d’endiguement (`systemes`) | Racine | MultiPolygon facultatif |
| Aménagement hydraulique (`ah`) | Racine | MultiPolygon facultatif |
| Cours d’eau (`cours_eau`) | Racine | Multiligne |
| Milieu naturel (`milieux_naturels`) | Racine | Multipolygone |
| Digue (`digues`) | Système d’endiguement | Ligne de longueur strictement positive |
| Tronçon (`troncons_virtuels`) | Digue | Sous-tracé calculé à partir de bornes métriques |
| Cours d’eau AH (`ah_sections`) | AH | Ligne propre de longueur strictement positive |
| Ouvrage AH (`ah_ouvrage`) | AH | Ligne propre |
| Zone de stockage AH (`ah_stockage`) | AH | Polygone propre |
| Partie physique (`parties_physiques`) | Digue, cours d’eau AH ou ouvrage AH | Ligne ou surface |
| Structure constitutive (`structures_constitutives`) | Digue, section, ouvrage ou zone de stockage AH | Ligne ou surface |
| Ouvrage hydraulique (`ouvrages_hydrauliques`) | Digue, section, ouvrage ou zone de stockage AH | Point, ligne ou surface |
| Ouvrage particulier (`ouvrages_particuliers`) | Un des cinq principaux structurants | Point, ligne ou surface |
| Réseaux et équipements (`reseaux_equipements`) | Un des cinq principaux structurants | Point, ligne ou surface |
| Équipement de mesure (`equipements_mesure`) | Digue, section, ouvrage ou zone de stockage AH | Point |
| Cheminement (`cheminements`) | Un des cinq principaux structurants | Ligne |
| Végétation (`vegetation`) | Un des cinq principaux structurants | Point, ligne ou surface |
| Désordre (`desordres`) | Un des cinq principaux structurants ou un secondaire | Point, ligne ou surface propre ou héritée |
| Observation (`observations`) | Un désordre ou un des treize parents possibles d’un désordre | Géométrie propre facultative sur patrimoine, interdite sur désordre |
| Prestation (`prestations`) | Un cours d’eau ou un des treize parents possibles d’un désordre | Géométrie effective obligatoire |
| Photographie (`photos`) | Une prestation ou une observation | Sans géométrie propre |

Les huit familles secondaires et les désordres admettent le simple et le multiple dans **une seule dimension** par objet. Le caractère multiple peut être conservé avec une seule partie. Les formes sont valides, non vides et en XY dans le SCR métrique de stockage. Cette édition qualifie Lambert-93 et les neuf projections coniques conformes (EPSG:2154 et 3942 à 3950). Le cours d’eau porte l’indication facultative de son sens. Sa validation calculée exige un sens confirmé et un seul tronçon géométrique. Le contour administratif et le bassin hydrographique sont des multipolygones, chacun limité à une fiche par base. Une commune est identifiée dans son référentiel par son code INSEE unique.

Une digue peut rester sans subdivision. Sinon, seule la borne de début en mètres est stockée. Les bornes uniques commencent à zéro, dans l’ordre du tracé orienté. Chaque fin est le début suivant ou la longueur de la digue. L’ensemble couvre la digue sans vide, recouvrement ni longueur nulle. Ajouter une séparation scinde le tronçon. La déplacer ajuste ses deux voisins sans les permuter. Supprimer un tronçon intérieur déplace la borne suivante au milieu de l’intervalle supprimé. À une extrémité le voisin reçoit toute la longueur. La suppression du dernier tronçon retire le découpage. Conserver les identités et attributs des survivants. Tout changement du tracé exige une vérification explicite des bornes sans recalage proportionnel. Ces subdivisions analytiques ne sont jamais des parents métier.

### Réseaux et équipements

Les deux éditions autorisent la digue, le cours d’eau AH, l’ouvrage AH et la zone de stockage AH. Seule l’édition complète ajoute le milieu naturel. Nature, service et implantation sont trois références indépendantes, obligatoires et initialisées à `IND`. Les réseaux de distribution, d’assainissement, électriques et de télécommunications relèvent de cette famille, sans topologie. Les organes hydrauliques restent classés selon leur fonction dans l’ouvrage. Les instruments relèvent de la mesure. Panneaux, clôtures, socles indépendants et mobilier restent des ouvrages particuliers. Les règles de reprise figurent dans le [contrat de chargement](../model/README.md#chargement-externe).

## Identités, référentiels et écriture

- L’identité d’un objet est son UUID dans sa famille. Identités, codes stables de référentiel et désignations sont distincts. Un identifiant de couche ou de ligne cartographique n’est pas une identité métier. Une désignation explicite non vide est obligatoire pour un système, une digue, un AH, ses ouvrages, sections et stockages, un cours d’eau et un milieu naturel. Un tronçon sans désignation s’identifie par ses bornes métriques. Les prestations, observations et photographies conservent leurs présentations propres.
- Le début du suivi est obligatoire pour les systèmes, digues, aménagements hydrauliques, ouvrages AH, zones de stockage AH, cours d’eau AH, huit familles secondaires et, en édition complète, milieux naturels. La fin est facultative et ne précède pas le début. Les dates sont calendaires, au format ISO. Elles décrivent le suivi, indépendamment de la date de construction ou d’apparition. Les périodes des parents et enfants sont indépendantes. Elles ne bornent ni désordres, ni prestations, ni observations. Les cours d’eau génériques et les tronçons sont dépourvus de dates de suivi. Les tronçons constituent un découpage analytique continu du tracé de la digue. Leur identité, leur désignation, leurs bornes métriques et leur traçabilité technique sont conservées lors de la reprise du modèle 922 vers 923.
- La création propose la date locale, modifiable. Une modification ordinaire, un transfert et un reclassement entre composants conservent les dates. Lors du reclassement d’un désordre en composant, renseigner le début du suivi patrimonial séparément. Préserver les dates du désordre dans les informations spécifiques soumises à confirmation.
- Les tronçons et les deux périmètres territoriaux disposent de la trace de création et de modification et d’une révision. La conversion ne fabrique pas d’auteur ni d’instant historique.
- La référence de prestataire demeure obligatoire. « Indéfini » signale un prestataire inconnu. Faucardage et Entretien général relèvent de la catégorie Entretien. Les prestataires représentent les structures intervenantes. Les techniciens constituent le référentiel des personnes de suivi dans cette édition. Le technicien responsable d’une prestation se distingue de l’auteur de création ou de modification. En mobilité, l’auteur de la collecte et l’auteur de la réintégration restent distincts. Les champs historiques d’observateur et de photographe ont été retirés. Une attribution inconnue reste inconnue et sa provenance éventuelle se consigne dans un relevé privé.
- Les attributs de création des fiches tracées sont conservés lors d’une modification. Les attributs de modification et les révisions applicables servent à contrôler la provenance et les conflits. Dates métier, capture géométrique et dates de saisie ou d’intégration ont des significations distinctes. Les périodes respectent la chronologie lorsque les deux bornes sont renseignées. Les validations portent sur les fiches concernées.
- Dans les tables disposant du champ métier `valid`, une création au bureau commence validée, sauf choix explicite de l’utilisateur. Cette règle inclut les cours d’eau AH, dont les contraintes géométriques restent obligatoires. Les acquisitions terrain, les imports historiques et les reclassements commencent avec une validation à revoir. Les modifications ordinaires au bureau conservent la valeur enregistrée, y compris NULL, sauf modification explicite de la validation. Le remplacement d’une image enregistrée propose une remise à vérifier. Au retour terrain, une création, une modification géométrique ou de rattachement, une modification significative de désordre ou d’observation et un changement d’image nécessitent une nouvelle vérification. Les précisions descriptives sans incidence et les fiches inchangées conservent leur validation. Les valeurs par défaut SQL demeurent conservatrices pour les chargements externes.

### Réorganisation au bureau

- **Changement de dimension.** Les parties physiques et structures constitutives admettent ligne et surface. Les ouvrages hydrauliques, ouvrages particuliers, réseaux et équipements et la végétation admettent point, ligne et surface. Un même objet conserve son identité, son parent, ses attributs et ses liens. SQLite remplace ses colonnes de dessin dans une seule écriture sous révision. Les localisations et emprises héritées suivent le nouveau dessin. Les dessins propres et captures historiques restent indépendants.
- **Observation directe → désordre.** Créer un désordre sous le même patrimoine à la date de l’observation, avec sa désignation et le type Indéfini. Son dessin reçoit la géométrie propre de l’observation si elle existe. L’observation devient la première observation de ce désordre et conserve identité, photographies, date, commentaires, urgence et suites. Les deux fiches sont à vérifier.
- **Désordre → observation.** Après aperçu et confirmation du retrait du désordre, conserver et rattacher directement au patrimoine son unique observation à urgence Indéfini. Reporter le dessin du désordre ou garder la localisation héritée. Reporter la désignation et le commentaire dans les champs disponibles et remettre l’observation à vérifier. Exiger une date de début identique à la date d’observation, aucune date de fin, aucune prestation associée et des champs spécifiques au désordre vides ou à leur valeur par défaut. Refuser les désignations et commentaires distincts, les observations multiples et tout autre cas où une information ne peut être reportée. L’identité de l’observation et les références photographiques sont conservées.
- Les conversions composent des opérations contrôlées dans une seule transaction. Les révisions et références présentées à l’aperçu sont contrôlées de nouveau avant écriture. Les sessions natives incompatibles et les écritures depuis un projet dérivé sont interdites. Ces règles constituent la base de convergence fonctionnelle à transmettre à GEMAPI-App, dont le stockage PostgreSQL reste indépendant.
- Lors d’un transfert, contrôler la révision, le parent de départ et l’admissibilité du nouveau parent. Le transfert conserve l’UUID et s’applique atomiquement avec les éventuelles modifications dépendantes. Une opération en conflit ou invalide laisse l’état antérieur intact.
- Les vingt-deux nomenclatures couvrent catégories, types et statuts de prestation, catégories et types de désordre, côté, position, rive, fonctions, matériaux et types de structure, suites à apporter, urgences, types d’équipement de mesure, d’ouvrage hydraulique, d’ouvrage particulier, de partie physique et de cheminement, familles de végétation, natures, services et implantations de réseau. Le dictionnaire donne les codes et valeurs installés. Conserver les références et leurs clés. Quand le référentiel permet la désactivation, elle préserve l’interprétation des fiches existantes. Les nouvelles écritures utilisent un auteur actif selon le mécanisme d’habilitation de l’implémentation.

### Domaines de valeurs

- **Dates civiles** : toute valeur renseignée doit représenter une date calendaire valide et finie, comprise entre le 0001-01-01 et le 9999-12-31 inclus. Les dates inexistantes, l’année 0000, les années hors domaine et les valeurs infinies ne sont pas admissibles. Les dates civiles restent distinctes des horodatages techniques.
- **Références photographiques.** Un chemin renseigné doit contenir au moins un caractère extérieur à la propriété Unicode `White_Space`. Une chaîne vide ou exclusivement composée de blancs est interdite. L’ensemble exact, indépendant de la locale et de la collation, comprend les 25 points de code suivants (plages inclusives) selon le [DDL PostgreSQL 909](https://github.com/jln-codes/gemapi-app/blob/54627fe083e24d373da6cefadb0690bb93886fff/model/schema_v0.9.9.sql) — `U+0009` à `U+000D`, `U+0020`, `U+0085`, `U+00A0`, `U+1680`, `U+2000` à `U+200A`, `U+2028`, `U+2029`, `U+202F`, `U+205F` et `U+3000`. Conserver à l’identique les chemins valides, y compris les blancs initiaux et finaux, et les fichiers référencés.
- **Instant d’acquisition géométrique.** `prestations.capture_le` représente un instant absolu valide et fini entre `0001-01-01T00:00:00Z` et `9999-12-31T23:59:59.999999Z`, bornes incluses. Conserver la précision à la microseconde sans perte, troncature ni arrondi. Stocker en texte ISO 8601 en UTC sous SQLite et en `timestamptz` sous PostgreSQL. Vérifier les bornes en UTC. La valeur est obligatoire en mode `PROPRE` et doit être NULL en modes `PARENT` et `ASSOCIATIONS`. Cette décision ne s’étend pas aux autres horodatages.
- **Garantie en base.** Garantir ces domaines directement en base pour toute écriture autorisée, y compris les insertions, mises à jour et imports, indépendamment des validations applicatives. Conserver NULL lorsque le contrat l’autorise et maintenir les règles de présence, chronologie, unicité et rattachement. Inventorier et soumettre à arbitrage toute valeur historique incompatible. Toute correction silencieuse est interdite.

SQLite 925 met en œuvre ces domaines. Les dates civiles sont stockées sous la forme AAAA-MM-JJ. Pour `capture_le`, SQLite accepte les formes UTC `AAAA-MM-JJThh:mm:ss[.ffffff]Z` et leur équivalent avec suffixe `+00:00`, de zéro à six chiffres fractionnaires. Convertir explicitement les représentations avec décalage non nul en UTC avant chargement, en conservant exactement l'instant et en contrôlant les bornes UTC. La validation SQL de l'heure et de la fraction ne fait intervenir ni jour julien ni arrondi. Les instants UTC historiques conformes restent textuellement identiques. Les références photographiques sont du texte Unicode représentable dans PostgreSQL (sans U+0000), sans modification des espaces significatifs.

La référence de convergence des trois domaines de valeurs est PostgreSQL 909, GEMAPI-App 0.9.9, révision `54627fe083e24d373da6cefadb0690bb93886fff`, catalogue `929931bbcd272a04ea21ea10cefd490f`, [CI 50683974129](https://github.com/jln-codes/gemapi-app/actions/runs/50683974129). La suppression des dates de suivi des tronçons est arbitrée conjointement avec le chantier PostgreSQL 910.

### Désignation à la création

Une désignation fournie est conservée. À défaut, enregistrer une désignation **préfixe-numéro** pour les huit familles secondaires et les désordres. Elle est modifiable. La série est propre à la famille, au préfixe et au patrimoine de rattachement remonté par filiation principale. Une digue forme une série indépendante des autres digues du même système. Les sections, ouvrages et stockages d’un même AH partagent le périmètre de cet AH. Un milieu naturel a son propre périmètre. Un désordre indirect suit la même règle à travers son composant.

| Famille | Origine du préfixe | Exemple ou repli |
| --- | --- | --- |
| Partie physique | Type de partie | Talus-1 |
| Structure constitutive | Type de structure | Palplanches-1 |
| Ouvrage hydraulique | Type d’ouvrage hydraulique | Vanne-1 |
| Ouvrage particulier | Type d’ouvrage particulier | Barrière-1 |
| Réseaux et équipements | Code de nature | PYL-1, ARM-1, CAN-1, IND-1 |
| Équipement de mesure | Type d’équipement | Piézomètre-1 |
| Cheminement | Type de cheminement | Voie d’accès-1 |
| Végétation | Famille de végétation | Arbres-1, Herbacées-1, Buissons et arbustes-1 |
| Désordre | Code du type, unique et formé de trois lettres majuscules | EMB-1, TER-1, IFU-1, IND-1 |

Pour le type BAR « Barrière / chaîne », le préfixe est « Barrière ». Hors réseaux et équipements, les autres composants utilisent le libellé du type ou le nom générique de leur famille en l’absence de type qualifié. Aucun code de nommage supplémentaire ne leur est attribué. Pour les désordres, l’absence de type et le type explicite « Indéfini » ont la même signification. Ils partagent le préfixe **IND** et une seule série par patrimoine principal. Sur une même digue, deux désordres non qualifiés reçoivent par exemple IND-1 puis IND-2, même si l’un est directement rattaché à un équipement. La catégorie ne subdivise pas cette série. **EMB** identifie Embâcle dans la catégorie « Autres désordres ». Aucune reclassification historique n’en découle.

Prendre le plus grand suffixe décimal déjà occupé pour ce préfixe, y compris par un nom personnalisé, puis ajouter un. Commencer à 1. La suppression du maximum permet de réutiliser son numéro. Une suppression, un changement de type ou un transfert ne renumérote jamais les fiches. Les homonymes peuvent être départagés à l’affichage par un extrait de l’UUID. Seul l’UUID identifie la fiche. Au retour de deux missions concurrentes, refuser une nouvelle désignation automatique en conflit et demander une personnalisation explicite dans la mission. Conserver l’UUID.

### Localisation descriptive

La partie physique porte le côté. Les sept autres familles secondaires, les désordres et les prestations portent le côté et la position. La rive est propre à la prestation et reste « Indéfini » sauf rattachement principal direct à un cours d’eau. Les autres familles n’héritent pas de ces valeurs par filiation. Les champs applicables sont obligatoires avec la valeur initiale `99` de leur référentiel.

| Référentiel | Codes et libellés |
| --- | --- |
| Côté | `RefCote:` + 1 Côté eau, 2 Côté terre, 5 Les deux côtés, 99 Indéfini |
| Position | `RefPosition:` + 11 Berge, 6 Talus, 8 Crête, 16 Risberme, 10 Franc-bord, 17 Lit, 7 Plusieurs parties, 18 Pied de talus, 19 Sommet de talus, 20 Corps de digue, 99 Indéfini |
| Rive | `RefRive:` + 1 Gauche, 2 Droite, 3 Les deux, 99 Indéfini |

La nature d’une partie physique relève de son type, distinct du vocabulaire de position. Les anciennes catégories supprimées et les valeurs composites ou ambiguës se traitent sur preuve lors d’une reprise.

## Référentiels 925

Le [catalogue initial](../model/referentiels_925.csv) décrit les 324 entrées des 22 référentiels. Les types de prestations sont personnalisables. Les 62 types spécialisés se répartissent en six catégories métier. Le seul type Indéfini appartient à une catégorie de même nom pour respecter le rattachement obligatoire. Les 68 types de désordres relèvent de dix catégories. La catégorie filtre le choix et un changement écarte un type incompatible. Un désordre de type absent ou Indéfini garde la série IND indépendamment de la catégorie choisie.

Pied de talus, Sommet de talus et Corps de digue sont des positions. Les parties physiques conservent leurs sept types. La couverture végétale se décrit dans le patrimoine végétal. L’attribut obligatoire `vegetation.invasive` signifie « signalée comme invasive » quand il vaut 1. La valeur initiale 0 signifie « non signalée ». Le désordre VEI et cet attribut peuvent exister indépendamment. Aucun des deux ne crée ni ne renseigne automatiquement l’autre. La suite « Archivé » d’une observation ne clôt pas le désordre.

## Prestations et suivi du patrimoine

Une prestation décrit une intervention avec un type rattaché à une catégorie, un prestataire, un technicien responsable, un statut et des dates de début et de fin obligatoires. Les statuts codés sont `PLANIFIE`, `EN_COURS`, `TERMINE` et `ANNULE`. Désignation, description, localisation descriptive, quantité et unité accompagnent la fiche selon leurs règles propres. Chaque prestation a un seul patrimoine principal et une seule emprise métier, même si plusieurs représentations cartographiques sont nécessaires.

Un désordre décrit un phénomène localisé. Il possède une géométrie propre facultative, sa désignation, sa catégorie, son type, sa localisation descriptive et sa date de début obligatoire. Sa date de fin facultative est au moins égale au début. Catégorie et type sont facultatifs. Le parcours de saisie filtre les types selon la catégorie et refuse une catégorie incompatible avec le type renseigné. Le choix unique « Indéfini » reste disponible quelle que soit la catégorie. Les filtres et regroupements des rapports réunissent les deux représentations sous ce même libellé. Le stockage vérifie séparément l’existence de ces références. Le suivi distingue les désordres actifs, sans date de fin, et archivés, avec date de fin. Une observation exige une date métier et décrit soit le suivi d’un désordre, soit une visite directe du patrimoine. Une visite directe ne crée aucun désordre intermédiaire. Elle regroupe une désignation facultative, la date d’observation, l’urgence, le choix « Suite à apporter », un commentaire libre et les photographies associées.

Sans dessin, le désordre hérite dynamiquement de son parent. Son dessin propre est indépendant et une seule dimension est admissible. L’observation d’un désordre se situe sur la géométrie effective de ce désordre et sa date est au moins égale au début, même en cas de changement de rattachement. Elle peut suivre la fin. Modifier le début impose de respecter toutes les observations conservées. Aucune comparaison avec la date de prise de vue n’est exigée.

Sur patrimoine direct, la localisation suit le parent tant que l’observation ne porte aucun dessin. Un dessin propre simple ou multiple, ponctuel, linéaire ou surfacique, reste indépendant du parent. Son retrait explicite rétablit la localisation héritée. Seuls les dessins propres apparaissent sur les trois couches d’observations localisées. Ils ne constituent ni un désordre ni une source d’emprise de prestation. Les règles de rattachement et les galeries restent communes aux observations avec ou sans dessin.

L’urgence est obligatoire. Hors désordre, elle vaut exclusivement `RefUrgence:99` et le champ est masqué. Une observation de désordre admet toutes les urgences. Le référentiel `RefUrgence:` propose 1 Faible, 3 Intermédiaire, 4 Élevée et 99 Indéfini, valeur initiale. Pour le désordre, les consommateurs de cette édition lisent l’urgence de sa dernière observation directe, par date d’observation décroissante puis UUID croissant à date égale. Cet ordre départage les fiches de façon stable. Une date identique reste insuffisante pour déduire une chronologie métier plus fine. Un désordre sans observation se distingue d’un désordre dont la dernière observation a une urgence indéfinie. [Ordre partagé du suivi](../plugin/gemapi_qgis/suivi.py)

### Photographies

Un parent peut porter zéro à plusieurs fiches photographiques. Chaque fiche a un seul parent, un UUID indépendant du fichier, une date de prise de vue éventuelle, une désignation, un commentaire, une validation et une traçabilité. Le tri est décroissant par date de prise de vue ou, si elle manque, par date d’observation ou de fin de prestation. Départager par UUID croissant. Ne jamais écrire la date de repli dans la fiche.

Les prestations détaillées proposent zéro, une ou deux photos récentes par fiche (deux par défaut). Le synthétique reste sans photo. Pour chaque désordre, choisir aucune, les N dernières, la première et la dernière sans doublon ou toutes. Chaque image reste présentée avec son observation.

Un chemin renseigné est unique et respecte le domaine des références photographiques défini ci-dessus. Des originaux identiques peuvent donner des acquisitions et des chemins distincts. Un chemin absent peut représenter une fiche historique sans fichier. Une référence vers un fichier indisponible reste une référence et doit être signalée. La convention des projets locaux classe les nouvelles acquisitions sous `medias/` par filiation patrimoniale et UUID. Une prestation suit son patrimoine principal, une observation suit son patrimoine direct ou celui de son désordre. Les liens secondaires et l’origine de l’emprise sont sans incidence. Les projets conservent les chemins historiques compatibles, dont `photos/`. Corriger la fiche, changer son rattachement ou retirer sa référence ne déplace ni n’efface automatiquement le fichier. [Convention photographique](convention-photographique.md)

## Liens secondaires et emprise

Une prestation peut être liée explicitement à zéro à plusieurs désordres et, simultanément, à zéro à plusieurs composants secondaires, éventuellement de familles différentes. Un désordre ou un composant peut être lié à plusieurs prestations. Le lien en lui-même ne modifie ni l’état ni la validation des fiches ni leur filiation. Un désordre lié peut se trouver dans une autre branche. Un **nouveau lien de composant** exige que le composant appartienne directement au principal de la prestation, lequel doit être un des cinq principaux structurants. Le parcours privilégie le rattachement direct lorsqu’un composant unique est concerné. Le transfert ultérieur de ce composant préserve son lien historique. Pour changer le principal de la prestation elle-même, retirer explicitement les liens de composants avant le transfert, puis constituer les liens admissibles.

Le pivot unique **prestations_objets** conserve pour chaque lien son UUID, sa prestation et son attribution initiale. Exactement une des neuf clés étrangères est renseignée. Un couple prestation–cible est unique dans chaque famille. Contrôler les identités et les rôles initiaux de la collection avant écriture. Une promotion de lien informatif suit les mêmes règles qu’un ajout. Un transfert ou reclassement conserve les liens historiques même hors parent, sans autoriser de nouvelle association incompatible. Seul un reclassement peut substituer une clé cible à une autre sur le même lien avec le même UUID d’objet.

Le champ obligatoire `contribue_emprise` distingue le **lien informatif** (faux) du **lien contributeur** (vrai), actif ou historique selon le mode. Chaque contributeur est associé à la prestation. Composants et désordres peuvent contribuer ensemble. Tout mode accepte des liens informatifs.

| Mode | Géométrie propre stockée | Provenance et acquisition | Géométrie effective | Rôles des liens |
| --- | --- | --- | --- | --- |
| PROPRE | Obligatoire | Obligatoires | Le dessin stocké, indépendant | Informatifs ou contributeurs historiques, sans effet géométrique |
| PARENT | Absente | Absentes | La géométrie actuelle du patrimoine principal | Exclusivement informatifs |
| ASSOCIATIONS | Absente | Absentes | Union actuelle des seuls contributeurs | Au moins un contributeur actif ; liens informatifs possibles |

**En mode PARENT, chaque lien porte `contribue_emprise=false`.** Aucun rôle contributif, même inactif, n’est autorisé. Un passage explicite vers PARENT exige de rétrograder dans la même transaction les contributeurs conservés en liens informatifs, sans supprimer les associations du seul fait du changement de mode. Un état final PARENT avec un lien contributeur est refusé. Cette règle est commune aux implémentations SQLite et PostgreSQL et ne remet pas en cause les contributions historiques conservées en PROPRE.

Une forme propre peut provenir d’un dessin ou d’une copie explicite. Les champs `origine_mesures` et `capture_le` décrivent la provenance et la date d’acquisition de cette forme, indépendamment des dates métier et de modification. Une collection mixte est admise pour une prestation en PROPRE comme en ASSOCIATIONS. Le désordre et l’observation ne possèdent jamais plusieurs dimensions propres.

Une source unique conserve sa géométrie et son type, y compris un multiple à une partie. Pour plusieurs sources, unir par dimension, dédupliquer les points et dissoudre les recouvrements linéaires ou surfaciques. Assembler les dimensions sans union globale. Le désordre contributeur fournit sa géométrie effective. La vue `v_emprises_associations` expose le calcul et `prestations_carte` fournit la forme effective et ses mesures.

Un lien historique contributeur peut subsister et être modifié explicitement en PROPRE, sans toucher à la forme stockée. Une correction de la forme propre lui attribue une provenance et une date d’acquisition cohérentes. En ASSOCIATIONS, la suppression ou rétrogradation du dernier contributeur exige un changement de mode explicite dans la même transaction. Aucun repli automatique. Une source archivée reste admissible et les FK interdisent sa suppression tant qu’elle est liée. Les changements de géométrie effective issus des dépendances ne modifient pas la traçabilité, les révisions ni les quantités des fiches qui héritent. Un filtre de sélection ne modifie aucun lien.

Pour la reprise de 920, toutes les prestations deviennent PROPRE, avec conservation du BLOB, des mesures, des liens, des rôles et de la provenance de capture. Les désordres et observations dessinés gardent leur dessin. L’observation sans dessin conserve son héritage. Une coïncidence géométrique ne justifie jamais la conversion d’un cliché historique.

## Reclassement individuel

Desktop peut corriger un désordre en composant secondaire ou changer la famille d’un composant. Le support doit être admissible et la dimension autorisée sans aucune conversion. Le mandat de transaction lie la source, la cible, l’UUID, la création et la géométrie exacte. Contrôler le plan et ses dépendances sous réservation d’écriture. Créer la cible à valider avec la création initiale et l’opérateur comme modificateur. Réaffecter les clés des observations, des désordres enfants, des prestations principales admissibles et des liens avant suppression de la source. Vérifier les dépendances, les chemins photographiques, les captures et l’intégrité avant validation. Toute divergence annule l’opération.

Conserver la désignation sauf correction explicite. Les valeurs spécifiques non transposables exigent un accord explicite de conservation dans le commentaire. Bloquer les collisions, urgences significatives d’observations de désordre, désordres sans dessin propre et changements concurrents. Une correction de famille conserve le BLOB propre et sa provenance, ainsi que l’identité et les rôles des liens. Une prestation héritée continue de résoudre les sources courantes. Les rapports décrivent les familles présentes. Aucun historique de catégories n’est enregistré.

Un retour terrain contrôle les changements de famille sur les objets modifiés, créés ou supprimés et sur leurs rattachements initiaux et proposés, y compris via observation, photographie et lien. Refaire le bilan sous transaction avant écriture. Refuser entièrement le retour en conflit. Une fiche inchangée sans incidence sur les modifications ne bloque pas la mission.

Toutes les missions embarquent le réseau hydrographique complet pour la carte. Le catalogue des rattachements et les suivis restent soumis au périmètre métier. Une sélection explicite de cours d’eau inclut ses digues et AH référents et applique les filtres de collecte aux suivis.

Une digue créée en mission doit porter un tracé de longueur strictement positive et référencer un système d’endiguement présent au départ et toujours disponible à l’intégration. Son UUID et l’auteur de collecte sont conservés. Le journal de retour conserve l’instant de saisie. Dans le modèle 925, la digue ne possède aucun champ `valid`. Les digues du départ, les systèmes d’endiguement et les tronçons se consultent sur le terrain. Les créations de l’entité principale AH sont réservées au bureau pour les nouveaux départs. Les droits sur les AH existants et la création de leurs composants restent applicables.

Une photographie ajoutée à une observation conservée reste liée à cette observation si son identité et sa filiation sont vérifiées. Pour une nouvelle observation sur un objet reclassé, contrôler la cible unique, l’auteur de création et la géométrie de départ, l’admissibilité du rattachement et l’urgence Indéfini. Présenter le changement de famille et exiger la confirmation du lot. Ne jamais corriger automatiquement l’urgence. Une nouvelle prestation ou association visant une ancienne famille exige un nouvel examen métier. Ne déduire aucun changement de cible ou de rôle du seul UUID.

## Mesures, quantités et restitution

- Les mesures d’une prestation sont calculées sur sa géométrie effective, par dimension. Compter les points, mesurer les longueurs en mètres et les surfaces en mètres carrés, avec conversion des surfaces en hectares. Une dimension absente donne une valeur absente. Une capture mixte peut porter les trois mesures. Nombre de formes, nombre de liens, nombre de sources et quantité déclarée restent distincts.
- Une prestation possède au plus une quantité déclarée et une unité associée. La quantité est indépendante des mesures mesurées et du nombre d’objets concernés. Les bilans regroupent les quantités sommables par unité et identifient les valeurs non sommables. Une nouvelle quantité saisie doit être finie. Le stockage permet de conserver des valeurs historiques non finies, signalées à part dans les bilans.
- Les longueurs des digues et des cours d’eau AH et surfaces des stockages sont calculées sur leur géométrie actuelle. Le total de stockage par AH est la somme des surfaces de ses stockages, même en cas de recouvrement, avec zéro en leur absence. L’unité de référence du calcul est le mètre ou le mètre carré. Les surfaces sont aussi exposées en hectares ou kilomètres carrés selon la fiche. La longueur de la digue est indépendante des tronçons et sa présentation est arrondie au mètre.
- Les fiches détaillées nomment les objets liés et distinguent leurs rôles. Les rapports synthétiques comptent chaque prestation par UUID et classent par principal. Plusieurs lignes cartographiques ou des liens multiples ne multiplient pas les mesures ni les quantités. Une restitution par tronçon peut compter une prestation dans plusieurs groupes. Le total général déduplique les UUID et distingue intersection et mesure effective. Il n’y a pas de proratisation automatique de la quantité déclarée.

## Conservation, suppression et échange

Toute référence obligatoire doit désigner un objet existant et admissible. Les clés étrangères et les référentiels utilisés restent restrictifs. Les opérations collectives du bureau présentent un plan par filiation principale, dédupliqué par famille et UUID. Un projet maître, un technicien actif et l’absence de session native incompatible sont requis. Une confirmation couvre tout le plan. Les révisions, filiations et dépendances sont relues sous réservation d’écriture. Tout échec annule la transaction.

- **Supprimer.** Retirer les associations secondaires concernées, mettre à NULL les références facultatives au cours d’eau sur les digues et AH conservés, puis supprimer de la feuille vers la racine. Inclure les prestations par leur patrimoine principal, les observations, les fiches photo et les tronçons. Réutiliser la redistribution des bornes d’une subdivision conservée. Les fichiers photographiques sont conservés.
- **Emprises après suppression.** Les autres extrémités des associations survivent si leur filiation principale subsiste. Les prestations restantes en mode ASSOCIATIONS suivent les sources conservées. Bloquer la suppression si une prestation conservée perd son dernier contributeur géométrique. Préserver son mode, sa quantité et ses captures propres. Une intersection spatiale ne déclenche aucune suppression.
- **Archiver et désarchiver.** Appliquer la même date de fin aux patrimoines et désordres actifs, en conservant les dates historiques déjà renseignées. Refuser toute date antérieure au début d’une fiche à modifier. Le désarchivage efface toutes les dates de fin des descendants éligibles, quel que soit leur historique. Les prestations, observations, photographies et tronçons gardent leurs propres champs et fonctionnements.
- **Valider et remettre à vérifier.** Traverser toutes les familles et modifier uniquement `valid` sur les fiches éligibles, y compris les valeurs NULL et les fiches archivées. Les liens, les autres attributs et la validation géométrique calculée restent indépendants.

Au retour terrain (format 16), comparer l’état au départ, le retour et l’état canonique. Distinguer une modification de la fiche du changement d’une dépendance. Pour modifier le mode ou les sources, contrôler leurs identités, leurs géométries et leurs filiations sous transaction. Une modification descriptive, photographique ou de validation préserve le mode courant. Les suppressions doivent être explicites. Une modification terrain d’une fiche supprimée au bureau produit un conflit et ne la recrée pas. Une réintégration déjà appliquée ne produit pas de seconde écriture. Si un lien manque au périmètre d’une mission sélective, l’édition du principal, du mode, des liens et du cliché, ainsi que la suppression, restent verrouillées. Les corrections descriptives, de statut, de quantité et de photos restent possibles. Les liens non transférés, médias restés au bureau et captures historiques restent conservés. [Convention photographique et compatibilité des missions](convention-photographique.md)
