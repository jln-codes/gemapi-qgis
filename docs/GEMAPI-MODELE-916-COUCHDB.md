# Reprise CouchDB et conversion 915 vers 916

> Transmission historique. Les commandes de conversion de l’époque se rejouent avec leurs [sources d’origine](historique.md). Pour une reprise neuve, utiliser le [contrat 917](GEMAPI-REFERENTIELS-01-MIGRATION.md).

Conserver une sauvegarde et un relevé privé indexé par famille, ID source et UUID cible. Les décomptes ci-dessous portent seulement sur Montagny fictif 915. Ils ne préjugent pas du contenu institutionnel.

| Source 915 | Traitement dans 916 | Valeurs non nulles dans la démo |
| --- | --- | ---: |
| ouvrages_hydrauliques.longueur, largeur_max, hauteur, annee_construction | Archiver exclusivement | 0 |
| equipements_mesure.dimension_horizontale, dimension_verticale | Archiver exclusivement | 0 |
| desordres.lieu_dit, observations.nombre_desordres | Archiver exclusivement | 0 |
| digues.source_trace | Relevé privé | 5 |
| cours_eau.source | Relevé privé | 105 |
| parties_physiques, structures_constitutives, equipements_mesure et desordres, colonne source_id | Retirer les FK et archiver les références sources | 0 |
| sources_information | Retirer le référentiel après conservation | 6 lignes |
| observations.evolution et suite | Texte unique commentaire et conservation des originaux | 0 |
| photos.ordre | Abandon du rang manuel, relevé privé | 110 |

Pour les observations, reprendre le seul texte disponible tel quel. Si les deux existent, écrire « Évolution — » puis le premier texte, un saut de ligne et « Suite — » puis le second. Conserver séparément le choix `suite_apporter_id`, l’urgence, le parent, la date et les photos. Ne créer aucune observation ou aucun désordre synthétique à partir d’un nombre.

Ne plus alimenter les attributs de nomenclature retirés. Conserver les anciens alias dans le relevé privé, y compris les anciens abrégés de prise d’eau et d’urgence. Utiliser les identités de référence stables. Importer les codes de désordre conformément à la [table de correspondances et aux règles de nommage](GEMAPI-MODELE-916-POSTGRESQL.md). Signaler tout ID local incompatible ou code inconnu avant import. Aucun type historique ne devient automatiquement un embâcle.

## Désordres sans qualification

Traiter une référence absente et `RefTypeDesordre:99` comme un même type « Indéfini ». Conserver la valeur source connue. Un identifiant inconnu reste à résoudre. Sur une même digue, un même AH ou un même site, ranger ensemble les anonymes de ces deux formes par UUID, sans distinction de catégorie ni de composant. Attribuer uniquement `IND-n` après le plus grand suffixe IND déjà occupé. Par exemple, avec IND-8 et DES-21 déjà présents, attribuer IND-9 puis IND-10.

Conserver les désignations renseignées à l’identique. Recenser les anciens noms de forme DES-n par UUID dans le relevé privé (`désignations_DES_conservées` pour le convertisseur SQLite). Leur forme ne suffit pas à reconnaître un nom automatique. Vérifier la provenance avec le relevé de génération initial avant toute correction manuelle. L’ancien abrégé DES du type 18 correspond à DST et ne signale pas une absence de qualification.

## Ordre de reprise

1. Vérifier les huit familles à désignation explicite. Faire compléter les manques sur une copie de travail. Ne pas dériver de noms structurants à partir d’un UUID.
2. Reprendre les référentiels, les patrimoines et les objets avec leurs filiations complètes, en respectant les clés. Reporter seulement les dates de suivi connues et vérifier leur ordre. Les nouveaux champs concernent systèmes, digues, AH, sections, ouvrages et stockages AH, sites terrestres, cours d’eau et tronçons. Préserver la provenance des tronçons et périmètres lorsqu’elle est démontrable.
3. Réserver les noms existants des composants et désordres. Numéroter les anonymes de manière déterministe par famille et UUID, sur l’ensemble de la reprise avant de fragmenter en lots. Enregistrer les correspondances dans le relevé. Conserver les révisions d’origine. Un import en flux dans un ordre aléatoire ne garantit pas cette reproductibilité.
4. Reprendre prestations, observations, liens, photos et originaux. Conserver les BLOB, instants, origines, contributions et mesures disponibles. Les 232 emprises projetées de la reprise historique restent à qualifier séparément. Éviter toute déduction par proximité.
5. Contrôler les effectifs par table, les UUID, les noms personnalisés, les FK, l’intégrité des médias, les identités et les séries avant publication dans un dossier neuf. Traiter les divergences explicitement. Ne pas diffuser le relevé privé.

Pour SQLite, le [convertisseur](historique.md) lit une base 915 et ses médias. Il ne traite pas de source CouchDB. Le migrateur externe doit adapter ses projections et effectuer ses propres contrôles. Aucune base professionnelle n’a été reconstruite dans ce chantier.
