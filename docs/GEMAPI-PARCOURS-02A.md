# GEMAPI-PARCOURS-02A — Formulaires et navigation

Version livrée : **0.9.13**, modèle SQLite **905 inchangé**. Sources de départ : `b411706`, dernier commit fonctionnel `a51fc9d`. Mise en œuvre des arbitrages consécutifs à [PARCOURS-01](GEMAPI-PARCOURS-01.md), le 11 décembre 2026.

**Distribution Windows de recette.** La construction canonique depuis un état propre sous Linux et la qualification Linux restent à effectuer. Le travail de cette session utilise exclusivement Windows et cmd.exe. Aucune recette interactive humaine n’est revendiquée.

## Résultat

Les synthèses conservent leurs calculs et leurs tableaux, avec des désignations informatives. Relations présente les enfants directs et ouvre une table native filtrée, en mode formulaire et positionnée sur l’enfant choisi. L’utilisateur peut ensuite changer d’entité dans la même liste. Le contexte hiérarchique reste visible sans ouvrir de nouvelles fiches d’ancêtres.

Les opérations régulières passent par les modules Prestations et Surveillance. Les boutons de signalement/visite des fiches patrimoniales et les actions Surveillance du registre QGIS sont retirés. Les raccourcis patrimoniaux de création, de transfert et de gestion du tracé–tronçons restent disponibles. Les éditeurs LinkedDialog et LinearDialog sont conservés.

Les quatre vues de prestations restent consultatives. L’ouverture d’une prestation depuis Relations ouvre leur catalogue natif, sans lancer CreationDialog. Désordres, observations et photos conservent leurs possibilités d’édition native jusqu’à PARCOURS-02C.

## Composants et choix de navigation

| Composant | Modification |
|---|---|
| `admin_dashboard.py` | Désignations des composantes en texte ; suppression du gestionnaire d’ouverture modale depuis Synthèse. Calculs, valeurs, regroupements et surfaces inchangés |
| `feature_details.py` | Contexte patrimonial en texte, sans connexion de clic au navigateur de contexte ; retrait des boutons Signaler/Visite sur les familles patrimoniales |
| `form_catalog.py` | SE → Digues uniquement dans Relations ; distinction des familles ayant un onglet Relations de celles couvertes par Historique/Galerie |
| `form_relations.py` | Suppression de la requête indirecte SE → Tronçons ; consultation par `showAttributeTable`, filtre sur la FK directe, mode `QgsDualView.AttributeEditor` et positionnement par UUID/FID |
| `form_layout.py` | Constructeur des formulaires : retrait de Relations sur désordres et observations ; aucune modification des relations physiques |
| `plugin.py` | Arrêt de l’enregistrement des trois actions Surveillance, services métier conservés |
| `demo_storage.py`, `metadata.txt` | Empreinte stricte du TAR actualisée après changement du QGZ ; version 0.9.13 |
| Aide, notices, README, feuille de route, contexte AGENTS | Explication des nouveaux parcours et des lots suivants |

Les sources du constructeur sont mises à jour dans `form_layout.py` et `form_catalog.py`. Le gabarit XML territorial et ses styles restent inchangés ; `project_template.project_bytes` applique la nouvelle configuration à chaque génération, y compris aux projets vierges. La démonstration et les ressources du ZIP sont produites avec ce constructeur, sans retouche manuelle du seul produit distribué.

### Liste native des enfants

Le catalogue non spatial est préféré pour parties physiques, structures constitutives, ouvrages hydrauliques, ouvrages particuliers et végétation. Il rassemble toutes leurs dimensions géométriques. Équipements de mesure et cheminements disposent respectivement d’une couche ponctuelle et linéaire unique. Ces sept familles sont effectivement consultées par le banc.

Le filtre de consultation porte sur la FK du parent immédiat. Aucun `subsetString` ni ensemble de sélection de couche n’est remplacé. Un filtre utilisateur déjà posé sur le catalogue reste donc actif et peut masquer des enfants ; ce comportement est explicité dans l’aide. Le panneau ne contourne pas un filtre en ouvrant une autre dimension géométrique.

Chaque clic ouvre **une nouvelle table native**, sans chercher à réutiliser une table déjà ouverte. Cela préserve ses filtres, son entité courante et ses brouillons. Une fois la table ouverte, les enfants sont parcourus dans sa liste sans nouvelle fenêtre par entité. Les ouvertures répétées restent possibles : aucun gestionnaire global ni système de déduplication des fenêtres n’est ajouté. Fermer cette table permet de retrouver la fiche parente, qui reste ouverte.

