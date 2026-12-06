# Dictionnaire physique 08B

SpatiaLite, tables STRICT. Le catalogue documentaire est installé en mémoire. Les colonnes calculées indiquent leur expression. Les FK et leur échéance figurent aussi dans la [matrice](relations.md). Chaque géométrie enregistrée est XY, EPSG:2154. La colonne « Origine » donne le trajet principal, dont les exceptions figurent dans la [correspondance inverse](correspondances.md). Les règles portant sur plusieurs lignes ou plusieurs tables sont précisées dans le [rapport](../SCHEMA-PHYSIQUE-08.md).

Contraintes déclaratives des tables applicatives (unicités hors PK, NOT NULL explicitement déclarés, hors protections et métadonnées spatiales).

| Famille | Nombre |
|---|---:|
| PK | 48 |
| UNIQUE hors PK | 22 |
| CHECK | 248 |
| NOT NULL explicites | 133 |
| FK | 112 |

Dans les déclarations, `UUID(x)` représente exactement le contrôle suivant.

```sql
CHECK(length(x)=36 AND x=lower(x) AND length(replace(x,'-',''))=32 AND replace(x,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(x,9,1)||substr(x,14,1)||substr(x,19,1)||substr(x,24,1)='----')
```

## _ecriture

Contexte d’auteur et d’horloge de la transaction QGIS.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | INTEGER | non | `PRIMARY KEY CHECK(id=1)` | — | _ecriture.id |
| `auteur` | TEXT | non | `NOT NULL CHECK(trim(auteur)<>'')` | — | _ecriture.auteur |
| `instant` | TEXT | non | `NOT NULL CHECK(length(instant)=32 AND substr(instant,20,1)='.' AND substr(instant,21,6) NOT GLOB '*[^0-9]*' AND substr(instant,27)='+00:00' AND strftime('%Y-%m-%dT%H:%M:%S',substr(instant,1,19),'+0 seconds') IS substr(instant,1,19))` | — | _ecriture.instant |
| `fermeture` | INTEGER | oui | `GENERATED ALWAYS AS (2) STORED REFERENCES _ecriture(id) DEFERRABLE INITIALLY DEFERRED` | — | _ecriture.fermeture |

## _qgis_types

Table vide qui fournit les types des vues spatiales QGIS.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `points` | BLOB | oui | — | MULTIPOINT | _qgis_types.points |
| `lignes` | BLOB | oui | — | MULTILINESTRING | _qgis_types.lignes |
| `polygones` | BLOB | oui | — | MULTIPOLYGON | _qgis_types.polygones |

- `CHECK (0)`

## ah

Aménagement hydraulique.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | ah.id |
| `nom` | TEXT | non | `NOT NULL` | — | ah.nom |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | ah.cree_le |
| `modifie_par` | TEXT | oui | — | — | ah.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | ah.date_modification |

## ah_ouvrage

Ouvrage constitutif de l’AH.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | ah_ouvrage.id |
| `ah_id` | TEXT | non | `NOT NULL REFERENCES ah(id) ON DELETE RESTRICT UUID(ah_id)` | — | ah_ouvrage.ah_id |
| `nom` | TEXT | oui | — | — | ah_ouvrage.nom |
| `geom` | BLOB | non | `NOT NULL` | LINESTRING | ah_ouvrage.geom |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | ah_ouvrage.cree_le |
| `modifie_par` | TEXT | oui | — | — | ah_ouvrage.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | ah_ouvrage.date_modification |

- `CONSTRAINT ah_ouvrage_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY')`

## ah_sections

Section de cours d’eau validée pour un AH.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | ah_sections.id |
| `ah_id` | TEXT | non | `NOT NULL REFERENCES ah(id) ON DELETE RESTRICT UUID(ah_id)` | — | ah_sections.ah_id |
| `cours_eau_id` | TEXT | non | `NOT NULL REFERENCES cours_eau(id) ON DELETE RESTRICT UUID(cours_eau_id)` | — | ah_sections.cours_eau_id |
| `debut_fraction` | REAL | non | `NOT NULL` | — | ah_sections.debut_fraction |
| `fin_fraction` | REAL | non | `NOT NULL` | — | ah_sections.fin_fraction |
| `geom_reference` | BLOB | non | `NOT NULL` | LINESTRING | ah_sections.geom_reference |
| `geom_cours_eau_signature` | TEXT | non | `NOT NULL` | — | ah_sections.geom_cours_eau_signature |
| `revision_validation` | INTEGER | non | `NOT NULL DEFAULT 1 CHECK (revision_validation > 0) CHECK(revision_validation BETWEEN -2147483648 AND 2147483647)` | — | ah_sections.revision_validation |
| `valide_par` | TEXT | non | `NOT NULL` | — | ah_sections.valide_par |
| `date_validation` | TEXT | non | `NOT NULL CHECK(date_validation IS NULL OR (julianday(date_validation) IS NOT NULL AND (substr(date_validation,-1)='Z' OR substr(date_validation,-6,1) IN ('+','-'))))` | — | ah_sections.date_validation |
| `commentaire` | TEXT | oui | — | — | ah_sections.commentaire |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | ah_sections.cree_le |
| `modifie_par` | TEXT | oui | — | — | ah_sections.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | ah_sections.date_modification |

- `CONSTRAINT ah_sections_intervalle CHECK ( debut_fraction >= 0 AND debut_fraction < fin_fraction AND fin_fraction <= 1)`

- `CONSTRAINT ah_sections_intervalle_unique UNIQUE (ah_id,cours_eau_id,debut_fraction,fin_fraction)`

- `CONSTRAINT ah_sections_geom_contract CHECK ( NOT ST_IsEmpty(geom_reference) AND ST_IsValid(geom_reference) AND CoordDimension(geom_reference)='XY' AND ST_Length(geom_reference)>0)`

## ah_stockage

Zone de stockage d’un AH.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | ah_stockage.id |
| `ah_id` | TEXT | non | `NOT NULL REFERENCES ah(id) ON DELETE RESTRICT UUID(ah_id)` | — | ah_stockage.ah_id |
| `nom` | TEXT | non | `NOT NULL` | — | ah_stockage.nom |
| `categorie` | TEXT | oui | — | — | ah_stockage.categorie |
| `surface_ha` | TEXT | oui | `CHECK(surface_ha IS NULL OR (CASE WHEN json_valid(surface_ha) THEN json_type(surface_ha) IN ('integer','real') ELSE surface_ha IN ('NaN','Infinity','-Infinity') END))` | — | ah_stockage.surface_ha |
| `geom` | BLOB | non | `NOT NULL` | POLYGON | ah_stockage.geom |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | ah_stockage.cree_le |
| `modifie_par` | TEXT | oui | — | — | ah_stockage.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | ah_stockage.date_modification |

