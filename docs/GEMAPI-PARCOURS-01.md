# GEMAPI-PARCOURS-01 — Audit des parcours

Audit du 11 décembre 2026, sur `development`, référence `a51fc9d`, extension **0.9.12**, modèle **905**. Aucun changement fonctionnel. Les propositions ci-dessous nécessitent un arbitrage explicite avant réalisation.

[Explorer les parcours dans le rapport HTML autonome](GEMAPI-PARCOURS-01.html) · [Matrice complète](audit-parcours-01/matrice.md) · [Résultats Windows](audit-parcours-01/resultats-windows.json) · [Inventaire des sources et du projet livré](audit-parcours-01/inventaire.json).

## 1. Synthèse exécutive

**L’orientation B, progressive, est recommandée : patrimoine stable dans les outils natifs enrichis, activité régulière dans Prestations et Surveillance, raccourcis directs conservés lorsqu’ils évitent une sélection répétée.** Cette recommandation n’autorise aucune suppression immédiate.

Les synthèses, la filiation multiniveau, le sélecteur Famille → Patrimoine, les historiques et les galeries apportent une valeur réelle. La difficulté principale est leur articulation : des commandes ressemblantes ouvrent parfois des interfaces ou des modalités différentes. Les opérations fréquentes sont déjà accessibles directement depuis les modules ; elles n’exigent pas de descendre toute la hiérarchie.

Constats principaux :

1. Une digue peut être ouverte depuis Synthèse et Relations du SE. Synthèse apporte les mesures et les compteurs ; Relations apporte la gestion des enfants. Le doublon de consultation peut être utile, mais le premier ouvre une **fiche modale**, le second une **fiche indépendante non modale**.
2. Le parcours SE → Digue → Partie physique → Désordre → Observation laisse **cinq fiches visibles** dans le test Windows. Cliquer ensuite sur le SE dans le contexte patrimonial ouvre une **sixième fiche**, avec deux instances du SE. Ce clic ne constitue pas un retour à la première fenêtre.
3. La table native filtrée permet de parcourir les deux digues du même SE dans **une seule fenêtre**. Le changement d’entité conserve la modification dans le tampon ; l’annulation de la session restaure la valeur. Le code de l’extension rétablit même la largeur du panneau natif des entités lorsqu’il est replié : il ne cherche donc pas partout à le remplacer.
4. Les sept familles secondaires disposent de deux éditeurs : formulaire natif enrichi et `LinkedDialog`. Les digues et sections ont également un éditeur réduit `LinearDialog`. C’est une redondance technique plus importante que plusieurs raccourcis vers le même module Surveillance.
5. **« Ouvrir la fiche » d’une prestation depuis Relations ouvre l’éditeur Prestations**, si l’écriture est autorisée. La même expression ne garantit donc pas partout une simple consultation native.
6. La lecture seule généralisée des données opérationnelles est une **question ouverte**. Le module Surveillance ne remplace pas actuellement toutes les suppressions natives de désordres/observations ni la correction native des métadonnées des photos existantes.
7. Le transfert confirmé des objets secondaires et l’édition combinée tracé–tronçons doivent conserver leurs garanties atomiques. Leur remplacement par des gestes natifs isolés n’est pas recommandé.

La qualification demandée sous Linux 3.44.15 n’a pas été effectuée dans cette session Windows. L’utilisateur a explicitement autorisé Windows en complément et demandé de documenter cette limite. Les observations présentes portent sur **QGIS Desktop Windows 3.44.13** et Montagny, pas sur une base professionnelle ni sur une charge représentative de toutes les installations.

## 2. Périmètre, méthode et niveau de preuve

Trois niveaux sont distingués :

- **Code et configuration livrée** : lecture des composants, inventaire AST de 62 modules, inspection du QGZ réellement embarqué dans le ZIP (66 couches, 181 relations), vérification des actions et des indicateurs de lecture seule. La matrice décrit les contrats et destinations disponibles ; elle ne prétend pas rejouer 156 parcours d’écriture.
- **Parcours graphiques automatisés Windows** : widgets réels de QGIS, signaux de navigation et clics de boutons déclenchés par le banc, profil neuf, copie extraite du ZIP, captures `widget.grab()`. Aucun dessin de maquette. Les fiches sont fermées normalement, puis QGIS est quitté par son action de sortie.
- **Recette humaine** : les constats fournis par l’utilisateur motivent l’audit. Aucune recette humaine supplémentaire n’est revendiquée.

Les écritures métier ne sont pas requalifiées globalement : un brouillon natif est modifié puis annulé ; les dialogues de création, de visite et de transfert sont ouverts puis annulés. Les suppressions, le transfert effectif, la capture et l’enregistrement de prestations ou de surveillance ne sont pas exécutés. Leurs garanties sont examinées dans les services et les rapports antérieurs, notamment [RECETTE-01](GEMAPI-RECETTE-01.md), [SURVEILLANCE-01](GEMAPI-SURVEILLANCE-01.md) et [MODELE-905](GEMAPI-MODELE-905.md).