La table est dimensionnée au maximum à 1 080 × 760 pixels, dans l’espace disponible de l’écran, sans maximisation obligatoire. QGIS Windows renvoie ici un dialogue contenu : le dimensionnement vise sa véritable fenêtre après le passage au mode formulaire. Le banc vérifie sa largeur effective, pas seulement la demande de redimensionnement. Les petits écrans peuvent nécessiter les défilements natifs. Le catalogue permet la consultation de toutes les formes ; pour numériser, l’utilisateur conserve les couches géométriques natives correspondantes.

L’ouverture et le positionnement ne demandent ni `save()` sur la fiche d’origine, ni commit, ni rollback de la session native. Le banc vérifie qu’un brouillon existant reste modifié, non enregistré, puis explicitement annulable. L’annulation dans ce banc est une opération de qualification sur une copie, pas un comportement de l’extension.

### Fil d’Ariane informatif

Les composants natifs de liste/formulaire manipulés (`QgsDualView`) sont liés à une couche et savent changer son entité. Une navigation ascendante générique entre différentes couches demanderait de réaffecter le contexte, de gérer le retour, les variantes géométriques et les brouillons. Aucun parcours natif simple entre familles n’a été qualifié comme répondant à ces garanties sans orchestration supplémentaire.

Le choix retenu est donc **le contexte complet non cliquable** : les ancêtres et leurs désignations restent calculés par `patrimoine.ancetres`, mais un clic ne crée plus de fiche. Les synthèses suivent le même principe. La consultation d’une autre famille utilise le panneau des couches ou une relation directe.

L’historique d’un désordre conserve ses liens vers les observations, et la galerie conserve l’accès à l’image agrandie et à la fiche photographique. Ces accès documentaires restent utiles et ne constituent pas une navigation de synthèse ou d’ancêtres.

## Organisation des fiches et accès provisoires

| Famille | Organisation 0.9.13 |
|---|---|
| SE, AH | Synthèse · Fiche · Relations · Traçabilité |
| Digues et composantes structurantes avec synthèse | Synthèse · Fiche · Relations · Traçabilité |
| Objets secondaires | Contexte compact, Fiche · Relations · Traçabilité, transfert atomique |
| Quatre vues Prestations | Fiche · Photographies · Mesures historiques · Traçabilité, lecture seule |
| Désordres | Fiche · Historique · Traçabilité |
| Observations | Fiche · Photographies · Traçabilité |
| Photos | Fiche et traçabilité, galerie et visionneuse conservées |

Les onglets Relations des désordres et observations sont supprimés. L’historique permet toujours d’ouvrir chaque observation ; la galerie permet d’ouvrir chaque fiche photo. Les tables natives Observations, Désordres et Photos restent éditables et accessibles depuis le panneau des couches, y compris pour les suppressions et corrections encore absentes du module spécialisé.

Les boutons Modifier/Ajouter une observation sur un désordre et Corriger/Ajouter des photographies sur une observation sont **provisoirement conservés**. Ils concernent des données opérationnelles, assurent la continuité des capacités actuelles et seront réexaminés dans PARCOURS-02C. Les raccourcis supprimés dans ce lot sont ceux dispersés dans les fiches du patrimoine stable et leurs relations.

« Créer depuis cette fiche… » est réservé aux enfants patrimoniaux directs. Il conserve les appels existants à LinkedDialog, LinearDialog, à l’ajout natif des ouvrages/stockages AH et à SectorDialog. Il est masqué pour prestations, désordres et observations, et la méthode de création refuse aussi ces destinations. Les tronçons restent accessibles depuis une digue, depuis leur famille et dans les synthèses agrégées des SE.

Les trois actions du registre **Surveillance · Signaler un désordre**, **Surveillance · Consigner une observation**, **Surveillance · Modifier la fiche** ne sont plus enregistrées à l’activation ou à la réactivation. Le gabarit n’en comporte pas de doublon. Le service `surveillance.dispatch` demeure disponible pour les usages internes. L’action **Modifier cette prestation** et les actions des éditeurs patrimoniaux alternatifs sont conservées.

Le bouton **Depuis la sélection sur la carte…** de Surveillance et l’outil de recherche cartographique Prestations sont qualifiés dans les deux versions. Sélection explicite du patrimoine, préremplissage et moteurs de capture sont conservés ; aucune proximité ne devient un rattachement automatique.

## Référence et distribution

Le ZIP 0.9.12 original est conservé localement sous `audits/PARCOURS-02/reference-0.9.12/`, avec SHA256SUMS, référence fonctionnelle et notice de comparaison. Son empreinte vérifiée avant modification est :

```text
778d79aedc81d889a4d0dd37f24d99bdc912320775fa29ee32559943ca2fcbfe
```

Il est également accessible dans [l’historique du dépôt](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/dist/gemapi-qgis-0.9.12.zip). Aucune reconstruction de référence n’a été utilisée.

