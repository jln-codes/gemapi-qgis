# GEMAPI-REFERENTIELS-01 — Qualification du candidat 917

Le candidat de `development` associe gemapi-qgis **0.9.38**, gemapi-qfield **0.9.4**, SQLite **917** et le format terrain **11**. Le [commit du catalogue](https://github.com/jln-codes/gemapi-qgis/commit/995ff2f62d1014a190b68702820e0816848244d2) fixe le modèle. Le [commit coordonné f00ee5e](https://github.com/jln-codes/gemapi-qgis/commit/f00ee5e770dcdf1f36728557b97bdaff9b922f78) contient les sources des deux extensions. Le point de départ était `f8b777d`. Les quatre ZIP opérationnels 911 appartiennent aux [archives de l’édition d’origine](historique.md). La promotion et la publication d’une version stable restent hors périmètre.

## Décisions

Le [contrat canonique](CONTRAT-METIER-CANONIQUE.md), le [dictionnaire](../model/dictionnaire.md) et le [contrat de migration](GEMAPI-REFERENTIELS-01-MIGRATION.md) documentent la version, les clés, les choix historiques et leurs empreintes. L’installation neuve contient 48 tables, dont deux techniques. Seule la végétation reçoit un nouvel attribut métier. Les désordres VEI restent indépendants. Les vues de présentation emploient le libellé de famille pour les qualifications indéfinies. Les rendus des cartes et les mesures n’utilisent pas le signalement invasif comme critère de géométrie ou de classement.

La FK de catégorie d’un type de prestation est obligatoire. Une septième entrée technique **Indéfini** accueille l’unique type de même nom, sans attribuer artificiellement une intervention à un domaine. Le catalogue reste personnalisable. Le format 11 transporte la catégorie de saisie du type de prestation et le booléen invasif. Le bureau contrôle le type et sa catégorie, puis enregistre la seule FK de type sur la prestation. Une mission antérieure doit être terminée dans son environnement de départ. Le lecteur refuse le format 10.

Pour les visites périodiques, l’[article 3 de l’arrêté du 8 août 2022](https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000051064362) emploie « visites de surveillance programmées » et inclut les visites techniques approfondies. Le choix **Visite de surveillance programmée (VSP)** désigne dans GEMAPI la visite courante programmée. Utiliser **VTA** lorsque la prestation est explicitement une visite technique approfondie. VSP est le raccourci de saisie choisi pour ce catalogue. L’article ne prescrit pas ce sigle.

Les libellés historiques conservés dans les correspondances ne sont pas des options de saisie. Dans le patrimoine, choisir **Fondation** sans présumer la nature du terrain et **Voie d’accès** sans déduire un usage pédestre. Pour le suivi, distinguer le nouveau type Suintement du type Indice de fuite.

## Utilisation

1. Dans Prestations, choisir la catégorie puis le type. Sur le terrain, vérifier la sélection après tout changement de catégorie. Conserver la fiche métier unique et choisir l’emprise indépendamment des liens.
2. Dans Suivi du patrimoine, choisir la catégorie pour restreindre les types. **Indéfini** reste disponible quelle que soit la catégorie. Le code court du type sert à la numérotation initiale. Un changement de type conserve la désignation enregistrée.
3. Dans une fiche de végétation, choisir une des sept familles et, si nécessaire, cocher **Végétation invasive**. Laisser le nom vide à la création pour obtenir une désignation automatique. Le formulaire Desktop transmet une valeur absente pour cette saisie vide afin de respecter le contrôle des chaînes vides et la numérotation SQL.
4. Dans les filtres de rapports, parcourir les types par catégorie ou effectuer une recherche. Les valeurs cochées restent visibles. Les fiches et synthèses reprennent les libellés de la base sans multiplication des effectifs.

## Qualification locale sous Linux

| Niveau | Banc ou preuve | Résultat |
| --- | --- | --- |
| Base neuve | [Tests 917](../tests/model/test_referentiels_917.py) | 19 référentiels, 293 entrées, codes, libellés, identifiants, FK, catégories et empreinte contrôlés. `integrity_check` vaut `ok`, aucune anomalie de FK. |
| Écritures | Végétation sur connexion protégée et relecture indépendante | Valeur initiale 0, passage à 1, révision incrémentée. NULL, −1, 2, 0,5 et texte refusés. Retour arrière intégral. |
| Patrimoine et suivi | [Scénarios terrain](../plugin/tests/qualifier_qfield_03a.py), [suivi](../plugin/tests/qualifier_qfield_03b.py) | 20 combinaisons patrimoniales, six géométries de désordres, visites, transferts, suppressions, conflits et rejeu. |
| Mission sélective | [02A](../plugin/tests/qualifier_qfield_02a.py) | Retour mixte, Haie-1 invasive, SUI-1 et Visite ponctuelle, annulation et rejeu. |
| Missions et numérotation | [02B](../plugin/tests/qualifier_qfield_02b.py), [séries](../plugin/tests/qualifier_series_916.py) | Deux collectes et bases vierges. 30 fiches des huit familles, 15 conflits de numérotation résolus. |
| Régression automatisée | Suites modèle, projet, terrain, médias, suivi et PDF du workflow | 101 tests distincts réussis, en complément des tests ciblés 917. |
| QGIS Desktop graphique automatisé | [Profil vierge et ZIP installé](../plugin/tests/qualifier_referentiels_desktop.py) | Sept catégories de prestations et dix de désordres. Depuis un équipement, Création de mares puis Indéfini. VEI-1 conservé après changement vers Suintement. Haie-1 créée invasive puis modifiée. Aucune demande d’exécution Python du projet. |
| Démonstration et rapports | [Parcours Desktop](../tests/model/qualifier_desktop_913.py), [formulaires Qt](../tests/model/qualifier_formulaires_913.py) | 64 couches locales valides après déplacement. 90 JPEG issus de cinq sources et vingt absences voulues. Détail PDF de sept pages avec « Photographie indisponible », synthèse et sélection sur 400 désordres et 104 prestations. |
| PyQGIS et GeoPackage | [Filtres et retour 917](../plugin/tests/qualifier_referentiels_terrain.py) | Sélecteurs par catégorie, refus de références incompatibles, Haie invasive, Pied de talus, VEI et Hydrocurage. Rejeu sans doublon. |

Environnement Desktop Linux, QGIS 3.44.15-Solothurn, SQLite 3.45.1, SpatiaLite 5.1.0, GEOS 3.12.1. La [réserve SQLite 3.53.4](GEMAPI-SQLITE-INTEGRITE-01.md) reste applicable. Aucun essai Android n’est prévu dans ce chantier. Les parcours pilotés sous Linux ne valent pas recette humaine.

### Essais graphiques et réserves

QField 4.4.0 sous Linux, projet sélectif ouvert hors connexion sous Xvfb. Le parcours depuis une digue a permis de créer une prestation reprenant son emprise avec deux liens informatifs. La liste présente sept catégories et huit types dans Maintenance et exploitation. Une première version laissait transitoirement apparaître une clé de type après changement de catégorie. Le défaut conditionnel du projet a été repris et testé par les expressions PyQGIS. Le champ mobile masqué `type_sans_categorie` conserve le seul type connu d’un désordre sans catégorie, à côté du choix Indéfini. Il ne crée aucune catégorie dans la base.

Le second passage sur la version corrigée a vérifié la remise à vide du type après changement de catégorie. Depuis un désordre, le pilote du formulaire natif a enregistré Cartographie de terrain, puis la contribution explicite du désordre. Son retour a ajouté une prestation et un lien. Le passage suivant a créé Haie-1 avec `invasive=1` et SUI-1 après sélection d’Érosion interne. Les relectures SQLite indépendantes ont confirmé ces valeurs. Les deux retours ont passé le contrôle des FK, le contrôle d’intégrité et le rejeu sans écriture supplémentaire.

Ces essais graphiques ont utilisé des copies jetables et des pilotes QML temporaires hors distribution. Un premier pilote trop rapide s’est interrompu au changement de couche, avec un plantage durant les essais. Sur les passages séparés, des messages OGR `unable to open database file` pendant des lectures et des avertissements de liaisons QML subsistent. Aucune perte observée lors des retours contrôlés. Cette qualification ne couvre ni les gestes tactiles ni tous les parcours de modification dans l’application mobile. Les scénarios complets et les modifications sont aussi exercés automatiquement par le fournisseur OGR.

Sept tests de disposition des fiches passent après actualisation du banc qui attendait encore le modèle 905. Les 178 relations du gabarit sont comparées avant et après configuration, les onglets attendus distinguent les fiches de suivi et les formulaires patrimoniaux. Le test d’initialisation existant utilise désormais l’instance de présentation réelle. Aucun comportement de compatibilité n’a été ajouté aux extensions.

**Activer gemapi-qgis avant d’ouvrir les fiches du projet Desktop.** Dans un essai isolé sans extension, les couches se chargent mais QGIS 3.44.15 s’arrête brutalement à la construction du formulaire de végétation. L’essai a reproduit le problème avec et sans l’adaptation du nom automatique. Il disparaît dans le banc lorsque les éditeurs GEMAPI absents du registre sont remplacés temporairement par des éditeurs texte. Le parcours avec l’extension activée est celui qualifié pour la livraison. Aucune substitution n’est livrée.

## Reconstruction et vérification

Utiliser un clone propre de la livraison coordonnée sous Linux avec les dépendances du [workflow](../.github/workflows/branch-policy.yml). Les identités de collecte et les dates des missions doivent être vérifiées sur les ZIP du même lot. Utiliser le manifeste qui accompagne les archives téléchargées.

```sh
export QT_QPA_PLATFORM=offscreen QGIS_PREFIX_PATH=/usr PYTHONPATH=.:plugin
mkdir -p audits
/usr/bin/python3 scripts/check_public_content.py
/usr/bin/python3 -m unittest -v tests.model.test_referentiels_917
/usr/bin/python3 plugin/tools/build_plugin.py --distribution audits/candidats-917
/usr/bin/python3 tests/model/verifier_distribution.py audits/candidats-917
/usr/bin/python3 scripts/check_public_content.py audits/candidats-917
```

Dans GitHub Actions, ouvrir l’exécution réussie du commit de livraison sur `development` et télécharger **gemapi-recette-917** avec une session GitHub autorisée. Après extraction, exécuter `sha256sum --check --strict manifeste-917.sha256` dans le dossier contenant les quatre ZIP. La conservation de cet artefact de recette est limitée à 30 jours. L’archive Desktop contient la démonstration autonome.

## Preuves de livraison du code coordonné

Les deux tâches de la [CI 49953077094](https://github.com/jln-codes/gemapi-qgis/actions/runs/49953077094) ont réussi sur `f00ee5e770dcdf1f36728557b97bdaff9b922f78`. Elles couvrent notamment les dix projets vierges, les échanges sur dix SCR, l’installation des ZIP, le rechargement dans la même session, la double construction de Montagny et la conservation des quatre ZIP opérationnels 911. Les essais dans l’application QField réelle décrits plus haut sont locaux. Dans le formulaire QField, la case native de végétation prend l’aspect d’un interrupteur Faux/Vrai.

[Lot de recette de cette exécution](https://github.com/jln-codes/gemapi-qgis/actions/runs/49953077094/artifacts/17070637305) · [Résultats et captures Desktop](https://github.com/jln-codes/gemapi-qgis/actions/runs/49953077094/artifacts/17070892814). Le lot de recette téléchargé via l’API GitHub pèse 43 900 344 octets. Son empreinte SHA-256 est `bc099180a873d9163950caecad696ae6de909ea3542ac56d8db5c0ee8bd15cea`. Les quatre contrôles du manifeste et les tests des archives ZIP ont réussi. Les deux extensions sont identiques octet par octet aux ZIP obtenus dans un clone local neuf. Chaque nouvelle construction de missions produit ses propres identités de collecte.

```text
# gemapi-qgis 0.9.38 | gemapi-qfield 0.9.4 | SQLite 917 | format terrain 11
# Commit f00ee5e770dcdf1f36728557b97bdaff9b922f78 | GitHub Actions 49953077094 | tentative 1
0cb9b833e8b9c776604f8145b4f1d8541c45eb819ede4c501754d3567b3cff1b  gemapi-qgis-0.9.38.zip
2a170b64a78c40de6e7d24af7b6246e393fa7330dcb4fbdda9b3cb903c845573  gemapi-qfield-0.9.4.zip
dcdcdb16653658a8aa3538b6fab55985d4107220337c825a32dc41d6716cc3a6  montagny-terrain-917.zip
7d42a8adee05053133a0a1cc9e25a74c85f128af0daec9dae9ef6aec6106cb90  montagny-terrain-917-selectif.zip
```