Les quatre familles racines du modèle 905 sont SE, AH, sites terrestres et cours d’eau. Les descendants possèdent un parent. Les anciens objets autonomes des modèles précédents ne constituent pas une option de saisie 905. Une référence au cours d’eau principal d’une digue/AH n’est pas une filiation patrimoniale.

## 3. Inventaire de l’architecture

Les références précises avec numéros de ligne et liens figés sur le commit audité figurent dans la matrice et l’explorateur HTML. L’inventaire JSON contient également les actions et onglets des 66 couches, y compris les couches territoriales et nomenclatures qui ne nécessitent pas un parcours spécialisé.

| Composants | Responsabilité | Natif ou personnalisé |
|---|---|---|
| `demo/projet/montagny.qgs.in`, `project_template.project_bytes`, `form_layout.configure`, `configure_table`, `configure_prestation_form` | Gabarit, champs, widgets, groupes/onglets, relations déclarées, quatre vues Prestations en lecture seule | Configuration native produite par le constructeur |
| `form_catalog` | Familles, désignations, champs et relations proposées | Contrats partagés de présentation |
| `patrimony_forms.ParentFactory`, `ParentWrapper`, `ParentSelector`, `ParentInterface` | Widget multi-attribut Famille → Patrimoine ; exclusivité des FK, validation et valeurs initiales | Widget enregistré par le plugin, intégré au formulaire natif |
| `FeatureFactory`, `FormsPresentation.present`, `fit_form` | Installation des présentations à l’affichage ; dimensionnement ; maintien du panneau des entités | Enrichissement des `QgsAttributeForm`, sans init Python dans le QGZ |
| `native_edit.NativeEditing` | Contexte d’auteur, transactions automatiques, contrôles avant commit/erreurs du fournisseur | Pont entre édition native et contrat SQLite |
| `admin_dashboard.snapshot`, `render`, `Summary.open_component` | Synthèses SE/AH, statistiques et tableaux de composantes ; ouverture modale | Calcul partagé et navigateur Qt |
| `feature_details.context`, `snapshot`, `render`, `history`, `Details`, `open_object` | Contexte, synthèses proportionnées, historique, boutons métier et navigation ascendante | Présentation personnalisée dans une fiche native |
| `form_relations.related`, `Relations.refresh`, `open_child`, `create_child`, `create_component` | Listes synthétiques, ouverture indépendante, création préremplie, choix de la variante géométrique | Panneau personnalisé ; ce n’est pas le widget natif de relation imbriquée |
| `patrimoine.parent`, `enfants`, `ancetres`, `descendants`, `racine`, `_voisins` | Parcours indexés par niveaux, identités famille–UUID | Infrastructure métier commune, pas une navigation de fenêtres |
| `linked_dialog.LinkedDialog`, `LinkedFeatureAction`, `linked_objects` | Éditeur alternatif générique des sept familles secondaires, création/édition/suppression et capture | Dialogue métier distinct |
| `reparent_dialog.ReparentDialog`, `linked_objects.change_parent` | Proposition et confirmation de transfert ; une mise à jour des FK sous contrôle de révision | Service spécialisé à préserver |
| `linear_dialog.LinearDialog`, `digues.dispatch`, `ah_sections.dispatch` | Création/édition/suppression de tracés et attributs réduits | Dialogue spécialisé complémentaire au formulaire natif |
| `secteurs.SectorDialog`, `save_sectors` | Intervalles de tronçons et tracé, revalidation des bornes, concurrence | Édition spécialisée combinée |
| `plugin.SigMilieuxUX` | Menu, action principale, gestion des fenêtres, projets, bases, démonstration, droits | Orchestration commune, une extension |
| `creation.CreationDialog`, `management.ManageDialog`, `record` | Saisie, recherche, modification, suppression des prestations ; captures historiques | Module Prestations ; quatre vues natives consultatives |
| `report_dialog`, `report_scope`, `report_data`, `report_worker`, `report_pdf` | Présélection et deux rapports de prestations | Parcours de sortie opérationnel, pas un éditeur patrimonial |
| `surveillance.SurveillanceHome`, `SurveillanceDialog`, `dispatch`, `SurveillanceAction` | Recherche, signalement, visite, observation et correction ; points d’entrée de carte et de fiche | Module spécialisé, entrées convergentes |
| `surveillance_widgets`, `surveillance_data`, `surveillance_media` | Sélecteurs, attributs, ajouts de photos, révisions, transaction combinée, journal et compensation | Services du module Surveillance |
| `suivi.destination`, `FIELDS`, `REFS`, `ouvrir`, `Fiche` | Contrats réutilisés ; redirection vers Surveillance ; ancien dialogue encore présent | Mélange de contrats actifs et de branches historiques |
| `photo_gallery.Gallery`, `thumbnail`, `records`, `photo_paths.resolve_photo` | Galerie paginée, image agrandie, fiche de métadonnées, chemins relatifs | Consultation partagée ; pas un second stockage |
| `digitize.GeometryCapture`, `spatialite_operations`, `spatialite.transaction`, `permissions` | Canevas, géométrie, sessions, erreurs, auteur et contraintes | Services communs aux parcours spécialisés |