- `CONSTRAINT ah_stockage_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY')`

## bassin_hydrographique

Emprise du bassin hydrographique territorial.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | INTEGER | non | `PRIMARY KEY CHECK(id=1)` | — | bassin_hydrographique.id |
| `geom` | BLOB | non | `NOT NULL CHECK(ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0)` | MULTIPOLYGON | bassin_hydrographique.geom |

## categories_desordre

Catégories de désordre.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | categories_desordre.id |
| `libelle` | TEXT | oui | — | — | categories_desordre.libelle |
| `abrege` | TEXT | oui | — | — | categories_desordre.abrege |
| `designation` | TEXT | oui | — | — | categories_desordre.designation |

## cheminements

Accès et cheminements.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | cheminements.id |
| `designation` | TEXT | non | `NOT NULL` | — | cheminements.designation |
| `type_cheminement_id` | TEXT | non | `NOT NULL REFERENCES types_cheminement(id) ON DELETE RESTRICT` | — | cheminements.type_cheminement_id |
| `commentaire` | TEXT | oui | — | — | cheminements.commentaire |
| `date_debut` | TEXT | oui | `CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))` | — | cheminements.date_debut |
| `date_fin` | TEXT | oui | `CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))` | — | cheminements.date_fin |
| `geometry` | BLOB | non | `NOT NULL` | GEOMETRY | cheminements.geometry |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT UUID(ah_ouvrage_id)` | — | cheminements.ah_ouvrage_id |
| `site_terrestre_id` | TEXT | oui | `REFERENCES sites_terrestres(id) ON DELETE RESTRICT UUID(site_terrestre_id)` | — | cheminements.site_terrestre_id |
| `ah_stockage_id` | TEXT | oui | `REFERENCES ah_stockage(id) ON DELETE RESTRICT UUID(ah_stockage_id)` | — | cheminements.ah_stockage_id |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT UUID(ah_section_id)` | — | cheminements.ah_section_id |
| `valid` | INTEGER | non | `NOT NULL DEFAULT false CHECK(valid IN (0,1))` | — | cheminements.valid |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | cheminements.version |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | cheminements.cree_le |
| `modifie_par` | TEXT | oui | — | — | cheminements.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | cheminements.date_modification |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT` | — | Ajout cible |

- `CHECK (date_fin >= date_debut)`

- `CONSTRAINT cheminements_geom_contract CHECK (NOT ST_IsEmpty(geometry) AND ST_IsValid(geometry) AND GeometryType(geometry) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON'))`

- `CHECK (trim(designation, char(9,10,11,12,13,32)) <> '')`

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1)`

## communes

Limites communales.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | communes.id |
| `insee` | TEXT | non | `NOT NULL UNIQUE` | — | communes.insee |
| `nom` | TEXT | non | `NOT NULL` | — | communes.nom |
| `geom` | BLOB | non | `NOT NULL` | MULTIPOLYGON | communes.geom |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | communes.cree_le |
| `modifie_par` | TEXT | oui | — | — | communes.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | communes.date_modification |

- `CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND CoordDimension(geom)='XY')`

## contour_administratif

Contour du territoire.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | INTEGER | non | `PRIMARY KEY CHECK(id=1)` | — | contour_administratif.id |
| `geom` | BLOB | non | `NOT NULL CHECK(ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0)` | MULTIPOLYGON | contour_administratif.geom |

## cotes

Côté de l’ouvrage.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | cotes.id |
| `designation` | TEXT | oui | — | — | cotes.designation |
| `abrege` | TEXT | oui | — | — | cotes.abrege |
| `libelle` | TEXT | oui | — | — | cotes.libelle |

## cours_eau

Cours d’eau et sa référence orientée.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | cours_eau.id |
| `nom` | TEXT | non | `NOT NULL CONSTRAINT cours_eau_nom_non_vide CHECK (trim(nom, char(9,10,11,12,13,32)) <> '')` | — | cours_eau.nom |
| `type_ecoulement` | TEXT | oui | — | — | cours_eau.type_ecoulement |
| `direction` | INTEGER | oui | `CHECK(direction IN (0,1))` | — | cours_eau.direction |
| `section` | INTEGER | oui | `GENERATED ALWAYS AS (ST_NumGeometries(geom)) STORED CHECK(section BETWEEN -2147483648 AND 2147483647)` | — | cours_eau.section |
| `valide` | INTEGER | non | `GENERATED ALWAYS AS (direction IS TRUE AND ST_NumGeometries(geom)=1) STORED NOT NULL CHECK(valide IN (0,1))` | — | cours_eau.valide |
| `source` | TEXT | non | `NOT NULL` | — | cours_eau.source |
| `geom` | BLOB | non | `NOT NULL` | MULTILINESTRING | cours_eau.geom |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | cours_eau.cree_le |
| `modifie_par` | TEXT | oui | — | — | cours_eau.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | cours_eau.date_modification |

- `CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND CoordDimension(geom)='XY')`

## desordres

Désordre attaché à un objet précis.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `equipement_mesure_id` | TEXT | oui | `REFERENCES equipements_mesure(id) ON DELETE RESTRICT UUID(equipement_mesure_id)` | — | desordres.equipement_mesure_id |
| `ouvrage_hydraulique_id` | TEXT | oui | `REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT UUID(ouvrage_hydraulique_id)` | — | desordres.ouvrage_hydraulique_id |
| `ouvrage_particulier_id` | TEXT | oui | `REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT UUID(ouvrage_particulier_id)` | — | desordres.ouvrage_particulier_id, desordres.mobilier_id |
| `partie_physique_id` | TEXT | oui | `REFERENCES parties_physiques(id) ON DELETE RESTRICT UUID(partie_physique_id)` | — | desordres.troncon_id |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT UUID(digue_id)` | — | desordres.digue_id |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT UUID(ah_ouvrage_id)` | — | desordres.ah_ouvrage_id |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT UUID(ah_section_id)` | — | desordres.ah_section_id |
| `ah_stockage_id` | TEXT | oui | `REFERENCES ah_stockage(id) ON DELETE RESTRICT UUID(ah_stockage_id)` | — | desordres.ah_stockage_id |
| `site_terrestre_id` | TEXT | oui | `REFERENCES sites_terrestres(id) ON DELETE RESTRICT UUID(site_terrestre_id)` | — | desordres.site_terrestre_id |
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | desordres.id |
| `type_desordre_id` | TEXT | oui | `REFERENCES types_desordre(id) ON DELETE RESTRICT` | — | desordres.type_desordre_id |
| `categorie_desordre_id` | TEXT | oui | `REFERENCES categories_desordre(id) ON DELETE RESTRICT` | — | desordres.categorie_desordre_id |
| `designation` | TEXT | oui | — | — | desordres.designation |
| `commentaire` | TEXT | oui | — | — | desordres.commentaire |
| `lieu_dit` | TEXT | oui | — | — | desordres.lieu_dit |
| `cote_id` | TEXT | oui | `REFERENCES cotes(id) ON DELETE RESTRICT` | — | desordres.cote_id |
| `position_id` | TEXT | oui | `REFERENCES positions(id) ON DELETE RESTRICT` | — | desordres.position_id |
| `source_id` | TEXT | oui | `REFERENCES sources_information(id) ON DELETE RESTRICT` | — | desordres.source_id |
| `date_debut` | TEXT | oui | `CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))` | — | desordres.date_debut |
| `date_fin` | TEXT | oui | `CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))` | — | desordres.date_fin |
| `geometry` | BLOB | oui | — | GEOMETRY | desordres.geometry |
| `valid` | INTEGER | oui | `CHECK(valid IN (0,1))` | — | desordres.valid |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | desordres.version |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | desordres.cree_le |
| `cheminement_id` | TEXT | oui | `REFERENCES cheminements(id) ON DELETE RESTRICT UUID(cheminement_id)` | — | desordres.cheminement_id |
| `vegetation_id` | TEXT | oui | `REFERENCES vegetation(id) ON DELETE RESTRICT UUID(vegetation_id)` | — | desordres.vegetation_id |
| `modifie_par` | TEXT | oui | — | — | desordres.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | desordres.date_modification |
| `structure_id` | TEXT | oui | `REFERENCES structures_constitutives(id) ON DELETE RESTRICT` | — | Ajout cible |

