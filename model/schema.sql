PRAGMA foreign_keys=ON;
PRAGMA recursive_triggers=ON;
PRAGMA ignore_check_constraints=OFF;
SELECT InitSpatialMetadata(1,'NONE');
BEGIN IMMEDIATE;
SELECT InsertEpsgSrid(/*storage_srid*/2154);
-- GEMAPI v0.9.2 • SpatiaLite 5 • géométries XY métriques

-- Cette ligne technique ne peut jamais être commise : la cible 2 est impossible.
-- Elle fournit aux déclencheurs SQL l’auteur et l’instant UTC du seul écrivain.
CREATE TABLE _ecriture (
    id INTEGER PRIMARY KEY CHECK(id=1),
    auteur TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    creation_table TEXT,
    creation_id TEXT,
    instant TEXT NOT NULL CHECK(length(instant)=32 AND substr(instant,20,1)='.'
        AND substr(instant,21,6) NOT GLOB '*[^0-9]*' AND substr(instant,27)='+00:00'
        AND strftime('%Y-%m-%dT%H:%M:%S',substr(instant,1,19),'+0 seconds') IS substr(instant,1,19)),
    fermeture INTEGER GENERATED ALWAYS AS (2) STORED REFERENCES _ecriture(id) DEFERRABLE INITIALLY DEFERRED,
    CHECK((creation_table IS NULL) = (creation_id IS NULL))
) STRICT;

CREATE TABLE prestations_categorie (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    libelle TEXT NOT NULL UNIQUE,
    ordre INTEGER NOT NULL CHECK(ordre BETWEEN -2147483648 AND 2147483647)
) STRICT;

CREATE TABLE types_prestations (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    categorie_id TEXT NOT NULL REFERENCES prestations_categorie(id) ON DELETE RESTRICT CHECK(length(categorie_id)=36 AND categorie_id=lower(categorie_id) AND length(replace(categorie_id,'-',''))=32 AND replace(categorie_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(categorie_id,9,1)||substr(categorie_id,14,1)||substr(categorie_id,19,1)||substr(categorie_id,24,1)='----'),
    code TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL,
    actif INTEGER NOT NULL DEFAULT true CHECK(actif IN (0,1)),
    cree_le TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now'))
        CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE statuts_prestations (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    code TEXT NOT NULL UNIQUE CHECK (code IN ('PLANIFIE','EN_COURS','TERMINE','ANNULE')),
    libelle TEXT NOT NULL UNIQUE,
    cree_le TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now'))
        CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE categories_desordre (
    id TEXT PRIMARY KEY,
    libelle TEXT,
    abrege TEXT,
    designation TEXT
) STRICT;

CREATE TABLE cotes (
    id TEXT PRIMARY KEY,
    designation TEXT,
    abrege TEXT,
    libelle TEXT
) STRICT;

CREATE TABLE fonctions_structure (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL,
    designation TEXT
) STRICT;

CREATE TABLE materiaux_structure (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL,
    designation TEXT
) STRICT;

CREATE TABLE types_structure (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL,
    designation TEXT
) STRICT;

CREATE TABLE positions (
    id TEXT PRIMARY KEY,
    designation TEXT,
    abrege TEXT,
    libelle TEXT
) STRICT;

CREATE TABLE rives (
    id TEXT PRIMARY KEY,
    designation TEXT,
    abrege TEXT,
    libelle TEXT
) STRICT;

CREATE TABLE sources_information (
    id TEXT PRIMARY KEY,
    designation TEXT,
    abrege TEXT,
    libelle TEXT
) STRICT;

CREATE TABLE suites_apporter (
    id TEXT PRIMARY KEY,
    designation TEXT,
    abrege TEXT,
    libelle TEXT
) STRICT;

CREATE TABLE types_desordre (
    id TEXT PRIMARY KEY,
    categorie_id TEXT REFERENCES categories_desordre(id) ON DELETE RESTRICT,
    libelle TEXT,
    abrege TEXT,
    designation TEXT
) STRICT;

CREATE TABLE types_equipement_mesure (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    abrege TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE types_ouvrage_hydraulique (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    abrege TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE types_ouvrage_particulier (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL,
    designation TEXT
) STRICT;

CREATE TABLE types_partie_physique (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL,
    designation TEXT
) STRICT;



CREATE TABLE urgences (
    id TEXT PRIMARY KEY,
    libelle TEXT,
    abrege TEXT,
    designation TEXT
) STRICT;

CREATE TABLE types_cheminement (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    abrege TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE familles_vegetation (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL,
    designation TEXT
) STRICT;

CREATE TABLE techniciens (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    prenom TEXT,
    actif INTEGER NOT NULL DEFAULT true CHECK(actif IN (0,1)),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE communes (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    insee TEXT NOT NULL UNIQUE,
    nom TEXT NOT NULL,
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND CoordDimension(geom)='XY')
) STRICT;

CREATE TABLE prestataires (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    actif INTEGER NOT NULL DEFAULT true CHECK(actif IN (0,1)),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE ah (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    cours_eau_id TEXT REFERENCES cours_eau(id) ON DELETE RESTRICT,
    designation TEXT NOT NULL,
    categorie TEXT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE ah_stockage (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    designation TEXT NOT NULL,
    surface_m2 REAL GENERATED ALWAYS AS (ST_Area(geom)) VIRTUAL,
    surface_ha REAL GENERATED ALWAYS AS (surface_m2/10000.0) VIRTUAL,
    surface_km2 REAL GENERATED ALWAYS AS (surface_m2/1000000.0) VIRTUAL,
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT ah_stockage_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY'),
    CONSTRAINT ah_stockage_geometry_901 CHECK (
        ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0
        AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY'
        AND GeometryType(geom) IN ('POLYGON'))
) STRICT;

CREATE TABLE ah_ouvrage (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    designation TEXT,
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT ah_ouvrage_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY'),
    CONSTRAINT ah_ouvrage_geometry_901 CHECK (
        ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0
        AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY'
        AND GeometryType(geom) IN ('LINESTRING'))
) STRICT;

CREATE TABLE sites_terrestres (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL,
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT sites_terrestres_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY' AND GeometryType(geom)='MULTIPOLYGON'),
    CONSTRAINT sites_terrestres_geometry_901 CHECK (
        ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0
        AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY'
        AND GeometryType(geom) IN ('MULTIPOLYGON'))
) STRICT;

CREATE TABLE cours_eau (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL CONSTRAINT cours_eau_nom_non_vide CHECK (trim(designation, char(9,10,11,12,13,32)) <> ''),
    type_ecoulement TEXT,
    direction INTEGER  CHECK(direction IN (0,1)),
    section INTEGER GENERATED ALWAYS AS (ST_NumGeometries(geom)) STORED CHECK(section BETWEEN -2147483648 AND 2147483647),
    valide INTEGER GENERATED ALWAYS AS (direction IS TRUE AND ST_NumGeometries(geom)=1) STORED NOT NULL CHECK(valide IN (0,1)),
    source TEXT NOT NULL,
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND CoordDimension(geom)='XY')
) STRICT;

CREATE TABLE systemes (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL,
    commentaire TEXT,
    population_protegee INTEGER  CHECK(population_protegee BETWEEN -2147483648 AND 2147483647),
    classement TEXT,
    niveau_protection TEXT,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE digues (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    systeme_endiguement_id TEXT NOT NULL REFERENCES systemes(id) ON DELETE RESTRICT CHECK(length(systeme_endiguement_id)=36 AND systeme_endiguement_id=lower(systeme_endiguement_id) AND length(replace(systeme_endiguement_id,'-',''))=32 AND replace(systeme_endiguement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(systeme_endiguement_id,9,1)||substr(systeme_endiguement_id,14,1)||substr(systeme_endiguement_id,19,1)||substr(systeme_endiguement_id,24,1)='----'),
    cours_eau_id TEXT REFERENCES cours_eau(id) ON DELETE RESTRICT,
    designation TEXT NOT NULL CHECK (trim(designation) <> ''),
    identifiant_externe TEXT,
    commentaire TEXT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    geom BLOB NOT NULL,
    source_trace TEXT,
    CONSTRAINT digues_geometry_901 CHECK (
        ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0
        AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY'
        AND GeometryType(geom) IN ('LINESTRING') AND ST_Length(geom)>0)
) STRICT;


CREATE TABLE ah_sections (
    designation TEXT,
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    geom_reference BLOB NOT NULL,
    longueur_m REAL GENERATED ALWAYS AS (ST_Length(geom_reference)) VIRTUAL,
    version INTEGER NOT NULL DEFAULT 1 CHECK (version BETWEEN 1 AND 9007199254740991),
    valide_par TEXT NOT NULL,
    date_validation TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(date_validation IS NULL OR (julianday(date_validation) IS NOT NULL AND (substr(date_validation,-1)='Z' OR substr(date_validation,-6,1) IN ('+','-')))),
    commentaire TEXT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT ah_sections_geom_contract CHECK (
        NOT ST_IsEmpty(geom_reference) AND ST_IsValid(geom_reference)
        AND CoordDimension(geom_reference)='XY' AND ST_Length(geom_reference)>0),
    CONSTRAINT ah_sections_geometry_901 CHECK (
        ST_IsValid(geom_reference) IS 1 AND ST_IsEmpty(geom_reference) IS 0
        AND ST_SRID(geom_reference) IS /*storage_srid*/2154 AND CoordDimension(geom_reference) IS 'XY'
        AND GeometryType(geom_reference) IN ('LINESTRING'))
) STRICT;

CREATE TABLE parties_physiques (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_partie_id TEXT NOT NULL REFERENCES types_partie_physique(id) ON DELETE RESTRICT,
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    commentaire TEXT,
    designation TEXT,
    geom_lignes BLOB,
    geom_polygones BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(coalesce(geom_lignes,geom_polygones))=1
             THEN ST_GeometryN(coalesce(geom_lignes,geom_polygones),1) ELSE coalesce(geom_lignes,geom_polygones) END
    ) VIRTUAL NOT NULL,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    source_id TEXT REFERENCES sources_information(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT,
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1),
    CONSTRAINT parties_physiques_dimension_unique CHECK ((geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) = 1),
    CONSTRAINT parties_physiques_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))
) STRICT;

CREATE TABLE cheminements (
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL,
    type_cheminement_id TEXT NOT NULL REFERENCES types_cheminement(id) ON DELETE RESTRICT,
    commentaire TEXT,
    date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geom_lignes BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(geom_lignes)=1
             THEN ST_GeometryN(geom_lignes,1) ELSE geom_lignes END
    ) VIRTUAL NOT NULL,
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CONSTRAINT cheminements_geom_contract CHECK (NOT ST_IsEmpty(geometry) AND ST_IsValid(geometry) AND GeometryType(geometry) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON')),
    CHECK (trim(designation, char(9,10,11,12,13,32)) <> ''),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1),
    CONSTRAINT cheminements_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('LINESTRING','MULTILINESTRING'))
) STRICT;

CREATE TABLE vegetation (
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL,
    famille_vegetation TEXT NOT NULL REFERENCES familles_vegetation(id) ON DELETE RESTRICT,
    commentaire TEXT,
    date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geom_points BLOB,
    geom_lignes BLOB,
    geom_polygones BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(coalesce(geom_points,geom_lignes,geom_polygones))=1
             THEN ST_GeometryN(coalesce(geom_points,geom_lignes,geom_polygones),1) ELSE coalesce(geom_points,geom_lignes,geom_polygones) END
    ) VIRTUAL NOT NULL,
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CONSTRAINT vegetation_geom_contract CHECK (NOT ST_IsEmpty(geometry) AND ST_IsValid(geometry) AND GeometryType(geometry) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON')),
    CHECK (trim(designation, char(9,10,11,12,13,32)) <> ''),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1),
    CONSTRAINT vegetation_dimension_unique CHECK ((geom_points IS NOT NULL) + (geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) = 1),
    CONSTRAINT vegetation_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))
) STRICT;

CREATE TABLE ouvrages_particuliers (
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geom_points BLOB,
    geom_lignes BLOB,
    geom_polygones BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(coalesce(geom_points,geom_lignes,geom_polygones))=1
             THEN ST_GeometryN(coalesce(geom_points,geom_lignes,geom_polygones),1) ELSE coalesce(geom_points,geom_lignes,geom_polygones) END
    ) VIRTUAL NOT NULL,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    type_id TEXT REFERENCES types_ouvrage_particulier(id) ON DELETE RESTRICT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT,
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT,
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT,
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT,
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1),
    CONSTRAINT ouvrages_particuliers_dimension_unique CHECK ((geom_points IS NOT NULL) + (geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) = 1),
    CONSTRAINT ouvrages_particuliers_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))
) STRICT;

CREATE TABLE equipements_mesure (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_id TEXT NOT NULL REFERENCES types_equipement_mesure(id) ON DELETE RESTRICT,
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    source_id TEXT REFERENCES sources_information(id) ON DELETE RESTRICT,
    dimension_horizontale REAL,
    dimension_verticale REAL,
    geom_points BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(geom_points)=1
             THEN ST_GeometryN(geom_points,1) ELSE geom_points END
    ) VIRTUAL NOT NULL,
    valid INTEGER CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT,
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT,
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT,
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1),
    CONSTRAINT equipements_mesure_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('POINT','MULTIPOINT'))
) STRICT;

CREATE TABLE ouvrages_hydrauliques (
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_id TEXT REFERENCES types_ouvrage_hydraulique(id) ON DELETE RESTRICT,
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geom_points BLOB,
    geom_lignes BLOB,
    geom_polygones BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(coalesce(geom_points,geom_lignes,geom_polygones))=1
             THEN ST_GeometryN(coalesce(geom_points,geom_lignes,geom_polygones),1) ELSE coalesce(geom_points,geom_lignes,geom_polygones) END
    ) VIRTUAL NOT NULL,
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    valid INTEGER CHECK(valid IN (0,1)),
    longueur REAL,
    largeur_max REAL,
    hauteur REAL,
    annee_construction INTEGER CHECK(annee_construction BETWEEN -2147483648 AND 2147483647),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT,
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1),
    CONSTRAINT ouvrages_hydrauliques_dimension_unique CHECK ((geom_points IS NOT NULL) + (geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) = 1),
    CONSTRAINT ouvrages_hydrauliques_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))
) STRICT;

CREATE TABLE desordres (
    equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT CHECK(length(equipement_mesure_id)=36 AND equipement_mesure_id=lower(equipement_mesure_id) AND length(replace(equipement_mesure_id,'-',''))=32 AND replace(equipement_mesure_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(equipement_mesure_id,9,1)||substr(equipement_mesure_id,14,1)||substr(equipement_mesure_id,19,1)||substr(equipement_mesure_id,24,1)='----'),
    ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT CHECK(length(ouvrage_hydraulique_id)=36 AND ouvrage_hydraulique_id=lower(ouvrage_hydraulique_id) AND length(replace(ouvrage_hydraulique_id,'-',''))=32 AND replace(ouvrage_hydraulique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_hydraulique_id,9,1)||substr(ouvrage_hydraulique_id,14,1)||substr(ouvrage_hydraulique_id,19,1)||substr(ouvrage_hydraulique_id,24,1)='----'),
    ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT CHECK(length(ouvrage_particulier_id)=36 AND ouvrage_particulier_id=lower(ouvrage_particulier_id) AND length(replace(ouvrage_particulier_id,'-',''))=32 AND replace(ouvrage_particulier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_particulier_id,9,1)||substr(ouvrage_particulier_id,14,1)||substr(ouvrage_particulier_id,19,1)||substr(ouvrage_particulier_id,24,1)='----'),
    partie_physique_id TEXT REFERENCES parties_physiques(id) ON DELETE RESTRICT CHECK(length(partie_physique_id)=36 AND partie_physique_id=lower(partie_physique_id) AND length(replace(partie_physique_id,'-',''))=32 AND replace(partie_physique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(partie_physique_id,9,1)||substr(partie_physique_id,14,1)||substr(partie_physique_id,19,1)||substr(partie_physique_id,24,1)='----'),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_desordre_id TEXT REFERENCES types_desordre(id) ON DELETE RESTRICT,
    categorie_desordre_id TEXT REFERENCES categories_desordre(id) ON DELETE RESTRICT,
    designation TEXT,
    commentaire TEXT,
    lieu_dit TEXT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    source_id TEXT REFERENCES sources_information(id) ON DELETE RESTRICT,
    date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geom_points BLOB,
    geom_lignes BLOB,
    geom_polygones BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(coalesce(geom_points,geom_lignes,geom_polygones))=1
             THEN ST_GeometryN(coalesce(geom_points,geom_lignes,geom_polygones),1) ELSE coalesce(geom_points,geom_lignes,geom_polygones) END
    ) VIRTUAL NOT NULL,
    valid INTEGER CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT CHECK(length(cheminement_id)=36 AND cheminement_id=lower(cheminement_id) AND length(replace(cheminement_id,'-',''))=32 AND replace(cheminement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cheminement_id,9,1)||substr(cheminement_id,14,1)||substr(cheminement_id,19,1)||substr(cheminement_id,24,1)='----'),
    vegetation_id TEXT REFERENCES vegetation(id) ON DELETE RESTRICT CHECK(length(vegetation_id)=36 AND vegetation_id=lower(vegetation_id) AND length(replace(vegetation_id,'-',''))=32 AND replace(vegetation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(vegetation_id,9,1)||substr(vegetation_id,14,1)||substr(vegetation_id,19,1)||substr(vegetation_id,24,1)='----'),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    structure_id TEXT REFERENCES structures_constitutives(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1),
    CONSTRAINT desordres_dimension_unique CHECK ((geom_points IS NOT NULL) + (geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) = 1),
    CONSTRAINT desordres_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))
) STRICT;