Les catalogues des familles multi-géométriques servent à retrouver toutes leurs identités, indépendamment de la représentation ponctuelle, linéaire ou surfacique. Ils ne constituent pas un nouveau catalogue global de navigation. `Relations.open_child` recherche une variante spatiale pour ouvrir la fiche lorsque cela permet de conserver la numérisation native.

Les couches territoriales (contour, bassin, communes, etc.) et référentiels restent des couches natives ; cet audit n’invente aucun gestionnaire supplémentaire. Les outils de projet, base, démonstration et auteur restent communs aux modules.

## 4. Cartographie et matrice des opérations

La [matrice complète de 156 parcours](audit-parcours-01/matrice.md) et sa [version structurée](audit-parcours-01/matrice.json) font partie du présent rapport. Chaque entrée précise famille, opération, point d’entrée, écran, étapes, fenêtres, mode d’écriture, validation, alternatives, différences et références du code. L’HTML permet de filtrer ces entrées et d’en ouvrir le détail sans accès réseau.

### Quatre profondeurs différentes

| Profondeur | Sens | Conséquence pour l’interface |
|---|---|---|
| Modèle | SE → digue → secondaire → désordre → observation → photo, selon les liens réels | Indispensable à l’intégrité ; ne pas l’aplatir artificiellement dans les données |
| Synthèse | Agrégation dédupliquée d’un périmètre et de ses descendants | Peut rester multiniveau sans ouvrir aucune fiche enfant |
| Consultation | Choix de consulter un enfant ou un ancêtre | Raccourci utile, mais ne doit pas obliger à accumuler les fenêtres |
| Saisie | Choisir le véritable parent direct et créer/modifier l’objet | Départ depuis sa famille ou le module métier ; parent direct éventuellement prérempli |

### Enchaînements actuels

```mermaid
flowchart LR
  C[Panneau des couches] --> T[Table et liste native filtrée]
  T --> F[Fiche native enrichie]
  SE[Synthèse SE ou AH] -->|exec : modal| F
  R[Relations du parent] -->|show : autre fenêtre| F
  F -->|Contexte : autre fenêtre| A[Fiche d'un ancêtre]
  F -->|Relation enfant : autre fenêtre| E[Fiche enfant]
  R -->|Prestation : exception| P[Éditeur Prestations]
```

```mermaid
flowchart LR
  M[Accueil de l'extension] --> P[Prestations : famille et objet]
  M --> S[Surveillance : famille et objet]
  CARTE[Objet sélectionné sur carte] --> S
  F[Fiche du parent direct] -->|Raccourci prérempli| S
  F -->|Relations : création| P
  F -->|Relations : enfant patrimonial| L[LinkedDialog ou LinearDialog ou ajout natif AH]
  S --> D[Signalement avec observation facultative]
  S --> O[Observation du désordre existant]
  S --> V[Visite directe sans désordre]
```

Le choix du module permet de saisir directement une prestation ou un désordre. Une navigation préalable SE → digue → secondaire est possible, mais inutile si le support est déjà connu.

## 5. Actions et redondances constatées

Dans QGIS réel, la digue expose les actions du projet **Modifier la digue…**, **Supprimer la digue…**, **Éditer le tracé et les tronçons virtuels…**. L’extension ajoute **Surveillance · Signaler un désordre** et **Surveillance · Consigner une observation**. La fiche comporte parallèlement les boutons **Signaler un désordre** et **Consigner une visite**. Le libellé de la recette « éditer la digue » correspond donc à « Modifier la digue… » dans cette version.

Les sept familles secondaires disposent aussi de l’action enregistrée `LinkedFeatureAction`, **Ouvrir la fiche de l’objet lié…**, qui ouvre `LinkedDialog`. Cette action est identifiée dans le code ; le relevé JSON des actions Surveillance ne prétend pas l’énumérer. Les actions du projet sont inventoriées séparément des actions enregistrées au chargement du plugin.