- `CHECK (date_fin >= date_debut)`

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1)`

## digues

Digue identifiée dans un SE. Tracé propre facultatif.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | digues.id |
| `systeme_endiguement_id` | TEXT | non | `NOT NULL REFERENCES systemes(id) ON DELETE RESTRICT UUID(systeme_endiguement_id)` | — | digues.systeme_endiguement_id |
| `nom` | TEXT | non | `NOT NULL CHECK (trim(nom) <> '')` | — | digues.nom |
| `identifiant_externe` | TEXT | oui | — | — | digues.identifiant_externe |
| `commentaire` | TEXT | oui | — | — | digues.commentaire |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | digues.cree_le |
| `modifie_par` | TEXT | oui | — | — | digues.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | digues.date_modification |
| `geom` | BLOB | oui | `CHECK (geom IS NULL OR (ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0 AND ST_Length(geom)>0))` | LINESTRING | Ajout cible |
| `source_trace` | TEXT | oui | — | — | Ajout cible |

## digues_reperes

Référence hydrographique validée d’une digue.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | digues_reperes.id |
| `digue_id` | TEXT | non | `NOT NULL REFERENCES digues(id) ON DELETE RESTRICT UUID(digue_id)` | — | digues_reperes.digue_id |
| `riviere_id` | TEXT | non | `NOT NULL REFERENCES cours_eau(id) ON DELETE RESTRICT UUID(riviere_id)` | — | digues_reperes.riviere_id |
| `rive` | TEXT | non | `NOT NULL CHECK (rive IN ('G', 'D'))` | — | digues_reperes.rive |
| `debut_fraction` | REAL | non | `NOT NULL CHECK (debut_fraction BETWEEN 0 AND 1)` | — | digues_reperes.debut_fraction |
| `fin_fraction` | REAL | non | `NOT NULL CHECK (fin_fraction BETWEEN 0 AND 1)` | — | digues_reperes.fin_fraction |
| `geom_reference` | BLOB | non | `NOT NULL` | LINESTRING | digues_reperes.geom_reference |
| `geom_riviere_signature` | TEXT | non | `NOT NULL` | — | digues_reperes.geom_riviere_signature |
| `revision_validation` | INTEGER | non | `NOT NULL DEFAULT 1 CHECK (revision_validation > 0) CHECK(revision_validation BETWEEN -2147483648 AND 2147483647)` | — | digues_reperes.revision_validation |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | digues_reperes.cree_le |
| `modifie_par` | TEXT | oui | — | — | digues_reperes.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | digues_reperes.date_modification |

- `CONSTRAINT digues_reperes_digue_unique UNIQUE (digue_id)`

- `CONSTRAINT digues_reperes_ordre CHECK (debut_fraction < fin_fraction)`

- `CONSTRAINT digues_reperes_geom_valide CHECK ( ST_IsValid(geom_reference) AND NOT ST_IsEmpty(geom_reference) AND ST_Length(geom_reference) > 0 )`

## equipements_mesure

Instrument de mesure.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | equipements_mesure.id |
| `type_id` | TEXT | non | `NOT NULL REFERENCES types_equipement_mesure(id) ON DELETE RESTRICT` | — | equipements_mesure.type_id |
| `designation` | TEXT | oui | — | — | equipements_mesure.designation |
| `commentaire` | TEXT | oui | — | — | equipements_mesure.commentaire |
| `date_debut` | TEXT | oui | `CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))` | — | equipements_mesure.date_debut |
| `date_fin` | TEXT | oui | `CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))` | — | equipements_mesure.date_fin |
| `cote_id` | TEXT | oui | `REFERENCES cotes(id) ON DELETE RESTRICT` | — | equipements_mesure.cote_id |
| `position_id` | TEXT | oui | `REFERENCES positions(id) ON DELETE RESTRICT` | — | equipements_mesure.position_id |
| `source_id` | TEXT | oui | `REFERENCES sources_information(id) ON DELETE RESTRICT` | — | equipements_mesure.source_id |
| `dimension_horizontale` | REAL | oui | — | — | equipements_mesure.dimension_horizontale |
| `dimension_verticale` | REAL | oui | — | — | equipements_mesure.dimension_verticale |
| `geometry` | BLOB | oui | — | GEOMETRY | equipements_mesure.geometry |
| `valid` | INTEGER | oui | `CHECK(valid IN (0,1))` | — | equipements_mesure.valid |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | equipements_mesure.version |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | equipements_mesure.cree_le |
| `modifie_par` | TEXT | oui | — | — | equipements_mesure.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | equipements_mesure.date_modification |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ah_stockage_id` | TEXT | oui | `REFERENCES ah_stockage(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT` | — | Ajout cible |

