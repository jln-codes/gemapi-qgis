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
    digue_revalidee TEXT,
    reclassement TEXT CHECK(reclassement IS NULL OR json_valid(reclassement)),
    instant TEXT NOT NULL CHECK(length(instant)=32 AND substr(instant,20,1)='.'
        AND substr(instant,21,6) NOT GLOB '*[^0-9]*' AND substr(instant,27)='+00:00'
        AND strftime('%Y-%m-%dT%H:%M:%S',substr(instant,1,19),'+0 seconds') IS substr(instant,1,19)),
    emprises_a_controler TEXT NOT NULL DEFAULT '[]' CHECK(json_valid(emprises_a_controler)
        AND json_type(emprises_a_controler)='array'),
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
    libelle TEXT
) STRICT;

CREATE TABLE cotes (
    id TEXT PRIMARY KEY,
    libelle TEXT
) STRICT;

CREATE TABLE fonctions_structure (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE materiaux_structure (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE types_structure (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE positions (
    id TEXT PRIMARY KEY,
    libelle TEXT
) STRICT;

CREATE TABLE rives (
    id TEXT PRIMARY KEY,
    libelle TEXT
) STRICT;

CREATE TABLE suites_apporter (
    id TEXT PRIMARY KEY,
    libelle TEXT
) STRICT;

CREATE TABLE types_desordre (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE CHECK(length(code)=3 AND code GLOB '[A-Z][A-Z][A-Z]'
        AND code<>'DES' AND (code='IND')=(id='RefTypeDesordre:99')),
    categorie_id TEXT REFERENCES categories_desordre(id) ON DELETE RESTRICT,
    libelle TEXT
) STRICT;

CREATE TABLE types_equipement_mesure (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE types_ouvrage_hydraulique (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE types_ouvrage_particulier (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE natures_reseau (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE CHECK(code=id),
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE services_reseau (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE CHECK(code=id),
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE implantations_reseau (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE CHECK(code=id),
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE types_partie_physique (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL
) STRICT;



CREATE TABLE urgences (
    id TEXT PRIMARY KEY,
    libelle TEXT
) STRICT;

CREATE TABLE types_cheminement (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL
) STRICT;

CREATE TABLE familles_vegetation (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL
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
    designation TEXT NOT NULL CHECK(trim(designation,char(9,10,11,12,13,32))<>''),
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    categorie TEXT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))), geom BLOB CONSTRAINT ah_geom_924 CHECK (geom IS NULL OR (ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0 AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY' AND GeometryType(geom) IS 'MULTIPOLYGON')),
    CHECK (date_fin >= date_debut)
) STRICT;

CREATE TABLE ah_stockage (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    designation TEXT NOT NULL CHECK(trim(designation,char(9,10,11,12,13,32))<>''),
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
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
        AND GeometryType(geom) IN ('POLYGON')),
    CHECK (date_fin >= date_debut)
) STRICT;

CREATE TABLE ah_ouvrage (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    designation TEXT NOT NULL CHECK(trim(designation,char(9,10,11,12,13,32))<>''),
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT ah_ouvrage_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY'),
    CONSTRAINT ah_ouvrage_geometry_901 CHECK (
        ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0
        AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY'
        AND GeometryType(geom) IN ('LINESTRING')),
    CHECK (date_fin >= date_debut)
) STRICT;

CREATE TABLE milieux_naturels (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL CHECK(trim(designation,char(9,10,11,12,13,32))<>''),
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT milieux_naturels_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY' AND GeometryType(geom)='MULTIPOLYGON'),
    CONSTRAINT milieux_naturels_geometry_901 CHECK (
        ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0
        AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY'
        AND GeometryType(geom) IN ('MULTIPOLYGON')),
    CHECK (date_fin >= date_debut)
) STRICT;

CREATE TABLE cours_eau (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL CONSTRAINT cours_eau_nom_non_vide CHECK (trim(designation, char(9,10,11,12,13,32)) <> ''),
    source TEXT,
    type_ecoulement TEXT,
    direction INTEGER  CHECK(direction IN (0,1)),
    section INTEGER GENERATED ALWAYS AS (ST_NumGeometries(geom)) STORED CHECK(section BETWEEN -2147483648 AND 2147483647),
    valide INTEGER GENERATED ALWAYS AS (direction IS TRUE AND ST_NumGeometries(geom)=1) STORED NOT NULL CHECK(valide IN (0,1)),
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND CoordDimension(geom)='XY')
) STRICT;

CREATE TABLE systemes (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL CHECK(trim(designation,char(9,10,11,12,13,32))<>''),
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    commentaire TEXT,
    population_protegee INTEGER  CHECK(population_protegee BETWEEN -2147483648 AND 2147483647),
    classement TEXT,
    niveau_protection TEXT,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))), geom BLOB CONSTRAINT systemes_geom_924 CHECK (geom IS NULL OR (ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0 AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY' AND GeometryType(geom) IS 'MULTIPOLYGON')),
    CHECK (date_fin >= date_debut)
) STRICT;

CREATE TABLE digues (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    systeme_endiguement_id TEXT NOT NULL REFERENCES systemes(id) ON DELETE RESTRICT CHECK(length(systeme_endiguement_id)=36 AND systeme_endiguement_id=lower(systeme_endiguement_id) AND length(replace(systeme_endiguement_id,'-',''))=32 AND replace(systeme_endiguement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(systeme_endiguement_id,9,1)||substr(systeme_endiguement_id,14,1)||substr(systeme_endiguement_id,19,1)||substr(systeme_endiguement_id,24,1)='----'),
    cours_eau_id TEXT REFERENCES cours_eau(id) ON DELETE RESTRICT,
    designation TEXT NOT NULL CHECK (trim(designation) <> ''),
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    commentaire TEXT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    geom BLOB NOT NULL,
    longueur_m REAL GENERATED ALWAYS AS (ST_Length(geom)) VIRTUAL,
    CONSTRAINT digues_geometry_901 CHECK (
        ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0
        AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY'
        AND GeometryType(geom) IN ('LINESTRING') AND ST_Length(geom)>0),
    CHECK (date_fin >= date_debut)
) STRICT;


CREATE TABLE ah_sections (
    designation TEXT NOT NULL CHECK(trim(designation,char(9,10,11,12,13,32))<>''),
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    geom_reference BLOB NOT NULL,
    longueur_m REAL GENERATED ALWAYS AS (ST_Length(geom_reference)) VIRTUAL,
    version INTEGER NOT NULL DEFAULT 1 CHECK (version BETWEEN 1 AND 9007199254740991),
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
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
        AND GeometryType(geom_reference) IN ('LINESTRING')),
    CHECK (date_fin >= date_debut)
) STRICT;

CREATE TABLE parties_physiques (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_partie_id TEXT NOT NULL REFERENCES types_partie_physique(id) ON DELETE RESTRICT,
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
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
    designation TEXT,
    type_cheminement_id TEXT NOT NULL REFERENCES types_cheminement(id) ON DELETE RESTRICT,
    commentaire TEXT,
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    geom_lignes BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(geom_lignes)=1
             THEN ST_GeometryN(geom_lignes,1) ELSE geom_lignes END
    ) VIRTUAL NOT NULL,
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    milieu_naturel_id TEXT REFERENCES milieux_naturels(id) ON DELETE RESTRICT CHECK(length(milieu_naturel_id)=36 AND milieu_naturel_id=lower(milieu_naturel_id) AND length(replace(milieu_naturel_id,'-',''))=32 AND replace(milieu_naturel_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(milieu_naturel_id,9,1)||substr(milieu_naturel_id,14,1)||substr(milieu_naturel_id,19,1)||substr(milieu_naturel_id,24,1)='----'),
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
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (milieu_naturel_id IS NOT NULL)) = 1),
    CONSTRAINT cheminements_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('LINESTRING','MULTILINESTRING'))
) STRICT;

CREATE TABLE vegetation (
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT,
    famille_vegetation TEXT NOT NULL REFERENCES familles_vegetation(id) ON DELETE RESTRICT,
    invasive INTEGER NOT NULL DEFAULT 0 CHECK (invasive IN (0, 1)),
    commentaire TEXT,
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    geom_points BLOB,
    geom_lignes BLOB,
    geom_polygones BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(coalesce(geom_points,geom_lignes,geom_polygones))=1
             THEN ST_GeometryN(coalesce(geom_points,geom_lignes,geom_polygones),1) ELSE coalesce(geom_points,geom_lignes,geom_polygones) END
    ) VIRTUAL NOT NULL,
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    milieu_naturel_id TEXT REFERENCES milieux_naturels(id) ON DELETE RESTRICT CHECK(length(milieu_naturel_id)=36 AND milieu_naturel_id=lower(milieu_naturel_id) AND length(replace(milieu_naturel_id,'-',''))=32 AND replace(milieu_naturel_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(milieu_naturel_id,9,1)||substr(milieu_naturel_id,14,1)||substr(milieu_naturel_id,19,1)||substr(milieu_naturel_id,24,1)='----'),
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
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (milieu_naturel_id IS NOT NULL)) = 1),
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
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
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
    milieu_naturel_id TEXT REFERENCES milieux_naturels(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (milieu_naturel_id IS NOT NULL)) = 1),
    CONSTRAINT ouvrages_particuliers_dimension_unique CHECK ((geom_points IS NOT NULL) + (geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) = 1),
    CONSTRAINT ouvrages_particuliers_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))
) STRICT;

CREATE TABLE reseaux_equipements (
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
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
    nature_id TEXT NOT NULL DEFAULT 'IND' REFERENCES natures_reseau(id) ON DELETE RESTRICT,
    service_id TEXT NOT NULL DEFAULT 'IND' REFERENCES services_reseau(id) ON DELETE RESTRICT,
    implantation_id TEXT NOT NULL DEFAULT 'IND' REFERENCES implantations_reseau(id) ON DELETE RESTRICT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT,
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT,
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT,
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT,
    milieu_naturel_id TEXT REFERENCES milieux_naturels(id) ON DELETE RESTRICT,
    CHECK (date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (milieu_naturel_id IS NOT NULL)) = 1),
    CONSTRAINT reseaux_equipements_dimension_unique CHECK ((geom_points IS NOT NULL) + (geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) = 1),
    CONSTRAINT reseaux_equipements_geometry_901 CHECK (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))
) STRICT;

CREATE TABLE equipements_mesure (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_id TEXT NOT NULL REFERENCES types_equipement_mesure(id) ON DELETE RESTRICT,
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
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
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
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
    reseau_equipement_id TEXT REFERENCES reseaux_equipements(id) ON DELETE RESTRICT CHECK(length(reseau_equipement_id)=36 AND reseau_equipement_id=lower(reseau_equipement_id) AND length(replace(reseau_equipement_id,'-',''))=32 AND replace(reseau_equipement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(reseau_equipement_id,9,1)||substr(reseau_equipement_id,14,1)||substr(reseau_equipement_id,19,1)||substr(reseau_equipement_id,24,1)='----'),
    partie_physique_id TEXT REFERENCES parties_physiques(id) ON DELETE RESTRICT CHECK(length(partie_physique_id)=36 AND partie_physique_id=lower(partie_physique_id) AND length(replace(partie_physique_id,'-',''))=32 AND replace(partie_physique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(partie_physique_id,9,1)||substr(partie_physique_id,14,1)||substr(partie_physique_id,19,1)||substr(partie_physique_id,24,1)='----'),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    milieu_naturel_id TEXT REFERENCES milieux_naturels(id) ON DELETE RESTRICT CHECK(length(milieu_naturel_id)=36 AND milieu_naturel_id=lower(milieu_naturel_id) AND length(replace(milieu_naturel_id,'-',''))=32 AND replace(milieu_naturel_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(milieu_naturel_id,9,1)||substr(milieu_naturel_id,14,1)||substr(milieu_naturel_id,19,1)||substr(milieu_naturel_id,24,1)='----'),
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_desordre_id TEXT REFERENCES types_desordre(id) ON DELETE RESTRICT,
    categorie_desordre_id TEXT REFERENCES categories_desordre(id) ON DELETE RESTRICT,
    designation TEXT,
    commentaire TEXT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    geom_points BLOB,
    geom_lignes BLOB,
    geom_polygones BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(coalesce(geom_points,geom_lignes,geom_polygones))=1
             THEN ST_GeometryN(coalesce(geom_points,geom_lignes,geom_polygones),1) ELSE coalesce(geom_points,geom_lignes,geom_polygones) END
    ) VIRTUAL,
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
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (reseau_equipement_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (milieu_naturel_id IS NOT NULL)) = 1),
    CONSTRAINT desordres_dimension_unique CHECK ((geom_points IS NOT NULL) + (geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) <= 1),
    CHECK(geometry IS NOT NULL OR multi_explicite=0),
    CONSTRAINT desordres_geometry_901 CHECK (geometry IS NULL OR (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON')))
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
    reseau_equipement_id TEXT REFERENCES reseaux_equipements(id) ON DELETE RESTRICT CHECK(length(reseau_equipement_id)=36 AND reseau_equipement_id=lower(reseau_equipement_id) AND length(replace(reseau_equipement_id,'-',''))=32 AND replace(reseau_equipement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(reseau_equipement_id,9,1)||substr(reseau_equipement_id,14,1)||substr(reseau_equipement_id,19,1)||substr(reseau_equipement_id,24,1)='----'),
    urgence_id TEXT NOT NULL DEFAULT 'RefUrgence:99' REFERENCES urgences(id) ON DELETE RESTRICT,
    designation TEXT,
    date_observation TEXT NOT NULL CHECK(date_observation IS NULL OR (typeof(date_observation)='text' AND length(date_observation)=10 AND instr(date_observation,char(0))=0 AND date_observation>='0001-01-01' AND date(date_observation,'+0 days') IS date_observation)),
    commentaire TEXT,
    suite_apporter_id TEXT REFERENCES suites_apporter(id) ON DELETE RESTRICT,
    geom_points BLOB,
    geom_lignes BLOB,
    geom_polygones BLOB,
    multi_explicite INTEGER NOT NULL DEFAULT 0 CHECK(multi_explicite IN (0,1)),
    geometry BLOB GENERATED ALWAYS AS (
        CASE WHEN multi_explicite=0 AND ST_NumGeometries(coalesce(geom_points,geom_lignes,geom_polygones))=1
             THEN ST_GeometryN(coalesce(geom_points,geom_lignes,geom_polygones),1) ELSE coalesce(geom_points,geom_lignes,geom_polygones) END
    ) VIRTUAL,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    milieu_naturel_id TEXT REFERENCES milieux_naturels(id) ON DELETE RESTRICT CHECK(length(milieu_naturel_id)=36 AND milieu_naturel_id=lower(milieu_naturel_id) AND length(replace(milieu_naturel_id,'-',''))=32 AND replace(milieu_naturel_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(milieu_naturel_id,9,1)||substr(milieu_naturel_id,14,1)||substr(milieu_naturel_id,19,1)||substr(milieu_naturel_id,24,1)='----'),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT,
    structure_id TEXT REFERENCES structures_constitutives(id) ON DELETE RESTRICT,
    CONSTRAINT observations_dimension_unique CHECK ((geom_points IS NOT NULL) + (geom_lignes IS NOT NULL) + (geom_polygones IS NOT NULL) <= 1),
    CONSTRAINT observations_geometry CHECK (geometry IS NULL OR (
        ST_IsValid(geometry) IS 1 AND ST_IsEmpty(geometry) IS 0
        AND ST_SRID(geometry) IS /*storage_srid*/2154 AND CoordDimension(geometry) IS 'XY'
        AND GeometryType(geometry) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))),
    CHECK (geometry IS NOT NULL OR multi_explicite=0),
    CHECK (desordre_id IS NULL OR geometry IS NULL),
    CHECK (desordre_id IS NOT NULL OR urgence_id = 'RefUrgence:99'),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (reseau_equipement_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (milieu_naturel_id IS NOT NULL) + (desordre_id IS NOT NULL)) = 1)
) STRICT;

CREATE TABLE prestations (
    rive_id TEXT NOT NULL DEFAULT 'RefRive:99' REFERENCES rives(id) ON DELETE RESTRICT,
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
    cours_eau_id TEXT REFERENCES cours_eau(id) ON DELETE RESTRICT CHECK(length(cours_eau_id)=36 AND cours_eau_id=lower(cours_eau_id) AND length(replace(cours_eau_id,'-',''))=32 AND replace(cours_eau_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cours_eau_id,9,1)||substr(cours_eau_id,14,1)||substr(cours_eau_id,19,1)||substr(cours_eau_id,24,1)='----'),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    milieu_naturel_id TEXT REFERENCES milieux_naturels(id) ON DELETE RESTRICT CHECK(length(milieu_naturel_id)=36 AND milieu_naturel_id=lower(milieu_naturel_id) AND length(replace(milieu_naturel_id,'-',''))=32 AND replace(milieu_naturel_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(milieu_naturel_id,9,1)||substr(milieu_naturel_id,14,1)||substr(milieu_naturel_id,19,1)||substr(milieu_naturel_id,24,1)='----'),
    partie_physique_id TEXT REFERENCES parties_physiques(id) ON DELETE RESTRICT CHECK(length(partie_physique_id)=36 AND partie_physique_id=lower(partie_physique_id) AND length(replace(partie_physique_id,'-',''))=32 AND replace(partie_physique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(partie_physique_id,9,1)||substr(partie_physique_id,14,1)||substr(partie_physique_id,19,1)||substr(partie_physique_id,24,1)='----'),
    cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT CHECK(length(cheminement_id)=36 AND cheminement_id=lower(cheminement_id) AND length(replace(cheminement_id,'-',''))=32 AND replace(cheminement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cheminement_id,9,1)||substr(cheminement_id,14,1)||substr(cheminement_id,19,1)||substr(cheminement_id,24,1)='----'),
    vegetation_id TEXT REFERENCES vegetation(id) ON DELETE RESTRICT CHECK(length(vegetation_id)=36 AND vegetation_id=lower(vegetation_id) AND length(replace(vegetation_id,'-',''))=32 AND replace(vegetation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(vegetation_id,9,1)||substr(vegetation_id,14,1)||substr(vegetation_id,19,1)||substr(vegetation_id,24,1)='----'),
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT,
    type_prestation_id TEXT NOT NULL REFERENCES types_prestations(id) ON DELETE RESTRICT CHECK(length(type_prestation_id)=36 AND type_prestation_id=lower(type_prestation_id) AND length(replace(type_prestation_id,'-',''))=32 AND replace(type_prestation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(type_prestation_id,9,1)||substr(type_prestation_id,14,1)||substr(type_prestation_id,19,1)||substr(type_prestation_id,24,1)='----'),
    prestataire_id TEXT NOT NULL REFERENCES prestataires(id) ON DELETE RESTRICT CHECK(length(prestataire_id)=36 AND prestataire_id=lower(prestataire_id) AND length(replace(prestataire_id,'-',''))=32 AND replace(prestataire_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(prestataire_id,9,1)||substr(prestataire_id,14,1)||substr(prestataire_id,19,1)||substr(prestataire_id,24,1)='----'),
    statut_id TEXT NOT NULL REFERENCES statuts_prestations(id) ON DELETE RESTRICT CHECK(length(statut_id)=36 AND statut_id=lower(statut_id) AND length(replace(statut_id,'-',''))=32 AND replace(statut_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(statut_id,9,1)||substr(statut_id,14,1)||substr(statut_id,19,1)||substr(statut_id,24,1)='----'),
    date_debut TEXT NOT NULL CHECK(date_debut IS NULL OR (typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT NOT NULL CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    quantite TEXT CHECK(quantite IS NULL OR (CASE WHEN json_valid(quantite) THEN json_type(quantite) IN ('integer','real') ELSE quantite IN ('NaN','Infinity','-Infinity') END)),
    unite TEXT,
    description TEXT,
    geom BLOB,
    mode TEXT NOT NULL DEFAULT 'PROPRE' CHECK(mode IN ('PROPRE','PARENT','ASSOCIATIONS')),
    technicien_id TEXT NOT NULL REFERENCES techniciens(id) ON DELETE RESTRICT CHECK(length(technicien_id)=36 AND technicien_id=lower(technicien_id) AND length(replace(technicien_id,'-',''))=32 AND replace(technicien_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(technicien_id,9,1)||substr(technicien_id,14,1)||substr(technicien_id,19,1)||substr(technicien_id,24,1)='----'),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    controle_rattachement TEXT GENERATED ALWAYS AS (CASE WHEN (digue_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_stockage_id IS NOT NULL OR ah_section_id IS NOT NULL OR partie_physique_id IS NOT NULL OR structure_id IS NOT NULL OR ouvrage_particulier_id IS NOT NULL OR reseau_equipement_id IS NOT NULL OR ouvrage_hydraulique_id IS NOT NULL OR equipement_mesure_id IS NOT NULL OR cheminement_id IS NOT NULL OR vegetation_id IS NOT NULL OR milieu_naturel_id IS NOT NULL OR cours_eau_id IS NOT NULL) AND (cours_eau_id IS NOT NULL OR rive_id='RefRive:99') THEN id ELSE '' END) VIRTUAL REFERENCES prestations(id) DEFERRABLE INITIALLY DEFERRED,
    nombre_points INTEGER CHECK(nombre_points BETWEEN -2147483648 AND 2147483647),
    longueur_m REAL,
    surface_m2 REAL,
    surface_ha REAL GENERATED ALWAYS AS(surface_m2/10000.0) STORED,
    type_geometrie TEXT,
    type_geometrie_postgis TEXT,
    origine_mesures TEXT CHECK (origine_mesures IN ('Prestation','Patrimoine de rattachement','Objets associés')),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    structure_id TEXT REFERENCES structures_constitutives(id) ON DELETE RESTRICT,
    ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT,
    reseau_equipement_id TEXT REFERENCES reseaux_equipements(id) ON DELETE RESTRICT,
    ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT,
    equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT,
    capture_le TEXT CHECK (capture_le IS NULL OR (typeof(capture_le)='text' AND instr(capture_le,char(0))=0
        AND typeof(substr(capture_le,1,10))='text' AND length(substr(capture_le,1,10))=10 AND instr(substr(capture_le,1,10),char(0))=0 AND substr(capture_le,1,10)>='0001-01-01' AND date(substr(capture_le,1,10),'+0 days') IS substr(capture_le,1,10)
        AND substr(capture_le,11,9) GLOB 'T[0-2][0-9]:[0-5][0-9]:[0-5][0-9]'
        AND substr(capture_le,12,2)<='23'
        AND (substr(capture_le,20) IN ('Z','+00:00') OR
             (substr(capture_le,20,1)='.' AND (
                 (substr(capture_le,-1)='Z' AND length(capture_le) BETWEEN 22 AND 27
                  AND substr(capture_le,21,length(capture_le)-21) NOT GLOB '*[^0-9]*') OR
                 (substr(capture_le,-6)='+00:00' AND length(capture_le) BETWEEN 27 AND 32
                  AND substr(capture_le,21,length(capture_le)-26) NOT GLOB '*[^0-9]*')))))),
    CHECK((mode='PROPRE')=(geom IS NOT NULL)),
    CHECK((mode='PROPRE')=(origine_mesures IS NOT NULL)),
    CHECK((mode='PROPRE')=(capture_le IS NOT NULL)),
    CHECK(date_fin >= date_debut),
    CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (reseau_equipement_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (milieu_naturel_id IS NOT NULL) + (cours_eau_id IS NOT NULL)) <= 1),
    CONSTRAINT prestations_geometry_921 CHECK (geom IS NULL OR (
        ST_IsValid(geom) IS 1 AND ST_IsEmpty(geom) IS 0
        AND ST_SRID(geom) IS /*storage_srid*/2154 AND CoordDimension(geom) IS 'XY'
        AND (GeometryType(geom) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON')
             OR GeometryType(geom)='GEOMETRYCOLLECTION')))
) STRICT;

CREATE TABLE prestations_objets (
    desordre_id TEXT REFERENCES desordres(id) ON DELETE RESTRICT,
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    prestation_id TEXT NOT NULL REFERENCES prestations(id) ON DELETE RESTRICT,
    partie_physique_id TEXT REFERENCES parties_physiques(id) ON DELETE RESTRICT,
    structure_id TEXT REFERENCES structures_constitutives(id) ON DELETE RESTRICT,
    ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT,
    ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT,
    reseau_equipement_id TEXT REFERENCES reseaux_equipements(id) ON DELETE RESTRICT,
    equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT,
    cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT,
    vegetation_id TEXT REFERENCES vegetation(id) ON DELETE RESTRICT,
    cree_le TEXT NOT NULL CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    contribue_emprise INTEGER NOT NULL CHECK(contribue_emprise IN (0,1)),
    CHECK (((desordre_id IS NOT NULL) + (partie_physique_id IS NOT NULL) +
            (structure_id IS NOT NULL) +
            (ouvrage_hydraulique_id IS NOT NULL) +
            (ouvrage_particulier_id IS NOT NULL) +
            (reseau_equipement_id IS NOT NULL) +
            (equipement_mesure_id IS NOT NULL) +
            (cheminement_id IS NOT NULL) +
            (vegetation_id IS NOT NULL)) = 1)
) STRICT;

CREATE TABLE photos (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    observation_id TEXT REFERENCES observations(id) ON DELETE RESTRICT CHECK(length(observation_id)=36 AND observation_id=lower(observation_id) AND length(replace(observation_id,'-',''))=32 AND replace(observation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(observation_id,9,1)||substr(observation_id,14,1)||substr(observation_id,19,1)||substr(observation_id,24,1)='----'),
    prestation_id TEXT REFERENCES prestations(id) ON DELETE RESTRICT,
    date_photo TEXT  CHECK(date_photo IS NULL OR (typeof(date_photo)='text' AND length(date_photo)=10 AND instr(date_photo,char(0))=0 AND date_photo>='0001-01-01' AND date(date_photo,'+0 days') IS date_photo)),
    designation TEXT,
    commentaire TEXT,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    storage_key TEXT UNIQUE CHECK(storage_key IS NULL OR (typeof(storage_key)='text' AND instr(storage_key,char(0))=0 AND length(trim(storage_key,char(9,10,11,12,13,32,133,160,5760,8192,8193,8194,8195,8196,8197,8198,8199,8200,8201,8202,8232,8233,8239,8287,12288)))>0)),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK ((observation_id IS NOT NULL) + (prestation_id IS NOT NULL) = 1)
) STRICT;

CREATE TABLE contour_administratif (
    id INTEGER PRIMARY KEY CHECK(id=1),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    nom TEXT,
    surface_km2 REAL GENERATED ALWAYS AS (ST_Area(geom)/1000000.0) VIRTUAL,
    geom BLOB NOT NULL CHECK(ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0)
) STRICT;

CREATE TABLE bassin_hydrographique (
    id INTEGER PRIMARY KEY CHECK(id=1),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    nom TEXT,
    surface_km2 REAL GENERATED ALWAYS AS (ST_Area(geom)/1000000.0) VIRTUAL,
    geom BLOB NOT NULL CHECK(ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0)
) STRICT;

CREATE TABLE structures_constitutives (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT NOT NULL CHECK(typeof(date_debut)='text' AND length(date_debut)=10 AND instr(date_debut,char(0))=0 AND date_debut>='0001-01-01' AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT CHECK(date_fin IS NULL OR (typeof(date_fin)='text' AND length(date_fin)=10 AND instr(date_fin,char(0))=0 AND date_fin>='0001-01-01' AND date(date_fin,'+0 days') IS date_fin)),
    fonction_id TEXT REFERENCES fonctions_structure(id) ON DELETE RESTRICT,
    materiau_id TEXT REFERENCES materiaux_structure(id) ON DELETE RESTRICT,
    position_id TEXT NOT NULL DEFAULT 'RefPosition:99' REFERENCES positions(id) ON DELETE RESTRICT,
    cote_id TEXT NOT NULL DEFAULT 'RefCote:99' REFERENCES cotes(id) ON DELETE RESTRICT,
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
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    cree_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    modifie_par TEXT REFERENCES techniciens(id) ON DELETE RESTRICT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (typeof(julianday(date_modification))='real' AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    digue_id TEXT NOT NULL REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    debut_m REAL NOT NULL,
    CHECK (0 <= debut_m),
    UNIQUE (digue_id,debut_m)
) STRICT;

-- Typmods, SRID et index R-tree.

SELECT RecoverGeometryColumn('ah','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');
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
SELECT RecoverGeometryColumn('observations','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('observations','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('observations','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('digues','geom',/*storage_srid*/2154,'LINESTRING','XY');
SELECT RecoverGeometryColumn('equipements_mesure','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('ouvrages_hydrauliques','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('ouvrages_hydrauliques','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('ouvrages_hydrauliques','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('ouvrages_particuliers','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('ouvrages_particuliers','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('ouvrages_particuliers','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('reseaux_equipements','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('reseaux_equipements','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('reseaux_equipements','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('parties_physiques','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('parties_physiques','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('prestations','geom',/*storage_srid*/2154,'GEOMETRY','XY');
SELECT RecoverGeometryColumn('milieux_naturels','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('systemes','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('structures_constitutives','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('structures_constitutives','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');
SELECT RecoverGeometryColumn('vegetation','geom_points',/*storage_srid*/2154,'MULTIPOINT','XY');
SELECT RecoverGeometryColumn('vegetation','geom_lignes',/*storage_srid*/2154,'MULTILINESTRING','XY');
SELECT RecoverGeometryColumn('vegetation','geom_polygones',/*storage_srid*/2154,'MULTIPOLYGON','XY');

SELECT CreateSpatialIndex('ah','geom');
SELECT CreateSpatialIndex('ah_ouvrage','geom');
SELECT CreateSpatialIndex('ah_sections','geom_reference');
SELECT CreateSpatialIndex('ah_stockage','geom');
SELECT CreateSpatialIndex('cheminements','geom_lignes');
SELECT CreateSpatialIndex('communes','geom');
SELECT CreateSpatialIndex('cours_eau','geom');
SELECT CreateSpatialIndex('desordres','geom_points');
SELECT CreateSpatialIndex('desordres','geom_lignes');
SELECT CreateSpatialIndex('desordres','geom_polygones');
SELECT CreateSpatialIndex('observations','geom_points');
SELECT CreateSpatialIndex('observations','geom_lignes');
SELECT CreateSpatialIndex('observations','geom_polygones');
SELECT CreateSpatialIndex('digues','geom');
SELECT CreateSpatialIndex('equipements_mesure','geom_points');
SELECT CreateSpatialIndex('ouvrages_hydrauliques','geom_points');
SELECT CreateSpatialIndex('ouvrages_hydrauliques','geom_lignes');
SELECT CreateSpatialIndex('ouvrages_hydrauliques','geom_polygones');
SELECT CreateSpatialIndex('ouvrages_particuliers','geom_points');
SELECT CreateSpatialIndex('ouvrages_particuliers','geom_lignes');
SELECT CreateSpatialIndex('ouvrages_particuliers','geom_polygones');
SELECT CreateSpatialIndex('reseaux_equipements','geom_points');
SELECT CreateSpatialIndex('reseaux_equipements','geom_lignes');
SELECT CreateSpatialIndex('reseaux_equipements','geom_polygones');
SELECT CreateSpatialIndex('parties_physiques','geom_lignes');
SELECT CreateSpatialIndex('parties_physiques','geom_polygones');
SELECT CreateSpatialIndex('prestations','geom');
SELECT CreateSpatialIndex('milieux_naturels','geom');
SELECT CreateSpatialIndex('systemes','geom');
SELECT CreateSpatialIndex('structures_constitutives','geom_lignes');
SELECT CreateSpatialIndex('structures_constitutives','geom_polygones');
SELECT CreateSpatialIndex('vegetation','geom_points');
SELECT CreateSpatialIndex('vegetation','geom_lignes');
SELECT CreateSpatialIndex('vegetation','geom_polygones');

ALTER TABLE digues ADD COLUMN valid INTEGER NOT NULL DEFAULT 0 CHECK(valid IN (0,1));
ALTER TABLE ah ADD COLUMN valid INTEGER NOT NULL DEFAULT 0 CHECK(valid IN (0,1));
ALTER TABLE ah_ouvrage ADD COLUMN valid INTEGER NOT NULL DEFAULT 0 CHECK(valid IN (0,1));
ALTER TABLE ah_stockage ADD COLUMN valid INTEGER NOT NULL DEFAULT 0 CHECK(valid IN (0,1));
ALTER TABLE milieux_naturels ADD COLUMN valid INTEGER NOT NULL DEFAULT 0 CHECK(valid IN (0,1));
ALTER TABLE prestations ADD COLUMN valid INTEGER NOT NULL DEFAULT 0 CHECK(valid IN (0,1));
ALTER TABLE _ecriture ADD COLUMN designation_famille TEXT;
ALTER TABLE _ecriture ADD COLUMN designation_perimetre TEXT;

CREATE INDEX ah_sections_ah_idx ON ah_sections (ah_id);
CREATE INDEX ah_ouvrage_ah_idx ON ah_ouvrage (ah_id);
CREATE INDEX ah_stockage_ah_id_idx ON ah_stockage (ah_id);
CREATE INDEX cheminements_ah_ouvrage_id_idx ON cheminements (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);
CREATE INDEX cheminements_ah_section_id_idx ON cheminements (ah_section_id) WHERE (ah_section_id IS NOT NULL);
CREATE INDEX cheminements_ah_stockage_id_idx ON cheminements (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);
CREATE INDEX cheminements_digue_id_idx ON cheminements (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX cheminements_milieu_naturel_id_idx ON cheminements (milieu_naturel_id) WHERE (milieu_naturel_id IS NOT NULL);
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
CREATE INDEX desordres_reseau_equipement_id_idx ON desordres (reseau_equipement_id) WHERE (reseau_equipement_id IS NOT NULL);
CREATE INDEX desordres_partie_physique_id_idx ON desordres (partie_physique_id) WHERE (partie_physique_id IS NOT NULL);
CREATE INDEX desordres_position_id_idx ON desordres (position_id) WHERE position_id IS NOT NULL;
CREATE INDEX desordres_milieu_naturel_id_idx ON desordres (milieu_naturel_id) WHERE (milieu_naturel_id IS NOT NULL);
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
CREATE INDEX observations_reseau_equipement_id_idx ON observations (reseau_equipement_id) WHERE (reseau_equipement_id IS NOT NULL);
CREATE INDEX observations_partie_physique_id_idx ON observations (partie_physique_id) WHERE (partie_physique_id IS NOT NULL);
CREATE INDEX observations_milieu_naturel_id_idx ON observations (milieu_naturel_id) WHERE (milieu_naturel_id IS NOT NULL);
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
CREATE INDEX ouvrages_particuliers_milieu_naturel_id_idx ON ouvrages_particuliers (milieu_naturel_id) WHERE milieu_naturel_id IS NOT NULL;
CREATE INDEX reseaux_equipements_ah_ouvrage_id_idx ON reseaux_equipements (ah_ouvrage_id) WHERE ah_ouvrage_id IS NOT NULL;
CREATE INDEX reseaux_equipements_ah_section_id_idx ON reseaux_equipements (ah_section_id) WHERE ah_section_id IS NOT NULL;
CREATE INDEX reseaux_equipements_ah_stockage_id_idx ON reseaux_equipements (ah_stockage_id) WHERE ah_stockage_id IS NOT NULL;
CREATE INDEX reseaux_equipements_digue_id_idx ON reseaux_equipements (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX reseaux_equipements_milieu_naturel_id_idx ON reseaux_equipements (milieu_naturel_id) WHERE milieu_naturel_id IS NOT NULL;
CREATE INDEX ouvrages_particuliers_type_id_idx ON ouvrages_particuliers (type_id) WHERE type_id IS NOT NULL;
CREATE INDEX reseaux_equipements_nature_id_idx ON reseaux_equipements (nature_id);
CREATE INDEX reseaux_equipements_service_id_idx ON reseaux_equipements (service_id);
CREATE INDEX reseaux_equipements_implantation_id_idx ON reseaux_equipements (implantation_id);
CREATE INDEX parties_physiques_ah_ouvrage_id_idx ON parties_physiques (ah_ouvrage_id) WHERE ah_ouvrage_id IS NOT NULL;
CREATE INDEX parties_physiques_ah_section_id_idx ON parties_physiques (ah_section_id) WHERE ah_section_id IS NOT NULL;
CREATE INDEX parties_physiques_cote_id_idx ON parties_physiques (cote_id) WHERE cote_id IS NOT NULL;
CREATE INDEX parties_physiques_digue_id_idx ON parties_physiques (digue_id);
CREATE INDEX parties_physiques_type_partie_id_idx ON parties_physiques (type_partie_id);
CREATE UNIQUE INDEX prestations_objets_desordre_idx ON prestations_objets(desordre_id,prestation_id) WHERE desordre_id IS NOT NULL;
CREATE INDEX prestations_objets_prestation_idx ON prestations_objets (prestation_id);
CREATE UNIQUE INDEX prestations_objets_partie_physique_id_idx
ON prestations_objets (partie_physique_id, prestation_id) WHERE partie_physique_id IS NOT NULL;
CREATE UNIQUE INDEX prestations_objets_structure_id_idx
ON prestations_objets (structure_id, prestation_id) WHERE structure_id IS NOT NULL;
CREATE UNIQUE INDEX prestations_objets_ouvrage_hydraulique_id_idx
ON prestations_objets (ouvrage_hydraulique_id, prestation_id) WHERE ouvrage_hydraulique_id IS NOT NULL;
CREATE UNIQUE INDEX prestations_objets_ouvrage_particulier_id_idx
ON prestations_objets (ouvrage_particulier_id, prestation_id) WHERE ouvrage_particulier_id IS NOT NULL;
CREATE UNIQUE INDEX prestations_objets_reseau_equipement_id_idx
ON prestations_objets (reseau_equipement_id, prestation_id) WHERE reseau_equipement_id IS NOT NULL;
CREATE UNIQUE INDEX prestations_objets_equipement_mesure_id_idx
ON prestations_objets (equipement_mesure_id, prestation_id) WHERE equipement_mesure_id IS NOT NULL;
CREATE UNIQUE INDEX prestations_objets_cheminement_id_idx
ON prestations_objets (cheminement_id, prestation_id) WHERE cheminement_id IS NOT NULL;
CREATE UNIQUE INDEX prestations_objets_vegetation_id_idx
ON prestations_objets (vegetation_id, prestation_id) WHERE vegetation_id IS NOT NULL;
CREATE INDEX photos_observation_id_idx ON photos (observation_id, date_photo DESC, id);
CREATE INDEX photos_prestation_id_idx ON photos (prestation_id, date_photo DESC, id);
CREATE INDEX prestations_ah_ouvrage_id_idx ON prestations (ah_ouvrage_id);
CREATE INDEX prestations_ah_section_id_idx ON prestations (ah_section_id);
CREATE INDEX prestations_ah_stockage_id_idx ON prestations (ah_stockage_id);
CREATE INDEX prestations_cheminement_id_idx ON prestations (cheminement_id) WHERE (cheminement_id IS NOT NULL);
CREATE INDEX prestations_cours_eau_id_idx ON prestations (cours_eau_id);
CREATE INDEX prestations_digue_id_idx ON prestations (digue_id);
CREATE INDEX prestations_equipement_mesure_id_idx ON prestations (equipement_mesure_id) WHERE equipement_mesure_id IS NOT NULL;
CREATE INDEX prestations_ouvrage_hydraulique_id_idx ON prestations (ouvrage_hydraulique_id) WHERE ouvrage_hydraulique_id IS NOT NULL;
CREATE INDEX prestations_ouvrage_particulier_id_idx ON prestations (ouvrage_particulier_id) WHERE ouvrage_particulier_id IS NOT NULL;
CREATE INDEX prestations_reseau_equipement_id_idx ON prestations (reseau_equipement_id) WHERE reseau_equipement_id IS NOT NULL;
CREATE INDEX prestations_partie_physique_id_idx ON prestations (partie_physique_id) WHERE (partie_physique_id IS NOT NULL);
CREATE INDEX prestations_prestataire_idx ON prestations (prestataire_id);
CREATE INDEX prestations_milieu_naturel_id_idx ON prestations (milieu_naturel_id);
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
CREATE INDEX structures_constitutives_type_structure_id_idx ON structures_constitutives (type_structure_id);
CREATE INDEX vegetation_ah_ouvrage_id_idx ON vegetation (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);
CREATE INDEX vegetation_ah_section_id_idx ON vegetation (ah_section_id) WHERE (ah_section_id IS NOT NULL);
CREATE INDEX vegetation_ah_stockage_id_idx ON vegetation (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);
CREATE INDEX vegetation_digue_id_idx ON vegetation (digue_id) WHERE digue_id IS NOT NULL;
CREATE INDEX vegetation_famille_vegetation_idx ON vegetation (famille_vegetation);
CREATE INDEX vegetation_milieu_naturel_id_idx ON vegetation (milieu_naturel_id) WHERE (milieu_naturel_id IS NOT NULL);

-- Support technique commun aux contrôles et clichés hydrographiques.
CREATE VIEW _axes AS
SELECT id, designation, geom, ST_GeometryN(geom,1) AS ligne,
       coalesce(direction=1 AND valide=1 AND ST_IsSimple(ST_GeometryN(geom,1))=1
           AND ST_IsClosed(ST_GeometryN(geom,1))=0 AND ST_Length(geom)>0,0) AS admissible
FROM cours_eau;

-- Les dessins propres restent seuls dans les tables physiques.
CREATE VIEW v_desordres_geometrie AS
SELECT p.id,p.rowid AS qgis_fid,coalesce(p.geometry,CASE
        WHEN p.ah_section_id IS NOT NULL THEN (SELECT o.geom_reference FROM ah_sections o WHERE o.id=p.ah_section_id)
        WHEN p.ah_stockage_id IS NOT NULL THEN (SELECT o.geom FROM ah_stockage o WHERE o.id=p.ah_stockage_id)
        WHEN p.ah_ouvrage_id IS NOT NULL THEN (SELECT o.geom FROM ah_ouvrage o WHERE o.id=p.ah_ouvrage_id)
        WHEN p.digue_id IS NOT NULL THEN (SELECT o.geom FROM digues o WHERE o.id=p.digue_id)
        WHEN p.milieu_naturel_id IS NOT NULL THEN (SELECT o.geom FROM milieux_naturels o WHERE o.id=p.milieu_naturel_id)
        WHEN p.partie_physique_id IS NOT NULL THEN (SELECT o.geometry FROM parties_physiques o WHERE o.id=p.partie_physique_id)
        WHEN p.structure_id IS NOT NULL THEN (SELECT o.geometry FROM structures_constitutives o WHERE o.id=p.structure_id)
        WHEN p.ouvrage_hydraulique_id IS NOT NULL THEN (SELECT o.geometry FROM ouvrages_hydrauliques o WHERE o.id=p.ouvrage_hydraulique_id)
        WHEN p.ouvrage_particulier_id IS NOT NULL THEN (SELECT o.geometry FROM ouvrages_particuliers o WHERE o.id=p.ouvrage_particulier_id)
        WHEN p.reseau_equipement_id IS NOT NULL THEN (SELECT o.geometry FROM reseaux_equipements o WHERE o.id=p.reseau_equipement_id)
        WHEN p.equipement_mesure_id IS NOT NULL THEN (SELECT o.geometry FROM equipements_mesure o WHERE o.id=p.equipement_mesure_id)
        WHEN p.cheminement_id IS NOT NULL THEN (SELECT o.geometry FROM cheminements o WHERE o.id=p.cheminement_id)
        WHEN p.vegetation_id IS NOT NULL THEN (SELECT o.geometry FROM vegetation o WHERE o.id=p.vegetation_id)
    END) AS geometry
FROM desordres p;

CREATE VIEW v_observations_geometrie AS
SELECT p.id,p.rowid AS qgis_fid,
    CASE WHEN p.desordre_id IS NOT NULL THEN
        (SELECT d.geometry FROM v_desordres_geometrie d WHERE d.id=p.desordre_id)
    ELSE coalesce(p.geometry,CASE
        WHEN p.ah_section_id IS NOT NULL THEN (SELECT o.geom_reference FROM ah_sections o WHERE o.id=p.ah_section_id)
        WHEN p.ah_stockage_id IS NOT NULL THEN (SELECT o.geom FROM ah_stockage o WHERE o.id=p.ah_stockage_id)
        WHEN p.ah_ouvrage_id IS NOT NULL THEN (SELECT o.geom FROM ah_ouvrage o WHERE o.id=p.ah_ouvrage_id)
        WHEN p.digue_id IS NOT NULL THEN (SELECT o.geom FROM digues o WHERE o.id=p.digue_id)
        WHEN p.milieu_naturel_id IS NOT NULL THEN (SELECT o.geom FROM milieux_naturels o WHERE o.id=p.milieu_naturel_id)
        WHEN p.partie_physique_id IS NOT NULL THEN (SELECT o.geometry FROM parties_physiques o WHERE o.id=p.partie_physique_id)
        WHEN p.structure_id IS NOT NULL THEN (SELECT o.geometry FROM structures_constitutives o WHERE o.id=p.structure_id)
        WHEN p.ouvrage_hydraulique_id IS NOT NULL THEN (SELECT o.geometry FROM ouvrages_hydrauliques o WHERE o.id=p.ouvrage_hydraulique_id)
        WHEN p.ouvrage_particulier_id IS NOT NULL THEN (SELECT o.geometry FROM ouvrages_particuliers o WHERE o.id=p.ouvrage_particulier_id)
        WHEN p.reseau_equipement_id IS NOT NULL THEN (SELECT o.geometry FROM reseaux_equipements o WHERE o.id=p.reseau_equipement_id)
        WHEN p.equipement_mesure_id IS NOT NULL THEN (SELECT o.geometry FROM equipements_mesure o WHERE o.id=p.equipement_mesure_id)
        WHEN p.cheminement_id IS NOT NULL THEN (SELECT o.geometry FROM cheminements o WHERE o.id=p.cheminement_id)
        WHEN p.vegetation_id IS NOT NULL THEN (SELECT o.geometry FROM vegetation o WHERE o.id=p.vegetation_id)
    END) END AS geometry
FROM observations p;

CREATE VIEW v_prestations_geometrie AS
SELECT p.id,p.rowid AS qgis_fid,CASE p.mode
    WHEN 'PROPRE' THEN p.geom
    WHEN 'PARENT' THEN (SELECT r.geom FROM _emprises_rattachement r WHERE r.prestation_id=p.id)
    WHEN 'ASSOCIATIONS' THEN (SELECT e.geom FROM v_emprises_associations e WHERE e.prestation_id=p.id)
END AS geom
FROM prestations p;

-- Les mesures publiques sont résolues sur la géométrie effective.
CREATE VIEW prestations_carte AS
SELECT p.rive_id,
    p.position_id,
    p.cote_id,
    p.cours_eau_id,
    p.digue_id,
    p.ah_stockage_id,
    p.ah_ouvrage_id,
    p.milieu_naturel_id,
    p.partie_physique_id,
    p.cheminement_id,
    p.vegetation_id,
    p.id,
    p.designation,
    p.type_prestation_id,
    p.prestataire_id,
    p.statut_id,
    p.date_debut,
    p.date_fin,
    p.quantite,
    p.unite,
    p.description,
    p.technicien_id,
    p.cree_le,
    p.cree_par,
    p.modifie_par,
    p.date_modification,
    p.controle_rattachement,
    p.origine_mesures,
    p.ah_section_id,
    p.structure_id,
    p.ouvrage_particulier_id,
    p.reseau_equipement_id,
    p.ouvrage_hydraulique_id,
    p.equipement_mesure_id,
    p.capture_le,
    p.mode,p.rowid AS qgis_fid,g.geom,
    m.nombre_points,m.longueur_m,m.surface_m2,m.surface_m2/10000.0 AS surface_ha,
    m.type_geometrie,m.type_geometrie_postgis,p.valid
FROM prestations p JOIN v_prestations_geometrie g ON g.id=p.id
JOIN v_mesures_prestations m ON m.id=p.id;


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
    p.cours_eau_id, p.digue_id, p.ah_stockage_id, p.ah_ouvrage_id, p.milieu_naturel_id, p.partie_physique_id, p.structure_id, p.ouvrage_particulier_id,p.reseau_equipement_id,
    p.ouvrage_hydraulique_id, p.equipement_mesure_id, p.capture_le, p.cheminement_id, p.vegetation_id,
    p.nombre_points,
    p.mode, p.origine_mesures,
    p.ah_section_id,p.valid
FROM prestations_carte AS p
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
SELECT 'milieux_naturels', milieu_naturel_id, 'ouvrages_particuliers', id FROM ouvrages_particuliers WHERE milieu_naturel_id IS NOT NULL
UNION ALL
SELECT 'milieux_naturels', milieu_naturel_id, 'reseaux_equipements', id FROM reseaux_equipements WHERE milieu_naturel_id IS NOT NULL
UNION ALL
SELECT 'milieux_naturels', milieu_naturel_id, 'cheminements', id FROM cheminements WHERE milieu_naturel_id IS NOT NULL
UNION ALL
SELECT 'milieux_naturels', milieu_naturel_id, 'vegetation', id FROM vegetation WHERE milieu_naturel_id IS NOT NULL
UNION ALL
SELECT 'milieux_naturels', milieu_naturel_id, 'desordres', id FROM desordres WHERE milieu_naturel_id IS NOT NULL
UNION ALL
SELECT 'milieux_naturels', milieu_naturel_id, 'observations', id FROM observations WHERE milieu_naturel_id IS NOT NULL
UNION ALL
SELECT 'milieux_naturels', milieu_naturel_id, 'prestations', id FROM prestations WHERE milieu_naturel_id IS NOT NULL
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
SELECT 'ah_sections', ah_section_id, 'reseaux_equipements', id FROM reseaux_equipements WHERE ah_section_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'ouvrages_particuliers', id FROM ouvrages_particuliers WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_stockage', ah_stockage_id, 'reseaux_equipements', id FROM reseaux_equipements WHERE ah_stockage_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'ouvrages_particuliers', id FROM ouvrages_particuliers WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'ah_ouvrage', ah_ouvrage_id, 'reseaux_equipements', id FROM reseaux_equipements WHERE ah_ouvrage_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'ouvrages_particuliers', id FROM ouvrages_particuliers WHERE digue_id IS NOT NULL
UNION ALL
SELECT 'digues', digue_id, 'reseaux_equipements', id FROM reseaux_equipements WHERE digue_id IS NOT NULL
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
SELECT 'reseaux_equipements', reseau_equipement_id, 'desordres', id FROM desordres WHERE reseau_equipement_id IS NOT NULL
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
SELECT 'reseaux_equipements', reseau_equipement_id, 'observations', id FROM observations WHERE reseau_equipement_id IS NOT NULL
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
SELECT 'reseaux_equipements', reseau_equipement_id, 'prestations', id FROM prestations WHERE reseau_equipement_id IS NOT NULL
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

-- Les liens secondaires restent hors du graphe des filiations principales.
CREATE VIEW v_ascendance_desordres (desordre_id, famille, objet_id) AS
WITH RECURSIVE ascendance(desordre_id, famille, objet_id) AS (
    SELECT objet_id,parent_famille,parent_id FROM v_liens_patrimoine WHERE famille='desordres'
    UNION
    SELECT a.desordre_id,l.parent_famille,l.parent_id
    FROM ascendance a JOIN v_liens_patrimoine l ON l.famille=a.famille AND l.objet_id=a.objet_id
)
SELECT desordre_id,famille,objet_id FROM ascendance;

CREATE VIEW _identites_classement(famille,id,geometry,cree_le,cree_par,valid) AS
SELECT 'parties_physiques',id,geometry,cree_le,cree_par,valid FROM parties_physiques
UNION ALL
SELECT 'structures_constitutives',id,geometry,cree_le,cree_par,valid FROM structures_constitutives
UNION ALL
SELECT 'ouvrages_hydrauliques',id,geometry,cree_le,cree_par,valid FROM ouvrages_hydrauliques
UNION ALL
SELECT 'ouvrages_particuliers',id,geometry,cree_le,cree_par,valid FROM ouvrages_particuliers
UNION ALL
SELECT 'reseaux_equipements',id,geometry,cree_le,cree_par,valid FROM reseaux_equipements
UNION ALL
SELECT 'equipements_mesure',id,geometry,cree_le,cree_par,valid FROM equipements_mesure
UNION ALL
SELECT 'cheminements',id,geometry,cree_le,cree_par,valid FROM cheminements
UNION ALL
SELECT 'vegetation',id,geometry,cree_le,cree_par,valid FROM vegetation
UNION ALL
SELECT 'desordres',id,geometry,cree_le,cree_par,valid FROM desordres;

CREATE VIEW _objets_association_prestation AS
SELECT a.id, a.prestation_id, CASE
        WHEN a.desordre_id IS NOT NULL THEN 'desordres'
        WHEN a.partie_physique_id IS NOT NULL THEN 'parties_physiques'
        WHEN a.structure_id IS NOT NULL THEN 'structures_constitutives'
        WHEN a.ouvrage_hydraulique_id IS NOT NULL THEN 'ouvrages_hydrauliques'
        WHEN a.ouvrage_particulier_id IS NOT NULL THEN 'ouvrages_particuliers'
        WHEN a.reseau_equipement_id IS NOT NULL THEN 'reseaux_equipements'
        WHEN a.equipement_mesure_id IS NOT NULL THEN 'equipements_mesure'
        WHEN a.cheminement_id IS NOT NULL THEN 'cheminements'
        WHEN a.vegetation_id IS NOT NULL THEN 'vegetation' END AS famille,
       coalesce(a.desordre_id,a.partie_physique_id, a.structure_id, a.ouvrage_hydraulique_id, a.ouvrage_particulier_id,a.reseau_equipement_id, a.equipement_mesure_id, a.cheminement_id, a.vegetation_id) AS objet_id,
       coalesce(d.geometry,c0.geometry, c1.geometry, c2.geometry, c3.geometry, c7.geometry, c4.geometry, c5.geometry, c6.geometry) AS geom, a.contribue_emprise
FROM prestations_objets a
LEFT JOIN v_desordres_geometrie d ON d.id=a.desordre_id
LEFT JOIN parties_physiques c0 ON c0.id=a.partie_physique_id
LEFT JOIN structures_constitutives c1 ON c1.id=a.structure_id
LEFT JOIN ouvrages_hydrauliques c2 ON c2.id=a.ouvrage_hydraulique_id
LEFT JOIN ouvrages_particuliers c3 ON c3.id=a.ouvrage_particulier_id
LEFT JOIN reseaux_equipements c7 ON c7.id=a.reseau_equipement_id
LEFT JOIN equipements_mesure c4 ON c4.id=a.equipement_mesure_id
LEFT JOIN cheminements c5 ON c5.id=a.cheminement_id
LEFT JOIN vegetation c6 ON c6.id=a.vegetation_id;

CREATE VIEW v_prestations_objets AS
SELECT a.id AS association_id, a.prestation_id, p.parent_famille AS patrimoine_famille,
       p.parent_id AS patrimoine_id, a.famille, a.objet_id, f.origine_mesures, a.contribue_emprise
FROM _objets_association_prestation a
JOIN v_liens_patrimoine p ON p.famille='prestations' AND p.objet_id=a.prestation_id
JOIN prestations f ON f.id=a.prestation_id;

-- L’ordre des liens stabilise le résultat produit par le même moteur spatial.
-- Une source seule garde sa géométrie exacte, y compris son type multiple.
CREATE VIEW v_emprises_associations AS
SELECT p.id AS prestation_id, 'Objets associés' AS origine_mesures,
    (SELECT count(*) FROM prestations_objets a WHERE a.prestation_id=p.id AND a.contribue_emprise=1) AS nombre_objets,
    (SELECT CASE WHEN sum(geometries)=sum(nombre) AND count(geom)=count(*)
                 THEN CASE WHEN count(*)=1 THEN geom ELSE ST_Collect(geom) END END
     FROM (
        SELECT ST_Dimension(geom) AS dimension, count(*) AS nombre, count(geom) AS geometries,
               CASE WHEN count(*)=1 THEN geom ELSE ST_Union(geom) END AS geom
        FROM (SELECT * FROM _objets_association_prestation
              WHERE prestation_id=p.id AND contribue_emprise=1 ORDER BY id)
        GROUP BY ST_Dimension(geom)
        ORDER BY dimension
     )) AS geom
FROM prestations p
WHERE EXISTS (SELECT 1 FROM prestations_objets a WHERE a.prestation_id=p.id AND a.contribue_emprise=1);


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

-- Le numéro est partagé par une digue, un AH entier ou un milieu naturel, sans remonter au SE.
CREATE VIEW v_perimetres_numerotation (famille, objet_id, famille_principale, principal_id) AS
WITH RECURSIVE perimetres(famille, objet_id, racine, identifiant) AS (
    SELECT 'digues', id, 'digues', id FROM digues
    UNION ALL SELECT 'ah', id, 'ah', id FROM ah
    UNION ALL SELECT 'milieux_naturels', id, 'milieux_naturels', id FROM milieux_naturels
    UNION ALL
    SELECT l.famille, l.objet_id, p.racine, p.identifiant
    FROM perimetres p JOIN v_liens_patrimoine l
      ON (p.famille,p.objet_id)=(l.parent_famille,l.parent_id)
    WHERE l.famille IN ('ah_sections','ah_ouvrage','ah_stockage','parties_physiques',
        'structures_constitutives','ouvrages_hydrauliques','ouvrages_particuliers','reseaux_equipements',
        'equipements_mesure','cheminements','vegetation')
)
SELECT * FROM perimetres;

CREATE VIEW v_numerotation_objets (famille, id, famille_principale, principal_id, prefixe, designation) AS
WITH objets(famille, id, prefixe, designation) AS MATERIALIZED (
    SELECT 'parties_physiques', o.id, coalesce(nullif(nullif(trim(r.libelle),''),'Indéfini'),'Partie physique'), o.designation
    FROM parties_physiques o LEFT JOIN types_partie_physique r ON r.id=o.type_partie_id AND r.id<>'INDETERMINE'
    UNION ALL
    SELECT 'structures_constitutives', o.id, coalesce(nullif(nullif(trim(r.libelle),''),'Indéfini'),'Structure constitutive'), o.designation
    FROM structures_constitutives o LEFT JOIN types_structure r ON r.id=o.type_structure_id
    UNION ALL
    SELECT 'ouvrages_hydrauliques', o.id, coalesce(nullif(nullif(trim(r.libelle),''),'Indéfini'),'Ouvrage hydraulique'), o.designation
    FROM ouvrages_hydrauliques o LEFT JOIN types_ouvrage_hydraulique r ON r.id=o.type_id
    UNION ALL
    SELECT 'ouvrages_particuliers', o.id,
           CASE WHEN r.id='BAR' AND r.libelle='Barrière / chaîne' THEN 'Barrière'
                ELSE coalesce(nullif(nullif(trim(r.libelle),''),'Indéfini'),'Ouvrage particulier') END, o.designation
    FROM ouvrages_particuliers o LEFT JOIN types_ouvrage_particulier r ON r.id=o.type_id
    UNION ALL
    SELECT 'reseaux_equipements', o.id, r.code, o.designation
    FROM reseaux_equipements o JOIN natures_reseau r ON r.id=o.nature_id
    UNION ALL
    SELECT 'equipements_mesure', o.id, coalesce(nullif(nullif(trim(r.libelle),''),'Indéfini'),'Équipement de mesure'), o.designation
    FROM equipements_mesure o LEFT JOIN types_equipement_mesure r ON r.id=o.type_id AND r.id<>'IND'
    UNION ALL
    SELECT 'cheminements', o.id, coalesce(nullif(nullif(trim(r.libelle),''),'Indéfini'),'Cheminement'), o.designation
    FROM cheminements o LEFT JOIN types_cheminement r ON r.id=o.type_cheminement_id
    UNION ALL
    SELECT 'vegetation', o.id, coalesce(nullif(nullif(trim(r.libelle),''),'Indéfini'),'Végétation'), o.designation
    FROM vegetation o LEFT JOIN familles_vegetation r ON r.id=o.famille_vegetation
    UNION ALL
    SELECT 'desordres', o.id, coalesce(r.code,'IND'), o.designation
    FROM desordres o LEFT JOIN types_desordre r ON r.id=o.type_desordre_id
)
SELECT o.famille, o.id, p.famille_principale, p.principal_id, o.prefixe, o.designation
FROM objets o JOIN v_liens_patrimoine l ON (l.famille,l.objet_id)=(o.famille,o.id)
JOIN v_perimetres_numerotation p ON (p.famille,p.objet_id)=(l.parent_famille,l.parent_id);

-- Comparaison littérale du préfixe, même en présence de tirets ou de caractères de motif.
-- Les noms personnalisés déjà occupés réservent aussi leur numéro.
CREATE VIEW _designations_proposees AS
WITH noms AS MATERIALIZED (SELECT * FROM v_numerotation_objets)
SELECT n.famille, n.id, n.prefixe || '-' || (1 + coalesce((
        SELECT max(CAST(substr(x.designation,length(n.prefixe)+2) AS INTEGER)) FROM noms x
        WHERE (x.famille,x.famille_principale,x.principal_id)=(n.famille,n.famille_principale,n.principal_id)
          AND substr(x.designation,1,length(n.prefixe)+1)=n.prefixe || '-'
          AND substr(x.designation,length(n.prefixe)+2) GLOB '[0-9]*'
          AND substr(x.designation,length(n.prefixe)+2) NOT GLOB '*[^0-9]*'
    ),0)) AS proposition
FROM noms n WHERE nullif(trim(n.designation,char(9,10,11,12,13,32)),'') IS NULL;

CREATE VIEW v_objets_patrimoine (famille, objet_id, designation) AS
WITH objets(famille, objet_id, nom, detail) AS MATERIALIZED (
    SELECT 'systemes', id, nullif(trim(designation),''), 'Système' FROM systemes o
    UNION ALL
    SELECT 'digues', id, nullif(trim(designation),''), 'Digue' FROM digues o
    UNION ALL
    SELECT 'ah', id, nullif(trim(designation),''), 'Aménagement hydraulique' FROM ah o
    UNION ALL
    SELECT 'ah_sections', id, nullif(trim(designation),''), 'Section AH' FROM ah_sections o
    UNION ALL
    SELECT 'ah_ouvrage', id, nullif(trim(designation),''), 'Ouvrage AH' FROM ah_ouvrage o
    UNION ALL
    SELECT 'ah_stockage', id, nullif(trim(designation),''), 'Stockage AH' FROM ah_stockage o
    UNION ALL
    SELECT 'milieux_naturels', id, nullif(trim(designation),''), 'Milieu naturel' FROM milieux_naturels o
    UNION ALL
    SELECT 'cours_eau', id, nullif(trim(designation),''), 'Cours d’eau' FROM cours_eau o
    UNION ALL
    SELECT 'troncons_virtuels', id, nullif(trim(designation),''), printf('Tronçon %.2f – %.2f m',debut_m,fin_m) FROM v_bornes_troncons o
    UNION ALL
    SELECT 'parties_physiques', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM types_partie_physique r WHERE r.id=o.type_partie_id AND r.libelle <> 'Indéfini'),'Partie physique')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'') FROM parties_physiques o
    UNION ALL
    SELECT 'structures_constitutives', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM types_structure r WHERE r.id=o.type_structure_id AND r.libelle <> 'Indéfini'),'Structure constitutive')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM positions r WHERE r.id=o.position_id AND r.libelle<>'Indéfini'),'') FROM structures_constitutives o
    UNION ALL
    SELECT 'ouvrages_hydrauliques', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM types_ouvrage_hydraulique r WHERE r.id=o.type_id AND r.libelle <> 'Indéfini'),'Ouvrage hydraulique')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM positions r WHERE r.id=o.position_id AND r.libelle<>'Indéfini'),'') FROM ouvrages_hydrauliques o
    UNION ALL
    SELECT 'ouvrages_particuliers', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM types_ouvrage_particulier r WHERE r.id=o.type_id AND r.libelle <> 'Indéfini'),'Ouvrage particulier')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM positions r WHERE r.id=o.position_id AND r.libelle<>'Indéfini'),'') FROM ouvrages_particuliers o
    UNION ALL
    SELECT 'reseaux_equipements', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM natures_reseau r WHERE r.id=o.nature_id AND r.libelle <> 'Indéfini'),'Réseau ou équipement')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM positions r WHERE r.id=o.position_id AND r.libelle<>'Indéfini'),'') FROM reseaux_equipements o
    UNION ALL
    SELECT 'equipements_mesure', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM types_equipement_mesure r WHERE r.id=o.type_id AND r.libelle <> 'Indéfini'),'Équipement de mesure')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM positions r WHERE r.id=o.position_id AND r.libelle<>'Indéfini'),'') FROM equipements_mesure o
    UNION ALL
    SELECT 'cheminements', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM types_cheminement r WHERE r.id=o.type_cheminement_id AND r.libelle <> 'Indéfini'),'Cheminement')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM positions r WHERE r.id=o.position_id AND r.libelle<>'Indéfini'),'') FROM cheminements o
    UNION ALL
    SELECT 'vegetation', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM familles_vegetation r WHERE r.id=o.famille_vegetation AND r.libelle <> 'Indéfini'),'Végétation')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM positions r WHERE r.id=o.position_id AND r.libelle<>'Indéfini'),'') FROM vegetation o
    UNION ALL
    SELECT 'desordres', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM types_desordre r WHERE r.id=o.type_desordre_id AND r.code<>'IND'),'Désordre')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM positions r WHERE r.id=o.position_id AND r.libelle<>'Indéfini'),'') FROM desordres o
    UNION ALL
    SELECT 'prestations', id, nullif(trim(designation),''), coalesce((SELECT r.libelle FROM types_prestations r WHERE r.id=o.type_prestation_id AND r.libelle <> 'Indéfini'),'Prestation')
        || coalesce(' · ' || o.date_debut,'')
        || coalesce(' · ' || (SELECT r.libelle FROM cotes r WHERE r.id=o.cote_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM positions r WHERE r.id=o.position_id AND r.libelle<>'Indéfini'),'')
        || coalesce(' · ' || (SELECT r.libelle FROM rives r WHERE r.id=o.rive_id AND r.libelle<>'Indéfini'),'') FROM prestations o
    UNION ALL
    SELECT 'observations', id, nullif(trim(designation),''), 'Observation'
        || coalesce(' · ' || o.date_observation,'') FROM observations o
    UNION ALL
    SELECT 'photos', id, nullif(trim(designation),''), 'Photographie'
        || coalesce(' · ' || o.date_photo,'') FROM photos o
), libelles AS (
    SELECT o.famille, o.objet_id,
           coalesce(o.nom, o.detail || coalesce(' · ' || coalesce(p.nom,p.detail),'')) AS titre
    FROM objets o
    LEFT JOIN v_liens_patrimoine l ON o.nom IS NULL AND (l.famille,l.objet_id)=(o.famille,o.objet_id)
    LEFT JOIN objets p ON (p.famille,p.objet_id)=(l.parent_famille,l.parent_id)
)
SELECT famille, objet_id, titre || CASE WHEN count(*) OVER (PARTITION BY famille,titre)>1
    THEN ' [' || substr(objet_id,1,8) || ']' ELSE '' END
FROM libelles;

CREATE VIEW v_references_photographiques (famille, objet_id, chemin, commentaire) AS
SELECT 'photos', id, storage_key, commentaire FROM photos WHERE nullif(trim(storage_key),'') IS NOT NULL;

CREATE VIEW prestations__ah AS
SELECT substr(h,1,8)||'-'||substr(h,9,4)||'-'||substr(h,13,4)||'-'||substr(h,17,4)||'-'||substr(h,21) AS id, prestation_id, ah_id
FROM (
    SELECT MD5Checksum('prestations__ah:' || objet_id || ':' || unite_id) AS h,
           objet_id AS prestation_id, unite_id AS ah_id
    FROM v_patrimoine_administratif WHERE unite='ah' AND famille='prestations'
);

CREATE VIEW prestations__milieux_naturels AS
SELECT substr(h,1,8)||'-'||substr(h,9,4)||'-'||substr(h,13,4)||'-'||substr(h,17,4)||'-'||substr(h,21) AS id, prestation_id, milieu_naturel_id
FROM (
SELECT MD5Checksum('prestations__milieux_naturels:' || links.prestation_id || ':' || links.milieu_naturel_id) AS h,
       links.prestation_id, links.milieu_naturel_id
FROM (
    SELECT id AS prestation_id, milieu_naturel_id FROM prestations WHERE milieu_naturel_id IS NOT NULL
    UNION ALL
    SELECT p.id, enfant.milieu_naturel_id FROM prestations p
    JOIN ouvrages_particuliers enfant ON enfant.id=p.ouvrage_particulier_id WHERE enfant.milieu_naturel_id IS NOT NULL
    UNION ALL
    SELECT p.id, enfant.milieu_naturel_id FROM prestations p
    JOIN reseaux_equipements enfant ON enfant.id=p.reseau_equipement_id WHERE enfant.milieu_naturel_id IS NOT NULL
    UNION ALL
    SELECT p.id, enfant.milieu_naturel_id FROM prestations p
    JOIN cheminements enfant ON enfant.id=p.cheminement_id WHERE enfant.milieu_naturel_id IS NOT NULL
    UNION ALL
    SELECT p.id, enfant.milieu_naturel_id FROM prestations p
    JOIN vegetation enfant ON enfant.id=p.vegetation_id WHERE enfant.milieu_naturel_id IS NOT NULL
) AS links
);

-- Mesures de la seule emprise enregistrée.
CREATE VIEW _mesures AS
WITH support AS (SELECT id, geom, GeometryType(geom) AS type FROM prestations)
SELECT id,
    ST_NPoints(ST_CollectionExtract(geom,1)) AS nombre_points,
    ST_Length(ST_CollectionExtract(geom,2)) AS longueur_m,
    ST_Area(ST_CollectionExtract(geom,3)) AS surface_m2,
    CASE WHEN type IN ('POINT','MULTIPOINT') THEN 'Point'
         WHEN type IN ('LINESTRING','MULTILINESTRING') THEN 'Ligne'
         WHEN type IN ('POLYGON','MULTIPOLYGON') THEN 'Polygone'
         WHEN type='GEOMETRYCOLLECTION' THEN 'Mixte' END AS type_geometrie,
    CASE type WHEN 'POINT' THEN 'ST_Point' WHEN 'MULTIPOINT' THEN 'ST_MultiPoint'
        WHEN 'LINESTRING' THEN 'ST_LineString' WHEN 'MULTILINESTRING' THEN 'ST_MultiLineString'
        WHEN 'POLYGON' THEN 'ST_Polygon' WHEN 'MULTIPOLYGON' THEN 'ST_MultiPolygon'
        WHEN 'GEOMETRYCOLLECTION' THEN 'ST_GeometryCollection' END AS type_geometrie_postgis
FROM support;

CREATE VIEW v_mesures_prestations AS
WITH support AS (SELECT id, geom, GeometryType(geom) AS type FROM v_prestations_geometrie)
SELECT id,
    ST_NPoints(ST_CollectionExtract(geom,1)) AS nombre_points,
    ST_Length(ST_CollectionExtract(geom,2)) AS longueur_m,
    ST_Area(ST_CollectionExtract(geom,3)) AS surface_m2,
    CASE WHEN type IN ('POINT','MULTIPOINT') THEN 'Point'
         WHEN type IN ('LINESTRING','MULTILINESTRING') THEN 'Ligne'
         WHEN type IN ('POLYGON','MULTIPOLYGON') THEN 'Polygone'
         WHEN type='GEOMETRYCOLLECTION' THEN 'Mixte' END AS type_geometrie,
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

CREATE VIEW qgis_prestations__milieux_naturels AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations__milieux_naturels v JOIN prestations p ON p.id=v.prestation_id;

CREATE VIEW qgis_desordres_effectifs_points AS
SELECT d.*,CastToMulti(ST_CollectionExtract(v.geometry,1)) AS geom_effective,d.rowid AS qgis_fid
FROM desordres d JOIN v_desordres_geometrie v ON v.id=d.id
WHERE ST_CollectionExtract(v.geometry,1) IS NOT NULL;

CREATE VIEW qgis_prestations_carte_points AS
SELECT p.rive_id,
       p.position_id,
       p.cote_id,
       p.cours_eau_id,
       p.digue_id,
       p.ah_stockage_id,
       p.ah_ouvrage_id,
       p.milieu_naturel_id,
       p.partie_physique_id,
       p.cheminement_id,
       p.vegetation_id,
       p.id,
       p.designation,
       p.type_prestation_id,
       p.prestataire_id,
       p.statut_id,
       p.date_debut,
       p.date_fin,
       p.quantite,
       p.unite,
       p.description,
       CastToMulti(ST_CollectionExtract(p.geom,1)) AS geom,
       p.technicien_id,
       p.cree_le,
       p.cree_par,
       p.modifie_par,
       p.date_modification,
       p.controle_rattachement,
       p.nombre_points,
       p.longueur_m,
       p.surface_m2,
       p.surface_ha,
       p.type_geometrie,
       p.type_geometrie_postgis,
       p.mode, p.origine_mesures,
       p.ah_section_id,
       p.structure_id,
       p.ouvrage_particulier_id,
       p.reseau_equipement_id,
       p.ouvrage_hydraulique_id,
       p.equipement_mesure_id,
       p.capture_le, p.qgis_fid
FROM prestations_carte p
WHERE ST_CollectionExtract(p.geom,1) IS NOT NULL;

CREATE VIEW qgis_desordres_effectifs_lignes AS
SELECT d.*,CastToMulti(ST_CollectionExtract(v.geometry,2)) AS geom_effective,d.rowid AS qgis_fid
FROM desordres d JOIN v_desordres_geometrie v ON v.id=d.id
WHERE ST_CollectionExtract(v.geometry,2) IS NOT NULL;

CREATE VIEW qgis_prestations_carte_lignes AS
SELECT p.rive_id,
       p.position_id,
       p.cote_id,
       p.cours_eau_id,
       p.digue_id,
       p.ah_stockage_id,
       p.ah_ouvrage_id,
       p.milieu_naturel_id,
       p.partie_physique_id,
       p.cheminement_id,
       p.vegetation_id,
       p.id,
       p.designation,
       p.type_prestation_id,
       p.prestataire_id,
       p.statut_id,
       p.date_debut,
       p.date_fin,
       p.quantite,
       p.unite,
       p.description,
       CastToMulti(ST_CollectionExtract(p.geom,2)) AS geom,
       p.technicien_id,
       p.cree_le,
       p.cree_par,
       p.modifie_par,
       p.date_modification,
       p.controle_rattachement,
       p.nombre_points,
       p.longueur_m,
       p.surface_m2,
       p.surface_ha,
       p.type_geometrie,
       p.type_geometrie_postgis,
       p.mode, p.origine_mesures,
       p.ah_section_id,
       p.structure_id,
       p.ouvrage_particulier_id,
       p.reseau_equipement_id,
       p.ouvrage_hydraulique_id,
       p.equipement_mesure_id,
       p.capture_le, p.qgis_fid
FROM prestations_carte p
WHERE ST_CollectionExtract(p.geom,2) IS NOT NULL;

CREATE VIEW qgis_desordres_effectifs_polygones AS
SELECT d.*,CastToMulti(ST_CollectionExtract(v.geometry,3)) AS geom_effective,d.rowid AS qgis_fid
FROM desordres d JOIN v_desordres_geometrie v ON v.id=d.id
WHERE ST_CollectionExtract(v.geometry,3) IS NOT NULL;

CREATE VIEW qgis_prestations_carte_polygones AS
SELECT p.rive_id,
       p.position_id,
       p.cote_id,
       p.cours_eau_id,
       p.digue_id,
       p.ah_stockage_id,
       p.ah_ouvrage_id,
       p.milieu_naturel_id,
       p.partie_physique_id,
       p.cheminement_id,
       p.vegetation_id,
       p.id,
       p.designation,
       p.type_prestation_id,
       p.prestataire_id,
       p.statut_id,
       p.date_debut,
       p.date_fin,
       p.quantite,
       p.unite,
       p.description,
       CastToMulti(ST_CollectionExtract(p.geom,3)) AS geom,
       p.technicien_id,
       p.cree_le,
       p.cree_par,
       p.modifie_par,
       p.date_modification,
       p.controle_rattachement,
       p.nombre_points,
       p.longueur_m,
       p.surface_m2,
       p.surface_ha,
       p.type_geometrie,
       p.type_geometrie_postgis,
       p.mode, p.origine_mesures,
       p.ah_section_id,
       p.structure_id,
       p.ouvrage_particulier_id,
       p.reseau_equipement_id,
       p.ouvrage_hydraulique_id,
       p.equipement_mesure_id,
       p.capture_le, p.qgis_fid
FROM prestations_carte p
WHERE ST_CollectionExtract(p.geom,3) IS NOT NULL;

INSERT INTO views_geometry_columns VALUES
('qgis_desordres_effectifs_points','geom_effective','qgis_fid','_qgis_types','points',1),
('qgis_prestations_carte_points','geom','qgis_fid','_qgis_types','points',1),
('qgis_desordres_effectifs_lignes','geom_effective','qgis_fid','_qgis_types','lignes',1),
('qgis_prestations_carte_lignes','geom','qgis_fid','_qgis_types','lignes',1),
('qgis_desordres_effectifs_polygones','geom_effective','qgis_fid','_qgis_types','polygones',1),
('qgis_prestations_carte_polygones','geom','qgis_fid','_qgis_types','polygones',1);

INSERT INTO prestataires (id, nom, cree_le) VALUES
    ('aebba0c1-bc1e-54f1-96e6-04fdb65983e0', 'Indéfini', '2026-01-01T00:00:00.000000+00:00');
INSERT INTO prestations_categorie (id, libelle, ordre) VALUES
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', 'Entretien', 1),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'Génie écologique', 2),
    ('324e9306-b81b-54fa-be90-d05495939b28', 'Travaux', 3),
    ('201d4529-4053-5002-b96f-3c2ed1c846e9', 'Maintenance et exploitation', 4),
    ('9c35773b-275f-5d24-a335-de716c53c1c9', 'Surveillance', 5),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', 'Études et investigations', 6),
    ('324d1f9d-f9de-537e-9ff9-65dd09e65efd', 'Indéfini', 7);
INSERT INTO types_prestations (categorie_id, id, code, libelle, actif, cree_le) VALUES
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', 'b6ea0cbd-54ef-5bb8-9cc4-42af05fe876e', 'FAUCHE', 'Fauche', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', '2010dd3d-a35e-59b9-b66b-f381ccb26384', 'FAUCARDAGE', 'Faucardage', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', '1813f26d-9240-52b1-aac7-bc3fd52a1afa', 'ENTRETIEN_GENERAL', 'Entretien général', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', 'd8737de6-7a5e-5892-afc4-b51f5e882e26', 'DEBROUSSAILLAGE', 'Débroussaillage', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', '6d6fa494-e36e-5ba5-bc50-dbf256d4fc7d', 'ELAGAGE', 'Élagage', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', '27da313c-421f-5a9d-9fdf-d9578940f7dd', 'ABATTAGE', 'Abattage', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', '4bddcb9b-2264-51e1-867d-1dfef7f2aa8b', 'DESSOUCHAGE', 'Dessouchage', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', 'f08106be-e059-59e4-947f-fa3969f79bcf', 'TAILLE_DE_HAIE', 'Taille de haie', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', 'dbd87969-e4ec-5a62-8635-f9e81e3f14db', 'TRAITEMENT_DE_VEGETATION_INVASIVE', 'Traitement de végétation invasive', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', 'cf98e704-4949-54b9-aa02-b65b55e8b83d', 'EMBACLES', 'Retrait d''embâcles', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', '272003ca-7006-5f4b-b5ac-f6d84281a3e2', 'CURAGE', 'Curage', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', 'bb8988db-0812-5761-9442-f424951d7c67', 'HYDROCURAGE', 'Hydrocurage', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', '0d3f7178-78c8-5493-8a36-e6f7cc3226c1', 'ENLEVEMENT_DE_DECHETS', 'Enlèvement de déchets', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', 'd78bfb5e-6fff-5710-b44f-165bb2b884b0', 'TRAITEMENT_DE_TERRIERS', 'Traitement de terriers', 1, NULL),
    ('577b2e19-8506-5d9d-833e-d1d69dcb292a', '45c5637e-5ecd-5674-9abd-8d06fa794e76', 'NETTOYAGE', 'Nettoyage', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'e2659d31-52c3-5f87-884e-56eedd7e1ee9', 'PLANTATION', 'Plantation', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'f2ac51bb-f905-5db8-b30b-c94818c060a3', 'POSE_DE_FASCINES', 'Pose de fascines', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', '632ef3d4-8490-57af-8c71-eda2876ec939', 'POSE_DE_CAISSONS_VEGETALISES', 'Pose de caissons végétalisés', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'a80b9525-e60d-509a-9714-d8964a5e6111', 'POSE_DE_GEOTEXTILE', 'Pose de géotextile', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', '2d26484c-fdb6-54c2-965e-54630c5d23ab', 'CONFORTEMENT_DE_BERGE', 'Confortement de berge', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', '888d8da5-535d-50c7-9e6f-f814974d9d4a', 'TRESSAGE_VEGETAL', 'Tressage végétal', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'bfc724ed-3941-516f-ab00-989892e6c660', 'CREATION_DE_BANQUETTES_VEGETALISEES', 'Création de banquettes végétalisées', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', '0dc2e6ce-b59c-5c0c-963c-81938b86d3f8', 'REMEANDRAGE', 'Reméandrage', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', '987f040d-2208-5ac8-85c0-77f1864e9e1c', 'RECHARGE_GRANULOMETRIQUE', 'Recharge granulométrique', 1, NULL),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'b2484f23-2b44-52e2-9176-fb10d9093761', 'CREATION_DE_MARES', 'Création de mares', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '1845570f-bae1-5a8f-a1d6-bbad1a8bc439', 'CONFORTEMENT', 'Confortement', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '19f8de16-cdc8-5c99-8f92-a16545c9323b', 'REPARATION', 'Réparation', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '3ff0f619-bea7-59e6-a048-1703d221dab6', 'TERRASSEMENT', 'Terrassement', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '3835a3e8-269b-5012-a12b-03fb2d79c1a1', 'POSE_D_EQUIPEMENT', 'Pose d''équipement', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '9f06d3ce-0520-59e6-a848-265a84adeee4', 'POSE_D_ENROCHEMENTS', 'Pose d''enrochements', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', 'f3400376-014b-5845-9df8-ff5eff96b388', 'POSE_DE_GABIONS', 'Pose de gabions', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '004f75ef-9b13-597d-9d7e-4753dff851d4', 'POSE_DE_PALPLANCHES', 'Pose de palplanches', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '8ad6e33c-d4fc-557c-9033-559add88f4c2', 'REMBLAIEMENT', 'Remblaiement', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '59d7b7c7-c586-533f-86bf-87db151a7077', 'REPRISE_DE_MACONNERIE', 'Reprise de maçonnerie', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '95206086-7912-5f94-a482-e4f2571b541b', 'CREATION_DE_MERLON', 'Création de merlon', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', 'fc7ffb2e-e042-5f7c-a689-c40a2d514a0e', 'POSE_DE_CANALISATION', 'Pose de canalisation', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '19427623-b485-5944-a75d-b1f90ad4f69a', 'POSE_DE_GEOMEMBRANE', 'Pose de géomembrane', 1, NULL),
    ('324e9306-b81b-54fa-be90-d05495939b28', '5f4f448e-f026-5cc7-aeb1-cc4d182c6e25', 'REPROFILAGE', 'Reprofilage', 1, NULL),
    ('201d4529-4053-5002-b96f-3c2ed1c846e9', '2a6729e7-3708-59f0-a2bc-932e269d8b95', 'CONTROLE_DE_FONCTIONNEMENT', 'Contrôle de fonctionnement', 1, NULL),
    ('201d4529-4053-5002-b96f-3c2ed1c846e9', '638860d2-078a-58be-8391-4bc9730954fc', 'MANOEUVRE_D_OUVRAGE', 'Manœuvre d''ouvrage', 1, NULL),
    ('201d4529-4053-5002-b96f-3c2ed1c846e9', 'f8f5f7b2-f6e7-5740-88b7-813682f5c5d5', 'EXERCICE_DE_MANOEUVRE', 'Exercice de manœuvre', 1, NULL),
    ('201d4529-4053-5002-b96f-3c2ed1c846e9', '6dba5dfa-cc69-5a45-b2d6-a1fbca757cb0', 'MONTAGE_DEMONTAGE_DE_BATARDEAUX', 'Montage / démontage de batardeaux', 1, NULL),
    ('201d4529-4053-5002-b96f-3c2ed1c846e9', '3a9c9b0c-d587-5a4d-b171-6dfab0f7e115', 'GRAISSAGE', 'Graissage', 1, NULL),
    ('201d4529-4053-5002-b96f-3c2ed1c846e9', '9590dbb2-f473-57cc-835e-d409996d3873', 'VIDANGE', 'Vidange', 1, NULL),
    ('201d4529-4053-5002-b96f-3c2ed1c846e9', '748aec19-8e07-5755-9150-3ec7f6a958b0', 'REMPLACEMENT_DE_JOINTS', 'Remplacement de joints', 1, NULL),
    ('201d4529-4053-5002-b96f-3c2ed1c846e9', '197bc281-8908-55fd-be82-e8302d24a37b', 'REMPLACEMENT_DE_PIECES', 'Remplacement de pièces', 1, NULL),
    ('9c35773b-275f-5d24-a335-de716c53c1c9', '6157cd32-cf91-5234-afe0-60c9ce726343', 'VSP', 'Visite de surveillance programmée (VSP)', 1, NULL),
    ('9c35773b-275f-5d24-a335-de716c53c1c9', '0a6c16c9-4db1-5b62-a786-aa6030ccef78', 'VTA', 'Visite technique approfondie (VTA)', 1, NULL),
    ('9c35773b-275f-5d24-a335-de716c53c1c9', '8cf87bf6-77b8-51d2-b99e-936ec884b887', 'SURVEILLANCE_EN_CRUE', 'Surveillance en crue', 1, NULL),
    ('9c35773b-275f-5d24-a335-de716c53c1c9', '90857881-90ea-5fa9-9029-7ce69c205d62', 'SURVEILLANCE_POST_CRUE', 'Surveillance post-crue', 1, NULL),
    ('9c35773b-275f-5d24-a335-de716c53c1c9', '494e8240-5d20-542b-81bd-f374bb39017e', 'VISITE_PONCTUELLE', 'Visite ponctuelle', 1, NULL),
    ('9c35773b-275f-5d24-a335-de716c53c1c9', 'aae7d72e-377e-5cd8-a0fb-326d7bd03c5a', 'SUIVI', 'Suivi de milieu', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', 'edb60310-cbc0-5c92-96c6-4b6ad2addf11', 'ETUDE_HYDRAULIQUE_ET_HYDROLOGIQUE', 'Étude hydraulique et hydrologique', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', 'f726417a-3385-51b2-a78c-f8804ff83428', 'ETUDE_GEOTECHNIQUE', 'Étude géotechnique', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', 'd0b92ee6-1cc9-5371-9b7a-e6a7b0f82600', 'ETUDE_ENVIRONNEMENTALE', 'Étude environnementale', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', 'f45dfd13-e4b6-5e40-a4d6-01db5d7c6a72', 'ETUDE_DE_DANGERS', 'Étude de dangers', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', 'c7341c96-2cd3-54f7-8350-6409dd58a702', 'ETUDE_DE_VULNERABILITE', 'Étude de vulnérabilité', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', '0f501872-8b80-56b5-88d7-c882aa036af9', 'SONDAGE_GEOTECHNIQUE', 'Sondage géotechnique', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', 'c6be3a45-9075-5863-9c29-db14ac7f32cf', 'INVESTIGATION_GEOPHYSIQUE', 'Investigation géophysique', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', '5bbd2a2c-08fc-5335-bb2a-9d189e6f7df3', 'LEVE_TOPOGRAPHIQUE', 'Levé topographique', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', '6f76e2fb-973c-52a2-9a6f-ee988dc2e8c6', 'LEVE_BATHYMETRIQUE', 'Levé bathymétrique', 1, NULL),
    ('5f7e9a66-2b36-5a7f-856a-d731555af2cc', '72550422-0db6-50da-b7ee-bbfd0f67f068', 'CARTOGRAPHIE_TERRAIN', 'Cartographie de terrain', 1, NULL),
    ('324d1f9d-f9de-537e-9ff9-65dd09e65efd', 'e42e7eee-96cc-5c10-a558-7f1dc71f7fce', 'INDEFINI', 'Indéfini', 1, NULL);
INSERT INTO statuts_prestations (id, code, libelle, cree_le) VALUES
    ('58554fd0-fcc2-45b6-aa19-cc4a897af3fb', 'PLANIFIE', 'Planifié', NULL),
    ('9ee713ca-13a1-4358-b5d8-fa79627fc256', 'EN_COURS', 'En cours', NULL),
    ('421801d8-30be-4a5a-8e18-cb2b9ac0ea37', 'TERMINE', 'Terminé', NULL),
    ('fdd48590-aace-4693-946e-80c1f4d8693f', 'ANNULE', 'Annulé', NULL);
INSERT INTO categories_desordre (id, libelle) VALUES
    ('RefCategorieDesordre:1', 'Érosion externe'),
    ('RefCategorieDesordre:2', 'Érosion interne'),
    ('RefCategorieDesordre:3', 'Désordres structurels'),
    ('RefCategorieDesordre:4', 'Brèches et surverses'),
    ('RefCategorieDesordre:7', 'Dégradation des matériaux et protections'),
    ('RefCategorieDesordre:8', 'Dysfonctionnement des équipements'),
    ('RefCategorieDesordre:9', 'Végétation'),
    ('RefCategorieDesordre:10', 'Faune'),
    ('RefCategorieDesordre:11', 'Dégradations et occupations anthropiques'),
    ('RefCategorieDesordre:6', 'Autres désordres');
INSERT INTO cotes (id, libelle) VALUES
    ('RefCote:1', 'Côté eau'),
    ('RefCote:2', 'Côté terre'),
    ('RefCote:5', 'Les deux côtés'),
    ('RefCote:99', 'Indéfini');
INSERT INTO fonctions_structure (id, code, libelle) VALUES
    ('RefFonction:1', NULL, 'Drainage'),
    ('RefFonction:2', NULL, 'Protection'),
    ('RefFonction:3', NULL, 'Étanchéité'),
    ('RefFonction:4', NULL, 'Protection contre l''érosion interne'),
    ('RefFonction:5', NULL, 'Anti-fouisseur'),
    ('RefFonction:6', NULL, 'Stabilité d''ensemble'),
    ('RefFonction:7', NULL, 'Dispositif de revanche'),
    ('RefFonction:8', NULL, 'Fondation'),
    ('RefFonction:9', NULL, 'Parafouille'),
    ('RefFonction:10', NULL, 'Filtration'),
    ('RefFonction:11', NULL, 'Accès / gestion'),
    ('RefFonction:99', NULL, 'Indéfini');
INSERT INTO materiaux_structure (id, code, libelle) VALUES
    ('RefMateriau:1', 'TEV', 'Terre végétale'),
    ('RefMateriau:10', 'REM', 'Remblai'),
    ('RefMateriau:15', 'TVB', 'Tout-venant'),
    ('RefMateriau:16', 'CON', 'Concassé'),
    ('RefMateriau:17', 'DEC', 'Déchets de carrière'),
    ('RefMateriau:22', 'SAB', 'Sable'),
    ('RefMateriau:23', 'LIM', 'Limon'),
    ('RefMateriau:29', 'GAL', 'Galets'),
    ('RefMateriau:34', 'SCH', 'Schiste'),
    ('RefMateriau:39', 'ARG', 'Argile'),
    ('RefMateriau:3', 'PMA', 'Pierres maçonnées'),
    ('RefMateriau:4', 'PSE', 'Pierres sèches'),
    ('ROC', 'ROC', 'Roche'),
    ('RefMateriau:13', 'ROB', 'Roche bétonnée'),
    ('RefMateriau:21', 'PAV', 'Pavés'),
    ('RefMateriau:5', 'BET', 'Béton'),
    ('RefMateriau:6', 'BOI', 'Bois'),
    ('RefMateriau:8', 'ACI', 'Acier'),
    ('RefMateriau:9', 'ENB', 'Enrobé'),
    ('RefMateriau:26', 'GOM', 'Géomembrane'),
    ('RefMateriau:27', 'GEO', 'Géotextile'),
    ('RefMateriau:31', 'FRA', 'Fraisat recyclé'),
    ('RefMateriau:35', 'BEC', 'Bentonite-ciment'),
    ('RefMateriau:99', 'IND', 'Indéfini');
INSERT INTO types_structure (id, code, libelle) VALUES
    ('RefNature:2', 'RVT', 'Revêtement'),
    ('RefNature:3', 'PAL', 'Palplanches'),
    ('RefNature:4', 'PIX', 'Pieux'),
    ('RefNature:6', 'MUR', 'Mur de soutènement'),
    ('RefNature:8', 'GAB', 'Gabions'),
    ('RefNature:9', 'ENR', 'Enrochement'),
    ('RefNature:10', 'OUP', 'Ouvrage parafouille'),
    ('RefNature:16', 'PER', 'Perré'),
    ('RefNature:18', 'PAR', 'Paroi étanche'),
    ('RefNature:19', 'FON', 'Fondation'),
    ('RefNature:99', 'IND', 'Indéfini');
INSERT INTO positions (id, libelle) VALUES
    ('RefPosition:11', 'Berge'),
    ('RefPosition:6', 'Talus'),
    ('RefPosition:8', 'Crête'),
    ('RefPosition:16', 'Risberme'),
    ('RefPosition:10', 'Franc-bord'),
    ('RefPosition:17', 'Lit'),
    ('RefPosition:7', 'Plusieurs parties'),
    ('RefPosition:18', 'Pied de talus'),
    ('RefPosition:19', 'Sommet de talus'),
    ('RefPosition:20', 'Corps de digue'),
    ('RefPosition:99', 'Indéfini');
INSERT INTO rives (id, libelle) VALUES
    ('RefRive:1', 'Gauche'),
    ('RefRive:2', 'Droite'),
    ('RefRive:3', 'Les deux'),
    ('RefRive:99', 'Indéfini');
INSERT INTO suites_apporter (id, libelle) VALUES
    ('RefSuiteApporter:1', 'Aucune'),
    ('RefSuiteApporter:2', 'Surveillance'),
    ('RefSuiteApporter:3', 'Entretien'),
    ('RefSuiteApporter:4', 'Études'),
    ('RefSuiteApporter:5', 'Travaux'),
    ('RefSuiteApporter:6', 'Archivé'),
    ('RefSuiteApporter:8', 'Constat');
INSERT INTO types_desordre (id, code, categorie_id, libelle) VALUES
    ('RefTypeDesordre:1', 'ERD', 'RefCategorieDesordre:1', 'Érosion de surface'),
    ('RefTypeDesordre:6', 'RAV', 'RefCategorieDesordre:1', 'Ravinement'),
    ('RefTypeDesordre:11', 'ERF', 'RefCategorieDesordre:1', 'Érosion fluviale'),
    ('RefTypeDesordre:57', 'AFF', 'RefCategorieDesordre:1', 'Affouillement'),
    ('RefTypeDesordre:71', 'DTS', 'RefCategorieDesordre:1', 'Dégradation de surface'),
    ('RefTypeDesordre:3', 'FON', 'RefCategorieDesordre:2', 'Fontis'),
    ('RefTypeDesordre:10', 'IFU', 'RefCategorieDesordre:2', 'Indice de fuite'),
    ('RefTypeDesordre:29', 'RDH', 'RefCategorieDesordre:2', 'Renard hydraulique'),
    ('RefTypeDesordre:75', 'SUI', 'RefCategorieDesordre:2', 'Suintement'),
    ('RefTypeDesordre:76', 'FUI', 'RefCategorieDesordre:2', 'Fuite'),
    ('RefTypeDesordre:77', 'ENM', 'RefCategorieDesordre:2', 'Entraînement de matériaux'),
    ('RefTypeDesordre:2', 'FIS', 'RefCategorieDesordre:3', 'Fissure'),
    ('RefTypeDesordre:4', 'MVT', 'RefCategorieDesordre:3', 'Mouvement de terrain ou de structure'),
    ('RefTypeDesordre:13', 'CEB', 'RefCategorieDesordre:3', 'Crête bombée'),
    ('RefTypeDesordre:14', 'PTB', 'RefCategorieDesordre:3', 'Point bas'),
    ('RefTypeDesordre:18', 'DST', 'RefCategorieDesordre:3', 'Déstructuration d''ouvrage'),
    ('RefTypeDesordre:32', 'COR', 'RefCategorieDesordre:3', 'Corps étranger'),
    ('RefTypeDesordre:12', 'RUP', 'RefCategorieDesordre:3', 'Rupture de réseau'),
    ('RefTypeDesordre:24', 'BRD', 'RefCategorieDesordre:4', 'Brèche par érosion interne'),
    ('RefTypeDesordre:26', 'BSD', 'RefCategorieDesordre:4', 'Brèche par surverse'),
    ('RefTypeDesordre:34', 'BAF', 'RefCategorieDesordre:4', 'Brèche par affouillement'),
    ('RefTypeDesordre:33', 'BPR', 'RefCategorieDesordre:4', 'Brèche provoquée'),
    ('RefTypeDesordre:31', 'BRE', 'RefCategorieDesordre:4', 'Brèche de cause indéterminée'),
    ('RefTypeDesordre:22', 'SUD', 'RefCategorieDesordre:4', 'Surverse'),
    ('RefTypeDesordre:63', 'DBD', 'RefCategorieDesordre:4', 'Défaut de bouclage'),
    ('RefTypeDesordre:78', 'ALM', 'RefCategorieDesordre:7', 'Altération de matériau'),
    ('RefTypeDesordre:79', 'CRR', 'RefCategorieDesordre:7', 'Corrosion'),
    ('RefTypeDesordre:16', 'DEC', 'RefCategorieDesordre:7', 'Décollement / dissociation'),
    ('RefTypeDesordre:17', 'DEJ', 'RefCategorieDesordre:7', 'Déjointement'),
    ('RefTypeDesordre:58', 'AMG', 'RefCategorieDesordre:7', 'Dégradation de gabions'),
    ('RefTypeDesordre:59', 'ERG', 'RefCategorieDesordre:7', 'Dégradation d''enrochements'),
    ('RefTypeDesordre:60', 'AGG', 'RefCategorieDesordre:7', 'Dégradation de géogrille'),
    ('RefTypeDesordre:61', 'AMD', 'RefCategorieDesordre:7', 'Dégradation de dispositif drainant'),
    ('RefTypeDesordre:72', 'AGA', 'RefCategorieDesordre:7', 'Dégradation de grillage anti-fouisseur'),
    ('RefTypeDesordre:88', 'DPP', 'RefCategorieDesordre:7', 'Dégradation de palplanches'),
    ('RefTypeDesordre:67', 'DOH', 'RefCategorieDesordre:8', 'Dysfonctionnement d''ouvrage hydraulique'),
    ('RefTypeDesordre:73', 'DFB', 'RefCategorieDesordre:8', 'Défaut de batardeau ou de glissière'),
    ('RefTypeDesordre:39', 'BMQ', 'RefCategorieDesordre:8', 'Équipement manquant'),
    ('RefTypeDesordre:40', 'BDT', 'RefCategorieDesordre:8', 'Équipement détérioré'),
    ('RefTypeDesordre:30', 'CHS', 'RefCategorieDesordre:8', 'Canalisation hors service'),
    ('RefTypeDesordre:80', 'OBH', 'RefCategorieDesordre:8', 'Obstruction d''ouvrage hydraulique'),
    ('RefTypeDesordre:81', 'DET', 'RefCategorieDesordre:8', 'Défaut d''étanchéité'),
    ('RefTypeDesordre:8', 'VED', 'RefCategorieDesordre:9', 'Végétation dangereuse'),
    ('RefTypeDesordre:50', 'VEG', 'RefCategorieDesordre:9', 'Végétation gênante'),
    ('RefTypeDesordre:53', 'SOU', 'RefCategorieDesordre:9', 'Souches'),
    ('RefTypeDesordre:62', 'ACV', 'RefCategorieDesordre:9', 'Défaut de couverture végétale'),
    ('RefTypeDesordre:70', 'VEI', 'RefCategorieDesordre:9', 'Végétation invasive'),
    ('RefTypeDesordre:82', 'ATO', 'RefCategorieDesordre:9', 'Arbre tombé'),
    ('RefTypeDesordre:83', 'AMO', 'RefCategorieDesordre:9', 'Arbre mort ou dépérissant'),
    ('RefTypeDesordre:7', 'TER', 'RefCategorieDesordre:10', 'Terrier / galerie'),
    ('RefTypeDesordre:5', 'PIE', 'RefCategorieDesordre:10', 'Piétinement animal'),
    ('RefTypeDesordre:84', 'DOA', 'RefCategorieDesordre:10', 'Dégradation d''origine animale'),
    ('RefTypeDesordre:85', 'OBF', 'RefCategorieDesordre:10', 'Obstruction par la faune'),
    ('RefTypeDesordre:19', 'PRV', 'RefCategorieDesordre:11', 'Prélèvement de matériaux'),
    ('RefTypeDesordre:28', 'DSA', 'RefCategorieDesordre:11', 'Dépôt sauvage'),
    ('RefTypeDesordre:36', 'PAS', 'RefCategorieDesordre:11', 'Circulation motorisée non autorisée'),
    ('RefTypeDesordre:38', 'VAN', 'RefCategorieDesordre:11', 'Vandalisme'),
    ('RefTypeDesordre:86', 'CNA', 'RefCategorieDesordre:11', 'Construction non autorisée'),
    ('RefTypeDesordre:48', 'LAB', 'RefCategorieDesordre:11', 'Labour'),
    ('RefTypeDesordre:49', 'REM', 'RefCategorieDesordre:11', 'Remblai non autorisé'),
    ('RefTypeDesordre:51', 'PIT', 'RefCategorieDesordre:11', 'Piétinement anthropique'),
    ('RefTypeDesordre:69', 'OSO', 'RefCategorieDesordre:11', 'Occupation non autorisée'),
    ('RefTypeDesordre:9', 'DEP', 'RefCategorieDesordre:6', 'Dépression de terrain'),
    ('RefTypeDesordre:41', 'INR', 'RefCategorieDesordre:6', 'Inondation par refoulement'),
    ('RefTypeDesordre:46', 'CAT', 'RefCategorieDesordre:6', 'Canalisation traversante'),
    ('RefTypeDesordre:47', 'CAL', 'RefCategorieDesordre:6', 'Canalisation longitudinale'),
    ('RefTypeDesordre:68', 'GDA', 'RefCategorieDesordre:6', 'Géométrie inadaptée'),
    ('RefTypeDesordre:74', 'EMB', 'RefCategorieDesordre:6', 'Embâcle'),
    ('RefTypeDesordre:99', 'IND', 'RefCategorieDesordre:6', 'Indéfini');
INSERT INTO types_equipement_mesure (id, code, libelle) VALUES
    ('PIE', 'piezometre', 'Piézomètre'),
    ('ECH', 'echelle_limnimetrique', 'Échelle limnimétrique'),
    ('STA', 'station_mesure', 'Station de mesure'),
    ('RDN', 'repere_nivellement', 'Repère de nivellement'),
    ('PLU', 'pluviometre', 'Pluviomètre'),
    ('INC', 'inclinometre', 'Inclinomètre'),
    ('FIS', 'fissurometre', 'Fissuromètre'),
    ('DEB', 'debitmetre', 'Débitmètre'),
    ('IND', 'indefini', 'Indéfini');
INSERT INTO types_ouvrage_hydraulique (id, code, libelle) VALUES
    ('VAN', 'vanne', 'Vanne'),
    ('CLA', 'clapet', 'Clapet'),
    ('STP', 'station_pompage', 'Station de pompage'),
    ('SIH', 'siphon', 'Siphon'),
    ('EXR', 'exutoire', 'Exutoire'),
    ('DEV', 'deversoir', 'Déversoir'),
    ('VBT', 'ouverture_batardable', 'Ouverture batardable'),
    ('PAF', 'porte_a_flot', 'Porte à flot'),
    ('BBN', 'barbacane', 'Barbacane'),
    ('TTB', 'tete_buse', 'Buse'),
    ('TVI', 'tour_vidange', 'Tour de vidange'),
    ('FOD', 'fosse_decantation', 'Fosse de décantation'),
    ('PAS', 'passe_poissons', 'Passe à poissons'),
    ('SLT', 'seuil_lit', 'Seuil de lit'),
    ('PDL', 'plage_depot_lit', 'Plage de dépôt'),
    ('PRISE_D_EAU', 'prise_d_eau', 'Prise d''eau'),
    ('FOS', 'fosse_contre_fosse', 'Fossé ou contre-fossé'),
    ('ZDP', 'zone_dissipation', 'Zone de dissipation'),
    ('SEU', 'seuil_deversoir', 'Seuil de déversoir'),
    ('DIF', 'dispositif_fusible', 'Dispositif fusible'),
    ('RVH', 'ouvrage_revanche', 'Ouvrage de revanche'),
    ('IND', 'indefini', 'Indéfini');
INSERT INTO natures_reseau (id, code, libelle) VALUES
    ('CAN', 'CAN', 'Canalisation'),
    ('CAB', 'CAB', 'Ligne ou câble'),
    ('FOU', 'FOU', 'Fourreau'),
    ('POT', 'POT', 'Poteau'),
    ('PYL', 'PYL', 'Pylône'),
    ('CDL', 'CDL', 'Candélabre'),
    ('ARM', 'ARM', 'Armoire ou coffret'),
    ('REG', 'REG', 'Chambre ou regard'),
    ('TRF', 'TRF', 'Transformateur'),
    ('BOR', 'BOR', 'Borne'),
    ('VAN', 'VAN', 'Vanne ou robinet'),
    ('IND', 'IND', 'Indéfini');
INSERT INTO services_reseau (id, code, libelle) VALUES
    ('AEP', 'AEP', 'Eau potable'),
    ('EUN', 'EUN', 'Eaux usées'),
    ('EPL', 'EPL', 'Eaux pluviales'),
    ('UNI', 'UNI', 'Assainissement unitaire'),
    ('EBR', 'EBR', 'Eau brute'),
    ('IRR', 'IRR', 'Irrigation'),
    ('DRA', 'DRA', 'Drainage'),
    ('ELE', 'ELE', 'Électricité'),
    ('EPU', 'EPU', 'Éclairage public'),
    ('TEL', 'TEL', 'Télécommunications'),
    ('GAZ', 'GAZ', 'Gaz'),
    ('HYD', 'HYD', 'Hydrocarbures'),
    ('CHA', 'CHA', 'Chauffage urbain'),
    ('IND', 'IND', 'Indéfini');
INSERT INTO implantations_reseau (id, code, libelle) VALUES
    ('ENT', 'ENT', 'Enterrée'),
    ('AER', 'AER', 'Aérienne'),
    ('SUP', 'SUP', 'Superficielle'),
    ('IND', 'IND', 'Indéfinie');
INSERT INTO types_ouvrage_particulier (id, code, libelle) VALUES
    ('RefOuvrageParticulier:20', 'MRE', 'Mobilier extérieur'),
    ('RefOuvrageParticulier:8', 'PAN', 'Panneau'),
    ('RefOuvrageParticulier:6', 'CLO', 'Clôture'),
    ('RefOuvrageParticulier:2', 'BAT', 'Bâtiment ou construction'),
    ('RefOuvrageParticulier:14', 'SOB', 'Socle en béton'),
    ('RefOuvrageParticulier:7', 'PON', 'Ponton'),
    ('BAR', 'BAR', 'Barrière / chaîne'),
    ('POR', 'POR', 'Portail'),
    ('BOR', 'BOR', 'Borne de voirie'),
    ('RefOuvrageParticulier:12', 'BOK', 'Borne PK'),
    ('CAL', 'cale', 'Cale'),
    ('RefOuvrageParticulier:99', 'IND', 'Indéfini');
INSERT INTO types_partie_physique (id, code, libelle) VALUES
    ('BERGE', 'BERGE', 'Berge'),
    ('TALUS', 'TALUS', 'Talus'),
    ('RISBERME', 'RISBERME', 'Risberme'),
    ('CRETE', 'CRETE', 'Crête'),
    ('FRANC_BORD', 'FRANC_BORD', 'Franc-bord'),
    ('LIT', 'LIT', 'Lit'),
    ('INDETERMINE', 'INDETERMINE', 'Indéfini');
INSERT INTO urgences (id, libelle) VALUES
    ('RefUrgence:1', 'Faible'),
    ('RefUrgence:3', 'Intermédiaire'),
    ('RefUrgence:4', 'Élevée'),
    ('RefUrgence:99', 'Indéfini');
INSERT INTO types_cheminement (id, code, libelle) VALUES
    ('PNT', 'pont', 'Pont / passerelle'),
    ('RAM', 'rampe', 'Rampe'),
    ('TUN', 'tunnel', 'Tunnel'),
    ('PAS', 'passage_gue', 'Passage à gué'),
    ('ESC', 'escalier_acces', 'Escaliers'),
    ('VAC', 'voie_acces', 'Voie d''accès'),
    ('PED', 'cheminement_pedestre', 'Cheminement pédestre'),
    ('IND', 'indefini', 'Indéfini');
INSERT INTO familles_vegetation (id, code, libelle) VALUES
    ('HERBACEES', 'HERBACEES', 'Herbacées'),
    ('BUISSONS_ARBUSTES', 'BUISSONS_ARBUSTES', 'Buissons et arbustes'),
    ('ARBRES', 'ARBRES', 'Arbres'),
    ('HAIE', 'HAIE', 'Haie'),
    ('VEGETATION_AQUATIQUE', 'VEGETATION_AQUATIQUE', 'Végétation aquatique'),
    ('VEGETATION_MIXTE', 'VEGETATION_MIXTE', 'Végétation mixte'),
    ('INDEFINI', 'INDEFINI', 'Indéfini');


-- Le seul contexte anonyme autorisé amorce le référentiel vide.
CREATE TRIGGER identite_ecriture BEFORE INSERT ON _ecriture BEGIN
    SELECT RAISE(ABORT,'Activez les contraintes canoniques avant d’ouvrir la transaction')
    WHERE (SELECT foreign_keys FROM pragma_foreign_keys)<>1
       OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
       OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
       OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
    SELECT RAISE(ABORT,'Sélectionnez un technicien actif pour écrire dans cette base.')
    WHERE (NEW.auteur IS NULL AND EXISTS (SELECT 1 FROM techniciens))
       OR (NEW.auteur IS NOT NULL AND NOT EXISTS (SELECT 1 FROM techniciens WHERE id=NEW.auteur AND actif=1));
    SELECT RAISE(ABORT,'Contexte de création invalide')
    WHERE NEW.creation_table IS NOT NULL OR NEW.creation_id IS NOT NULL
       OR NEW.emprises_a_controler <> '[]' OR EXISTS(SELECT 1 FROM _ecriture);
END;
CREATE TRIGGER ouvrir_reclassement BEFORE INSERT ON _ecriture
WHEN NEW.reclassement IS NOT NULL BEGIN
    SELECT RAISE(ABORT,'Identité de reclassement invalide')
    WHERE NEW.auteur IS NULL OR NEW.digue_revalidee IS NOT NULL OR NOT EXISTS (
        SELECT 1 FROM _identites_classement s
        WHERE s.famille=json_extract(NEW.reclassement,'$.source') AND s.id=json_extract(NEW.reclassement,'$.id')
          AND s.cree_le=json_extract(NEW.reclassement,'$.date')
          AND s.cree_par IS json_extract(NEW.reclassement,'$.auteur')
          AND hex(s.geometry)=json_extract(NEW.reclassement,'$.forme')
          AND json_extract(NEW.reclassement,'$.cible') IN ('parties_physiques','structures_constitutives','ouvrages_hydrauliques','ouvrages_particuliers','reseaux_equipements','equipements_mesure','cheminements','vegetation')
          AND NOT EXISTS (SELECT 1 FROM _identites_classement t
              WHERE t.famille=json_extract(NEW.reclassement,'$.cible') AND t.id=s.id));
END;
CREATE TRIGGER fermer_reclassement BEFORE DELETE ON _ecriture
WHEN OLD.reclassement IS NOT NULL BEGIN
    SELECT RAISE(ABORT,'Reclassement incomplet ou altération de la fiche')
    WHERE NOT EXISTS (
        SELECT 1 FROM _identites_classement t
        WHERE t.famille=json_extract(OLD.reclassement,'$.cible') AND t.id=json_extract(OLD.reclassement,'$.id')
          AND t.valid=0 AND t.cree_le=json_extract(OLD.reclassement,'$.date')
          AND t.cree_par IS json_extract(OLD.reclassement,'$.auteur')
          AND hex(t.geometry)=json_extract(OLD.reclassement,'$.forme')
          AND NOT EXISTS (SELECT 1 FROM _identites_classement s
              WHERE s.famille=json_extract(OLD.reclassement,'$.source') AND s.id=t.id));
END;
CREATE TRIGGER identite_ecriture_immuable BEFORE UPDATE OF id,auteur,instant,digue_revalidee,reclassement ON _ecriture BEGIN
    SELECT RAISE(ABORT,'Identité de la transaction immuable');
END;
-- La liste des captures à contrôler ne peut que croître dans une transaction.
CREATE TRIGGER emprises_a_controler_non_effacables BEFORE UPDATE OF emprises_a_controler ON _ecriture BEGIN
    SELECT RAISE(ABORT,'Contrôles de capture de la transaction immuables')
    WHERE EXISTS (
        SELECT value FROM json_each(OLD.emprises_a_controler)
        EXCEPT SELECT value FROM json_each(NEW.emprises_a_controler)
    );
END;

CREATE TRIGGER verifier_emprises_associees BEFORE DELETE ON _ecriture BEGIN
    SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise')
    WHERE (SELECT foreign_keys FROM pragma_foreign_keys)<>1
       OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
       OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
       OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
    SELECT RAISE(ABORT,'Emprise effective absente ou invalide')
    WHERE EXISTS (
        SELECT 1 FROM json_each(OLD.emprises_a_controler) c
        JOIN prestations p ON p.id=c.value
        LEFT JOIN v_emprises_associations e ON e.prestation_id=p.id
        WHERE p.mode='ASSOCIATIONS' AND
        (e.geom IS NULL OR ST_IsValid(e.geom) IS NOT 1 OR ST_IsEmpty(e.geom) IS NOT 0
         OR ST_SRID(e.geom) IS NOT /*storage_srid*/2154 OR CoordDimension(e.geom) IS NOT 'XY'));
    SELECT RAISE(ABORT,'Rôle contributif incompatible avec le mode PARENT')
    WHERE EXISTS (SELECT 1 FROM json_each(OLD.emprises_a_controler) c
       JOIN prestations p ON p.id=c.value JOIN prestations_objets l ON l.prestation_id=p.id
       WHERE p.mode='PARENT' AND l.contribue_emprise=1);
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
SELECT RAISE(ABORT,'Collision interdite types_desordre.code') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_desordre.id') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_desordre_UPDATE BEFORE UPDATE ON types_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_desordre.rowid') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_desordre.code') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE code=NEW.code AND rowid<>OLD.rowid);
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
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.code') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.id') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_equipement_mesure_UPDATE BEFORE UPDATE ON types_equipement_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.rowid') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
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
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.code') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.id') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_ouvrage_hydraulique_UPDATE BEFORE UPDATE ON types_ouvrage_hydraulique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.rowid') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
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
CREATE TRIGGER garde_natures_reseau_INSERT BEFORE INSERT ON natures_reseau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite natures_reseau.rowid') WHERE EXISTS(SELECT 1 FROM natures_reseau WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite natures_reseau.code') WHERE EXISTS(SELECT 1 FROM natures_reseau WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite natures_reseau.id') WHERE EXISTS(SELECT 1 FROM natures_reseau WHERE id=NEW.id);
END;
CREATE TRIGGER garde_natures_reseau_UPDATE BEFORE UPDATE ON natures_reseau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite natures_reseau.rowid') WHERE EXISTS(SELECT 1 FROM natures_reseau WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite natures_reseau.code') WHERE EXISTS(SELECT 1 FROM natures_reseau WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite natures_reseau.id') WHERE EXISTS(SELECT 1 FROM natures_reseau WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_natures_reseau_DELETE BEFORE DELETE ON natures_reseau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_services_reseau_INSERT BEFORE INSERT ON services_reseau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite services_reseau.rowid') WHERE EXISTS(SELECT 1 FROM services_reseau WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite services_reseau.code') WHERE EXISTS(SELECT 1 FROM services_reseau WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite services_reseau.id') WHERE EXISTS(SELECT 1 FROM services_reseau WHERE id=NEW.id);
END;
CREATE TRIGGER garde_services_reseau_UPDATE BEFORE UPDATE ON services_reseau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite services_reseau.rowid') WHERE EXISTS(SELECT 1 FROM services_reseau WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite services_reseau.code') WHERE EXISTS(SELECT 1 FROM services_reseau WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite services_reseau.id') WHERE EXISTS(SELECT 1 FROM services_reseau WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_services_reseau_DELETE BEFORE DELETE ON services_reseau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_implantations_reseau_INSERT BEFORE INSERT ON implantations_reseau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite implantations_reseau.rowid') WHERE EXISTS(SELECT 1 FROM implantations_reseau WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite implantations_reseau.code') WHERE EXISTS(SELECT 1 FROM implantations_reseau WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite implantations_reseau.id') WHERE EXISTS(SELECT 1 FROM implantations_reseau WHERE id=NEW.id);
END;
CREATE TRIGGER garde_implantations_reseau_UPDATE BEFORE UPDATE ON implantations_reseau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite implantations_reseau.rowid') WHERE EXISTS(SELECT 1 FROM implantations_reseau WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite implantations_reseau.code') WHERE EXISTS(SELECT 1 FROM implantations_reseau WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite implantations_reseau.id') WHERE EXISTS(SELECT 1 FROM implantations_reseau WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_implantations_reseau_DELETE BEFORE DELETE ON implantations_reseau BEGIN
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
SELECT RAISE(ABORT,'Collision interdite types_cheminement.code') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.id') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_cheminement_UPDATE BEFORE UPDATE ON types_cheminement BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_cheminement.rowid') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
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
CREATE TRIGGER auteur_ah_UPDATE AFTER UPDATE OF valid,cours_eau_id,id,designation,categorie,cree_le,date_debut,date_fin,geom ON ah BEGIN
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
CREATE TRIGGER auteur_ah_stockage_UPDATE AFTER UPDATE OF valid,id,ah_id,designation,geom,cree_le,date_debut,date_fin ON ah_stockage BEGIN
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
CREATE TRIGGER auteur_ah_ouvrage_UPDATE AFTER UPDATE OF valid,id,ah_id,designation,geom,cree_le,date_debut,date_fin ON ah_ouvrage BEGIN
UPDATE ah_ouvrage SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_milieux_naturels_INSERT BEFORE INSERT ON milieux_naturels BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur milieux_naturels') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite milieux_naturels.rowid') WHERE EXISTS(SELECT 1 FROM milieux_naturels WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite milieux_naturels.id') WHERE EXISTS(SELECT 1 FROM milieux_naturels WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_milieux_naturels_UPDATE BEFORE UPDATE ON milieux_naturels BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur milieux_naturels') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite milieux_naturels.rowid') WHERE EXISTS(SELECT 1 FROM milieux_naturels WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite milieux_naturels.id') WHERE EXISTS(SELECT 1 FROM milieux_naturels WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_milieux_naturels_DELETE BEFORE DELETE ON milieux_naturels BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_milieux_naturels BEFORE UPDATE OF cree_le ON milieux_naturels BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_milieux_naturels BEFORE UPDATE OF cree_par ON milieux_naturels
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='milieux_naturels' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_milieux_naturels BEFORE UPDATE OF modifie_par,date_modification ON milieux_naturels BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_milieux_naturels_INSERT AFTER INSERT ON milieux_naturels BEGIN
UPDATE _ecriture SET creation_table='milieux_naturels',creation_id=NEW.id WHERE id=1;
UPDATE milieux_naturels SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_milieux_naturels_UPDATE AFTER UPDATE OF valid,id,designation,geom,cree_le,date_debut,date_fin ON milieux_naturels BEGIN
UPDATE milieux_naturels SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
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
CREATE TRIGGER auteur_cours_eau_UPDATE AFTER UPDATE OF id,designation,type_ecoulement,direction,geom,cree_le,source ON cours_eau BEGIN
UPDATE cours_eau SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN cours_eau.date_modification IS NULL OR (SELECT instant FROM _ecriture)>cours_eau.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(cours_eau.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(cours_eau.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(cours_eau.date_modification,1,20)||printf('%06d',cast(substr(cours_eau.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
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
CREATE TRIGGER auteur_systemes_UPDATE AFTER UPDATE OF id,commentaire,designation,population_protegee,classement,niveau_protection,valid,cree_le,date_debut,date_fin,geom ON systemes BEGIN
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
CREATE TRIGGER auteur_digues_UPDATE AFTER UPDATE OF valid,cours_eau_id,id,systeme_endiguement_id,designation,commentaire,cree_le,geom,date_debut,date_fin ON digues BEGIN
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
CREATE TRIGGER auteur_ah_sections_UPDATE AFTER UPDATE OF id,ah_id,geom_reference,valid,commentaire,cree_le,designation,date_debut,date_fin ON ah_sections BEGIN
UPDATE ah_sections SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_parties_physiques_INSERT BEFORE INSERT ON parties_physiques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
END;
CREATE TRIGGER creation_parties_physiques BEFORE UPDATE OF cree_le ON parties_physiques BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_parties_physiques BEFORE UPDATE OF cree_par ON parties_physiques
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='parties_physiques' AND creation_id=OLD.id
      AND (CASE WHEN json_extract(reclassement,'$.cible')='parties_physiques'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END) IS NEW.cree_par AND OLD.cree_par IS NULL);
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
UPDATE parties_physiques SET cree_par=(SELECT CASE WHEN json_extract(reclassement,'$.cible')='parties_physiques'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE parties_physiques SET designation=(
    SELECT proposition FROM _designations_proposees WHERE famille='parties_physiques' AND id=NEW.id
) WHERE id=NEW.id AND nullif(trim(NEW.designation,char(9,10,11,12,13,32)),'') IS NULL;
SELECT RAISE(ABORT,'Périmètre de numérotation introuvable')
WHERE (SELECT designation FROM parties_physiques WHERE id=NEW.id) IS NULL;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_parties_physiques_UPDATE AFTER UPDATE OF id,type_partie_id,digue_id,date_debut,date_fin,commentaire,designation,geom_lignes,geom_polygones,multi_explicite,valid,cote_id,cree_le,ah_ouvrage_id,ah_section_id ON parties_physiques
WHEN NOT EXISTS (SELECT 1 FROM _ecriture WHERE creation_table='parties_physiques' AND creation_id=NEW.id) BEGIN
UPDATE parties_physiques SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_cheminements_INSERT BEFORE INSERT ON cheminements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cheminements') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cheminements.rowid') WHERE EXISTS(SELECT 1 FROM cheminements WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite cheminements.id') WHERE EXISTS(SELECT 1 FROM cheminements WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_cheminements_UPDATE BEFORE UPDATE ON cheminements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cheminements') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cheminements.rowid') WHERE EXISTS(SELECT 1 FROM cheminements WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite cheminements.id') WHERE EXISTS(SELECT 1 FROM cheminements WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_cheminements_DELETE BEFORE DELETE ON cheminements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
END;
CREATE TRIGGER creation_cheminements BEFORE UPDATE OF cree_le ON cheminements BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_cheminements BEFORE UPDATE OF cree_par ON cheminements
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='cheminements' AND creation_id=OLD.id
      AND (CASE WHEN json_extract(reclassement,'$.cible')='cheminements'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END) IS NEW.cree_par AND OLD.cree_par IS NULL);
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
UPDATE cheminements SET cree_par=(SELECT CASE WHEN json_extract(reclassement,'$.cible')='cheminements'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE cheminements SET designation=(
    SELECT proposition FROM _designations_proposees WHERE famille='cheminements' AND id=NEW.id
) WHERE id=NEW.id AND nullif(trim(NEW.designation,char(9,10,11,12,13,32)),'') IS NULL;
SELECT RAISE(ABORT,'Périmètre de numérotation introuvable')
WHERE (SELECT designation FROM cheminements WHERE id=NEW.id) IS NULL;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_cheminements_UPDATE AFTER UPDATE OF id,designation,type_cheminement_id,commentaire,date_debut,date_fin,geom_lignes,multi_explicite,ah_ouvrage_id,milieu_naturel_id,ah_stockage_id,ah_section_id,valid,cree_le,digue_id,cote_id,position_id ON cheminements
WHEN NOT EXISTS (SELECT 1 FROM _ecriture WHERE creation_table='cheminements' AND creation_id=NEW.id) BEGIN
UPDATE cheminements SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_vegetation_INSERT BEFORE INSERT ON vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur vegetation') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite vegetation.rowid') WHERE EXISTS(SELECT 1 FROM vegetation WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite vegetation.id') WHERE EXISTS(SELECT 1 FROM vegetation WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_vegetation_UPDATE BEFORE UPDATE ON vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur vegetation') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite vegetation.rowid') WHERE EXISTS(SELECT 1 FROM vegetation WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite vegetation.id') WHERE EXISTS(SELECT 1 FROM vegetation WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_vegetation_DELETE BEFORE DELETE ON vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
END;
CREATE TRIGGER creation_vegetation BEFORE UPDATE OF cree_le ON vegetation BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_vegetation BEFORE UPDATE OF cree_par ON vegetation
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='vegetation' AND creation_id=OLD.id
      AND (CASE WHEN json_extract(reclassement,'$.cible')='vegetation'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END) IS NEW.cree_par AND OLD.cree_par IS NULL);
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
UPDATE vegetation SET cree_par=(SELECT CASE WHEN json_extract(reclassement,'$.cible')='vegetation'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE vegetation SET designation=(
    SELECT proposition FROM _designations_proposees WHERE famille='vegetation' AND id=NEW.id
) WHERE id=NEW.id AND nullif(trim(NEW.designation,char(9,10,11,12,13,32)),'') IS NULL;
SELECT RAISE(ABORT,'Périmètre de numérotation introuvable')
WHERE (SELECT designation FROM vegetation WHERE id=NEW.id) IS NULL;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_vegetation_UPDATE AFTER UPDATE OF id,designation,famille_vegetation,invasive,commentaire,date_debut,date_fin,geom_points,geom_lignes,geom_polygones,multi_explicite,ah_ouvrage_id,milieu_naturel_id,ah_stockage_id,ah_section_id,valid,cree_le,digue_id,cote_id,position_id ON vegetation
WHEN NOT EXISTS (SELECT 1 FROM _ecriture WHERE creation_table='vegetation' AND creation_id=NEW.id) BEGIN
UPDATE vegetation SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ouvrages_particuliers_INSERT BEFORE INSERT ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
END;
CREATE TRIGGER creation_ouvrages_particuliers BEFORE UPDATE OF cree_le ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_ouvrages_particuliers BEFORE UPDATE OF cree_par ON ouvrages_particuliers
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='ouvrages_particuliers' AND creation_id=OLD.id
      AND (CASE WHEN json_extract(reclassement,'$.cible')='ouvrages_particuliers'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END) IS NEW.cree_par AND OLD.cree_par IS NULL);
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
UPDATE ouvrages_particuliers SET cree_par=(SELECT CASE WHEN json_extract(reclassement,'$.cible')='ouvrages_particuliers'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE ouvrages_particuliers SET designation=(
    SELECT proposition FROM _designations_proposees WHERE famille='ouvrages_particuliers' AND id=NEW.id
) WHERE id=NEW.id AND nullif(trim(NEW.designation,char(9,10,11,12,13,32)),'') IS NULL;
SELECT RAISE(ABORT,'Périmètre de numérotation introuvable')
WHERE (SELECT designation FROM ouvrages_particuliers WHERE id=NEW.id) IS NULL;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_ouvrages_particuliers_UPDATE AFTER UPDATE OF id,designation,commentaire,date_debut,date_fin,geom_points,geom_lignes,geom_polygones,multi_explicite,valid,type_id,cree_le,digue_id,ah_ouvrage_id,ah_stockage_id,ah_section_id,milieu_naturel_id,cote_id,position_id ON ouvrages_particuliers
WHEN NOT EXISTS (SELECT 1 FROM _ecriture WHERE creation_table='ouvrages_particuliers' AND creation_id=NEW.id) BEGIN
UPDATE ouvrages_particuliers SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_reseaux_equipements_INSERT BEFORE INSERT ON reseaux_equipements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur reseaux_equipements')
WHERE NEW.geometry IS NOT NULL
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur reseaux_equipements') WHERE NEW.nature_id IS NULL OR NEW.service_id IS NULL OR NEW.implantation_id IS NULL OR NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite reseaux_equipements.rowid') WHERE EXISTS(SELECT 1 FROM reseaux_equipements WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite reseaux_equipements.id') WHERE EXISTS(SELECT 1 FROM reseaux_equipements WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_reseaux_equipements_UPDATE BEFORE UPDATE ON reseaux_equipements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'Géométrie vide ou invalide sur reseaux_equipements')
WHERE NEW.geometry IS NOT NULL AND NEW.geometry IS NOT OLD.geometry
AND (ST_IsValid(NEW.geometry) IS NOT 1 OR ST_IsEmpty(NEW.geometry) IS NOT 0);
SELECT RAISE(ABORT,'NULL explicite interdit sur reseaux_equipements') WHERE NEW.nature_id IS NULL OR NEW.service_id IS NULL OR NEW.implantation_id IS NULL OR NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite reseaux_equipements.rowid') WHERE EXISTS(SELECT 1 FROM reseaux_equipements WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite reseaux_equipements.id') WHERE EXISTS(SELECT 1 FROM reseaux_equipements WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_reseaux_equipements_DELETE BEFORE DELETE ON reseaux_equipements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
END;
CREATE TRIGGER creation_reseaux_equipements BEFORE UPDATE OF cree_le ON reseaux_equipements BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_reseaux_equipements BEFORE UPDATE OF cree_par ON reseaux_equipements
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='reseaux_equipements' AND creation_id=OLD.id
      AND (CASE WHEN json_extract(reclassement,'$.cible')='reseaux_equipements'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END) IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_reseaux_equipements BEFORE UPDATE OF modifie_par,date_modification ON reseaux_equipements BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_reseaux_equipements BEFORE UPDATE OF version ON reseaux_equipements BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_reseaux_equipements_INSERT AFTER INSERT ON reseaux_equipements BEGIN
UPDATE _ecriture SET creation_table='reseaux_equipements',creation_id=NEW.id WHERE id=1;
UPDATE reseaux_equipements SET cree_par=(SELECT CASE WHEN json_extract(reclassement,'$.cible')='reseaux_equipements'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE reseaux_equipements SET designation=(
    SELECT proposition FROM _designations_proposees WHERE famille='reseaux_equipements' AND id=NEW.id
) WHERE id=NEW.id AND nullif(trim(NEW.designation,char(9,10,11,12,13,32)),'') IS NULL;
SELECT RAISE(ABORT,'Périmètre de numérotation introuvable')
WHERE (SELECT designation FROM reseaux_equipements WHERE id=NEW.id) IS NULL;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_reseaux_equipements_UPDATE AFTER UPDATE OF id,designation,commentaire,date_debut,date_fin,geom_points,geom_lignes,geom_polygones,multi_explicite,valid,nature_id,service_id,implantation_id,cree_le,digue_id,ah_ouvrage_id,ah_stockage_id,ah_section_id,milieu_naturel_id,cote_id,position_id ON reseaux_equipements
WHEN NOT EXISTS (SELECT 1 FROM _ecriture WHERE creation_table='reseaux_equipements' AND creation_id=NEW.id) BEGIN
UPDATE reseaux_equipements SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_equipements_mesure_INSERT BEFORE INSERT ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
END;
CREATE TRIGGER creation_equipements_mesure BEFORE UPDATE OF cree_le ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_equipements_mesure BEFORE UPDATE OF cree_par ON equipements_mesure
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='equipements_mesure' AND creation_id=OLD.id
      AND (CASE WHEN json_extract(reclassement,'$.cible')='equipements_mesure'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END) IS NEW.cree_par AND OLD.cree_par IS NULL);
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
UPDATE equipements_mesure SET cree_par=(SELECT CASE WHEN json_extract(reclassement,'$.cible')='equipements_mesure'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE equipements_mesure SET designation=(
    SELECT proposition FROM _designations_proposees WHERE famille='equipements_mesure' AND id=NEW.id
) WHERE id=NEW.id AND nullif(trim(NEW.designation,char(9,10,11,12,13,32)),'') IS NULL;
SELECT RAISE(ABORT,'Périmètre de numérotation introuvable')
WHERE (SELECT designation FROM equipements_mesure WHERE id=NEW.id) IS NULL;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_equipements_mesure_UPDATE AFTER UPDATE OF id,type_id,designation,commentaire,date_debut,date_fin,cote_id,position_id,geom_points,multi_explicite,valid,cree_le,digue_id,ah_ouvrage_id,ah_stockage_id,ah_section_id ON equipements_mesure
WHEN NOT EXISTS (SELECT 1 FROM _ecriture WHERE creation_table='equipements_mesure' AND creation_id=NEW.id) BEGIN
UPDATE equipements_mesure SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ouvrages_hydrauliques_INSERT BEFORE INSERT ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
END;
CREATE TRIGGER creation_ouvrages_hydrauliques BEFORE UPDATE OF cree_le ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_ouvrages_hydrauliques BEFORE UPDATE OF cree_par ON ouvrages_hydrauliques
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='ouvrages_hydrauliques' AND creation_id=OLD.id
      AND (CASE WHEN json_extract(reclassement,'$.cible')='ouvrages_hydrauliques'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END) IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_ouvrages_hydrauliques BEFORE UPDATE OF modifie_par,date_modification ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ouvrages_hydrauliques_INSERT AFTER INSERT ON ouvrages_hydrauliques BEGIN
UPDATE _ecriture SET creation_table='ouvrages_hydrauliques',creation_id=NEW.id WHERE id=1;
UPDATE ouvrages_hydrauliques SET cree_par=(SELECT CASE WHEN json_extract(reclassement,'$.cible')='ouvrages_hydrauliques'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE ouvrages_hydrauliques SET designation=(
    SELECT proposition FROM _designations_proposees WHERE famille='ouvrages_hydrauliques' AND id=NEW.id
) WHERE id=NEW.id AND nullif(trim(NEW.designation,char(9,10,11,12,13,32)),'') IS NULL;
SELECT RAISE(ABORT,'Périmètre de numérotation introuvable')
WHERE (SELECT designation FROM ouvrages_hydrauliques WHERE id=NEW.id) IS NULL;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_ouvrages_hydrauliques_UPDATE AFTER UPDATE OF id,type_id,designation,commentaire,date_debut,date_fin,geom_points,geom_lignes,geom_polygones,multi_explicite,ah_ouvrage_id,ah_stockage_id,valid,cree_le,digue_id,ah_section_id,cote_id,position_id ON ouvrages_hydrauliques
WHEN NOT EXISTS (SELECT 1 FROM _ecriture WHERE creation_table='ouvrages_hydrauliques' AND creation_id=NEW.id) BEGIN
UPDATE ouvrages_hydrauliques SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_desordres_INSERT BEFORE INSERT ON desordres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
UPDATE desordres SET designation=(
    SELECT proposition FROM _designations_proposees WHERE famille='desordres' AND id=NEW.id
) WHERE id=NEW.id AND nullif(trim(NEW.designation,char(9,10,11,12,13,32)),'') IS NULL;
SELECT RAISE(ABORT,'Périmètre de numérotation introuvable')
WHERE (SELECT designation FROM desordres WHERE id=NEW.id) IS NULL;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_desordres_UPDATE AFTER UPDATE OF equipement_mesure_id,ouvrage_hydraulique_id,ouvrage_particulier_id,reseau_equipement_id,partie_physique_id,digue_id,ah_ouvrage_id,ah_section_id,ah_stockage_id,milieu_naturel_id,id,type_desordre_id,categorie_desordre_id,designation,commentaire,cote_id,position_id,date_debut,date_fin,geom_points,geom_lignes,geom_polygones,multi_explicite,valid,cree_le,cheminement_id,vegetation_id,structure_id ON desordres
WHEN NOT EXISTS (SELECT 1 FROM _ecriture WHERE creation_table='desordres' AND creation_id=NEW.id) BEGIN
UPDATE desordres SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER chronologie_desordre BEFORE UPDATE OF date_debut ON desordres
WHEN EXISTS (SELECT 1 FROM observations WHERE desordre_id=OLD.id AND date_observation<NEW.date_debut)
BEGIN
    SELECT RAISE(ABORT,'Le début du désordre est postérieur à une observation.');
END;
CREATE TRIGGER chronologie_observation_INSERT BEFORE INSERT ON observations
WHEN NEW.desordre_id IS NOT NULL AND NEW.date_observation < (SELECT date_debut FROM desordres WHERE id=NEW.desordre_id)
BEGIN
    SELECT RAISE(ABORT,'Une observation ne peut pas précéder le début du désordre.');
END;
CREATE TRIGGER chronologie_observation_UPDATE BEFORE UPDATE OF date_observation,desordre_id ON observations
WHEN NEW.desordre_id IS NOT NULL AND NEW.date_observation < (SELECT date_debut FROM desordres WHERE id=NEW.desordre_id)
BEGIN
    SELECT RAISE(ABORT,'Une observation ne peut pas précéder le début du désordre.');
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
CREATE TRIGGER auteur_observations_UPDATE AFTER UPDATE OF geom_points,geom_lignes,geom_polygones,multi_explicite,id,desordre_id,partie_physique_id,ouvrage_hydraulique_id,equipement_mesure_id,cheminement_id,vegetation_id,ouvrage_particulier_id,reseau_equipement_id,urgence_id,designation,date_observation,suite_apporter_id,valid,cree_le,ah_ouvrage_id,ah_stockage_id,ah_section_id,milieu_naturel_id,digue_id,structure_id,commentaire ON observations BEGIN
UPDATE observations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_prestations_objets_INSERT BEFORE INSERT ON prestations_objets BEGIN
SELECT RAISE(ABORT,'Collection figée pendant le reclassement')
 WHERE EXISTS(SELECT 1 FROM _ecriture WHERE reclassement IS NOT NULL);
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'Attribution de l’association invalide')
    WHERE NEW.cree_par IS NOT (SELECT auteur FROM _ecriture WHERE id=1)
       OR NEW.cree_le IS NOT (SELECT instant FROM _ecriture WHERE id=1);
SELECT RAISE(ABORT,'Le désordre doit relever du patrimoine principal de la prestation')
    WHERE NEW.desordre_id IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM v_liens_patrimoine p JOIN v_ascendance_desordres d
        ON d.famille=p.parent_famille AND d.objet_id=p.parent_id
        WHERE p.famille='prestations' AND p.objet_id=NEW.prestation_id AND d.desordre_id=NEW.desordre_id
    );
SELECT RAISE(ABORT,'Le composant doit appartenir directement au patrimoine principal')
    WHERE NEW.desordre_id IS NULL AND NOT EXISTS (
        SELECT 1 FROM v_liens_patrimoine p JOIN v_liens_patrimoine l USING(parent_famille,parent_id)
        WHERE p.famille='prestations' AND p.objet_id=NEW.prestation_id
          AND p.parent_famille IN ('digues','ah_sections','ah_ouvrage','ah_stockage','milieux_naturels')
          AND ((l.famille='parties_physiques' AND l.objet_id=NEW.partie_physique_id) OR
              (l.famille='structures_constitutives' AND l.objet_id=NEW.structure_id) OR
              (l.famille='ouvrages_hydrauliques' AND l.objet_id=NEW.ouvrage_hydraulique_id) OR
              (l.famille='ouvrages_particuliers' AND l.objet_id=NEW.ouvrage_particulier_id) OR
              (l.famille='reseaux_equipements' AND l.objet_id=NEW.reseau_equipement_id) OR
              (l.famille='equipements_mesure' AND l.objet_id=NEW.equipement_mesure_id) OR
              (l.famille='cheminements' AND l.objet_id=NEW.cheminement_id) OR
              (l.famille='vegetation' AND l.objet_id=NEW.vegetation_id))
    );
SELECT RAISE(ABORT,'Association ou UUID déjà présent')
    WHERE EXISTS(SELECT 1 FROM prestations_objets WHERE id=NEW.id OR rowid=NEW.rowid OR (desordre_id=NEW.desordre_id AND prestation_id=NEW.prestation_id)
                    OR (partie_physique_id=NEW.partie_physique_id AND prestation_id=NEW.prestation_id)
                    OR (structure_id=NEW.structure_id AND prestation_id=NEW.prestation_id)
                    OR (ouvrage_hydraulique_id=NEW.ouvrage_hydraulique_id AND prestation_id=NEW.prestation_id)
                    OR (ouvrage_particulier_id=NEW.ouvrage_particulier_id AND prestation_id=NEW.prestation_id)
                    OR (reseau_equipement_id=NEW.reseau_equipement_id AND prestation_id=NEW.prestation_id)
                    OR (equipement_mesure_id=NEW.equipement_mesure_id AND prestation_id=NEW.prestation_id)
                    OR (cheminement_id=NEW.cheminement_id AND prestation_id=NEW.prestation_id)
                    OR (vegetation_id=NEW.vegetation_id AND prestation_id=NEW.prestation_id));
END;
CREATE TRIGGER garde_prestations_objets_UPDATE BEFORE UPDATE ON prestations_objets BEGIN
SELECT RAISE(ABORT,'Collection figée pendant le reclassement')
 WHERE EXISTS(SELECT 1 FROM _ecriture WHERE reclassement IS NOT NULL) AND NEW.contribue_emprise IS NOT OLD.contribue_emprise;
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'Identité, extrémités et attribution du lien immuables')
    WHERE NEW.rowid IS NOT OLD.rowid
       OR NEW.id IS NOT OLD.id
       OR NEW.prestation_id IS NOT OLD.prestation_id
       OR NEW.cree_le IS NOT OLD.cree_le
       OR NEW.cree_par IS NOT OLD.cree_par;
SELECT RAISE(ABORT,'Extrémité du lien immuable')
WHERE (NEW.desordre_id IS NOT OLD.desordre_id
       OR NEW.partie_physique_id IS NOT OLD.partie_physique_id
       OR NEW.structure_id IS NOT OLD.structure_id
       OR NEW.ouvrage_hydraulique_id IS NOT OLD.ouvrage_hydraulique_id
       OR NEW.ouvrage_particulier_id IS NOT OLD.ouvrage_particulier_id
       OR NEW.reseau_equipement_id IS NOT OLD.reseau_equipement_id
       OR NEW.equipement_mesure_id IS NOT OLD.equipement_mesure_id
       OR NEW.cheminement_id IS NOT OLD.cheminement_id
       OR NEW.vegetation_id IS NOT OLD.vegetation_id)
 AND NOT EXISTS (SELECT 1 FROM _ecriture WHERE reclassement IS NOT NULL
       AND ((json_extract(reclassement,'$.source')='parties_physiques' AND OLD.partie_physique_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='structures_constitutives' AND OLD.structure_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='ouvrages_hydrauliques' AND OLD.ouvrage_hydraulique_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='ouvrages_particuliers' AND OLD.ouvrage_particulier_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='reseaux_equipements' AND OLD.reseau_equipement_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='equipements_mesure' AND OLD.equipement_mesure_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='cheminements' AND OLD.cheminement_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='vegetation' AND OLD.vegetation_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='desordres' AND OLD.desordre_id=json_extract(reclassement,'$.id')))
       AND ((json_extract(reclassement,'$.cible')='parties_physiques' AND NEW.partie_physique_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='structures_constitutives' AND NEW.structure_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='ouvrages_hydrauliques' AND NEW.ouvrage_hydraulique_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='ouvrages_particuliers' AND NEW.ouvrage_particulier_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='reseaux_equipements' AND NEW.reseau_equipement_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='equipements_mesure' AND NEW.equipement_mesure_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='cheminements' AND NEW.cheminement_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='vegetation' AND NEW.vegetation_id=json_extract(reclassement,'$.id'))));
SELECT RAISE(ABORT,'Promotion du désordre impossible hors du patrimoine principal')
WHERE OLD.contribue_emprise=0 AND NEW.contribue_emprise=1 AND NEW.desordre_id IS NOT NULL
  AND NOT EXISTS (
      SELECT 1 FROM v_liens_patrimoine p JOIN v_ascendance_desordres d
      ON d.famille=p.parent_famille AND d.objet_id=p.parent_id
      WHERE p.famille='prestations' AND p.objet_id=NEW.prestation_id AND d.desordre_id=NEW.desordre_id
  );
SELECT RAISE(ABORT,'Promotion impossible hors du patrimoine principal')
WHERE OLD.contribue_emprise=0 AND NEW.contribue_emprise=1 AND NEW.desordre_id IS NULL
  AND NOT EXISTS (
      SELECT 1 FROM v_prestations_objets a JOIN v_liens_patrimoine t USING(famille,objet_id)
      WHERE a.association_id=OLD.id AND t.parent_famille=a.patrimoine_famille AND t.parent_id=a.patrimoine_id);
END;
CREATE TRIGGER garde_prestations_objets_DELETE BEFORE DELETE ON prestations_objets BEGIN
SELECT RAISE(ABORT,'Collection figée pendant le reclassement')
 WHERE EXISTS(SELECT 1 FROM _ecriture WHERE reclassement IS NOT NULL);
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
END;


CREATE TRIGGER verifier_liens_INSERT AFTER INSERT ON prestations_objets
WHEN NEW.contribue_emprise=1
BEGIN
    UPDATE _ecriture SET emprises_a_controler=json_insert(emprises_a_controler,'$[#]',NEW.prestation_id)
    WHERE NOT EXISTS (SELECT 1 FROM json_each(emprises_a_controler) WHERE value=NEW.prestation_id);
END;

CREATE TRIGGER verifier_liens_UPDATE AFTER UPDATE ON prestations_objets
WHEN NEW.contribue_emprise=1 OR OLD.contribue_emprise=1
BEGIN
    UPDATE _ecriture SET emprises_a_controler=json_insert(emprises_a_controler,'$[#]',NEW.prestation_id)
    WHERE NOT EXISTS (SELECT 1 FROM json_each(emprises_a_controler) WHERE value=NEW.prestation_id);
END;

CREATE TRIGGER verifier_liens_DELETE AFTER DELETE ON prestations_objets
WHEN OLD.contribue_emprise=1
BEGIN
    UPDATE _ecriture SET emprises_a_controler=json_insert(emprises_a_controler,'$[#]',OLD.prestation_id)
    WHERE NOT EXISTS (SELECT 1 FROM json_each(emprises_a_controler) WHERE value=OLD.prestation_id);
END;
CREATE TRIGGER patrimoine_principal_associe BEFORE UPDATE ON prestations
WHEN (NEW.digue_id IS NOT OLD.digue_id
      OR NEW.ah_section_id IS NOT OLD.ah_section_id
      OR NEW.ah_ouvrage_id IS NOT OLD.ah_ouvrage_id
      OR NEW.ah_stockage_id IS NOT OLD.ah_stockage_id
      OR NEW.milieu_naturel_id IS NOT OLD.milieu_naturel_id
      OR NEW.partie_physique_id IS NOT OLD.partie_physique_id
      OR NEW.structure_id IS NOT OLD.structure_id
      OR NEW.ouvrage_hydraulique_id IS NOT OLD.ouvrage_hydraulique_id
      OR NEW.ouvrage_particulier_id IS NOT OLD.ouvrage_particulier_id
      OR NEW.reseau_equipement_id IS NOT OLD.reseau_equipement_id
      OR NEW.equipement_mesure_id IS NOT OLD.equipement_mesure_id
      OR NEW.cheminement_id IS NOT OLD.cheminement_id
      OR NEW.vegetation_id IS NOT OLD.vegetation_id
      OR NEW.cours_eau_id IS NOT OLD.cours_eau_id)
 AND EXISTS(SELECT 1 FROM prestations_objets WHERE prestation_id=OLD.id AND desordre_id IS NULL)
 AND NOT EXISTS (SELECT 1 FROM _ecriture WHERE reclassement IS NOT NULL
       AND ((json_extract(reclassement,'$.source')='parties_physiques' AND OLD.partie_physique_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='structures_constitutives' AND OLD.structure_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='ouvrages_hydrauliques' AND OLD.ouvrage_hydraulique_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='ouvrages_particuliers' AND OLD.ouvrage_particulier_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='reseaux_equipements' AND OLD.reseau_equipement_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='equipements_mesure' AND OLD.equipement_mesure_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='cheminements' AND OLD.cheminement_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.source')='vegetation' AND OLD.vegetation_id=json_extract(reclassement,'$.id')))
       AND ((json_extract(reclassement,'$.cible')='parties_physiques' AND NEW.partie_physique_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='structures_constitutives' AND NEW.structure_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='ouvrages_hydrauliques' AND NEW.ouvrage_hydraulique_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='ouvrages_particuliers' AND NEW.ouvrage_particulier_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='reseaux_equipements' AND NEW.reseau_equipement_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='equipements_mesure' AND NEW.equipement_mesure_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='cheminements' AND NEW.cheminement_id=json_extract(reclassement,'$.id'))
            OR (json_extract(reclassement,'$.cible')='vegetation' AND NEW.vegetation_id=json_extract(reclassement,'$.id'))))
BEGIN
    SELECT RAISE(ABORT,'Retirez les composants associés avant de modifier le patrimoine principal');
END;

CREATE TRIGGER verifier_mode_INSERT AFTER INSERT ON prestations
WHEN NEW.mode<>'PROPRE'
BEGIN
    UPDATE _ecriture SET emprises_a_controler=json_insert(emprises_a_controler,'$[#]',NEW.id)
    WHERE NOT EXISTS (SELECT 1 FROM json_each(emprises_a_controler) WHERE value=NEW.id);
END;

CREATE TRIGGER verifier_mode_UPDATE AFTER UPDATE ON prestations
WHEN NEW.mode IS NOT OLD.mode
BEGIN
    UPDATE _ecriture SET emprises_a_controler=json_insert(emprises_a_controler,'$[#]',NEW.id)
    WHERE NOT EXISTS (SELECT 1 FROM json_each(emprises_a_controler) WHERE value=NEW.id);
END;
CREATE TRIGGER verifier_sources_ah_sections AFTER UPDATE ON ah_sections
WHEN NEW.geom_reference IS NOT OLD.geom_reference
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE ah_section_id=NEW.id AND geometry IS NULL))
        )
    );
END;
CREATE TRIGGER verifier_sources_ah_stockage AFTER UPDATE ON ah_stockage
WHEN NEW.geom IS NOT OLD.geom
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE ah_stockage_id=NEW.id AND geometry IS NULL))
        )
    );
END;
CREATE TRIGGER verifier_sources_ah_ouvrage AFTER UPDATE ON ah_ouvrage
WHEN NEW.geom IS NOT OLD.geom
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE ah_ouvrage_id=NEW.id AND geometry IS NULL))
        )
    );
END;
CREATE TRIGGER verifier_sources_digues AFTER UPDATE ON digues
WHEN NEW.geom IS NOT OLD.geom
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE digue_id=NEW.id AND geometry IS NULL))
        )
    );
END;
CREATE TRIGGER verifier_sources_milieux_naturels AFTER UPDATE ON milieux_naturels
WHEN NEW.geom IS NOT OLD.geom
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE milieu_naturel_id=NEW.id AND geometry IS NULL))
        )
    );
END;
CREATE TRIGGER verifier_sources_parties_physiques AFTER UPDATE ON parties_physiques
WHEN NEW.geometry IS NOT OLD.geometry
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE partie_physique_id=NEW.id AND geometry IS NULL) OR a.partie_physique_id=NEW.id)
        )
    );
END;
CREATE TRIGGER verifier_sources_structures_constitutives AFTER UPDATE ON structures_constitutives
WHEN NEW.geometry IS NOT OLD.geometry
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE structure_id=NEW.id AND geometry IS NULL) OR a.structure_id=NEW.id)
        )
    );
END;
CREATE TRIGGER verifier_sources_ouvrages_hydrauliques AFTER UPDATE ON ouvrages_hydrauliques
WHEN NEW.geometry IS NOT OLD.geometry
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE ouvrage_hydraulique_id=NEW.id AND geometry IS NULL) OR a.ouvrage_hydraulique_id=NEW.id)
        )
    );
END;
CREATE TRIGGER verifier_sources_ouvrages_particuliers AFTER UPDATE ON ouvrages_particuliers
WHEN NEW.geometry IS NOT OLD.geometry
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE ouvrage_particulier_id=NEW.id AND geometry IS NULL) OR a.ouvrage_particulier_id=NEW.id)
        )
    );
END;
CREATE TRIGGER verifier_sources_reseaux_equipements AFTER UPDATE ON reseaux_equipements
WHEN NEW.geometry IS NOT OLD.geometry
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE reseau_equipement_id=NEW.id AND geometry IS NULL) OR a.reseau_equipement_id=NEW.id)
        )
    );
END;
CREATE TRIGGER verifier_sources_equipements_mesure AFTER UPDATE ON equipements_mesure
WHEN NEW.geometry IS NOT OLD.geometry
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE equipement_mesure_id=NEW.id AND geometry IS NULL) OR a.equipement_mesure_id=NEW.id)
        )
    );
END;
CREATE TRIGGER verifier_sources_cheminements AFTER UPDATE ON cheminements
WHEN NEW.geometry IS NOT OLD.geometry
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE cheminement_id=NEW.id AND geometry IS NULL) OR a.cheminement_id=NEW.id)
        )
    );
END;
CREATE TRIGGER verifier_sources_vegetation AFTER UPDATE ON vegetation
WHEN NEW.geometry IS NOT OLD.geometry
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id IN (SELECT id FROM desordres WHERE vegetation_id=NEW.id AND geometry IS NULL) OR a.vegetation_id=NEW.id)
        )
    );
END;
CREATE TRIGGER verifier_sources_desordres AFTER UPDATE ON desordres
WHEN NEW.geometry IS NOT OLD.geometry OR NEW.geometry IS NULL
BEGIN
    UPDATE _ecriture SET emprises_a_controler=(
        SELECT json_group_array(DISTINCT value) FROM (
            SELECT value FROM json_each(emprises_a_controler)
            UNION ALL SELECT DISTINCT a.prestation_id FROM prestations_objets a JOIN prestations p ON p.id=a.prestation_id
WHERE p.mode='ASSOCIATIONS' AND a.contribue_emprise=1 AND (a.desordre_id=NEW.id)
        )
    );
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
CREATE TRIGGER auteur_photos_UPDATE AFTER UPDATE OF id,observation_id,prestation_id,date_photo,designation,commentaire,valid,storage_key,cree_le ON photos BEGIN
UPDATE photos SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_prestations_INSERT BEFORE INSERT ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations') WHERE NEW.id IS NULL OR NEW.position_id IS NULL OR NEW.cote_id IS NULL OR NEW.rive_id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations.rowid') WHERE EXISTS(SELECT 1 FROM prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations.id') WHERE EXISTS(SELECT 1 FROM prestations WHERE id=NEW.id);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL;
END;
CREATE TRIGGER garde_prestations_UPDATE BEFORE UPDATE ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations') WHERE NEW.id IS NULL OR NEW.position_id IS NULL OR NEW.cote_id IS NULL OR NEW.rive_id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations.rowid') WHERE EXISTS(SELECT 1 FROM prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations.id') WHERE EXISTS(SELECT 1 FROM prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_prestations_DELETE BEFORE DELETE ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
CREATE TRIGGER auteur_prestations_UPDATE AFTER UPDATE OF valid,cours_eau_id,digue_id,ah_stockage_id,ah_ouvrage_id,milieu_naturel_id,partie_physique_id,cheminement_id,vegetation_id,id,designation,type_prestation_id,prestataire_id,statut_id,date_debut,date_fin,quantite,unite,description,mode,geom,technicien_id,cree_le,origine_mesures,ah_section_id,structure_id,ouvrage_particulier_id,reseau_equipement_id,ouvrage_hydraulique_id,equipement_mesure_id,capture_le,cote_id,position_id,rive_id ON prestations BEGIN
UPDATE prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_contour_administratif_INSERT BEFORE INSERT ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Révision obligatoire') WHERE NEW.version IS NULL;
SELECT RAISE(ABORT,'Collision interdite contour_administratif.rowid') WHERE EXISTS(SELECT 1 FROM contour_administratif WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL OR NEW.cree_le IS NULL;
END;
CREATE TRIGGER garde_contour_administratif_UPDATE BEFORE UPDATE ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Révision obligatoire') WHERE NEW.version IS NULL;
SELECT RAISE(ABORT,'Collision interdite contour_administratif.rowid') WHERE EXISTS(SELECT 1 FROM contour_administratif WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_contour_administratif_DELETE BEFORE DELETE ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_contour_administratif BEFORE UPDATE OF cree_le ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_contour_administratif BEFORE UPDATE OF cree_par ON contour_administratif
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='contour_administratif' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_contour_administratif BEFORE UPDATE OF modifie_par,date_modification ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_contour_administratif BEFORE UPDATE OF version ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_contour_administratif_INSERT AFTER INSERT ON contour_administratif BEGIN
UPDATE _ecriture SET creation_table='contour_administratif',creation_id=NEW.id WHERE id=1;
UPDATE contour_administratif SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_contour_administratif_UPDATE AFTER UPDATE OF id,nom,geom,cree_le ON contour_administratif BEGIN
UPDATE contour_administratif SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;

CREATE TRIGGER garde_bassin_hydrographique_INSERT BEFORE INSERT ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Révision obligatoire') WHERE NEW.version IS NULL;
SELECT RAISE(ABORT,'Collision interdite bassin_hydrographique.rowid') WHERE EXISTS(SELECT 1 FROM bassin_hydrographique WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL OR NEW.cree_le IS NULL;
END;
CREATE TRIGGER garde_bassin_hydrographique_UPDATE BEFORE UPDATE ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Révision obligatoire') WHERE NEW.version IS NULL;
SELECT RAISE(ABORT,'Collision interdite bassin_hydrographique.rowid') WHERE EXISTS(SELECT 1 FROM bassin_hydrographique WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_bassin_hydrographique_DELETE BEFORE DELETE ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_bassin_hydrographique BEFORE UPDATE OF cree_le ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_bassin_hydrographique BEFORE UPDATE OF cree_par ON bassin_hydrographique
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='bassin_hydrographique' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_bassin_hydrographique BEFORE UPDATE OF modifie_par,date_modification ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_bassin_hydrographique BEFORE UPDATE OF version ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_bassin_hydrographique_INSERT AFTER INSERT ON bassin_hydrographique BEGIN
UPDATE _ecriture SET creation_table='bassin_hydrographique',creation_id=NEW.id WHERE id=1;
UPDATE bassin_hydrographique SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_bassin_hydrographique_UPDATE AFTER UPDATE OF id,nom,geom,cree_le ON bassin_hydrographique BEGIN
UPDATE bassin_hydrographique SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;

CREATE TRIGGER garde_structures_constitutives_INSERT BEFORE INSERT ON structures_constitutives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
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
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0
        OR (SELECT defer_foreign_keys FROM pragma_defer_foreign_keys)<>0;
END;
CREATE TRIGGER creation_structures_constitutives BEFORE UPDATE OF cree_le ON structures_constitutives BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_structures_constitutives BEFORE UPDATE OF cree_par ON structures_constitutives
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='structures_constitutives' AND creation_id=OLD.id
      AND (CASE WHEN json_extract(reclassement,'$.cible')='structures_constitutives'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END) IS NEW.cree_par AND OLD.cree_par IS NULL);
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
UPDATE structures_constitutives SET cree_par=(SELECT CASE WHEN json_extract(reclassement,'$.cible')='structures_constitutives'
                 AND json_extract(reclassement,'$.id')=creation_id
            THEN json_extract(reclassement,'$.auteur') ELSE auteur END FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE structures_constitutives SET designation=(
    SELECT proposition FROM _designations_proposees WHERE famille='structures_constitutives' AND id=NEW.id
) WHERE id=NEW.id AND nullif(trim(NEW.designation,char(9,10,11,12,13,32)),'') IS NULL;
SELECT RAISE(ABORT,'Périmètre de numérotation introuvable')
WHERE (SELECT designation FROM structures_constitutives WHERE id=NEW.id) IS NULL;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_structures_constitutives_UPDATE AFTER UPDATE OF id,designation,commentaire,date_debut,date_fin,fonction_id,materiau_id,position_id,cote_id,valid,cree_le,type_structure_id,geom_lignes,geom_polygones,multi_explicite,digue_id,ah_ouvrage_id,ah_stockage_id,ah_section_id ON structures_constitutives
WHEN NOT EXISTS (SELECT 1 FROM _ecriture WHERE creation_table='structures_constitutives' AND creation_id=NEW.id) BEGIN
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
SELECT RAISE(ABORT,'Révision obligatoire') WHERE NEW.version IS NULL;
SELECT RAISE(ABORT,'Collision interdite troncons_virtuels.rowid') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite troncons_virtuels.id') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE id=NEW.id);
SELECT RAISE(ABORT,'Début de secteur déjà utilisé') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE digue_id=NEW.digue_id AND debut_m=NEW.debut_m);
SELECT RAISE(ABORT,'Les auteurs sont attribués par la base') WHERE NEW.cree_par IS NOT NULL OR NEW.modifie_par IS NOT NULL OR NEW.cree_le IS NULL;
END;
CREATE TRIGGER garde_troncons_virtuels_UPDATE BEFORE UPDATE ON troncons_virtuels BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'UUID de secteur requis') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Révision obligatoire') WHERE NEW.version IS NULL;
SELECT RAISE(ABORT,'Collision interdite troncons_virtuels.rowid') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite troncons_virtuels.id') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE id=NEW.id AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Début de secteur déjà utilisé') WHERE EXISTS(SELECT 1 FROM troncons_virtuels WHERE digue_id=NEW.digue_id AND debut_m=NEW.debut_m AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_troncons_virtuels_DELETE BEFORE DELETE ON troncons_virtuels BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1 AND auteur IS NOT NULL) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_troncons_virtuels BEFORE UPDATE OF cree_le ON troncons_virtuels BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER auteur_creation_immuable_troncons_virtuels BEFORE UPDATE OF cree_par ON troncons_virtuels
WHEN NEW.cree_par IS NOT OLD.cree_par BEGIN
SELECT RAISE(ABORT,'Auteur de création immuable') WHERE NOT EXISTS (
    SELECT 1 FROM _ecriture WHERE creation_table='troncons_virtuels' AND creation_id=OLD.id
      AND auteur IS NEW.cree_par AND OLD.cree_par IS NULL);
END;
CREATE TRIGGER attribution_troncons_virtuels BEFORE UPDATE OF modifie_par,date_modification ON troncons_virtuels BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_troncons_virtuels BEFORE UPDATE OF version ON troncons_virtuels BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_troncons_virtuels_INSERT AFTER INSERT ON troncons_virtuels BEGIN
UPDATE _ecriture SET creation_table='troncons_virtuels',creation_id=NEW.id WHERE id=1;
UPDATE troncons_virtuels SET cree_par=(SELECT auteur FROM _ecriture),modifie_par=(SELECT auteur FROM _ecriture),
    date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
UPDATE _ecriture SET creation_table=NULL,creation_id=NULL WHERE id=1;
END;
CREATE TRIGGER auteur_troncons_virtuels_UPDATE AFTER UPDATE OF id,digue_id,designation,debut_m,cree_le ON troncons_virtuels BEGIN
UPDATE troncons_virtuels SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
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
FROM prestations p JOIN milieux_naturels o ON o.id=p.milieu_naturel_id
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
FROM prestations p JOIN reseaux_equipements o ON o.id=p.reseau_equipement_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN equipements_mesure o ON o.id=p.equipement_mesure_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN cheminements o ON o.id=p.cheminement_id
UNION ALL
SELECT p.id AS prestation_id, o.geometry AS geom
FROM prestations p JOIN vegetation o ON o.id=p.vegetation_id;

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
CREATE VIEW v_bornes_troncons AS
SELECT s.*, coalesce((SELECT min(n.debut_m) FROM troncons_virtuels n
                      WHERE n.digue_id=s.digue_id AND n.debut_m>s.debut_m),
                     ST_Length(d.geom)) AS fin_m, s.rowid AS qgis_fid
FROM troncons_virtuels s JOIN digues d ON d.id=s.digue_id;

CREATE VIEW qgis_troncons_virtuels_carte AS
SELECT s.*, ST_Line_Substring(d.geom, s.debut_m/ST_Length(d.geom),
                              s.fin_m/ST_Length(d.geom)) AS geom
FROM v_bornes_troncons s JOIN digues d ON d.id=s.digue_id;

INSERT INTO views_geometry_columns VALUES
('qgis_troncons_virtuels_carte','geom','qgis_fid','digues','geom',1);

-- L'éditeur confirme le tracé pour cette seule digue à l'ouverture du contexte.
CREATE TRIGGER revalider_secteurs BEFORE UPDATE OF geom ON digues
WHEN OLD.geom IS NOT NEW.geom AND OLD.id IS NOT (SELECT digue_revalidee FROM _ecriture)
 AND EXISTS (SELECT 1 FROM troncons_virtuels WHERE digue_id=OLD.id)
BEGIN
    SELECT RAISE(ABORT,'Revalidez les bornes avant de corriger le tracé.');
END;

CREATE TRIGGER ordre_troncons BEFORE UPDATE OF id,digue_id,debut_m ON troncons_virtuels
WHEN NEW.id IS NOT OLD.id OR NEW.digue_id IS NOT OLD.digue_id OR EXISTS (
    SELECT 1 FROM troncons_virtuels n WHERE n.digue_id=OLD.digue_id
    AND n.debut_m BETWEEN min(OLD.debut_m,NEW.debut_m) AND max(OLD.debut_m,NEW.debut_m)
    AND n.id<>OLD.id
) BEGIN
    SELECT RAISE(ABORT,'Identité, digue et ordre des tronçons à conserver.');
END;

-- Le successeur absorbe tout le premier tronçon ou la moitié du tronçon intérieur.
-- Sans successeur, la fin du précédent devient automatiquement celle de la digue.
CREATE TRIGGER repartir_troncon AFTER DELETE ON troncons_virtuels BEGIN
    UPDATE troncons_virtuels
    SET debut_m=CASE WHEN OLD.debut_m=0 THEN 0 ELSE OLD.debut_m+(debut_m-OLD.debut_m)/2 END
    WHERE digue_id=OLD.digue_id AND debut_m=(
        SELECT min(n.debut_m) FROM troncons_virtuels n
        WHERE n.digue_id=OLD.digue_id AND n.debut_m>OLD.debut_m
    );
END;

-- Le contexte doit être fermé avant COMMIT, y compris après un changement de tracé.
CREATE TRIGGER verifier_secteurs BEFORE DELETE ON _ecriture BEGIN
    SELECT RAISE(ABORT,'Contexte de création encore ouvert') WHERE OLD.creation_table IS NOT NULL;
    SELECT RAISE(ABORT,'La première borne doit être à zéro.') WHERE EXISTS (
        SELECT 1 FROM troncons_virtuels GROUP BY digue_id HAVING min(debut_m)<>0
    );
    SELECT RAISE(ABORT,'Secteur hors du tracé propre de la digue.') WHERE EXISTS (
        SELECT 1 FROM troncons_virtuels s JOIN digues d ON d.id=s.digue_id
        WHERE d.geom IS NULL OR NOT (s.debut_m < ST_Length(d.geom))
    );
END;

CREATE INDEX digues_cours_eau_idx ON digues(cours_eau_id);
CREATE INDEX ah_cours_eau_idx ON ah(cours_eau_id);

PRAGMA application_id=1195724097;
-- BEGIN DESIGNATIONS NFC 926
-- Données dérivées d’Unicode 15.0.0 · licence Unicode, voir NOTICE.
CREATE TABLE _unicode_designations (
    cp INTEGER PRIMARY KEY,
    ccc INTEGER NOT NULL,
    decomposition TEXT,
    casefold TEXT
) STRICT;
CREATE TABLE _unicode_compositions (
    premier TEXT NOT NULL,
    suivant TEXT NOT NULL,
    compose TEXT NOT NULL,
    PRIMARY KEY (premier,suivant)
) STRICT, WITHOUT ROWID;

INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[65,0,null,"a"],[66,0,null,"b"],[67,0,null,"c"],[68,0,null,"d"],[69,0,null,"e"],[70,0,null,"f"],[71,0,null,"g"],[72,0,null,"h"],[73,0,null,"i"],[74,0,null,"j"],[75,0,null,"k"],[76,0,null,"l"],[77,0,null,"m"],[78,0,null,"n"],[79,0,null,"o"],[80,0,null,"p"],[81,0,null,"q"],[82,0,null,"r"],[83,0,null,"s"],[84,0,null,"t"],[85,0,null,"u"],[86,0,null,"v"],[87,0,null,"w"],[88,0,null,"x"],[89,0,null,"y"],[90,0,null,"z"],[181,0,null,"\u03bc"],[192,0,"A\u0300","\u00e0"],[193,0,"A\u0301","\u00e1"],[194,0,"A\u0302","\u00e2"],[195,0,"A\u0303","\u00e3"],[196,0,"A\u0308","\u00e4"],[197,0,"A\u030a","\u00e5"],[198,0,null,"\u00e6"],[199,0,"C\u0327","\u00e7"],[200,0,"E\u0300","\u00e8"],[201,0,"E\u0301","\u00e9"],[202,0,"E\u0302","\u00ea"],[203,0,"E\u0308","\u00eb"],[204,0,"I\u0300","\u00ec"],[205,0,"I\u0301","\u00ed"],[206,0,"I\u0302","\u00ee"],[207,0,"I\u0308","\u00ef"],[208,0,null,"\u00f0"],[209,0,"N\u0303","\u00f1"],[210,0,"O\u0300","\u00f2"],[211,0,"O\u0301","\u00f3"],[212,0,"O\u0302","\u00f4"],[213,0,"O\u0303","\u00f5"],[214,0,"O\u0308","\u00f6"],[216,0,null,"\u00f8"],[217,0,"U\u0300","\u00f9"],[218,0,"U\u0301","\u00fa"],[219,0,"U\u0302","\u00fb"],[220,0,"U\u0308","\u00fc"],[221,0,"Y\u0301","\u00fd"],[222,0,null,"\u00fe"],[223,0,null,"ss"],[224,0,"a\u0300",null],[225,0,"a\u0301",null],[226,0,"a\u0302",null],[227,0,"a\u0303",null],[228,0,"a\u0308",null],[229,0,"a\u030a",null],[231,0,"c\u0327",null],[232,0,"e\u0300",null],[233,0,"e\u0301",null],[234,0,"e\u0302",null],[235,0,"e\u0308",null],[236,0,"i\u0300",null],[237,0,"i\u0301",null],[238,0,"i\u0302",null],[239,0,"i\u0308",null],[241,0,"n\u0303",null],[242,0,"o\u0300",null],[243,0,"o\u0301",null],[244,0,"o\u0302",null],[245,0,"o\u0303",null],[246,0,"o\u0308",null],[249,0,"u\u0300",null],[250,0,"u\u0301",null],[251,0,"u\u0302",null],[252,0,"u\u0308",null],[253,0,"y\u0301",null],[255,0,"y\u0308",null],[256,0,"A\u0304","\u0101"],[257,0,"a\u0304",null],[258,0,"A\u0306","\u0103"],[259,0,"a\u0306",null],[260,0,"A\u0328","\u0105"],[261,0,"a\u0328",null],[262,0,"C\u0301","\u0107"],[263,0,"c\u0301",null],[264,0,"C\u0302","\u0109"],[265,0,"c\u0302",null],[266,0,"C\u0307","\u010b"],[267,0,"c\u0307",null],[268,0,"C\u030c","\u010d"],[269,0,"c\u030c",null],[270,0,"D\u030c","\u010f"],[271,0,"d\u030c",null],[272,0,null,"\u0111"],[274,0,"E\u0304","\u0113"],[275,0,"e\u0304",null],[276,0,"E\u0306","\u0115"],[277,0,"e\u0306",null],[278,0,"E\u0307","\u0117"],[279,0,"e\u0307",null],[280,0,"E\u0328","\u0119"],[281,0,"e\u0328",null],[282,0,"E\u030c","\u011b"],[283,0,"e\u030c",null],[284,0,"G\u0302","\u011d"],[285,0,"g\u0302",null],[286,0,"G\u0306","\u011f"],[287,0,"g\u0306",null],[288,0,"G\u0307","\u0121"],[289,0,"g\u0307",null],[290,0,"G\u0327","\u0123"],[291,0,"g\u0327",null],[292,0,"H\u0302","\u0125"],[293,0,"h\u0302",null],[294,0,null,"\u0127"],[296,0,"I\u0303","\u0129"],[297,0,"i\u0303",null],[298,0,"I\u0304","\u012b"],[299,0,"i\u0304",null],[300,0,"I\u0306","\u012d"],[301,0,"i\u0306",null],[302,0,"I\u0328","\u012f"],[303,0,"i\u0328",null],[304,0,"I\u0307","i\u0307"],[306,0,null,"\u0133"],[308,0,"J\u0302","\u0135"],[309,0,"j\u0302",null],[310,0,"K\u0327","\u0137"],[311,0,"k\u0327",null],[313,0,"L\u0301","\u013a"],[314,0,"l\u0301",null],[315,0,"L\u0327","\u013c"],[316,0,"l\u0327",null],[317,0,"L\u030c","\u013e"],[318,0,"l\u030c",null],[319,0,null,"\u0140"],[321,0,null,"\u0142"],[323,0,"N\u0301","\u0144"],[324,0,"n\u0301",null],[325,0,"N\u0327","\u0146"],[326,0,"n\u0327",null],[327,0,"N\u030c","\u0148"],[328,0,"n\u030c",null],[329,0,null,"\u02bcn"],[330,0,null,"\u014b"],[332,0,"O\u0304","\u014d"],[333,0,"o\u0304",null],[334,0,"O\u0306","\u014f"],[335,0,"o\u0306",null],[336,0,"O\u030b","\u0151"],[337,0,"o\u030b",null],[338,0,null,"\u0153"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[340,0,"R\u0301","\u0155"],[341,0,"r\u0301",null],[342,0,"R\u0327","\u0157"],[343,0,"r\u0327",null],[344,0,"R\u030c","\u0159"],[345,0,"r\u030c",null],[346,0,"S\u0301","\u015b"],[347,0,"s\u0301",null],[348,0,"S\u0302","\u015d"],[349,0,"s\u0302",null],[350,0,"S\u0327","\u015f"],[351,0,"s\u0327",null],[352,0,"S\u030c","\u0161"],[353,0,"s\u030c",null],[354,0,"T\u0327","\u0163"],[355,0,"t\u0327",null],[356,0,"T\u030c","\u0165"],[357,0,"t\u030c",null],[358,0,null,"\u0167"],[360,0,"U\u0303","\u0169"],[361,0,"u\u0303",null],[362,0,"U\u0304","\u016b"],[363,0,"u\u0304",null],[364,0,"U\u0306","\u016d"],[365,0,"u\u0306",null],[366,0,"U\u030a","\u016f"],[367,0,"u\u030a",null],[368,0,"U\u030b","\u0171"],[369,0,"u\u030b",null],[370,0,"U\u0328","\u0173"],[371,0,"u\u0328",null],[372,0,"W\u0302","\u0175"],[373,0,"w\u0302",null],[374,0,"Y\u0302","\u0177"],[375,0,"y\u0302",null],[376,0,"Y\u0308","\u00ff"],[377,0,"Z\u0301","\u017a"],[378,0,"z\u0301",null],[379,0,"Z\u0307","\u017c"],[380,0,"z\u0307",null],[381,0,"Z\u030c","\u017e"],[382,0,"z\u030c",null],[383,0,null,"s"],[385,0,null,"\u0253"],[386,0,null,"\u0183"],[388,0,null,"\u0185"],[390,0,null,"\u0254"],[391,0,null,"\u0188"],[393,0,null,"\u0256"],[394,0,null,"\u0257"],[395,0,null,"\u018c"],[398,0,null,"\u01dd"],[399,0,null,"\u0259"],[400,0,null,"\u025b"],[401,0,null,"\u0192"],[403,0,null,"\u0260"],[404,0,null,"\u0263"],[406,0,null,"\u0269"],[407,0,null,"\u0268"],[408,0,null,"\u0199"],[412,0,null,"\u026f"],[413,0,null,"\u0272"],[415,0,null,"\u0275"],[416,0,"O\u031b","\u01a1"],[417,0,"o\u031b",null],[418,0,null,"\u01a3"],[420,0,null,"\u01a5"],[422,0,null,"\u0280"],[423,0,null,"\u01a8"],[425,0,null,"\u0283"],[428,0,null,"\u01ad"],[430,0,null,"\u0288"],[431,0,"U\u031b","\u01b0"],[432,0,"u\u031b",null],[433,0,null,"\u028a"],[434,0,null,"\u028b"],[435,0,null,"\u01b4"],[437,0,null,"\u01b6"],[439,0,null,"\u0292"],[440,0,null,"\u01b9"],[444,0,null,"\u01bd"],[452,0,null,"\u01c6"],[453,0,null,"\u01c6"],[455,0,null,"\u01c9"],[456,0,null,"\u01c9"],[458,0,null,"\u01cc"],[459,0,null,"\u01cc"],[461,0,"A\u030c","\u01ce"],[462,0,"a\u030c",null],[463,0,"I\u030c","\u01d0"],[464,0,"i\u030c",null],[465,0,"O\u030c","\u01d2"],[466,0,"o\u030c",null],[467,0,"U\u030c","\u01d4"],[468,0,"u\u030c",null],[469,0,"U\u0308\u0304","\u01d6"],[470,0,"u\u0308\u0304",null],[471,0,"U\u0308\u0301","\u01d8"],[472,0,"u\u0308\u0301",null],[473,0,"U\u0308\u030c","\u01da"],[474,0,"u\u0308\u030c",null],[475,0,"U\u0308\u0300","\u01dc"],[476,0,"u\u0308\u0300",null],[478,0,"A\u0308\u0304","\u01df"],[479,0,"a\u0308\u0304",null],[480,0,"A\u0307\u0304","\u01e1"],[481,0,"a\u0307\u0304",null],[482,0,"\u00c6\u0304","\u01e3"],[483,0,"\u00e6\u0304",null],[484,0,null,"\u01e5"],[486,0,"G\u030c","\u01e7"],[487,0,"g\u030c",null],[488,0,"K\u030c","\u01e9"],[489,0,"k\u030c",null],[490,0,"O\u0328","\u01eb"],[491,0,"o\u0328",null],[492,0,"O\u0328\u0304","\u01ed"],[493,0,"o\u0328\u0304",null],[494,0,"\u01b7\u030c","\u01ef"],[495,0,"\u0292\u030c",null],[496,0,"j\u030c","j\u030c"],[497,0,null,"\u01f3"],[498,0,null,"\u01f3"],[500,0,"G\u0301","\u01f5"],[501,0,"g\u0301",null],[502,0,null,"\u0195"],[503,0,null,"\u01bf"],[504,0,"N\u0300","\u01f9"],[505,0,"n\u0300",null],[506,0,"A\u030a\u0301","\u01fb"],[507,0,"a\u030a\u0301",null],[508,0,"\u00c6\u0301","\u01fd"],[509,0,"\u00e6\u0301",null],[510,0,"\u00d8\u0301","\u01ff"],[511,0,"\u00f8\u0301",null],[512,0,"A\u030f","\u0201"],[513,0,"a\u030f",null],[514,0,"A\u0311","\u0203"],[515,0,"a\u0311",null],[516,0,"E\u030f","\u0205"],[517,0,"e\u030f",null],[518,0,"E\u0311","\u0207"],[519,0,"e\u0311",null],[520,0,"I\u030f","\u0209"],[521,0,"i\u030f",null],[522,0,"I\u0311","\u020b"],[523,0,"i\u0311",null],[524,0,"O\u030f","\u020d"],[525,0,"o\u030f",null],[526,0,"O\u0311","\u020f"],[527,0,"o\u0311",null],[528,0,"R\u030f","\u0211"],[529,0,"r\u030f",null],[530,0,"R\u0311","\u0213"],[531,0,"r\u0311",null],[532,0,"U\u030f","\u0215"],[533,0,"u\u030f",null],[534,0,"U\u0311","\u0217"],[535,0,"u\u0311",null],[536,0,"S\u0326","\u0219"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[537,0,"s\u0326",null],[538,0,"T\u0326","\u021b"],[539,0,"t\u0326",null],[540,0,null,"\u021d"],[542,0,"H\u030c","\u021f"],[543,0,"h\u030c",null],[544,0,null,"\u019e"],[546,0,null,"\u0223"],[548,0,null,"\u0225"],[550,0,"A\u0307","\u0227"],[551,0,"a\u0307",null],[552,0,"E\u0327","\u0229"],[553,0,"e\u0327",null],[554,0,"O\u0308\u0304","\u022b"],[555,0,"o\u0308\u0304",null],[556,0,"O\u0303\u0304","\u022d"],[557,0,"o\u0303\u0304",null],[558,0,"O\u0307","\u022f"],[559,0,"o\u0307",null],[560,0,"O\u0307\u0304","\u0231"],[561,0,"o\u0307\u0304",null],[562,0,"Y\u0304","\u0233"],[563,0,"y\u0304",null],[570,0,null,"\u2c65"],[571,0,null,"\u023c"],[573,0,null,"\u019a"],[574,0,null,"\u2c66"],[577,0,null,"\u0242"],[579,0,null,"\u0180"],[580,0,null,"\u0289"],[581,0,null,"\u028c"],[582,0,null,"\u0247"],[584,0,null,"\u0249"],[586,0,null,"\u024b"],[588,0,null,"\u024d"],[590,0,null,"\u024f"],[768,230,null,null],[769,230,null,null],[770,230,null,null],[771,230,null,null],[772,230,null,null],[773,230,null,null],[774,230,null,null],[775,230,null,null],[776,230,null,null],[777,230,null,null],[778,230,null,null],[779,230,null,null],[780,230,null,null],[781,230,null,null],[782,230,null,null],[783,230,null,null],[784,230,null,null],[785,230,null,null],[786,230,null,null],[787,230,null,null],[788,230,null,null],[789,232,null,null],[790,220,null,null],[791,220,null,null],[792,220,null,null],[793,220,null,null],[794,232,null,null],[795,216,null,null],[796,220,null,null],[797,220,null,null],[798,220,null,null],[799,220,null,null],[800,220,null,null],[801,202,null,null],[802,202,null,null],[803,220,null,null],[804,220,null,null],[805,220,null,null],[806,220,null,null],[807,202,null,null],[808,202,null,null],[809,220,null,null],[810,220,null,null],[811,220,null,null],[812,220,null,null],[813,220,null,null],[814,220,null,null],[815,220,null,null],[816,220,null,null],[817,220,null,null],[818,220,null,null],[819,220,null,null],[820,1,null,null],[821,1,null,null],[822,1,null,null],[823,1,null,null],[824,1,null,null],[825,220,null,null],[826,220,null,null],[827,220,null,null],[828,220,null,null],[829,230,null,null],[830,230,null,null],[831,230,null,null],[832,230,"\u0300",null],[833,230,"\u0301",null],[834,230,null,null],[835,230,"\u0313",null],[836,230,"\u0308\u0301",null],[837,240,null,"\u03b9"],[838,230,null,null],[839,220,null,null],[840,220,null,null],[841,220,null,null],[842,230,null,null],[843,230,null,null],[844,230,null,null],[845,220,null,null],[846,220,null,null],[848,230,null,null],[849,230,null,null],[850,230,null,null],[851,220,null,null],[852,220,null,null],[853,220,null,null],[854,220,null,null],[855,230,null,null],[856,232,null,null],[857,220,null,null],[858,220,null,null],[859,230,null,null],[860,233,null,null],[861,234,null,null],[862,234,null,null],[863,233,null,null],[864,234,null,null],[865,234,null,null],[866,233,null,null],[867,230,null,null],[868,230,null,null],[869,230,null,null],[870,230,null,null],[871,230,null,null],[872,230,null,null],[873,230,null,null],[874,230,null,null],[875,230,null,null],[876,230,null,null],[877,230,null,null],[878,230,null,null],[879,230,null,null],[880,0,null,"\u0371"],[882,0,null,"\u0373"],[884,0,"\u02b9",null],[886,0,null,"\u0377"],[894,0,";",null],[895,0,null,"\u03f3"],[901,0,"\u00a8\u0301",null],[902,0,"\u0391\u0301","\u03ac"],[903,0,"\u00b7",null],[904,0,"\u0395\u0301","\u03ad"],[905,0,"\u0397\u0301","\u03ae"],[906,0,"\u0399\u0301","\u03af"],[908,0,"\u039f\u0301","\u03cc"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[910,0,"\u03a5\u0301","\u03cd"],[911,0,"\u03a9\u0301","\u03ce"],[912,0,"\u03b9\u0308\u0301","\u03b9\u0308\u0301"],[913,0,null,"\u03b1"],[914,0,null,"\u03b2"],[915,0,null,"\u03b3"],[916,0,null,"\u03b4"],[917,0,null,"\u03b5"],[918,0,null,"\u03b6"],[919,0,null,"\u03b7"],[920,0,null,"\u03b8"],[921,0,null,"\u03b9"],[922,0,null,"\u03ba"],[923,0,null,"\u03bb"],[924,0,null,"\u03bc"],[925,0,null,"\u03bd"],[926,0,null,"\u03be"],[927,0,null,"\u03bf"],[928,0,null,"\u03c0"],[929,0,null,"\u03c1"],[931,0,null,"\u03c3"],[932,0,null,"\u03c4"],[933,0,null,"\u03c5"],[934,0,null,"\u03c6"],[935,0,null,"\u03c7"],[936,0,null,"\u03c8"],[937,0,null,"\u03c9"],[938,0,"\u0399\u0308","\u03ca"],[939,0,"\u03a5\u0308","\u03cb"],[940,0,"\u03b1\u0301",null],[941,0,"\u03b5\u0301",null],[942,0,"\u03b7\u0301",null],[943,0,"\u03b9\u0301",null],[944,0,"\u03c5\u0308\u0301","\u03c5\u0308\u0301"],[962,0,null,"\u03c3"],[970,0,"\u03b9\u0308",null],[971,0,"\u03c5\u0308",null],[972,0,"\u03bf\u0301",null],[973,0,"\u03c5\u0301",null],[974,0,"\u03c9\u0301",null],[975,0,null,"\u03d7"],[976,0,null,"\u03b2"],[977,0,null,"\u03b8"],[979,0,"\u03d2\u0301",null],[980,0,"\u03d2\u0308",null],[981,0,null,"\u03c6"],[982,0,null,"\u03c0"],[984,0,null,"\u03d9"],[986,0,null,"\u03db"],[988,0,null,"\u03dd"],[990,0,null,"\u03df"],[992,0,null,"\u03e1"],[994,0,null,"\u03e3"],[996,0,null,"\u03e5"],[998,0,null,"\u03e7"],[1000,0,null,"\u03e9"],[1002,0,null,"\u03eb"],[1004,0,null,"\u03ed"],[1006,0,null,"\u03ef"],[1008,0,null,"\u03ba"],[1009,0,null,"\u03c1"],[1012,0,null,"\u03b8"],[1013,0,null,"\u03b5"],[1015,0,null,"\u03f8"],[1017,0,null,"\u03f2"],[1018,0,null,"\u03fb"],[1021,0,null,"\u037b"],[1022,0,null,"\u037c"],[1023,0,null,"\u037d"],[1024,0,"\u0415\u0300","\u0450"],[1025,0,"\u0415\u0308","\u0451"],[1026,0,null,"\u0452"],[1027,0,"\u0413\u0301","\u0453"],[1028,0,null,"\u0454"],[1029,0,null,"\u0455"],[1030,0,null,"\u0456"],[1031,0,"\u0406\u0308","\u0457"],[1032,0,null,"\u0458"],[1033,0,null,"\u0459"],[1034,0,null,"\u045a"],[1035,0,null,"\u045b"],[1036,0,"\u041a\u0301","\u045c"],[1037,0,"\u0418\u0300","\u045d"],[1038,0,"\u0423\u0306","\u045e"],[1039,0,null,"\u045f"],[1040,0,null,"\u0430"],[1041,0,null,"\u0431"],[1042,0,null,"\u0432"],[1043,0,null,"\u0433"],[1044,0,null,"\u0434"],[1045,0,null,"\u0435"],[1046,0,null,"\u0436"],[1047,0,null,"\u0437"],[1048,0,null,"\u0438"],[1049,0,"\u0418\u0306","\u0439"],[1050,0,null,"\u043a"],[1051,0,null,"\u043b"],[1052,0,null,"\u043c"],[1053,0,null,"\u043d"],[1054,0,null,"\u043e"],[1055,0,null,"\u043f"],[1056,0,null,"\u0440"],[1057,0,null,"\u0441"],[1058,0,null,"\u0442"],[1059,0,null,"\u0443"],[1060,0,null,"\u0444"],[1061,0,null,"\u0445"],[1062,0,null,"\u0446"],[1063,0,null,"\u0447"],[1064,0,null,"\u0448"],[1065,0,null,"\u0449"],[1066,0,null,"\u044a"],[1067,0,null,"\u044b"],[1068,0,null,"\u044c"],[1069,0,null,"\u044d"],[1070,0,null,"\u044e"],[1071,0,null,"\u044f"],[1081,0,"\u0438\u0306",null],[1104,0,"\u0435\u0300",null],[1105,0,"\u0435\u0308",null],[1107,0,"\u0433\u0301",null],[1111,0,"\u0456\u0308",null],[1116,0,"\u043a\u0301",null],[1117,0,"\u0438\u0300",null],[1118,0,"\u0443\u0306",null],[1120,0,null,"\u0461"],[1122,0,null,"\u0463"],[1124,0,null,"\u0465"],[1126,0,null,"\u0467"],[1128,0,null,"\u0469"],[1130,0,null,"\u046b"],[1132,0,null,"\u046d"],[1134,0,null,"\u046f"],[1136,0,null,"\u0471"],[1138,0,null,"\u0473"],[1140,0,null,"\u0475"],[1142,0,"\u0474\u030f","\u0477"],[1143,0,"\u0475\u030f",null],[1144,0,null,"\u0479"],[1146,0,null,"\u047b"],[1148,0,null,"\u047d"],[1150,0,null,"\u047f"],[1152,0,null,"\u0481"],[1155,230,null,null],[1156,230,null,null],[1157,230,null,null],[1158,230,null,null],[1159,230,null,null],[1162,0,null,"\u048b"],[1164,0,null,"\u048d"],[1166,0,null,"\u048f"],[1168,0,null,"\u0491"],[1170,0,null,"\u0493"],[1172,0,null,"\u0495"],[1174,0,null,"\u0497"],[1176,0,null,"\u0499"],[1178,0,null,"\u049b"],[1180,0,null,"\u049d"],[1182,0,null,"\u049f"],[1184,0,null,"\u04a1"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[1186,0,null,"\u04a3"],[1188,0,null,"\u04a5"],[1190,0,null,"\u04a7"],[1192,0,null,"\u04a9"],[1194,0,null,"\u04ab"],[1196,0,null,"\u04ad"],[1198,0,null,"\u04af"],[1200,0,null,"\u04b1"],[1202,0,null,"\u04b3"],[1204,0,null,"\u04b5"],[1206,0,null,"\u04b7"],[1208,0,null,"\u04b9"],[1210,0,null,"\u04bb"],[1212,0,null,"\u04bd"],[1214,0,null,"\u04bf"],[1216,0,null,"\u04cf"],[1217,0,"\u0416\u0306","\u04c2"],[1218,0,"\u0436\u0306",null],[1219,0,null,"\u04c4"],[1221,0,null,"\u04c6"],[1223,0,null,"\u04c8"],[1225,0,null,"\u04ca"],[1227,0,null,"\u04cc"],[1229,0,null,"\u04ce"],[1232,0,"\u0410\u0306","\u04d1"],[1233,0,"\u0430\u0306",null],[1234,0,"\u0410\u0308","\u04d3"],[1235,0,"\u0430\u0308",null],[1236,0,null,"\u04d5"],[1238,0,"\u0415\u0306","\u04d7"],[1239,0,"\u0435\u0306",null],[1240,0,null,"\u04d9"],[1242,0,"\u04d8\u0308","\u04db"],[1243,0,"\u04d9\u0308",null],[1244,0,"\u0416\u0308","\u04dd"],[1245,0,"\u0436\u0308",null],[1246,0,"\u0417\u0308","\u04df"],[1247,0,"\u0437\u0308",null],[1248,0,null,"\u04e1"],[1250,0,"\u0418\u0304","\u04e3"],[1251,0,"\u0438\u0304",null],[1252,0,"\u0418\u0308","\u04e5"],[1253,0,"\u0438\u0308",null],[1254,0,"\u041e\u0308","\u04e7"],[1255,0,"\u043e\u0308",null],[1256,0,null,"\u04e9"],[1258,0,"\u04e8\u0308","\u04eb"],[1259,0,"\u04e9\u0308",null],[1260,0,"\u042d\u0308","\u04ed"],[1261,0,"\u044d\u0308",null],[1262,0,"\u0423\u0304","\u04ef"],[1263,0,"\u0443\u0304",null],[1264,0,"\u0423\u0308","\u04f1"],[1265,0,"\u0443\u0308",null],[1266,0,"\u0423\u030b","\u04f3"],[1267,0,"\u0443\u030b",null],[1268,0,"\u0427\u0308","\u04f5"],[1269,0,"\u0447\u0308",null],[1270,0,null,"\u04f7"],[1272,0,"\u042b\u0308","\u04f9"],[1273,0,"\u044b\u0308",null],[1274,0,null,"\u04fb"],[1276,0,null,"\u04fd"],[1278,0,null,"\u04ff"],[1280,0,null,"\u0501"],[1282,0,null,"\u0503"],[1284,0,null,"\u0505"],[1286,0,null,"\u0507"],[1288,0,null,"\u0509"],[1290,0,null,"\u050b"],[1292,0,null,"\u050d"],[1294,0,null,"\u050f"],[1296,0,null,"\u0511"],[1298,0,null,"\u0513"],[1300,0,null,"\u0515"],[1302,0,null,"\u0517"],[1304,0,null,"\u0519"],[1306,0,null,"\u051b"],[1308,0,null,"\u051d"],[1310,0,null,"\u051f"],[1312,0,null,"\u0521"],[1314,0,null,"\u0523"],[1316,0,null,"\u0525"],[1318,0,null,"\u0527"],[1320,0,null,"\u0529"],[1322,0,null,"\u052b"],[1324,0,null,"\u052d"],[1326,0,null,"\u052f"],[1329,0,null,"\u0561"],[1330,0,null,"\u0562"],[1331,0,null,"\u0563"],[1332,0,null,"\u0564"],[1333,0,null,"\u0565"],[1334,0,null,"\u0566"],[1335,0,null,"\u0567"],[1336,0,null,"\u0568"],[1337,0,null,"\u0569"],[1338,0,null,"\u056a"],[1339,0,null,"\u056b"],[1340,0,null,"\u056c"],[1341,0,null,"\u056d"],[1342,0,null,"\u056e"],[1343,0,null,"\u056f"],[1344,0,null,"\u0570"],[1345,0,null,"\u0571"],[1346,0,null,"\u0572"],[1347,0,null,"\u0573"],[1348,0,null,"\u0574"],[1349,0,null,"\u0575"],[1350,0,null,"\u0576"],[1351,0,null,"\u0577"],[1352,0,null,"\u0578"],[1353,0,null,"\u0579"],[1354,0,null,"\u057a"],[1355,0,null,"\u057b"],[1356,0,null,"\u057c"],[1357,0,null,"\u057d"],[1358,0,null,"\u057e"],[1359,0,null,"\u057f"],[1360,0,null,"\u0580"],[1361,0,null,"\u0581"],[1362,0,null,"\u0582"],[1363,0,null,"\u0583"],[1364,0,null,"\u0584"],[1365,0,null,"\u0585"],[1366,0,null,"\u0586"],[1415,0,null,"\u0565\u0582"],[1425,220,null,null],[1426,230,null,null],[1427,230,null,null],[1428,230,null,null],[1429,230,null,null],[1430,220,null,null],[1431,230,null,null],[1432,230,null,null],[1433,230,null,null],[1434,222,null,null],[1435,220,null,null],[1436,230,null,null],[1437,230,null,null],[1438,230,null,null],[1439,230,null,null],[1440,230,null,null],[1441,230,null,null],[1442,220,null,null],[1443,220,null,null],[1444,220,null,null],[1445,220,null,null],[1446,220,null,null],[1447,220,null,null],[1448,230,null,null],[1449,230,null,null],[1450,220,null,null],[1451,230,null,null],[1452,230,null,null],[1453,222,null,null],[1454,228,null,null],[1455,230,null,null],[1456,10,null,null],[1457,11,null,null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[1458,12,null,null],[1459,13,null,null],[1460,14,null,null],[1461,15,null,null],[1462,16,null,null],[1463,17,null,null],[1464,18,null,null],[1465,19,null,null],[1466,19,null,null],[1467,20,null,null],[1468,21,null,null],[1469,22,null,null],[1471,23,null,null],[1473,24,null,null],[1474,25,null,null],[1476,230,null,null],[1477,220,null,null],[1479,18,null,null],[1552,230,null,null],[1553,230,null,null],[1554,230,null,null],[1555,230,null,null],[1556,230,null,null],[1557,230,null,null],[1558,230,null,null],[1559,230,null,null],[1560,30,null,null],[1561,31,null,null],[1562,32,null,null],[1570,0,"\u0627\u0653",null],[1571,0,"\u0627\u0654",null],[1572,0,"\u0648\u0654",null],[1573,0,"\u0627\u0655",null],[1574,0,"\u064a\u0654",null],[1611,27,null,null],[1612,28,null,null],[1613,29,null,null],[1614,30,null,null],[1615,31,null,null],[1616,32,null,null],[1617,33,null,null],[1618,34,null,null],[1619,230,null,null],[1620,230,null,null],[1621,220,null,null],[1622,220,null,null],[1623,230,null,null],[1624,230,null,null],[1625,230,null,null],[1626,230,null,null],[1627,230,null,null],[1628,220,null,null],[1629,230,null,null],[1630,230,null,null],[1631,220,null,null],[1648,35,null,null],[1728,0,"\u06d5\u0654",null],[1730,0,"\u06c1\u0654",null],[1747,0,"\u06d2\u0654",null],[1750,230,null,null],[1751,230,null,null],[1752,230,null,null],[1753,230,null,null],[1754,230,null,null],[1755,230,null,null],[1756,230,null,null],[1759,230,null,null],[1760,230,null,null],[1761,230,null,null],[1762,230,null,null],[1763,220,null,null],[1764,230,null,null],[1767,230,null,null],[1768,230,null,null],[1770,220,null,null],[1771,230,null,null],[1772,230,null,null],[1773,220,null,null],[1809,36,null,null],[1840,230,null,null],[1841,220,null,null],[1842,230,null,null],[1843,230,null,null],[1844,220,null,null],[1845,230,null,null],[1846,230,null,null],[1847,220,null,null],[1848,220,null,null],[1849,220,null,null],[1850,230,null,null],[1851,220,null,null],[1852,220,null,null],[1853,230,null,null],[1854,220,null,null],[1855,230,null,null],[1856,230,null,null],[1857,230,null,null],[1858,220,null,null],[1859,230,null,null],[1860,220,null,null],[1861,230,null,null],[1862,220,null,null],[1863,230,null,null],[1864,220,null,null],[1865,230,null,null],[1866,230,null,null],[2027,230,null,null],[2028,230,null,null],[2029,230,null,null],[2030,230,null,null],[2031,230,null,null],[2032,230,null,null],[2033,230,null,null],[2034,220,null,null],[2035,230,null,null],[2045,220,null,null],[2070,230,null,null],[2071,230,null,null],[2072,230,null,null],[2073,230,null,null],[2075,230,null,null],[2076,230,null,null],[2077,230,null,null],[2078,230,null,null],[2079,230,null,null],[2080,230,null,null],[2081,230,null,null],[2082,230,null,null],[2083,230,null,null],[2085,230,null,null],[2086,230,null,null],[2087,230,null,null],[2089,230,null,null],[2090,230,null,null],[2091,230,null,null],[2092,230,null,null],[2093,230,null,null],[2137,220,null,null],[2138,220,null,null],[2139,220,null,null],[2200,230,null,null],[2201,220,null,null],[2202,220,null,null],[2203,220,null,null],[2204,230,null,null],[2205,230,null,null],[2206,230,null,null],[2207,230,null,null],[2250,230,null,null],[2251,230,null,null],[2252,230,null,null],[2253,230,null,null],[2254,230,null,null],[2255,220,null,null],[2256,220,null,null],[2257,220,null,null],[2258,220,null,null],[2259,220,null,null],[2260,230,null,null],[2261,230,null,null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[2262,230,null,null],[2263,230,null,null],[2264,230,null,null],[2265,230,null,null],[2266,230,null,null],[2267,230,null,null],[2268,230,null,null],[2269,230,null,null],[2270,230,null,null],[2271,230,null,null],[2272,230,null,null],[2273,230,null,null],[2275,220,null,null],[2276,230,null,null],[2277,230,null,null],[2278,220,null,null],[2279,230,null,null],[2280,230,null,null],[2281,220,null,null],[2282,230,null,null],[2283,230,null,null],[2284,230,null,null],[2285,220,null,null],[2286,220,null,null],[2287,220,null,null],[2288,27,null,null],[2289,28,null,null],[2290,29,null,null],[2291,230,null,null],[2292,230,null,null],[2293,230,null,null],[2294,220,null,null],[2295,230,null,null],[2296,230,null,null],[2297,220,null,null],[2298,220,null,null],[2299,230,null,null],[2300,230,null,null],[2301,230,null,null],[2302,230,null,null],[2303,230,null,null],[2345,0,"\u0928\u093c",null],[2353,0,"\u0930\u093c",null],[2356,0,"\u0933\u093c",null],[2364,7,null,null],[2381,9,null,null],[2385,230,null,null],[2386,220,null,null],[2387,230,null,null],[2388,230,null,null],[2392,0,"\u0915\u093c",null],[2393,0,"\u0916\u093c",null],[2394,0,"\u0917\u093c",null],[2395,0,"\u091c\u093c",null],[2396,0,"\u0921\u093c",null],[2397,0,"\u0922\u093c",null],[2398,0,"\u092b\u093c",null],[2399,0,"\u092f\u093c",null],[2492,7,null,null],[2507,0,"\u09c7\u09be",null],[2508,0,"\u09c7\u09d7",null],[2509,9,null,null],[2524,0,"\u09a1\u09bc",null],[2525,0,"\u09a2\u09bc",null],[2527,0,"\u09af\u09bc",null],[2558,230,null,null],[2611,0,"\u0a32\u0a3c",null],[2614,0,"\u0a38\u0a3c",null],[2620,7,null,null],[2637,9,null,null],[2649,0,"\u0a16\u0a3c",null],[2650,0,"\u0a17\u0a3c",null],[2651,0,"\u0a1c\u0a3c",null],[2654,0,"\u0a2b\u0a3c",null],[2748,7,null,null],[2765,9,null,null],[2876,7,null,null],[2888,0,"\u0b47\u0b56",null],[2891,0,"\u0b47\u0b3e",null],[2892,0,"\u0b47\u0b57",null],[2893,9,null,null],[2908,0,"\u0b21\u0b3c",null],[2909,0,"\u0b22\u0b3c",null],[2964,0,"\u0b92\u0bd7",null],[3018,0,"\u0bc6\u0bbe",null],[3019,0,"\u0bc7\u0bbe",null],[3020,0,"\u0bc6\u0bd7",null],[3021,9,null,null],[3132,7,null,null],[3144,0,"\u0c46\u0c56",null],[3149,9,null,null],[3157,84,null,null],[3158,91,null,null],[3260,7,null,null],[3264,0,"\u0cbf\u0cd5",null],[3271,0,"\u0cc6\u0cd5",null],[3272,0,"\u0cc6\u0cd6",null],[3274,0,"\u0cc6\u0cc2",null],[3275,0,"\u0cc6\u0cc2\u0cd5",null],[3277,9,null,null],[3387,9,null,null],[3388,9,null,null],[3402,0,"\u0d46\u0d3e",null],[3403,0,"\u0d47\u0d3e",null],[3404,0,"\u0d46\u0d57",null],[3405,9,null,null],[3530,9,null,null],[3546,0,"\u0dd9\u0dca",null],[3548,0,"\u0dd9\u0dcf",null],[3549,0,"\u0dd9\u0dcf\u0dca",null],[3550,0,"\u0dd9\u0ddf",null],[3640,103,null,null],[3641,103,null,null],[3642,9,null,null],[3656,107,null,null],[3657,107,null,null],[3658,107,null,null],[3659,107,null,null],[3768,118,null,null],[3769,118,null,null],[3770,9,null,null],[3784,122,null,null],[3785,122,null,null],[3786,122,null,null],[3787,122,null,null],[3864,220,null,null],[3865,220,null,null],[3893,220,null,null],[3895,220,null,null],[3897,216,null,null],[3907,0,"\u0f42\u0fb7",null],[3917,0,"\u0f4c\u0fb7",null],[3922,0,"\u0f51\u0fb7",null],[3927,0,"\u0f56\u0fb7",null],[3932,0,"\u0f5b\u0fb7",null],[3945,0,"\u0f40\u0fb5",null],[3953,129,null,null],[3954,130,null,null],[3955,0,"\u0f71\u0f72",null],[3956,132,null,null],[3957,0,"\u0f71\u0f74",null],[3958,0,"\u0fb2\u0f80",null],[3960,0,"\u0fb3\u0f80",null],[3962,130,null,null],[3963,130,null,null],[3964,130,null,null],[3965,130,null,null],[3968,130,null,null],[3969,0,"\u0f71\u0f80",null],[3970,230,null,null],[3971,230,null,null],[3972,9,null,null],[3974,230,null,null],[3975,230,null,null],[3987,0,"\u0f92\u0fb7",null],[3997,0,"\u0f9c\u0fb7",null],[4002,0,"\u0fa1\u0fb7",null],[4007,0,"\u0fa6\u0fb7",null],[4012,0,"\u0fab\u0fb7",null],[4025,0,"\u0f90\u0fb5",null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[4038,220,null,null],[4134,0,"\u1025\u102e",null],[4151,7,null,null],[4153,9,null,null],[4154,9,null,null],[4237,220,null,null],[4256,0,null,"\u2d00"],[4257,0,null,"\u2d01"],[4258,0,null,"\u2d02"],[4259,0,null,"\u2d03"],[4260,0,null,"\u2d04"],[4261,0,null,"\u2d05"],[4262,0,null,"\u2d06"],[4263,0,null,"\u2d07"],[4264,0,null,"\u2d08"],[4265,0,null,"\u2d09"],[4266,0,null,"\u2d0a"],[4267,0,null,"\u2d0b"],[4268,0,null,"\u2d0c"],[4269,0,null,"\u2d0d"],[4270,0,null,"\u2d0e"],[4271,0,null,"\u2d0f"],[4272,0,null,"\u2d10"],[4273,0,null,"\u2d11"],[4274,0,null,"\u2d12"],[4275,0,null,"\u2d13"],[4276,0,null,"\u2d14"],[4277,0,null,"\u2d15"],[4278,0,null,"\u2d16"],[4279,0,null,"\u2d17"],[4280,0,null,"\u2d18"],[4281,0,null,"\u2d19"],[4282,0,null,"\u2d1a"],[4283,0,null,"\u2d1b"],[4284,0,null,"\u2d1c"],[4285,0,null,"\u2d1d"],[4286,0,null,"\u2d1e"],[4287,0,null,"\u2d1f"],[4288,0,null,"\u2d20"],[4289,0,null,"\u2d21"],[4290,0,null,"\u2d22"],[4291,0,null,"\u2d23"],[4292,0,null,"\u2d24"],[4293,0,null,"\u2d25"],[4295,0,null,"\u2d27"],[4301,0,null,"\u2d2d"],[4957,230,null,null],[4958,230,null,null],[4959,230,null,null],[5112,0,null,"\u13f0"],[5113,0,null,"\u13f1"],[5114,0,null,"\u13f2"],[5115,0,null,"\u13f3"],[5116,0,null,"\u13f4"],[5117,0,null,"\u13f5"],[5908,9,null,null],[5909,9,null,null],[5940,9,null,null],[6098,9,null,null],[6109,230,null,null],[6313,228,null,null],[6457,222,null,null],[6458,230,null,null],[6459,220,null,null],[6679,230,null,null],[6680,220,null,null],[6752,9,null,null],[6773,230,null,null],[6774,230,null,null],[6775,230,null,null],[6776,230,null,null],[6777,230,null,null],[6778,230,null,null],[6779,230,null,null],[6780,230,null,null],[6783,220,null,null],[6832,230,null,null],[6833,230,null,null],[6834,230,null,null],[6835,230,null,null],[6836,230,null,null],[6837,220,null,null],[6838,220,null,null],[6839,220,null,null],[6840,220,null,null],[6841,220,null,null],[6842,220,null,null],[6843,230,null,null],[6844,230,null,null],[6845,220,null,null],[6847,220,null,null],[6848,220,null,null],[6849,230,null,null],[6850,230,null,null],[6851,220,null,null],[6852,220,null,null],[6853,230,null,null],[6854,230,null,null],[6855,230,null,null],[6856,230,null,null],[6857,230,null,null],[6858,220,null,null],[6859,230,null,null],[6860,230,null,null],[6861,230,null,null],[6862,230,null,null],[6918,0,"\u1b05\u1b35",null],[6920,0,"\u1b07\u1b35",null],[6922,0,"\u1b09\u1b35",null],[6924,0,"\u1b0b\u1b35",null],[6926,0,"\u1b0d\u1b35",null],[6930,0,"\u1b11\u1b35",null],[6964,7,null,null],[6971,0,"\u1b3a\u1b35",null],[6973,0,"\u1b3c\u1b35",null],[6976,0,"\u1b3e\u1b35",null],[6977,0,"\u1b3f\u1b35",null],[6979,0,"\u1b42\u1b35",null],[6980,9,null,null],[7019,230,null,null],[7020,220,null,null],[7021,230,null,null],[7022,230,null,null],[7023,230,null,null],[7024,230,null,null],[7025,230,null,null],[7026,230,null,null],[7027,230,null,null],[7082,9,null,null],[7083,9,null,null],[7142,7,null,null],[7154,9,null,null],[7155,9,null,null],[7223,7,null,null],[7296,0,null,"\u0432"],[7297,0,null,"\u0434"],[7298,0,null,"\u043e"],[7299,0,null,"\u0441"],[7300,0,null,"\u0442"],[7301,0,null,"\u0442"],[7302,0,null,"\u044a"],[7303,0,null,"\u0463"],[7304,0,null,"\ua64b"],[7312,0,null,"\u10d0"],[7313,0,null,"\u10d1"],[7314,0,null,"\u10d2"],[7315,0,null,"\u10d3"],[7316,0,null,"\u10d4"],[7317,0,null,"\u10d5"],[7318,0,null,"\u10d6"],[7319,0,null,"\u10d7"],[7320,0,null,"\u10d8"],[7321,0,null,"\u10d9"],[7322,0,null,"\u10da"],[7323,0,null,"\u10db"],[7324,0,null,"\u10dc"],[7325,0,null,"\u10dd"],[7326,0,null,"\u10de"],[7327,0,null,"\u10df"],[7328,0,null,"\u10e0"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[7329,0,null,"\u10e1"],[7330,0,null,"\u10e2"],[7331,0,null,"\u10e3"],[7332,0,null,"\u10e4"],[7333,0,null,"\u10e5"],[7334,0,null,"\u10e6"],[7335,0,null,"\u10e7"],[7336,0,null,"\u10e8"],[7337,0,null,"\u10e9"],[7338,0,null,"\u10ea"],[7339,0,null,"\u10eb"],[7340,0,null,"\u10ec"],[7341,0,null,"\u10ed"],[7342,0,null,"\u10ee"],[7343,0,null,"\u10ef"],[7344,0,null,"\u10f0"],[7345,0,null,"\u10f1"],[7346,0,null,"\u10f2"],[7347,0,null,"\u10f3"],[7348,0,null,"\u10f4"],[7349,0,null,"\u10f5"],[7350,0,null,"\u10f6"],[7351,0,null,"\u10f7"],[7352,0,null,"\u10f8"],[7353,0,null,"\u10f9"],[7354,0,null,"\u10fa"],[7357,0,null,"\u10fd"],[7358,0,null,"\u10fe"],[7359,0,null,"\u10ff"],[7376,230,null,null],[7377,230,null,null],[7378,230,null,null],[7380,1,null,null],[7381,220,null,null],[7382,220,null,null],[7383,220,null,null],[7384,220,null,null],[7385,220,null,null],[7386,230,null,null],[7387,230,null,null],[7388,220,null,null],[7389,220,null,null],[7390,220,null,null],[7391,220,null,null],[7392,230,null,null],[7394,1,null,null],[7395,1,null,null],[7396,1,null,null],[7397,1,null,null],[7398,1,null,null],[7399,1,null,null],[7400,1,null,null],[7405,220,null,null],[7412,230,null,null],[7416,230,null,null],[7417,230,null,null],[7616,230,null,null],[7617,230,null,null],[7618,220,null,null],[7619,230,null,null],[7620,230,null,null],[7621,230,null,null],[7622,230,null,null],[7623,230,null,null],[7624,230,null,null],[7625,230,null,null],[7626,220,null,null],[7627,230,null,null],[7628,230,null,null],[7629,234,null,null],[7630,214,null,null],[7631,220,null,null],[7632,202,null,null],[7633,230,null,null],[7634,230,null,null],[7635,230,null,null],[7636,230,null,null],[7637,230,null,null],[7638,230,null,null],[7639,230,null,null],[7640,230,null,null],[7641,230,null,null],[7642,230,null,null],[7643,230,null,null],[7644,230,null,null],[7645,230,null,null],[7646,230,null,null],[7647,230,null,null],[7648,230,null,null],[7649,230,null,null],[7650,230,null,null],[7651,230,null,null],[7652,230,null,null],[7653,230,null,null],[7654,230,null,null],[7655,230,null,null],[7656,230,null,null],[7657,230,null,null],[7658,230,null,null],[7659,230,null,null],[7660,230,null,null],[7661,230,null,null],[7662,230,null,null],[7663,230,null,null],[7664,230,null,null],[7665,230,null,null],[7666,230,null,null],[7667,230,null,null],[7668,230,null,null],[7669,230,null,null],[7670,232,null,null],[7671,228,null,null],[7672,228,null,null],[7673,220,null,null],[7674,218,null,null],[7675,230,null,null],[7676,233,null,null],[7677,220,null,null],[7678,230,null,null],[7679,220,null,null],[7680,0,"A\u0325","\u1e01"],[7681,0,"a\u0325",null],[7682,0,"B\u0307","\u1e03"],[7683,0,"b\u0307",null],[7684,0,"B\u0323","\u1e05"],[7685,0,"b\u0323",null],[7686,0,"B\u0331","\u1e07"],[7687,0,"b\u0331",null],[7688,0,"C\u0327\u0301","\u1e09"],[7689,0,"c\u0327\u0301",null],[7690,0,"D\u0307","\u1e0b"],[7691,0,"d\u0307",null],[7692,0,"D\u0323","\u1e0d"],[7693,0,"d\u0323",null],[7694,0,"D\u0331","\u1e0f"],[7695,0,"d\u0331",null],[7696,0,"D\u0327","\u1e11"],[7697,0,"d\u0327",null],[7698,0,"D\u032d","\u1e13"],[7699,0,"d\u032d",null],[7700,0,"E\u0304\u0300","\u1e15"],[7701,0,"e\u0304\u0300",null],[7702,0,"E\u0304\u0301","\u1e17"],[7703,0,"e\u0304\u0301",null],[7704,0,"E\u032d","\u1e19"],[7705,0,"e\u032d",null],[7706,0,"E\u0330","\u1e1b"],[7707,0,"e\u0330",null],[7708,0,"E\u0327\u0306","\u1e1d"],[7709,0,"e\u0327\u0306",null],[7710,0,"F\u0307","\u1e1f"],[7711,0,"f\u0307",null],[7712,0,"G\u0304","\u1e21"],[7713,0,"g\u0304",null],[7714,0,"H\u0307","\u1e23"],[7715,0,"h\u0307",null],[7716,0,"H\u0323","\u1e25"],[7717,0,"h\u0323",null],[7718,0,"H\u0308","\u1e27"],[7719,0,"h\u0308",null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[7720,0,"H\u0327","\u1e29"],[7721,0,"h\u0327",null],[7722,0,"H\u032e","\u1e2b"],[7723,0,"h\u032e",null],[7724,0,"I\u0330","\u1e2d"],[7725,0,"i\u0330",null],[7726,0,"I\u0308\u0301","\u1e2f"],[7727,0,"i\u0308\u0301",null],[7728,0,"K\u0301","\u1e31"],[7729,0,"k\u0301",null],[7730,0,"K\u0323","\u1e33"],[7731,0,"k\u0323",null],[7732,0,"K\u0331","\u1e35"],[7733,0,"k\u0331",null],[7734,0,"L\u0323","\u1e37"],[7735,0,"l\u0323",null],[7736,0,"L\u0323\u0304","\u1e39"],[7737,0,"l\u0323\u0304",null],[7738,0,"L\u0331","\u1e3b"],[7739,0,"l\u0331",null],[7740,0,"L\u032d","\u1e3d"],[7741,0,"l\u032d",null],[7742,0,"M\u0301","\u1e3f"],[7743,0,"m\u0301",null],[7744,0,"M\u0307","\u1e41"],[7745,0,"m\u0307",null],[7746,0,"M\u0323","\u1e43"],[7747,0,"m\u0323",null],[7748,0,"N\u0307","\u1e45"],[7749,0,"n\u0307",null],[7750,0,"N\u0323","\u1e47"],[7751,0,"n\u0323",null],[7752,0,"N\u0331","\u1e49"],[7753,0,"n\u0331",null],[7754,0,"N\u032d","\u1e4b"],[7755,0,"n\u032d",null],[7756,0,"O\u0303\u0301","\u1e4d"],[7757,0,"o\u0303\u0301",null],[7758,0,"O\u0303\u0308","\u1e4f"],[7759,0,"o\u0303\u0308",null],[7760,0,"O\u0304\u0300","\u1e51"],[7761,0,"o\u0304\u0300",null],[7762,0,"O\u0304\u0301","\u1e53"],[7763,0,"o\u0304\u0301",null],[7764,0,"P\u0301","\u1e55"],[7765,0,"p\u0301",null],[7766,0,"P\u0307","\u1e57"],[7767,0,"p\u0307",null],[7768,0,"R\u0307","\u1e59"],[7769,0,"r\u0307",null],[7770,0,"R\u0323","\u1e5b"],[7771,0,"r\u0323",null],[7772,0,"R\u0323\u0304","\u1e5d"],[7773,0,"r\u0323\u0304",null],[7774,0,"R\u0331","\u1e5f"],[7775,0,"r\u0331",null],[7776,0,"S\u0307","\u1e61"],[7777,0,"s\u0307",null],[7778,0,"S\u0323","\u1e63"],[7779,0,"s\u0323",null],[7780,0,"S\u0301\u0307","\u1e65"],[7781,0,"s\u0301\u0307",null],[7782,0,"S\u030c\u0307","\u1e67"],[7783,0,"s\u030c\u0307",null],[7784,0,"S\u0323\u0307","\u1e69"],[7785,0,"s\u0323\u0307",null],[7786,0,"T\u0307","\u1e6b"],[7787,0,"t\u0307",null],[7788,0,"T\u0323","\u1e6d"],[7789,0,"t\u0323",null],[7790,0,"T\u0331","\u1e6f"],[7791,0,"t\u0331",null],[7792,0,"T\u032d","\u1e71"],[7793,0,"t\u032d",null],[7794,0,"U\u0324","\u1e73"],[7795,0,"u\u0324",null],[7796,0,"U\u0330","\u1e75"],[7797,0,"u\u0330",null],[7798,0,"U\u032d","\u1e77"],[7799,0,"u\u032d",null],[7800,0,"U\u0303\u0301","\u1e79"],[7801,0,"u\u0303\u0301",null],[7802,0,"U\u0304\u0308","\u1e7b"],[7803,0,"u\u0304\u0308",null],[7804,0,"V\u0303","\u1e7d"],[7805,0,"v\u0303",null],[7806,0,"V\u0323","\u1e7f"],[7807,0,"v\u0323",null],[7808,0,"W\u0300","\u1e81"],[7809,0,"w\u0300",null],[7810,0,"W\u0301","\u1e83"],[7811,0,"w\u0301",null],[7812,0,"W\u0308","\u1e85"],[7813,0,"w\u0308",null],[7814,0,"W\u0307","\u1e87"],[7815,0,"w\u0307",null],[7816,0,"W\u0323","\u1e89"],[7817,0,"w\u0323",null],[7818,0,"X\u0307","\u1e8b"],[7819,0,"x\u0307",null],[7820,0,"X\u0308","\u1e8d"],[7821,0,"x\u0308",null],[7822,0,"Y\u0307","\u1e8f"],[7823,0,"y\u0307",null],[7824,0,"Z\u0302","\u1e91"],[7825,0,"z\u0302",null],[7826,0,"Z\u0323","\u1e93"],[7827,0,"z\u0323",null],[7828,0,"Z\u0331","\u1e95"],[7829,0,"z\u0331",null],[7830,0,"h\u0331","h\u0331"],[7831,0,"t\u0308","t\u0308"],[7832,0,"w\u030a","w\u030a"],[7833,0,"y\u030a","y\u030a"],[7834,0,null,"a\u02be"],[7835,0,"\u017f\u0307","\u1e61"],[7838,0,null,"ss"],[7840,0,"A\u0323","\u1ea1"],[7841,0,"a\u0323",null],[7842,0,"A\u0309","\u1ea3"],[7843,0,"a\u0309",null],[7844,0,"A\u0302\u0301","\u1ea5"],[7845,0,"a\u0302\u0301",null],[7846,0,"A\u0302\u0300","\u1ea7"],[7847,0,"a\u0302\u0300",null],[7848,0,"A\u0302\u0309","\u1ea9"],[7849,0,"a\u0302\u0309",null],[7850,0,"A\u0302\u0303","\u1eab"],[7851,0,"a\u0302\u0303",null],[7852,0,"A\u0323\u0302","\u1ead"],[7853,0,"a\u0323\u0302",null],[7854,0,"A\u0306\u0301","\u1eaf"],[7855,0,"a\u0306\u0301",null],[7856,0,"A\u0306\u0300","\u1eb1"],[7857,0,"a\u0306\u0300",null],[7858,0,"A\u0306\u0309","\u1eb3"],[7859,0,"a\u0306\u0309",null],[7860,0,"A\u0306\u0303","\u1eb5"],[7861,0,"a\u0306\u0303",null],[7862,0,"A\u0323\u0306","\u1eb7"],[7863,0,"a\u0323\u0306",null],[7864,0,"E\u0323","\u1eb9"],[7865,0,"e\u0323",null],[7866,0,"E\u0309","\u1ebb"],[7867,0,"e\u0309",null],[7868,0,"E\u0303","\u1ebd"],[7869,0,"e\u0303",null],[7870,0,"E\u0302\u0301","\u1ebf"],[7871,0,"e\u0302\u0301",null],[7872,0,"E\u0302\u0300","\u1ec1"],[7873,0,"e\u0302\u0300",null],[7874,0,"E\u0302\u0309","\u1ec3"],[7875,0,"e\u0302\u0309",null],[7876,0,"E\u0302\u0303","\u1ec5"],[7877,0,"e\u0302\u0303",null],[7878,0,"E\u0323\u0302","\u1ec7"],[7879,0,"e\u0323\u0302",null],[7880,0,"I\u0309","\u1ec9"],[7881,0,"i\u0309",null],[7882,0,"I\u0323","\u1ecb"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[7883,0,"i\u0323",null],[7884,0,"O\u0323","\u1ecd"],[7885,0,"o\u0323",null],[7886,0,"O\u0309","\u1ecf"],[7887,0,"o\u0309",null],[7888,0,"O\u0302\u0301","\u1ed1"],[7889,0,"o\u0302\u0301",null],[7890,0,"O\u0302\u0300","\u1ed3"],[7891,0,"o\u0302\u0300",null],[7892,0,"O\u0302\u0309","\u1ed5"],[7893,0,"o\u0302\u0309",null],[7894,0,"O\u0302\u0303","\u1ed7"],[7895,0,"o\u0302\u0303",null],[7896,0,"O\u0323\u0302","\u1ed9"],[7897,0,"o\u0323\u0302",null],[7898,0,"O\u031b\u0301","\u1edb"],[7899,0,"o\u031b\u0301",null],[7900,0,"O\u031b\u0300","\u1edd"],[7901,0,"o\u031b\u0300",null],[7902,0,"O\u031b\u0309","\u1edf"],[7903,0,"o\u031b\u0309",null],[7904,0,"O\u031b\u0303","\u1ee1"],[7905,0,"o\u031b\u0303",null],[7906,0,"O\u031b\u0323","\u1ee3"],[7907,0,"o\u031b\u0323",null],[7908,0,"U\u0323","\u1ee5"],[7909,0,"u\u0323",null],[7910,0,"U\u0309","\u1ee7"],[7911,0,"u\u0309",null],[7912,0,"U\u031b\u0301","\u1ee9"],[7913,0,"u\u031b\u0301",null],[7914,0,"U\u031b\u0300","\u1eeb"],[7915,0,"u\u031b\u0300",null],[7916,0,"U\u031b\u0309","\u1eed"],[7917,0,"u\u031b\u0309",null],[7918,0,"U\u031b\u0303","\u1eef"],[7919,0,"u\u031b\u0303",null],[7920,0,"U\u031b\u0323","\u1ef1"],[7921,0,"u\u031b\u0323",null],[7922,0,"Y\u0300","\u1ef3"],[7923,0,"y\u0300",null],[7924,0,"Y\u0323","\u1ef5"],[7925,0,"y\u0323",null],[7926,0,"Y\u0309","\u1ef7"],[7927,0,"y\u0309",null],[7928,0,"Y\u0303","\u1ef9"],[7929,0,"y\u0303",null],[7930,0,null,"\u1efb"],[7932,0,null,"\u1efd"],[7934,0,null,"\u1eff"],[7936,0,"\u03b1\u0313",null],[7937,0,"\u03b1\u0314",null],[7938,0,"\u03b1\u0313\u0300",null],[7939,0,"\u03b1\u0314\u0300",null],[7940,0,"\u03b1\u0313\u0301",null],[7941,0,"\u03b1\u0314\u0301",null],[7942,0,"\u03b1\u0313\u0342",null],[7943,0,"\u03b1\u0314\u0342",null],[7944,0,"\u0391\u0313","\u1f00"],[7945,0,"\u0391\u0314","\u1f01"],[7946,0,"\u0391\u0313\u0300","\u1f02"],[7947,0,"\u0391\u0314\u0300","\u1f03"],[7948,0,"\u0391\u0313\u0301","\u1f04"],[7949,0,"\u0391\u0314\u0301","\u1f05"],[7950,0,"\u0391\u0313\u0342","\u1f06"],[7951,0,"\u0391\u0314\u0342","\u1f07"],[7952,0,"\u03b5\u0313",null],[7953,0,"\u03b5\u0314",null],[7954,0,"\u03b5\u0313\u0300",null],[7955,0,"\u03b5\u0314\u0300",null],[7956,0,"\u03b5\u0313\u0301",null],[7957,0,"\u03b5\u0314\u0301",null],[7960,0,"\u0395\u0313","\u1f10"],[7961,0,"\u0395\u0314","\u1f11"],[7962,0,"\u0395\u0313\u0300","\u1f12"],[7963,0,"\u0395\u0314\u0300","\u1f13"],[7964,0,"\u0395\u0313\u0301","\u1f14"],[7965,0,"\u0395\u0314\u0301","\u1f15"],[7968,0,"\u03b7\u0313",null],[7969,0,"\u03b7\u0314",null],[7970,0,"\u03b7\u0313\u0300",null],[7971,0,"\u03b7\u0314\u0300",null],[7972,0,"\u03b7\u0313\u0301",null],[7973,0,"\u03b7\u0314\u0301",null],[7974,0,"\u03b7\u0313\u0342",null],[7975,0,"\u03b7\u0314\u0342",null],[7976,0,"\u0397\u0313","\u1f20"],[7977,0,"\u0397\u0314","\u1f21"],[7978,0,"\u0397\u0313\u0300","\u1f22"],[7979,0,"\u0397\u0314\u0300","\u1f23"],[7980,0,"\u0397\u0313\u0301","\u1f24"],[7981,0,"\u0397\u0314\u0301","\u1f25"],[7982,0,"\u0397\u0313\u0342","\u1f26"],[7983,0,"\u0397\u0314\u0342","\u1f27"],[7984,0,"\u03b9\u0313",null],[7985,0,"\u03b9\u0314",null],[7986,0,"\u03b9\u0313\u0300",null],[7987,0,"\u03b9\u0314\u0300",null],[7988,0,"\u03b9\u0313\u0301",null],[7989,0,"\u03b9\u0314\u0301",null],[7990,0,"\u03b9\u0313\u0342",null],[7991,0,"\u03b9\u0314\u0342",null],[7992,0,"\u0399\u0313","\u1f30"],[7993,0,"\u0399\u0314","\u1f31"],[7994,0,"\u0399\u0313\u0300","\u1f32"],[7995,0,"\u0399\u0314\u0300","\u1f33"],[7996,0,"\u0399\u0313\u0301","\u1f34"],[7997,0,"\u0399\u0314\u0301","\u1f35"],[7998,0,"\u0399\u0313\u0342","\u1f36"],[7999,0,"\u0399\u0314\u0342","\u1f37"],[8000,0,"\u03bf\u0313",null],[8001,0,"\u03bf\u0314",null],[8002,0,"\u03bf\u0313\u0300",null],[8003,0,"\u03bf\u0314\u0300",null],[8004,0,"\u03bf\u0313\u0301",null],[8005,0,"\u03bf\u0314\u0301",null],[8008,0,"\u039f\u0313","\u1f40"],[8009,0,"\u039f\u0314","\u1f41"],[8010,0,"\u039f\u0313\u0300","\u1f42"],[8011,0,"\u039f\u0314\u0300","\u1f43"],[8012,0,"\u039f\u0313\u0301","\u1f44"],[8013,0,"\u039f\u0314\u0301","\u1f45"],[8016,0,"\u03c5\u0313","\u03c5\u0313"],[8017,0,"\u03c5\u0314",null],[8018,0,"\u03c5\u0313\u0300","\u03c5\u0313\u0300"],[8019,0,"\u03c5\u0314\u0300",null],[8020,0,"\u03c5\u0313\u0301","\u03c5\u0313\u0301"],[8021,0,"\u03c5\u0314\u0301",null],[8022,0,"\u03c5\u0313\u0342","\u03c5\u0313\u0342"],[8023,0,"\u03c5\u0314\u0342",null],[8025,0,"\u03a5\u0314","\u1f51"],[8027,0,"\u03a5\u0314\u0300","\u1f53"],[8029,0,"\u03a5\u0314\u0301","\u1f55"],[8031,0,"\u03a5\u0314\u0342","\u1f57"],[8032,0,"\u03c9\u0313",null],[8033,0,"\u03c9\u0314",null],[8034,0,"\u03c9\u0313\u0300",null],[8035,0,"\u03c9\u0314\u0300",null],[8036,0,"\u03c9\u0313\u0301",null],[8037,0,"\u03c9\u0314\u0301",null],[8038,0,"\u03c9\u0313\u0342",null],[8039,0,"\u03c9\u0314\u0342",null],[8040,0,"\u03a9\u0313","\u1f60"],[8041,0,"\u03a9\u0314","\u1f61"],[8042,0,"\u03a9\u0313\u0300","\u1f62"],[8043,0,"\u03a9\u0314\u0300","\u1f63"],[8044,0,"\u03a9\u0313\u0301","\u1f64"],[8045,0,"\u03a9\u0314\u0301","\u1f65"],[8046,0,"\u03a9\u0313\u0342","\u1f66"],[8047,0,"\u03a9\u0314\u0342","\u1f67"],[8048,0,"\u03b1\u0300",null],[8049,0,"\u03b1\u0301",null],[8050,0,"\u03b5\u0300",null],[8051,0,"\u03b5\u0301",null],[8052,0,"\u03b7\u0300",null],[8053,0,"\u03b7\u0301",null],[8054,0,"\u03b9\u0300",null],[8055,0,"\u03b9\u0301",null],[8056,0,"\u03bf\u0300",null],[8057,0,"\u03bf\u0301",null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[8058,0,"\u03c5\u0300",null],[8059,0,"\u03c5\u0301",null],[8060,0,"\u03c9\u0300",null],[8061,0,"\u03c9\u0301",null],[8064,0,"\u03b1\u0313\u0345","\u1f00\u03b9"],[8065,0,"\u03b1\u0314\u0345","\u1f01\u03b9"],[8066,0,"\u03b1\u0313\u0300\u0345","\u1f02\u03b9"],[8067,0,"\u03b1\u0314\u0300\u0345","\u1f03\u03b9"],[8068,0,"\u03b1\u0313\u0301\u0345","\u1f04\u03b9"],[8069,0,"\u03b1\u0314\u0301\u0345","\u1f05\u03b9"],[8070,0,"\u03b1\u0313\u0342\u0345","\u1f06\u03b9"],[8071,0,"\u03b1\u0314\u0342\u0345","\u1f07\u03b9"],[8072,0,"\u0391\u0313\u0345","\u1f00\u03b9"],[8073,0,"\u0391\u0314\u0345","\u1f01\u03b9"],[8074,0,"\u0391\u0313\u0300\u0345","\u1f02\u03b9"],[8075,0,"\u0391\u0314\u0300\u0345","\u1f03\u03b9"],[8076,0,"\u0391\u0313\u0301\u0345","\u1f04\u03b9"],[8077,0,"\u0391\u0314\u0301\u0345","\u1f05\u03b9"],[8078,0,"\u0391\u0313\u0342\u0345","\u1f06\u03b9"],[8079,0,"\u0391\u0314\u0342\u0345","\u1f07\u03b9"],[8080,0,"\u03b7\u0313\u0345","\u1f20\u03b9"],[8081,0,"\u03b7\u0314\u0345","\u1f21\u03b9"],[8082,0,"\u03b7\u0313\u0300\u0345","\u1f22\u03b9"],[8083,0,"\u03b7\u0314\u0300\u0345","\u1f23\u03b9"],[8084,0,"\u03b7\u0313\u0301\u0345","\u1f24\u03b9"],[8085,0,"\u03b7\u0314\u0301\u0345","\u1f25\u03b9"],[8086,0,"\u03b7\u0313\u0342\u0345","\u1f26\u03b9"],[8087,0,"\u03b7\u0314\u0342\u0345","\u1f27\u03b9"],[8088,0,"\u0397\u0313\u0345","\u1f20\u03b9"],[8089,0,"\u0397\u0314\u0345","\u1f21\u03b9"],[8090,0,"\u0397\u0313\u0300\u0345","\u1f22\u03b9"],[8091,0,"\u0397\u0314\u0300\u0345","\u1f23\u03b9"],[8092,0,"\u0397\u0313\u0301\u0345","\u1f24\u03b9"],[8093,0,"\u0397\u0314\u0301\u0345","\u1f25\u03b9"],[8094,0,"\u0397\u0313\u0342\u0345","\u1f26\u03b9"],[8095,0,"\u0397\u0314\u0342\u0345","\u1f27\u03b9"],[8096,0,"\u03c9\u0313\u0345","\u1f60\u03b9"],[8097,0,"\u03c9\u0314\u0345","\u1f61\u03b9"],[8098,0,"\u03c9\u0313\u0300\u0345","\u1f62\u03b9"],[8099,0,"\u03c9\u0314\u0300\u0345","\u1f63\u03b9"],[8100,0,"\u03c9\u0313\u0301\u0345","\u1f64\u03b9"],[8101,0,"\u03c9\u0314\u0301\u0345","\u1f65\u03b9"],[8102,0,"\u03c9\u0313\u0342\u0345","\u1f66\u03b9"],[8103,0,"\u03c9\u0314\u0342\u0345","\u1f67\u03b9"],[8104,0,"\u03a9\u0313\u0345","\u1f60\u03b9"],[8105,0,"\u03a9\u0314\u0345","\u1f61\u03b9"],[8106,0,"\u03a9\u0313\u0300\u0345","\u1f62\u03b9"],[8107,0,"\u03a9\u0314\u0300\u0345","\u1f63\u03b9"],[8108,0,"\u03a9\u0313\u0301\u0345","\u1f64\u03b9"],[8109,0,"\u03a9\u0314\u0301\u0345","\u1f65\u03b9"],[8110,0,"\u03a9\u0313\u0342\u0345","\u1f66\u03b9"],[8111,0,"\u03a9\u0314\u0342\u0345","\u1f67\u03b9"],[8112,0,"\u03b1\u0306",null],[8113,0,"\u03b1\u0304",null],[8114,0,"\u03b1\u0300\u0345","\u1f70\u03b9"],[8115,0,"\u03b1\u0345","\u03b1\u03b9"],[8116,0,"\u03b1\u0301\u0345","\u03ac\u03b9"],[8118,0,"\u03b1\u0342","\u03b1\u0342"],[8119,0,"\u03b1\u0342\u0345","\u03b1\u0342\u03b9"],[8120,0,"\u0391\u0306","\u1fb0"],[8121,0,"\u0391\u0304","\u1fb1"],[8122,0,"\u0391\u0300","\u1f70"],[8123,0,"\u0391\u0301","\u1f71"],[8124,0,"\u0391\u0345","\u03b1\u03b9"],[8126,0,"\u03b9","\u03b9"],[8129,0,"\u00a8\u0342",null],[8130,0,"\u03b7\u0300\u0345","\u1f74\u03b9"],[8131,0,"\u03b7\u0345","\u03b7\u03b9"],[8132,0,"\u03b7\u0301\u0345","\u03ae\u03b9"],[8134,0,"\u03b7\u0342","\u03b7\u0342"],[8135,0,"\u03b7\u0342\u0345","\u03b7\u0342\u03b9"],[8136,0,"\u0395\u0300","\u1f72"],[8137,0,"\u0395\u0301","\u1f73"],[8138,0,"\u0397\u0300","\u1f74"],[8139,0,"\u0397\u0301","\u1f75"],[8140,0,"\u0397\u0345","\u03b7\u03b9"],[8141,0,"\u1fbf\u0300",null],[8142,0,"\u1fbf\u0301",null],[8143,0,"\u1fbf\u0342",null],[8144,0,"\u03b9\u0306",null],[8145,0,"\u03b9\u0304",null],[8146,0,"\u03b9\u0308\u0300","\u03b9\u0308\u0300"],[8147,0,"\u03b9\u0308\u0301","\u03b9\u0308\u0301"],[8150,0,"\u03b9\u0342","\u03b9\u0342"],[8151,0,"\u03b9\u0308\u0342","\u03b9\u0308\u0342"],[8152,0,"\u0399\u0306","\u1fd0"],[8153,0,"\u0399\u0304","\u1fd1"],[8154,0,"\u0399\u0300","\u1f76"],[8155,0,"\u0399\u0301","\u1f77"],[8157,0,"\u1ffe\u0300",null],[8158,0,"\u1ffe\u0301",null],[8159,0,"\u1ffe\u0342",null],[8160,0,"\u03c5\u0306",null],[8161,0,"\u03c5\u0304",null],[8162,0,"\u03c5\u0308\u0300","\u03c5\u0308\u0300"],[8163,0,"\u03c5\u0308\u0301","\u03c5\u0308\u0301"],[8164,0,"\u03c1\u0313","\u03c1\u0313"],[8165,0,"\u03c1\u0314",null],[8166,0,"\u03c5\u0342","\u03c5\u0342"],[8167,0,"\u03c5\u0308\u0342","\u03c5\u0308\u0342"],[8168,0,"\u03a5\u0306","\u1fe0"],[8169,0,"\u03a5\u0304","\u1fe1"],[8170,0,"\u03a5\u0300","\u1f7a"],[8171,0,"\u03a5\u0301","\u1f7b"],[8172,0,"\u03a1\u0314","\u1fe5"],[8173,0,"\u00a8\u0300",null],[8174,0,"\u00a8\u0301",null],[8175,0,"`",null],[8178,0,"\u03c9\u0300\u0345","\u1f7c\u03b9"],[8179,0,"\u03c9\u0345","\u03c9\u03b9"],[8180,0,"\u03c9\u0301\u0345","\u03ce\u03b9"],[8182,0,"\u03c9\u0342","\u03c9\u0342"],[8183,0,"\u03c9\u0342\u0345","\u03c9\u0342\u03b9"],[8184,0,"\u039f\u0300","\u1f78"],[8185,0,"\u039f\u0301","\u1f79"],[8186,0,"\u03a9\u0300","\u1f7c"],[8187,0,"\u03a9\u0301","\u1f7d"],[8188,0,"\u03a9\u0345","\u03c9\u03b9"],[8189,0,"\u00b4",null],[8192,0,"\u2002",null],[8193,0,"\u2003",null],[8400,230,null,null],[8401,230,null,null],[8402,1,null,null],[8403,1,null,null],[8404,230,null,null],[8405,230,null,null],[8406,230,null,null],[8407,230,null,null],[8408,1,null,null],[8409,1,null,null],[8410,1,null,null],[8411,230,null,null],[8412,230,null,null],[8417,230,null,null],[8421,1,null,null],[8422,1,null,null],[8423,230,null,null],[8424,220,null,null],[8425,230,null,null],[8426,1,null,null],[8427,1,null,null],[8428,220,null,null],[8429,220,null,null],[8430,220,null,null],[8431,220,null,null],[8432,230,null,null],[8486,0,"\u03a9","\u03c9"],[8490,0,"K","k"],[8491,0,"A\u030a","\u00e5"],[8498,0,null,"\u214e"],[8544,0,null,"\u2170"],[8545,0,null,"\u2171"],[8546,0,null,"\u2172"],[8547,0,null,"\u2173"],[8548,0,null,"\u2174"],[8549,0,null,"\u2175"],[8550,0,null,"\u2176"],[8551,0,null,"\u2177"],[8552,0,null,"\u2178"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[8553,0,null,"\u2179"],[8554,0,null,"\u217a"],[8555,0,null,"\u217b"],[8556,0,null,"\u217c"],[8557,0,null,"\u217d"],[8558,0,null,"\u217e"],[8559,0,null,"\u217f"],[8579,0,null,"\u2184"],[8602,0,"\u2190\u0338",null],[8603,0,"\u2192\u0338",null],[8622,0,"\u2194\u0338",null],[8653,0,"\u21d0\u0338",null],[8654,0,"\u21d4\u0338",null],[8655,0,"\u21d2\u0338",null],[8708,0,"\u2203\u0338",null],[8713,0,"\u2208\u0338",null],[8716,0,"\u220b\u0338",null],[8740,0,"\u2223\u0338",null],[8742,0,"\u2225\u0338",null],[8769,0,"\u223c\u0338",null],[8772,0,"\u2243\u0338",null],[8775,0,"\u2245\u0338",null],[8777,0,"\u2248\u0338",null],[8800,0,"=\u0338",null],[8802,0,"\u2261\u0338",null],[8813,0,"\u224d\u0338",null],[8814,0,"<\u0338",null],[8815,0,">\u0338",null],[8816,0,"\u2264\u0338",null],[8817,0,"\u2265\u0338",null],[8820,0,"\u2272\u0338",null],[8821,0,"\u2273\u0338",null],[8824,0,"\u2276\u0338",null],[8825,0,"\u2277\u0338",null],[8832,0,"\u227a\u0338",null],[8833,0,"\u227b\u0338",null],[8836,0,"\u2282\u0338",null],[8837,0,"\u2283\u0338",null],[8840,0,"\u2286\u0338",null],[8841,0,"\u2287\u0338",null],[8876,0,"\u22a2\u0338",null],[8877,0,"\u22a8\u0338",null],[8878,0,"\u22a9\u0338",null],[8879,0,"\u22ab\u0338",null],[8928,0,"\u227c\u0338",null],[8929,0,"\u227d\u0338",null],[8930,0,"\u2291\u0338",null],[8931,0,"\u2292\u0338",null],[8938,0,"\u22b2\u0338",null],[8939,0,"\u22b3\u0338",null],[8940,0,"\u22b4\u0338",null],[8941,0,"\u22b5\u0338",null],[9001,0,"\u3008",null],[9002,0,"\u3009",null],[9398,0,null,"\u24d0"],[9399,0,null,"\u24d1"],[9400,0,null,"\u24d2"],[9401,0,null,"\u24d3"],[9402,0,null,"\u24d4"],[9403,0,null,"\u24d5"],[9404,0,null,"\u24d6"],[9405,0,null,"\u24d7"],[9406,0,null,"\u24d8"],[9407,0,null,"\u24d9"],[9408,0,null,"\u24da"],[9409,0,null,"\u24db"],[9410,0,null,"\u24dc"],[9411,0,null,"\u24dd"],[9412,0,null,"\u24de"],[9413,0,null,"\u24df"],[9414,0,null,"\u24e0"],[9415,0,null,"\u24e1"],[9416,0,null,"\u24e2"],[9417,0,null,"\u24e3"],[9418,0,null,"\u24e4"],[9419,0,null,"\u24e5"],[9420,0,null,"\u24e6"],[9421,0,null,"\u24e7"],[9422,0,null,"\u24e8"],[9423,0,null,"\u24e9"],[10972,0,"\u2add\u0338",null],[11264,0,null,"\u2c30"],[11265,0,null,"\u2c31"],[11266,0,null,"\u2c32"],[11267,0,null,"\u2c33"],[11268,0,null,"\u2c34"],[11269,0,null,"\u2c35"],[11270,0,null,"\u2c36"],[11271,0,null,"\u2c37"],[11272,0,null,"\u2c38"],[11273,0,null,"\u2c39"],[11274,0,null,"\u2c3a"],[11275,0,null,"\u2c3b"],[11276,0,null,"\u2c3c"],[11277,0,null,"\u2c3d"],[11278,0,null,"\u2c3e"],[11279,0,null,"\u2c3f"],[11280,0,null,"\u2c40"],[11281,0,null,"\u2c41"],[11282,0,null,"\u2c42"],[11283,0,null,"\u2c43"],[11284,0,null,"\u2c44"],[11285,0,null,"\u2c45"],[11286,0,null,"\u2c46"],[11287,0,null,"\u2c47"],[11288,0,null,"\u2c48"],[11289,0,null,"\u2c49"],[11290,0,null,"\u2c4a"],[11291,0,null,"\u2c4b"],[11292,0,null,"\u2c4c"],[11293,0,null,"\u2c4d"],[11294,0,null,"\u2c4e"],[11295,0,null,"\u2c4f"],[11296,0,null,"\u2c50"],[11297,0,null,"\u2c51"],[11298,0,null,"\u2c52"],[11299,0,null,"\u2c53"],[11300,0,null,"\u2c54"],[11301,0,null,"\u2c55"],[11302,0,null,"\u2c56"],[11303,0,null,"\u2c57"],[11304,0,null,"\u2c58"],[11305,0,null,"\u2c59"],[11306,0,null,"\u2c5a"],[11307,0,null,"\u2c5b"],[11308,0,null,"\u2c5c"],[11309,0,null,"\u2c5d"],[11310,0,null,"\u2c5e"],[11311,0,null,"\u2c5f"],[11360,0,null,"\u2c61"],[11362,0,null,"\u026b"],[11363,0,null,"\u1d7d"],[11364,0,null,"\u027d"],[11367,0,null,"\u2c68"],[11369,0,null,"\u2c6a"],[11371,0,null,"\u2c6c"],[11373,0,null,"\u0251"],[11374,0,null,"\u0271"],[11375,0,null,"\u0250"],[11376,0,null,"\u0252"],[11378,0,null,"\u2c73"],[11381,0,null,"\u2c76"],[11390,0,null,"\u023f"],[11391,0,null,"\u0240"],[11392,0,null,"\u2c81"],[11394,0,null,"\u2c83"],[11396,0,null,"\u2c85"],[11398,0,null,"\u2c87"],[11400,0,null,"\u2c89"],[11402,0,null,"\u2c8b"],[11404,0,null,"\u2c8d"],[11406,0,null,"\u2c8f"],[11408,0,null,"\u2c91"],[11410,0,null,"\u2c93"],[11412,0,null,"\u2c95"],[11414,0,null,"\u2c97"],[11416,0,null,"\u2c99"],[11418,0,null,"\u2c9b"],[11420,0,null,"\u2c9d"],[11422,0,null,"\u2c9f"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[11424,0,null,"\u2ca1"],[11426,0,null,"\u2ca3"],[11428,0,null,"\u2ca5"],[11430,0,null,"\u2ca7"],[11432,0,null,"\u2ca9"],[11434,0,null,"\u2cab"],[11436,0,null,"\u2cad"],[11438,0,null,"\u2caf"],[11440,0,null,"\u2cb1"],[11442,0,null,"\u2cb3"],[11444,0,null,"\u2cb5"],[11446,0,null,"\u2cb7"],[11448,0,null,"\u2cb9"],[11450,0,null,"\u2cbb"],[11452,0,null,"\u2cbd"],[11454,0,null,"\u2cbf"],[11456,0,null,"\u2cc1"],[11458,0,null,"\u2cc3"],[11460,0,null,"\u2cc5"],[11462,0,null,"\u2cc7"],[11464,0,null,"\u2cc9"],[11466,0,null,"\u2ccb"],[11468,0,null,"\u2ccd"],[11470,0,null,"\u2ccf"],[11472,0,null,"\u2cd1"],[11474,0,null,"\u2cd3"],[11476,0,null,"\u2cd5"],[11478,0,null,"\u2cd7"],[11480,0,null,"\u2cd9"],[11482,0,null,"\u2cdb"],[11484,0,null,"\u2cdd"],[11486,0,null,"\u2cdf"],[11488,0,null,"\u2ce1"],[11490,0,null,"\u2ce3"],[11499,0,null,"\u2cec"],[11501,0,null,"\u2cee"],[11503,230,null,null],[11504,230,null,null],[11505,230,null,null],[11506,0,null,"\u2cf3"],[11647,9,null,null],[11744,230,null,null],[11745,230,null,null],[11746,230,null,null],[11747,230,null,null],[11748,230,null,null],[11749,230,null,null],[11750,230,null,null],[11751,230,null,null],[11752,230,null,null],[11753,230,null,null],[11754,230,null,null],[11755,230,null,null],[11756,230,null,null],[11757,230,null,null],[11758,230,null,null],[11759,230,null,null],[11760,230,null,null],[11761,230,null,null],[11762,230,null,null],[11763,230,null,null],[11764,230,null,null],[11765,230,null,null],[11766,230,null,null],[11767,230,null,null],[11768,230,null,null],[11769,230,null,null],[11770,230,null,null],[11771,230,null,null],[11772,230,null,null],[11773,230,null,null],[11774,230,null,null],[11775,230,null,null],[12330,218,null,null],[12331,228,null,null],[12332,232,null,null],[12333,222,null,null],[12334,224,null,null],[12335,224,null,null],[12364,0,"\u304b\u3099",null],[12366,0,"\u304d\u3099",null],[12368,0,"\u304f\u3099",null],[12370,0,"\u3051\u3099",null],[12372,0,"\u3053\u3099",null],[12374,0,"\u3055\u3099",null],[12376,0,"\u3057\u3099",null],[12378,0,"\u3059\u3099",null],[12380,0,"\u305b\u3099",null],[12382,0,"\u305d\u3099",null],[12384,0,"\u305f\u3099",null],[12386,0,"\u3061\u3099",null],[12389,0,"\u3064\u3099",null],[12391,0,"\u3066\u3099",null],[12393,0,"\u3068\u3099",null],[12400,0,"\u306f\u3099",null],[12401,0,"\u306f\u309a",null],[12403,0,"\u3072\u3099",null],[12404,0,"\u3072\u309a",null],[12406,0,"\u3075\u3099",null],[12407,0,"\u3075\u309a",null],[12409,0,"\u3078\u3099",null],[12410,0,"\u3078\u309a",null],[12412,0,"\u307b\u3099",null],[12413,0,"\u307b\u309a",null],[12436,0,"\u3046\u3099",null],[12441,8,null,null],[12442,8,null,null],[12446,0,"\u309d\u3099",null],[12460,0,"\u30ab\u3099",null],[12462,0,"\u30ad\u3099",null],[12464,0,"\u30af\u3099",null],[12466,0,"\u30b1\u3099",null],[12468,0,"\u30b3\u3099",null],[12470,0,"\u30b5\u3099",null],[12472,0,"\u30b7\u3099",null],[12474,0,"\u30b9\u3099",null],[12476,0,"\u30bb\u3099",null],[12478,0,"\u30bd\u3099",null],[12480,0,"\u30bf\u3099",null],[12482,0,"\u30c1\u3099",null],[12485,0,"\u30c4\u3099",null],[12487,0,"\u30c6\u3099",null],[12489,0,"\u30c8\u3099",null],[12496,0,"\u30cf\u3099",null],[12497,0,"\u30cf\u309a",null],[12499,0,"\u30d2\u3099",null],[12500,0,"\u30d2\u309a",null],[12502,0,"\u30d5\u3099",null],[12503,0,"\u30d5\u309a",null],[12505,0,"\u30d8\u3099",null],[12506,0,"\u30d8\u309a",null],[12508,0,"\u30db\u3099",null],[12509,0,"\u30db\u309a",null],[12532,0,"\u30a6\u3099",null],[12535,0,"\u30ef\u3099",null],[12536,0,"\u30f0\u3099",null],[12537,0,"\u30f1\u3099",null],[12538,0,"\u30f2\u3099",null],[12542,0,"\u30fd\u3099",null],[42560,0,null,"\ua641"],[42562,0,null,"\ua643"],[42564,0,null,"\ua645"],[42566,0,null,"\ua647"],[42568,0,null,"\ua649"],[42570,0,null,"\ua64b"],[42572,0,null,"\ua64d"],[42574,0,null,"\ua64f"],[42576,0,null,"\ua651"],[42578,0,null,"\ua653"],[42580,0,null,"\ua655"],[42582,0,null,"\ua657"],[42584,0,null,"\ua659"],[42586,0,null,"\ua65b"],[42588,0,null,"\ua65d"],[42590,0,null,"\ua65f"],[42592,0,null,"\ua661"],[42594,0,null,"\ua663"],[42596,0,null,"\ua665"],[42598,0,null,"\ua667"],[42600,0,null,"\ua669"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[42602,0,null,"\ua66b"],[42604,0,null,"\ua66d"],[42607,230,null,null],[42612,230,null,null],[42613,230,null,null],[42614,230,null,null],[42615,230,null,null],[42616,230,null,null],[42617,230,null,null],[42618,230,null,null],[42619,230,null,null],[42620,230,null,null],[42621,230,null,null],[42624,0,null,"\ua681"],[42626,0,null,"\ua683"],[42628,0,null,"\ua685"],[42630,0,null,"\ua687"],[42632,0,null,"\ua689"],[42634,0,null,"\ua68b"],[42636,0,null,"\ua68d"],[42638,0,null,"\ua68f"],[42640,0,null,"\ua691"],[42642,0,null,"\ua693"],[42644,0,null,"\ua695"],[42646,0,null,"\ua697"],[42648,0,null,"\ua699"],[42650,0,null,"\ua69b"],[42654,230,null,null],[42655,230,null,null],[42736,230,null,null],[42737,230,null,null],[42786,0,null,"\ua723"],[42788,0,null,"\ua725"],[42790,0,null,"\ua727"],[42792,0,null,"\ua729"],[42794,0,null,"\ua72b"],[42796,0,null,"\ua72d"],[42798,0,null,"\ua72f"],[42802,0,null,"\ua733"],[42804,0,null,"\ua735"],[42806,0,null,"\ua737"],[42808,0,null,"\ua739"],[42810,0,null,"\ua73b"],[42812,0,null,"\ua73d"],[42814,0,null,"\ua73f"],[42816,0,null,"\ua741"],[42818,0,null,"\ua743"],[42820,0,null,"\ua745"],[42822,0,null,"\ua747"],[42824,0,null,"\ua749"],[42826,0,null,"\ua74b"],[42828,0,null,"\ua74d"],[42830,0,null,"\ua74f"],[42832,0,null,"\ua751"],[42834,0,null,"\ua753"],[42836,0,null,"\ua755"],[42838,0,null,"\ua757"],[42840,0,null,"\ua759"],[42842,0,null,"\ua75b"],[42844,0,null,"\ua75d"],[42846,0,null,"\ua75f"],[42848,0,null,"\ua761"],[42850,0,null,"\ua763"],[42852,0,null,"\ua765"],[42854,0,null,"\ua767"],[42856,0,null,"\ua769"],[42858,0,null,"\ua76b"],[42860,0,null,"\ua76d"],[42862,0,null,"\ua76f"],[42873,0,null,"\ua77a"],[42875,0,null,"\ua77c"],[42877,0,null,"\u1d79"],[42878,0,null,"\ua77f"],[42880,0,null,"\ua781"],[42882,0,null,"\ua783"],[42884,0,null,"\ua785"],[42886,0,null,"\ua787"],[42891,0,null,"\ua78c"],[42893,0,null,"\u0265"],[42896,0,null,"\ua791"],[42898,0,null,"\ua793"],[42902,0,null,"\ua797"],[42904,0,null,"\ua799"],[42906,0,null,"\ua79b"],[42908,0,null,"\ua79d"],[42910,0,null,"\ua79f"],[42912,0,null,"\ua7a1"],[42914,0,null,"\ua7a3"],[42916,0,null,"\ua7a5"],[42918,0,null,"\ua7a7"],[42920,0,null,"\ua7a9"],[42922,0,null,"\u0266"],[42923,0,null,"\u025c"],[42924,0,null,"\u0261"],[42925,0,null,"\u026c"],[42926,0,null,"\u026a"],[42928,0,null,"\u029e"],[42929,0,null,"\u0287"],[42930,0,null,"\u029d"],[42931,0,null,"\uab53"],[42932,0,null,"\ua7b5"],[42934,0,null,"\ua7b7"],[42936,0,null,"\ua7b9"],[42938,0,null,"\ua7bb"],[42940,0,null,"\ua7bd"],[42942,0,null,"\ua7bf"],[42944,0,null,"\ua7c1"],[42946,0,null,"\ua7c3"],[42948,0,null,"\ua794"],[42949,0,null,"\u0282"],[42950,0,null,"\u1d8e"],[42951,0,null,"\ua7c8"],[42953,0,null,"\ua7ca"],[42960,0,null,"\ua7d1"],[42966,0,null,"\ua7d7"],[42968,0,null,"\ua7d9"],[42997,0,null,"\ua7f6"],[43014,9,null,null],[43052,9,null,null],[43204,9,null,null],[43232,230,null,null],[43233,230,null,null],[43234,230,null,null],[43235,230,null,null],[43236,230,null,null],[43237,230,null,null],[43238,230,null,null],[43239,230,null,null],[43240,230,null,null],[43241,230,null,null],[43242,230,null,null],[43243,230,null,null],[43244,230,null,null],[43245,230,null,null],[43246,230,null,null],[43247,230,null,null],[43248,230,null,null],[43249,230,null,null],[43307,220,null,null],[43308,220,null,null],[43309,220,null,null],[43347,9,null,null],[43443,7,null,null],[43456,9,null,null],[43696,230,null,null],[43698,230,null,null],[43699,230,null,null],[43700,220,null,null],[43703,230,null,null],[43704,230,null,null],[43710,230,null,null],[43711,230,null,null],[43713,230,null,null],[43766,9,null,null],[43888,0,null,"\u13a0"],[43889,0,null,"\u13a1"],[43890,0,null,"\u13a2"],[43891,0,null,"\u13a3"],[43892,0,null,"\u13a4"],[43893,0,null,"\u13a5"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[43894,0,null,"\u13a6"],[43895,0,null,"\u13a7"],[43896,0,null,"\u13a8"],[43897,0,null,"\u13a9"],[43898,0,null,"\u13aa"],[43899,0,null,"\u13ab"],[43900,0,null,"\u13ac"],[43901,0,null,"\u13ad"],[43902,0,null,"\u13ae"],[43903,0,null,"\u13af"],[43904,0,null,"\u13b0"],[43905,0,null,"\u13b1"],[43906,0,null,"\u13b2"],[43907,0,null,"\u13b3"],[43908,0,null,"\u13b4"],[43909,0,null,"\u13b5"],[43910,0,null,"\u13b6"],[43911,0,null,"\u13b7"],[43912,0,null,"\u13b8"],[43913,0,null,"\u13b9"],[43914,0,null,"\u13ba"],[43915,0,null,"\u13bb"],[43916,0,null,"\u13bc"],[43917,0,null,"\u13bd"],[43918,0,null,"\u13be"],[43919,0,null,"\u13bf"],[43920,0,null,"\u13c0"],[43921,0,null,"\u13c1"],[43922,0,null,"\u13c2"],[43923,0,null,"\u13c3"],[43924,0,null,"\u13c4"],[43925,0,null,"\u13c5"],[43926,0,null,"\u13c6"],[43927,0,null,"\u13c7"],[43928,0,null,"\u13c8"],[43929,0,null,"\u13c9"],[43930,0,null,"\u13ca"],[43931,0,null,"\u13cb"],[43932,0,null,"\u13cc"],[43933,0,null,"\u13cd"],[43934,0,null,"\u13ce"],[43935,0,null,"\u13cf"],[43936,0,null,"\u13d0"],[43937,0,null,"\u13d1"],[43938,0,null,"\u13d2"],[43939,0,null,"\u13d3"],[43940,0,null,"\u13d4"],[43941,0,null,"\u13d5"],[43942,0,null,"\u13d6"],[43943,0,null,"\u13d7"],[43944,0,null,"\u13d8"],[43945,0,null,"\u13d9"],[43946,0,null,"\u13da"],[43947,0,null,"\u13db"],[43948,0,null,"\u13dc"],[43949,0,null,"\u13dd"],[43950,0,null,"\u13de"],[43951,0,null,"\u13df"],[43952,0,null,"\u13e0"],[43953,0,null,"\u13e1"],[43954,0,null,"\u13e2"],[43955,0,null,"\u13e3"],[43956,0,null,"\u13e4"],[43957,0,null,"\u13e5"],[43958,0,null,"\u13e6"],[43959,0,null,"\u13e7"],[43960,0,null,"\u13e8"],[43961,0,null,"\u13e9"],[43962,0,null,"\u13ea"],[43963,0,null,"\u13eb"],[43964,0,null,"\u13ec"],[43965,0,null,"\u13ed"],[43966,0,null,"\u13ee"],[43967,0,null,"\u13ef"],[44013,9,null,null],[63744,0,"\u8c48",null],[63745,0,"\u66f4",null],[63746,0,"\u8eca",null],[63747,0,"\u8cc8",null],[63748,0,"\u6ed1",null],[63749,0,"\u4e32",null],[63750,0,"\u53e5",null],[63751,0,"\u9f9c",null],[63752,0,"\u9f9c",null],[63753,0,"\u5951",null],[63754,0,"\u91d1",null],[63755,0,"\u5587",null],[63756,0,"\u5948",null],[63757,0,"\u61f6",null],[63758,0,"\u7669",null],[63759,0,"\u7f85",null],[63760,0,"\u863f",null],[63761,0,"\u87ba",null],[63762,0,"\u88f8",null],[63763,0,"\u908f",null],[63764,0,"\u6a02",null],[63765,0,"\u6d1b",null],[63766,0,"\u70d9",null],[63767,0,"\u73de",null],[63768,0,"\u843d",null],[63769,0,"\u916a",null],[63770,0,"\u99f1",null],[63771,0,"\u4e82",null],[63772,0,"\u5375",null],[63773,0,"\u6b04",null],[63774,0,"\u721b",null],[63775,0,"\u862d",null],[63776,0,"\u9e1e",null],[63777,0,"\u5d50",null],[63778,0,"\u6feb",null],[63779,0,"\u85cd",null],[63780,0,"\u8964",null],[63781,0,"\u62c9",null],[63782,0,"\u81d8",null],[63783,0,"\u881f",null],[63784,0,"\u5eca",null],[63785,0,"\u6717",null],[63786,0,"\u6d6a",null],[63787,0,"\u72fc",null],[63788,0,"\u90ce",null],[63789,0,"\u4f86",null],[63790,0,"\u51b7",null],[63791,0,"\u52de",null],[63792,0,"\u64c4",null],[63793,0,"\u6ad3",null],[63794,0,"\u7210",null],[63795,0,"\u76e7",null],[63796,0,"\u8001",null],[63797,0,"\u8606",null],[63798,0,"\u865c",null],[63799,0,"\u8def",null],[63800,0,"\u9732",null],[63801,0,"\u9b6f",null],[63802,0,"\u9dfa",null],[63803,0,"\u788c",null],[63804,0,"\u797f",null],[63805,0,"\u7da0",null],[63806,0,"\u83c9",null],[63807,0,"\u9304",null],[63808,0,"\u9e7f",null],[63809,0,"\u8ad6",null],[63810,0,"\u58df",null],[63811,0,"\u5f04",null],[63812,0,"\u7c60",null],[63813,0,"\u807e",null],[63814,0,"\u7262",null],[63815,0,"\u78ca",null],[63816,0,"\u8cc2",null],[63817,0,"\u96f7",null],[63818,0,"\u58d8",null],[63819,0,"\u5c62",null],[63820,0,"\u6a13",null],[63821,0,"\u6dda",null],[63822,0,"\u6f0f",null],[63823,0,"\u7d2f",null],[63824,0,"\u7e37",null],[63825,0,"\u964b",null],[63826,0,"\u52d2",null],[63827,0,"\u808b",null],[63828,0,"\u51dc",null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[63829,0,"\u51cc",null],[63830,0,"\u7a1c",null],[63831,0,"\u7dbe",null],[63832,0,"\u83f1",null],[63833,0,"\u9675",null],[63834,0,"\u8b80",null],[63835,0,"\u62cf",null],[63836,0,"\u6a02",null],[63837,0,"\u8afe",null],[63838,0,"\u4e39",null],[63839,0,"\u5be7",null],[63840,0,"\u6012",null],[63841,0,"\u7387",null],[63842,0,"\u7570",null],[63843,0,"\u5317",null],[63844,0,"\u78fb",null],[63845,0,"\u4fbf",null],[63846,0,"\u5fa9",null],[63847,0,"\u4e0d",null],[63848,0,"\u6ccc",null],[63849,0,"\u6578",null],[63850,0,"\u7d22",null],[63851,0,"\u53c3",null],[63852,0,"\u585e",null],[63853,0,"\u7701",null],[63854,0,"\u8449",null],[63855,0,"\u8aaa",null],[63856,0,"\u6bba",null],[63857,0,"\u8fb0",null],[63858,0,"\u6c88",null],[63859,0,"\u62fe",null],[63860,0,"\u82e5",null],[63861,0,"\u63a0",null],[63862,0,"\u7565",null],[63863,0,"\u4eae",null],[63864,0,"\u5169",null],[63865,0,"\u51c9",null],[63866,0,"\u6881",null],[63867,0,"\u7ce7",null],[63868,0,"\u826f",null],[63869,0,"\u8ad2",null],[63870,0,"\u91cf",null],[63871,0,"\u52f5",null],[63872,0,"\u5442",null],[63873,0,"\u5973",null],[63874,0,"\u5eec",null],[63875,0,"\u65c5",null],[63876,0,"\u6ffe",null],[63877,0,"\u792a",null],[63878,0,"\u95ad",null],[63879,0,"\u9a6a",null],[63880,0,"\u9e97",null],[63881,0,"\u9ece",null],[63882,0,"\u529b",null],[63883,0,"\u66c6",null],[63884,0,"\u6b77",null],[63885,0,"\u8f62",null],[63886,0,"\u5e74",null],[63887,0,"\u6190",null],[63888,0,"\u6200",null],[63889,0,"\u649a",null],[63890,0,"\u6f23",null],[63891,0,"\u7149",null],[63892,0,"\u7489",null],[63893,0,"\u79ca",null],[63894,0,"\u7df4",null],[63895,0,"\u806f",null],[63896,0,"\u8f26",null],[63897,0,"\u84ee",null],[63898,0,"\u9023",null],[63899,0,"\u934a",null],[63900,0,"\u5217",null],[63901,0,"\u52a3",null],[63902,0,"\u54bd",null],[63903,0,"\u70c8",null],[63904,0,"\u88c2",null],[63905,0,"\u8aaa",null],[63906,0,"\u5ec9",null],[63907,0,"\u5ff5",null],[63908,0,"\u637b",null],[63909,0,"\u6bae",null],[63910,0,"\u7c3e",null],[63911,0,"\u7375",null],[63912,0,"\u4ee4",null],[63913,0,"\u56f9",null],[63914,0,"\u5be7",null],[63915,0,"\u5dba",null],[63916,0,"\u601c",null],[63917,0,"\u73b2",null],[63918,0,"\u7469",null],[63919,0,"\u7f9a",null],[63920,0,"\u8046",null],[63921,0,"\u9234",null],[63922,0,"\u96f6",null],[63923,0,"\u9748",null],[63924,0,"\u9818",null],[63925,0,"\u4f8b",null],[63926,0,"\u79ae",null],[63927,0,"\u91b4",null],[63928,0,"\u96b8",null],[63929,0,"\u60e1",null],[63930,0,"\u4e86",null],[63931,0,"\u50da",null],[63932,0,"\u5bee",null],[63933,0,"\u5c3f",null],[63934,0,"\u6599",null],[63935,0,"\u6a02",null],[63936,0,"\u71ce",null],[63937,0,"\u7642",null],[63938,0,"\u84fc",null],[63939,0,"\u907c",null],[63940,0,"\u9f8d",null],[63941,0,"\u6688",null],[63942,0,"\u962e",null],[63943,0,"\u5289",null],[63944,0,"\u677b",null],[63945,0,"\u67f3",null],[63946,0,"\u6d41",null],[63947,0,"\u6e9c",null],[63948,0,"\u7409",null],[63949,0,"\u7559",null],[63950,0,"\u786b",null],[63951,0,"\u7d10",null],[63952,0,"\u985e",null],[63953,0,"\u516d",null],[63954,0,"\u622e",null],[63955,0,"\u9678",null],[63956,0,"\u502b",null],[63957,0,"\u5d19",null],[63958,0,"\u6dea",null],[63959,0,"\u8f2a",null],[63960,0,"\u5f8b",null],[63961,0,"\u6144",null],[63962,0,"\u6817",null],[63963,0,"\u7387",null],[63964,0,"\u9686",null],[63965,0,"\u5229",null],[63966,0,"\u540f",null],[63967,0,"\u5c65",null],[63968,0,"\u6613",null],[63969,0,"\u674e",null],[63970,0,"\u68a8",null],[63971,0,"\u6ce5",null],[63972,0,"\u7406",null],[63973,0,"\u75e2",null],[63974,0,"\u7f79",null],[63975,0,"\u88cf",null],[63976,0,"\u88e1",null],[63977,0,"\u91cc",null],[63978,0,"\u96e2",null],[63979,0,"\u533f",null],[63980,0,"\u6eba",null],[63981,0,"\u541d",null],[63982,0,"\u71d0",null],[63983,0,"\u7498",null],[63984,0,"\u85fa",null],[63985,0,"\u96a3",null],[63986,0,"\u9c57",null],[63987,0,"\u9e9f",null],[63988,0,"\u6797",null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[63989,0,"\u6dcb",null],[63990,0,"\u81e8",null],[63991,0,"\u7acb",null],[63992,0,"\u7b20",null],[63993,0,"\u7c92",null],[63994,0,"\u72c0",null],[63995,0,"\u7099",null],[63996,0,"\u8b58",null],[63997,0,"\u4ec0",null],[63998,0,"\u8336",null],[63999,0,"\u523a",null],[64000,0,"\u5207",null],[64001,0,"\u5ea6",null],[64002,0,"\u62d3",null],[64003,0,"\u7cd6",null],[64004,0,"\u5b85",null],[64005,0,"\u6d1e",null],[64006,0,"\u66b4",null],[64007,0,"\u8f3b",null],[64008,0,"\u884c",null],[64009,0,"\u964d",null],[64010,0,"\u898b",null],[64011,0,"\u5ed3",null],[64012,0,"\u5140",null],[64013,0,"\u55c0",null],[64016,0,"\u585a",null],[64018,0,"\u6674",null],[64021,0,"\u51de",null],[64022,0,"\u732a",null],[64023,0,"\u76ca",null],[64024,0,"\u793c",null],[64025,0,"\u795e",null],[64026,0,"\u7965",null],[64027,0,"\u798f",null],[64028,0,"\u9756",null],[64029,0,"\u7cbe",null],[64030,0,"\u7fbd",null],[64032,0,"\u8612",null],[64034,0,"\u8af8",null],[64037,0,"\u9038",null],[64038,0,"\u90fd",null],[64042,0,"\u98ef",null],[64043,0,"\u98fc",null],[64044,0,"\u9928",null],[64045,0,"\u9db4",null],[64046,0,"\u90de",null],[64047,0,"\u96b7",null],[64048,0,"\u4fae",null],[64049,0,"\u50e7",null],[64050,0,"\u514d",null],[64051,0,"\u52c9",null],[64052,0,"\u52e4",null],[64053,0,"\u5351",null],[64054,0,"\u559d",null],[64055,0,"\u5606",null],[64056,0,"\u5668",null],[64057,0,"\u5840",null],[64058,0,"\u58a8",null],[64059,0,"\u5c64",null],[64060,0,"\u5c6e",null],[64061,0,"\u6094",null],[64062,0,"\u6168",null],[64063,0,"\u618e",null],[64064,0,"\u61f2",null],[64065,0,"\u654f",null],[64066,0,"\u65e2",null],[64067,0,"\u6691",null],[64068,0,"\u6885",null],[64069,0,"\u6d77",null],[64070,0,"\u6e1a",null],[64071,0,"\u6f22",null],[64072,0,"\u716e",null],[64073,0,"\u722b",null],[64074,0,"\u7422",null],[64075,0,"\u7891",null],[64076,0,"\u793e",null],[64077,0,"\u7949",null],[64078,0,"\u7948",null],[64079,0,"\u7950",null],[64080,0,"\u7956",null],[64081,0,"\u795d",null],[64082,0,"\u798d",null],[64083,0,"\u798e",null],[64084,0,"\u7a40",null],[64085,0,"\u7a81",null],[64086,0,"\u7bc0",null],[64087,0,"\u7df4",null],[64088,0,"\u7e09",null],[64089,0,"\u7e41",null],[64090,0,"\u7f72",null],[64091,0,"\u8005",null],[64092,0,"\u81ed",null],[64093,0,"\u8279",null],[64094,0,"\u8279",null],[64095,0,"\u8457",null],[64096,0,"\u8910",null],[64097,0,"\u8996",null],[64098,0,"\u8b01",null],[64099,0,"\u8b39",null],[64100,0,"\u8cd3",null],[64101,0,"\u8d08",null],[64102,0,"\u8fb6",null],[64103,0,"\u9038",null],[64104,0,"\u96e3",null],[64105,0,"\u97ff",null],[64106,0,"\u983b",null],[64107,0,"\u6075",null],[64108,0,"\ud850\udeee",null],[64109,0,"\u8218",null],[64112,0,"\u4e26",null],[64113,0,"\u51b5",null],[64114,0,"\u5168",null],[64115,0,"\u4f80",null],[64116,0,"\u5145",null],[64117,0,"\u5180",null],[64118,0,"\u52c7",null],[64119,0,"\u52fa",null],[64120,0,"\u559d",null],[64121,0,"\u5555",null],[64122,0,"\u5599",null],[64123,0,"\u55e2",null],[64124,0,"\u585a",null],[64125,0,"\u58b3",null],[64126,0,"\u5944",null],[64127,0,"\u5954",null],[64128,0,"\u5a62",null],[64129,0,"\u5b28",null],[64130,0,"\u5ed2",null],[64131,0,"\u5ed9",null],[64132,0,"\u5f69",null],[64133,0,"\u5fad",null],[64134,0,"\u60d8",null],[64135,0,"\u614e",null],[64136,0,"\u6108",null],[64137,0,"\u618e",null],[64138,0,"\u6160",null],[64139,0,"\u61f2",null],[64140,0,"\u6234",null],[64141,0,"\u63c4",null],[64142,0,"\u641c",null],[64143,0,"\u6452",null],[64144,0,"\u6556",null],[64145,0,"\u6674",null],[64146,0,"\u6717",null],[64147,0,"\u671b",null],[64148,0,"\u6756",null],[64149,0,"\u6b79",null],[64150,0,"\u6bba",null],[64151,0,"\u6d41",null],[64152,0,"\u6edb",null],[64153,0,"\u6ecb",null],[64154,0,"\u6f22",null],[64155,0,"\u701e",null],[64156,0,"\u716e",null],[64157,0,"\u77a7",null],[64158,0,"\u7235",null],[64159,0,"\u72af",null],[64160,0,"\u732a",null],[64161,0,"\u7471",null],[64162,0,"\u7506",null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[64163,0,"\u753b",null],[64164,0,"\u761d",null],[64165,0,"\u761f",null],[64166,0,"\u76ca",null],[64167,0,"\u76db",null],[64168,0,"\u76f4",null],[64169,0,"\u774a",null],[64170,0,"\u7740",null],[64171,0,"\u78cc",null],[64172,0,"\u7ab1",null],[64173,0,"\u7bc0",null],[64174,0,"\u7c7b",null],[64175,0,"\u7d5b",null],[64176,0,"\u7df4",null],[64177,0,"\u7f3e",null],[64178,0,"\u8005",null],[64179,0,"\u8352",null],[64180,0,"\u83ef",null],[64181,0,"\u8779",null],[64182,0,"\u8941",null],[64183,0,"\u8986",null],[64184,0,"\u8996",null],[64185,0,"\u8abf",null],[64186,0,"\u8af8",null],[64187,0,"\u8acb",null],[64188,0,"\u8b01",null],[64189,0,"\u8afe",null],[64190,0,"\u8aed",null],[64191,0,"\u8b39",null],[64192,0,"\u8b8a",null],[64193,0,"\u8d08",null],[64194,0,"\u8f38",null],[64195,0,"\u9072",null],[64196,0,"\u9199",null],[64197,0,"\u9276",null],[64198,0,"\u967c",null],[64199,0,"\u96e3",null],[64200,0,"\u9756",null],[64201,0,"\u97db",null],[64202,0,"\u97ff",null],[64203,0,"\u980b",null],[64204,0,"\u983b",null],[64205,0,"\u9b12",null],[64206,0,"\u9f9c",null],[64207,0,"\ud84a\udc4a",null],[64208,0,"\ud84a\udc44",null],[64209,0,"\ud84c\udfd5",null],[64210,0,"\u3b9d",null],[64211,0,"\u4018",null],[64212,0,"\u4039",null],[64213,0,"\ud854\ude49",null],[64214,0,"\ud857\udcd0",null],[64215,0,"\ud85f\uded3",null],[64216,0,"\u9f43",null],[64217,0,"\u9f8e",null],[64256,0,null,"ff"],[64257,0,null,"fi"],[64258,0,null,"fl"],[64259,0,null,"ffi"],[64260,0,null,"ffl"],[64261,0,null,"st"],[64262,0,null,"st"],[64275,0,null,"\u0574\u0576"],[64276,0,null,"\u0574\u0565"],[64277,0,null,"\u0574\u056b"],[64278,0,null,"\u057e\u0576"],[64279,0,null,"\u0574\u056d"],[64285,0,"\u05d9\u05b4",null],[64286,26,null,null],[64287,0,"\u05f2\u05b7",null],[64298,0,"\u05e9\u05c1",null],[64299,0,"\u05e9\u05c2",null],[64300,0,"\u05e9\u05bc\u05c1",null],[64301,0,"\u05e9\u05bc\u05c2",null],[64302,0,"\u05d0\u05b7",null],[64303,0,"\u05d0\u05b8",null],[64304,0,"\u05d0\u05bc",null],[64305,0,"\u05d1\u05bc",null],[64306,0,"\u05d2\u05bc",null],[64307,0,"\u05d3\u05bc",null],[64308,0,"\u05d4\u05bc",null],[64309,0,"\u05d5\u05bc",null],[64310,0,"\u05d6\u05bc",null],[64312,0,"\u05d8\u05bc",null],[64313,0,"\u05d9\u05bc",null],[64314,0,"\u05da\u05bc",null],[64315,0,"\u05db\u05bc",null],[64316,0,"\u05dc\u05bc",null],[64318,0,"\u05de\u05bc",null],[64320,0,"\u05e0\u05bc",null],[64321,0,"\u05e1\u05bc",null],[64323,0,"\u05e3\u05bc",null],[64324,0,"\u05e4\u05bc",null],[64326,0,"\u05e6\u05bc",null],[64327,0,"\u05e7\u05bc",null],[64328,0,"\u05e8\u05bc",null],[64329,0,"\u05e9\u05bc",null],[64330,0,"\u05ea\u05bc",null],[64331,0,"\u05d5\u05b9",null],[64332,0,"\u05d1\u05bf",null],[64333,0,"\u05db\u05bf",null],[64334,0,"\u05e4\u05bf",null],[65056,230,null,null],[65057,230,null,null],[65058,230,null,null],[65059,230,null,null],[65060,230,null,null],[65061,230,null,null],[65062,230,null,null],[65063,220,null,null],[65064,220,null,null],[65065,220,null,null],[65066,220,null,null],[65067,220,null,null],[65068,220,null,null],[65069,220,null,null],[65070,230,null,null],[65071,230,null,null],[65313,0,null,"\uff41"],[65314,0,null,"\uff42"],[65315,0,null,"\uff43"],[65316,0,null,"\uff44"],[65317,0,null,"\uff45"],[65318,0,null,"\uff46"],[65319,0,null,"\uff47"],[65320,0,null,"\uff48"],[65321,0,null,"\uff49"],[65322,0,null,"\uff4a"],[65323,0,null,"\uff4b"],[65324,0,null,"\uff4c"],[65325,0,null,"\uff4d"],[65326,0,null,"\uff4e"],[65327,0,null,"\uff4f"],[65328,0,null,"\uff50"],[65329,0,null,"\uff51"],[65330,0,null,"\uff52"],[65331,0,null,"\uff53"],[65332,0,null,"\uff54"],[65333,0,null,"\uff55"],[65334,0,null,"\uff56"],[65335,0,null,"\uff57"],[65336,0,null,"\uff58"],[65337,0,null,"\uff59"],[65338,0,null,"\uff5a"],[66045,220,null,null],[66272,220,null,null],[66422,230,null,null],[66423,230,null,null],[66424,230,null,null],[66425,230,null,null],[66426,230,null,null],[66560,0,null,"\ud801\udc28"],[66561,0,null,"\ud801\udc29"],[66562,0,null,"\ud801\udc2a"],[66563,0,null,"\ud801\udc2b"],[66564,0,null,"\ud801\udc2c"],[66565,0,null,"\ud801\udc2d"],[66566,0,null,"\ud801\udc2e"],[66567,0,null,"\ud801\udc2f"],[66568,0,null,"\ud801\udc30"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[66569,0,null,"\ud801\udc31"],[66570,0,null,"\ud801\udc32"],[66571,0,null,"\ud801\udc33"],[66572,0,null,"\ud801\udc34"],[66573,0,null,"\ud801\udc35"],[66574,0,null,"\ud801\udc36"],[66575,0,null,"\ud801\udc37"],[66576,0,null,"\ud801\udc38"],[66577,0,null,"\ud801\udc39"],[66578,0,null,"\ud801\udc3a"],[66579,0,null,"\ud801\udc3b"],[66580,0,null,"\ud801\udc3c"],[66581,0,null,"\ud801\udc3d"],[66582,0,null,"\ud801\udc3e"],[66583,0,null,"\ud801\udc3f"],[66584,0,null,"\ud801\udc40"],[66585,0,null,"\ud801\udc41"],[66586,0,null,"\ud801\udc42"],[66587,0,null,"\ud801\udc43"],[66588,0,null,"\ud801\udc44"],[66589,0,null,"\ud801\udc45"],[66590,0,null,"\ud801\udc46"],[66591,0,null,"\ud801\udc47"],[66592,0,null,"\ud801\udc48"],[66593,0,null,"\ud801\udc49"],[66594,0,null,"\ud801\udc4a"],[66595,0,null,"\ud801\udc4b"],[66596,0,null,"\ud801\udc4c"],[66597,0,null,"\ud801\udc4d"],[66598,0,null,"\ud801\udc4e"],[66599,0,null,"\ud801\udc4f"],[66736,0,null,"\ud801\udcd8"],[66737,0,null,"\ud801\udcd9"],[66738,0,null,"\ud801\udcda"],[66739,0,null,"\ud801\udcdb"],[66740,0,null,"\ud801\udcdc"],[66741,0,null,"\ud801\udcdd"],[66742,0,null,"\ud801\udcde"],[66743,0,null,"\ud801\udcdf"],[66744,0,null,"\ud801\udce0"],[66745,0,null,"\ud801\udce1"],[66746,0,null,"\ud801\udce2"],[66747,0,null,"\ud801\udce3"],[66748,0,null,"\ud801\udce4"],[66749,0,null,"\ud801\udce5"],[66750,0,null,"\ud801\udce6"],[66751,0,null,"\ud801\udce7"],[66752,0,null,"\ud801\udce8"],[66753,0,null,"\ud801\udce9"],[66754,0,null,"\ud801\udcea"],[66755,0,null,"\ud801\udceb"],[66756,0,null,"\ud801\udcec"],[66757,0,null,"\ud801\udced"],[66758,0,null,"\ud801\udcee"],[66759,0,null,"\ud801\udcef"],[66760,0,null,"\ud801\udcf0"],[66761,0,null,"\ud801\udcf1"],[66762,0,null,"\ud801\udcf2"],[66763,0,null,"\ud801\udcf3"],[66764,0,null,"\ud801\udcf4"],[66765,0,null,"\ud801\udcf5"],[66766,0,null,"\ud801\udcf6"],[66767,0,null,"\ud801\udcf7"],[66768,0,null,"\ud801\udcf8"],[66769,0,null,"\ud801\udcf9"],[66770,0,null,"\ud801\udcfa"],[66771,0,null,"\ud801\udcfb"],[66928,0,null,"\ud801\udd97"],[66929,0,null,"\ud801\udd98"],[66930,0,null,"\ud801\udd99"],[66931,0,null,"\ud801\udd9a"],[66932,0,null,"\ud801\udd9b"],[66933,0,null,"\ud801\udd9c"],[66934,0,null,"\ud801\udd9d"],[66935,0,null,"\ud801\udd9e"],[66936,0,null,"\ud801\udd9f"],[66937,0,null,"\ud801\udda0"],[66938,0,null,"\ud801\udda1"],[66940,0,null,"\ud801\udda3"],[66941,0,null,"\ud801\udda4"],[66942,0,null,"\ud801\udda5"],[66943,0,null,"\ud801\udda6"],[66944,0,null,"\ud801\udda7"],[66945,0,null,"\ud801\udda8"],[66946,0,null,"\ud801\udda9"],[66947,0,null,"\ud801\uddaa"],[66948,0,null,"\ud801\uddab"],[66949,0,null,"\ud801\uddac"],[66950,0,null,"\ud801\uddad"],[66951,0,null,"\ud801\uddae"],[66952,0,null,"\ud801\uddaf"],[66953,0,null,"\ud801\uddb0"],[66954,0,null,"\ud801\uddb1"],[66956,0,null,"\ud801\uddb3"],[66957,0,null,"\ud801\uddb4"],[66958,0,null,"\ud801\uddb5"],[66959,0,null,"\ud801\uddb6"],[66960,0,null,"\ud801\uddb7"],[66961,0,null,"\ud801\uddb8"],[66962,0,null,"\ud801\uddb9"],[66964,0,null,"\ud801\uddbb"],[66965,0,null,"\ud801\uddbc"],[68109,220,null,null],[68111,230,null,null],[68152,230,null,null],[68153,1,null,null],[68154,220,null,null],[68159,9,null,null],[68325,230,null,null],[68326,220,null,null],[68736,0,null,"\ud803\udcc0"],[68737,0,null,"\ud803\udcc1"],[68738,0,null,"\ud803\udcc2"],[68739,0,null,"\ud803\udcc3"],[68740,0,null,"\ud803\udcc4"],[68741,0,null,"\ud803\udcc5"],[68742,0,null,"\ud803\udcc6"],[68743,0,null,"\ud803\udcc7"],[68744,0,null,"\ud803\udcc8"],[68745,0,null,"\ud803\udcc9"],[68746,0,null,"\ud803\udcca"],[68747,0,null,"\ud803\udccb"],[68748,0,null,"\ud803\udccc"],[68749,0,null,"\ud803\udccd"],[68750,0,null,"\ud803\udcce"],[68751,0,null,"\ud803\udccf"],[68752,0,null,"\ud803\udcd0"],[68753,0,null,"\ud803\udcd1"],[68754,0,null,"\ud803\udcd2"],[68755,0,null,"\ud803\udcd3"],[68756,0,null,"\ud803\udcd4"],[68757,0,null,"\ud803\udcd5"],[68758,0,null,"\ud803\udcd6"],[68759,0,null,"\ud803\udcd7"],[68760,0,null,"\ud803\udcd8"],[68761,0,null,"\ud803\udcd9"],[68762,0,null,"\ud803\udcda"],[68763,0,null,"\ud803\udcdb"],[68764,0,null,"\ud803\udcdc"],[68765,0,null,"\ud803\udcdd"],[68766,0,null,"\ud803\udcde"],[68767,0,null,"\ud803\udcdf"],[68768,0,null,"\ud803\udce0"],[68769,0,null,"\ud803\udce1"],[68770,0,null,"\ud803\udce2"],[68771,0,null,"\ud803\udce3"],[68772,0,null,"\ud803\udce4"],[68773,0,null,"\ud803\udce5"],[68774,0,null,"\ud803\udce6"],[68775,0,null,"\ud803\udce7"],[68776,0,null,"\ud803\udce8"],[68777,0,null,"\ud803\udce9"],[68778,0,null,"\ud803\udcea"],[68779,0,null,"\ud803\udceb"],[68780,0,null,"\ud803\udcec"],[68781,0,null,"\ud803\udced"],[68782,0,null,"\ud803\udcee"],[68783,0,null,"\ud803\udcef"],[68784,0,null,"\ud803\udcf0"],[68785,0,null,"\ud803\udcf1"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[68786,0,null,"\ud803\udcf2"],[68900,230,null,null],[68901,230,null,null],[68902,230,null,null],[68903,230,null,null],[69291,230,null,null],[69292,230,null,null],[69373,220,null,null],[69374,220,null,null],[69375,220,null,null],[69446,220,null,null],[69447,220,null,null],[69448,230,null,null],[69449,230,null,null],[69450,230,null,null],[69451,220,null,null],[69452,230,null,null],[69453,220,null,null],[69454,220,null,null],[69455,220,null,null],[69456,220,null,null],[69506,230,null,null],[69507,220,null,null],[69508,230,null,null],[69509,220,null,null],[69702,9,null,null],[69744,9,null,null],[69759,9,null,null],[69786,0,"\ud804\udc99\ud804\udcba",null],[69788,0,"\ud804\udc9b\ud804\udcba",null],[69803,0,"\ud804\udca5\ud804\udcba",null],[69817,9,null,null],[69818,7,null,null],[69888,230,null,null],[69889,230,null,null],[69890,230,null,null],[69934,0,"\ud804\udd31\ud804\udd27",null],[69935,0,"\ud804\udd32\ud804\udd27",null],[69939,9,null,null],[69940,9,null,null],[70003,7,null,null],[70080,9,null,null],[70090,7,null,null],[70197,9,null,null],[70198,7,null,null],[70377,7,null,null],[70378,9,null,null],[70459,7,null,null],[70460,7,null,null],[70475,0,"\ud804\udf47\ud804\udf3e",null],[70476,0,"\ud804\udf47\ud804\udf57",null],[70477,9,null,null],[70502,230,null,null],[70503,230,null,null],[70504,230,null,null],[70505,230,null,null],[70506,230,null,null],[70507,230,null,null],[70508,230,null,null],[70512,230,null,null],[70513,230,null,null],[70514,230,null,null],[70515,230,null,null],[70516,230,null,null],[70722,9,null,null],[70726,7,null,null],[70750,230,null,null],[70843,0,"\ud805\udcb9\ud805\udcba",null],[70844,0,"\ud805\udcb9\ud805\udcb0",null],[70846,0,"\ud805\udcb9\ud805\udcbd",null],[70850,9,null,null],[70851,7,null,null],[71098,0,"\ud805\uddb8\ud805\uddaf",null],[71099,0,"\ud805\uddb9\ud805\uddaf",null],[71103,9,null,null],[71104,7,null,null],[71231,9,null,null],[71350,9,null,null],[71351,7,null,null],[71467,9,null,null],[71737,9,null,null],[71738,7,null,null],[71840,0,null,"\ud806\udcc0"],[71841,0,null,"\ud806\udcc1"],[71842,0,null,"\ud806\udcc2"],[71843,0,null,"\ud806\udcc3"],[71844,0,null,"\ud806\udcc4"],[71845,0,null,"\ud806\udcc5"],[71846,0,null,"\ud806\udcc6"],[71847,0,null,"\ud806\udcc7"],[71848,0,null,"\ud806\udcc8"],[71849,0,null,"\ud806\udcc9"],[71850,0,null,"\ud806\udcca"],[71851,0,null,"\ud806\udccb"],[71852,0,null,"\ud806\udccc"],[71853,0,null,"\ud806\udccd"],[71854,0,null,"\ud806\udcce"],[71855,0,null,"\ud806\udccf"],[71856,0,null,"\ud806\udcd0"],[71857,0,null,"\ud806\udcd1"],[71858,0,null,"\ud806\udcd2"],[71859,0,null,"\ud806\udcd3"],[71860,0,null,"\ud806\udcd4"],[71861,0,null,"\ud806\udcd5"],[71862,0,null,"\ud806\udcd6"],[71863,0,null,"\ud806\udcd7"],[71864,0,null,"\ud806\udcd8"],[71865,0,null,"\ud806\udcd9"],[71866,0,null,"\ud806\udcda"],[71867,0,null,"\ud806\udcdb"],[71868,0,null,"\ud806\udcdc"],[71869,0,null,"\ud806\udcdd"],[71870,0,null,"\ud806\udcde"],[71871,0,null,"\ud806\udcdf"],[71992,0,"\ud806\udd35\ud806\udd30",null],[71997,9,null,null],[71998,9,null,null],[72003,7,null,null],[72160,9,null,null],[72244,9,null,null],[72263,9,null,null],[72345,9,null,null],[72767,9,null,null],[73026,7,null,null],[73028,9,null,null],[73029,9,null,null],[73111,9,null,null],[73537,9,null,null],[73538,9,null,null],[92912,1,null,null],[92913,1,null,null],[92914,1,null,null],[92915,1,null,null],[92916,1,null,null],[92976,230,null,null],[92977,230,null,null],[92978,230,null,null],[92979,230,null,null],[92980,230,null,null],[92981,230,null,null],[92982,230,null,null],[93760,0,null,"\ud81b\ude60"],[93761,0,null,"\ud81b\ude61"],[93762,0,null,"\ud81b\ude62"],[93763,0,null,"\ud81b\ude63"],[93764,0,null,"\ud81b\ude64"],[93765,0,null,"\ud81b\ude65"],[93766,0,null,"\ud81b\ude66"],[93767,0,null,"\ud81b\ude67"],[93768,0,null,"\ud81b\ude68"],[93769,0,null,"\ud81b\ude69"],[93770,0,null,"\ud81b\ude6a"],[93771,0,null,"\ud81b\ude6b"],[93772,0,null,"\ud81b\ude6c"],[93773,0,null,"\ud81b\ude6d"],[93774,0,null,"\ud81b\ude6e"],[93775,0,null,"\ud81b\ude6f"],[93776,0,null,"\ud81b\ude70"],[93777,0,null,"\ud81b\ude71"],[93778,0,null,"\ud81b\ude72"]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[93779,0,null,"\ud81b\ude73"],[93780,0,null,"\ud81b\ude74"],[93781,0,null,"\ud81b\ude75"],[93782,0,null,"\ud81b\ude76"],[93783,0,null,"\ud81b\ude77"],[93784,0,null,"\ud81b\ude78"],[93785,0,null,"\ud81b\ude79"],[93786,0,null,"\ud81b\ude7a"],[93787,0,null,"\ud81b\ude7b"],[93788,0,null,"\ud81b\ude7c"],[93789,0,null,"\ud81b\ude7d"],[93790,0,null,"\ud81b\ude7e"],[93791,0,null,"\ud81b\ude7f"],[94192,6,null,null],[94193,6,null,null],[113822,1,null,null],[119134,0,"\ud834\udd57\ud834\udd65",null],[119135,0,"\ud834\udd58\ud834\udd65",null],[119136,0,"\ud834\udd58\ud834\udd65\ud834\udd6e",null],[119137,0,"\ud834\udd58\ud834\udd65\ud834\udd6f",null],[119138,0,"\ud834\udd58\ud834\udd65\ud834\udd70",null],[119139,0,"\ud834\udd58\ud834\udd65\ud834\udd71",null],[119140,0,"\ud834\udd58\ud834\udd65\ud834\udd72",null],[119141,216,null,null],[119142,216,null,null],[119143,1,null,null],[119144,1,null,null],[119145,1,null,null],[119149,226,null,null],[119150,216,null,null],[119151,216,null,null],[119152,216,null,null],[119153,216,null,null],[119154,216,null,null],[119163,220,null,null],[119164,220,null,null],[119165,220,null,null],[119166,220,null,null],[119167,220,null,null],[119168,220,null,null],[119169,220,null,null],[119170,220,null,null],[119173,230,null,null],[119174,230,null,null],[119175,230,null,null],[119176,230,null,null],[119177,230,null,null],[119178,220,null,null],[119179,220,null,null],[119210,230,null,null],[119211,230,null,null],[119212,230,null,null],[119213,230,null,null],[119227,0,"\ud834\uddb9\ud834\udd65",null],[119228,0,"\ud834\uddba\ud834\udd65",null],[119229,0,"\ud834\uddb9\ud834\udd65\ud834\udd6e",null],[119230,0,"\ud834\uddba\ud834\udd65\ud834\udd6e",null],[119231,0,"\ud834\uddb9\ud834\udd65\ud834\udd6f",null],[119232,0,"\ud834\uddba\ud834\udd65\ud834\udd6f",null],[119362,230,null,null],[119363,230,null,null],[119364,230,null,null],[122880,230,null,null],[122881,230,null,null],[122882,230,null,null],[122883,230,null,null],[122884,230,null,null],[122885,230,null,null],[122886,230,null,null],[122888,230,null,null],[122889,230,null,null],[122890,230,null,null],[122891,230,null,null],[122892,230,null,null],[122893,230,null,null],[122894,230,null,null],[122895,230,null,null],[122896,230,null,null],[122897,230,null,null],[122898,230,null,null],[122899,230,null,null],[122900,230,null,null],[122901,230,null,null],[122902,230,null,null],[122903,230,null,null],[122904,230,null,null],[122907,230,null,null],[122908,230,null,null],[122909,230,null,null],[122910,230,null,null],[122911,230,null,null],[122912,230,null,null],[122913,230,null,null],[122915,230,null,null],[122916,230,null,null],[122918,230,null,null],[122919,230,null,null],[122920,230,null,null],[122921,230,null,null],[122922,230,null,null],[123023,230,null,null],[123184,230,null,null],[123185,230,null,null],[123186,230,null,null],[123187,230,null,null],[123188,230,null,null],[123189,230,null,null],[123190,230,null,null],[123566,230,null,null],[123628,230,null,null],[123629,230,null,null],[123630,230,null,null],[123631,230,null,null],[124140,232,null,null],[124141,232,null,null],[124142,220,null,null],[124143,230,null,null],[125136,220,null,null],[125137,220,null,null],[125138,220,null,null],[125139,220,null,null],[125140,220,null,null],[125141,220,null,null],[125142,220,null,null],[125184,0,null,"\ud83a\udd22"],[125185,0,null,"\ud83a\udd23"],[125186,0,null,"\ud83a\udd24"],[125187,0,null,"\ud83a\udd25"],[125188,0,null,"\ud83a\udd26"],[125189,0,null,"\ud83a\udd27"],[125190,0,null,"\ud83a\udd28"],[125191,0,null,"\ud83a\udd29"],[125192,0,null,"\ud83a\udd2a"],[125193,0,null,"\ud83a\udd2b"],[125194,0,null,"\ud83a\udd2c"],[125195,0,null,"\ud83a\udd2d"],[125196,0,null,"\ud83a\udd2e"],[125197,0,null,"\ud83a\udd2f"],[125198,0,null,"\ud83a\udd30"],[125199,0,null,"\ud83a\udd31"],[125200,0,null,"\ud83a\udd32"],[125201,0,null,"\ud83a\udd33"],[125202,0,null,"\ud83a\udd34"],[125203,0,null,"\ud83a\udd35"],[125204,0,null,"\ud83a\udd36"],[125205,0,null,"\ud83a\udd37"],[125206,0,null,"\ud83a\udd38"],[125207,0,null,"\ud83a\udd39"],[125208,0,null,"\ud83a\udd3a"],[125209,0,null,"\ud83a\udd3b"],[125210,0,null,"\ud83a\udd3c"],[125211,0,null,"\ud83a\udd3d"],[125212,0,null,"\ud83a\udd3e"],[125213,0,null,"\ud83a\udd3f"],[125214,0,null,"\ud83a\udd40"],[125215,0,null,"\ud83a\udd41"],[125216,0,null,"\ud83a\udd42"],[125217,0,null,"\ud83a\udd43"],[125252,230,null,null],[125253,230,null,null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[125254,230,null,null],[125255,230,null,null],[125256,230,null,null],[125257,230,null,null],[125258,7,null,null],[194560,0,"\u4e3d",null],[194561,0,"\u4e38",null],[194562,0,"\u4e41",null],[194563,0,"\ud840\udd22",null],[194564,0,"\u4f60",null],[194565,0,"\u4fae",null],[194566,0,"\u4fbb",null],[194567,0,"\u5002",null],[194568,0,"\u507a",null],[194569,0,"\u5099",null],[194570,0,"\u50e7",null],[194571,0,"\u50cf",null],[194572,0,"\u349e",null],[194573,0,"\ud841\ude3a",null],[194574,0,"\u514d",null],[194575,0,"\u5154",null],[194576,0,"\u5164",null],[194577,0,"\u5177",null],[194578,0,"\ud841\udd1c",null],[194579,0,"\u34b9",null],[194580,0,"\u5167",null],[194581,0,"\u518d",null],[194582,0,"\ud841\udd4b",null],[194583,0,"\u5197",null],[194584,0,"\u51a4",null],[194585,0,"\u4ecc",null],[194586,0,"\u51ac",null],[194587,0,"\u51b5",null],[194588,0,"\ud864\udddf",null],[194589,0,"\u51f5",null],[194590,0,"\u5203",null],[194591,0,"\u34df",null],[194592,0,"\u523b",null],[194593,0,"\u5246",null],[194594,0,"\u5272",null],[194595,0,"\u5277",null],[194596,0,"\u3515",null],[194597,0,"\u52c7",null],[194598,0,"\u52c9",null],[194599,0,"\u52e4",null],[194600,0,"\u52fa",null],[194601,0,"\u5305",null],[194602,0,"\u5306",null],[194603,0,"\u5317",null],[194604,0,"\u5349",null],[194605,0,"\u5351",null],[194606,0,"\u535a",null],[194607,0,"\u5373",null],[194608,0,"\u537d",null],[194609,0,"\u537f",null],[194610,0,"\u537f",null],[194611,0,"\u537f",null],[194612,0,"\ud842\ude2c",null],[194613,0,"\u7070",null],[194614,0,"\u53ca",null],[194615,0,"\u53df",null],[194616,0,"\ud842\udf63",null],[194617,0,"\u53eb",null],[194618,0,"\u53f1",null],[194619,0,"\u5406",null],[194620,0,"\u549e",null],[194621,0,"\u5438",null],[194622,0,"\u5448",null],[194623,0,"\u5468",null],[194624,0,"\u54a2",null],[194625,0,"\u54f6",null],[194626,0,"\u5510",null],[194627,0,"\u5553",null],[194628,0,"\u5563",null],[194629,0,"\u5584",null],[194630,0,"\u5584",null],[194631,0,"\u5599",null],[194632,0,"\u55ab",null],[194633,0,"\u55b3",null],[194634,0,"\u55c2",null],[194635,0,"\u5716",null],[194636,0,"\u5606",null],[194637,0,"\u5717",null],[194638,0,"\u5651",null],[194639,0,"\u5674",null],[194640,0,"\u5207",null],[194641,0,"\u58ee",null],[194642,0,"\u57ce",null],[194643,0,"\u57f4",null],[194644,0,"\u580d",null],[194645,0,"\u578b",null],[194646,0,"\u5832",null],[194647,0,"\u5831",null],[194648,0,"\u58ac",null],[194649,0,"\ud845\udce4",null],[194650,0,"\u58f2",null],[194651,0,"\u58f7",null],[194652,0,"\u5906",null],[194653,0,"\u591a",null],[194654,0,"\u5922",null],[194655,0,"\u5962",null],[194656,0,"\ud845\udea8",null],[194657,0,"\ud845\udeea",null],[194658,0,"\u59ec",null],[194659,0,"\u5a1b",null],[194660,0,"\u5a27",null],[194661,0,"\u59d8",null],[194662,0,"\u5a66",null],[194663,0,"\u36ee",null],[194664,0,"\u36fc",null],[194665,0,"\u5b08",null],[194666,0,"\u5b3e",null],[194667,0,"\u5b3e",null],[194668,0,"\ud846\uddc8",null],[194669,0,"\u5bc3",null],[194670,0,"\u5bd8",null],[194671,0,"\u5be7",null],[194672,0,"\u5bf3",null],[194673,0,"\ud846\udf18",null],[194674,0,"\u5bff",null],[194675,0,"\u5c06",null],[194676,0,"\u5f53",null],[194677,0,"\u5c22",null],[194678,0,"\u3781",null],[194679,0,"\u5c60",null],[194680,0,"\u5c6e",null],[194681,0,"\u5cc0",null],[194682,0,"\u5c8d",null],[194683,0,"\ud847\udde4",null],[194684,0,"\u5d43",null],[194685,0,"\ud847\udde6",null],[194686,0,"\u5d6e",null],[194687,0,"\u5d6b",null],[194688,0,"\u5d7c",null],[194689,0,"\u5de1",null],[194690,0,"\u5de2",null],[194691,0,"\u382f",null],[194692,0,"\u5dfd",null],[194693,0,"\u5e28",null],[194694,0,"\u5e3d",null],[194695,0,"\u5e69",null],[194696,0,"\u3862",null],[194697,0,"\ud848\udd83",null],[194698,0,"\u387c",null],[194699,0,"\u5eb0",null],[194700,0,"\u5eb3",null],[194701,0,"\u5eb6",null],[194702,0,"\u5eca",null],[194703,0,"\ud868\udf92",null],[194704,0,"\u5efe",null],[194705,0,"\ud848\udf31",null],[194706,0,"\ud848\udf31",null],[194707,0,"\u8201",null],[194708,0,"\u5f22",null],[194709,0,"\u5f22",null],[194710,0,"\u38c7",null],[194711,0,"\ud84c\udeb8",null],[194712,0,"\ud858\uddda",null],[194713,0,"\u5f62",null],[194714,0,"\u5f6b",null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[194715,0,"\u38e3",null],[194716,0,"\u5f9a",null],[194717,0,"\u5fcd",null],[194718,0,"\u5fd7",null],[194719,0,"\u5ff9",null],[194720,0,"\u6081",null],[194721,0,"\u393a",null],[194722,0,"\u391c",null],[194723,0,"\u6094",null],[194724,0,"\ud849\uded4",null],[194725,0,"\u60c7",null],[194726,0,"\u6148",null],[194727,0,"\u614c",null],[194728,0,"\u614e",null],[194729,0,"\u614c",null],[194730,0,"\u617a",null],[194731,0,"\u618e",null],[194732,0,"\u61b2",null],[194733,0,"\u61a4",null],[194734,0,"\u61af",null],[194735,0,"\u61de",null],[194736,0,"\u61f2",null],[194737,0,"\u61f6",null],[194738,0,"\u6210",null],[194739,0,"\u621b",null],[194740,0,"\u625d",null],[194741,0,"\u62b1",null],[194742,0,"\u62d4",null],[194743,0,"\u6350",null],[194744,0,"\ud84a\udf0c",null],[194745,0,"\u633d",null],[194746,0,"\u62fc",null],[194747,0,"\u6368",null],[194748,0,"\u6383",null],[194749,0,"\u63e4",null],[194750,0,"\ud84a\udff1",null],[194751,0,"\u6422",null],[194752,0,"\u63c5",null],[194753,0,"\u63a9",null],[194754,0,"\u3a2e",null],[194755,0,"\u6469",null],[194756,0,"\u647e",null],[194757,0,"\u649d",null],[194758,0,"\u6477",null],[194759,0,"\u3a6c",null],[194760,0,"\u654f",null],[194761,0,"\u656c",null],[194762,0,"\ud84c\udc0a",null],[194763,0,"\u65e3",null],[194764,0,"\u66f8",null],[194765,0,"\u6649",null],[194766,0,"\u3b19",null],[194767,0,"\u6691",null],[194768,0,"\u3b08",null],[194769,0,"\u3ae4",null],[194770,0,"\u5192",null],[194771,0,"\u5195",null],[194772,0,"\u6700",null],[194773,0,"\u669c",null],[194774,0,"\u80ad",null],[194775,0,"\u43d9",null],[194776,0,"\u6717",null],[194777,0,"\u671b",null],[194778,0,"\u6721",null],[194779,0,"\u675e",null],[194780,0,"\u6753",null],[194781,0,"\ud84c\udfc3",null],[194782,0,"\u3b49",null],[194783,0,"\u67fa",null],[194784,0,"\u6785",null],[194785,0,"\u6852",null],[194786,0,"\u6885",null],[194787,0,"\ud84d\udc6d",null],[194788,0,"\u688e",null],[194789,0,"\u681f",null],[194790,0,"\u6914",null],[194791,0,"\u3b9d",null],[194792,0,"\u6942",null],[194793,0,"\u69a3",null],[194794,0,"\u69ea",null],[194795,0,"\u6aa8",null],[194796,0,"\ud84d\udea3",null],[194797,0,"\u6adb",null],[194798,0,"\u3c18",null],[194799,0,"\u6b21",null],[194800,0,"\ud84e\udca7",null],[194801,0,"\u6b54",null],[194802,0,"\u3c4e",null],[194803,0,"\u6b72",null],[194804,0,"\u6b9f",null],[194805,0,"\u6bba",null],[194806,0,"\u6bbb",null],[194807,0,"\ud84e\ude8d",null],[194808,0,"\ud847\udd0b",null],[194809,0,"\ud84e\udefa",null],[194810,0,"\u6c4e",null],[194811,0,"\ud84f\udcbc",null],[194812,0,"\u6cbf",null],[194813,0,"\u6ccd",null],[194814,0,"\u6c67",null],[194815,0,"\u6d16",null],[194816,0,"\u6d3e",null],[194817,0,"\u6d77",null],[194818,0,"\u6d41",null],[194819,0,"\u6d69",null],[194820,0,"\u6d78",null],[194821,0,"\u6d85",null],[194822,0,"\ud84f\udd1e",null],[194823,0,"\u6d34",null],[194824,0,"\u6e2f",null],[194825,0,"\u6e6e",null],[194826,0,"\u3d33",null],[194827,0,"\u6ecb",null],[194828,0,"\u6ec7",null],[194829,0,"\ud84f\uded1",null],[194830,0,"\u6df9",null],[194831,0,"\u6f6e",null],[194832,0,"\ud84f\udf5e",null],[194833,0,"\ud84f\udf8e",null],[194834,0,"\u6fc6",null],[194835,0,"\u7039",null],[194836,0,"\u701e",null],[194837,0,"\u701b",null],[194838,0,"\u3d96",null],[194839,0,"\u704a",null],[194840,0,"\u707d",null],[194841,0,"\u7077",null],[194842,0,"\u70ad",null],[194843,0,"\ud841\udd25",null],[194844,0,"\u7145",null],[194845,0,"\ud850\ude63",null],[194846,0,"\u719c",null],[194847,0,"\ud850\udfab",null],[194848,0,"\u7228",null],[194849,0,"\u7235",null],[194850,0,"\u7250",null],[194851,0,"\ud851\ude08",null],[194852,0,"\u7280",null],[194853,0,"\u7295",null],[194854,0,"\ud851\udf35",null],[194855,0,"\ud852\udc14",null],[194856,0,"\u737a",null],[194857,0,"\u738b",null],[194858,0,"\u3eac",null],[194859,0,"\u73a5",null],[194860,0,"\u3eb8",null],[194861,0,"\u3eb8",null],[194862,0,"\u7447",null],[194863,0,"\u745c",null],[194864,0,"\u7471",null],[194865,0,"\u7485",null],[194866,0,"\u74ca",null],[194867,0,"\u3f1b",null],[194868,0,"\u7524",null],[194869,0,"\ud853\udc36",null],[194870,0,"\u753e",null],[194871,0,"\ud853\udc92",null],[194872,0,"\u7570",null],[194873,0,"\ud848\udd9f",null],[194874,0,"\u7610",null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[194875,0,"\ud853\udfa1",null],[194876,0,"\ud853\udfb8",null],[194877,0,"\ud854\udc44",null],[194878,0,"\u3ffc",null],[194879,0,"\u4008",null],[194880,0,"\u76f4",null],[194881,0,"\ud854\udcf3",null],[194882,0,"\ud854\udcf2",null],[194883,0,"\ud854\udd19",null],[194884,0,"\ud854\udd33",null],[194885,0,"\u771e",null],[194886,0,"\u771f",null],[194887,0,"\u771f",null],[194888,0,"\u774a",null],[194889,0,"\u4039",null],[194890,0,"\u778b",null],[194891,0,"\u4046",null],[194892,0,"\u4096",null],[194893,0,"\ud855\udc1d",null],[194894,0,"\u784e",null],[194895,0,"\u788c",null],[194896,0,"\u78cc",null],[194897,0,"\u40e3",null],[194898,0,"\ud855\ude26",null],[194899,0,"\u7956",null],[194900,0,"\ud855\ude9a",null],[194901,0,"\ud855\udec5",null],[194902,0,"\u798f",null],[194903,0,"\u79eb",null],[194904,0,"\u412f",null],[194905,0,"\u7a40",null],[194906,0,"\u7a4a",null],[194907,0,"\u7a4f",null],[194908,0,"\ud856\udd7c",null],[194909,0,"\ud856\udea7",null],[194910,0,"\ud856\udea7",null],[194911,0,"\u7aee",null],[194912,0,"\u4202",null],[194913,0,"\ud856\udfab",null],[194914,0,"\u7bc6",null],[194915,0,"\u7bc9",null],[194916,0,"\u4227",null],[194917,0,"\ud857\udc80",null],[194918,0,"\u7cd2",null],[194919,0,"\u42a0",null],[194920,0,"\u7ce8",null],[194921,0,"\u7ce3",null],[194922,0,"\u7d00",null],[194923,0,"\ud857\udf86",null],[194924,0,"\u7d63",null],[194925,0,"\u4301",null],[194926,0,"\u7dc7",null],[194927,0,"\u7e02",null],[194928,0,"\u7e45",null],[194929,0,"\u4334",null],[194930,0,"\ud858\ude28",null],[194931,0,"\ud858\ude47",null],[194932,0,"\u4359",null],[194933,0,"\ud858\uded9",null],[194934,0,"\u7f7a",null],[194935,0,"\ud858\udf3e",null],[194936,0,"\u7f95",null],[194937,0,"\u7ffa",null],[194938,0,"\u8005",null],[194939,0,"\ud859\udcda",null],[194940,0,"\ud859\udd23",null],[194941,0,"\u8060",null],[194942,0,"\ud859\udda8",null],[194943,0,"\u8070",null],[194944,0,"\ud84c\udf5f",null],[194945,0,"\u43d5",null],[194946,0,"\u80b2",null],[194947,0,"\u8103",null],[194948,0,"\u440b",null],[194949,0,"\u813e",null],[194950,0,"\u5ab5",null],[194951,0,"\ud859\udfa7",null],[194952,0,"\ud859\udfb5",null],[194953,0,"\ud84c\udf93",null],[194954,0,"\ud84c\udf9c",null],[194955,0,"\u8201",null],[194956,0,"\u8204",null],[194957,0,"\u8f9e",null],[194958,0,"\u446b",null],[194959,0,"\u8291",null],[194960,0,"\u828b",null],[194961,0,"\u829d",null],[194962,0,"\u52b3",null],[194963,0,"\u82b1",null],[194964,0,"\u82b3",null],[194965,0,"\u82bd",null],[194966,0,"\u82e6",null],[194967,0,"\ud85a\udf3c",null],[194968,0,"\u82e5",null],[194969,0,"\u831d",null],[194970,0,"\u8363",null],[194971,0,"\u83ad",null],[194972,0,"\u8323",null],[194973,0,"\u83bd",null],[194974,0,"\u83e7",null],[194975,0,"\u8457",null],[194976,0,"\u8353",null],[194977,0,"\u83ca",null],[194978,0,"\u83cc",null],[194979,0,"\u83dc",null],[194980,0,"\ud85b\udc36",null],[194981,0,"\ud85b\udd6b",null],[194982,0,"\ud85b\udcd5",null],[194983,0,"\u452b",null],[194984,0,"\u84f1",null],[194985,0,"\u84f3",null],[194986,0,"\u8516",null],[194987,0,"\ud85c\udfca",null],[194988,0,"\u8564",null],[194989,0,"\ud85b\udf2c",null],[194990,0,"\u455d",null],[194991,0,"\u4561",null],[194992,0,"\ud85b\udfb1",null],[194993,0,"\ud85c\udcd2",null],[194994,0,"\u456b",null],[194995,0,"\u8650",null],[194996,0,"\u865c",null],[194997,0,"\u8667",null],[194998,0,"\u8669",null],[194999,0,"\u86a9",null],[195000,0,"\u8688",null],[195001,0,"\u870e",null],[195002,0,"\u86e2",null],[195003,0,"\u8779",null],[195004,0,"\u8728",null],[195005,0,"\u876b",null],[195006,0,"\u8786",null],[195007,0,"\u45d7",null],[195008,0,"\u87e1",null],[195009,0,"\u8801",null],[195010,0,"\u45f9",null],[195011,0,"\u8860",null],[195012,0,"\u8863",null],[195013,0,"\ud85d\ude67",null],[195014,0,"\u88d7",null],[195015,0,"\u88de",null],[195016,0,"\u4635",null],[195017,0,"\u88fa",null],[195018,0,"\u34bb",null],[195019,0,"\ud85e\udcae",null],[195020,0,"\ud85e\udd66",null],[195021,0,"\u46be",null],[195022,0,"\u46c7",null],[195023,0,"\u8aa0",null],[195024,0,"\u8aed",null],[195025,0,"\u8b8a",null],[195026,0,"\u8c55",null],[195027,0,"\ud85f\udca8",null],[195028,0,"\u8cab",null],[195029,0,"\u8cc1",null],[195030,0,"\u8d1b",null],[195031,0,"\u8d77",null],[195032,0,"\ud85f\udf2f",null],[195033,0,"\ud842\udc04",null],[195034,0,"\u8dcb",null]]');
INSERT INTO _unicode_designations SELECT value->>0,value->>1,value->>2,value->>3 FROM json_each('[[195035,0,"\u8dbc",null],[195036,0,"\u8df0",null],[195037,0,"\ud842\udcde",null],[195038,0,"\u8ed4",null],[195039,0,"\u8f38",null],[195040,0,"\ud861\uddd2",null],[195041,0,"\ud861\udded",null],[195042,0,"\u9094",null],[195043,0,"\u90f1",null],[195044,0,"\u9111",null],[195045,0,"\ud861\udf2e",null],[195046,0,"\u911b",null],[195047,0,"\u9238",null],[195048,0,"\u92d7",null],[195049,0,"\u92d8",null],[195050,0,"\u927c",null],[195051,0,"\u93f9",null],[195052,0,"\u9415",null],[195053,0,"\ud862\udffa",null],[195054,0,"\u958b",null],[195055,0,"\u4995",null],[195056,0,"\u95b7",null],[195057,0,"\ud863\udd77",null],[195058,0,"\u49e6",null],[195059,0,"\u96c3",null],[195060,0,"\u5db2",null],[195061,0,"\u9723",null],[195062,0,"\ud864\udd45",null],[195063,0,"\ud864\ude1a",null],[195064,0,"\u4a6e",null],[195065,0,"\u4a76",null],[195066,0,"\u97e0",null],[195067,0,"\ud865\udc0a",null],[195068,0,"\u4ab2",null],[195069,0,"\ud865\udc96",null],[195070,0,"\u980b",null],[195071,0,"\u980b",null],[195072,0,"\u9829",null],[195073,0,"\ud865\uddb6",null],[195074,0,"\u98e2",null],[195075,0,"\u4b33",null],[195076,0,"\u9929",null],[195077,0,"\u99a7",null],[195078,0,"\u99c2",null],[195079,0,"\u99fe",null],[195080,0,"\u4bce",null],[195081,0,"\ud866\udf30",null],[195082,0,"\u9b12",null],[195083,0,"\u9c40",null],[195084,0,"\u9cfd",null],[195085,0,"\u4cce",null],[195086,0,"\u4ced",null],[195087,0,"\u9d67",null],[195088,0,"\ud868\udcce",null],[195089,0,"\u4cf8",null],[195090,0,"\ud868\udd05",null],[195091,0,"\ud868\ude0e",null],[195092,0,"\ud868\ude91",null],[195093,0,"\u9ebb",null],[195094,0,"\u4d56",null],[195095,0,"\u9ef9",null],[195096,0,"\u9efe",null],[195097,0,"\u9f05",null],[195098,0,"\u9f0f",null],[195099,0,"\u9f16",null],[195100,0,"\u9f3b",null],[195101,0,"\ud869\ude00",null]]');
INSERT INTO _unicode_compositions SELECT value->>0,value->>1,value->>2 FROM json_each('[["A","\u0300","\u00c0"],["A","\u0301","\u00c1"],["A","\u0302","\u00c2"],["A","\u0303","\u00c3"],["A","\u0308","\u00c4"],["A","\u030a","\u00c5"],["C","\u0327","\u00c7"],["E","\u0300","\u00c8"],["E","\u0301","\u00c9"],["E","\u0302","\u00ca"],["E","\u0308","\u00cb"],["I","\u0300","\u00cc"],["I","\u0301","\u00cd"],["I","\u0302","\u00ce"],["I","\u0308","\u00cf"],["N","\u0303","\u00d1"],["O","\u0300","\u00d2"],["O","\u0301","\u00d3"],["O","\u0302","\u00d4"],["O","\u0303","\u00d5"],["O","\u0308","\u00d6"],["U","\u0300","\u00d9"],["U","\u0301","\u00da"],["U","\u0302","\u00db"],["U","\u0308","\u00dc"],["Y","\u0301","\u00dd"],["a","\u0300","\u00e0"],["a","\u0301","\u00e1"],["a","\u0302","\u00e2"],["a","\u0303","\u00e3"],["a","\u0308","\u00e4"],["a","\u030a","\u00e5"],["c","\u0327","\u00e7"],["e","\u0300","\u00e8"],["e","\u0301","\u00e9"],["e","\u0302","\u00ea"],["e","\u0308","\u00eb"],["i","\u0300","\u00ec"],["i","\u0301","\u00ed"],["i","\u0302","\u00ee"],["i","\u0308","\u00ef"],["n","\u0303","\u00f1"],["o","\u0300","\u00f2"],["o","\u0301","\u00f3"],["o","\u0302","\u00f4"],["o","\u0303","\u00f5"],["o","\u0308","\u00f6"],["u","\u0300","\u00f9"],["u","\u0301","\u00fa"],["u","\u0302","\u00fb"],["u","\u0308","\u00fc"],["y","\u0301","\u00fd"],["y","\u0308","\u00ff"],["A","\u0304","\u0100"],["a","\u0304","\u0101"],["A","\u0306","\u0102"],["a","\u0306","\u0103"],["A","\u0328","\u0104"],["a","\u0328","\u0105"],["C","\u0301","\u0106"],["c","\u0301","\u0107"],["C","\u0302","\u0108"],["c","\u0302","\u0109"],["C","\u0307","\u010a"],["c","\u0307","\u010b"],["C","\u030c","\u010c"],["c","\u030c","\u010d"],["D","\u030c","\u010e"],["d","\u030c","\u010f"],["E","\u0304","\u0112"],["e","\u0304","\u0113"],["E","\u0306","\u0114"],["e","\u0306","\u0115"],["E","\u0307","\u0116"],["e","\u0307","\u0117"],["E","\u0328","\u0118"],["e","\u0328","\u0119"],["E","\u030c","\u011a"],["e","\u030c","\u011b"],["G","\u0302","\u011c"],["g","\u0302","\u011d"],["G","\u0306","\u011e"],["g","\u0306","\u011f"],["G","\u0307","\u0120"],["g","\u0307","\u0121"],["G","\u0327","\u0122"],["g","\u0327","\u0123"],["H","\u0302","\u0124"],["h","\u0302","\u0125"],["I","\u0303","\u0128"],["i","\u0303","\u0129"],["I","\u0304","\u012a"],["i","\u0304","\u012b"],["I","\u0306","\u012c"],["i","\u0306","\u012d"],["I","\u0328","\u012e"],["i","\u0328","\u012f"],["I","\u0307","\u0130"],["J","\u0302","\u0134"],["j","\u0302","\u0135"],["K","\u0327","\u0136"],["k","\u0327","\u0137"],["L","\u0301","\u0139"],["l","\u0301","\u013a"],["L","\u0327","\u013b"],["l","\u0327","\u013c"],["L","\u030c","\u013d"],["l","\u030c","\u013e"],["N","\u0301","\u0143"],["n","\u0301","\u0144"],["N","\u0327","\u0145"],["n","\u0327","\u0146"],["N","\u030c","\u0147"],["n","\u030c","\u0148"],["O","\u0304","\u014c"],["o","\u0304","\u014d"],["O","\u0306","\u014e"],["o","\u0306","\u014f"],["O","\u030b","\u0150"],["o","\u030b","\u0151"],["R","\u0301","\u0154"],["r","\u0301","\u0155"],["R","\u0327","\u0156"],["r","\u0327","\u0157"],["R","\u030c","\u0158"],["r","\u030c","\u0159"],["S","\u0301","\u015a"],["s","\u0301","\u015b"],["S","\u0302","\u015c"],["s","\u0302","\u015d"],["S","\u0327","\u015e"],["s","\u0327","\u015f"],["S","\u030c","\u0160"],["s","\u030c","\u0161"],["T","\u0327","\u0162"],["t","\u0327","\u0163"],["T","\u030c","\u0164"],["t","\u030c","\u0165"],["U","\u0303","\u0168"],["u","\u0303","\u0169"],["U","\u0304","\u016a"],["u","\u0304","\u016b"],["U","\u0306","\u016c"],["u","\u0306","\u016d"],["U","\u030a","\u016e"],["u","\u030a","\u016f"],["U","\u030b","\u0170"],["u","\u030b","\u0171"],["U","\u0328","\u0172"],["u","\u0328","\u0173"],["W","\u0302","\u0174"],["w","\u0302","\u0175"],["Y","\u0302","\u0176"],["y","\u0302","\u0177"],["Y","\u0308","\u0178"],["Z","\u0301","\u0179"],["z","\u0301","\u017a"],["Z","\u0307","\u017b"],["z","\u0307","\u017c"],["Z","\u030c","\u017d"]]');
INSERT INTO _unicode_compositions SELECT value->>0,value->>1,value->>2 FROM json_each('[["z","\u030c","\u017e"],["O","\u031b","\u01a0"],["o","\u031b","\u01a1"],["U","\u031b","\u01af"],["u","\u031b","\u01b0"],["A","\u030c","\u01cd"],["a","\u030c","\u01ce"],["I","\u030c","\u01cf"],["i","\u030c","\u01d0"],["O","\u030c","\u01d1"],["o","\u030c","\u01d2"],["U","\u030c","\u01d3"],["u","\u030c","\u01d4"],["\u00dc","\u0304","\u01d5"],["\u00fc","\u0304","\u01d6"],["\u00dc","\u0301","\u01d7"],["\u00fc","\u0301","\u01d8"],["\u00dc","\u030c","\u01d9"],["\u00fc","\u030c","\u01da"],["\u00dc","\u0300","\u01db"],["\u00fc","\u0300","\u01dc"],["\u00c4","\u0304","\u01de"],["\u00e4","\u0304","\u01df"],["\u0226","\u0304","\u01e0"],["\u0227","\u0304","\u01e1"],["\u00c6","\u0304","\u01e2"],["\u00e6","\u0304","\u01e3"],["G","\u030c","\u01e6"],["g","\u030c","\u01e7"],["K","\u030c","\u01e8"],["k","\u030c","\u01e9"],["O","\u0328","\u01ea"],["o","\u0328","\u01eb"],["\u01ea","\u0304","\u01ec"],["\u01eb","\u0304","\u01ed"],["\u01b7","\u030c","\u01ee"],["\u0292","\u030c","\u01ef"],["j","\u030c","\u01f0"],["G","\u0301","\u01f4"],["g","\u0301","\u01f5"],["N","\u0300","\u01f8"],["n","\u0300","\u01f9"],["\u00c5","\u0301","\u01fa"],["\u00e5","\u0301","\u01fb"],["\u00c6","\u0301","\u01fc"],["\u00e6","\u0301","\u01fd"],["\u00d8","\u0301","\u01fe"],["\u00f8","\u0301","\u01ff"],["A","\u030f","\u0200"],["a","\u030f","\u0201"],["A","\u0311","\u0202"],["a","\u0311","\u0203"],["E","\u030f","\u0204"],["e","\u030f","\u0205"],["E","\u0311","\u0206"],["e","\u0311","\u0207"],["I","\u030f","\u0208"],["i","\u030f","\u0209"],["I","\u0311","\u020a"],["i","\u0311","\u020b"],["O","\u030f","\u020c"],["o","\u030f","\u020d"],["O","\u0311","\u020e"],["o","\u0311","\u020f"],["R","\u030f","\u0210"],["r","\u030f","\u0211"],["R","\u0311","\u0212"],["r","\u0311","\u0213"],["U","\u030f","\u0214"],["u","\u030f","\u0215"],["U","\u0311","\u0216"],["u","\u0311","\u0217"],["S","\u0326","\u0218"],["s","\u0326","\u0219"],["T","\u0326","\u021a"],["t","\u0326","\u021b"],["H","\u030c","\u021e"],["h","\u030c","\u021f"],["A","\u0307","\u0226"],["a","\u0307","\u0227"],["E","\u0327","\u0228"],["e","\u0327","\u0229"],["\u00d6","\u0304","\u022a"],["\u00f6","\u0304","\u022b"],["\u00d5","\u0304","\u022c"],["\u00f5","\u0304","\u022d"],["O","\u0307","\u022e"],["o","\u0307","\u022f"],["\u022e","\u0304","\u0230"],["\u022f","\u0304","\u0231"],["Y","\u0304","\u0232"],["y","\u0304","\u0233"],["\u00a8","\u0301","\u0385"],["\u0391","\u0301","\u0386"],["\u0395","\u0301","\u0388"],["\u0397","\u0301","\u0389"],["\u0399","\u0301","\u038a"],["\u039f","\u0301","\u038c"],["\u03a5","\u0301","\u038e"],["\u03a9","\u0301","\u038f"],["\u03ca","\u0301","\u0390"],["\u0399","\u0308","\u03aa"],["\u03a5","\u0308","\u03ab"],["\u03b1","\u0301","\u03ac"],["\u03b5","\u0301","\u03ad"],["\u03b7","\u0301","\u03ae"],["\u03b9","\u0301","\u03af"],["\u03cb","\u0301","\u03b0"],["\u03b9","\u0308","\u03ca"],["\u03c5","\u0308","\u03cb"],["\u03bf","\u0301","\u03cc"],["\u03c5","\u0301","\u03cd"],["\u03c9","\u0301","\u03ce"],["\u03d2","\u0301","\u03d3"],["\u03d2","\u0308","\u03d4"],["\u0415","\u0300","\u0400"],["\u0415","\u0308","\u0401"],["\u0413","\u0301","\u0403"],["\u0406","\u0308","\u0407"],["\u041a","\u0301","\u040c"],["\u0418","\u0300","\u040d"],["\u0423","\u0306","\u040e"],["\u0418","\u0306","\u0419"],["\u0438","\u0306","\u0439"],["\u0435","\u0300","\u0450"],["\u0435","\u0308","\u0451"],["\u0433","\u0301","\u0453"],["\u0456","\u0308","\u0457"],["\u043a","\u0301","\u045c"],["\u0438","\u0300","\u045d"],["\u0443","\u0306","\u045e"],["\u0474","\u030f","\u0476"],["\u0475","\u030f","\u0477"],["\u0416","\u0306","\u04c1"],["\u0436","\u0306","\u04c2"],["\u0410","\u0306","\u04d0"],["\u0430","\u0306","\u04d1"],["\u0410","\u0308","\u04d2"],["\u0430","\u0308","\u04d3"],["\u0415","\u0306","\u04d6"],["\u0435","\u0306","\u04d7"],["\u04d8","\u0308","\u04da"],["\u04d9","\u0308","\u04db"],["\u0416","\u0308","\u04dc"],["\u0436","\u0308","\u04dd"],["\u0417","\u0308","\u04de"],["\u0437","\u0308","\u04df"],["\u0418","\u0304","\u04e2"],["\u0438","\u0304","\u04e3"],["\u0418","\u0308","\u04e4"],["\u0438","\u0308","\u04e5"],["\u041e","\u0308","\u04e6"],["\u043e","\u0308","\u04e7"],["\u04e8","\u0308","\u04ea"],["\u04e9","\u0308","\u04eb"],["\u042d","\u0308","\u04ec"],["\u044d","\u0308","\u04ed"],["\u0423","\u0304","\u04ee"],["\u0443","\u0304","\u04ef"],["\u0423","\u0308","\u04f0"]]');
INSERT INTO _unicode_compositions SELECT value->>0,value->>1,value->>2 FROM json_each('[["\u0443","\u0308","\u04f1"],["\u0423","\u030b","\u04f2"],["\u0443","\u030b","\u04f3"],["\u0427","\u0308","\u04f4"],["\u0447","\u0308","\u04f5"],["\u042b","\u0308","\u04f8"],["\u044b","\u0308","\u04f9"],["\u0627","\u0653","\u0622"],["\u0627","\u0654","\u0623"],["\u0648","\u0654","\u0624"],["\u0627","\u0655","\u0625"],["\u064a","\u0654","\u0626"],["\u06d5","\u0654","\u06c0"],["\u06c1","\u0654","\u06c2"],["\u06d2","\u0654","\u06d3"],["\u0928","\u093c","\u0929"],["\u0930","\u093c","\u0931"],["\u0933","\u093c","\u0934"],["\u09c7","\u09be","\u09cb"],["\u09c7","\u09d7","\u09cc"],["\u0b47","\u0b56","\u0b48"],["\u0b47","\u0b3e","\u0b4b"],["\u0b47","\u0b57","\u0b4c"],["\u0b92","\u0bd7","\u0b94"],["\u0bc6","\u0bbe","\u0bca"],["\u0bc7","\u0bbe","\u0bcb"],["\u0bc6","\u0bd7","\u0bcc"],["\u0c46","\u0c56","\u0c48"],["\u0cbf","\u0cd5","\u0cc0"],["\u0cc6","\u0cd5","\u0cc7"],["\u0cc6","\u0cd6","\u0cc8"],["\u0cc6","\u0cc2","\u0cca"],["\u0cca","\u0cd5","\u0ccb"],["\u0d46","\u0d3e","\u0d4a"],["\u0d47","\u0d3e","\u0d4b"],["\u0d46","\u0d57","\u0d4c"],["\u0dd9","\u0dca","\u0dda"],["\u0dd9","\u0dcf","\u0ddc"],["\u0ddc","\u0dca","\u0ddd"],["\u0dd9","\u0ddf","\u0dde"],["\u1025","\u102e","\u1026"],["\u1b05","\u1b35","\u1b06"],["\u1b07","\u1b35","\u1b08"],["\u1b09","\u1b35","\u1b0a"],["\u1b0b","\u1b35","\u1b0c"],["\u1b0d","\u1b35","\u1b0e"],["\u1b11","\u1b35","\u1b12"],["\u1b3a","\u1b35","\u1b3b"],["\u1b3c","\u1b35","\u1b3d"],["\u1b3e","\u1b35","\u1b40"],["\u1b3f","\u1b35","\u1b41"],["\u1b42","\u1b35","\u1b43"],["A","\u0325","\u1e00"],["a","\u0325","\u1e01"],["B","\u0307","\u1e02"],["b","\u0307","\u1e03"],["B","\u0323","\u1e04"],["b","\u0323","\u1e05"],["B","\u0331","\u1e06"],["b","\u0331","\u1e07"],["\u00c7","\u0301","\u1e08"],["\u00e7","\u0301","\u1e09"],["D","\u0307","\u1e0a"],["d","\u0307","\u1e0b"],["D","\u0323","\u1e0c"],["d","\u0323","\u1e0d"],["D","\u0331","\u1e0e"],["d","\u0331","\u1e0f"],["D","\u0327","\u1e10"],["d","\u0327","\u1e11"],["D","\u032d","\u1e12"],["d","\u032d","\u1e13"],["\u0112","\u0300","\u1e14"],["\u0113","\u0300","\u1e15"],["\u0112","\u0301","\u1e16"],["\u0113","\u0301","\u1e17"],["E","\u032d","\u1e18"],["e","\u032d","\u1e19"],["E","\u0330","\u1e1a"],["e","\u0330","\u1e1b"],["\u0228","\u0306","\u1e1c"],["\u0229","\u0306","\u1e1d"],["F","\u0307","\u1e1e"],["f","\u0307","\u1e1f"],["G","\u0304","\u1e20"],["g","\u0304","\u1e21"],["H","\u0307","\u1e22"],["h","\u0307","\u1e23"],["H","\u0323","\u1e24"],["h","\u0323","\u1e25"],["H","\u0308","\u1e26"],["h","\u0308","\u1e27"],["H","\u0327","\u1e28"],["h","\u0327","\u1e29"],["H","\u032e","\u1e2a"],["h","\u032e","\u1e2b"],["I","\u0330","\u1e2c"],["i","\u0330","\u1e2d"],["\u00cf","\u0301","\u1e2e"],["\u00ef","\u0301","\u1e2f"],["K","\u0301","\u1e30"],["k","\u0301","\u1e31"],["K","\u0323","\u1e32"],["k","\u0323","\u1e33"],["K","\u0331","\u1e34"],["k","\u0331","\u1e35"],["L","\u0323","\u1e36"],["l","\u0323","\u1e37"],["\u1e36","\u0304","\u1e38"],["\u1e37","\u0304","\u1e39"],["L","\u0331","\u1e3a"],["l","\u0331","\u1e3b"],["L","\u032d","\u1e3c"],["l","\u032d","\u1e3d"],["M","\u0301","\u1e3e"],["m","\u0301","\u1e3f"],["M","\u0307","\u1e40"],["m","\u0307","\u1e41"],["M","\u0323","\u1e42"],["m","\u0323","\u1e43"],["N","\u0307","\u1e44"],["n","\u0307","\u1e45"],["N","\u0323","\u1e46"],["n","\u0323","\u1e47"],["N","\u0331","\u1e48"],["n","\u0331","\u1e49"],["N","\u032d","\u1e4a"],["n","\u032d","\u1e4b"],["\u00d5","\u0301","\u1e4c"],["\u00f5","\u0301","\u1e4d"],["\u00d5","\u0308","\u1e4e"],["\u00f5","\u0308","\u1e4f"],["\u014c","\u0300","\u1e50"],["\u014d","\u0300","\u1e51"],["\u014c","\u0301","\u1e52"],["\u014d","\u0301","\u1e53"],["P","\u0301","\u1e54"],["p","\u0301","\u1e55"],["P","\u0307","\u1e56"],["p","\u0307","\u1e57"],["R","\u0307","\u1e58"],["r","\u0307","\u1e59"],["R","\u0323","\u1e5a"],["r","\u0323","\u1e5b"],["\u1e5a","\u0304","\u1e5c"],["\u1e5b","\u0304","\u1e5d"],["R","\u0331","\u1e5e"],["r","\u0331","\u1e5f"],["S","\u0307","\u1e60"],["s","\u0307","\u1e61"],["S","\u0323","\u1e62"],["s","\u0323","\u1e63"],["\u015a","\u0307","\u1e64"],["\u015b","\u0307","\u1e65"],["\u0160","\u0307","\u1e66"],["\u0161","\u0307","\u1e67"],["\u1e62","\u0307","\u1e68"],["\u1e63","\u0307","\u1e69"],["T","\u0307","\u1e6a"],["t","\u0307","\u1e6b"]]');
INSERT INTO _unicode_compositions SELECT value->>0,value->>1,value->>2 FROM json_each('[["T","\u0323","\u1e6c"],["t","\u0323","\u1e6d"],["T","\u0331","\u1e6e"],["t","\u0331","\u1e6f"],["T","\u032d","\u1e70"],["t","\u032d","\u1e71"],["U","\u0324","\u1e72"],["u","\u0324","\u1e73"],["U","\u0330","\u1e74"],["u","\u0330","\u1e75"],["U","\u032d","\u1e76"],["u","\u032d","\u1e77"],["\u0168","\u0301","\u1e78"],["\u0169","\u0301","\u1e79"],["\u016a","\u0308","\u1e7a"],["\u016b","\u0308","\u1e7b"],["V","\u0303","\u1e7c"],["v","\u0303","\u1e7d"],["V","\u0323","\u1e7e"],["v","\u0323","\u1e7f"],["W","\u0300","\u1e80"],["w","\u0300","\u1e81"],["W","\u0301","\u1e82"],["w","\u0301","\u1e83"],["W","\u0308","\u1e84"],["w","\u0308","\u1e85"],["W","\u0307","\u1e86"],["w","\u0307","\u1e87"],["W","\u0323","\u1e88"],["w","\u0323","\u1e89"],["X","\u0307","\u1e8a"],["x","\u0307","\u1e8b"],["X","\u0308","\u1e8c"],["x","\u0308","\u1e8d"],["Y","\u0307","\u1e8e"],["y","\u0307","\u1e8f"],["Z","\u0302","\u1e90"],["z","\u0302","\u1e91"],["Z","\u0323","\u1e92"],["z","\u0323","\u1e93"],["Z","\u0331","\u1e94"],["z","\u0331","\u1e95"],["h","\u0331","\u1e96"],["t","\u0308","\u1e97"],["w","\u030a","\u1e98"],["y","\u030a","\u1e99"],["\u017f","\u0307","\u1e9b"],["A","\u0323","\u1ea0"],["a","\u0323","\u1ea1"],["A","\u0309","\u1ea2"],["a","\u0309","\u1ea3"],["\u00c2","\u0301","\u1ea4"],["\u00e2","\u0301","\u1ea5"],["\u00c2","\u0300","\u1ea6"],["\u00e2","\u0300","\u1ea7"],["\u00c2","\u0309","\u1ea8"],["\u00e2","\u0309","\u1ea9"],["\u00c2","\u0303","\u1eaa"],["\u00e2","\u0303","\u1eab"],["\u1ea0","\u0302","\u1eac"],["\u1ea1","\u0302","\u1ead"],["\u0102","\u0301","\u1eae"],["\u0103","\u0301","\u1eaf"],["\u0102","\u0300","\u1eb0"],["\u0103","\u0300","\u1eb1"],["\u0102","\u0309","\u1eb2"],["\u0103","\u0309","\u1eb3"],["\u0102","\u0303","\u1eb4"],["\u0103","\u0303","\u1eb5"],["\u1ea0","\u0306","\u1eb6"],["\u1ea1","\u0306","\u1eb7"],["E","\u0323","\u1eb8"],["e","\u0323","\u1eb9"],["E","\u0309","\u1eba"],["e","\u0309","\u1ebb"],["E","\u0303","\u1ebc"],["e","\u0303","\u1ebd"],["\u00ca","\u0301","\u1ebe"],["\u00ea","\u0301","\u1ebf"],["\u00ca","\u0300","\u1ec0"],["\u00ea","\u0300","\u1ec1"],["\u00ca","\u0309","\u1ec2"],["\u00ea","\u0309","\u1ec3"],["\u00ca","\u0303","\u1ec4"],["\u00ea","\u0303","\u1ec5"],["\u1eb8","\u0302","\u1ec6"],["\u1eb9","\u0302","\u1ec7"],["I","\u0309","\u1ec8"],["i","\u0309","\u1ec9"],["I","\u0323","\u1eca"],["i","\u0323","\u1ecb"],["O","\u0323","\u1ecc"],["o","\u0323","\u1ecd"],["O","\u0309","\u1ece"],["o","\u0309","\u1ecf"],["\u00d4","\u0301","\u1ed0"],["\u00f4","\u0301","\u1ed1"],["\u00d4","\u0300","\u1ed2"],["\u00f4","\u0300","\u1ed3"],["\u00d4","\u0309","\u1ed4"],["\u00f4","\u0309","\u1ed5"],["\u00d4","\u0303","\u1ed6"],["\u00f4","\u0303","\u1ed7"],["\u1ecc","\u0302","\u1ed8"],["\u1ecd","\u0302","\u1ed9"],["\u01a0","\u0301","\u1eda"],["\u01a1","\u0301","\u1edb"],["\u01a0","\u0300","\u1edc"],["\u01a1","\u0300","\u1edd"],["\u01a0","\u0309","\u1ede"],["\u01a1","\u0309","\u1edf"],["\u01a0","\u0303","\u1ee0"],["\u01a1","\u0303","\u1ee1"],["\u01a0","\u0323","\u1ee2"],["\u01a1","\u0323","\u1ee3"],["U","\u0323","\u1ee4"],["u","\u0323","\u1ee5"],["U","\u0309","\u1ee6"],["u","\u0309","\u1ee7"],["\u01af","\u0301","\u1ee8"],["\u01b0","\u0301","\u1ee9"],["\u01af","\u0300","\u1eea"],["\u01b0","\u0300","\u1eeb"],["\u01af","\u0309","\u1eec"],["\u01b0","\u0309","\u1eed"],["\u01af","\u0303","\u1eee"],["\u01b0","\u0303","\u1eef"],["\u01af","\u0323","\u1ef0"],["\u01b0","\u0323","\u1ef1"],["Y","\u0300","\u1ef2"],["y","\u0300","\u1ef3"],["Y","\u0323","\u1ef4"],["y","\u0323","\u1ef5"],["Y","\u0309","\u1ef6"],["y","\u0309","\u1ef7"],["Y","\u0303","\u1ef8"],["y","\u0303","\u1ef9"],["\u03b1","\u0313","\u1f00"],["\u03b1","\u0314","\u1f01"],["\u1f00","\u0300","\u1f02"],["\u1f01","\u0300","\u1f03"],["\u1f00","\u0301","\u1f04"],["\u1f01","\u0301","\u1f05"],["\u1f00","\u0342","\u1f06"],["\u1f01","\u0342","\u1f07"],["\u0391","\u0313","\u1f08"],["\u0391","\u0314","\u1f09"],["\u1f08","\u0300","\u1f0a"],["\u1f09","\u0300","\u1f0b"],["\u1f08","\u0301","\u1f0c"],["\u1f09","\u0301","\u1f0d"],["\u1f08","\u0342","\u1f0e"],["\u1f09","\u0342","\u1f0f"],["\u03b5","\u0313","\u1f10"],["\u03b5","\u0314","\u1f11"],["\u1f10","\u0300","\u1f12"],["\u1f11","\u0300","\u1f13"],["\u1f10","\u0301","\u1f14"],["\u1f11","\u0301","\u1f15"],["\u0395","\u0313","\u1f18"]]');
INSERT INTO _unicode_compositions SELECT value->>0,value->>1,value->>2 FROM json_each('[["\u0395","\u0314","\u1f19"],["\u1f18","\u0300","\u1f1a"],["\u1f19","\u0300","\u1f1b"],["\u1f18","\u0301","\u1f1c"],["\u1f19","\u0301","\u1f1d"],["\u03b7","\u0313","\u1f20"],["\u03b7","\u0314","\u1f21"],["\u1f20","\u0300","\u1f22"],["\u1f21","\u0300","\u1f23"],["\u1f20","\u0301","\u1f24"],["\u1f21","\u0301","\u1f25"],["\u1f20","\u0342","\u1f26"],["\u1f21","\u0342","\u1f27"],["\u0397","\u0313","\u1f28"],["\u0397","\u0314","\u1f29"],["\u1f28","\u0300","\u1f2a"],["\u1f29","\u0300","\u1f2b"],["\u1f28","\u0301","\u1f2c"],["\u1f29","\u0301","\u1f2d"],["\u1f28","\u0342","\u1f2e"],["\u1f29","\u0342","\u1f2f"],["\u03b9","\u0313","\u1f30"],["\u03b9","\u0314","\u1f31"],["\u1f30","\u0300","\u1f32"],["\u1f31","\u0300","\u1f33"],["\u1f30","\u0301","\u1f34"],["\u1f31","\u0301","\u1f35"],["\u1f30","\u0342","\u1f36"],["\u1f31","\u0342","\u1f37"],["\u0399","\u0313","\u1f38"],["\u0399","\u0314","\u1f39"],["\u1f38","\u0300","\u1f3a"],["\u1f39","\u0300","\u1f3b"],["\u1f38","\u0301","\u1f3c"],["\u1f39","\u0301","\u1f3d"],["\u1f38","\u0342","\u1f3e"],["\u1f39","\u0342","\u1f3f"],["\u03bf","\u0313","\u1f40"],["\u03bf","\u0314","\u1f41"],["\u1f40","\u0300","\u1f42"],["\u1f41","\u0300","\u1f43"],["\u1f40","\u0301","\u1f44"],["\u1f41","\u0301","\u1f45"],["\u039f","\u0313","\u1f48"],["\u039f","\u0314","\u1f49"],["\u1f48","\u0300","\u1f4a"],["\u1f49","\u0300","\u1f4b"],["\u1f48","\u0301","\u1f4c"],["\u1f49","\u0301","\u1f4d"],["\u03c5","\u0313","\u1f50"],["\u03c5","\u0314","\u1f51"],["\u1f50","\u0300","\u1f52"],["\u1f51","\u0300","\u1f53"],["\u1f50","\u0301","\u1f54"],["\u1f51","\u0301","\u1f55"],["\u1f50","\u0342","\u1f56"],["\u1f51","\u0342","\u1f57"],["\u03a5","\u0314","\u1f59"],["\u1f59","\u0300","\u1f5b"],["\u1f59","\u0301","\u1f5d"],["\u1f59","\u0342","\u1f5f"],["\u03c9","\u0313","\u1f60"],["\u03c9","\u0314","\u1f61"],["\u1f60","\u0300","\u1f62"],["\u1f61","\u0300","\u1f63"],["\u1f60","\u0301","\u1f64"],["\u1f61","\u0301","\u1f65"],["\u1f60","\u0342","\u1f66"],["\u1f61","\u0342","\u1f67"],["\u03a9","\u0313","\u1f68"],["\u03a9","\u0314","\u1f69"],["\u1f68","\u0300","\u1f6a"],["\u1f69","\u0300","\u1f6b"],["\u1f68","\u0301","\u1f6c"],["\u1f69","\u0301","\u1f6d"],["\u1f68","\u0342","\u1f6e"],["\u1f69","\u0342","\u1f6f"],["\u03b1","\u0300","\u1f70"],["\u03b5","\u0300","\u1f72"],["\u03b7","\u0300","\u1f74"],["\u03b9","\u0300","\u1f76"],["\u03bf","\u0300","\u1f78"],["\u03c5","\u0300","\u1f7a"],["\u03c9","\u0300","\u1f7c"],["\u1f00","\u0345","\u1f80"],["\u1f01","\u0345","\u1f81"],["\u1f02","\u0345","\u1f82"],["\u1f03","\u0345","\u1f83"],["\u1f04","\u0345","\u1f84"],["\u1f05","\u0345","\u1f85"],["\u1f06","\u0345","\u1f86"],["\u1f07","\u0345","\u1f87"],["\u1f08","\u0345","\u1f88"],["\u1f09","\u0345","\u1f89"],["\u1f0a","\u0345","\u1f8a"],["\u1f0b","\u0345","\u1f8b"],["\u1f0c","\u0345","\u1f8c"],["\u1f0d","\u0345","\u1f8d"],["\u1f0e","\u0345","\u1f8e"],["\u1f0f","\u0345","\u1f8f"],["\u1f20","\u0345","\u1f90"],["\u1f21","\u0345","\u1f91"],["\u1f22","\u0345","\u1f92"],["\u1f23","\u0345","\u1f93"],["\u1f24","\u0345","\u1f94"],["\u1f25","\u0345","\u1f95"],["\u1f26","\u0345","\u1f96"],["\u1f27","\u0345","\u1f97"],["\u1f28","\u0345","\u1f98"],["\u1f29","\u0345","\u1f99"],["\u1f2a","\u0345","\u1f9a"],["\u1f2b","\u0345","\u1f9b"],["\u1f2c","\u0345","\u1f9c"],["\u1f2d","\u0345","\u1f9d"],["\u1f2e","\u0345","\u1f9e"],["\u1f2f","\u0345","\u1f9f"],["\u1f60","\u0345","\u1fa0"],["\u1f61","\u0345","\u1fa1"],["\u1f62","\u0345","\u1fa2"],["\u1f63","\u0345","\u1fa3"],["\u1f64","\u0345","\u1fa4"],["\u1f65","\u0345","\u1fa5"],["\u1f66","\u0345","\u1fa6"],["\u1f67","\u0345","\u1fa7"],["\u1f68","\u0345","\u1fa8"],["\u1f69","\u0345","\u1fa9"],["\u1f6a","\u0345","\u1faa"],["\u1f6b","\u0345","\u1fab"],["\u1f6c","\u0345","\u1fac"],["\u1f6d","\u0345","\u1fad"],["\u1f6e","\u0345","\u1fae"],["\u1f6f","\u0345","\u1faf"],["\u03b1","\u0306","\u1fb0"],["\u03b1","\u0304","\u1fb1"],["\u1f70","\u0345","\u1fb2"],["\u03b1","\u0345","\u1fb3"],["\u03ac","\u0345","\u1fb4"],["\u03b1","\u0342","\u1fb6"],["\u1fb6","\u0345","\u1fb7"],["\u0391","\u0306","\u1fb8"],["\u0391","\u0304","\u1fb9"],["\u0391","\u0300","\u1fba"],["\u0391","\u0345","\u1fbc"],["\u00a8","\u0342","\u1fc1"],["\u1f74","\u0345","\u1fc2"],["\u03b7","\u0345","\u1fc3"],["\u03ae","\u0345","\u1fc4"],["\u03b7","\u0342","\u1fc6"],["\u1fc6","\u0345","\u1fc7"],["\u0395","\u0300","\u1fc8"],["\u0397","\u0300","\u1fca"],["\u0397","\u0345","\u1fcc"],["\u1fbf","\u0300","\u1fcd"],["\u1fbf","\u0301","\u1fce"],["\u1fbf","\u0342","\u1fcf"],["\u03b9","\u0306","\u1fd0"],["\u03b9","\u0304","\u1fd1"],["\u03ca","\u0300","\u1fd2"],["\u03b9","\u0342","\u1fd6"],["\u03ca","\u0342","\u1fd7"]]');
INSERT INTO _unicode_compositions SELECT value->>0,value->>1,value->>2 FROM json_each('[["\u0399","\u0306","\u1fd8"],["\u0399","\u0304","\u1fd9"],["\u0399","\u0300","\u1fda"],["\u1ffe","\u0300","\u1fdd"],["\u1ffe","\u0301","\u1fde"],["\u1ffe","\u0342","\u1fdf"],["\u03c5","\u0306","\u1fe0"],["\u03c5","\u0304","\u1fe1"],["\u03cb","\u0300","\u1fe2"],["\u03c1","\u0313","\u1fe4"],["\u03c1","\u0314","\u1fe5"],["\u03c5","\u0342","\u1fe6"],["\u03cb","\u0342","\u1fe7"],["\u03a5","\u0306","\u1fe8"],["\u03a5","\u0304","\u1fe9"],["\u03a5","\u0300","\u1fea"],["\u03a1","\u0314","\u1fec"],["\u00a8","\u0300","\u1fed"],["\u1f7c","\u0345","\u1ff2"],["\u03c9","\u0345","\u1ff3"],["\u03ce","\u0345","\u1ff4"],["\u03c9","\u0342","\u1ff6"],["\u1ff6","\u0345","\u1ff7"],["\u039f","\u0300","\u1ff8"],["\u03a9","\u0300","\u1ffa"],["\u03a9","\u0345","\u1ffc"],["\u2190","\u0338","\u219a"],["\u2192","\u0338","\u219b"],["\u2194","\u0338","\u21ae"],["\u21d0","\u0338","\u21cd"],["\u21d4","\u0338","\u21ce"],["\u21d2","\u0338","\u21cf"],["\u2203","\u0338","\u2204"],["\u2208","\u0338","\u2209"],["\u220b","\u0338","\u220c"],["\u2223","\u0338","\u2224"],["\u2225","\u0338","\u2226"],["\u223c","\u0338","\u2241"],["\u2243","\u0338","\u2244"],["\u2245","\u0338","\u2247"],["\u2248","\u0338","\u2249"],["=","\u0338","\u2260"],["\u2261","\u0338","\u2262"],["\u224d","\u0338","\u226d"],["<","\u0338","\u226e"],[">","\u0338","\u226f"],["\u2264","\u0338","\u2270"],["\u2265","\u0338","\u2271"],["\u2272","\u0338","\u2274"],["\u2273","\u0338","\u2275"],["\u2276","\u0338","\u2278"],["\u2277","\u0338","\u2279"],["\u227a","\u0338","\u2280"],["\u227b","\u0338","\u2281"],["\u2282","\u0338","\u2284"],["\u2283","\u0338","\u2285"],["\u2286","\u0338","\u2288"],["\u2287","\u0338","\u2289"],["\u22a2","\u0338","\u22ac"],["\u22a8","\u0338","\u22ad"],["\u22a9","\u0338","\u22ae"],["\u22ab","\u0338","\u22af"],["\u227c","\u0338","\u22e0"],["\u227d","\u0338","\u22e1"],["\u2291","\u0338","\u22e2"],["\u2292","\u0338","\u22e3"],["\u22b2","\u0338","\u22ea"],["\u22b3","\u0338","\u22eb"],["\u22b4","\u0338","\u22ec"],["\u22b5","\u0338","\u22ed"],["\u304b","\u3099","\u304c"],["\u304d","\u3099","\u304e"],["\u304f","\u3099","\u3050"],["\u3051","\u3099","\u3052"],["\u3053","\u3099","\u3054"],["\u3055","\u3099","\u3056"],["\u3057","\u3099","\u3058"],["\u3059","\u3099","\u305a"],["\u305b","\u3099","\u305c"],["\u305d","\u3099","\u305e"],["\u305f","\u3099","\u3060"],["\u3061","\u3099","\u3062"],["\u3064","\u3099","\u3065"],["\u3066","\u3099","\u3067"],["\u3068","\u3099","\u3069"],["\u306f","\u3099","\u3070"],["\u306f","\u309a","\u3071"],["\u3072","\u3099","\u3073"],["\u3072","\u309a","\u3074"],["\u3075","\u3099","\u3076"],["\u3075","\u309a","\u3077"],["\u3078","\u3099","\u3079"],["\u3078","\u309a","\u307a"],["\u307b","\u3099","\u307c"],["\u307b","\u309a","\u307d"],["\u3046","\u3099","\u3094"],["\u309d","\u3099","\u309e"],["\u30ab","\u3099","\u30ac"],["\u30ad","\u3099","\u30ae"],["\u30af","\u3099","\u30b0"],["\u30b1","\u3099","\u30b2"],["\u30b3","\u3099","\u30b4"],["\u30b5","\u3099","\u30b6"],["\u30b7","\u3099","\u30b8"],["\u30b9","\u3099","\u30ba"],["\u30bb","\u3099","\u30bc"],["\u30bd","\u3099","\u30be"],["\u30bf","\u3099","\u30c0"],["\u30c1","\u3099","\u30c2"],["\u30c4","\u3099","\u30c5"],["\u30c6","\u3099","\u30c7"],["\u30c8","\u3099","\u30c9"],["\u30cf","\u3099","\u30d0"],["\u30cf","\u309a","\u30d1"],["\u30d2","\u3099","\u30d3"],["\u30d2","\u309a","\u30d4"],["\u30d5","\u3099","\u30d6"],["\u30d5","\u309a","\u30d7"],["\u30d8","\u3099","\u30d9"],["\u30d8","\u309a","\u30da"],["\u30db","\u3099","\u30dc"],["\u30db","\u309a","\u30dd"],["\u30a6","\u3099","\u30f4"],["\u30ef","\u3099","\u30f7"],["\u30f0","\u3099","\u30f8"],["\u30f1","\u3099","\u30f9"],["\u30f2","\u3099","\u30fa"],["\u30fd","\u3099","\u30fe"],["\ud804\udc99","\ud804\udcba","\ud804\udc9a"],["\ud804\udc9b","\ud804\udcba","\ud804\udc9c"],["\ud804\udca5","\ud804\udcba","\ud804\udcab"],["\ud804\udd31","\ud804\udd27","\ud804\udd2e"],["\ud804\udd32","\ud804\udd27","\ud804\udd2f"],["\ud804\udf47","\ud804\udf3e","\ud804\udf4b"],["\ud804\udf47","\ud804\udf57","\ud804\udf4c"],["\ud805\udcb9","\ud805\udcba","\ud805\udcbb"],["\ud805\udcb9","\ud805\udcb0","\ud805\udcbc"],["\ud805\udcb9","\ud805\udcbd","\ud805\udcbe"],["\ud805\uddb8","\ud805\uddaf","\ud805\uddba"],["\ud805\uddb9","\ud805\uddaf","\ud805\uddbb"],["\ud806\udd35","\ud806\udd30","\ud806\udd38"]]');

INSERT INTO _unicode_designations
WITH RECURSIVE syllabes(i) AS (VALUES(0) UNION ALL SELECT i+1 FROM syllabes WHERE i<11171)
SELECT 44032+i,0,char(4352+i/588,4449+(i/28)%21) ||
    CASE WHEN i%28=0 THEN '' ELSE char(4519+i%28) END,NULL FROM syllabes;

INSERT INTO _unicode_compositions
WITH RECURSIVE syllabes(i) AS (VALUES(0) UNION ALL SELECT i+1 FROM syllabes WHERE i<11171)
SELECT CASE WHEN i%28=0 THEN char(4352+i/588) ELSE char(44032+i-i%28) END,
       CASE WHEN i%28=0 THEN char(4449+(i/28)%21) ELSE char(4519+i%28) END,
       char(44032+i) FROM syllabes;

CREATE VIEW _sources_designations(famille,id,perimetre,designation) AS
SELECT 'systemes',id,NULL,designation FROM systemes
UNION ALL
SELECT 'digues',id,NULL,designation FROM digues
UNION ALL
SELECT 'ah',id,NULL,designation FROM ah
UNION ALL
SELECT 'milieux_naturels',id,NULL,designation FROM milieux_naturels
UNION ALL
SELECT 'ah_ouvrage',id,ah_id,designation FROM ah_ouvrage
UNION ALL
SELECT 'ah_sections',id,ah_id,designation FROM ah_sections
UNION ALL
SELECT 'ah_stockage',id,ah_id,designation FROM ah_stockage;

CREATE VIEW v_designations_portables AS
WITH RECURSIVE
entrees(famille,id,texte) AS (
    SELECT s.famille,s.id,CASE WHEN length(designation)<=240 AND instr(designation,char(0))=0
                           THEN designation ELSE '' END
    FROM _sources_designations s LEFT JOIN _ecriture e ON e.id=1
    WHERE e.designation_famille IS NULL OR
          (e.designation_famille=s.famille AND e.designation_perimetre IS s.perimetre)
),
nom_lignes(famille,id,texte) AS (SELECT famille,id,texte FROM entrees),
nom_lettres(famille,id,texte,pos,ch) AS (
    SELECT famille,id,texte,1,substr(texte,1,1) FROM nom_lignes WHERE texte<>''
    UNION ALL SELECT famille,id,texte,pos+1,substr(texte,pos+1,1)
    FROM nom_lettres WHERE pos<length(texte)
),
nom_decomp(famille,id,pos,part) AS (
    SELECT l.famille,l.id,l.pos,coalesce(u.decomposition,l.ch)
    FROM nom_lettres l LEFT JOIN _unicode_designations u ON u.cp=unicode(l.ch)
),
nom_points(famille,id,pos,part,segment,ch) AS (
    SELECT famille,id,pos,part,1,substr(part,1,1) FROM nom_decomp
    UNION ALL SELECT famille,id,pos,part,segment+1,substr(part,segment+1,1)
    FROM nom_points WHERE segment<length(part)
),
nom_groupes AS (
    SELECT p.*,coalesce(u.ccc,0) ccc,
           sum(coalesce(u.ccc,0)=0) OVER (
               PARTITION BY p.famille,p.id ORDER BY p.pos,p.segment) groupe
    FROM nom_points p LEFT JOIN _unicode_designations u ON u.cp=unicode(p.ch)
),
nom_ordre AS (
    SELECT famille,id,ch,ccc,row_number() OVER (
        PARTITION BY famille,id ORDER BY groupe,ccc,pos,segment) rang FROM nom_groupes
),
nom_suite(famille,id,rang,avant,debut,marques,ccc) AS (
    SELECT famille,id,0,'','','',0 FROM nom_lignes
    UNION ALL
    SELECT s.famille,s.id,o.rang,
           CASE WHEN c.compose IS NULL AND o.ccc=0 THEN s.avant||s.debut||s.marques ELSE s.avant END,
           coalesce(c.compose,CASE WHEN o.ccc=0 THEN o.ch ELSE s.debut END),
           CASE WHEN c.compose IS NOT NULL THEN s.marques WHEN o.ccc=0 THEN '' ELSE s.marques||o.ch END,
           CASE WHEN c.compose IS NOT NULL THEN s.ccc ELSE o.ccc END
    FROM nom_suite s JOIN nom_ordre o ON o.famille=s.famille AND o.id=s.id AND o.rang=s.rang+1
    LEFT JOIN _unicode_compositions c ON c.premier=s.debut AND c.suivant=o.ch
                                    AND (s.ccc=0 OR s.ccc<o.ccc)
),
nom_nfc AS (
    SELECT s.famille,s.id,s.avant||s.debut||s.marques AS texte FROM nom_suite s
    LEFT JOIN nom_ordre o ON o.famille=s.famille AND o.id=s.id AND o.rang=s.rang+1
    WHERE o.rang IS NULL
),
caracteres(famille,id,texte,pos,resultat,espace,controle) AS (
    SELECT famille,id,texte,0,'',0,0 FROM nom_nfc
    UNION ALL
    SELECT r.famille,r.id,r.texte,r.pos+1,
           CASE WHEN unicode(substr(r.texte,r.pos+1,1)) IN (9,10,11,12,13,32,133,160,5760,8192,8193,8194,8195,8196,8197,8198,8199,8200,8201,8202,8232,8233,8239,8287,12288) THEN r.resultat
                ELSE r.resultat || CASE WHEN r.espace=1 AND r.resultat<>'' THEN ' ' ELSE '' END ||
                     coalesce(u.casefold,substr(r.texte,r.pos+1,1)) END,
           unicode(substr(r.texte,r.pos+1,1)) IN (9,10,11,12,13,32,133,160,5760,8192,8193,8194,8195,8196,8197,8198,8199,8200,8201,8202,8232,8233,8239,8287,12288),
           r.controle OR unicode(substr(r.texte,r.pos+1,1))<32
    FROM caracteres r LEFT JOIN _unicode_designations u ON u.cp=unicode(substr(r.texte,r.pos+1,1))
    WHERE r.pos<length(r.texte)
),
repli(famille,id,texte) AS (
    SELECT famille,id,resultat FROM caracteres WHERE pos=length(texte)
),
cle_lignes(famille,id,texte) AS (SELECT famille,id,texte FROM repli),
cle_lettres(famille,id,texte,pos,ch) AS (
    SELECT famille,id,texte,1,substr(texte,1,1) FROM cle_lignes WHERE texte<>''
    UNION ALL SELECT famille,id,texte,pos+1,substr(texte,pos+1,1)
    FROM cle_lettres WHERE pos<length(texte)
),
cle_decomp(famille,id,pos,part) AS (
    SELECT l.famille,l.id,l.pos,coalesce(u.decomposition,l.ch)
    FROM cle_lettres l LEFT JOIN _unicode_designations u ON u.cp=unicode(l.ch)
),
cle_points(famille,id,pos,part,segment,ch) AS (
    SELECT famille,id,pos,part,1,substr(part,1,1) FROM cle_decomp
    UNION ALL SELECT famille,id,pos,part,segment+1,substr(part,segment+1,1)
    FROM cle_points WHERE segment<length(part)
),
cle_groupes AS (
    SELECT p.*,coalesce(u.ccc,0) ccc,
           sum(coalesce(u.ccc,0)=0) OVER (
               PARTITION BY p.famille,p.id ORDER BY p.pos,p.segment) groupe
    FROM cle_points p LEFT JOIN _unicode_designations u ON u.cp=unicode(p.ch)
),
cle_ordre AS (
    SELECT famille,id,ch,ccc,row_number() OVER (
        PARTITION BY famille,id ORDER BY groupe,ccc,pos,segment) rang FROM cle_groupes
),
cle_suite(famille,id,rang,avant,debut,marques,ccc) AS (
    SELECT famille,id,0,'','','',0 FROM cle_lignes
    UNION ALL
    SELECT s.famille,s.id,o.rang,
           CASE WHEN c.compose IS NULL AND o.ccc=0 THEN s.avant||s.debut||s.marques ELSE s.avant END,
           coalesce(c.compose,CASE WHEN o.ccc=0 THEN o.ch ELSE s.debut END),
           CASE WHEN c.compose IS NOT NULL THEN s.marques WHEN o.ccc=0 THEN '' ELSE s.marques||o.ch END,
           CASE WHEN c.compose IS NOT NULL THEN s.ccc ELSE o.ccc END
    FROM cle_suite s JOIN cle_ordre o ON o.famille=s.famille AND o.id=s.id AND o.rang=s.rang+1
    LEFT JOIN _unicode_compositions c ON c.premier=s.debut AND c.suivant=o.ch
                                    AND (s.ccc=0 OR s.ccc<o.ccc)
),
cle_nfc AS (
    SELECT s.famille,s.id,s.avant||s.debut||s.marques AS texte FROM cle_suite s
    LEFT JOIN cle_ordre o ON o.famille=s.famille AND o.id=s.id AND o.rang=s.rang+1
    WHERE o.rang IS NULL
)
SELECT source.famille,source.id,source.perimetre,source.designation,r.texte AS designation_nfc,
       c.texte AS cle,
       length(r.texte) BETWEEN 1 AND 60 AND NOT r.controle
       AND unicode(substr(r.texte,1,1)) NOT IN (9,10,11,12,13,32,133,160,5760,8192,8193,8194,8195,8196,8197,8198,8199,8200,8201,8202,8232,8233,8239,8287,12288)
       AND unicode(substr(r.texte,-1,1)) NOT IN (9,10,11,12,13,32,133,160,5760,8192,8193,8194,8195,8196,8197,8198,8199,8200,8201,8202,8232,8233,8239,8287,12288)
       AND r.texte NOT GLOB '*[<>:"/\|?*]*' AND substr(r.texte,-1,1)<>'.'
       AND upper(rtrim(CASE WHEN instr(r.texte,'.')>0 THEN substr(r.texte,1,instr(r.texte,'.')-1)
                           ELSE r.texte END)) NOT IN ('CON','PRN','AUX','NUL','CONIN$','CONOUT$','COM1','COM2','COM3','COM4','COM5','COM6','COM7','COM8','COM9','COM¹','COM²','COM³','LPT1','LPT2','LPT3','LPT4','LPT5','LPT6','LPT7','LPT8','LPT9','LPT¹','LPT²','LPT³') AS portable
FROM caracteres r
JOIN cle_nfc c USING(famille,id)
JOIN _sources_designations source USING(famille,id)
WHERE r.pos=length(r.texte);

CREATE TRIGGER designation_systemes_INSERT AFTER INSERT ON systemes
BEGIN
    UPDATE _ecriture SET designation_famille='systemes',designation_perimetre=NULL WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='systemes' AND perimetre IS NULL
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_systemes_UPDATE AFTER UPDATE OF designation ON systemes
WHEN OLD.designation IS NOT NEW.designation
BEGIN
    UPDATE _ecriture SET designation_famille='systemes',designation_perimetre=NULL WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='systemes' AND perimetre IS NULL
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_digues_INSERT AFTER INSERT ON digues
BEGIN
    UPDATE _ecriture SET designation_famille='digues',designation_perimetre=NULL WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='digues' AND perimetre IS NULL
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_digues_UPDATE AFTER UPDATE OF designation ON digues
WHEN OLD.designation IS NOT NEW.designation
BEGIN
    UPDATE _ecriture SET designation_famille='digues',designation_perimetre=NULL WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='digues' AND perimetre IS NULL
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_ah_INSERT AFTER INSERT ON ah
BEGIN
    UPDATE _ecriture SET designation_famille='ah',designation_perimetre=NULL WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='ah' AND perimetre IS NULL
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_ah_UPDATE AFTER UPDATE OF designation ON ah
WHEN OLD.designation IS NOT NEW.designation
BEGIN
    UPDATE _ecriture SET designation_famille='ah',designation_perimetre=NULL WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='ah' AND perimetre IS NULL
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_milieux_naturels_INSERT AFTER INSERT ON milieux_naturels
BEGIN
    UPDATE _ecriture SET designation_famille='milieux_naturels',designation_perimetre=NULL WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='milieux_naturels' AND perimetre IS NULL
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_milieux_naturels_UPDATE AFTER UPDATE OF designation ON milieux_naturels
WHEN OLD.designation IS NOT NEW.designation
BEGIN
    UPDATE _ecriture SET designation_famille='milieux_naturels',designation_perimetre=NULL WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='milieux_naturels' AND perimetre IS NULL
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_ah_ouvrage_INSERT AFTER INSERT ON ah_ouvrage
BEGIN
    UPDATE _ecriture SET designation_famille='ah_ouvrage',designation_perimetre=NEW.ah_id WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='ah_ouvrage' AND perimetre IS NEW.ah_id
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_ah_ouvrage_UPDATE AFTER UPDATE OF designation,ah_id ON ah_ouvrage
WHEN OLD.designation IS NOT NEW.designation OR OLD.ah_id IS NOT NEW.ah_id
BEGIN
    UPDATE _ecriture SET designation_famille='ah_ouvrage',designation_perimetre=NEW.ah_id WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='ah_ouvrage' AND perimetre IS NEW.ah_id
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_ah_sections_INSERT AFTER INSERT ON ah_sections
BEGIN
    UPDATE _ecriture SET designation_famille='ah_sections',designation_perimetre=NEW.ah_id WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='ah_sections' AND perimetre IS NEW.ah_id
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_ah_sections_UPDATE AFTER UPDATE OF designation,ah_id ON ah_sections
WHEN OLD.designation IS NOT NEW.designation OR OLD.ah_id IS NOT NEW.ah_id
BEGIN
    UPDATE _ecriture SET designation_famille='ah_sections',designation_perimetre=NEW.ah_id WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='ah_sections' AND perimetre IS NEW.ah_id
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_ah_stockage_INSERT AFTER INSERT ON ah_stockage
BEGIN
    UPDATE _ecriture SET designation_famille='ah_stockage',designation_perimetre=NEW.ah_id WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='ah_stockage' AND perimetre IS NEW.ah_id
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER designation_ah_stockage_UPDATE AFTER UPDATE OF designation,ah_id ON ah_stockage
WHEN OLD.designation IS NOT NEW.designation OR OLD.ah_id IS NOT NEW.ah_id
BEGIN
    UPDATE _ecriture SET designation_famille='ah_stockage',designation_perimetre=NEW.ah_id WHERE id=1;
    SELECT (WITH noms AS MATERIALIZED (
        SELECT id,cle,portable FROM v_designations_portables
        WHERE famille='ah_stockage' AND perimetre IS NEW.ah_id
    ) SELECT CASE
        WHEN NOT coalesce((SELECT portable FROM noms WHERE id=NEW.id),0)
        THEN RAISE(ABORT,'Désignation non portable : vérifier les caractères et la limite de 60 caractères')
        WHEN EXISTS (
            SELECT 1 FROM noms a WHERE a.id<>NEW.id
              AND a.cle=(SELECT cle FROM noms WHERE id=NEW.id) COLLATE BINARY
        ) THEN RAISE(ABORT,'Une désignation équivalente existe déjà dans cette famille et ce périmètre')
        END);
    UPDATE _ecriture SET designation_famille=NULL,designation_perimetre=NULL WHERE id=1;
END;

CREATE TRIGGER _unicode_designations_INSERT BEFORE INSERT ON _unicode_designations
BEGIN SELECT RAISE(ABORT,'Référentiel Unicode du modèle immuable'); END;

CREATE TRIGGER _unicode_designations_UPDATE BEFORE UPDATE ON _unicode_designations
BEGIN SELECT RAISE(ABORT,'Référentiel Unicode du modèle immuable'); END;

CREATE TRIGGER _unicode_designations_DELETE BEFORE DELETE ON _unicode_designations
BEGIN SELECT RAISE(ABORT,'Référentiel Unicode du modèle immuable'); END;

CREATE TRIGGER _unicode_compositions_INSERT BEFORE INSERT ON _unicode_compositions
BEGIN SELECT RAISE(ABORT,'Référentiel Unicode du modèle immuable'); END;

CREATE TRIGGER _unicode_compositions_UPDATE BEFORE UPDATE ON _unicode_compositions
BEGIN SELECT RAISE(ABORT,'Référentiel Unicode du modèle immuable'); END;

CREATE TRIGGER _unicode_compositions_DELETE BEFORE DELETE ON _unicode_compositions
BEGIN SELECT RAISE(ABORT,'Référentiel Unicode du modèle immuable'); END;
-- END DESIGNATIONS NFC 926

PRAGMA user_version=926;
COMMIT;
