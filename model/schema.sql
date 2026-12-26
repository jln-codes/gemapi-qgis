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
    m.type_geometrie,m.type_geometrie_postgis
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
    p.ah_section_id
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
CREATE TRIGGER auteur_ah_UPDATE AFTER UPDATE OF cours_eau_id,id,designation,categorie,cree_le,date_debut,date_fin,geom ON ah BEGIN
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
CREATE TRIGGER auteur_ah_stockage_UPDATE AFTER UPDATE OF id,ah_id,designation,geom,cree_le,date_debut,date_fin ON ah_stockage BEGIN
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
CREATE TRIGGER auteur_ah_ouvrage_UPDATE AFTER UPDATE OF id,ah_id,designation,geom,cree_le,date_debut,date_fin ON ah_ouvrage BEGIN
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
CREATE TRIGGER auteur_milieux_naturels_UPDATE AFTER UPDATE OF id,designation,geom,cree_le,date_debut,date_fin ON milieux_naturels BEGIN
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
CREATE TRIGGER auteur_digues_UPDATE AFTER UPDATE OF cours_eau_id,id,systeme_endiguement_id,designation,commentaire,cree_le,geom,date_debut,date_fin ON digues BEGIN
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
CREATE TRIGGER auteur_prestations_UPDATE AFTER UPDATE OF cours_eau_id,digue_id,ah_stockage_id,ah_ouvrage_id,milieu_naturel_id,partie_physique_id,cheminement_id,vegetation_id,id,designation,type_prestation_id,prestataire_id,statut_id,date_debut,date_fin,quantite,unite,description,mode,geom,technicien_id,cree_le,origine_mesures,ah_section_id,structure_id,ouvrage_particulier_id,reseau_equipement_id,ouvrage_hydraulique_id,equipement_mesure_id,capture_le,cote_id,position_id,rive_id ON prestations BEGIN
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
PRAGMA user_version=925;
COMMIT;