- `CHECK (date_fin >= date_debut)`

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) <= 1)`

## familles_vegetation

Familles végétales.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | familles_vegetation.id |
| `code` | TEXT | non | `NOT NULL UNIQUE` | — | familles_vegetation.code |
| `libelle` | TEXT | non | `NOT NULL` | — | familles_vegetation.libelle |
| `designation` | TEXT | oui | — | — | familles_vegetation.designation |

## fonctions_structure

Fonctions des éléments constructifs.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | fonctions_structure.id |
| `code` | TEXT | oui | `UNIQUE` | — | fonctions_structure.code |
| `libelle` | TEXT | non | `NOT NULL` | — | fonctions_structure.libelle |
| `designation` | TEXT | oui | — | — | fonctions_structure.designation |

## materiaux_structure

Matériaux principaux.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | materiaux_structure.id |
| `code` | TEXT | oui | `UNIQUE` | — | materiaux_structure.code |
| `libelle` | TEXT | non | `NOT NULL` | — | materiaux_structure.libelle |
| `designation` | TEXT | oui | — | — | materiaux_structure.designation |

## observations

Observation directe ou constat successif d’un désordre.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | observations.id |
| `desordre_id` | TEXT | oui | `REFERENCES desordres(id) ON DELETE RESTRICT UUID(desordre_id)` | — | observations.desordre_id |
| `partie_physique_id` | TEXT | oui | `REFERENCES parties_physiques(id) ON DELETE RESTRICT UUID(partie_physique_id)` | — | observations.troncon_id |
| `ouvrage_hydraulique_id` | TEXT | oui | `REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT UUID(ouvrage_hydraulique_id)` | — | observations.ouvrage_hydraulique_id |
| `equipement_mesure_id` | TEXT | oui | `REFERENCES equipements_mesure(id) ON DELETE RESTRICT UUID(equipement_mesure_id)` | — | observations.equipement_mesure_id |
| `cheminement_id` | TEXT | oui | `REFERENCES cheminements(id) ON DELETE RESTRICT UUID(cheminement_id)` | — | observations.cheminement_id |
| `vegetation_id` | TEXT | oui | `REFERENCES vegetation(id) ON DELETE RESTRICT UUID(vegetation_id)` | — | observations.vegetation_id |
| `ouvrage_particulier_id` | TEXT | oui | `REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT UUID(ouvrage_particulier_id)` | — | observations.ouvrage_particulier_id, observations.mobilier_id |
| `urgence_id` | TEXT | oui | `REFERENCES urgences(id) ON DELETE RESTRICT` | — | observations.urgence_id |
| `designation` | TEXT | oui | — | — | observations.designation |
| `date_observation` | TEXT | non | `NOT NULL CHECK(date_observation IS NULL OR (length(date_observation)=10 AND date(date_observation,'+0 days') IS date_observation))` | — | observations.date_observation |
| `evolution` | TEXT | oui | — | — | observations.evolution |
| `suite` | TEXT | oui | — | — | observations.suite |
| `suite_apporter_id` | TEXT | oui | `REFERENCES suites_apporter(id) ON DELETE RESTRICT` | — | observations.suite_apporter_id |
| `nombre_desordres` | INTEGER | oui | `CHECK(nombre_desordres BETWEEN -2147483648 AND 2147483647)` | — | observations.nombre_desordres |
| `valid` | INTEGER | non | `NOT NULL DEFAULT false CHECK(valid IN (0,1))` | — | observations.valid |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | observations.version |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | observations.cree_le |
| `modifie_par` | TEXT | oui | — | — | observations.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | observations.date_modification |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT UUID(ah_ouvrage_id)` | — | observations.ah_ouvrage_id |
| `ah_stockage_id` | TEXT | oui | `REFERENCES ah_stockage(id) ON DELETE RESTRICT UUID(ah_stockage_id)` | — | observations.ah_stockage_id |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT UUID(ah_section_id)` | — | observations.ah_section_id |
| `site_terrestre_id` | TEXT | oui | `REFERENCES sites_terrestres(id) ON DELETE RESTRICT UUID(site_terrestre_id)` | — | observations.site_terrestre_id |
| `observateur` | TEXT | oui | — | — | observations.observateur |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT` | — | Ajout cible |
| `structure_id` | TEXT | oui | `REFERENCES structures_constitutives(id) ON DELETE RESTRICT` | — | Ajout cible |

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (desordre_id IS NOT NULL)) = 1)`

## ouvrages_hydrauliques

Ouvrage hydraulique et ses dimensions.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | ouvrages_hydrauliques.id |
| `type_id` | TEXT | oui | `REFERENCES types_ouvrage_hydraulique(id) ON DELETE RESTRICT` | — | ouvrages_hydrauliques.type_id |
| `designation` | TEXT | oui | — | — | ouvrages_hydrauliques.designation |
| `commentaire` | TEXT | oui | — | — | ouvrages_hydrauliques.commentaire |
| `date_debut` | TEXT | oui | `CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))` | — | ouvrages_hydrauliques.date_debut |
| `date_fin` | TEXT | oui | `CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))` | — | ouvrages_hydrauliques.date_fin |
| `geometry` | BLOB | oui | — | GEOMETRY | ouvrages_hydrauliques.geometry |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT UUID(ah_ouvrage_id)` | — | ouvrages_hydrauliques.ah_ouvrage_id |
| `ah_stockage_id` | TEXT | oui | `REFERENCES ah_stockage(id) ON DELETE RESTRICT UUID(ah_stockage_id)` | — | ouvrages_hydrauliques.ah_stockage_id |
| `valid` | INTEGER | oui | `CHECK(valid IN (0,1))` | — | ouvrages_hydrauliques.valid |
| `longueur` | REAL | oui | — | — | ouvrages_hydrauliques.longueur |
| `largeur_max` | REAL | oui | — | — | ouvrages_hydrauliques.largeur_max |
| `hauteur` | REAL | oui | — | — | ouvrages_hydrauliques.hauteur |
| `annee_construction` | INTEGER | oui | `CHECK(annee_construction BETWEEN -2147483648 AND 2147483647)` | — | ouvrages_hydrauliques.annee_construction |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | ouvrages_hydrauliques.cree_le |
| `modifie_par` | TEXT | oui | — | — | ouvrages_hydrauliques.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | ouvrages_hydrauliques.date_modification |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT` | — | Ajout cible |

- `CHECK (date_fin >= date_debut)`

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1)`

