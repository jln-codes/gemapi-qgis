# GEMAPI-PARCOURS-02B — Formulaires, sections AH et création native

## Résultat et réserve principale

L’extension 0.9.14 et le modèle 906 corrigent la hauteur des quatre fiches de prestations, réunissent leur information de lecture seule et leur contexte, unifient l’identification des sections AH et utilisent le formulaire natif pour créer un enfant patrimonial depuis son parent direct.

**Le retrait intégral de LinkedDialog et LinearDialog est différé.** Les écritures natives couvrent les opérations ordinaires, mais une fiche ouverte avant une modification concurrente peut écraser cette modification. Les éditeurs alternatifs conservent un contrôle explicite de révision qui refuse cet écrasement. Leur maintien provisoire applique la réserve prévue au lot 3 ; aucune nouvelle architecture d’édition n’est introduite pour contourner cette limite.

Le ZIP canonique Linux est livré et reconstruit deux fois à l’identique depuis le commit propre `c33753e9f78d905d98a556ef326aedb6d0671389`. Son installation en profil neuf et les parcours essentiels sont validés sur le paquet final sous Windows et Linux. La recette interactive humaine de 0.9.14 reste à effectuer ; aucun chantier suivant n’est engagé.

## Environnements et protocole

Le poste de travail est Windows ; toutes les commandes hôtes utilisent `cmd.exe`. Les essais graphiques Windows utilisent QGIS Desktop 3.44.13. L’environnement Linux temporaire est le conteneur officiel `qgis/qgis:ltr-noble`, QGIS Desktop 3.44.16, lancé sous Xvfb. Il ne remplace pas une recette humaine sur un poste Linux. L’image de base est épinglée par le digest `sha256:6d433106ecc274c1adf1269529377036b11e66b58083972f030e3f362edb284c`.

| Environnement | Python | Qt / PyQt | SQLite | SpatiaLite |
|---|---|---|---|---|
| Windows 11, QGIS 3.44.13 | 3.12.13 | 5.15.13 / 5.15.11 | 3.53.4 | 5.1.0 |
| Ubuntu 24.04 dans Docker/WSL2, QGIS 3.44.16 | 3.12.3 | 5.15.13 / 5.15.10 | 3.45.1 | 5.1.0 |

Chaque installation graphique utilise le ZIP, un profil neuf et une extraction indépendante de Montagny. La sécurité Python reste sur **Demander**, sans préautorisation de macros. Le réglage de seize connexions par pool, déjà documenté dans `plugin/README.md`, est limité aux profils jetables. Le défaut de quatre connexions a reproduit un blocage d’ouverture ; aucune préférence du profil utilisateur n’est modifiée. Les qualifications à seize connexions ne prouvent pas la disparition de ce blocage au réglage par défaut.

Les archives originales 0.9.12 et 0.9.13 restent hors Git dans `audits/PARCOURS-02/reference-0.9.12/` et `reference-0.9.13/`. La seconde correspond à `fded1f63248a990a91131b9b14de62a2cb5b3f7b`, SHA-256 `13e71e4dfad7e557a3b70bed1b94ff93c0ef3fbde1aaa00f16ffa3a2d17c1ea0`. L’empreinte originale 0.9.12 est vérifiée : `778d79aedc81d889a4d0dd37f24d99bdc912320775fa29ee32559943ca2fcbfe`. Aucune référence n’a été reconstruite.

## Fiches des prestations

Le texte natif situé hors des onglets amène QGIS à ajouter un espace vertical extensible dans sa grille. Après installation des composants enrichis, cet espace absorbe la hauteur disponible. Ce comportement est commun aux trois représentations cartographiques et à `prestations_fiches`.

`feature_details.expand_native_tabs()` attribue l’étirement au rang des onglets et neutralise l’étirement de cet espace. Il n’impose aucune hauteur fixe aux onglets ou aux champs. Les défilements restent disponibles lorsque le contenu dépasse réellement la fenêtre.

`InfoBanner` rassemble le mode réel, la consigne d’utiliser le module Prestations, le contexte enregistré complet non cliquable et le bouton d’actualisation. La note native de secours reste dans le gabarit pour le fonctionnement sans extension ; elle est masquée lorsque le bandeau la remplace. Ce composant accepte aussi un mode éditable pour une réutilisation future. Les désordres, observations et photographies restent éditables et ne reçoivent aucune mention erronée de lecture seule.

