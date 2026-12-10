# GEMAPI-FORMULAIRES-02 — Recette Desktop 0.9.6

Le projet Montagny de development utilise le modèle 903. Les fiches **Système d’endiguement** et **Aménagement hydraulique** s’ouvrent sur une synthèse du patrimoine. Une création commence sur la fiche administrative. Les attributs restent éditables avec le crayon QGIS. [Dossier autonome et ZIP installable](https://github.com/jln-codes/gemapi-qgis/tree/e313ddd3bae9fd5bc3a7b3b5dbad101a0bb2f5aa/dist).

## Fiches, navigation et relations

La liste native à gauche permet de passer entre les entités du filtre actif. Sur le profil vierge Linux 0.9.5, la liste existait déjà. La table s’affichait dans une fenêtre de 643 × 351 pixels. Cette même taille apparaît sur les captures 0.9.6. La version 0.9.6 réserve son redimensionnement de fenêtre aux fiches indépendantes. Lors d’un essai supplémentaire, la liste volontairement repliée à 0 pixel s’est rouverte sur 206 pixels en entrant en mode formulaire. Le filtre et l’édition en cours sont conservés. [Essai sur volet replié](recette-formulaires-02/volet-replie.json). La configuration exacte du profil de recette de l’utilisateur reste à confirmer sur son poste. Les sections AH utilisent le nom de l’AH, la longueur et le commentaire pour leur désignation.

Les listes d’enfants présentent une seule famille à la fois. Une création depuis le parent reprend son rattachement. Pour les sept familles secondaires, un gestionnaire peut aussi choisir un objet existant et vérifier son nouveau rattachement dans sa propre fiche. Les fiches Désordre et Observation proposent les sélecteurs **Famille du patrimoine** et **Patrimoine de rattachement**. Les trois parcours comparés et leurs contraintes de transaction sont détaillés dans la [matrice des relations](formulaires-02-relations.md).

## Lire les tableaux de bord

Les trois groupes d’indicateurs reprennent les priorités des maquettes. On y lit les composantes structurantes, l’inventaire des sept familles secondaires et le suivi. Le tableau inférieur donne accès à la fiche de chaque digue ou composante AH. Les sections, ouvrages et stockages ont des tableaux distincts. La fiche SE affiche les informations administratives renseignées dans Montagny. Les désordres sont comptés tous états confondus. La population, les mesures et la désignation proviennent des données de l’objet.

Le périmètre suit les clés étrangères à partir des tables physiques. Pour chaque digue d’un SE ou composante d’un AH, il inclut les objets secondaires, les prestations, désordres et observations directs et indirects, ainsi que les observations des désordres descendants. Les objets autonomes en sont exclus. Chaque famille est dédupliquée par UUID. Un tronçon appartient au SE via sa digue. Seul le tracé propre des digues contribue au linéaire en kilomètres. La somme des surfaces de stockage compte chaque polygone individuellement, y compris les recouvrements.

Deux vues SQL définissent la filiation. La vue `v_patrimoine_administratif` est aussi la source de `prestations__ah`, qui passe de 28 à 36 couples dans Montagny avec l’inclusion des prestations du patrimoine secondaire. Les compteurs et les mesures sont lus dans un même instantané, sur une connexion SpatiaLite en lecture seule. La synthèse lit les données validées. Les changements saisis au crayon deviennent visibles après enregistrement et actualisation de la synthèse. Une annulation conserve les chiffres précédents.

## Filiation réutilisable

La première vue, `v_liens_patrimoine(parent_famille, parent_id, famille, objet_id)`, représente chaque lien direct nécessaire aux statistiques. Le couple famille–UUID identifie chaque extrémité. Une même requête peut donc rechercher les enfants par le couple parent ou retrouver le parent à partir du couple enfant. La seconde vue amorce le parcours aux digues d’un SE ou aux composantes d’un AH. Une seule requête récursive suit ensuite ces liens et conserve l’unité et la composante d’origine. Les tableaux de bord et la liste indirecte des prestations AH consomment ce résultat commun. Les formulaires d’édition utilisent les couches du projet afin de voir également les parents et enfants présents dans une transaction QGIS en cours.

Pour une future vue hiérarchique globale, ce contrat de liens peut accueillir les arcs entre unités et composantes actuellement exprimés à l’amorçage, les branches des sites terrestres et les photos des observations. Aujourd’hui, la fiche Observation lit déjà ses photos par leur FK, elles ne contribuent à aucun compteur SE ou AH. Une racine autonome devra provenir de l’inventaire d’objets, car un objet sans lien ne figure dans aucune ligne de liens. Les références descriptives au cours d’eau, les nomenclatures et les associations spatiales devront rester distinctes de la filiation de gestion. La navigation ascendante et descendante pourra ainsi exploiter les mêmes arcs, indépendamment du choix d’une interface globale.

## Choix d’affichage

Le banc PyQGIS 3.44 a instancié successivement les éléments natifs Texte, HTML et QML dans de vraies fiches Qt. Sur trois constructions à chaud, les médianes observées sont respectivement 24,5 ms, 27,9 ms et 22,8 ms. Ces mesures portent sur des fiches minimales et ne prédisent pas le coût des données. Le composant retenu associe un navigateur de texte riche Qt à l’interface de formulaire enregistrée par l’extension. Il gère l’ouverture des composantes, le changement d’entité et le mode création. Les styles, icônes et liens restent locaux. Le changement de solution n’exige aucun code Python embarqué dans le projet. [Banc de comparaison](../plugin/tests/qualifier_widgets_02.py).

## Modèle 903 et échanges

Montagny comptait cinq stockages appartenant à cinq AH. Les cinq catégories renseignées ont pu être reprises sans ambiguïté. La surface d’un stockage est désormais calculée en hectares depuis sa géométrie projetée. L’urgence des observations est obligatoire et son défaut est « Indéfini ». La reconstruction remplace les onze urgences NULL et conserve les 150 urgences renseignées. [Dictionnaire installé](../model/dictionnaire.md) · [Diagramme Mermaid](../model/schema.mmd) · [Transmission au chantier PostgreSQL et migration institutionnelle](GEMAPI-FORMULAIRES-02-POSTGRESQL.md).

Le prototype QField de collecte des prestations et son ZIP de recette restent rattachés au modèle 902. Les fiches administratives de cette livraison s’utilisent au bureau. Pour reprendre une collecte issue du prototype dans une copie 902, utiliser les outils de la révision qualifiée du prototype. Un futur échange avec 903 devra vérifier le modèle de destination, la persistance des UUID et référentiels, ainsi que les collisions avec des objets modifiés ou supprimés au bureau. [Recette QField](GEMAPI-QFIELD-01.md).

## Recette utilisateur

1. Copier le dossier de distribution avec ses cinq photos. Dans un profil QGIS 3.44 vierge, installer le ZIP depuis le gestionnaire d’extensions, activer gemapi-qgis et ouvrir `prestations_demo.qgz`.
2. Ouvrir la table des SE en mode formulaire. Choisir deux systèmes dans la liste native. Comparer les désignations, les linéaires, les compteurs et la liste des digues. Essayer aussi une table filtrée.
3. Depuis la synthèse, ouvrir une digue. Dans Relations, choisir un désordre et ouvrir sa fiche. Depuis ce désordre, ouvrir une observation puis sa liste de photographies. Certains objets de Montagny n’ont aucune photographie.
4. Dans la table des AH, consulter les trois listes de composantes. Ouvrir un stockage, contrôler sa surface et retrouver la catégorie sur l’AH. Sur une copie jetable, modifier un polygone, enregistrer puis revenir sur la synthèse.
5. Avec le crayon actif, créer une observation. Vérifier l’urgence proposée, choisir une famille et un parent, changer de famille puis annuler. Répéter en enregistrant et vérifier le rattachement après réouverture.
6. Sur une copie jetable, essayer une création d’enfant depuis sa fiche parente et un changement d’entité avant enregistrement. Vérifier les choix d’enregistrement ou d’annulation proposés par QGIS.

## Recette graphique et temps observés

Le banc a démarré QGIS Desktop 3.44.15 avec l’extension 0.9.6 installée depuis le ZIP et la politique Python habituelle « Demander ». Le parcours SE → Digue → Désordre → Observation → Photographies a ouvert quatre fiches enfants distinctes. Sur une copie jetable, une photo existante a été rattachée à l’observation témoin pour disposer d’une chaîne complète. Les essais ont également vérifié une création depuis le parent, des changements de rattachement relus par SQL, la navigation dans une table filtrée, une édition en attente et son annulation. Aucun dialogue d’autorisation Python n’est apparu.

| Mesure dans Montagny | 0.9.5 | 0.9.6 |
| --- | ---: | ---: |
| Première ouverture d’une fiche SE | 5,42 s | 5,11 s |
| Première ouverture d’une fiche AH | 3,23 s | 1,10 s |
| Première ouverture d’une fiche Digue | 6,04 s | 0,54 s |
| Premier affichage de Relations dans un SE | 10,39 s | 0,051 s |
| Premier affichage de Relations dans un AH | 28,34 s | 0,028 s |
| Premier affichage de Relations dans une digue | 47,23 s | 0,028 s |

Après l’ajout de 10 000 observations, la fiche SE s’ouvre en 2,14 s et la fiche AH en 2,71 s au cours de l’essai sur volume. Les mesures graphiques sont des passages individuels, dans l’ordre décrit par le banc. La première ouverture du SE inclut une initialisation à froid et reste perceptible. La recette interactive humaine sous Windows reste à effectuer, notamment pour juger les actions de création et de rattachement sur les postes des gestionnaires. [Mesures, conditions et captures de QGIS Desktop](recette-formulaires-02/qualification-graphique.md) · [Capture du SE](recette-formulaires-02/systemes.png) · [Capture de l’AH](recette-formulaires-02/ah.png).

## Contrôles indépendants des calculs

Un second parcours des tables métier retrouve les 328 appartenances de Montagny et les 10 328 appartenances de la copie de charge. Sur SQLite 3.45.1 et SpatiaLite 5.1.0, la médiane de sept requêtes à chaud est de 12,51 ms pour le SE témoin et 13,12 ms pour l’AH témoin. Après ajout de 5 000 observations à une digue et 5 000 à un stockage, ces durées passent à 667 ms et 1 174 ms. Ces temps mesurent la requête SQL seule. Le jeu synthétique montre qu’une fiche d’AH très chargée peut attendre plus d’une seconde pour ses indicateurs. [Résultats bruts](recette-formulaires-02/modele.json) · [Programme de vérification](../tests/model/qualifier_administratif_903.py).

Dans les dix SCR, l’essai couvre deux stockages superposés, leur surface cumulée, une modification de polygone, un changement d’AH et une suppression. Une seconde connexion vérifie les valeurs avant et après validation, puis après annulation. Le même essai vérifie le refus d’une surface libre et d’une urgence NULL explicite, l’intégrité SQLite et les clés étrangères.

## Transactions, médias et portabilité

Le banc d’édition native a écrit sur des copies en EPSG:2154 et EPSG:3950. Il vérifie les variantes de dimensions autorisées et l’édition attributaire des observations et des photos. Les outils spécialisés ont créé une digue de 1 000 m puis deux tronçons persistants. L’allongement du tracé à 2 000 m a demandé une confirmation et un chevauchement de tronçons a été refusé. Une visite enregistrée depuis l’outil de suivi a reçu l’urgence « Indéfini ». Les contrôles indépendants retrouvent une table de contexte d’écriture vide et des clés étrangères valides.

La recette PDF a généré quatre sorties sur la base reconstruite. Le rapport détaillé porte sur 24 prestations sélectionnées parmi les 100 et rend « Photographie indisponible » pour les vingt références délibérément absentes. Le contrôle retrouve les cinq originaux et leurs 85 utilisations dans les prestations. Les autres sorties couvrent la synthèse, les 161 visites et les bilans de secteurs. [Scénario des photographies](../demo/README.md#photographies-et-cas-de-recette-pdf).

Pour les bases personnelles en modèle 902, conserver l’extension et le projet compatibles. La version 0.9.6 attend une base 903. Cette livraison reconstruit uniquement la démonstration fictive.

## Distribution et vérifications reproductibles

Les sources du constructeur de la révision `8583b77` ont été reconstruites sur un clone Git propre sous Linux. Une comparaison octet par octet de tout le dossier donne la même distribution que celle passée au banc Desktop. Les empreintes SHA-256 sont `568dc477b803c1c721b27ef05238ef3fa0e4843a671a5aa419784946a8ebe0ff` pour le ZIP et `e3e1de9f4af16a5db0cf55f3801393aa0d27626efb84829bdfde67466847af25` pour le QGZ.

Le vérificateur de distribution atteste la signature du catalogue 903, 31 colonnes géométriques, 26 index spatiaux, quatre vues spatiales en lecture seule et 66 couches locales. Le projet comprend aussi le fond OSM facultatif. Le QGZ conserve les couches territoriales visibles et éditables, leur champ Nom facultatif et la note « Un seul multipolygone autorisé. ». Le ZIP installé a aussi servi à créer un projet vierge, ouvrir une base seule et ouvrir puis libérer une démonstration temporaire. [Contrôle de la distribution](../tests/model/verifier_distribution.py) · [Contrôle du cycle de vie](../plugin/tests/qualifier_identity_092.py).

Les qualifications utilisent une base fictive reconstruite. La comparaison avec le modèle 901 et les contrôles de Montagny documentent les écarts de structure et de données attendus, dont les deux champs territoriaux `nom`. Les fichiers d’origine des cinq photos, les UUID, les liens et les géométries sont conservés.