CREATE TABLE observations (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    desordre_id TEXT REFERENCES desordres(id) ON DELETE RESTRICT CHECK(length(desordre_id)=36 AND desordre_id=lower(desordre_id) AND length(replace(desordre_id,'-',''))=32 AND replace(desordre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(desordre_id,9,1)||substr(desordre_id,14,1)||substr(desordre_id,19,1)||substr(desordre_id,24,1)='----'),
    partie_physique_id TEXT REFERENCES parties_physiques(id) ON DELETE RESTRICT CHECK(length(partie_physique_id)=36 AND partie_physique_id=lower(partie_physique_id) AND length(replace(partie_physique_id,'-',''))=32 AND replace(partie_physique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(partie_physique_id,9,1)||substr(partie_physique_id,14,1)||substr(partie_physique_id,19,1)||substr(partie_physique_id,24,1)='----'),
    ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT CHECK(length(ouvrage_hydraulique_id)=36 AND ouvrage_hydraulique_id=lower(ouvrage_hydraulique_id) AND length(replace(ouvrage_hydraulique_id,'-',''))=32 AND replace(ouvrage_hydraulique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_hydraulique_id,9,1)||substr(ouvrage_hydraulique_id,14,1)||substr(ouvrage_hydraulique_id,19,1)||substr(ouvrage_hydraulique_id,24,1)='----'),
    equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT CHECK(length(equipement_mesure_id)=36 AND equipement_mesure_id=lower(equipement_mesure_id) AND length(replace(equipement_mesure_id,'-',''))=32 AND replace(equipement_mesure_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(equipement_mesure_id,9,1)||substr(equipement_mesure_id,14,1)||substr(equipement_mesure_id,19,1)||substr(equipement_mesure_id,24,1)='----'),
    cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT CHECK(length(cheminement_id)=36 AND cheminement_id=lower(cheminement_id) AND length(replace(cheminement_id,'-',''))=32 AND replace(cheminement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cheminement_id,9,1)||substr(cheminement_id,14,1)||substr(cheminement_id,19,1)||substr(cheminement_id,24,1)='----'),
    vegetation_id TEXT REFERENCES vegetation(id) ON DELETE RESTRICT CHECK(length(vegetation_id)=36 AND vegetation_id=lower(vegetation_id) AND length(replace(vegetation_id,'-',''))=32 AND replace(vegetation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(vegetation_id,9,1)||substr(vegetation_id,14,1)||substr(vegetation_id,19,1)||substr(vegetation_id,24,1)='----'),
    ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT CHECK(length(ouvrage_particulier_id)=36 AND ouvrage_particulier_id=lower(ouvrage_particulier_id) AND length(replace(ouvrage_particulier_id,'-',''))=32 AND replace(ouvrage_particulier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_particulier_id,9,1)||substr(ouvrage_particulier_id,14,1)||substr(ouvrage_particulier_id,19,1)||substr(ouvrage_particulier_id,24,1)='----'),
    urgence_id TEXT NOT NULL DEFAULT 'RefUrgence:99' REFERENCES urgences(id) ON DELETE RESTRICT,
    designation TEXT,
    date_observation TEXT NOT NULL CHECK(date_observation IS NULL OR (length(date_observation)=10 AND date(date_observation,'+0 days') IS date_observation)),
    evolution TEXT,
    suite TEXT,
    suite_apporter_id TEXT REFERENCES suites_apporter(id) ON DELETE RESTRICT,
    nombre_desordres INTEGER CHECK(nombre_desordres BETWEEN -2147483648 AND 2147483647),
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT,
    structure_id TEXT REFERENCES structures_constitutives(id) ON DELETE RESTRICT,
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (desordre_id IS NOT NULL)) = 1)
) STRICT;

CREATE TABLE prestations (
    rive_id TEXT NOT NULL DEFAULT 'RefRive:99' REFERENCES rives(id) ON DELETE RESTRICT,
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    cours_eau_id TEXT REFERENCES cours_eau(id) ON DELETE RESTRICT CHECK(length(cours_eau_id)=36 AND cours_eau_id=lower(cours_eau_id) AND length(replace(cours_eau_id,'-',''))=32 AND replace(cours_eau_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cours_eau_id,9,1)||substr(cours_eau_id,14,1)||substr(cours_eau_id,19,1)||substr(cours_eau_id,24,1)='----'),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    partie_physique_id TEXT REFERENCES parties_physiques(id) ON DELETE RESTRICT CHECK(length(partie_physique_id)=36 AND partie_physique_id=lower(partie_physique_id) AND length(replace(partie_physique_id,'-',''))=32 AND replace(partie_physique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(partie_physique_id,9,1)||substr(partie_physique_id,14,1)||substr(partie_physique_id,19,1)||substr(partie_physique_id,24,1)='----'),
    cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT CHECK(length(cheminement_id)=36 AND cheminement_id=lower(cheminement_id) AND length(replace(cheminement_id,'-',''))=32 AND replace(cheminement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cheminement_id,9,1)||substr(cheminement_id,14,1)||substr(cheminement_id,19,1)||substr(cheminement_id,24,1)='----'),
    vegetation_id TEXT REFERENCES vegetation(id) ON DELETE RESTRICT CHECK(length(vegetation_id)=36 AND vegetation_id=lower(vegetation_id) AND length(replace(vegetation_id,'-',''))=32 AND replace(vegetation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(vegetation_id,9,1)||substr(vegetation_id,14,1)||substr(vegetation_id,19,1)||substr(vegetation_id,24,1)='----'),
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT,
    type_prestation_id TEXT NOT NULL REFERENCES types_prestations(id) ON DELETE RESTRICT CHECK(length(type_prestation_id)=36 AND type_prestation_id=lower(type_prestation_id) AND length(replace(type_prestation_id,'-',''))=32 AND replace(type_prestation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(type_prestation_id,9,1)||substr(type_prestation_id,14,1)||substr(type_prestation_id,19,1)||substr(type_prestation_id,24,1)='----'),
    prestataire_id TEXT NOT NULL REFERENCES prestataires(id) ON DELETE RESTRICT CHECK(length(prestataire_id)=36 AND prestataire_id=lower(prestataire_id) AND length(replace(prestataire_id,'-',''))=32 AND replace(prestataire_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(prestataire_id,9,1)||substr(prestataire_id,14,1)||substr(prestataire_id,19,1)||substr(prestataire_id,24,1)='----'),
    statut_id TEXT NOT NULL REFERENCES statuts_prestations(id) ON DELETE RESTRICT CHECK(length(statut_id)=36 AND statut_id=lower(statut_id) AND length(replace(statut_id,'-',''))=32 AND replace(statut_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(statut_id,9,1)||substr(statut_id,14,1)||substr(statut_id,19,1)||substr(statut_id,24,1)='----'),
    date_debut TEXT NOT NULL CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT NOT NULL CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    quantite TEXT CHECK(quantite IS NULL OR (CASE WHEN json_valid(quantite) THEN json_type(quantite) IN ('integer','real') ELSE quantite IN ('NaN','Infinity','-Infinity') END)),
    unite TEXT,
    description TEXT,
    geom BLOB NOT NULL,
    technicien_id TEXT NOT NULL REFERENCES techniciens(id) ON DELETE RESTRICT CHECK(length(technicien_id)=36 AND technicien_id=lower(technicien_id) AND length(replace(technicien_id,'-',''))=32 AND replace(technicien_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(technicien_id,9,1)||substr(technicien_id,14,1)||substr(technicien_id,19,1)||substr(technicien_id,24,1)='----'),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    controle_rattachement TEXT GENERATED ALWAYS AS (CASE WHEN (digue_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_stockage_id IS NOT NULL OR ah_section_id IS NOT NULL OR partie_physique_id IS NOT NULL OR structure_id IS NOT NULL OR ouvrage_particulier_id IS NOT NULL OR ouvrage_hydraulique_id IS NOT NULL OR equipement_mesure_id IS NOT NULL OR cheminement_id IS NOT NULL OR vegetation_id IS NOT NULL OR site_terrestre_id IS NOT NULL OR cours_eau_id IS NOT NULL) AND (cours_eau_id IS NOT NULL OR rive_id='RefRive:99') THEN id ELSE '' END) VIRTUAL REFERENCES prestations(id) DEFERRABLE INITIALLY DEFERRED,
    nombre_points INTEGER CHECK(nombre_points BETWEEN -2147483648 AND 2147483647),
    longueur_m REAL,
    surface_m2 REAL,
    surface_ha REAL GENERATED ALWAYS AS(surface_m2/10000.0) STORED,
    type_geometrie TEXT,
    type_geometrie_postgis TEXT,
    origine_mesures TEXT NOT NULL CHECK (origine_mesures IN ('Prestation','Patrimoine de rattachement')),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    structure_id TEXT REFERENCES structures_constitutives(id) ON DELETE RESTRICT,
    ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT,
    ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT,
    equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT,
    capture_le TEXT NOT NULL CHECK (julianday(capture_le) IS NOT NULL),
    CHECK(date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (cours_eau_id IS NOT NULL)) <= 1),
    CONSTRAINT prestations_geom_contract CHECK((NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND ST_SRID(geom)=/*storage_srid*/2154 AND CoordDimension(geom)='XY' AND GeometryType(geom) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON'))),
    CONSTRAINT prestations_geometry_901 CHECK (
        ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0
        AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY'
        AND GeometryType(geom) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))
) STRICT;

CREATE TABLE photos (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    observation_id TEXT REFERENCES observations(id) ON DELETE RESTRICT CHECK(length(observation_id)=36 AND observation_id=lower(observation_id) AND length(replace(observation_id,'-',''))=32 AND replace(observation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(observation_id,9,1)||substr(observation_id,14,1)||substr(observation_id,19,1)||substr(observation_id,24,1)='----'),
    prestation_id TEXT REFERENCES prestations(id) ON DELETE RESTRICT,
    ordre INTEGER NOT NULL DEFAULT 1 CHECK(ordre >= 1),
    date_photo TEXT  CHECK(date_photo IS NULL OR (length(date_photo)=10 AND date(date_photo,'+0 days') IS date_photo)),
    designation TEXT,
    commentaire TEXT,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    storage_key TEXT UNIQUE CHECK(storage_key IS NULL OR length(trim(storage_key)) > 0),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK ((observation_id IS NOT NULL) + (prestation_id IS NOT NULL) = 1)
) STRICT;

CREATE TABLE contour_administratif (
    id INTEGER PRIMARY KEY CHECK(id=1),
    nom TEXT,
    surface_km2 REAL GENERATED ALWAYS AS (ST_Area(geom)/1000000.0) VIRTUAL,
    geom BLOB NOT NULL CHECK(ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0)
) STRICT;

CREATE TABLE bassin_hydrographique (
    id INTEGER PRIMARY KEY CHECK(id=1),
    nom TEXT,
    surface_km2 REAL GENERATED ALWAYS AS (ST_Area(geom)/1000000.0) VIRTUAL,
    geom BLOB NOT NULL CHECK(ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0)
) STRICT;

CREATE TABLE structures_constitutives (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    fonction_id TEXT REFERENCES fonctions_structure(id) ON DELETE RESTRICT,
    materiau_id TEXT REFERENCES materiaux_structure(id) ON DELETE RESTRICT,
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    source_id TEXT REFERENCES sources_information(id) ON DELETE RESTRICT,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    type_structure_id TEXT NOT NULL REFERENCES types_structure(id) ON DELETE RESTRICT,
    geom_lignes BLOB,
    geom_polygones BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(coalesce(geom_lignes,geom_polygones))=1
             THEN ST_GeometryN(coalesce(geom_lignes,geom_polygones),1) ELSE coalesce(geom_lignes,geom_polygones) END
    ) VIRTUAL NOT NULL,
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT,
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT,
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT,
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1),
    CONSTRAINT structures_constitutives_dimension_unique CHECK ((geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) = 1),
    CONSTRAINT structures_constitutives_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))
) STRICT;

CREATE TABLE troncons_virtuels (
    designation TEXT,
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    digue_id TEXT NOT NULL REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    debut_m REAL NOT NULL,
    fin_m REAL NOT NULL,
    CHECK (0 <= debut_m AND debut_m < fin_m),
    UNIQUE (digue_id,debut_m)
) STRICT;

-- Typmods, SRID et index R-tree.

SELECT RecoverGeometryColumn('ah_ouvrage','geom',/*storage_srid*/2154,'LINESTRING','XY');
SELECT RecoverGeometryColumn('ah_sections','geom_reference',/*storage_srid*/2154,'LINESTRING','XY');
SELECT RecoverGeometryColumn('ah_stockage','geom',/*storage_srid*/2154,'POLYGON','XY');
SELECT RecoverGeometryColumn('bassin_hydrographique','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('cheminements','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('communes','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('contour_administratif','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('cours_eau','geom',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('desordres','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('desordres','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('desordres','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('digues','geom',/*storage_srid*/2154,'LINESTRING','XY');
SELECT RecoverGeometryColumn('equipements_mesure','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('ouvrages_hydrauliques','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('ouvrages_hydrauliques','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('ouvrages_hydrauliques','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('ouvrages_particuliers','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('ouvrages_particuliers','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('ouvrages_particuliers','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('parties_physiques','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('parties_physiques','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('prestations','geom',/*storage_srid*/2154,'GEOMETRY','XY');
SELECT RecoverGeometryColumn('sites_terrestres','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('structures_constitutives','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('structures_constitutives','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('vegetation','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('vegetation','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('vegetation','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');

SELECT CreateSpatialIndex('ah_ouvrage','geom');
SELECT CreateSpatialIndex('ah_sections','geom_reference');
SELECT CreateSpatialIndex('ah_stockage','geom');
SELECT CreateSpatialIndex('cheminements','geom_lignes');
SELECT CreateSpatialIndex('communes','geom');
SELECT CreateSpatialIndex('cours_eau','geom');
SELECT CreateSpatialIndex('desordres','geom_points');
SELECT CreateSpatialIndex('desordres','geom_lignes');
SELECT CreateSpatialIndex('desordres','geom_polygones');
SELECT CreateSpatialIndex('digues','geom');
SELECT CreateSpatialIndex('equipements_mesure','geom_points');
SELECT CreateSpatialIndex('ouvrages_hydrauliques','geom_points');
SELECT CreateSpatialIndex('ouvrages_hydrauliques','geom_lignes');
SELECT CreateSpatialIndex('ouvrages_hydrauliques','geom_polygones');
SELECT CreateSpatialIndex('ouvrages_particuliers','geom_points');
SELECT CreateSpatialIndex('ouvrages_particuliers','geom_lignes');
SELECT CreateSpatialIndex('ouvrages_particuliers','geom_polygones');
SELECT CreateSpatialIndex('parties_physiques','geom_lignes');
SELECT CreateSpatialIndex('parties_physiques','geom_polygones');
SELECT CreateSpatialIndex('prestations','geom');
SELECT CreateSpatialIndex('sites_terrestres','geom');
SELECT CreateSpatialIndex('structures_constitutives','geom_lignes');
SELECT CreateSpatialIndex('structures_constitutives','geom_polygones');
SELECT CreateSpatialIndex('vegetation','geom_points');
SELECT CreateSpatialIndex('vegetation','geom_lignes');
SELECT CreateSpatialIndex('vegetation','geom_polygones');

CREATE INDEX ah_sections_ah_idx ON ah_sections (ah_id);
CREATE INDEX ah_ouvrage_ah_idx ON ah_ouvrage (ah_id);
CREATE INDEX ah_stockage_ah_id_idx ON ah_stockage (ah_id);
CREATE INDEX cheminements_ah_ouvrage_id_idx ON cheminements (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);
CREATE INDEX cheminements_ah_section_id_idx ON cheminements (ah_section_id) WHERE (ah_section_id IS NOT NULL);
CREATE INDEX cheminements_ah_stockage_id_idx ON cheminements (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);
CREATE INDEX cheminements_digue_id_idx ON cheminements (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX cheminements_site_terrestre_id_idx ON cheminements (site_terrestre_id) WHERE (site_terrestre_id IS NOT NULL);
CREATE INDEX cheminements_type_cheminement_id_idx ON cheminements (type_cheminement_id);
CREATE INDEX desordres_ah_ouvrage_id_idx ON desordres (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);
CREATE INDEX desordres_ah_section_id_idx ON desordres (ah_section_id) WHERE (ah_section_id IS NOT NULL);
CREATE INDEX desordres_ah_stockage_id_idx ON desordres (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);
CREATE INDEX desordres_categorie_desordre_id_idx ON desordres (categorie_desordre_id) WHERE categorie_desordre_id IS NOT NULL;
CREATE INDEX desordres_cheminement_id_idx ON desordres (cheminement_id) WHERE (cheminement_id IS NOT NULL);
CREATE INDEX desordres_cote_id_idx ON desordres (cote_id) WHERE cote_id IS NOT NULL;
CREATE INDEX desordres_digue_id_idx ON desordres (digue_id) WHERE (digue_id IS NOT NULL);
CREATE INDEX desordres_equipement_mesure_id_idx ON desordres (equipement_mesure_id) WHERE (equipement_mesure_id IS NOT NULL);
CREATE INDEX desordres_ouvrage_hydraulique_id_idx ON desordres (ouvrage_hydraulique_id) WHERE (ouvrage_hydraulique_id IS NOT NULL);
CREATE INDEX desordres_ouvrage_particulier_id_idx ON desordres (ouvrage_particulier_id) WHERE (ouvrage_particulier_id IS NOT NULL);
CREATE INDEX desordres_partie_physique_id_idx ON desordres (partie_physique_id) WHERE (partie_physique_id IS NOT NULL);
CREATE INDEX desordres_position_id_idx ON desordres (position_id) WHERE position_id IS NOT NULL;
CREATE INDEX desordres_site_terrestre_id_idx ON desordres (site_terrestre_id) WHERE (site_terrestre_id IS NOT NULL);
CREATE INDEX desordres_source_id_idx ON desordres (source_id) WHERE source_id IS NOT NULL;
CREATE INDEX desordres_structure_id_idx ON desordres (structure_id) WHERE structure_id IS NOT NULL;
CREATE INDEX desordres_type_desordre_id_idx ON desordres (type_desordre_id) WHERE type_desordre_id IS NOT NULL;
CREATE INDEX desordres_vegetation_id_idx ON desordres (vegetation_id) WHERE (vegetation_id IS NOT NULL);
CREATE INDEX digues_systeme_endiguement_idx ON digues (systeme_endiguement_id);
CREATE INDEX equipements_mesure_ah_ouvrage_id_idx ON equipements_mesure (ah_ouvrage_id) WHERE ah_ouvrage_id IS NOT NULL;
CREATE INDEX equipements_mesure_ah_section_id_idx ON equipements_mesure (ah_section_id) WHERE ah_section_id IS NOT NULL;
CREATE INDEX equipements_mesure_ah_stockage_id_idx ON equipements_mesure (ah_stockage_id) WHERE ah_stockage_id IS NOT NULL;
CREATE INDEX equipements_mesure_cote_id_idx ON equipements_mesure (cote_id) WHERE cote_id IS NOT NULL;
CREATE INDEX equipements_mesure_digue_id_idx ON equipements_mesure (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX equipements_mesure_position_id_idx ON equipements_mesure (position_id) WHERE position_id IS NOT NULL;
CREATE INDEX equipements_mesure_source_id_idx ON equipements_mesure (source_id) WHERE source_id IS NOT NULL;
CREATE INDEX equipements_mesure_type_id_idx ON equipements_mesure (type_id);
CREATE INDEX observations_ah_ouvrage_id_idx ON observations (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);
CREATE INDEX observations_ah_section_id_idx ON observations (ah_section_id) WHERE (ah_section_id IS NOT NULL);
CREATE INDEX observations_ah_stockage_id_idx ON observations (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);
CREATE INDEX observations_cheminement_id_idx ON observations (cheminement_id) WHERE (cheminement_id IS NOT NULL);
CREATE INDEX observations_desordre_id_idx ON observations (desordre_id) WHERE (desordre_id IS NOT NULL);
CREATE INDEX observations_digue_id_idx ON observations (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX observations_equipement_mesure_id_idx ON observations (equipement_mesure_id) WHERE (equipement_mesure_id IS NOT NULL);
CREATE INDEX observations_ouvrage_hydraulique_id_idx ON observations (ouvrage_hydraulique_id) WHERE (ouvrage_hydraulique_id IS NOT NULL);
CREATE INDEX observations_ouvrage_particulier_id_idx ON observations (ouvrage_particulier_id) WHERE (ouvrage_particulier_id IS NOT NULL);
CREATE INDEX observations_partie_physique_id_idx ON observations (partie_physique_id) WHERE (partie_physique_id IS NOT NULL);
CREATE INDEX observations_site_terrestre_id_idx ON observations (site_terrestre_id) WHERE (site_terrestre_id IS NOT NULL);
CREATE INDEX observations_structure_id_idx ON observations (structure_id) WHERE structure_id IS NOT NULL;
CREATE INDEX observations_suite_apporter_id_idx ON observations (suite_apporter_id) WHERE suite_apporter_id IS NOT NULL;
CREATE INDEX observations_urgence_id_idx ON observations (urgence_id) WHERE urgence_id IS NOT NULL;
CREATE INDEX observations_vegetation_id_idx ON observations (vegetation_id) WHERE (vegetation_id IS NOT NULL);
CREATE INDEX ouvrages_hydrauliques_ah_ouvrage_id_idx ON ouvrages_hydrauliques (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);
CREATE INDEX ouvrages_hydrauliques_ah_section_id_idx ON ouvrages_hydrauliques (ah_section_id) WHERE ah_section_id IS NOT NULL;
CREATE INDEX ouvrages_hydrauliques_ah_stockage_id_idx ON ouvrages_hydrauliques (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);
CREATE INDEX ouvrages_hydrauliques_digue_id_idx ON ouvrages_hydrauliques (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX ouvrages_hydrauliques_type_id_idx ON ouvrages_hydrauliques (type_id) WHERE type_id IS NOT NULL;
CREATE INDEX ouvrages_particuliers_ah_ouvrage_id_idx ON ouvrages_particuliers (ah_ouvrage_id) WHERE ah_ouvrage_id IS NOT NULL;
CREATE INDEX ouvrages_particuliers_ah_section_id_idx ON ouvrages_particuliers (ah_section_id) WHERE ah_section_id IS NOT NULL;
CREATE INDEX ouvrages_particuliers_ah_stockage_id_idx ON ouvrages_particuliers (ah_stockage_id) WHERE ah_stockage_id IS NOT NULL;
CREATE INDEX ouvrages_particuliers_digue_id_idx ON ouvrages_particuliers (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX ouvrages_particuliers_site_terrestre_id_idx ON ouvrages_particuliers (site_terrestre_id) WHERE site_terrestre_id IS NOT NULL;
CREATE INDEX ouvrages_particuliers_type_id_idx ON ouvrages_particuliers (type_id) WHERE type_id IS NOT NULL;
CREATE INDEX parties_physiques_ah_ouvrage_id_idx ON parties_physiques (ah_ouvrage_id) WHERE ah_ouvrage_id IS NOT NULL;
CREATE INDEX parties_physiques_ah_section_id_idx ON parties_physiques (ah_section_id) WHERE ah_section_id IS NOT NULL;
CREATE INDEX parties_physiques_cote_id_idx ON parties_physiques (cote_id) WHERE cote_id IS NOT NULL;
CREATE INDEX parties_physiques_digue_id_idx ON parties_physiques (digue_id);
CREATE INDEX parties_physiques_source_id_idx ON parties_physiques (source_id) WHERE source_id IS NOT NULL;
CREATE INDEX parties_physiques_type_partie_id_idx ON parties_physiques (type_partie_id);
CREATE INDEX photos_observation_id_idx ON photos (observation_id, ordre, id);
CREATE INDEX photos_prestation_id_idx ON photos (prestation_id, ordre, id);
CREATE INDEX prestations_ah_ouvrage_id_idx ON prestations (ah_ouvrage_id);
CREATE INDEX prestations_ah_section_id_idx ON prestations (ah_section_id);
CREATE INDEX prestations_ah_stockage_id_idx ON prestations (ah_stockage_id);
CREATE INDEX prestations_cheminement_id_idx ON prestations (cheminement_id) WHERE (cheminement_id IS NOT NULL);
CREATE INDEX prestations_cours_eau_id_idx ON prestations (cours_eau_id);
CREATE INDEX prestations_digue_id_idx ON prestations (digue_id);
CREATE INDEX prestations_equipement_mesure_id_idx ON prestations (equipement_mesure_id) WHERE equipement_mesure_id IS NOT NULL;
CREATE INDEX prestations_ouvrage_hydraulique_id_idx ON prestations (ouvrage_hydraulique_id) WHERE ouvrage_hydraulique_id IS NOT NULL;
CREATE INDEX prestations_ouvrage_particulier_id_idx ON prestations (ouvrage_particulier_id) WHERE ouvrage_particulier_id IS NOT NULL;
CREATE INDEX prestations_partie_physique_id_idx ON prestations (partie_physique_id) WHERE (partie_physique_id IS NOT NULL);
CREATE INDEX prestations_prestataire_idx ON prestations (prestataire_id);
CREATE INDEX prestations_site_terrestre_id_idx ON prestations (site_terrestre_id);
CREATE INDEX prestations_statut_idx ON prestations (statut_id);
CREATE INDEX prestations_structure_id_idx ON prestations (structure_id) WHERE structure_id IS NOT NULL;
CREATE INDEX prestations_technicien_idx ON prestations (technicien_id);
CREATE INDEX prestations_type_idx ON prestations (type_prestation_id);
CREATE INDEX prestations_vegetation_id_idx ON prestations (vegetation_id) WHERE (vegetation_id IS NOT NULL);
CREATE INDEX structures_constitutives_ah_ouvrage_id_idx ON structures_constitutives (ah_ouvrage_id) WHERE ah_ouvrage_id IS NOT NULL;
CREATE INDEX structures_constitutives_ah_section_id_idx ON structures_constitutives (ah_section_id) WHERE ah_section_id IS NOT NULL;
CREATE INDEX structures_constitutives_ah_stockage_id_idx ON structures_constitutives (ah_stockage_id) WHERE ah_stockage_id IS NOT NULL;
CREATE INDEX structures_constitutives_cote_id_idx ON structures_constitutives (cote_id) WHERE cote_id IS NOT NULL;
CREATE INDEX structures_constitutives_digue_id_idx ON structures_constitutives (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX structures_constitutives_fonction_id_idx ON structures_constitutives (fonction_id) WHERE fonction_id IS NOT NULL;
CREATE INDEX structures_constitutives_materiau_id_idx ON structures_constitutives (materiau_id) WHERE materiau_id IS NOT NULL;
CREATE INDEX structures_constitutives_position_id_idx ON structures_constitutives (position_id) WHERE position_id IS NOT NULL;
CREATE INDEX structures_constitutives_source_id_idx ON structures_constitutives (source_id) WHERE source_id IS NOT NULL;
CREATE INDEX structures_constitutives_type_structure_id_idx ON structures_constitutives (type_structure_id);
CREATE INDEX vegetation_ah_ouvrage_id_idx ON vegetation (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);
CREATE INDEX vegetation_ah_section_id_idx ON vegetation (ah_section_id) WHERE (ah_section_id IS NOT NULL);
CREATE INDEX vegetation_ah_stockage_id_idx ON vegetation (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);
CREATE INDEX vegetation_digue_id_idx ON vegetation (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX vegetation_famille_vegetation_idx ON vegetation (famille_vegetation);
CREATE INDEX vegetation_site_terrestre_id_idx ON vegetation (site_terrestre_id) WHERE (site_terrestre_id IS NOT NULL);

-- Support technique commun aux contrôles et clichés hydrographiques.
CREATE VIEW _axes AS
SELECT id, designation, geom, ST_GeometryN(geom,1) AS ligne,
       coalesce(direction=1 AND valide=1 AND ST_IsSimple(ST_GeometryN(geom,1))=1
           AND ST_IsClosed(ST_GeometryN(geom,1))=0 AND ST_Length(geom)>0,0) AS admissible
FROM cours_eau;

CREATE VIEW prestations_carte AS
SELECT * FROM prestations;

CREATE VIEW prestations_fiches AS
SELECT
    p.id,
    p.designation,
    tp.libelle AS type_prestation,
    pr.nom AS prestataire,
    s.libelle AS statut,
    NULLIF(trim(coalesce(trim(t.prenom),'') || ' ' || coalesce(trim(t.nom),'')), '') AS technicien,
    p.date_debut,
    p.date_fin,
    p.quantite,
    p.unite,
    p.description,
    p.type_prestation_id,
    p.prestataire_id,
    p.statut_id,
    p.technicien_id,
    p.date_modification,
    p.cree_le,
    p.cree_par,
    p.type_geometrie,
    p.type_geometrie_postgis,
    p.longueur_m,
    p.surface_m2,
    p.surface_ha,
    p.modifie_par,
    p.cote_id,
    p.position_id,
    p.rive_id,
    p.cours_eau_id, p.digue_id, p.ah_stockage_id, p.ah_ouvrage_id, p.site_terrestre_id, p.partie_physique_id, p.structure_id, p.ouvrage_particulier_id,
    p.ouvrage_hydraulique_id, p.equipement_mesure_id, p.capture_le, p.cheminement_id, p.vegetation_id,
    p.nombre_points,
    p.origine_mesures,
    p.ah_section_id
FROM prestations AS p
JOIN types_prestations AS tp ON tp.id = p.type_prestation_id
JOIN prestataires AS pr ON pr.id = p.prestataire_id
JOIN statuts_prestations AS s ON s.id = p.statut_id
JOIN techniciens AS t ON t.id = p.technicien_id;

CREATE VIEW v_ah_surfaces AS
SELECT ah_id, surface_m2, surface_m2/10000.0 AS surface_ha, surface_m2/1000000.0 AS surface_km2
FROM (
    SELECT a.id AS ah_id, coalesce(sum(s.surface_m2),0.0) AS surface_m2
    FROM ah a LEFT JOIN ah_stockage s ON s.ah_id=a.id GROUP BY a.id
);

CREATE VIEW v_liens_patrimoine (parent_famille, parent_id, famille, objet_id) AS
SELECT 'systemes', systeme_endiguement_id, 'digues', id FROM digues WHERE systeme_endiguement_id IS NOT NULL
UNION ALL
SELECT 'ah', ah_id, 'ah_sections', id FROM ah_sections WHERE ah_id IS NOT NULL
UNION ALL
SELECT 'ah', ah_id, 'ah_ouvrage', id FROM ah_ouvrage WHERE ah_id IS NOT NULL
UNION ALL
SELECT 'ah', ah_id, 'ah_stockage', id FROM ah_stockage WHERE ah_id IS NOT NULL
UNION ALL
SELECT 'sites_terrestres', site_terrestre_id, 'ouvrages_particuliers', id FROM ouvrages_particuliers WHERE site_terrestre_id IS NOT NULL
UNION ALL
SELECT 'sites_terrestres', site_terrestre_id, 'cheminements', id FROM cheminements WHERE site_terrestre_id IS NOT NULL
UNION ALL
SELECT 'sites_terrestres', site_terrestre_id, 'vegetation', id FROM vegetation WHERE site_terrestre_id IS NOT NULL
UNION ALL
SELECT 'sites_terrestres', site_terrestre_id, 'desordres', id FROM desordres WHERE site_terrestre_id IS NOT NULL
UNION ALL
SELECT 'sites_terrestres', site_terrestre_id, 'observations', id FROM observations WHERE site_terrestre_id IS NOT NULL
UNION ALL
SELECT 'sites_terrestres', site_terrestre_id, 'prestations', id FROM prestations WHERE site_terrestre_id IS NOT NULL
UNION ALL
SELECT 'cours_eau', cours_eau_id, 'prestations', id FROM prestations WHERE cours_eau_id IS NOT NULL
UNION ALL
SELECT 'observations', observation_id, 'photos', id FROM photos WHERE observation_id IS NOT NULL
UNION ALL SELECT 'prestations', prestation_id, 'photos', id FROM photos WHERE prestation_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'troncons_virtuels', id FROM troncons_virtuels WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'parties_physiques', id FROM parties_physiques WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'parties_physiques', id FROM parties_physiques WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'parties_physiques', id FROM parties_physiques WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'structures_constitutives', id FROM structures_constitutives WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'structures_constitutives', id FROM structures_constitutives WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'structures_constitutives', id FROM structures_constitutives WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'structures_constitutives', id FROM structures_constitutives WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'ouvrages_hydrauliques', id FROM ouvrages_hydrauliques WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'ouvrages_hydrauliques', id FROM ouvrages_hydrauliques WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'ouvrages_hydrauliques', id FROM ouvrages_hydrauliques WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'ouvrages_hydrauliques', id FROM ouvrages_hydrauliques WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'ouvrages_particuliers', id FROM ouvrages_particuliers WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'ouvrages_particuliers', id FROM ouvrages_particuliers WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'ouvrages_particuliers', id FROM ouvrages_particuliers WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'ouvrages_particuliers', id FROM ouvrages_particuliers WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'equipements_mesure', id FROM equipements_mesure WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'equipements_mesure', id FROM equipements_mesure WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'equipements_mesure', id FROM equipements_mesure WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'equipements_mesure', id FROM equipements_mesure WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'cheminements', id FROM cheminements WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'cheminements', id FROM cheminements WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'cheminements', id FROM cheminements WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'cheminements', id FROM cheminements WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'vegetation', id FROM vegetation WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'vegetation', id FROM vegetation WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'vegetation', id FROM vegetation WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'vegetation', id FROM vegetation WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'structures_constitutives', structure_id, 'desordres', id FROM desordres WHERE structure_id IS NOT NULL
UNION ALL
SELECT 'vegetation', vegetation_id, 'desordres', id FROM desordres WHERE vegetation_id IS NOT NULL
UNION ALL
SELECT 'cheminements', cheminement_id, 'desordres', id FROM desordres WHERE cheminement_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'desordres', id FROM desordres WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'desordres', id FROM desordres WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'desordres', id FROM desordres WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'desordres', id FROM desordres WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'parties_physiques', partie_physique_id, 'desordres', id FROM desordres WHERE partie_physique_id IS NOT NULL
UNION ALL
SELECT 'ouvrages_particuliers', ouvrage_particulier_id, 'desordres', id FROM desordres WHERE ouvrage_particulier_id IS NOT NULL
UNION ALL
SELECT 'ouvrages_hydrauliques', ouvrage_hydraulique_id, 'desordres', id FROM desordres WHERE ouvrage_hydraulique_id IS NOT NULL
UNION ALL
SELECT 'equipements_mesure', equipement_mesure_id, 'desordres', id FROM desordres WHERE equipement_mesure_id IS NOT NULL
UNION ALL
SELECT 'structures_constitutives', structure_id, 'observations', id FROM observations WHERE structure_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'observations', id FROM observations WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'observations', id FROM observations WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'observations', id FROM observations WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'observations', id FROM observations WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'ouvrages_particuliers', ouvrage_particulier_id, 'observations', id FROM observations WHERE ouvrage_particulier_id IS NOT NULL
UNION ALL
SELECT 'vegetation', vegetation_id, 'observations', id FROM observations WHERE vegetation_id IS NOT NULL
UNION ALL
SELECT 'cheminements', cheminement_id, 'observations', id FROM observations WHERE cheminement_id IS NOT NULL
UNION ALL
SELECT 'equipements_mesure', equipement_mesure_id, 'observations', id FROM observations WHERE equipement_mesure_id IS NOT NULL
UNION ALL
SELECT 'ouvrages_hydrauliques', ouvrage_hydraulique_id, 'observations', id FROM observations WHERE ouvrage_hydraulique_id IS NOT NULL
UNION ALL
SELECT 'parties_physiques', partie_physique_id, 'observations', id FROM observations WHERE partie_physique_id IS NOT NULL
UNION ALL
SELECT 'desordres', desordre_id, 'observations', id FROM observations WHERE desordre_id IS NOT NULL
UNION ALL
SELECT 'equipements_mesure', equipement_mesure_id, 'prestations', id FROM prestations WHERE equipement_mesure_id IS NOT NULL
UNION ALL
SELECT 'ouvrages_hydrauliques', ouvrage_hydraulique_id, 'prestations', id FROM prestations WHERE ouvrage_hydraulique_id IS NOT NULL
UNION ALL
SELECT 'ouvrages_particuliers', ouvrage_particulier_id, 'prestations', id FROM prestations WHERE ouvrage_particulier_id IS NOT NULL
UNION ALL
SELECT 'structures_constitutives', structure_id, 'prestations', id FROM prestations WHERE structure_id IS NOT NULL
UNION ALL
SELECT 'ah_sections', ah_section_id, 'prestations', id FROM prestations WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'vegetation', vegetation_id, 'prestations', id FROM prestations WHERE vegetation_id IS NOT NULL
UNION ALL
SELECT 'cheminements', cheminement_id, 'prestations', id FROM prestations WHERE cheminement_id IS NOT NULL
UNION ALL
SELECT 'parties_physiques', partie_physique_id, 'prestations', id FROM prestations WHERE partie_physique_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'prestations', id FROM prestations WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'prestations', id FROM prestations WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'prestations', id FROM prestations WHERE digue_id IS NOT NULL;

CREATE VIEW v_patrimoine_administratif AS
WITH RECURSIVE membres(unite, unite_id, composante, composante_id, famille, objet_id) AS (
    SELECT parent_famille, parent_id, famille, objet_id, famille, objet_id
    FROM v_liens_patrimoine WHERE parent_famille IN ('systemes', 'ah')
    UNION
    SELECT m.unite, m.unite_id, m.composante, m.composante_id, l.famille, l.objet_id
    FROM membres m JOIN v_liens_patrimoine l
      ON l.parent_famille=m.famille AND l.parent_id=m.objet_id
    WHERE l.famille <> 'photos'
)
SELECT * FROM membres;

CREATE VIEW v_objets_patrimoine (famille, objet_id, designation) AS
SELECT 'systemes', id, coalesce(nullif(trim(designation),''),'Système d’endiguement') FROM systemes
UNION ALL SELECT 'ah', id, coalesce(nullif(trim(designation),''),'Aménagement hydraulique') FROM ah
UNION ALL SELECT 'sites_terrestres', id, coalesce(nullif(trim(designation),''),'Site terrestre') FROM sites_terrestres
UNION ALL SELECT 'cours_eau', id, designation FROM cours_eau
UNION ALL SELECT 'digues', id, designation FROM digues
UNION ALL SELECT 'troncons_virtuels', id, coalesce(nullif(trim(designation),''),printf('Tronçon %.2f – %.2f m',debut_m,fin_m)) FROM troncons_virtuels
UNION ALL SELECT 'ah_sections', id, coalesce(nullif(trim(designation),''),'Section ' || substr(id,1,8)) FROM ah_sections
UNION ALL SELECT 'ah_ouvrage', id, coalesce(nullif(trim(designation),''),'Ouvrage AH') FROM ah_ouvrage
UNION ALL SELECT 'ah_stockage', id, coalesce(nullif(trim(designation),''),'Stockage AH') FROM ah_stockage
UNION ALL SELECT 'parties_physiques', id, coalesce(nullif(trim(designation),''),'Partie physique') FROM parties_physiques
UNION ALL SELECT 'structures_constitutives', id, coalesce(nullif(trim(designation),''),'Structure constitutive') FROM structures_constitutives
UNION ALL SELECT 'ouvrages_hydrauliques', id, coalesce(nullif(trim(designation),''),'Ouvrage hydraulique') FROM ouvrages_hydrauliques
UNION ALL SELECT 'ouvrages_particuliers', id, coalesce(nullif(trim(designation),''),'Ouvrage particulier') FROM ouvrages_particuliers
UNION ALL SELECT 'equipements_mesure', id, coalesce(nullif(trim(designation),''),'Équipement de mesure') FROM equipements_mesure
UNION ALL SELECT 'cheminements', id, coalesce(nullif(trim(designation),''),'Cheminement') FROM cheminements
UNION ALL SELECT 'vegetation', id, coalesce(nullif(trim(designation),''),'Végétation') FROM vegetation
UNION ALL SELECT 'prestations', id, coalesce(nullif(trim(designation),''),'Prestation') FROM prestations
UNION ALL SELECT 'desordres', id, coalesce(nullif(trim(designation),''),'Désordre') FROM desordres
UNION ALL SELECT 'observations', id, coalesce(nullif(trim(designation),''),'Observation du ' || date_observation) FROM observations
UNION ALL SELECT 'photos', id, coalesce(nullif(trim(designation),''),nullif(trim(storage_key),''),'Photographie') FROM photos;

CREATE VIEW v_references_photographiques (famille, objet_id, emplacement, chemin, commentaire) AS
SELECT 'photos', id, ordre, storage_key, commentaire FROM photos WHERE nullif(trim(storage_key),'') IS NOT NULL;

CREATE VIEW prestations__ah AS
SELECT substr(h,1,8)||'-'||substr(h,9,4)||'-'||substr(h,13,4)||'-'||substr(h,17,4)||'-'||substr(h,21) AS id, prestation_id, ah_id
FROM (
    SELECT MD5Checksum('prestations__ah:' || objet_id || ':' || unite_id) AS h,
           objet_id AS prestation_id, unite_id AS ah_id
    FROM v_patrimoine_administratif WHERE unite='ah' AND famille='prestations'
);

CREATE VIEW prestations__sites_terrestres AS
SELECT substr(h,1,8)||'-'||substr(h,9,4)||'-'||substr(h,13,4)||'-'||substr(h,17,4)||'-'||substr(h,21) AS id, prestation_id, site_terrestre_id
FROM (
SELECT MD5Checksum('prestations__sites_terrestres:' || links.prestation_id || ':' || links.site_terrestre_id) AS h,
       links.prestation_id, links.site_terrestre_id
FROM (
    SELECT id AS prestation_id, site_terrestre_id FROM prestations WHERE site_terrestre_id IS NOT NULL
    UNION ALL
    SELECT p.id, enfant.site_terrestre_id FROM prestations p
    JOIN ouvrages_particuliers enfant ON enfant.id=p.ouvrage_particulier_id WHERE enfant.site_terrestre_id IS NOT NULL
    UNION ALL
    SELECT p.id, enfant.site_terrestre_id FROM prestations p
    JOIN cheminements enfant ON enfant.id=p.cheminement_id WHERE enfant.site_terrestre_id IS NOT NULL
    UNION ALL
    SELECT p.id, enfant.site_terrestre_id FROM prestations p
    JOIN vegetation enfant ON enfant.id=p.vegetation_id WHERE enfant.site_terrestre_id IS NOT NULL
) AS links
);

-- Mesures de la seule emprise enregistrée.
CREATE VIEW _mesures AS
WITH support AS (SELECT id, geom, GeometryType(geom) AS type FROM prestations)
SELECT id,
    CASE WHEN type IN ('POINT','MULTIPOINT') THEN ST_NPoints(geom) END AS nombre_points,
    CASE WHEN type IN ('LINESTRING','MULTILINESTRING') THEN ST_Length(geom) END AS longueur_m,
    CASE WHEN type IN ('POLYGON','MULTIPOLYGON') THEN ST_Area(geom) END AS surface_m2,
    CASE WHEN type IN ('POINT','MULTIPOINT') THEN 'Point'
         WHEN type IN ('LINESTRING','MULTILINESTRING') THEN 'Ligne'
         WHEN type IN ('POLYGON','MULTIPOLYGON') THEN 'Polygone' END AS type_geometrie,
    CASE type WHEN 'POINT' THEN 'ST_Point' WHEN 'MULTIPOINT' THEN 'ST_MultiPoint'
        WHEN 'LINESTRING' THEN 'ST_LineString' WHEN 'MULTILINESTRING' THEN 'ST_MultiLineString'
        WHEN 'POLYGON' THEN 'ST_Polygon' WHEN 'MULTIPOLYGON' THEN 'ST_MultiPolygon'
        WHEN 'GEOMETRYCOLLECTION' THEN 'ST_GeometryCollection' END AS type_geometrie_postgis
FROM support;

-- Projections de lecture du projet QGIS. Les FID reprennent les ROWID des
-- tables sources. Les UUID restent seuls utilisés par les relations métier.
-- Le catalogue SpatiaLite déduit le type d’une vue d’une colonne enregistrée.
-- Ces colonnes techniques restent vides et sans R-tree, y compris si une
-- famille ou une dimension ne contient encore aucune entité.
CREATE TABLE _qgis_types (
    points BLOB,
    lignes BLOB,
    polygones BLOB,
    CHECK (0)
) STRICT;

SELECT RecoverGeometryColumn('_qgis_types','points',/*storage_srid*/2154,'MULTIPOINT','XY');

SELECT RecoverGeometryColumn('_qgis_types','lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');

SELECT RecoverGeometryColumn('_qgis_types','polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');

CREATE VIEW qgis_prestations_fiches AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_fiches v JOIN prestations p ON p.id=v.id;

CREATE VIEW qgis_prestations__ah AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations__ah v JOIN prestations p ON p.id=v.prestation_id;

CREATE VIEW qgis_prestations__sites_terrestres AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations__sites_terrestres v JOIN prestations p ON p.id=v.prestation_id;

CREATE VIEW qgis_prestations_carte_points AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_carte v JOIN prestations p ON p.id=v.id
WHERE ST_Dimension(v.geom)=0;

CREATE VIEW qgis_prestations_carte_lignes AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_carte v JOIN prestations p ON p.id=v.id
WHERE ST_Dimension(v.geom)=1;

CREATE VIEW qgis_prestations_carte_polygones AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_carte v JOIN prestations p ON p.id=v.id
WHERE ST_Dimension(v.geom)=2;

INSERT INTO views_geometry_columns VALUES
('qgis_prestations_carte_points','geom','qgis_fid','_qgis_types','points',1),
('qgis_prestations_carte_lignes','geom','qgis_fid','_qgis_types','lignes',1),
('qgis_prestations_carte_polygones','geom','qgis_fid','_qgis_types','polygones',1);

INSERT INTO prestations_categorie (id, libelle, ordre) VALUES
    ('4946680e-3547-5f25-8508-2929a7f7a79e', 'Entretien manuel', 2),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'Génie écologique', 3),
    ('ae1b972a-e127-5216-9660-7c66583eb893', 'Plantations', 4),
    ('cf2572fb-9365-5ac5-bdf4-0d66581d9aaa', 'Entretien mécanique', 1);
INSERT INTO types_prestations (categorie_id, id, code, libelle, actif, cree_le) VALUES
    ('cf2572fb-9365-5ac5-bdf4-0d66581d9aaa', '272003ca-7006-5f4b-b5ac-f6d84281a3e2', 'CURAGE', 'Curage', true, NULL),
    ('4946680e-3547-5f25-8508-2929a7f7a79e', '6d6fa494-e36e-5ba5-bc50-dbf256d4fc7d', 'ELAGAGE', 'Élagage', true, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'aae7d72e-377e-5cd8-a0fb-326d7bd03c5a', 'SUIVI', 'Suivi de milieu', true, NULL),
    ('cf2572fb-9365-5ac5-bdf4-0d66581d9aaa', 'b6ea0cbd-54ef-5bb8-9cc4-42af05fe876e', 'FAUCHE', 'Fauche', true, NULL),
    ('4946680e-3547-5f25-8508-2929a7f7a79e', 'cf98e704-4949-54b9-aa02-b65b55e8b83d', 'EMBACLES', 'Retrait d’embâcles', true, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'd2fa2842-9125-5f4a-ad3f-0adffead207c', 'ETUDE', 'Étude', true, NULL),
    ('cf2572fb-9365-5ac5-bdf4-0d66581d9aaa', 'd8737de6-7a5e-5892-afc4-b51f5e882e26', 'DEBROUSSAILLAGE', 'Débroussaillage', true, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'da65d85b-ecf1-5481-bd2a-a47cf9b14544', 'RESTAURATION', 'Restauration écologique', true, NULL),
    ('ae1b972a-e127-5216-9660-7c66583eb893', 'e2659d31-52c3-5f87-884e-56eedd7e1ee9', 'PLANTATION', 'Plantation', true, NULL);
INSERT INTO statuts_prestations (id, code, libelle, cree_le) VALUES
    ('58554fd0-fcc2-45b6-aa19-cc4a897af3fb', 'PLANIFIE', 'Planifié', NULL),
    ('9ee713ca-13a1-4358-b5d8-fa79627fc256', 'EN_COURS', 'En cours', NULL),
    ('421801d8-30be-4a5a-8e18-cb2b9ac0ea37', 'TERMINE', 'Terminé', NULL),
    ('fdd48590-aace-4693-946e-80c1f4d8693f', 'ANNULE', 'Annulé', NULL);
INSERT INTO categories_desordre (id, libelle, abrege, designation) VALUES
    ('RefCategorieDesordre:1', 'Érosion externe', 'ERX', '1'),
    ('RefCategorieDesordre:2', 'Érosion interne', 'ERI', '2'),
    ('RefCategorieDesordre:3', 'Désordre affectant la structure', 'DAF', '3'),
    ('RefCategorieDesordre:4', 'Brèche', 'BRE', '4'),
    ('RefCategorieDesordre:5', 'Conditions d''entretien de la digue, détérioration des équipements, activités illégales, gêne à la gestion', 'ENT', '5'),
    ('RefCategorieDesordre:6', 'Autre', 'AUT', '6'),
    ('RefCategorieDesordre:7', 'Défaut sur dispositif de protection', 'DDP', '7');
INSERT INTO cotes (id, designation, abrege, libelle) VALUES
    ('RefCote:1', '1', 'EAU', 'Côté eau'),
    ('RefCote:2', '2', 'TER', 'Côté terre'),
    ('RefCote:5', '5', 'DEU', 'Les deux côtés'),
    ('RefCote:99', '99', 'IND', 'Indéfini');
INSERT INTO fonctions_structure (id, code, libelle, designation) VALUES
    ('RefFonction:1', NULL, 'Drainage', '1'),
    ('RefFonction:2', NULL, 'Protection', '2'),
    ('RefFonction:3', NULL, 'Etanchéité', '3'),
    ('RefFonction:4', NULL, 'Protection contre l''érosion interne', '4'),
    ('RefFonction:5', NULL, 'Anti-fouisseur', '5'),
    ('RefFonction:6', NULL, 'Stabilité d''ensemble', '6'),
    ('RefFonction:7', NULL, 'Dispositif de revanche', '7'),
    ('RefFonction:8', NULL, 'Fondation', '8'),
    ('RefFonction:9', NULL, 'Parafouille', '9'),
    ('RefFonction:10', NULL, 'Filtration', '10'),
    ('RefFonction:11', NULL, 'Accès/gestion', '11'),
    ('RefFonction:99', NULL, 'Indéfini', '99');
INSERT INTO materiaux_structure (id, code, libelle, designation) VALUES
    ('RefMateriau:1', 'TEV', 'Terre végétale', '1'),
    ('RefMateriau:10', 'REM', 'Remblai', '10'),
    ('RefMateriau:15', 'TVB', 'Tout-venant', '15'),
    ('RefMateriau:16', 'CON', 'Concassé', '16'),
    ('RefMateriau:17', 'DEC', 'Déchets de carrière', '17'),
    ('RefMateriau:22', 'SAB', 'Sable', '22'),
    ('RefMateriau:23', 'LIM', 'Limon', '23'),
    ('RefMateriau:29', 'GAL', 'Galets', '29'),
    ('RefMateriau:34', 'SCH', 'Schiste', '34'),
    ('RefMateriau:39', 'ARG', 'Argile', '39'),
    ('RefMateriau:3', 'PMA', 'Pierres maçonnées', '3'),
    ('RefMateriau:4', 'PSE', 'Pierres sèches', '4'),
    ('ROC', 'ROC', 'Roche', NULL),
    ('RefMateriau:13', 'ROB', 'Roche bétonnée', '13'),
    ('RefMateriau:21', 'PAV', 'Pavés', '21'),
    ('RefMateriau:5', 'BET', 'Béton', '5'),
    ('RefMateriau:6', 'BOI', 'Bois', '6'),
    ('RefMateriau:8', 'ACI', 'Acier', '8'),
    ('RefMateriau:9', 'ENB', 'Enrobé', '9'),
    ('RefMateriau:26', 'GOM', 'Géomembrane', '26'),
    ('RefMateriau:27', 'GEO', 'Géotextile', '27'),
    ('RefMateriau:31', 'FRA', 'Fraisat recyclé', '31'),
    ('RefMateriau:35', 'BEC', 'Bentonite-ciment', '35'),
    ('RefMateriau:7', 'VET', 'Végétalisé', '7'),
    ('RefMateriau:99', 'IND', 'Indéfini', '99');
INSERT INTO types_structure (id, code, libelle, designation) VALUES
    ('RefNature:2', 'RVT', 'Revêtement', '2'),
    ('RefNature:3', 'PAL', 'Palplanches', '3'),
    ('RefNature:4', 'PIX', 'Pieux', '4'),
    ('RefNature:6', 'MUR', 'Mur de soutènement', '6'),
    ('RefNature:8', 'GAB', 'Gabions', '8'),
    ('RefNature:9', 'ENR', 'Enrochement', '9'),
    ('RefNature:10', 'OUP', 'Ouvrage parafouille', '10'),
    ('RefNature:16', 'PER', 'Perré', '16'),
    ('RefNature:18', 'PAR', 'Paroi étanche', '18'),
    ('RefNature:12', 'FOM', 'Fondation meuble', '12'),
    ('RefNature:13', 'FOR', 'Fondation rocheuse', '13'),
    ('RefNature:99', 'IND', 'Indéfini', '99');
INSERT INTO positions (id, designation, abrege, libelle) VALUES
    ('RefPosition:11', '11', 'BER', 'Berge'),
    ('RefPosition:6', '6', 'TAL', 'Talus'),
    ('RefPosition:8', '8', 'CRE', 'Crête'),
    ('RefPosition:16', '16', 'RIS', 'Risberme'),
    ('RefPosition:10', '10', 'FRB', 'Franc-bord'),
    ('RefPosition:17', '17', 'LIT', 'Lit'),
    ('RefPosition:7', '7', 'PLU', 'Plusieurs parties'),
    ('RefPosition:99', '99', 'IND', 'Indéfini');
INSERT INTO rives (id, designation, abrege, libelle) VALUES
    ('RefRive:1', '1', NULL, 'Gauche'),
    ('RefRive:2', '2', NULL, 'Droite'),
    ('RefRive:3', '3', NULL, 'Les deux'),
    ('RefRive:99', '99', NULL, 'Indéfini');
INSERT INTO sources_information (id, designation, abrege, libelle) VALUES
    ('RefSource:0', '0', 'NOB', 'Non observable'),
    ('RefSource:1', '1', 'DED', 'Déduction de l''observateur sur le terrain'),
    ('RefSource:2', '2', 'DOC', 'Document externe - archives'),
    ('RefSource:3', '3', 'TEM', 'Témoignage externe'),
    ('RefSource:4', '4', 'VUO', 'Vu sur le terrain par l''observateur'),
    ('RefSource:99', '99', 'IND', 'Indéfini');
INSERT INTO suites_apporter (id, designation, abrege, libelle) VALUES
    ('RefSuiteApporter:1', '1', 'AUC', 'Aucune'),
    ('RefSuiteApporter:2', '2', 'SUR', 'Surveillance'),
    ('RefSuiteApporter:3', '3', 'ENT', 'Entretien'),
    ('RefSuiteApporter:4', '4', 'ETU', 'Etudes'),
    ('RefSuiteApporter:5', '5', 'TRA', 'Travaux'),
    ('RefSuiteApporter:6', '6', 'ARH', 'Archivé'),
    ('RefSuiteApporter:7', '7', 'PRI', 'Prioritaire'),
    ('RefSuiteApporter:8', '8', 'CST', 'Constat');
INSERT INTO types_desordre (id, categorie_id, libelle, abrege, designation) VALUES
    ('RefTypeDesordre:1', 'RefCategorieDesordre:1', 'Erosion longitudinale diverse, autre que celle due au cours d''eau', 'ERD', '1'),
    ('RefTypeDesordre:2', 'RefCategorieDesordre:3', 'Fissure dans le terrain ou sur une structure rigide', 'FIS', '2'),
    ('RefTypeDesordre:3', 'RefCategorieDesordre:2', 'Fontis, indice d''activité karstique (infiltration)', 'FON', '3'),
    ('RefTypeDesordre:4', 'RefCategorieDesordre:3', 'Affaissement, glissement, tassement, tout indice de mouvement du terrain ou d''une structure rigide', 'MVT', '4'),
    ('RefTypeDesordre:5', 'RefCategorieDesordre:1', 'Piétinements d''animaux sur la digue', 'PIE', '5'),
    ('RefTypeDesordre:6', 'RefCategorieDesordre:1', 'Indice de ravinement sur talus ou plateforme (a priori dans le sens transversal)', 'RAV', '6'),
    ('RefTypeDesordre:7', 'RefCategorieDesordre:3', 'Débouché de TERrier ou galerie d''animaux fouisseurs', 'TRR', '7'),
    ('RefTypeDesordre:8', 'RefCategorieDesordre:3', 'Présence de Végétation dangereuse (arbustive et/ou arborescente, ou de souches) ', 'VED', '8'),
    ('RefTypeDesordre:9', 'RefCategorieDesordre:6', 'Dépression, étang, zone d''emprunt (au delà du pied de digue)', 'DEP', '9'),
    ('RefTypeDesordre:10', 'RefCategorieDesordre:2', 'Indice de fuite (ex: zone humide, laisse de fuite)', 'IFU', '10'),
    ('RefTypeDesordre:11', 'RefCategorieDesordre:1', 'Erosion (longitudinale) due au fleuve', 'ERF', '11'),
    ('RefTypeDesordre:12', 'RefCategorieDesordre:3', 'Rupture de réseaux', 'RUP', '12'),
    ('RefTypeDesordre:13', 'RefCategorieDesordre:3', 'Crête bombée (redant)', 'CEB', '13'),
    ('RefTypeDesordre:14', 'RefCategorieDesordre:3', 'Point bas', 'PTB', '14'),
    ('RefTypeDesordre:15', 'RefCategorieDesordre:7', 'Altération des pierres ou du béton d''un ouvrage de maçonnerie, corrosion d''un ouvrage métallique', 'ALT', '15'),
    ('RefTypeDesordre:16', 'RefCategorieDesordre:7', 'Décollement, dissociation, mauvais contact entre deux éléments d''ouvrage de nature différente', 'DEC', '16'),
    ('RefTypeDesordre:17', 'RefCategorieDesordre:7', 'Déjointement, pierres enlevées sur maçonnerie', 'DEJ', '17'),
    ('RefTypeDesordre:18', 'RefCategorieDesordre:3', 'Déstructuration d''un ouvrage (effondrement, démantèlement...)', 'DES', '18'),
    ('RefTypeDesordre:19', 'RefCategorieDesordre:5', 'Prélèvement de matériau de la digue', 'PRV', '19'),
    ('RefTypeDesordre:20', 'RefCategorieDesordre:5', 'Tête de piézomètre découverte ou observée lors de la visite', 'PZO', '20'),
    ('RefTypeDesordre:21', 'RefCategorieDesordre:6', 'Sondage (en principe à la tarière manuelle) effectué dans la digue au cours de la visite', 'SDG', '21'),
    ('RefTypeDesordre:22', 'RefCategorieDesordre:1', 'Surverse directe', 'SUD', '22'),
    ('RefTypeDesordre:23', 'RefCategorieDesordre:1', 'Surverse par retour', 'SUR', '23'),
    ('RefTypeDesordre:24', 'RefCategorieDesordre:4', 'Brèche par renard direct', 'BRD', '24'),
    ('RefTypeDesordre:25', 'RefCategorieDesordre:4', 'Brèche par renard en retour', 'BRR', '25'),
    ('RefTypeDesordre:26', 'RefCategorieDesordre:4', 'Brèche par surverse directe', 'BSD', '26'),
    ('RefTypeDesordre:27', 'RefCategorieDesordre:4', 'Brèche par surverse en retour', 'BSR', '27'),
    ('RefTypeDesordre:28', 'RefCategorieDesordre:5', 'Dépôt sauvage', 'DSA', '28'),
    ('RefTypeDesordre:29', 'RefCategorieDesordre:3', 'Renard Hydraulique', 'RDH', '29'),
    ('RefTypeDesordre:30', 'RefCategorieDesordre:3', 'Canalisation hors service', 'CHS', '30'),
    ('RefTypeDesordre:31', 'RefCategorieDesordre:4', 'Brèche par cause indéterminée', 'BRE', '31'),
    ('RefTypeDesordre:32', 'RefCategorieDesordre:3', 'Corps étranger affectant l''intégrité de la structure', 'COR', '32'),
    ('RefTypeDesordre:33', 'RefCategorieDesordre:4', 'Brèche provoquée', 'BPR', '33'),
    ('RefTypeDesordre:34', 'RefCategorieDesordre:4', 'Brèche par affouillement', 'BAF', '34'),
    ('RefTypeDesordre:35', 'RefCategorieDesordre:3', 'Arrachement d''une partie de la digue lié à une chute d''arbre', 'ARR', '35'),
    ('RefTypeDesordre:36', 'RefCategorieDesordre:5', 'Passage sauvage d''engins motorisés', 'PAS', '36'),
    ('RefTypeDesordre:37', 'RefCategorieDesordre:2', 'Fossé en pied de digue', 'FOS', '37'),
    ('RefTypeDesordre:38', 'RefCategorieDesordre:5', 'Vandalisme sur ouvrage de voirie', 'VAN', '38'),
    ('RefTypeDesordre:39', 'RefCategorieDesordre:5', 'Borne manquante', 'BMQ', '39'),
    ('RefTypeDesordre:40', 'RefCategorieDesordre:5', 'Borne détériorée', 'BDT', '40'),
    ('RefTypeDesordre:41', 'RefCategorieDesordre:6', 'Inondation par refoulement', 'INR', '41'),
    ('RefTypeDesordre:42', 'RefCategorieDesordre:5', 'Clôture "sauvage"sur la digue', 'CLO', '42'),
    ('RefTypeDesordre:43', 'RefCategorieDesordre:5', 'Bâtiment encastré dans la digue', 'BAT', '43'),
    ('RefTypeDesordre:44', 'RefCategorieDesordre:3', 'Vide important entre blocs d''enrochement', 'VID', '44'),
    ('RefTypeDesordre:45', 'RefCategorieDesordre:3', 'Nid de poule', 'NID', '45'),
    ('RefTypeDesordre:46', 'RefCategorieDesordre:6', 'Canalisation traversante', 'CAT', '46'),
    ('RefTypeDesordre:47', 'RefCategorieDesordre:6', 'Canalisation longitudinale', 'CAL', '47'),
    ('RefTypeDesordre:48', 'RefCategorieDesordre:5', 'Labour', 'LAB', '48'),
    ('RefTypeDesordre:49', 'RefCategorieDesordre:5', 'Remblais non autorisé contre la digue', 'REM', '49'),
    ('RefTypeDesordre:50', 'RefCategorieDesordre:5', 'Présence de végétation gênante', 'VEG', '50'),
    ('RefTypeDesordre:51', 'RefCategorieDesordre:1', 'Piétinements anthropiques', 'PIT', '51'),
    ('RefTypeDesordre:52', 'RefCategorieDesordre:5', 'Escalier sauvage', 'ESS', '52'),
    ('RefTypeDesordre:53', 'RefCategorieDesordre:3', 'Souches', 'SOU', '53'),
    ('RefTypeDesordre:54', 'RefCategorieDesordre:5', 'Escalier maçonné dans la digue', 'ESC', '54'),
    ('RefTypeDesordre:55', 'RefCategorieDesordre:5', 'Mur de soutènement', 'MUR', '55'),
    ('RefTypeDesordre:56', 'RefCategorieDesordre:4', 'En limite de surverse', 'ELS', '56'),
    ('RefTypeDesordre:57', 'RefCategorieDesordre:1', 'Affouillement', 'AFF', '57'),
    ('RefTypeDesordre:58', 'RefCategorieDesordre:7', 'Anomalie sur matelas de gabions', 'AMG', '58'),
    ('RefTypeDesordre:59', 'RefCategorieDesordre:7', 'Enrochement gélif', 'ERG', '59'),
    ('RefTypeDesordre:60', 'RefCategorieDesordre:7', 'Anomalie sur géo-grille', 'AGG', '60'),
    ('RefTypeDesordre:61', 'RefCategorieDesordre:7', 'Anomalie sur matériaux drainant', 'AMD', '61'),
    ('RefTypeDesordre:62', 'RefCategorieDesordre:7', 'Anomalie sur couvert végétal', 'ACV', '62'),
    ('RefTypeDesordre:63', 'RefCategorieDesordre:4', 'Défaut de bouclage de la digue (lien avec structure adjacente inexistant...)', 'DBD', '63'),
    ('RefTypeDesordre:64', 'RefCategorieDesordre:5', 'Défaut d''entretien de la végétation', 'DEV', '64'),
    ('RefTypeDesordre:65', 'RefCategorieDesordre:6', 'Ouvrage hydraulique privé (morceaux de digues, merlon...)', 'OHP', '65'),
    ('RefTypeDesordre:66', 'RefCategorieDesordre:5', 'Absence/désorganisation sucres bétons', 'SUC', '66'),
    ('RefTypeDesordre:67', 'RefCategorieDesordre:6', 'Dysfonctionnement d’ouvrage hydraulique', 'DOH', '67'),
    ('RefTypeDesordre:68', 'RefCategorieDesordre:6', 'Géométrie de la digue non adaptée', 'GDA', '68'),
    ('RefTypeDesordre:69', 'RefCategorieDesordre:5', 'Occupation sauvage de l’ouvrage', 'OSO', '69'),
    ('RefTypeDesordre:70', 'RefCategorieDesordre:5', 'Végétation invasive', 'VEI', '70'),
    ('RefTypeDesordre:71', 'RefCategorieDesordre:1', 'Détérioration/dégradation de surface (trous, bauges etc.)', 'DTS', '71'),
    ('RefTypeDesordre:72', 'RefCategorieDesordre:7', 'Anomalie sur Grillage Anti-fouisseur', 'AGA', '72'),
    ('RefTypeDesordre:73', 'RefCategorieDesordre:5', 'Défaut sur batardeau et/ou glissière (manquant, dégradé, cassé etc.)', 'DFB', '73'),
    ('RefTypeDesordre:99', 'RefCategorieDesordre:6', 'Indéfini', 'IND', '99');
INSERT INTO types_equipement_mesure (id, code, abrege, libelle) VALUES
    ('PIE', 'piezometre', 'PIE', 'Piézomètre'),
    ('ECH', 'echelle_limnimetrique', 'ECH', 'Échelle limnimétrique'),
    ('STA', 'station_mesure', 'STA', 'Station de mesure'),
    ('RDN', 'repere_nivellement', 'RDN', 'Repère de nivellement'),
    ('AUT', 'autre', 'AUT', 'Autre équipement de mesure'),
    ('IND', 'indefini', 'IND', 'Équipement de mesure indéfini');
INSERT INTO types_ouvrage_hydraulique (id, code, abrege, libelle) VALUES
    ('VAN', 'vanne', 'VAN', 'Vanne'),
    ('CLA', 'clapet', 'CLA', 'Clapet'),
    ('POS', 'poste_refoulement', 'POS', 'Poste de refoulement'),
    ('STP', 'station_pompage', 'STP', 'Station de pompage'),
    ('SIH', 'siphon', 'SIH', 'Siphon'),
    ('EXR', 'exutoire', 'EXR', 'Exutoire'),
    ('DEV', 'deversoir', 'DEV', 'Déversoir'),
    ('VBT', 'ouverture_batardable', 'VBT', 'Ouverture batardable'),
    ('PAF', 'porte_a_flot', 'PAF', 'Porte à flot'),
    ('BBN', 'barbacane', 'BBN', 'Barbacane'),
    ('TTB', 'tete_buse', 'TTB', 'Tête de buse'),
    ('TVI', 'tour_vidange', 'TVI', 'Tour de vidange'),
    ('FOD', 'fosse_decantation', 'FOD', 'Fosse de décantation'),
    ('PAS', 'passe_poissons', 'PAS', 'Passe à poissons'),
    ('SLT', 'seuil_lit', 'SLT', 'Seuil de lit'),
    ('PDL', 'plage_depot_lit', 'PDL', 'Plage de dépôt'),
    ('PRISE_D_EAU', 'prise_d_eau', 'PDE', 'Prise d''eau'),
    ('FOS', 'fosse_contre_fosse', 'FOS', 'Fossé ou contre-fossé'),
    ('ZDP', 'zone_dissipation', 'ZDP', 'Zone de dissipation'),
    ('SEU', 'seuil_deversoir', 'SEU', 'Seuil de déversoir'),
    ('DIF', 'dispositif_fusible', 'DIF', 'Dispositif fusible'),
    ('RVH', 'ouvrage_revanche', 'RVH', 'Ouvrage de revanche'),
    ('IND', 'indefini', 'IND', 'Indéfini');
INSERT INTO types_ouvrage_particulier (id, code, libelle, designation) VALUES
    ('RefOuvrageParticulier:20', 'MRE', 'Mobilier récréatif', '20'),
    ('RefOuvrageParticulier:8', 'PAN', 'Panneau', '8'),
    ('RefOuvrageParticulier:6', 'CLO', 'Clôture', '6'),
    ('RefOuvrageParticulier:2', 'BAT', 'Bâtiment ou construction', '2'),
    ('RefOuvrageParticulier:14', 'SOB', 'Socle en béton', '14'),
    ('RefOuvrageParticulier:7', 'PON', 'Ponton', '7'),
    ('BAR', 'BAR', 'Barrière / chaîne', NULL),
    ('POR', 'POR', 'Portail', NULL),
    ('BOR', 'BOR', 'Borne de voirie', NULL),
    ('RefOuvrageParticulier:12', 'BOK', 'Borne PK', '12'),
    ('RefOuvrageParticulier:15', 'BRE', 'Borne réseau d''eau', '15'),
    ('OBS', 'OBS', 'Ouvrage d''obstruction du passage', NULL),
    ('RefOuvrageParticulier:99', 'IND', 'Indéfini', '99');
INSERT INTO types_partie_physique (id, code, libelle, designation) VALUES
    ('BERGE', 'BERGE', 'Berge', NULL),
    ('TALUS', 'TALUS', 'Talus', NULL),
    ('RISBERME', 'RISBERME', 'Risberme', NULL),
    ('CRETE', 'CRETE', 'Crête', NULL),
    ('FRANC_BORD', 'FRANC_BORD', 'Franc-bord', NULL),
    ('LIT', 'LIT', 'Lit', NULL),
    ('INDETERMINE', 'INDETERMINE', 'Indéterminé', NULL);
INSERT INTO urgences (id, libelle, abrege, designation) VALUES
    ('RefUrgence:1', 'Faible', '0', '1'),
    ('RefUrgence:3', 'Intermédiaire', '2', '3'),
    ('RefUrgence:4', 'Élevée', '3', '4'),
    ('RefUrgence:99', 'Indéfini', 'IND', '99');

INSERT INTO types_cheminement (id, code, abrege, libelle) VALUES
    ('PNT', 'pont', 'PNT', 'Pont / passerelle'),
    ('RAM', 'rampe', 'RAM', 'Rampe'),
    ('TUN', 'tunnel', 'TUN', 'Tunnel'),
    ('PAS', 'passage_gue', 'PAS', 'Passage à gué'),
    ('ESC', 'escalier_acces', 'ESC', 'Escaliers'),
    ('VAC', 'voie_acces', 'VAC', 'Voie d''accès'),
    ('CAC', 'chemin_acces_technique', 'CAC', 'Chemin d''accès technique'),
    ('CHE', 'voie_sur_digue', 'CHE', 'Voie sur digue'),
    ('IND', 'indefini', 'IND', 'Indéfini');
INSERT INTO familles_vegetation (id, code, libelle, designation) VALUES
    ('HERBACEES', 'HERBACEES', 'Herbacées', NULL),
    ('BUISSONS_ARBUSTES', 'BUISSONS_ARBUSTES', 'Buissons et arbustes', NULL),
    ('ARBRES', 'ARBRES', 'Arbres', NULL);
INSERT INTO types_ouvrage_particulier (id,code,libelle,designation) VALUES ('CAL','cale','Cale','CAL');

-- Le seul contexte anonyme autorisé amorce le référentiel vide.
CREATE TRIGGER identite_ecriture BEFORE INSERT ON _ecriture BEGIN
    SELECT RAISE(ABORT,'Sélectionnez un technicien actif pour écrire dans cette base.')
    WHERE (NEW.auteur IS NULL AND EXISTS (SELECT 1 FROM techniciens))
       OR (NEW.auteur IS NOT NULL AND NOT EXISTS (SELECT 1 FROM techniciens WHERE id=NEW.auteur AND actif=1));
    SELECT RAISE(ABORT,'Contexte de création invalide') WHERE NEW.creation_table IS NOT NULL OR NEW.creation_id IS NOT NULL;
END;
CREATE TRIGGER identite_ecriture_immuable BEFORE UPDATE OF id,auteur,instant ON _ecriture BEGIN
    SELECT RAISE(ABORT,'Identité de la transaction immuable');
END;
CREATE TRIGGER dernier_technicien_actif BEFORE UPDATE OF actif ON techniciens
WHEN OLD.actif=1 AND NEW.actif=0 AND NOT EXISTS (SELECT 1 FROM techniciens WHERE id<>OLD.id AND actif=1)
BEGIN
    SELECT RAISE(ABORT,'Conservez au moins un technicien actif.');
END;

CREATE TRIGGER garde_prestations_categorie_INSERT BEFORE INSERT ON prestations_categorie BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations_categorie') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.rowid') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.libelle') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE libelle=NEW.libelle);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.id') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE id=NEW.id);
END;
CREATE TRIGGER garde_prestations_categorie_UPDATE BEFORE UPDATE ON prestations_categorie BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations_categorie') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.rowid') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.libelle') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE libelle=NEW.libelle AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.id') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_prestations_categorie_DELETE BEFORE DELETE ON prestations_categorie BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_prestations_INSERT BEFORE INSERT ON types_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur types_prestations') WHERE NEW.id IS NULL OR NEW.actif IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite types_prestations.rowid') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_prestations.code') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_prestations.id') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_types_prestations_UPDATE BEFORE UPDATE ON types_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur types_prestations') WHERE NEW.id IS NULL OR NEW.actif IS NULL;
SELECT RAISE(ABORT,'Collision interdite types_prestations.rowid') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_prestations.code') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_prestations.id') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_prestations_DELETE BEFORE DELETE ON types_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_types_prestations BEFORE UPDATE OF cree_le ON types_prestations BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_types_prestations BEFORE UPDATE OF cree_par ON types_prestations
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='types_prestations' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_types_prestations BEFORE UPDATE OF modifie_par,date_modification ON types_prestations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_types_prestations_INSERT AFTER INSERT ON types_prestations BEGIN
UPDATE _ecriture SET creation_table='types_prestations',creation_id=NEW.id WHERE id=1;
UPDATE types_prestations SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_types_prestations_UPDATE AFTER UPDATE OF id,categorie_id,code,libelle,actif ON types_prestations BEGIN
UPDATE types_prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_statuts_prestations_INSERT BEFORE INSERT ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur statuts_prestations') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.rowid') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.libelle') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE libelle=NEW.libelle);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.code') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.id') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_statuts_prestations_UPDATE BEFORE UPDATE ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur statuts_prestations') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.rowid') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.libelle') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE libelle=NEW.libelle AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.code') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.id') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_statuts_prestations_DELETE BEFORE DELETE ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_statuts_prestations BEFORE UPDATE OF cree_le ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_statuts_prestations BEFORE UPDATE OF cree_par ON statuts_prestations
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='statuts_prestations' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_statuts_prestations BEFORE UPDATE OF modifie_par,date_modification ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_statuts_prestations_INSERT AFTER INSERT ON statuts_prestations BEGIN
UPDATE _ecriture SET creation_table='statuts_prestations',creation_id=NEW.id WHERE id=1;
UPDATE statuts_prestations SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_statuts_prestations_UPDATE AFTER UPDATE OF id,code,libelle ON statuts_prestations BEGIN
UPDATE statuts_prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_categories_desordre_INSERT BEFORE INSERT ON categories_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite categories_desordre.rowid') WHERE EXISTS(SELECT 1 FROM categories_desordre WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite categories_desordre.id') WHERE EXISTS(SELECT 1 FROM categories_desordre WHERE id=NEW.id);
END;
CREATE TRIGGER garde_categories_desordre_UPDATE BEFORE UPDATE ON categories_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite categories_desordre.rowid') WHERE EXISTS(SELECT 1 FROM categories_desordre WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite categories_desordre.id') WHERE EXISTS(SELECT 1 FROM categories_desordre WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_categories_desordre_DELETE BEFORE DELETE ON categories_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_cotes_INSERT BEFORE INSERT ON cotes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite cotes.rowid') WHERE EXISTS(SELECT 1 FROM cotes WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite cotes.id') WHERE EXISTS(SELECT 1 FROM cotes WHERE id=NEW.id);
END;
CREATE TRIGGER garde_cotes_UPDATE BEFORE UPDATE ON cotes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite cotes.rowid') WHERE EXISTS(SELECT 1 FROM cotes WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite cotes.id') WHERE EXISTS(SELECT 1 FROM cotes WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_cotes_DELETE BEFORE DELETE ON cotes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_fonctions_structure_INSERT BEFORE INSERT ON fonctions_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.rowid') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.code') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.id') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_fonctions_structure_UPDATE BEFORE UPDATE ON fonctions_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.rowid') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.code') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.id') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_fonctions_structure_DELETE BEFORE DELETE ON fonctions_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_materiaux_structure_INSERT BEFORE INSERT ON materiaux_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.rowid') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.code') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.id') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_materiaux_structure_UPDATE BEFORE UPDATE ON materiaux_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.rowid') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.code') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.id') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_materiaux_structure_DELETE BEFORE DELETE ON materiaux_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_structure_INSERT BEFORE INSERT ON types_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_structure.rowid') WHERE EXISTS(SELECT 1 FROM types_structure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_structure.code') WHERE EXISTS(SELECT 1 FROM types_structure WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_structure.id') WHERE EXISTS(SELECT 1 FROM types_structure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_structure_UPDATE BEFORE UPDATE ON types_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_structure.rowid') WHERE EXISTS(SELECT 1 FROM types_structure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_structure.code') WHERE EXISTS(SELECT 1 FROM types_structure WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_structure.id') WHERE EXISTS(SELECT 1 FROM types_structure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_structure_DELETE BEFORE DELETE ON types_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_positions_INSERT BEFORE INSERT ON positions BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite positions.rowid') WHERE EXISTS(SELECT 1 FROM positions WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite positions.id') WHERE EXISTS(SELECT 1 FROM positions WHERE id=NEW.id);
END;
CREATE TRIGGER garde_positions_UPDATE BEFORE UPDATE ON positions BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite positions.rowid') WHERE EXISTS(SELECT 1 FROM positions WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite positions.id') WHERE EXISTS(SELECT 1 FROM positions WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_positions_DELETE BEFORE DELETE ON positions BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_rives_INSERT BEFORE INSERT ON rives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite rives.rowid') WHERE EXISTS(SELECT 1 FROM rives WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite rives.id') WHERE EXISTS(SELECT 1 FROM rives WHERE id=NEW.id);
END;
CREATE TRIGGER garde_rives_UPDATE BEFORE UPDATE ON rives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite rives.rowid') WHERE EXISTS(SELECT 1 FROM rives WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite rives.id') WHERE EXISTS(SELECT 1 FROM rives WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_rives_DELETE BEFORE DELETE ON rives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_sources_information_INSERT BEFORE INSERT ON sources_information BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite sources_information.rowid') WHERE EXISTS(SELECT 1 FROM sources_information WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite sources_information.id') WHERE EXISTS(SELECT 1 FROM sources_information WHERE id=NEW.id);
END;
CREATE TRIGGER garde_sources_information_UPDATE BEFORE UPDATE ON sources_information BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite sources_information.rowid') WHERE EXISTS(SELECT 1 FROM sources_information WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite sources_information.id') WHERE EXISTS(SELECT 1 FROM sources_information WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_sources_information_DELETE BEFORE DELETE ON sources_information BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_suites_apporter_INSERT BEFORE INSERT ON suites_apporter BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite suites_apporter.rowid') WHERE EXISTS(SELECT 1 FROM suites_apporter WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite suites_apporter.id') WHERE EXISTS(SELECT 1 FROM suites_apporter WHERE id=NEW.id);
END;
CREATE TRIGGER garde_suites_apporter_UPDATE BEFORE UPDATE ON suites_apporter BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite suites_apporter.rowid') WHERE EXISTS(SELECT 1 FROM suites_apporter WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite suites_apporter.id') WHERE EXISTS(SELECT 1 FROM suites_apporter WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_suites_apporter_DELETE BEFORE DELETE ON suites_apporter BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_desordre_INSERT BEFORE INSERT ON types_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_desordre.rowid') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_desordre.id') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_desordre_UPDATE BEFORE UPDATE ON types_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_desordre.rowid') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_desordre.id') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_desordre_DELETE BEFORE DELETE ON types_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_equipement_mesure_INSERT BEFORE INSERT ON types_equipement_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.rowid') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.abrege') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE abrege=NEW.abrege);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.code') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.id') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_equipement_mesure_UPDATE BEFORE UPDATE ON types_equipement_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.rowid') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.abrege') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE abrege=NEW.abrege AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.code') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.id') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_equipement_mesure_DELETE BEFORE DELETE ON types_equipement_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_ouvrage_hydraulique_INSERT BEFORE INSERT ON types_ouvrage_hydraulique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.rowid') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.abrege') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE abrege=NEW.abrege);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.code') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.id') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_ouvrage_hydraulique_UPDATE BEFORE UPDATE ON types_ouvrage_hydraulique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.rowid') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.abrege') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE abrege=NEW.abrege AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.code') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.id') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_ouvrage_hydraulique_DELETE BEFORE DELETE ON types_ouvrage_hydraulique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_ouvrage_particulier_INSERT BEFORE INSERT ON types_ouvrage_particulier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.rowid') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.code') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.id') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_ouvrage_particulier_UPDATE BEFORE UPDATE ON types_ouvrage_particulier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.rowid') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.code') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.id') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_ouvrage_particulier_DELETE BEFORE DELETE ON types_ouvrage_particulier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_partie_physique_INSERT BEFORE INSERT ON types_partie_physique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_partie_physique.rowid') WHERE EXISTS(SELECT 1 FROM types_partie_physique WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_partie_physique.code') WHERE EXISTS(SELECT 1 FROM types_partie_physique WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_partie_physique.id') WHERE EXISTS(SELECT 1 FROM types_partie_physique WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_partie_physique_UPDATE BEFORE UPDATE ON types_partie_physique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_partie_physique.rowid') WHERE EXISTS(SELECT 1 FROM types_partie_physique WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_partie_physique.code') WHERE EXISTS(SELECT 1 FROM types_partie_physique WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_partie_physique.id') WHERE EXISTS(SELECT 1 FROM types_partie_physique WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_partie_physique_DELETE BEFORE DELETE ON types_partie_physique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_urgences_INSERT BEFORE INSERT ON urgences BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite urgences.rowid') WHERE EXISTS(SELECT 1 FROM urgences WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite urgences.id') WHERE EXISTS(SELECT 1 FROM urgences WHERE id=NEW.id);
END;
CREATE TRIGGER garde_urgences_UPDATE BEFORE UPDATE ON urgences BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite urgences.rowid') WHERE EXISTS(SELECT 1 FROM urgences WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite urgences.id') WHERE EXISTS(SELECT 1 FROM urgences WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_urgences_DELETE BEFORE DELETE ON urgences BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_cheminement_INSERT BEFORE INSERT ON types_cheminement BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_cheminement.rowid') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.abrege') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE abrege=NEW.abrege);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.code') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.id') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_cheminement_UPDATE BEFORE UPDATE ON types_cheminement BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_cheminement.rowid') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.abrege') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE abrege=NEW.abrege AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.code') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.id') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_cheminement_DELETE BEFORE DELETE ON types_cheminement BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_familles_vegetation_INSERT BEFORE INSERT ON familles_vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.rowid') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.code') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.id') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE id=NEW.id);
END;
CREATE TRIGGER garde_familles_vegetation_UPDATE BEFORE UPDATE ON familles_vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.rowid') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.code') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.id') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_familles_vegetation_DELETE BEFORE DELETE ON familles_vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_techniciens_INSERT BEFORE INSERT ON techniciens BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND (auteur IS NOT NULL OR (NEW.actif=1 AND NOT EXISTS(SELECT 1 FROM techniciens)))) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur techniciens') WHERE NEW.id IS NULL OR NEW.actif IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite techniciens.rowid') WHERE EXISTS(SELECT 1 FROM techniciens WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite techniciens.id') WHERE EXISTS(SELECT 1 FROM techniciens WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_techniciens_UPDATE BEFORE UPDATE ON techniciens BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur techniciens') WHERE NEW.id IS NULL OR NEW.actif IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite techniciens.rowid') WHERE EXISTS(SELECT 1 FROM techniciens WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite techniciens.id') WHERE EXISTS(SELECT 1 FROM techniciens WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_techniciens_DELETE BEFORE DELETE ON techniciens BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_techniciens BEFORE UPDATE OF cree_le ON techniciens BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_techniciens BEFORE UPDATE OF cree_par ON techniciens
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='techniciens' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_techniciens BEFORE UPDATE OF modifie_par,date_modification ON techniciens BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_techniciens_INSERT AFTER INSERT ON techniciens
WHEN (SELECT auteur FROM _ecriture) IS NOT NULL BEGIN
UPDATE _ecriture SET creation_table='techniciens',creation_id=NEW.id WHERE id=1;
UPDATE techniciens SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_techniciens_UPDATE AFTER UPDATE OF id,nom,prenom,actif,cree_le ON techniciens BEGIN
UPDATE techniciens SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_communes_INSERT BEFORE INSERT ON communes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur communes') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite communes.rowid') WHERE EXISTS(SELECT 1 FROM communes WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite communes.insee') WHERE EXISTS(SELECT 1 FROM communes WHERE insee=NEW.insee);
SELECT RAISE(ABORT,'Collision interdite communes.id') WHERE EXISTS(SELECT 1 FROM communes WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_communes_UPDATE BEFORE UPDATE ON communes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur communes') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite communes.rowid') WHERE EXISTS(SELECT 1 FROM communes WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite communes.insee') WHERE EXISTS(SELECT 1 FROM communes WHERE insee=NEW.insee AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite communes.id') WHERE EXISTS(SELECT 1 FROM communes WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_communes_DELETE BEFORE DELETE ON communes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_communes BEFORE UPDATE OF cree_le ON communes BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_communes BEFORE UPDATE OF cree_par ON communes
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='communes' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_communes BEFORE UPDATE OF modifie_par,date_modification ON communes BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_communes_INSERT AFTER INSERT ON communes BEGIN
UPDATE _ecriture SET creation_table='communes',creation_id=NEW.id WHERE id=1;
UPDATE communes SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_communes_UPDATE AFTER UPDATE OF id,insee,nom,geom,cree_le ON communes BEGIN
UPDATE communes SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_prestataires_INSERT BEFORE INSERT ON prestataires BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestataires') WHERE NEW.id IS NULL OR NEW.actif IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestataires.rowid') WHERE EXISTS(SELECT 1 FROM prestataires WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestataires.id') WHERE EXISTS(SELECT 1 FROM prestataires WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_prestataires_UPDATE BEFORE UPDATE ON prestataires BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestataires') WHERE NEW.id IS NULL OR NEW.actif IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestataires.rowid') WHERE EXISTS(SELECT 1 FROM prestataires WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestataires.id') WHERE EXISTS(SELECT 1 FROM prestataires WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_prestataires_DELETE BEFORE DELETE ON prestataires BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_prestataires BEFORE UPDATE OF cree_le ON prestataires BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_prestataires BEFORE UPDATE OF cree_par ON prestataires
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='prestataires' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_prestataires BEFORE UPDATE OF modifie_par,date_modification ON prestataires BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_prestataires_INSERT AFTER INSERT ON prestataires BEGIN
UPDATE _ecriture SET creation_table='prestataires',creation_id=NEW.id WHERE id=1;
UPDATE prestataires SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_prestataires_UPDATE AFTER UPDATE OF id,nom,actif,cree_le ON prestataires BEGIN
UPDATE prestataires SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ah_INSERT BEFORE INSERT ON ah BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah.rowid') WHERE EXISTS(SELECT 1 FROM ah WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah.id') WHERE EXISTS(SELECT 1 FROM ah WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_ah_UPDATE BEFORE UPDATE ON ah BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah.rowid') WHERE EXISTS(SELECT 1 FROM ah WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah.id') WHERE EXISTS(SELECT 1 FROM ah WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ah_DELETE BEFORE DELETE ON ah BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ah BEFORE UPDATE OF cree_le ON ah BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_ah BEFORE UPDATE OF cree_par ON ah
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='ah' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_ah BEFORE UPDATE OF modifie_par,date_modification ON ah BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ah_INSERT AFTER INSERT ON ah BEGIN
UPDATE _ecriture SET creation_table='ah',creation_id=NEW.id WHERE id=1;
UPDATE ah SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_ah_UPDATE AFTER UPDATE OF cours_eau_id,id,designation,categorie,cree_le ON ah BEGIN
UPDATE ah SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ah_stockage_INSERT BEFORE INSERT ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_stockage') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_stockage.rowid') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_ah_stockage_UPDATE BEFORE UPDATE ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_stockage') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_stockage.rowid') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ah_stockage_DELETE BEFORE DELETE ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ah_stockage BEFORE UPDATE OF cree_le ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_ah_stockage BEFORE UPDATE OF cree_par ON ah_stockage
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='ah_stockage' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_ah_stockage BEFORE UPDATE OF modifie_par,date_modification ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ah_stockage_INSERT AFTER INSERT ON ah_stockage BEGIN
UPDATE _ecriture SET creation_table='ah_stockage',creation_id=NEW.id WHERE id=1;
UPDATE ah_stockage SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_ah_stockage_UPDATE AFTER UPDATE OF id,ah_id,designation,geom,cree_le ON ah_stockage BEGIN
UPDATE ah_stockage SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ah_ouvrage_INSERT BEFORE INSERT ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_ouvrage') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.rowid') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.id') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_ah_ouvrage_UPDATE BEFORE UPDATE ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_ouvrage') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.rowid') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.id') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ah_ouvrage_DELETE BEFORE DELETE ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ah_ouvrage BEFORE UPDATE OF cree_le ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_ah_ouvrage BEFORE UPDATE OF cree_par ON ah_ouvrage
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='ah_ouvrage' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_ah_ouvrage BEFORE UPDATE OF modifie_par,date_modification ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ah_ouvrage_INSERT AFTER INSERT ON ah_ouvrage BEGIN
UPDATE _ecriture SET creation_table='ah_ouvrage',creation_id=NEW.id WHERE id=1;
UPDATE ah_ouvrage SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_ah_ouvrage_UPDATE AFTER UPDATE OF id,ah_id,designation,geom,cree_le ON ah_ouvrage BEGIN
UPDATE ah_ouvrage SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_sites_terrestres_INSERT BEFORE INSERT ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur sites_terrestres') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.rowid') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.id') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_sites_terrestres_UPDATE BEFORE UPDATE ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur sites_terrestres') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.rowid') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.id') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_sites_terrestres_DELETE BEFORE DELETE ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_sites_terrestres BEFORE UPDATE OF cree_le ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_sites_terrestres BEFORE UPDATE OF cree_par ON sites_terrestres
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='sites_terrestres' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_sites_terrestres BEFORE UPDATE OF modifie_par,date_modification ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_sites_terrestres_INSERT AFTER INSERT ON sites_terrestres BEGIN
UPDATE _ecriture SET creation_table='sites_terrestres',creation_id=NEW.id WHERE id=1;
UPDATE sites_terrestres SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_sites_terrestres_UPDATE AFTER UPDATE OF id,designation,geom,cree_le ON sites_terrestres BEGIN
UPDATE sites_terrestres SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_cours_eau_INSERT BEFORE INSERT ON cours_eau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cours_eau') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cours_eau.rowid') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite cours_eau.id') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_cours_eau_UPDATE BEFORE UPDATE ON cours_eau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cours_eau') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cours_eau.rowid') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite cours_eau.id') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_cours_eau_DELETE BEFORE DELETE ON cours_eau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_cours_eau BEFORE UPDATE OF cree_le ON cours_eau BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_cours_eau BEFORE UPDATE OF cree_par ON cours_eau
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='cours_eau' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_cours_eau BEFORE UPDATE OF modifie_par,date_modification ON cours_eau BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_cours_eau_INSERT AFTER INSERT ON cours_eau BEGIN
UPDATE _ecriture SET creation_table='cours_eau',creation_id=NEW.id WHERE id=1;
UPDATE cours_eau SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_cours_eau_UPDATE AFTER UPDATE OF id,designation,type_ecoulement,direction,source,geom,cree_le ON cours_eau BEGIN
UPDATE cours_eau SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_systemes_INSERT BEFORE INSERT ON systemes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur systemes') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite systemes.rowid') WHERE EXISTS(SELECT 1 FROM systemes WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite systemes.id') WHERE EXISTS(SELECT 1 FROM systemes WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_systemes_UPDATE BEFORE UPDATE ON systemes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur systemes') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite systemes.rowid') WHERE EXISTS(SELECT 1 FROM systemes WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite systemes.id') WHERE EXISTS(SELECT 1 FROM systemes WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_systemes_DELETE BEFORE DELETE ON systemes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_systemes BEFORE UPDATE OF cree_le ON systemes BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_systemes BEFORE UPDATE OF cree_par ON systemes
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='systemes' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_systemes BEFORE UPDATE OF modifie_par,date_modification ON systemes BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_systemes BEFORE UPDATE OF version ON systemes BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_systemes_INSERT AFTER INSERT ON systemes BEGIN
UPDATE _ecriture SET creation_table='systemes',creation_id=NEW.id WHERE id=1;
UPDATE systemes SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_systemes_UPDATE AFTER UPDATE OF id,commentaire,designation,population_protegee,classement,niveau_protection,valid,cree_le ON systemes BEGIN
UPDATE systemes SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_digues_INSERT BEFORE INSERT ON digues BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues.rowid') WHERE EXISTS(SELECT 1 FROM digues WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite digues.id') WHERE EXISTS(SELECT 1 FROM digues WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_digues_UPDATE BEFORE UPDATE ON digues BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues.rowid') WHERE EXISTS(SELECT 1 FROM digues WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite digues.id') WHERE EXISTS(SELECT 1 FROM digues WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_digues_DELETE BEFORE DELETE ON digues BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_digues BEFORE UPDATE OF cree_le ON digues BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_digues BEFORE UPDATE OF cree_par ON digues
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='digues' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_digues BEFORE UPDATE OF modifie_par,date_modification ON digues BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_digues_INSERT AFTER INSERT ON digues BEGIN
UPDATE _ecriture SET creation_table='digues',creation_id=NEW.id WHERE id=1;
UPDATE digues SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_digues_UPDATE AFTER UPDATE OF cours_eau_id,id,systeme_endiguement_id,designation,identifiant_externe,commentaire,cree_le,geom,source_trace ON digues BEGIN
UPDATE digues SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ah_sections_INSERT BEFORE INSERT ON ah_sections BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_sections') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_sections.rowid') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_sections.id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_ah_sections_UPDATE BEFORE UPDATE ON ah_sections BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_sections') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_sections.rowid') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_sections.id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ah_sections_DELETE BEFORE DELETE ON ah_sections BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ah_sections BEFORE UPDATE OF cree_le ON ah_sections BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_ah_sections BEFORE UPDATE OF cree_par ON ah_sections
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='ah_sections' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_ah_sections BEFORE UPDATE OF modifie_par,date_modification ON ah_sections BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_ah_sections BEFORE UPDATE OF version ON ah_sections BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_ah_sections_INSERT AFTER INSERT ON ah_sections BEGIN
UPDATE _ecriture SET creation_table='ah_sections',creation_id=NEW.id WHERE id=1;
UPDATE ah_sections SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_ah_sections_UPDATE AFTER UPDATE OF id,ah_id,geom_reference,valide_par,date_validation,commentaire,cree_le,designation ON ah_sections BEGIN
UPDATE ah_sections SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_parties_physiques_INSERT BEFORE INSERT ON parties_physiques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur parties_physiques')
WHERE NEW.geometry IS NOT NULL
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur parties_physiques') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite parties_physiques.rowid') WHERE EXISTS(SELECT 1 FROM parties_physiques WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite parties_physiques.id') WHERE EXISTS(SELECT 1 FROM parties_physiques WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_parties_physiques_UPDATE BEFORE UPDATE ON parties_physiques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur parties_physiques')
WHERE NEW.geometry IS NOT NULL AND NEW.geometry IS NOT OLD.geometry
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur parties_physiques') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite parties_physiques.rowid') WHERE EXISTS(SELECT 1 FROM parties_physiques WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite parties_physiques.id') WHERE EXISTS(SELECT 1 FROM parties_physiques WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_parties_physiques_DELETE BEFORE DELETE ON parties_physiques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_parties_physiques BEFORE UPDATE OF cree_le ON parties_physiques BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_parties_physiques BEFORE UPDATE OF cree_par ON parties_physiques
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='parties_physiques' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_parties_physiques BEFORE UPDATE OF modifie_par,date_modification ON parties_physiques BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_parties_physiques BEFORE UPDATE OF version ON parties_physiques BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_parties_physiques_INSERT AFTER INSERT ON parties_physiques BEGIN
UPDATE _ecriture SET creation_table='parties_physiques',creation_id=NEW.id WHERE id=1;
UPDATE parties_physiques SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_parties_physiques_UPDATE AFTER UPDATE OF id,type_partie_id,digue_id,date_debut,date_fin,commentaire,designation,geom_lignes,geom_polygones,multi_explicite,valid,source_id,cote_id,cree_le,ah_ouvrage_id,ah_section_id ON parties_physiques BEGIN
UPDATE parties_physiques SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_cheminements_INSERT BEFORE INSERT ON cheminements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cheminements') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cheminements.rowid') WHERE EXISTS(SELECT 1 FROM cheminements WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite cheminements.id') WHERE EXISTS(SELECT 1 FROM cheminements WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_cheminements_UPDATE BEFORE UPDATE ON cheminements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cheminements') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cheminements.rowid') WHERE EXISTS(SELECT 1 FROM cheminements WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite cheminements.id') WHERE EXISTS(SELECT 1 FROM cheminements WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_cheminements_DELETE BEFORE DELETE ON cheminements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_cheminements BEFORE UPDATE OF cree_le ON cheminements BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_cheminements BEFORE UPDATE OF cree_par ON cheminements
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='cheminements' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_cheminements BEFORE UPDATE OF modifie_par,date_modification ON cheminements BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_cheminements BEFORE UPDATE OF version ON cheminements BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_cheminements_INSERT AFTER INSERT ON cheminements BEGIN
UPDATE _ecriture SET creation_table='cheminements',creation_id=NEW.id WHERE id=1;
UPDATE cheminements SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_cheminements_UPDATE AFTER UPDATE OF id,designation,type_cheminement_id,commentaire,date_debut,date_fin,geom_lignes,multi_explicite,ah_ouvrage_id,site_terrestre_id,ah_stockage_id,ah_section_id,valid,cree_le,digue_id,cote_id,position_id ON cheminements BEGIN
UPDATE cheminements SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_vegetation_INSERT BEFORE INSERT ON vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur vegetation') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite vegetation.rowid') WHERE EXISTS(SELECT 1 FROM vegetation WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite vegetation.id') WHERE EXISTS(SELECT 1 FROM vegetation WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_vegetation_UPDATE BEFORE UPDATE ON vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur vegetation') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite vegetation.rowid') WHERE EXISTS(SELECT 1 FROM vegetation WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite vegetation.id') WHERE EXISTS(SELECT 1 FROM vegetation WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_vegetation_DELETE BEFORE DELETE ON vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_vegetation BEFORE UPDATE OF cree_le ON vegetation BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_vegetation BEFORE UPDATE OF cree_par ON vegetation
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='vegetation' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_vegetation BEFORE UPDATE OF modifie_par,date_modification ON vegetation BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_vegetation BEFORE UPDATE OF version ON vegetation BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_vegetation_INSERT AFTER INSERT ON vegetation BEGIN
UPDATE _ecriture SET creation_table='vegetation',creation_id=NEW.id WHERE id=1;
UPDATE vegetation SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_vegetation_UPDATE AFTER UPDATE OF id,designation,famille_vegetation,commentaire,date_debut,date_fin,geom_points,geom_lignes,geom_polygones,multi_explicite,ah_ouvrage_id,site_terrestre_id,ah_stockage_id,ah_section_id,valid,cree_le,digue_id,cote_id,position_id ON vegetation BEGIN
UPDATE vegetation SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ouvrages_particuliers_INSERT BEFORE INSERT ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur ouvrages_particuliers')
WHERE NEW.geometry IS NOT NULL
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_particuliers') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_particuliers.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_particuliers WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_particuliers.id') WHERE EXISTS(SELECT 1 FROM ouvrages_particuliers WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_ouvrages_particuliers_UPDATE BEFORE UPDATE ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur ouvrages_particuliers')
WHERE NEW.geometry IS NOT NULL AND NEW.geometry IS NOT OLD.geometry
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_particuliers') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_particuliers.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_particuliers WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_particuliers.id') WHERE EXISTS(SELECT 1 FROM ouvrages_particuliers WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ouvrages_particuliers_DELETE BEFORE DELETE ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ouvrages_particuliers BEFORE UPDATE OF cree_le ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_ouvrages_particuliers BEFORE UPDATE OF cree_par ON ouvrages_particuliers
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='ouvrages_particuliers' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_ouvrages_particuliers BEFORE UPDATE OF modifie_par,date_modification ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_ouvrages_particuliers BEFORE UPDATE OF version ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_ouvrages_particuliers_INSERT AFTER INSERT ON ouvrages_particuliers BEGIN
UPDATE _ecriture SET creation_table='ouvrages_particuliers',creation_id=NEW.id WHERE id=1;
UPDATE ouvrages_particuliers SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_ouvrages_particuliers_UPDATE AFTER UPDATE OF id,designation,commentaire,date_debut,date_fin,geom_points,geom_lignes,geom_polygones,multi_explicite,valid,type_id,cree_le,digue_id,ah_ouvrage_id,ah_stockage_id,ah_section_id,site_terrestre_id,cote_id,position_id ON ouvrages_particuliers BEGIN
UPDATE ouvrages_particuliers SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_equipements_mesure_INSERT BEFORE INSERT ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur equipements_mesure')
WHERE NEW.geometry IS NOT NULL
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur equipements_mesure') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite equipements_mesure.rowid') WHERE EXISTS(SELECT 1 FROM equipements_mesure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite equipements_mesure.id') WHERE EXISTS(SELECT 1 FROM equipements_mesure WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_equipements_mesure_UPDATE BEFORE UPDATE ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur equipements_mesure')
WHERE NEW.geometry IS NOT NULL AND NEW.geometry IS NOT OLD.geometry
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur equipements_mesure') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite equipements_mesure.rowid') WHERE EXISTS(SELECT 1 FROM equipements_mesure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite equipements_mesure.id') WHERE EXISTS(SELECT 1 FROM equipements_mesure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_equipements_mesure_DELETE BEFORE DELETE ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_equipements_mesure BEFORE UPDATE OF cree_le ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_equipements_mesure BEFORE UPDATE OF cree_par ON equipements_mesure
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='equipements_mesure' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_equipements_mesure BEFORE UPDATE OF modifie_par,date_modification ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_equipements_mesure BEFORE UPDATE OF version ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_equipements_mesure_INSERT AFTER INSERT ON equipements_mesure BEGIN
UPDATE _ecriture SET creation_table='equipements_mesure',creation_id=NEW.id WHERE id=1;
UPDATE equipements_mesure SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_equipements_mesure_UPDATE AFTER UPDATE OF id,type_id,designation,commentaire,date_debut,date_fin,cote_id,position_id,source_id,dimension_horizontale,dimension_verticale,geom_points,multi_explicite,valid,cree_le,digue_id,ah_ouvrage_id,ah_stockage_id,ah_section_id ON equipements_mesure BEGIN
UPDATE equipements_mesure SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ouvrages_hydrauliques_INSERT BEFORE INSERT ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur ouvrages_hydrauliques')
WHERE NEW.geometry IS NOT NULL
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_hydrauliques') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques.id') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_ouvrages_hydrauliques_UPDATE BEFORE UPDATE ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur ouvrages_hydrauliques')
WHERE NEW.geometry IS NOT NULL AND NEW.geometry IS NOT OLD.geometry
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_hydrauliques') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques.id') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ouvrages_hydrauliques_DELETE BEFORE DELETE ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ouvrages_hydrauliques BEFORE UPDATE OF cree_le ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_ouvrages_hydrauliques BEFORE UPDATE OF cree_par ON ouvrages_hydrauliques
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='ouvrages_hydrauliques' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_ouvrages_hydrauliques BEFORE UPDATE OF modifie_par,date_modification ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ouvrages_hydrauliques_INSERT AFTER INSERT ON ouvrages_hydrauliques BEGIN
UPDATE _ecriture SET creation_table='ouvrages_hydrauliques',creation_id=NEW.id WHERE id=1;
UPDATE ouvrages_hydrauliques SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_ouvrages_hydrauliques_UPDATE AFTER UPDATE OF id,type_id,designation,commentaire,date_debut,date_fin,geom_points,geom_lignes,geom_polygones,multi_explicite,ah_ouvrage_id,ah_stockage_id,valid,longueur,largeur_max,hauteur,annee_construction,cree_le,digue_id,ah_section_id,cote_id,position_id ON ouvrages_hydrauliques BEGIN
UPDATE ouvrages_hydrauliques SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_desordres_INSERT BEFORE INSERT ON desordres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur desordres')
WHERE NEW.geometry IS NOT NULL
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur desordres') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite desordres.rowid') WHERE EXISTS(SELECT 1 FROM desordres WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite desordres.id') WHERE EXISTS(SELECT 1 FROM desordres WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_desordres_UPDATE BEFORE UPDATE ON desordres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur desordres')
WHERE NEW.geometry IS NOT NULL AND NEW.geometry IS NOT OLD.geometry
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur desordres') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite desordres.rowid') WHERE EXISTS(SELECT 1 FROM desordres WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite desordres.id') WHERE EXISTS(SELECT 1 FROM desordres WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_desordres_DELETE BEFORE DELETE ON desordres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_desordres BEFORE UPDATE OF cree_le ON desordres BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_desordres BEFORE UPDATE OF cree_par ON desordres
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='desordres' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_desordres BEFORE UPDATE OF modifie_par,date_modification ON desordres BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_desordres BEFORE UPDATE OF version ON desordres BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_desordres_INSERT AFTER INSERT ON desordres BEGIN
UPDATE _ecriture SET creation_table='desordres',creation_id=NEW.id WHERE id=1;
UPDATE desordres SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_desordres_UPDATE AFTER UPDATE OF equipement_mesure_id,ouvrage_hydraulique_id,ouvrage_particulier_id,partie_physique_id,digue_id,ah_ouvrage_id,ah_section_id,ah_stockage_id,site_terrestre_id,id,type_desordre_id,categorie_desordre_id,designation,commentaire,lieu_dit,cote_id,position_id,source_id,date_debut,date_fin,geom_points,geom_lignes,geom_polygones,multi_explicite,valid,cree_le,cheminement_id,vegetation_id,structure_id ON desordres BEGIN
UPDATE desordres SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_observations_INSERT BEFORE INSERT ON observations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur observations') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite observations.rowid') WHERE EXISTS(SELECT 1 FROM observations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite observations.id') WHERE EXISTS(SELECT 1 FROM observations WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_observations_UPDATE BEFORE UPDATE ON observations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur observations') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite observations.rowid') WHERE EXISTS(SELECT 1 FROM observations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite observations.id') WHERE EXISTS(SELECT 1 FROM observations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_observations_DELETE BEFORE DELETE ON observations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_observations BEFORE UPDATE OF cree_le ON observations BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_observations BEFORE UPDATE OF cree_par ON observations
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='observations' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_observations BEFORE UPDATE OF modifie_par,date_modification ON observations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_observations BEFORE UPDATE OF version ON observations BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_observations_INSERT AFTER INSERT ON observations BEGIN
UPDATE _ecriture SET creation_table='observations',creation_id=NEW.id WHERE id=1;
UPDATE observations SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_observations_UPDATE AFTER UPDATE OF id,desordre_id,partie_physique_id,ouvrage_hydraulique_id,equipement_mesure_id,cheminement_id,vegetation_id,ouvrage_particulier_id,urgence_id,designation,date_observation,evolution,suite,suite_apporter_id,nombre_desordres,valid,cree_le,ah_ouvrage_id,ah_stockage_id,ah_section_id,site_terrestre_id,digue_id,structure_id ON observations BEGIN
UPDATE observations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_photos_INSERT BEFORE INSERT ON photos BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur photos') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite photos.rowid') WHERE EXISTS(SELECT 1 FROM photos WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite photos.id') WHERE EXISTS(SELECT 1 FROM photos WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_photos_UPDATE BEFORE UPDATE ON photos BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur photos') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite photos.rowid') WHERE EXISTS(SELECT 1 FROM photos WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite photos.id') WHERE EXISTS(SELECT 1 FROM photos WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_photos_DELETE BEFORE DELETE ON photos BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_photos BEFORE UPDATE OF cree_le ON photos BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_photos BEFORE UPDATE OF cree_par ON photos
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='photos' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_photos BEFORE UPDATE OF modifie_par,date_modification ON photos BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_photos BEFORE UPDATE OF version ON photos BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_photos_INSERT AFTER INSERT ON photos BEGIN
UPDATE _ecriture SET creation_table='photos',creation_id=NEW.id WHERE id=1;
UPDATE photos SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_photos_UPDATE AFTER UPDATE OF id,observation_id,prestation_id,ordre,date_photo,designation,commentaire,valid,storage_key,cree_le ON photos BEGIN
UPDATE photos SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_prestations_INSERT BEFORE INSERT ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations') WHERE NEW.id IS NULL OR NEW.position_id IS NULL OR NEW.cote_id IS NULL OR NEW.rive_id IS NULL OR NEW.cree_le IS NULL OR NEW.origine_mesures IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations.rowid') WHERE EXISTS(SELECT 1 FROM prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations.id') WHERE EXISTS(SELECT 1 FROM prestations WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_prestations_UPDATE BEFORE UPDATE ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations') WHERE NEW.id IS NULL OR NEW.position_id IS NULL OR NEW.cote_id IS NULL OR NEW.rive_id IS NULL OR NEW.cree_le IS NULL OR NEW.origine_mesures IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations.rowid') WHERE EXISTS(SELECT 1 FROM prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations.id') WHERE EXISTS(SELECT 1 FROM prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_prestations_DELETE BEFORE DELETE ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_prestations BEFORE UPDATE OF cree_le ON prestations BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_prestations BEFORE UPDATE OF cree_par ON prestations
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='prestations' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_prestations BEFORE UPDATE OF modifie_par,date_modification ON prestations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_prestations_INSERT AFTER INSERT ON prestations BEGIN
UPDATE _ecriture SET creation_table='prestations',creation_id=NEW.id WHERE id=1;
UPDATE prestations SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_prestations_UPDATE AFTER UPDATE OF cours_eau_id,digue_id,ah_stockage_id,ah_ouvrage_id,site_terrestre_id,partie_physique_id,cheminement_id,vegetation_id,id,designation,type_prestation_id,prestataire_id,statut_id,date_debut,date_fin,quantite,unite,description,geom,technicien_id,cree_le,origine_mesures,ah_section_id,structure_id,ouvrage_particulier_id,ouvrage_hydraulique_id,equipement_mesure_id,capture_le,cote_id,position_id,rive_id ON prestations BEGIN
UPDATE prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_contour_administratif_INSERT BEFORE INSERT ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite contour_administratif.rowid') WHERE EXISTS(SELECT 1 FROM contour_administratif WHERE rowid=NEW.rowid);
END;
CREATE TRIGGER garde_contour_administratif_UPDATE BEFORE UPDATE ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite contour_administratif.rowid') WHERE EXISTS(SELECT 1 FROM contour_administratif WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_contour_administratif_DELETE BEFORE DELETE ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_bassin_hydrographique_INSERT BEFORE INSERT ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite bassin_hydrographique.rowid') WHERE EXISTS(SELECT 1 FROM bassin_hydrographique WHERE rowid=NEW.rowid);
END;
CREATE TRIGGER garde_bassin_hydrographique_UPDATE BEFORE UPDATE ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite bassin_hydrographique.rowid') WHERE EXISTS(SELECT 1 FROM bassin_hydrographique WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_bassin_hydrographique_DELETE BEFORE DELETE ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_structures_constitutives_INSERT BEFORE INSERT ON structures_constitutives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur structures_constitutives')
WHERE NEW.geometry IS NOT NULL
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur structures_constitutives') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite structures_constitutives.rowid') WHERE EXISTS(SELECT 1 FROM structures_constitutives WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite structures_constitutives.id') WHERE EXISTS(SELECT 1 FROM structures_constitutives WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_structures_constitutives_UPDATE BEFORE UPDATE ON structures_constitutives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur structures_constitutives')
WHERE NEW.geometry IS NOT NULL AND NEW.geometry IS NOT OLD.geometry
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur structures_constitutives') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite structures_constitutives.rowid') WHERE EXISTS(SELECT 1 FROM structures_constitutives WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite structures_constitutives.id') WHERE EXISTS(SELECT 1 FROM structures_constitutives WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_structures_constitutives_DELETE BEFORE DELETE ON structures_constitutives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_structures_constitutives BEFORE UPDATE OF cree_le ON structures_constitutives BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_structures_constitutives BEFORE UPDATE OF cree_par ON structures_constitutives
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='structures_constitutives' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_structures_constitutives BEFORE UPDATE OF modifie_par,date_modification ON structures_constitutives BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_structures_constitutives BEFORE UPDATE OF version ON structures_constitutives BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_structures_constitutives_INSERT AFTER INSERT ON structures_constitutives BEGIN
UPDATE _ecriture SET creation_table='structures_constitutives',creation_id=NEW.id WHERE id=1;
UPDATE structures_constitutives SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_structures_constitutives_UPDATE AFTER UPDATE OF id,designation,commentaire,date_debut,date_fin,fonction_id,materiau_id,position_id,cote_id,source_id,valid,cree_le,type_structure_id,geom_lignes,geom_polygones,multi_explicite,digue_id,ah_ouvrage_id,ah_stockage_id,ah_section_id ON structures_constitutives BEGIN
UPDATE structures_constitutives SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_troncons_virtuels_INSERT BEFORE INSERT ON troncons_virtuels BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'UUID de secteur requis') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite troncons_virtuels.rowid') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite troncons_virtuels.id') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE id=NEW.id);
SELECT RAISE(ABORT,'Début de secteur déjà utilisé') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE digue_id=NEW.digue_id AND debut_m=NEW.debut_m);
END;
CREATE TRIGGER garde_troncons_virtuels_UPDATE BEFORE UPDATE ON troncons_virtuels BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'UUID de secteur requis') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite troncons_virtuels.rowid') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite troncons_virtuels.id') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE id=NEW.id AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Début de secteur déjà utilisé') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE digue_id=NEW.digue_id AND debut_m=NEW.debut_m AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_troncons_virtuels_DELETE BEFORE DELETE ON troncons_virtuels BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER orientation AFTER UPDATE OF geom ON cours_eau WHEN AsBinary(OLD.geom) IS NOT AsBinary(NEW.geom) BEGIN
UPDATE cours_eau SET direction=NULL WHERE id=NEW.id;
END;
-- Une copie nouvelle ou corrigée doit provenir de la cible explicitement choisie.
-- Les mises à jour ultérieures du patrimoine ne touchent pas aux clichés.
CREATE VIEW _emprises_rattachement AS
SELECT p.id AS prestation_id, o.geom_reference AS geom
FROM prestations p JOIN ah_sections o ON o.id=p.ah_section_id
UNION ALL
SELECT p.id AS prestation_id, o.geom AS geom
FROM prestations p JOIN ah_stockage o ON o.id=p.ah_stockage_id
UNION ALL
SELECT p.id AS prestation_id, o.geom AS geom
FROM prestations p JOIN ah_ouvrage o ON o.id=p.ah_ouvrage_id
UNION ALL
SELECT p.id AS prestation_id, o.geom AS geom
FROM prestations p JOIN cours_eau o ON o.id=p.cours_eau_id
UNION ALL
SELECT p.id AS prestation_id, o.geom AS geom
FROM prestations p JOIN digues o ON o.id=p.digue_id
UNION ALL
SELECT p.id AS prestation_id, o.geom AS geom
FROM prestations p JOIN sites_terrestres o ON o.id=p.site_terrestre_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN parties_physiques o ON o.id=p.partie_physique_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN structures_constitutives o ON o.id=p.structure_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN ouvrages_hydrauliques o ON o.id=p.ouvrage_hydraulique_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN ouvrages_particuliers o ON o.id=p.ouvrage_particulier_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN equipements_mesure o ON o.id=p.equipement_mesure_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN cheminements o ON o.id=p.cheminement_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN vegetation o ON o.id=p.vegetation_id;