## ouvrages_particuliers

Famille réunissant ouvrages particuliers et ancien mobilier.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | ouvrages_particuliers.id, mobilier.id |
| `designation` | TEXT | oui | — | — | ouvrages_particuliers.designation, mobilier.designation |
| `commentaire` | TEXT | oui | — | — | ouvrages_particuliers.commentaire, mobilier.commentaire |
| `date_debut` | TEXT | oui | `CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))` | — | ouvrages_particuliers.date_debut, mobilier.date_debut |
| `date_fin` | TEXT | oui | `CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))` | — | ouvrages_particuliers.date_fin, mobilier.date_fin |
| `geometry` | BLOB | oui | — | GEOMETRY | ouvrages_particuliers.geometry, mobilier.geometry |
| `valid` | INTEGER | non | `NOT NULL DEFAULT false CHECK(valid IN (0,1))` | — | ouvrages_particuliers.valid, mobilier.valid |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | ouvrages_particuliers.version, mobilier.version |
| `type_id` | TEXT | oui | `REFERENCES types_ouvrage_particulier(id) ON DELETE RESTRICT` | — | ouvrages_particuliers.type_id, mobilier.type_id |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | ouvrages_particuliers.cree_le, mobilier.cree_le |
| `modifie_par` | TEXT | oui | — | — | ouvrages_particuliers.modifie_par, mobilier.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | ouvrages_particuliers.date_modification, mobilier.date_modification |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT` | — | mobilier.ah_ouvrage_id |
| `ah_stockage_id` | TEXT | oui | `REFERENCES ah_stockage(id) ON DELETE RESTRICT` | — | mobilier.ah_stockage_id |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT` | — | mobilier.ah_section_id |
| `site_terrestre_id` | TEXT | oui | `REFERENCES sites_terrestres(id) ON DELETE RESTRICT` | — | mobilier.site_terrestre_id |

- `CHECK (date_fin >= date_debut)`

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) <= 1)`

## parties_physiques

Partie identifiable d’une digue, d’un ouvrage AH ou d’une section AH.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | troncons.id |
| `type_partie_id` | TEXT | non | `NOT NULL REFERENCES types_partie_physique(id) ON DELETE RESTRICT` | — | troncons.type_troncon_id |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT UUID(digue_id)` | — | troncons.digue_id |
| `date_debut` | TEXT | oui | `CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))` | — | troncons.date_debut |
| `date_fin` | TEXT | oui | `CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))` | — | troncons.date_fin |
| `commentaire` | TEXT | oui | — | — | troncons.commentaire |
| `designation` | TEXT | oui | — | — | troncons.designation |
| `type_rive_id` | TEXT | oui | `REFERENCES rives(id) ON DELETE RESTRICT` | — | troncons.type_rive_id |
| `typologie_troncon_id` | TEXT | oui | `REFERENCES typologies_troncon(id) ON DELETE RESTRICT` | — | troncons.typologie_troncon_id |
| `geometry` | BLOB | oui | — | GEOMETRY | troncons.geometry |
| `geometry_reperage` | BLOB | oui | — | LINESTRING | troncons.geometry_reperage |
| `valid` | INTEGER | non | `NOT NULL DEFAULT false CHECK(valid IN (0,1))` | — | troncons.valid |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | troncons.version |
| `source_id` | TEXT | oui | `REFERENCES sources_information(id) ON DELETE RESTRICT` | — | troncons.source_id |
| `cote_id` | TEXT | oui | `REFERENCES cotes(id) ON DELETE RESTRICT` | — | troncons.cote_id |
| `position_id` | TEXT | oui | `REFERENCES positions(id) ON DELETE RESTRICT` | — | troncons.position_id |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | troncons.cree_le |
| `modifie_par` | TEXT | oui | — | — | troncons.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | troncons.date_modification |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT` | — | Ajout cible |

- `CHECK (date_fin >= date_debut)`

- `CONSTRAINT ck_troncons_geometry_b4 CHECK ( NOT valid OR type_partie_id NOT IN ('RISBERME','FRANC_BORD') OR (geometry IS NOT NULL AND GeometryType(geometry) IN ('LINESTRING','POLYGON') AND ST_IsValid(geometry) AND NOT ST_IsEmpty(geometry)))`

- `CONSTRAINT ck_troncons_axe_reperage CHECK (geometry_reperage IS NULL OR (ST_IsValid(geometry_reperage) AND NOT ST_IsEmpty(geometry_reperage) AND ST_Length(geometry_reperage)>0))`

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1)`

- `CHECK (type_partie_id <> 'CRETE' OR (cote_id IS NULL AND position_id IS NULL))`

## photos

Pièce photographique d’une observation.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | photos.id |
| `observation_id` | TEXT | non | `NOT NULL REFERENCES observations(id) ON DELETE RESTRICT UUID(observation_id)` | — | photos.observation_id |
| `date_photo` | TEXT | oui | `CHECK(date_photo IS NULL OR (length(date_photo)=10 AND date(date_photo,'+0 days') IS date_photo))` | — | photos.date_photo |
| `designation` | TEXT | oui | — | — | photos.designation |
| `commentaire` | TEXT | oui | — | — | photos.commentaire |
| `valid` | INTEGER | non | `NOT NULL DEFAULT false CHECK(valid IN (0,1))` | — | photos.valid |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | photos.version |
| `storage_key` | TEXT | oui | `UNIQUE` | — | photos.storage_key |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | photos.cree_le |
| `modifie_par` | TEXT | oui | — | — | photos.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | photos.date_modification |
| `photographe` | TEXT | oui | — | — | photos.photographe |

## positions

Position sur l’ouvrage.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | positions.id |
| `designation` | TEXT | oui | — | — | positions.designation |
| `abrege` | TEXT | oui | — | — | positions.abrege |
| `libelle` | TEXT | oui | — | — | positions.libelle |

## prestataires

Annuaire des prestataires.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | prestataires.id |
| `nom` | TEXT | non | `NOT NULL` | — | prestataires.nom |
| `actif` | INTEGER | non | `NOT NULL DEFAULT true CHECK(actif IN (0,1))` | — | prestataires.actif |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | prestataires.cree_le |
| `modifie_par` | TEXT | oui | — | — | prestataires.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | prestataires.date_modification |

## prestations