Le [ZIP 0.9.13 de recette Windows](../dist/gemapi-qgis-0.9.13.zip) embarque une seule démonstration autonome : QGZ, base et cinq JPEG dans son TAR. Aucun doublon de Montagny n’est ajouté à dist. La base et les cinq fichiers photographiques sont identiques **octet pour octet** à la référence Linux 0.9.12 ; les vingt références volontairement absentes restent absentes. Le contrôle strict du TAR est conservé, avec nouvelle empreinte pour le seul QGZ modifié.

Le contrôle indépendant des XML trouve uniquement la suppression de l’onglet Relations sur les couches désordres et observations. Les styles, champs, contraintes, autres formulaires et les **181 relations QGIS** sont identiques. Les changements de synthèses et boutons relèvent des composants du plugin. Les sources du schéma, `patrimoine.py`, transfert, tracé–tronçons, capture historique et écritures/médias Surveillance sont inchangées.

L’archive de recette est reproductible localement à partir des mêmes sources et de la même démonstration préparée. Cela ne constitue pas une attestation de construction canonique Linux ni d’identité entre différentes versions de dépendances. Les [empreintes et détails de conservation](recette-parcours-02a/verification-distribution.json) font partie de la livraison.

## Qualification automatisée et graphique

Environnement : **Windows, QGIS Desktop 3.44.13-Solothurn, Python 3.12.13, SQLite 3.53.4, SpatiaLite 5.1.0**. Moteur Qt `windows`, écran disponible 1 680 × 1 050 à 96 dpi. Chaque version est installée depuis son ZIP dans un profil distinct, avec une extraction indépendante de Montagny. La politique Python reste **Ask**, aucun accord global n’est ajouté. Les captures proviennent des widgets réels de QGIS.

| Contrôle | Résultat |
|---|---|
| Calculs de fiches et données physiques | 7 tests `test_feature_details` réussis, dont comparaison des agrégations avec les FK physiques et contrôle de l’historique/galerie |
| Transfert et intégrité | 4 tests `test_reparent` réussis, sept familles, identité/géométrie/descendants, FK exclusives, cibles invalides et conflits |
| Surveillance et médias | 12 tests `test_surveillance` réussis : six géométries, parents, révisions, import, erreur SQL, compensation et récupération |
| Contrats Prestations | 10 tests `test_record` réussis |
| Écritures Prestations | 4 tests `test_edit_integration` réussis, capture historique, révision, précision des quantités, suppression et treize rattachements |
| Périmètres des rapports | Deux tests historiques compatibles réussis (oracle FK des structurants et contrat des groupes). Deux autres scénarios 904 sont incompatibles avec 905, voir réserve ci-dessous |
| Comparaison Desktop | Synthèses sans liens, fil d’Ariane informatif, zéro action Surveillance enregistrée, onglets cibles, sept familles secondaires, catalogue Prestations consultatif et absence de lancement de son éditeur |
| Éditions natives existantes | Filtre de couche non vide et sélection conservés, table déjà ouverte conservée, brouillon encore modifié après ouverture d’une autre table, puis rollback explicite réussi |
| Création depuis parent | Équipement créé depuis Relations d’une digue, capture sur le vrai canevas, attributs et FK relus depuis une connexion indépendante |
| Écriture native | Désignation de digue modifiée : ancienne valeur avant commit, nouvelle après commit ; géométrie conservée |
| Transfert graphique | Annulation puis confirmation depuis fiche d’une partie physique, relecture SQL du nouveau parent et verrouillage du sélecteur natif |
| Prestations graphique | Quatre vues consultatives, galeries et visionneuse ; création sur cours d’eau et modification par le module, relectures SQL |
| Surveillance graphique | Signalement, capture, observation initiale avec trois photos, observation suivante du même désordre, correction et photo supplémentaire, visite directe, géométries ligne/surface/multipartie, annulation et refus d’écriture incohérente |
| Cycle du plugin | Désactivation/réactivation, brouillon retiré de l’écriture et zéro action Surveillance réenregistrée |
| Projet vierge installé | Service du ZIP installé, base vide modèle 905, 66 couches et 181 relations valides, intégrité/FK conformes, réouverture après déplacement |
| Conservation de Montagny | Comparaison binaire base + cinq JPEG avant distribution ; contrôle SQL des données sur copies de comparaison et intégrité/FK après parcours |

Au total, **39 tests unitaires applicables réussissent** (33 principaux, quatre écritures Prestations et deux périmètres). Le lancement exploratoire de `test_report_scope_904` a aussi exécuté deux scénarios incompatibles avec le modèle actuel : création d’un objet secondaire autonome et insertion de `systemes.libelle`. Ils échouent de manière identique sur les copies 0.9.12 et 0.9.13, avec les contraintes 905 attendues. Ce lot ne modifie ni ces tests historiques ni le modèle pour les faire réussir. Les [résultats de reproduction](recette-parcours-02a/tests-historiques-904.json) explicitent cette réserve ; aucun succès global de toutes les suites historiques n’est annoncé.