| Cas | Catégorie | Appréciation et différence |
|---|---|---|
| Digues dans Synthèse et Relations SE | Consultation et navigation | Même cible, contexte analytique différent ; modalité différente sans explication visible. Clarifier plutôt que supprimer la synthèse |
| Bouton Signaler / action Surveillance / création depuis Relations | Visuelle et fonctionnelle | Raccourcis convergeant vers le même module, donc faible duplication technique ; pertinents selon le contexte de départ |
| Consigner une visite / Consigner une observation | Terminologie | Même visite directe sur patrimoine ; distinguer explicitement l’observation supplémentaire d’un désordre |
| Fiche native secondaire / `LinkedDialog` | Technique et fonctionnelle | Deux widgets de saisie pour les mêmes attributs, capture et règles UI différentes ; candidat à une analyse d’équivalence |
| Fiche native digue/section / `LinearDialog` | Fonctionnelle | Le second est plus limité et lié au tracé ; ne pas supprimer sans vérifier capture et révision |
| Transfert depuis fiche / depuis `LinkedDialog` | Raccourci partagé | Même `change_parent`, pas deux écritures concurrentes à maintenir ; garanties à préserver |
| Historique des observations / Relations du désordre | Consultation | Corpus commun, mais ordre chronologique et résumé métier dans Historique ; valeur distincte à conserver |
| Galerie / Relations photos | Consultation | Images et métadonnées contre liste de liens ; accès à la fiche photo utile pour corriger ses attributs |
| Lien d’ancêtre / fiche initiale déjà ouverte | Navigation | Duplication effective de fenêtres, sans retour ni activation de l’instance existante |
| Relations → Ouvrir prestation / consultation native | Fonctionnelle et vocabulaire | L’un lance l’éditeur, l’autre reste en lecture seule ; rendre cette différence explicite |
| `suivi.Fiche` ancien / module Surveillance | Technique historique | `ouvrir` redirige désormais les sources autres que photos. Anciennes branches de saisie conservées, usage courant non trouvé ; vérifier appels directs/anciens projets avant retrait |

Une exception mérite d’être nommée : **Relations SE → Tronçons virtuels est indirecte via les digues**. Les autres listes concernées présentent les véritables relations directes. Cette exception ne doit pas faire croire que le tronçon est un enfant direct du SE ou un parent de prestation.

## 6. Formulaires, édition et intégrité

### Répartition des onglets

- **Synthèse** : informations calculées et périmètre agrégé, surtout SE/AH. Les structures secondaires n’ont pas à devenir toutes des tableaux de bord administratifs.
- **Fiche** : description et attributs métier modifiables selon session/droits. Le sélecteur multi-FK reste une abstraction intégrée au formulaire natif.
- **Relations** : listes synthétiques et raccourcis ; aucune cascade de formulaires embarqués. La cascade observée concerne des fenêtres distinctes.
- **Traçabilité** : UUID, révision, auteurs et dates techniques, sans en faire le parcours principal.
- **Historique / Photographies** : valeur métier propre à la surveillance et aux documents ; partager les composants existants.

### Ce que permet le natif

La table/liste d’entités, les filtres, l’identification, les outils de sélection et les formulaires permettent déjà une grande part de l’inventaire patrimonial. Le panneau des couches permet de changer de famille directement. Le filtre de la table n’est pas un changement du modèle ou du rattachement.

Dans le test, une modification de désignation passe dans le tampon natif au changement d’entité et reste annulable avec la session. Cette observation est cohérente avec `QgsDualView` qui tente de sauvegarder le formulaire avant de changer d’entité ; un refus de validation peut empêcher ce changement. Il ne faut pas présenter ce geste comme un commit définitif.

`NativeEditing` fournit le contexte nécessaire aux déclencheurs SQLite et vérifie le contrat d’écriture. L’édition native n’est donc pas indépendante de l’extension pour toutes les garanties. Les catalogues et couches typées peuvent représenter la même identité avec des FID différents : réutiliser une fenêtre requiert de résoudre famille–UUID puis la bonne couche.

### Ce qui doit rester spécialisé ou être approfondi

Le transfert des sept familles existantes verrouille les sélecteurs natifs et utilise un service qui vérifie parent cible, révision et objet courant dans une transaction. Il renseigne une seule FK et met les alternatives à NULL dans la même mise à jour, sans changer l’identité, la géométrie ou les descendants. Ne pas remplacer cette garantie par plusieurs gestes manuels.

L’éditeur tracé–tronçons contrôle simultanément le tracé, les intervalles originaux et la revalidation des bornes. Une édition de sommets générique ne fournit pas nécessairement cette assistance. Les prestations conservent leurs captures géométriques, mesures historiques et quantités déclarées dans leur service propre.

Les services spécialisés refusent les sessions natives incompatibles au lieu de les valider ou de les annuler silencieusement. Réduire les éditeurs alternatifs demande donc des essais de concurrence, de capture, d’annulation et de persistance sur chaque variante, pas seulement une comparaison visuelle des champs.

### Rafraîchissement et retour

`Relations.keep_dialog` rafraîchit la liste lorsque l’enfant se ferme. Les synthèses et détails écoutent notamment la fin d’édition des couches de la même base. Les modules spécialisés déclenchent leurs rafraîchissements après écriture validée. Les lectures SQL des synthèses montrent les données enregistrées ; elles ne reflètent pas nécessairement un tampon natif encore ouvert. L’audit n’a pas rejoué un cycle complet de commit et de rafraîchissement pour toutes les familles.