Intervention, acteurs, emprise et mesures à l’enregistrement.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `cours_eau_id` | TEXT | oui | `REFERENCES cours_eau(id) ON DELETE RESTRICT UUID(cours_eau_id)` | — | prestations.cours_eau_id |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT UUID(digue_id)` | — | prestations.digue_id |
| `ah_stockage_id` | TEXT | oui | `REFERENCES ah_stockage(id) ON DELETE RESTRICT UUID(ah_stockage_id)` | — | prestations.ah_stockage_id |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT UUID(ah_ouvrage_id)` | — | prestations.ah_ouvrage_id |
| `site_terrestre_id` | TEXT | oui | `REFERENCES sites_terrestres(id) ON DELETE RESTRICT UUID(site_terrestre_id)` | — | prestations.site_terrestre_id |
| `partie_physique_id` | TEXT | oui | `REFERENCES parties_physiques(id) ON DELETE RESTRICT UUID(partie_physique_id)` | — | prestations.troncon_id |
| `cheminement_id` | TEXT | oui | `REFERENCES cheminements(id) ON DELETE RESTRICT UUID(cheminement_id)` | — | prestations.cheminement_id |
| `vegetation_id` | TEXT | oui | `REFERENCES vegetation(id) ON DELETE RESTRICT UUID(vegetation_id)` | — | prestations.vegetation_id |
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | prestations.id |
| `intitule` | TEXT | oui | — | — | prestations.intitule |
| `type_prestation_id` | TEXT | non | `NOT NULL REFERENCES types_prestations(id) ON DELETE RESTRICT UUID(type_prestation_id)` | — | prestations.type_prestation_id |
| `prestataire_id` | TEXT | non | `NOT NULL REFERENCES prestataires(id) ON DELETE RESTRICT UUID(prestataire_id)` | — | prestations.prestataire_id |
| `statut_id` | TEXT | non | `NOT NULL REFERENCES statuts_prestations(id) ON DELETE RESTRICT UUID(statut_id)` | — | prestations.statut_id |
| `date_debut` | TEXT | non | `NOT NULL CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))` | — | prestations.date_debut |
| `date_fin` | TEXT | non | `NOT NULL CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))` | — | prestations.date_fin |
| `quantite` | TEXT | oui | `CHECK(quantite IS NULL OR (CASE WHEN json_valid(quantite) THEN json_type(quantite) IN ('integer','real') ELSE quantite IN ('NaN','Infinity','-Infinity') END))` | — | prestations.quantite |
| `unite` | TEXT | oui | — | — | prestations.unite |
| `description` | TEXT | oui | — | — | prestations.description |
| `position` | TEXT | non | `NOT NULL DEFAULT 'Indéfini' CONSTRAINT prestations_position_values CHECK (position IN ('Berge','Talus côté rivière / stockage','Crête','Talus côté terre','Indéfini'))` | — | prestations.position |
| `rive` | TEXT | non | `NOT NULL DEFAULT 'Indéfinie' CONSTRAINT prestations_rive_values CHECK (rive IN ('Gauche','Droite','Les deux','Indéfinie'))` | — | prestations.rive |
| `photo_1` | TEXT | oui | — | — | prestations.photo_1 |
| `photo_1_commentaire` | TEXT | oui | — | — | prestations.photo_1_commentaire |
| `photo_2` | TEXT | oui | — | — | prestations.photo_2 |
| `photo_2_commentaire` | TEXT | oui | — | — | prestations.photo_2_commentaire |
| `geom` | BLOB | non | `NOT NULL` | GEOMETRY | prestations.geom |
| `technicien_id` | TEXT | non | `NOT NULL REFERENCES techniciens(id) ON DELETE RESTRICT UUID(technicien_id)` | — | prestations.technicien_id |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | prestations.cree_le |
| `modifie_par` | TEXT | oui | — | — | prestations.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | prestations.date_modification |
| `controle_rattachement` | TEXT | oui | `GENERATED ALWAYS AS (CASE WHEN (digue_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_stockage_id IS NOT NULL OR ah_section_id IS NOT NULL OR partie_physique_id IS NOT NULL OR structure_id IS NOT NULL OR ouvrage_particulier_id IS NOT NULL OR ouvrage_hydraulique_id IS NOT NULL OR equipement_mesure_id IS NOT NULL OR cheminement_id IS NOT NULL OR vegetation_id IS NOT NULL OR site_terrestre_id IS NOT NULL OR cours_eau_id IS NOT NULL) AND (position='Indéfini' AND rive='Indéfinie' OR cours_eau_id IS NOT NULL OR digue_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_section_id IS NOT NULL) THEN id ELSE '' END) VIRTUAL REFERENCES prestations(id) DEFERRABLE INITIALLY DEFERRED` | — | prestations.controle_rattachement |
| `nombre_points` | INTEGER | oui | `CHECK(nombre_points BETWEEN -2147483648 AND 2147483647)` | — | prestations.nombre_points |
| `longueur_m` | REAL | oui | — | — | prestations.longueur_m |
| `surface_m2` | REAL | oui | — | — | prestations.surface_m2 |
| `surface_ha` | REAL | oui | `GENERATED ALWAYS AS(surface_m2/10000.0) STORED` | — | prestations.surface_ha |
| `type_geometrie` | TEXT | oui | — | — | prestations.type_geometrie |
| `type_geometrie_postgis` | TEXT | oui | — | — | prestations.type_geometrie_postgis |
| `origine_mesures` | TEXT | non | `NOT NULL CHECK (origine_mesures IN ('Prestation','Patrimoine de rattachement'))` | — | prestations.origine_mesures |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT UUID(ah_section_id)` | — | prestations.ah_section_id |
| `structure_id` | TEXT | oui | `REFERENCES structures_constitutives(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ouvrage_particulier_id` | TEXT | oui | `REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT` | — | prestations.mobilier_id |
| `ouvrage_hydraulique_id` | TEXT | oui | `REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT` | — | Ajout cible |
| `equipement_mesure_id` | TEXT | oui | `REFERENCES equipements_mesure(id) ON DELETE RESTRICT` | — | Ajout cible |
| `capture_le` | TEXT | non | `NOT NULL CHECK (julianday(capture_le) IS NOT NULL)` | — | Ajout cible |

- `CHECK(date_fin >= date_debut)`

- `CONSTRAINT prestations_site_multi_geometry CHECK (site_terrestre_id IS NULL OR GeometryType(geom) IN ('MULTIPOINT','MULTILINESTRING','MULTIPOLYGON'))`

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (cours_eau_id IS NOT NULL)) <= 1)`

- `CONSTRAINT prestations_geom_contract CHECK((NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND ST_SRID(geom)=2154 AND CoordDimension(geom)='XY' AND GeometryType(geom) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON')))`

## prestations_categorie

Catégories de prestation.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | prestations_categorie.id |
| `libelle` | TEXT | non | `NOT NULL UNIQUE` | — | prestations_categorie.libelle |
| `ordre` | INTEGER | non | `NOT NULL CHECK(ordre BETWEEN -2147483648 AND 2147483647)` | — | prestations_categorie.ordre |

## rives

Rive.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | rives.id |
| `designation` | TEXT | oui | — | — | rives.designation |
| `abrege` | TEXT | oui | — | — | rives.abrege |
| `libelle` | TEXT | oui | — | — | rives.libelle |

## sites_terrestres

Site de gestion terrestre.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | sites_terrestres.id |
| `nom` | TEXT | non | `NOT NULL` | — | sites_terrestres.nom |
| `geom` | BLOB | non | `NOT NULL` | MULTIPOLYGON | sites_terrestres.geom |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | sites_terrestres.cree_le |
| `modifie_par` | TEXT | oui | — | — | sites_terrestres.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | sites_terrestres.date_modification |

- `CONSTRAINT sites_terrestres_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY' AND GeometryType(geom)='MULTIPOLYGON')`

## sources_information

Provenance des informations.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | sources_information.id |
| `designation` | TEXT | oui | — | — | sources_information.designation |
| `abrege` | TEXT | oui | — | — | sources_information.abrege |
| `libelle` | TEXT | oui | — | — | sources_information.libelle |

## statuts_prestations

États de prestation.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | statuts_prestations.id |
| `code` | TEXT | non | `NOT NULL UNIQUE CHECK (code IN ('PLANIFIE','EN_COURS','TERMINE','ANNULE'))` | — | statuts_prestations.code |
| `libelle` | TEXT | non | `NOT NULL UNIQUE` | — | statuts_prestations.libelle |
| `modifie_par` | TEXT | oui | — | — | statuts_prestations.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | statuts_prestations.date_modification |

## structures_constitutives

Unité constructive suivie pour elle-même sur son support.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | Ajout cible |
| `designation` | TEXT | oui | — | — | Ajout cible |
| `commentaire` | TEXT | oui | — | — | Ajout cible |
| `date_debut` | TEXT | oui | `CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))` | — | Ajout cible |
| `date_fin` | TEXT | oui | `CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))` | — | Ajout cible |
| `fonction_id` | TEXT | oui | `REFERENCES fonctions_structure(id) ON DELETE RESTRICT` | — | Ajout cible |
| `materiau_id` | TEXT | oui | `REFERENCES materiaux_structure(id) ON DELETE RESTRICT` | — | Ajout cible |
| `position_id` | TEXT | oui | `REFERENCES positions(id) ON DELETE RESTRICT` | — | Ajout cible |
| `cote_id` | TEXT | oui | `REFERENCES cotes(id) ON DELETE RESTRICT` | — | Ajout cible |
| `source_id` | TEXT | oui | `REFERENCES sources_information(id) ON DELETE RESTRICT` | — | Ajout cible |
| `valid` | INTEGER | non | `NOT NULL DEFAULT false CHECK(valid IN (0,1))` | — | Ajout cible |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | Ajout cible |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | Ajout cible |
| `modifie_par` | TEXT | oui | — | — | Ajout cible |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | Ajout cible |
| `type_structure_id` | TEXT | non | `NOT NULL REFERENCES types_structure(id) ON DELETE RESTRICT` | — | Ajout cible |
| `geometry` | BLOB | oui | `CHECK (geometry IS NULL OR (ST_IsValid(geometry)=1 AND ST_IsEmpty(geometry)=0))` | GEOMETRY | Ajout cible |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ah_stockage_id` | TEXT | oui | `REFERENCES ah_stockage(id) ON DELETE RESTRICT` | — | Ajout cible |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT` | — | Ajout cible |

- `CHECK (date_fin >= date_debut)`

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1)`

## suites_apporter

Suite à donner à une observation.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | suites_apporter.id |
| `designation` | TEXT | oui | — | — | suites_apporter.designation |
| `abrege` | TEXT | oui | — | — | suites_apporter.abrege |
| `libelle` | TEXT | oui | — | — | suites_apporter.libelle |

## systemes

Systèmes d’endiguement.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | systemes.id |
| `libelle` | TEXT | non | `NOT NULL` | — | systemes.libelle |
| `commentaire` | TEXT | oui | — | — | systemes.commentaire |
| `designation` | TEXT | oui | — | — | systemes.designation |
| `population_protegee` | INTEGER | oui | `CHECK(population_protegee BETWEEN -2147483648 AND 2147483647)` | — | systemes.population_protegee |
| `classement` | TEXT | oui | — | — | systemes.classement |
| `niveau_protection` | TEXT | oui | — | — | systemes.niveau_protection |
| `valid` | INTEGER | non | `NOT NULL DEFAULT false CHECK(valid IN (0,1))` | — | systemes.valid |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | systemes.version |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | systemes.cree_le |
| `modifie_par` | TEXT | oui | — | — | systemes.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | systemes.date_modification |

## techniciens

Annuaire des techniciens.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | techniciens.id |
| `nom` | TEXT | non | `NOT NULL` | — | techniciens.nom |
| `prenom` | TEXT | oui | — | — | techniciens.prenom |
| `login` | TEXT | oui | `UNIQUE` | — | techniciens.login |
| `actif` | INTEGER | non | `NOT NULL DEFAULT true CHECK(actif IN (0,1))` | — | techniciens.actif |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | techniciens.cree_le |
| `modifie_par` | TEXT | oui | — | — | techniciens.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | techniciens.date_modification |

## troncons_virtuels

Secteur analytique défini par ses abscisses en mètres sur la digue.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | Ajout cible |
| `digue_id` | TEXT | non | `NOT NULL REFERENCES digues(id) ON DELETE RESTRICT UUID(digue_id)` | — | Ajout cible |
| `debut_m` | REAL | non | `NOT NULL` | — | Ajout cible |
| `fin_m` | REAL | non | `NOT NULL` | — | Ajout cible |

- `CHECK (0 <= debut_m AND debut_m < fin_m)`

- `UNIQUE (digue_id,debut_m)`

## types_cheminement

Types d’accès.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | types_cheminement.id |
| `code` | TEXT | non | `NOT NULL UNIQUE` | — | types_cheminement.code |
| `abrege` | TEXT | non | `NOT NULL UNIQUE` | — | types_cheminement.abrege |
| `libelle` | TEXT | non | `NOT NULL` | — | types_cheminement.libelle |

## types_desordre

Types de désordre et leur catégorie.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | types_desordre.id |
| `categorie_id` | TEXT | oui | `REFERENCES categories_desordre(id) ON DELETE RESTRICT` | — | types_desordre.categorie_id |
| `libelle` | TEXT | oui | — | — | types_desordre.libelle |
| `abrege` | TEXT | oui | — | — | types_desordre.abrege |
| `designation` | TEXT | oui | — | — | types_desordre.designation |

## types_equipement_mesure

Types d’instrument.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | types_equipement_mesure.id |
| `code` | TEXT | non | `NOT NULL UNIQUE` | — | types_equipement_mesure.code |
| `abrege` | TEXT | non | `NOT NULL UNIQUE` | — | types_equipement_mesure.abrege |
| `libelle` | TEXT | non | `NOT NULL` | — | types_equipement_mesure.libelle |

## types_ouvrage_hydraulique

Types d’ouvrage hydraulique.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | types_ouvrage_hydraulique.id |
| `code` | TEXT | non | `NOT NULL UNIQUE` | — | types_ouvrage_hydraulique.code |
| `abrege` | TEXT | non | `NOT NULL UNIQUE` | — | types_ouvrage_hydraulique.abrege |
| `libelle` | TEXT | non | `NOT NULL` | — | types_ouvrage_hydraulique.libelle |

## types_ouvrage_particulier

Types de la famille fusionnée.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | types_ouvrage_particulier.id, types_mobilier.id |
| `code` | TEXT | oui | `UNIQUE` | — | types_ouvrage_particulier.code, types_mobilier.abrege |
| `libelle` | TEXT | non | `NOT NULL` | — | types_ouvrage_particulier.libelle, types_mobilier.libelle |
| `designation` | TEXT | oui | — | — | types_ouvrage_particulier.designation |

## types_partie_physique

Sept types communs aux trois supports admis.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | types_troncon.id |
| `code` | TEXT | oui | `UNIQUE` | — | types_troncon.code |
| `libelle` | TEXT | non | `NOT NULL` | — | types_troncon.libelle |
| `designation` | TEXT | oui | — | — | types_troncon.designation |

## types_prestations

Types de prestation et leur catégorie.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | types_prestations.id |
| `categorie_id` | TEXT | non | `NOT NULL REFERENCES prestations_categorie(id) ON DELETE RESTRICT UUID(categorie_id)` | — | types_prestations.categorie_id |
| `code` | TEXT | non | `NOT NULL UNIQUE` | — | types_prestations.code |
| `libelle` | TEXT | non | `NOT NULL` | — | types_prestations.libelle |
| `actif` | INTEGER | non | `NOT NULL DEFAULT true CHECK(actif IN (0,1))` | — | types_prestations.actif |
| `modifie_par` | TEXT | oui | — | — | types_prestations.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | types_prestations.date_modification |

## types_structure

Classement constructif unique.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | natures_structure.id |
| `code` | TEXT | oui | `UNIQUE` | — | natures_structure.code |
| `libelle` | TEXT | non | `NOT NULL` | — | natures_structure.libelle |
| `designation` | TEXT | oui | — | — | natures_structure.designation |

## typologies_troncon

Typologie descriptive historique.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | typologies_troncon.id |
| `designation` | TEXT | oui | — | — | typologies_troncon.designation |
| `abrege` | TEXT | oui | — | — | typologies_troncon.abrege |
| `libelle` | TEXT | oui | — | — | typologies_troncon.libelle |

## urgences

Degrés d’urgence.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY` | — | urgences.id |
| `libelle` | TEXT | oui | — | — | urgences.libelle |
| `abrege` | TEXT | oui | — | — | urgences.abrege |
| `designation` | TEXT | oui | — | — | urgences.designation |