Le banc `qualifier_fiches_02b.py` vérifie les quatre vues, les quatre onglets et les hauteurs de fenêtre 600, 740 et 900 pixels. Sur Windows, `prestations_fiches` passe d’onglets de 359 pixels, quelle que soit la hauteur de fenêtre, à 523/663/823 pixels. Les trois vues cartographiques utilisent respectivement 503/643/803 pixels dans ce protocole. Les champs conservent leur présentation et les commentaires photographiques ne sont plus coupés par la hauteur artificiellement réduite de la galerie.

## Sections AH et modèle 906

La seule nouvelle colonne physique est `ah_sections.longueur_m`, virtuelle, non arrondie, calculée par `ST_Length(geom_reference)`. La seule vue modifiée est la branche des sections dans `v_objets_patrimoine`. Aucun référentiel, parent autorisé, contrôle de révision ou cardinalité ne change.

Le fournisseur QGIS masque les colonnes générées. Le constructeur crée donc un miroir d’affichage non modifiable `longueur_m_numerique = length($geometry)`, comme pour les surfaces des stockages. La synthèse lit la mesure SQLite. Le champ d’expression `gemapi_section` disparaît ; toutes les désignations reposent sur le champ physique, avec un secours concis si celui-ci est vide.

Les cinq désignations sont renseignées et trois commentaires génériques supprimés dans les sources JSON/SQL. La comparaison par UUID des 47 tables retrouve exactement ces huit différences ; tous les autres attributs et géométries sont identiques. Le catalogue ne diffère que par `ah_sections` et `v_objets_patrimoine`, outre le numéro 906. Le [handover PostgreSQL](GEMAPI-MODELE-906-POSTGRESQL.md) détaille les cinq lignes avant/après, le calcul et la compatibilité des bases 905.

Les dix SCR métriques sont qualifiés : longueur non arrondie, refus d’écriture manuelle, actualisation après modification de la géométrie, visibilité et lecture seule dans QGIS. Un contrôle complémentaire vérifie une modification géométrique native faisant passer la longueur de 50 à 100 mètres, puis sa relecture indépendante et son affichage QGIS.

## Création et éditeurs

`form_relations.Relations.create_component()` sert désormais les sept familles secondaires, les digues, les sections, ouvrages et stockages AH. Il propose les dimensions géométriques réellement présentes dans le projet, réutilise `GeometryCapture`, puis appelle `iface.vectorLayerTools().addFeature()` avec le parent prérempli. Les FK alternatives sont nulles. La validation du formulaire alimente la transaction native ; elle ne valide pas implicitement un brouillon antérieur.

Entrées retirées : menu « Créer une digue… », menu « Créer un objet lié… », action QGIS « Créer une section manuelle… » et branche relationnelle `prefill_linked`. Le raccourci de modification d’un secondaire est renommé « Modifier l’objet lié… », pour ne plus présenter son éditeur comme une simple consultation.

Mécanismes conservés : LinkedDialog et ses services de modification/suppression ; LinearDialog et les actions Modifier/Supprimer des digues et sections ; services partagés de garde d’écriture et de rafraîchissement ; ReparentDialog et son transfert atomique ; SectorDialog et la transaction combinée tracé–tronçons. Les services Prestations et Surveillance restent inchangés.