CREATE TRIGGER verifier_emprise_insert AFTER INSERT ON prestations
WHEN NEW.origine_mesures='Patrimoine de rattachement'
 AND coalesce(NEW.ah_section_id,NEW.ah_stockage_id,NEW.ah_ouvrage_id,NEW.cours_eau_id,NEW.digue_id,NEW.site_terrestre_id,NEW.partie_physique_id,NEW.structure_id,NEW.ouvrage_hydraulique_id,NEW.ouvrage_particulier_id,NEW.equipement_mesure_id,NEW.cheminement_id,NEW.vegetation_id) IS NOT NULL
BEGIN
    SELECT RAISE(ABORT,'La géométrie capturée diffère du patrimoine sélectionné.')
    WHERE NOT EXISTS (SELECT 1 FROM _emprises_rattachement
                      WHERE prestation_id=NEW.id AND AsBinary(geom)=AsBinary(NEW.geom));
END;

CREATE TRIGGER verifier_emprise_update AFTER UPDATE ON prestations
WHEN NEW.origine_mesures='Patrimoine de rattachement'
 AND coalesce(NEW.ah_section_id,NEW.ah_stockage_id,NEW.ah_ouvrage_id,NEW.cours_eau_id,NEW.digue_id,NEW.site_terrestre_id,NEW.partie_physique_id,NEW.structure_id,NEW.ouvrage_hydraulique_id,NEW.ouvrage_particulier_id,NEW.equipement_mesure_id,NEW.cheminement_id,NEW.vegetation_id) IS NOT NULL AND (
      NEW.geom IS NOT OLD.geom OR
      NEW.capture_le IS NOT OLD.capture_le OR
      NEW.origine_mesures IS NOT OLD.origine_mesures OR
      NEW.ah_section_id IS NOT OLD.ah_section_id OR
      NEW.ah_stockage_id IS NOT OLD.ah_stockage_id OR
      NEW.ah_ouvrage_id IS NOT OLD.ah_ouvrage_id OR
      NEW.cours_eau_id IS NOT OLD.cours_eau_id OR
      NEW.digue_id IS NOT OLD.digue_id OR
      NEW.site_terrestre_id IS NOT OLD.site_terrestre_id OR
      NEW.partie_physique_id IS NOT OLD.partie_physique_id OR
      NEW.structure_id IS NOT OLD.structure_id OR
      NEW.ouvrage_hydraulique_id IS NOT OLD.ouvrage_hydraulique_id OR
      NEW.ouvrage_particulier_id IS NOT OLD.ouvrage_particulier_id OR
      NEW.equipement_mesure_id IS NOT OLD.equipement_mesure_id OR
      NEW.cheminement_id IS NOT OLD.cheminement_id OR
      NEW.vegetation_id IS NOT OLD.vegetation_id)