Les qualifications graphiques réutilisent les lanceurs existants et quittent QGIS normalement. Les supports ont été adaptés aux liens et actions désormais retirés ; un accès à une méthode non exposée par PyQGIS et une hypothèse incorrecte sur les familles monodimensionnelles ont été corrigés dans le banc, sans changement du modèle.

### Comparaison des parcours et performances

Les séries finales de comparaison sont exécutées successivement. Un délai de stabilisation de **60 ms** et le traitement des événements Qt sont inclus dans chaque timing. Une valeur par ouverture n’est pas un benchmark statistique ni un temps de rendu final du compositeur Windows. Le périmètre reste Montagny : **548 identités, 429 liens**, dont deux digues dans le SE retenu. Aucune extrapolation à une grande base.

Les [mesures comparatives détaillées](recette-parcours-02a/comparaison.md) reprennent les nombres de fenêtres et les durées brutes. Le gain recherché est la cohérence du parcours : la première ouverture d’une table peut être plus coûteuse qu’une fiche isolée, mais les autres enfants sont parcourus dans cette même table.

- **Digues du SE** : avant, chaque lien ouvre une fiche supplémentaire ; après, une table réunit les deux digues, positionnée sur la ligne choisie. Le parent reste ouvert et le changement d’entité n’ajoute pas de fenêtre.
- **Parties physiques et secondaires** : avant, la consultation ouvre une fiche spatiale ; après, le catalogue réunit les formes disponibles et filtre la FK directe. Les sept familles sont parcourues.
- **Retour** : fermer la table retrouve la fiche initiale ; cliquer sur un ancêtre ne crée plus une nouvelle fiche. Aucune pile de navigation ni fenêtre globale n’est ajoutée.
- **Prestation depuis Relations** : avant, ouverture de l’éditeur métier ; après, consultation du catalogue en lecture seule. La création reste accessible depuis le module.
- **Désordre et observation** : les contenus métier Historique/Photographies remplacent les listes redondantes de Relations ; l’accès aux fiches des observations et photos reste disponible.

### Captures avant/après

Les [planches comparatives](recette-parcours-02a/captures.md) présentent SE, AH, digue, partie physique, désordre, observation photographiée, prestation depuis Relations et liste des digues filtrées. Le « avant » de prestation est volontairement l’éditeur effectivement lancé dans 0.9.12, pas une maquette d’une consultation qui n’existait pas dans ce parcours.

## Limites et suites

1. **Linux non qualifié dans cette session.** Construire le ZIP canonique depuis les sources propres, puis tester installation, création de projet, listes, transactions, photos et PDF sous QGIS Linux 3.44.15. Les réserves Windows antérieures concernant l’audio restent hors périmètre.
2. **Recette humaine restante.** Les tests graphiques automatisés ne remplacent pas le jugement ergonomique de l’utilisateur, notamment sur petits écrans et bases importantes.
3. **Pas de réutilisation globale de fenêtres.** Une table par ouverture explicite ; navigation sérielle dans cette table. Les filtres personnels peuvent réduire le résultat et ne sont jamais effacés silencieusement.
4. **Édition des catalogues et géométrie.** Le catalogue est adapté à la consultation et aux attributs ; utiliser la couche géométrique correspondante pour numériser. Les éditeurs alternatifs restent disponibles jusqu’à une étude d’équivalence PARCOURS-02B.
5. **Opérations Surveillance encore mixtes.** Tables natives, correction des photos et suppressions sont conservées jusqu’à PARCOURS-02C. Ne pas appliquer de lecture seule au schéma ou aux futurs projets QField.
6. **Projets personnels existants.** Les nouveaux onglets sont livrés par le constructeur et le nouveau QGZ. Un ancien QGZ personnel doit être régénéré/synchronisé avec les outils existants, après sauvegarde ; aucune mutation silencieuse d’un projet utilisateur n’est ajoutée.
7. **Non-régression ciblée.** Les dix SCR et les rendus PDF ne font pas l’objet d’une nouvelle campagne exhaustive dans ce lot. Leurs services, les données et le modèle sont conservés ; les contrôles physiques et suites ciblées sont détaillés ci-dessus.

La [feuille de route](feuille-de-route.md) distingue PARCOURS-02B puis PARCOURS-02C, suivis de MEDIAS-01 et QFIELD-02 sur instruction distincte. Aucun de ces chantiers n’est commencé. Main, legacy, gemapi-app et le prototype QField ne sont pas modifiés.

Les documents, supports et sources sont publiés sur development avec le ZIP de recette. Les archives de référence, profils, bases temporaires et fichiers créés pendant les qualifications restent uniquement dans `audits/`.