La limite de concurrence est reproduite sur une copie : ouverture d’une fiche native, modification SQL indépendante, activation de l’édition, saisie et validation ; la dernière modification gagne sans refus de révision. Une expérimentation avec `QgsAttributeFormInterface.acceptChanges()` bloque l’écriture mais QGIS peut encore renvoyer un succès et émettre `featureSaved` ; ce mécanisme ne suffit pas à fournir une UX fiable. Il n’est pas livré. [API QGIS 3.44](https://qgis.org/pyqgis/3.44/gui/QgsAttributeFormInterface.html) · [Implémentation QGIS examinée](https://github.com/qgis/QGIS/blob/release-3_44/src/gui/qgsattributeform.cpp).

Dans les parcours natifs, fermer puis rouvrir une fiche avant de commencer l’édition si une autre session a pu modifier la base. Pendant une transaction native active, le verrou d’écriture empêche l’écrivain concurrent. Le maintien des éditeurs optimistes évite de retirer une garantie métier sans alternative démontrée.

## Qualification exécutée

| Contrôle | Résultat et portée |
|---|---|
| Fournisseur QGIS natif | 32 cas sous Windows et 32 sous Linux : toutes les dimensions autorisées, simple/multiple, création, attributs, géométrie, annulation, verrou concurrent, suppression autorisée et refus avec enfant ; relecture SQL indépendante |
| Création depuis parent | Neuf familles sous chaque OS : formulaire natif réel, parent prérempli, FK exclusives, brouillon conservé, validation explicite et annulation de capture |
| Prestations et transfert | Candidat Linux installé sous Windows : quatre vues consultatives, galeries, transfert confirmé, création et modification d’une prestation |
| Surveillance | Signalement, capture, observation initiale, photos multiples, observation successive du même désordre, visite directe ; écritures relues indépendamment |
| Parcours 02A Linux | Synthèses et contexte non cliquables, relations directes, sept catalogues complets, listes natives, filtres/sélections/brouillon conservés, consultation d’une prestation sans éditeur spécialisé |
| Python embarqué | Zéro demande relevée dans les parcours graphiques réussis, politique Demander |
| Non-régressions ciblées | 55 tests réussis : désignations, fiches, services liés, transfert, rapports structurants, surveillance, capture et règles des prestations |
| Scénarios historiques 904 | Les deux cas incompatibles sont adaptés : parent désormais obligatoire et colonnes `designation` ; les quatre tests du module passent |
| PDF | Export réel par le dialogue et son worker ; rapports détaillés et synthétiques produits sur copies fictives ; inspection visuelle des rendus, sans refonte du moteur |

Deux bancs plus anciens, essayés à titre complémentaire, restent incompatibles : `test_report_sectors_900.py` emploie `systemes.libelle` et `test_project_generation.py` importe l’ancien symbole `REFERENCE`. Ils ne constituent pas une qualification du modèle 906 et ne sont pas déclarés réussis. Les contrôles courants de filiation, géométrie et distribution couvrent les mécanismes concernés. Aucun ancien contrat n’est réintroduit pour les faire passer.

Un regroupement de classes de tests dans un seul processus a également révélé une destruction de `QgsApplication` incompatible entre bancs. Les classes ont été rejouées dans des processus distincts. Il s’agit d’un défaut du regroupement de qualification, pas d’une recette utilisateur.

## Livraison et décisions restantes

Les captures et résultats utiles sont regroupés dans `recette-parcours-02b/`. Les profils, bases temporaires et archives de comparaison restent dans `audits/`. Seuls les documents et sources génériques sont versionnés.

La construction finale utilise les sources `21aca47` puis l’empreinte canonique fixée par `c33753e`. Le contrôle strict a d’abord révélé un unique retour chariot dans l’en-tête XML du QGZ préparé depuis le dossier Windows. La comparaison établit l’identité des bases et du XML après normalisation CRLF/LF. L’empreinte livrée correspond au clone Linux propre ; aucun contrôle d’intégrité n’a été assoupli. Deux reconstructions finales ont ensuite produit les mêmes octets. Les notices et sources locales ont été alignées sur les fins de ligne déjà enregistrées dans Git, sans changement de contenu.

Le ZIP `dist/gemapi-qgis-0.9.14.zip` possède l’empreinte SHA-256 `220b6306dd8183a3977a65077ec3d43bca601ab6fc75f68c1bd9c62a2d00d4e6`. Il embarque une seule démonstration autonome, son QGZ et les cinq JPEG ; aucun doublon de Montagny n’est ajouté dans `dist/`. Le validateur de distribution passe sous Linux puis Windows : catalogue, intégrité, références photographiques et portabilité des chemins. Les vingt fichiers de recette volontairement absents restent absents. Les PDF détaillés montrent « Photographie indisponible » ; les neuf pages des quatre exemples ont été rendues et examinées, sans avertissement Poppler sous Linux. Ces constats ne requalifient pas l’audio matériel Windows.

Le dernier passage graphique utilise directement ce ZIP canonique : les 48 états de prestations sous Windows et les scénarios représentatifs 02A sous Linux sont réussis, avec zéro demande Python. Les parcours de création native, Surveillance, transfert et rapports ont été exercés sur le candidat Linux antérieur ; les différences de paquet finales concernent l’empreinte et la normalisation des fins de ligne, pas leur code fonctionnel. Les JSON distinguent les empreintes des paquets essayés.

Reproduction depuis un clone propre des sources de construction, sous Linux avec PyQGIS/SpatiaLite : `python3 plugin/tools/build_plugin.py --distribution dist`, puis `python3 tests/model/verifier_distribution.py dist`. Les générateurs JSON/SQL sont contrôlés par le constructeur ; les produits de qualification ne sont pas incorporés à Montagny. [Index des preuves et captures](recette-parcours-02b/README.md) · [Mesures comparatives](recette-parcours-02b/comparaison.md).

La version 0.9.14 doit encore recevoir la recette humaine. Le retrait intégral des éditeurs reste conditionné à un équivalent fiable du contrôle de révision des fiches anciennes. PARCOURS-02C, MEDIAS-01 et QField ne sont pas commencés. Le prototype QField historique n’est pas une implémentation qualifiée du modèle 906. Aucune modification n’est apportée à main, legacy ou gemapi-app.