La fermeture d’une fiche modale rend la main au parent. Pour les fiches indépendantes, le retour consiste à fermer ou retrouver les fenêtres précédentes. Les liens d’ancêtre ne constituent pas un historique de navigation. Le module Surveillance masque ses fenêtres d’origine pendant la saisie et les restaure à la fermeture ; c’est un comportement différent et utile.

## 7. Lecture seule des données opérationnelles : décision non prise

| Option | Bénéfice | Conditions et pertes possibles |
|---|---|---|
| Maintenir le fonctionnement mixte | Tous les gestes actuels restent disponibles ; natif utile aux utilisateurs avertis | Deux parcours d’écriture, validations UI et import photographique différents ; documentation nécessaire |
| Consultation par défaut, accès expert explicite à l’édition | Guide le novice tout en conservant une voie avancée | Définir les droits, toutes les variantes géométriques/catalogues, les relations et le comportement sans plugin ; ce mode n’existe pas comme solution qualifiée dans cet audit |
| Écriture exclusivement dans les modules | Parcours opérationnels homogènes et centrés sur les règles métier | Compléter d’abord la suppression des désordres/observations et la correction des métadonnées des photos ; vérifier import, réassociation, galeries, transactions et récupération |

La simple mise à `readOnly` des couches ne suffit pas. Les boutons de création des relations doivent rester cohérents avec les services autorisés ; les fiches doivent annoncer leur mode. Une suppression de ligne photographique ne doit pas devenir une suppression automatique du fichier, potentiellement partagé. Aucun mécanisme de suppression ou de lecture seule n’est modifié ici.

Les quatre couches de prestations sont déjà consultatives. Désordres, observations et photos restent éditables nativement dans le projet audité. Le code historique `suivi.Fiche` contient encore un éditeur de photo, mais aucun point d’entrée courant vers celui-ci n’a été trouvé dans le projet livré ; il ne constitue donc pas une couverture UX suffisante pour décider la lecture seule.

## 8. Qualification Windows et performances

### Environnement et protocole

QGIS **3.44.13-Solothurn**, Python **3.12.13**, SQLite **3.53.4**, SpatiaLite **5.1.0**, Windows. ZIP Linux 0.9.12 extrait dans un profil neuf et un dossier de démonstration de recette distinct. Politique Python **Ask**, aucun préaccord global ; réseau du profil de test bloqué. Pool de connexions laissé à sa valeur par défaut.

Montagny contient **548 objets** dans `v_objets_patrimoine` et **429 liens**. Le SE testé contient deux digues parmi les cinq digues de la démonstration. La chaîne descendante réelle a été suivie jusqu’à une observation. La galerie est vérifiée séparément sur une observation ayant une photographie ; aucune référence n’a été déplacée pour fabriquer une chaîne complète.

Le banc utilise `perf_counter`, traite les événements Qt et inclut une attente de stabilisation de 20 ms pour les ouvertures natives. La mesure du lien modal utilise une inspection par minuterie de 20 ms. **Ces timings ne sont pas strictement comparables au milliseconde près** : ils ne séparent pas totalement construction, fournisseur, rendu Qt et composition Windows. Les mesures SQL+HTML excluent la construction du formulaire mais incluent la production du balisage ; ce ne sont pas des profils SQL purs. Les captures sont prises hors des timings.

La série finale `desktop-04` est la source des résultats ci-dessous. Les essais préparatoires ont corrigé le banc (chemin du script, API d’accès au formulaire, contrôle trop strict des octets SQLite), pas le produit. Aucun paramètre de performance du plugin n’a été ajusté.

| Opération | Durée observée | Fenêtres et interprétation |
|---|---:|---|
| Fiche Digue native enrichie, trois ouvertures | 323–364 ms, médiane 356 ms | Une fiche par ouverture |
| Fiche SE | 480 ms | Une fiche, synthèse initiale |
| Lien Synthèse SE → Digue | 160 ms | Deux fiches, enfant modal ; protocole minuterie distinct |
| Relations SE → Digue | 270 ms | Deux fiches non modales |
| Digue → Partie → Désordre → Observation | 393 / 436 / 386 ms | Trois, quatre puis cinq fiches visibles |
| Lien de contexte vers SE déjà ouvert | Pas de chronométrage dédié | Six fiches, dont deux SE |
| Table Digues filtrée | 358 ms | Une fenêtre, deux entités filtrées |
| Sélection d’entité dans cette table | 4,6 puis 68,7 ms | Une seule fenêtre ; première sélection possiblement déjà courante, ne pas l’assimiler à deux changements équivalents |
| Accueil Surveillance / signalement / visite | 195 / 344 / 219 ms | Une fenêtre métier visible pour chaque étape |
| `LinkedDialog` équipement / transfert | 199 / 209 ms | Deux fenêtres avec la fiche native d’origine ; ouverture puis annulation, aucun transfert effectué |
| Observation photographiée | 320 ms | Fiche native ; pas une mesure isolée du décodage photo |
| Ouverture de la fiche photo depuis Relations | 1 075 ms | Deux fiches ; inclut la préparation de la liste et ses images |
| SQL + HTML SE, trois appels sur connexion ouverte | 23,9 / 2,4 / 3,6 ms | Hors formulaire ; effet de réutilisation/caches possible |
| SQL + HTML Digue, trois appels | 6,7 / 2,6 / 2,4 ms | Hors formulaire |
| Fiche Digue après désactivation du plugin | 128 / 180 / 249 ms | Même QGZ, widgets spécialisés absents ; pas un projet QGIS minimal équivalent |

