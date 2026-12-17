# Contrat de reprise des référentiels 917

**Référence canonique** [995ff2f62d1014a190b68702820e0816848244d2](https://github.com/jln-codes/gemapi-qgis/commit/995ff2f62d1014a190b68702820e0816848244d2). Ce commit fixe le SQL, les valeurs et les correspondances. Pour les deux extensions, utiliser la [livraison coordonnée](GEMAPI-REFERENTIELS-01.md) Desktop 0.9.38, gemapi-qfield 0.9.4, format 11.

## Entrées de la reconstruction

Construire une **base neuve** par le constructeur du modèle 917, dans le SCR de stockage choisi. Ne jamais mettre à niveau en place une base de recette ni alimenter une base cible à partir de la seule projection 916. Relire les sources qualifiées, les décisions et les relevés privés. Conserver intégralement les sources, les anciennes bases, UUID, médias et chemins relatifs. Terminer toute collecte en circulation avec les extensions et la base du départ.

| Référence | SHA-256 |
| --- | --- |
| [SQL source](../model/schema.sql) | `64a6afb4eb1b22d466ab7bc28d958edcb2b72ef6cb03d90eb9ea1d7110790165` |
| [Catalogue installé](../model/catalogue.sha256), SCR de référence EPSG:2154 | `b23951276d239fb63ac016515783b4720fc02f066f33a175139b865abd782b58` |
| [Valeurs initiales](../model/referentiels_917.csv) | `b00f30433dcab4a25b6c521fa18a96c050f4ed39214fac654987e08b14b06899` |
| [Correspondances 916 → 917](../model/correspondances_916_917.csv) | `d5774aa0055be938d83687ad9b93171ac9672cfca190722b054aeab77211aa1d` |
| [Prestations SIRS v2 documentées](../model/correspondances_sirs_v2_917.csv) | `2309419435cb2bb2087dd5e6ebf2e25eae236be65889076c8177ae1aa5661e57` |

Les CSV utilisent UTF-8, la virgule, les guillemets doubles et les fins de ligne LF. Lire les clés comme du texte. Le hachage du catalogue porte sur les définitions installées, distinctes du contenu initial des tables. [Test reproductible](../tests/model/test_referentiels_917.py) sur une installation neuve et [vérification de la distribution](../tests/model/verifier_distribution.py).

### Requalification dans un dépôt autonome

Le constructeur professionnel 917 conserve sa référence d’origine
`661a5080085b165abd470595af3cb0ef639d40fd` jusqu’à validation de la nouvelle
provenance. Les cinq ressources du tableau conservent leurs chemins et leurs
octets. Le SHA du catalogue installé, indiqué dans le tableau, se distingue
du SHA du fichier témoin `model/catalogue.sha256`, qui est
`1a213117535d4cfe02482080d4b898c4cc05daeb3b7e3481725da105e6435c0b`.

Pour arrêter une nouvelle référence, identifier le dépôt autonome et son
commit qualifié. Comparer les cinq empreintes du contrat privé, reconstruire
une base vierge EPSG:2154 et vérifier son catalogue, ses référentiels et son
intégrité. Rejouer le constructeur sur des données fictives avec le contrôle
Git actif. Enregistrer ensemble le dépôt, le SHA d’origine, le nouveau SHA,
les empreintes et le résultat de la qualification dans le contrat privé
après validation. Jusqu’à cette décision, le constructeur reste ancré au
dépôt d’origine.

## Lire les correspondances

La source 916 est le [SQL de f8b777d](https://github.com/jln-codes/gemapi-qgis/blob/f8b777d10d25d62b8416950bdc7744f60d1e3434/model/schema.sql). La clé de recherche est le couple **table et id_916**. Les 257 lignes couvrent les 239 entrées des 19 référentiels. Plusieurs lignes pour une même clé indiquent des cibles possibles. Ne jamais prendre la première arbitrairement, ni dupliquer la fiche source. Une cible vide indique qu’aucune correspondance directe n’est fournie. La colonne `instruction` s’applique aussi lorsqu’un identifiant est conservé.

| Qualification | Clés source | Traitement |
| --- | ---: | --- |
| Identique | 134 | Reprendre la clé dans son référentiel. |
| Renommage | 27 | Même clé, vocabulaire révisé. |
| Reclassement | 30 | Vérifier le type, puis utiliser sa catégorie cible. |
| Fusion | 19 | Utiliser la cible commune et conserver la nuance d’origine. |
| Scission | 8 | Départager sur pièces, par type qualifié pour les catégories. |
| Suppression | 10 | Conserver la valeur et son contexte dans le registre privé. |
| Arbitrage historique nécessaire | 11 | Aucune affectation sans validation, même si une piste est indiquée. |

Les valeurs locales personnalisées sortant du catalogue initial suivent une revue distincte. Préserver la clé, le code, le libellé et la catégorie d’origine, les commentaires et la décision motivée pour chaque exception. Une suppression n’autorise ni la suppression de la fiche porteuse ni un remplacement générique par Indéfini. Réconcilier les compteurs par famille et UUID, en isolant les cas non résolus. Rejouer les contrôles d’intégrité et documenter les exceptions avant toute diffusion.

## Décisions à appliquer

- **Prestations.** Les UUID préexistants sont maintenus pour les huit types conservés. Les nouveaux UUID v5 utilisent l’espace URL et `gemapi:types_prestations:CODE` ou `gemapi:prestations_categorie:CODE`. L’entretien devient commun, le mode opératoire manuel ou mécanique reste une information historique. Ne pas généraliser les choix fictifs de Montagny pour Étude et Restauration écologique. Distinguer visite programmée, VTA et autres visites d’après leur objet. Les catégories métier comptent respectivement 13, 10, 13, 8, 6 et 10 types dans l’ordre du catalogue. La catégorie technique Indéfini porte le seul type `INDEFINI`.
- **Patrimoine.** Les deux fondations deviennent `RefNature:19` sans inférence de matériau. Garder la précision géotechnique d’origine. `CAC` rejoint `VAC`, `POS` rejoint `STP`. Ne pas déduire un usage pédestre de Voie sur digue. L’ancien type Autre équipement de mesure demande d’abord la recherche d’un type précis. Conserver l’information libre si le choix final est Indéfini. Pied et sommet de talus et corps de digue décrivent la position. La suite Archivé ne déclenche aucune clôture.
- **Désordres.** Les fusions gardent DTS, ERG, BRD, BSD et SUD. Conserver notamment le sens direct ou en retour dans le relevé et dans le texte métier pertinent. Distinguer ALM et CRR sur preuve pour ALT. Réserver COR à Corps étranger. Distinguer BMQ et BDT pour SUC. Vérifier le constat pour FON, DEP et ARR. Pour CLO, BAT, ESS, ESC et MUR, ne retenir CNA que si l’absence d’autorisation est établie. Examiner FOS, ELS, PZO, SDG, OHP et DEV sans inventer un phénomène. Un sondage peut correspondre à une prestation, une tête de piézomètre à une observation et un ouvrage privé à un patrimoine.
- **Désignations.** Conserver les noms existants lors des reclassements. Pour les fiches anonymes appliquer la [numérotation canonique](CONTRAT-METIER-CANONIQUE.md) en ordre reproductible. Les types absents ou indéfinis partagent IND. EMB reste Embâcle. Les intitulés de famille prennent le relais d’un type de composant indéfini.
- **Végétation.** `invasive` est obligatoire. Zéro signifie l’absence de signalement et un le signalement. Examiner les VEI, leur lien patrimonial et le constat daté. Une proximité, la seule appartenance à une digue ou la seule existence d’un VEI ne prouvent rien sur une végétation donnée. Conserver le désordre, ses observations et ses photographies indépendamment de la décision sur la fiche patrimoniale. Aucun déclenchement réciproque.

## Portée de la source SIRS v2

Les 33 libellés attestés proviennent du commentaire associé à `typeInRegistreIds` dans `desktop/src/main/java/fr/sirs/theme/ui/FXPrestationPane.java`, source SIRS-Digues 2 au commit `ff06d0b8aff2093811b83e7c062897d54814c285`, référence Redmine 7782. Ce sous-ensemble décrit des types présélectionnés au registre. Les identifiants seuls de la liste Java ne permettent pas de reconstituer les autres libellés. Les rapprochements proposés n’étendent pas la présélection au logiciel cible. Confronter les codes et libellés à la source effectivement rencontrée, notamment pour la surveillance continue ou annuelle et les techniques de sondage.

## Transmission PostgreSQL

Reprendre les mêmes clés métier et codes dans leurs périmètres respectifs. Conserver le rattachement obligatoire de chaque type de prestation à une catégorie, les types personnalisables, les états actifs, l’ordre et les références historiques. L’information de catégorie de la prestation mobile se déduit du type, sans ajouter de colonne métier côté serveur. Les codes courts de désordre sont uniques et comportent trois lettres majuscules. Admettre le type indéfini indépendamment de la catégorie du constat.

L’équivalent PostgreSQL de l’attribut est `invasive boolean NOT NULL DEFAULT false`. Inclure ses modifications dans le contrôle de révision et l’attribution de l’auteur. Maintenir les garanties propres au moteur serveur. Les filiations, captures, mesures, contributions, photographies et règles de conservation ne changent pas. Aucun changement de dépôt serveur ou de migrateur ne fait partie de cette livraison.
