# Transmission PostgreSQL du modèle 916

Le [contrat canonique](CONTRAT-METIER-CANONIQUE.md) s’applique à l’édition complète. Ce document décrit les adaptations à prévoir. Aucune migration PostgreSQL n’a été exécutée.

## Désignations persistantes

Exiger une désignation explicite non blanche pour les systèmes, digues, AH, leurs sections, ouvrages et stockages, cours d’eau et sites terrestres. Les tronçons gardent leurs bornes métriques. Les désignations des prestations, observations et photos restent facultatives et ne participent à aucune série.

Pour une création sans nom dans les huit autres familles numérotées, remonter la filiation principale jusqu’à la digue, l’AH ou le site. Une section, un ouvrage et un stockage du même AH partagent le même périmètre. Un désordre indirect suit le composant. Ignorer associations secondaires, position géographique et contexte descriptif.

| Table | Référence du préfixe | Exemple | Sans qualification |
| --- | --- | --- | --- |
| parties_physiques | type_partie_id | Talus-1 | Partie physique |
| structures_constitutives | type_structure_id | Palplanches-1 | Structure constitutive |
| ouvrages_hydrauliques | type_id | Vanne-1 | Ouvrage hydraulique |
| ouvrages_particuliers | type_id | Barrière-1 | Ouvrage particulier |
| equipements_mesure | type_id | Piézomètre-1 | Équipement de mesure |
| cheminements | type_cheminement_id | Voie d'accès-1 | Cheminement |
| vegetation | famille_vegetation | Arbres-1, Herbacées-1, Buissons et arbustes-1 | Végétation |
| desordres | type_desordre_id | EMB-1, IFU-1, TER-1 | IND pour une FK absente ou le type Indéfini |

Reprendre le libellé du type ou de la famille de végétation. Pour BAR « Barrière / chaîne », le préfixe est « Barrière ». Le type de partie INDETERMINE, l’équipement IND et les entrées « Indéfini » des composants utilisent le repli générique. Conserver les codes et libellés de leurs nomenclatures.

Seuls les désordres utilisent des codes courts. Porter sur `types_desordre.code` une contrainte obligatoire, unique et de forme `^[A-Z]{3}$`. Affecter IND à `RefTypeDesordre:99` et exclure DES des nouveaux codes. Après jointure externe sur le type, employer `COALESCE(t.code, 'IND')` pour la numérotation. Les deux représentations partagent le même compteur et le même verrou éventuel. Le filtre « Indéfini » couvre la FK nulle et la référence 99, quelle que soit la catégorie. Les regrouper sous la même clé pour les bilans. Conserver les FK historiques et tous les noms renseignés, y compris DES-n. Le préfixe seul ne prouve pas une attribution automatique. Conserver IFU pour RefTypeDesordre:10. Les anciens abrégés TRR et DES deviennent TER et DST pour les types 7 et 18. Ajouter RefTypeDesordre:74 Embâcle, code EMB, dans RefCategorieDesordre:5. Ne reclasser aucune fiche. Les [valeurs installées](../model/schema.sql) font foi pour la totalité des 75 types.

Dans la transaction de création, prendre le maximum des suffixes décimaux des noms existants de même famille, même patrimoine principal et même préfixe littéral, puis ajouter un, à partir de 1. Inclure les noms personnalisés de cette forme. Respecter les accents et les tirets. Un nom enregistré est librement modifiable. Préserver son contenu quand un type ou un parent change. Pas de renumérotation des voisins après suppression. Une désignation ne remplace jamais la clé UUID. Une contrainte d’unicité globale sur le texte empêcherait des homonymes légitimes.

Sur un serveur partagé, sérialiser si nécessaire les **allocations automatiques** de la même série dans la transaction avant de lire le maximum. Au retour d’une mission avec conflit de nom automatique, préserver la fiche existante et le nom du téléphone, signaler le conflit et demander une correction explicite avant reprise. Ne pas fusionner des UUID selon le nom. Pour les données reprises, réserver d’abord toutes les désignations explicites puis attribuer les manquantes dans l’ordre stable des UUID par famille.

## Autres écarts avec 915

- Reprendre les [retraits physiques et la conservation des valeurs](GEMAPI-MODELE-916-COUCHDB.md). Conserver les ID, FK de catégorisation, codes fonctionnels, états actifs et traces. Écarter les alias redondants du schéma courant.
- Porter deux dates facultatives de suivi sur les seize familles patrimoniales. Imposer fin ≥ début si les deux sont connues. Tracer aussi tronçons, contour et bassin. Les attributs inconnus de provenance restent inconnus. Le choix du mécanisme d’identité authentifiée côté serveur reste propre à PostgreSQL.
- Garder sur chaque observation le texte `commentaire` et la FK `suite_apporter_id`. L’urgence demeure une propriété de l’observation. Conserver les validations.
- Retirer le rang des photos. Trier sur la date de prise de vue, à défaut la date de l’observation ou la fin de prestation, en ordre décroissant puis UUID croissant. Le repli ne renseigne jamais une date manquante. Conserver UUID, chemin, fichier et métadonnées.
- Conserver les deux pivots, leurs UUID et contributions, les règles de capture et les mesures historiques. Ne pas recalculer une emprise lors de cette migration.

Les vues de numérotation, le contexte protégé SQLite, les champs de présentation et marqueurs de mission hors connexion sont des moyens locaux. Leur reproduction physique dans PostgreSQL n’est pas demandée. Qualifier séparément les droits, imports, conflits de création et transactions concurrentes côté serveur.