Ces observations indiquent un coût des enrichissements et des ouvertures répétées, mais ne permettent pas d’isoler exactement la part du fournisseur QGIS, du moteur Qt ou de chaque composant. La différence avec l’extension désactivée n’est pas une justification de retrait des enrichissements, puisque le contenu et les fonctions ne sont plus équivalents.

Aucun blocage n’a été reproduit dans la chaîne Windows testée. Cela ne contredit pas le manque de fluidité constaté par l’utilisateur sur son parcours ni ne qualifie Linux. Aucune mesure sur base volumineuse n’a été ajoutée ; aucune donnée professionnelle n’a été utilisée.

### Requêtes et charge : examen du code

Les parcours de `patrimoine.py` interrogent les niveaux concernés et dédupliquent famille–UUID. La profondeur analytique n’exige pas l’ouverture des fiches. `Relations.refresh` rematérialise néanmoins sa liste d’enfants, sans pagination, et la sélection revient à la première ligne ; certaines notifications de fin d’édition concernent toutes les couches de la base. `parent_rows` lit les parents de la famille sélectionnée, tandis que le sélecteur Surveillance offre une recherche limitée et un affichage complémentaire.

Les historiques sont paginés par 25 et les galeries par 12. Les miniatures sont chargées pour la page consultée, sans charger toutes les photographies d’un SE. Ces choix sont des acquis. Le nombre exact de requêtes par parcours et les coûts isolés de décodage n’ont pas été instrumentés ; une optimisation ou un cache serait prématuré.

### Sécurité et conservation

Aucune boîte d’autorisation Python n’a été détectée pendant les parcours de formulaires exécutés avec la politique Ask. Le moniteur ne constitue pas une instrumentation exhaustive de toutes les notifications possibles. Les actions Python historiques du QGZ (digue, section, tronçons, modification de prestation) sont recensées, mais leur déclenchement et leur politique de confiance ne sont pas requalifiés ici. Il ne faut donc pas conclure « aucune autorisation possible dans tous les parcours ».

Le brouillon natif est conservé au changement d’entité, puis correctement annulé. La création d’un ouvrage particulier depuis une digue préremplit le parent ; elle est annulée. Les données métier et le schéma sont comparés avant/après sur **144 tables non virtuelles**, avec empreintes des contenus et du catalogue SQL. Les tables d’index spatiaux ordinaires sont incluses ; les tables virtuelles elles-mêmes sont exclues de ce contrôle de contenu.

La copie SQLite n’est pas identique octet pour octet après ouverture : `geometry_columns_field_infos`, `geometry_columns_statistics`, `views_geometry_columns_auth`, `views_geometry_columns_field_infos` et `views_geometry_columns_statistics` ont changé. Ce sont les seules différences de contenu détectées. Le ZIP et la démonstration de référence restent identiques. Les cinq JPEG canoniques et les vingt références volontairement absentes ne sont pas modifiés ; aucun rendu PDF n’est rejoué dans cet audit.

### Captures représentatives

Les captures intégrées à l’HTML montrent les interfaces réellement obtenues : Synthèse SE, Relations SE, liste native filtrée, historique, galerie, signalement, création depuis parent et transfert. La liste native est fonctionnelle mais son rendu initial est étroit dans cette exécution Windows ; une barre de défilement et une synthèse partiellement visible subsistent. La lisibilité et le dimensionnement doivent faire partie de la recette d’une éventuelle rationalisation. Aucune cause unique de ce dimensionnement n’est affirmée.

## 9. Douze scénarios de référence

La comparaison détaillée des douze scénarios est publiée dans [l’annexe des scénarios](audit-parcours-01/scenarios.md) et dans l’HTML. Les principaux arbitrages sont les suivants :