BEGIN
    SELECT RAISE(ABORT,'La géométrie capturée diffère du patrimoine sélectionné.')
    WHERE NOT EXISTS (SELECT 1 FROM _emprises_rattachement
                      WHERE prestation_id=NEW.id AND AsBinary(geom)=AsBinary(NEW.geom));
END;

CREATE TRIGGER mesures_coherentes BEFORE UPDATE OF nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis ON prestations BEGIN
SELECT RAISE(ABORT,'Les mesures sont calculées par la base') WHERE (NEW.nombre_points,NEW.longueur_m,NEW.surface_m2,NEW.type_geometrie,NEW.type_geometrie_postgis) IS NOT (SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis FROM _mesures WHERE id=OLD.id);
END;
CREATE TRIGGER mesures_insert AFTER INSERT ON prestations BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE id=NEW.id;
END;
CREATE TRIGGER mesures_update AFTER UPDATE OF geom ON prestations BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE id=NEW.id;
END;
-- Abscisses en mètres sur le tracé orienté propre de la digue.
CREATE VIEW qgis_troncons_virtuels_carte AS
SELECT s.*, ST_Line_Substring(d.geom, s.debut_m/ST_Length(d.geom),
                              s.fin_m/ST_Length(d.geom)) AS geom,
       s.rowid AS qgis_fid