## vegetation

Élément de végétation.

| Colonne | Type SQL | NULL admis | Déclaration complémentaire | Géométrie | Origine canonique |
|---|---|---|---|---|---|
| `id` | TEXT | non | `PRIMARY KEY DEFAULT (lower(CreateUUID())) UUID(id)` | — | vegetation.id |
| `designation` | TEXT | non | `NOT NULL` | — | vegetation.designation |
| `famille_vegetation` | TEXT | non | `NOT NULL REFERENCES familles_vegetation(id) ON DELETE RESTRICT` | — | vegetation.famille_vegetation |
| `commentaire` | TEXT | oui | — | — | vegetation.commentaire |
| `date_debut` | TEXT | oui | `CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))` | — | vegetation.date_debut |
| `date_fin` | TEXT | oui | `CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))` | — | vegetation.date_fin |
| `geometry` | BLOB | non | `NOT NULL` | GEOMETRY | vegetation.geometry |
| `ah_ouvrage_id` | TEXT | oui | `REFERENCES ah_ouvrage(id) ON DELETE RESTRICT UUID(ah_ouvrage_id)` | — | vegetation.ah_ouvrage_id |
| `site_terrestre_id` | TEXT | oui | `REFERENCES sites_terrestres(id) ON DELETE RESTRICT UUID(site_terrestre_id)` | — | vegetation.site_terrestre_id |
| `ah_stockage_id` | TEXT | oui | `REFERENCES ah_stockage(id) ON DELETE RESTRICT UUID(ah_stockage_id)` | — | vegetation.ah_stockage_id |
| `ah_section_id` | TEXT | oui | `REFERENCES ah_sections(id) ON DELETE RESTRICT UUID(ah_section_id)` | — | vegetation.ah_section_id |
| `valid` | INTEGER | non | `NOT NULL DEFAULT false CHECK(valid IN (0,1))` | — | vegetation.valid |
| `version` | INTEGER | non | `NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)` | — | vegetation.version |
| `cree_le` | TEXT | non | `NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))` | — | vegetation.cree_le |
| `modifie_par` | TEXT | oui | — | — | vegetation.modifie_par |
| `date_modification` | TEXT | oui | `CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))` | — | vegetation.date_modification |
| `digue_id` | TEXT | oui | `REFERENCES digues(id) ON DELETE RESTRICT` | — | Ajout cible |

- `CHECK (date_fin >= date_debut)`

- `CONSTRAINT vegetation_geom_contract CHECK (NOT ST_IsEmpty(geometry) AND ST_IsValid(geometry) AND GeometryType(geometry) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON'))`

- `CHECK (trim(designation, char(9,10,11,12,13,32)) <> '')`

- `CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1)`