| Scénario | Parcours à privilégier ou à examiner |
|---|---|
| Plusieurs digues d’un SE | Liste native filtrée pour la série ; lien de synthèse pour une consultation ponctuelle motivée par un indicateur |
| Digue puis parties physiques | Relation directe utile ; étudier l’ouverture d’une liste familiale filtrée |
| Créer un ouvrage particulier sur digue | Couche de l’enfant ou raccourci direct prérempli ; pas de parcours obligatoire par SE |
| Modifier un équipement | Fiche native pour l’inventaire ; vérifier les écarts avant retrait de l’éditeur alternatif |
| Transférer une partie physique | Service confirmé existant, quel que soit le point d’entrée |
| Prestation sur cours d’eau | Module Prestations directement |
| Prestation sur secondaire | Module ou relation préremplie du support déjà consulté |
| Désordre sur digue | Module Surveillance ou raccourci contextuel convergent |
| Observation supplémentaire | Ajouter au désordre existant, clairement séparé de corriger l’ancienne observation |
| Historique et photographies | Conserver les composants de consultation ; clarifier le retour entre fiches |
| Revenir au patrimoine initial | Fermer/retrouver les fenêtres aujourd’hui ; activation d’une instance existante à étudier |
| Changer de famille | Panneau des couches et tables natives, sans nouveau catalogue obligatoire |

Le plus petit nombre de clics n’est pas le seul critère : préremplissage, validation, contexte conservé, comparaison côte à côte et retour doivent aussi être évalués. Les scénarios S03/S05/S06–S09 n’ont pas fait l’objet d’un enregistrement complet dans cet audit.

## 10. Faisabilité d’une navigation plus native

`QgisInterface.showAttributeTable(layer, filterExpression)` et `QgsDualView` fournissent les briques d’une table filtrée, d’un mode formulaire et d’un changement d’entité. Leur utilisation actuelle est observée dans le banc. Cela ne qualifie pas encore un gestionnaire générique réutilisant automatiquement les fenêtres.

Avant toute réalisation, il faut définir : conservation des filtres personnels, sélection cartographique, choix catalogue/variante géométrique, brouillon invalide, session transactionnelle, remplacement ou cumul de périmètres, fenêtre déjà modale, changement de projet et possibilité de comparer deux fiches du même type. La création depuis le parent direct doit rester possible sans forcer une navigation depuis la racine.