FROM troncons_virtuels s JOIN digues d ON d.id=s.digue_id;

INSERT INTO views_geometry_columns VALUES
('qgis_troncons_virtuels_carte','geom','qgis_fid','digues','geom',1);

-- Une correction du tracé demande une nouvelle validation explicite des secteurs.
-- Retirer, puis réinsérer les bornes retenues dans la même transaction.
CREATE TRIGGER revalider_secteurs BEFORE UPDATE OF geom ON digues
WHEN OLD.geom IS NOT NEW.geom AND EXISTS (
    SELECT 1 FROM troncons_virtuels WHERE digue_id=OLD.id
) BEGIN
    SELECT RAISE(ABORT,'Retirez et revalidez les secteurs avant de corriger le tracé.');
END;

-- Le contexte doit être fermé avant COMMIT. Contrôler le découpage final permet
-- de redécouper plusieurs secteurs ensemble sans dépendre de l’ordre des UPDATE.
CREATE TRIGGER verifier_secteurs BEFORE DELETE ON _ecriture BEGIN
    SELECT RAISE(ABORT,'Contexte de création encore ouvert') WHERE OLD.creation_table IS NOT NULL;
    SELECT RAISE(ABORT,'Secteur hors du tracé propre de la digue.') WHERE EXISTS (
        SELECT 1 FROM troncons_virtuels s JOIN digues d ON d.id=s.digue_id
        WHERE d.geom IS NULL OR s.fin_m > ST_Length(d.geom)
    );
    SELECT RAISE(ABORT,'Deux secteurs de la digue se chevauchent.') WHERE EXISTS (
        SELECT 1 FROM troncons_virtuels a JOIN troncons_virtuels b
        ON b.digue_id=a.digue_id AND a.debut_m < b.debut_m AND b.debut_m < a.fin_m
    );
END;

CREATE INDEX digues_cours_eau_idx ON digues(cours_eau_id);
CREATE INDEX ah_cours_eau_idx ON ah(cours_eau_id);

PRAGMA application_id=1195724097;
PRAGMA user_version=909;
COMMIT;