Les documents officiels consultés pour ces possibilités sont [QgisInterface 3.44](https://api.qgis.org/api/3.44/classQgisInterface.html), [QgsDualView 3.44](https://api.qgis.org/api/3.44/classQgsDualView.html) et [son implémentation 3.44](https://api.qgis.org/api/3.44/qgsdualview_8cpp_source.html). Ces API ne garantissent pas à elles seules la conservation du contexte métier.

## 11. QField et doctrine commune

Les règles communes sont les identités UUID, les parents autorisés, les nomenclatures, l’intégrité, les révisions, les références photographiques et les périmètres hiérarchiques. Les écrans, menus, fenêtres et dialogues Python sont propres à Desktop. Une politique Desktop de consultation seule des couches opérationnelles ne doit pas être transposée aveuglément au projet mobile de collecte.

Le prototype QField documenté dans [QFIELD-01](GEMAPI-QFIELD-01.md) concerne le **modèle 902**, son catalogue et son stockage de collecte. Sa validation ergonomique Android constitue un acquis, mais **pas une qualification du modèle 905**. Les nouvelles contraintes et la réintégration nécessiteront leur propre instruction et leurs propres tests.

Les formulaires et relations natifs mobiles peuvent être complétés par les mécanismes propres à QField. La [documentation officielle des plugins QField](https://docs.qfield.org/how-to/advanced-how-tos/plugins/) décrit des extensions QML/JavaScript, dont des plugins de projet placés à côté du projet, avec un mécanisme d’autorisation. Cela ne signifie ni que les dialogues PyQt fonctionnent sur Android, ni que tout JavaScript est disponible dans tout champ de formulaire. Le fichier QML de style QGIS, un widget Qt QML et un plugin QField sont trois mécanismes différents.

À reprendre ultérieurement : vocabulaire signalement/observation/visite, sélecteur famille–objet, rattachement prérempli, distinction correction/nouvel événement, photos multiples, validation et compensation des médias. Aucun développement ni migration mobile n’est engagé ici.

## 12. Propositions et orientations

Les [neuf fiches de propositions](audit-parcours-01/propositions.md) décrivent chacune problème, composants, modification envisagée, acquis, suppressions éventuelles, bénéfices, risques, dépendances, complexité, conséquences QField et validation attendue. Elles sont également consultables dans l’HTML.

| Catégorie | Propositions |
|---|---|
| **Conserver** | R01 : synthèses et filiation ; R06 : transfert et tracé–tronçons atomiques |
| **Simplifier** | R02 : vocations Synthèse/Relations ; R03 : verbes et raccourcis opérationnels |
| **Supprimer, après vérification** | R08 : seules branches historiques réellement sans appel, pas les contrats partagés ni une fonction photo encore nécessaire |
| **Approfondir avant décision** | R04 : listes natives et réutilisation des fenêtres ; R05 : équivalence des éditeurs patrimoniaux ; R07 : lecture seule opérationnelle ; R09 : mesures de charge et requêtes |

### Comparaison des orientations

| Critère | A — Ajustements minimaux | B — Rationalisation des parcours | C — Recentrage approfondi sur le natif |
|---|---|---|---|
| Ergonomie | Vocabulaire et doublons visibles clarifiés, architecture inchangée | Rôles compréhensibles : patrimoine natif, activité assistée, raccourcis directs | Utilisateurs connaissant les outils QGIS favorisés ; accompagnement des novices nécessaire |
| Fluidité | Peu d’effet sur le nombre de fenêtres | Réduction attendue si navigation sérielle et retour mieux gérés, à mesurer | Réemploi accru des tables/listes ; gains non mesurés dans une implémentation future |
| Maintenabilité | Faible coût initial, deux éditeurs patrimoniaux conservés | Réduction ciblée après équivalence, composants génériques conservés | Moins d’interface propre mais dépendance plus forte aux variantes natives QGIS |
| Stabilité | Changements limités et réversibles | Étapes séparées, validation possible entre chaque | Plus de destinations et habitudes modifiées simultanément |
| Régressions | Risque faible à modéré sur les libellés/accès | Risque modéré, élevé pour transfert, sessions ou suppression d’éditeur sans couverture | Risque élevé si des garanties métier sont assimilées à de simples widgets |
| QField | Vocabulaire partagé ; peu d’effet technique | Règles communes et interfaces distinctes, bonne séparation conceptuelle | Natif Desktop ne signifie pas portabilité automatique vers QField |
| Volume de développement | Faible ; pas d’estimation chiffrée établie | Moyen, progressif ; investigation nécessaire pour fenêtres et équivalence | Élevé et plus difficile à borner |

**Séquence proposée, soumise à validation** : commencer par R02/R03 avec les acquis R01/R06 ; approfondir R04 sur un petit nombre de familles ; comparer ensuite les éditeurs R05. Traiter R07 comme un arbitrage distinct, après couverture des opérations manquantes. La suppression de code R08 et les travaux de performance R09 ne doivent pas précéder leurs vérifications.

### Décisions demandées à l’utilisateur

1. Retenir B comme direction, avec des ajustements A immédiats dans un chantier ultérieur, ou privilégier A/C ?
2. Garder les liens cliquables des synthèses, les limiter, ou les faire ouvrir une liste native filtrée ?
3. Préférer une fenêtre réutilisée par famille, tout en conservant une ouverture séparée volontaire pour comparer ?
4. Quels raccourcis opérationnels resteront visibles dans les fiches : boutons, actions, ou les deux selon le contexte ?
5. Maintenir l’édition native de surveillance, prévoir un mode expert, ou préparer l’exclusivité des modules après couverture complète des corrections/suppressions ?
6. Accepter une étude d’équivalence avant retrait de `LinkedDialog`/`LinearDialog`, en conservant explicitement transfert et tracé–tronçons ?
7. Quels volumes fictifs et temps d’attente doivent servir de critères pour une qualification Linux ultérieure ?

## 13. Livrables, reproduction et réserves

L’HTML est autonome : données, styles, diagrammes SVG et captures intégrés, sans police, script, service ou bibliothèque distante. Les liens vers le code et la documentation sont facultatifs ; leur ouverture nécessite naturellement un accès réseau. La matrice et les propositions restent lisibles dans les annexes Markdown sans JavaScript.

Le dossier [audit-parcours-01](audit-parcours-01/README.md) fournit le protocole et les scripts documentaires. Les bases temporaires et profils sont exclusivement sous `audits/` et ne sont pas versionnés. Le ZIP n’est pas reconstruit ; version et modèle ne changent pas. AGENTS.md, gabarit, styles, données et code fonctionnel restent inchangés.

L’explorateur est testé dans Microsoft Edge sous Windows, depuis un fichier local avec les requêtes HTTP/HTTPS bloquées : 156 entrées, filtres combinés, recherche sans résultat, ouverture/fermeture du détail et de ses références, agrandissement d’image et texte intégral embarqué. Aucune erreur JavaScript capturée. Les rendus à 1 440 et 390 pixels de large ont été inspectés ; les tableaux et diagrammes larges restent défilables. Voir [le résultat HTML](audit-parcours-01/resultats-html.json) et [le contrôle de conservation des sources](audit-parcours-01/verification-livraison.json).

Réserves : pas de qualification Linux 3.44.15 dans cette session ; pas de grande base ; pas de recette humaine déléguée ; pas de comptage exhaustif des requêtes ni de séparation du rendu Windows ; pas de requalification complète des écritures, suppressions et actions Python historiques. L’audit identifie des améliorations et des risques, il ne déclare pas les propositions réalisées ou qualifiées.

La publication est exclusivement documentaire sur `development`. **Aucune modification fonctionnelle ne doit commencer avant validation explicite des conclusions.**
