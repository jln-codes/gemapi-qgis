PRAGMA foreign_keys=ON;
PRAGMA recursive_triggers=ON;
PRAGMA ignore_check_constraints=OFF;
SELECT InitSpatialMetadata(1,'NONE');
BEGIN IMMEDIATE;
SELECT InsertEpsgSrid(/*storage_srid*/2154);
-- GEMAPI v0.8.0 • SpatiaLite 5 • géométries XY métriques

-- Cette ligne technique ne peut jamais être commise : la cible 2 est impossible.
-- Elle fournit aux déclencheurs SQL l’auteur et l’instant UTC du seul écrivain.
CREATE TABLE _ecriture (
    id INTEGER PRIMARY KEY CHECK(id=1),
    auteur TEXT NOT NULL CHECK(trim(auteur)<>''),
    instant TEXT NOT NULL CHECK(length(instant)=32 AND substr(instant,20,1)='.'
        AND substr(instant,21,6) NOT GLOB '*[^0-9]*' AND substr(instant,27)='+00:00'
        AND strftime('%Y-%m-%dT%H:%M:%S',substr(instant,1,19),'+0 seconds') IS substr(instant,1,19)),
    fermeture INTEGER GENERATED ALWAYS AS (2) STORED REFERENCES _ecriture(id) DEFERRABLE INITIALLY DEFERRED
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
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE statuts_prestations (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    code TEXT NOT NULL UNIQUE CHECK (code IN ('PLANIFIE','EN_COURS','TERMINE','ANNULE')),
    libelle TEXT NOT NULL UNIQUE,
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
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

CREATE TABLE natures_structure (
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

CREATE TABLE types_troncon (
    id TEXT PRIMARY KEY,
    code TEXT UNIQUE,
    libelle TEXT NOT NULL,
    designation TEXT
) STRICT;

CREATE TABLE typologies_troncon (
    id TEXT PRIMARY KEY,
    designation TEXT,
    abrege TEXT,
    libelle TEXT
) STRICT;

CREATE TABLE urgences (
    id TEXT PRIMARY KEY,
    libelle TEXT,
    abrege TEXT,
    designation TEXT
) STRICT;

CREATE TABLE types_mobilier (
    id TEXT PRIMARY KEY,
    code TEXT NOT NULL UNIQUE,
    abrege TEXT NOT NULL UNIQUE,
    libelle TEXT NOT NULL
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
    login TEXT UNIQUE,
    actif INTEGER NOT NULL DEFAULT true CHECK(actif IN (0,1)),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE communes (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    insee TEXT NOT NULL UNIQUE,
    nom TEXT NOT NULL,
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND CoordDimension(geom)='XY')
) STRICT;

CREATE TABLE prestataires (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    actif INTEGER NOT NULL DEFAULT true CHECK(actif IN (0,1)),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE ah (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE ah_stockage (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL UNIQUE REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    nom TEXT NOT NULL,
    categorie TEXT,
    surface_ha TEXT  CHECK(surface_ha IS NULL OR (CASE WHEN json_valid(surface_ha) THEN json_type(surface_ha) IN ('integer','real') ELSE surface_ha IN ('NaN','Infinity','-Infinity') END)),
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT ah_stockage_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY')
) STRICT;

CREATE TABLE ah_ouvrage (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    nom TEXT,
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT ah_ouvrage_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY')
) STRICT;

CREATE TABLE sites_terrestres (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT sites_terrestres_geom_contract CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND CoordDimension(geom)='XY' AND GeometryType(geom)='MULTIPOLYGON')
) STRICT;

CREATE TABLE cours_eau (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL CONSTRAINT cours_eau_nom_non_vide CHECK (trim(nom, char(9,10,11,12,13,32)) <> ''),
    type_ecoulement TEXT,
    direction INTEGER  CHECK(direction IN (0,1)),
    section INTEGER GENERATED ALWAYS AS (ST_NumGeometries(geom)) STORED CHECK(section BETWEEN -2147483648 AND 2147483647),
    valide INTEGER GENERATED ALWAYS AS (direction IS TRUE AND ST_NumGeometries(geom)=1) STORED NOT NULL CHECK(valide IN (0,1)),
    source TEXT NOT NULL,
    geom BLOB NOT NULL,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK(ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND CoordDimension(geom)='XY')
) STRICT;

CREATE TABLE systemes (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    libelle TEXT NOT NULL,
    commentaire TEXT,
    designation TEXT,
    population_protegee INTEGER  CHECK(population_protegee BETWEEN -2147483648 AND 2147483647),
    classement TEXT,
    niveau_protection TEXT,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
) STRICT;

CREATE TABLE digues (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    systeme_endiguement_id TEXT NOT NULL REFERENCES systemes(id) ON DELETE RESTRICT CHECK(length(systeme_endiguement_id)=36 AND systeme_endiguement_id=lower(systeme_endiguement_id) AND length(replace(systeme_endiguement_id,'-',''))=32 AND replace(systeme_endiguement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(systeme_endiguement_id,9,1)||substr(systeme_endiguement_id,14,1)||substr(systeme_endiguement_id,19,1)||substr(systeme_endiguement_id,24,1)='----'),
    nom TEXT NOT NULL CHECK (trim(nom) <> ''),
    identifiant_externe TEXT,
    commentaire TEXT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    FOREIGN KEY (id) REFERENCES digues_reperes(digue_id) DEFERRABLE INITIALLY DEFERRED
) STRICT;

CREATE TABLE digues_reperes (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    digue_id TEXT NOT NULL REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    riviere_id TEXT NOT NULL REFERENCES cours_eau(id) ON DELETE RESTRICT CHECK(length(riviere_id)=36 AND riviere_id=lower(riviere_id) AND length(replace(riviere_id,'-',''))=32 AND replace(riviere_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(riviere_id,9,1)||substr(riviere_id,14,1)||substr(riviere_id,19,1)||substr(riviere_id,24,1)='----'),
    rive TEXT NOT NULL CHECK (rive IN ('G', 'D')),
    debut_fraction REAL NOT NULL CHECK (debut_fraction BETWEEN 0 AND 1),
    fin_fraction REAL NOT NULL CHECK (fin_fraction BETWEEN 0 AND 1),
    geom_reference BLOB NOT NULL,
    geom_riviere_signature TEXT NOT NULL,
    revision_validation INTEGER NOT NULL DEFAULT 1 CHECK (revision_validation > 0) CHECK(revision_validation BETWEEN -2147483648 AND 2147483647),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT digues_reperes_digue_unique UNIQUE (digue_id),
    CONSTRAINT digues_reperes_ordre CHECK (debut_fraction < fin_fraction),
    CONSTRAINT digues_reperes_geom_valide CHECK (
        ST_IsValid(geom_reference) AND NOT ST_IsEmpty(geom_reference)
        AND ST_Length(geom_reference) > 0
    )
) STRICT;

CREATE TABLE ah_sections (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    cours_eau_id TEXT NOT NULL REFERENCES cours_eau(id) ON DELETE RESTRICT CHECK(length(cours_eau_id)=36 AND cours_eau_id=lower(cours_eau_id) AND length(replace(cours_eau_id,'-',''))=32 AND replace(cours_eau_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cours_eau_id,9,1)||substr(cours_eau_id,14,1)||substr(cours_eau_id,19,1)||substr(cours_eau_id,24,1)='----'),
    debut_fraction REAL NOT NULL,
    fin_fraction REAL NOT NULL,
    geom_reference BLOB NOT NULL,
    geom_cours_eau_signature TEXT NOT NULL,
    revision_validation INTEGER NOT NULL DEFAULT 1 CHECK (revision_validation > 0) CHECK(revision_validation BETWEEN -2147483648 AND 2147483647),
    valide_par TEXT NOT NULL,
    date_validation TEXT NOT NULL CHECK(date_validation IS NULL OR (julianday(date_validation) IS NOT NULL AND (substr(date_validation,-1)='Z' OR substr(date_validation,-6,1) IN ('+','-')))),
    commentaire TEXT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CONSTRAINT ah_sections_intervalle CHECK (
        debut_fraction >= 0 AND debut_fraction < fin_fraction AND fin_fraction <= 1),
    CONSTRAINT ah_sections_intervalle_unique UNIQUE (ah_id,cours_eau_id,debut_fraction,fin_fraction),
    CONSTRAINT ah_sections_geom_contract CHECK (
        NOT ST_IsEmpty(geom_reference) AND ST_IsValid(geom_reference)
        AND CoordDimension(geom_reference)='XY' AND ST_Length(geom_reference)>0)
) STRICT;

CREATE TABLE troncons (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_troncon_id TEXT NOT NULL REFERENCES types_troncon(id) ON DELETE RESTRICT,
    digue_id TEXT NOT NULL REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    date_debut TEXT  CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT  CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    commentaire TEXT,
    designation TEXT,
    type_rive_id TEXT REFERENCES rives(id) ON DELETE RESTRICT,
    typologie_troncon_id TEXT REFERENCES typologies_troncon(id) ON DELETE RESTRICT,
    geometry BLOB,
    geometry_reperage BLOB,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    source_id TEXT REFERENCES sources_information(id) ON DELETE RESTRICT,
    cote_id TEXT REFERENCES cotes(id) ON DELETE RESTRICT,
    position_id TEXT REFERENCES positions(id) ON DELETE RESTRICT,
    fonction_id TEXT REFERENCES fonctions_structure(id) ON DELETE RESTRICT,
    fonction_haut_id TEXT REFERENCES fonctions_structure(id) ON DELETE RESTRICT,
    fonction_bas_id TEXT REFERENCES fonctions_structure(id) ON DELETE RESTRICT,
    nature_id TEXT REFERENCES natures_structure(id) ON DELETE RESTRICT,
    nature_haut_id TEXT REFERENCES natures_structure(id) ON DELETE RESTRICT,
    nature_bas_id TEXT REFERENCES natures_structure(id) ON DELETE RESTRICT,
    materiau_id TEXT REFERENCES materiaux_structure(id) ON DELETE RESTRICT,
    materiau_haut_id TEXT REFERENCES materiaux_structure(id) ON DELETE RESTRICT,
    materiau_bas_id TEXT REFERENCES materiaux_structure(id) ON DELETE RESTRICT,
    num_couche INTEGER  CHECK(num_couche BETWEEN -2147483648 AND 2147483647),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK (date_fin >= date_debut),
    CONSTRAINT uq_troncons_type UNIQUE (id, type_troncon_id),
    CONSTRAINT ck_troncons_type CHECK (type_troncon_id IN
        ('BERGE','TALUS','TALUS_RISBERME','RISBERME','CRETE','FRANC_BORD','INDETERMINE')),
    CONSTRAINT ck_troncons_geometry_b4 CHECK (
        NOT valid OR type_troncon_id NOT IN ('RISBERME','FRANC_BORD') OR
        (geometry IS NOT NULL AND GeometryType(geometry) IN ('LINESTRING','POLYGON')
         AND ST_IsValid(geometry) AND NOT ST_IsEmpty(geometry))),
    CONSTRAINT ck_troncons_axe_reperage CHECK (geometry_reperage IS NULL OR
        (ST_IsValid(geometry_reperage) AND NOT ST_IsEmpty(geometry_reperage) AND ST_Length(geometry_reperage)>0)),
    CONSTRAINT ck_troncons_crete_fields CHECK (type_troncon_id <> 'CRETE' OR ((cote_id IS NOT NULL) + (position_id IS NOT NULL) + (fonction_haut_id IS NOT NULL) + (fonction_bas_id IS NOT NULL) + (nature_haut_id IS NOT NULL) + (nature_bas_id IS NOT NULL) + (materiau_haut_id IS NOT NULL) + (materiau_bas_id IS NOT NULL)) = 0)
) STRICT;

CREATE TABLE mobilier (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL,
    type_id TEXT NOT NULL REFERENCES types_mobilier(id) ON DELETE RESTRICT,
    commentaire TEXT,
    date_debut TEXT  CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT  CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geometry BLOB NOT NULL,
    troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----'),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK (date_fin >= date_debut),
    CONSTRAINT mobilier_parent_unique CHECK (((site_terrestre_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1),
    CONSTRAINT mobilier_geom_contract CHECK (NOT ST_IsEmpty(geometry) AND ST_IsValid(geometry) AND GeometryType(geometry) IN
        ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON')),
    CHECK (trim(designation, char(9,10,11,12,13,32)) <> '')
) STRICT;

CREATE TABLE cheminements (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL,
    type_cheminement_id TEXT NOT NULL REFERENCES types_cheminement(id) ON DELETE RESTRICT,
    commentaire TEXT,
    date_debut TEXT  CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT  CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geometry BLOB NOT NULL,
    troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----'),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK (date_fin >= date_debut),
    CONSTRAINT cheminements_parent_unique CHECK (((site_terrestre_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1),
    CONSTRAINT cheminements_geom_contract CHECK (NOT ST_IsEmpty(geometry) AND ST_IsValid(geometry) AND GeometryType(geometry) IN
        ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON')),
    CHECK (trim(designation, char(9,10,11,12,13,32)) <> '')
) STRICT;

CREATE TABLE vegetation (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT NOT NULL,
    famille_vegetation TEXT NOT NULL REFERENCES familles_vegetation(id) ON DELETE RESTRICT,
    commentaire TEXT,
    date_debut TEXT  CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT  CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geometry BLOB NOT NULL,
    troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----'),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK (date_fin >= date_debut),
    CONSTRAINT vegetation_parent_unique CHECK (((site_terrestre_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1),
    CONSTRAINT vegetation_geom_contract CHECK (NOT ST_IsEmpty(geometry) AND ST_IsValid(geometry) AND GeometryType(geometry) IN
        ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON')),
    CHECK (trim(designation, char(9,10,11,12,13,32)) <> '')
) STRICT;

CREATE TABLE ouvrages_particuliers (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT  CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT  CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geometry BLOB,
    troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----'),
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    type_id TEXT REFERENCES types_ouvrage_particulier(id) ON DELETE RESTRICT,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK (date_fin >= date_debut)
) STRICT;

CREATE TABLE equipements_mesure (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_id TEXT NOT NULL REFERENCES types_equipement_mesure(id) ON DELETE RESTRICT,
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT  CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT  CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    cote_id TEXT REFERENCES cotes(id) ON DELETE RESTRICT,
    position_id TEXT REFERENCES positions(id) ON DELETE RESTRICT,
    source_id TEXT REFERENCES sources_information(id) ON DELETE RESTRICT,
    dimension_horizontale REAL,
    dimension_verticale REAL,
    geometry BLOB,
    troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----'),
    valid INTEGER  CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK (date_fin >= date_debut)
) STRICT;

CREATE TABLE ouvrages_hydrauliques (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    type_id TEXT REFERENCES types_ouvrage_hydraulique(id) ON DELETE RESTRICT,
    designation TEXT,
    commentaire TEXT,
    date_debut TEXT  CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT  CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geometry BLOB,
    troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----'),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    valid INTEGER  CHECK(valid IN (0,1)),
    longueur REAL,
    largeur_max REAL,
    hauteur REAL,
    annee_construction INTEGER  CHECK(annee_construction BETWEEN -2147483648 AND 2147483647),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK (date_fin >= date_debut),
    CONSTRAINT ck_ouvrage_parent_unique CHECK (((troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL)) = 1)
) STRICT;

CREATE TABLE desordres (
    equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT CHECK(length(equipement_mesure_id)=36 AND equipement_mesure_id=lower(equipement_mesure_id) AND length(replace(equipement_mesure_id,'-',''))=32 AND replace(equipement_mesure_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(equipement_mesure_id,9,1)||substr(equipement_mesure_id,14,1)||substr(equipement_mesure_id,19,1)||substr(equipement_mesure_id,24,1)='----'),
    ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT CHECK(length(ouvrage_hydraulique_id)=36 AND ouvrage_hydraulique_id=lower(ouvrage_hydraulique_id) AND length(replace(ouvrage_hydraulique_id,'-',''))=32 AND replace(ouvrage_hydraulique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_hydraulique_id,9,1)||substr(ouvrage_hydraulique_id,14,1)||substr(ouvrage_hydraulique_id,19,1)||substr(ouvrage_hydraulique_id,24,1)='----'),
    ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT CHECK(length(ouvrage_particulier_id)=36 AND ouvrage_particulier_id=lower(ouvrage_particulier_id) AND length(replace(ouvrage_particulier_id,'-',''))=32 AND replace(ouvrage_particulier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_particulier_id,9,1)||substr(ouvrage_particulier_id,14,1)||substr(ouvrage_particulier_id,19,1)||substr(ouvrage_particulier_id,24,1)='----'),
    troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----'),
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
    cote_id TEXT REFERENCES cotes(id) ON DELETE RESTRICT,
    position_id TEXT REFERENCES positions(id) ON DELETE RESTRICT,
    source_id TEXT REFERENCES sources_information(id) ON DELETE RESTRICT,
    date_debut TEXT  CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT  CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    geometry BLOB,
    valid INTEGER  CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    mobilier_id TEXT REFERENCES mobilier(id) ON DELETE RESTRICT CHECK(length(mobilier_id)=36 AND mobilier_id=lower(mobilier_id) AND length(replace(mobilier_id,'-',''))=32 AND replace(mobilier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(mobilier_id,9,1)||substr(mobilier_id,14,1)||substr(mobilier_id,19,1)||substr(mobilier_id,24,1)='----'),
    cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT CHECK(length(cheminement_id)=36 AND cheminement_id=lower(cheminement_id) AND length(replace(cheminement_id,'-',''))=32 AND replace(cheminement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cheminement_id,9,1)||substr(cheminement_id,14,1)||substr(cheminement_id,19,1)||substr(cheminement_id,24,1)='----'),
    vegetation_id TEXT REFERENCES vegetation(id) ON DELETE RESTRICT CHECK(length(vegetation_id)=36 AND vegetation_id=lower(vegetation_id) AND length(replace(vegetation_id,'-',''))=32 AND replace(vegetation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(vegetation_id,9,1)||substr(vegetation_id,14,1)||substr(vegetation_id,19,1)||substr(vegetation_id,24,1)='----'),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    CHECK (date_fin >= date_debut),
    CONSTRAINT ck_desordre_cible_directe CHECK (((troncon_id IS NOT NULL) + (digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (mobilier_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL)) = 1)
) STRICT;

CREATE TABLE observations (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    desordre_id TEXT REFERENCES desordres(id) ON DELETE RESTRICT CHECK(length(desordre_id)=36 AND desordre_id=lower(desordre_id) AND length(replace(desordre_id,'-',''))=32 AND replace(desordre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(desordre_id,9,1)||substr(desordre_id,14,1)||substr(desordre_id,19,1)||substr(desordre_id,24,1)='----'),
    troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----'),
    ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT CHECK(length(ouvrage_hydraulique_id)=36 AND ouvrage_hydraulique_id=lower(ouvrage_hydraulique_id) AND length(replace(ouvrage_hydraulique_id,'-',''))=32 AND replace(ouvrage_hydraulique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_hydraulique_id,9,1)||substr(ouvrage_hydraulique_id,14,1)||substr(ouvrage_hydraulique_id,19,1)||substr(ouvrage_hydraulique_id,24,1)='----'),
    equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT CHECK(length(equipement_mesure_id)=36 AND equipement_mesure_id=lower(equipement_mesure_id) AND length(replace(equipement_mesure_id,'-',''))=32 AND replace(equipement_mesure_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(equipement_mesure_id,9,1)||substr(equipement_mesure_id,14,1)||substr(equipement_mesure_id,19,1)||substr(equipement_mesure_id,24,1)='----'),
    cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT CHECK(length(cheminement_id)=36 AND cheminement_id=lower(cheminement_id) AND length(replace(cheminement_id,'-',''))=32 AND replace(cheminement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cheminement_id,9,1)||substr(cheminement_id,14,1)||substr(cheminement_id,19,1)||substr(cheminement_id,24,1)='----'),
    mobilier_id TEXT REFERENCES mobilier(id) ON DELETE RESTRICT CHECK(length(mobilier_id)=36 AND mobilier_id=lower(mobilier_id) AND length(replace(mobilier_id,'-',''))=32 AND replace(mobilier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(mobilier_id,9,1)||substr(mobilier_id,14,1)||substr(mobilier_id,19,1)||substr(mobilier_id,24,1)='----'),
    vegetation_id TEXT REFERENCES vegetation(id) ON DELETE RESTRICT CHECK(length(vegetation_id)=36 AND vegetation_id=lower(vegetation_id) AND length(replace(vegetation_id,'-',''))=32 AND replace(vegetation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(vegetation_id,9,1)||substr(vegetation_id,14,1)||substr(vegetation_id,19,1)||substr(vegetation_id,24,1)='----'),
    ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT CHECK(length(ouvrage_particulier_id)=36 AND ouvrage_particulier_id=lower(ouvrage_particulier_id) AND length(replace(ouvrage_particulier_id,'-',''))=32 AND replace(ouvrage_particulier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_particulier_id,9,1)||substr(ouvrage_particulier_id,14,1)||substr(ouvrage_particulier_id,19,1)||substr(ouvrage_particulier_id,24,1)='----'),
    urgence_id TEXT REFERENCES urgences(id) ON DELETE RESTRICT,
    designation TEXT,
    date_observation TEXT NOT NULL CHECK(date_observation IS NULL OR (length(date_observation)=10 AND date(date_observation,'+0 days') IS date_observation)),
    evolution TEXT,
    suite TEXT,
    suite_apporter_id TEXT REFERENCES suites_apporter(id) ON DELETE RESTRICT,
    nombre_desordres INTEGER  CHECK(nombre_desordres BETWEEN -2147483648 AND 2147483647),
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    observateur TEXT,
    CONSTRAINT ck_cible_unique CHECK (((desordre_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (mobilier_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL)) = 1)
) STRICT;

CREATE TABLE photos (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    observation_id TEXT NOT NULL REFERENCES observations(id) ON DELETE RESTRICT CHECK(length(observation_id)=36 AND observation_id=lower(observation_id) AND length(replace(observation_id,'-',''))=32 AND replace(observation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(observation_id,9,1)||substr(observation_id,14,1)||substr(observation_id,19,1)||substr(observation_id,24,1)='----'),
    date_photo TEXT  CHECK(date_photo IS NULL OR (length(date_photo)=10 AND date(date_photo,'+0 days') IS date_photo)),
    designation TEXT,
    commentaire TEXT,
    valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1)),
    version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991),
    storage_key TEXT UNIQUE,
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    photographe TEXT
) STRICT;

CREATE TABLE ouvrages_hydrauliques__objets_lies (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ouvrage_hydraulique_id TEXT NOT NULL REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT CHECK(length(ouvrage_hydraulique_id)=36 AND ouvrage_hydraulique_id=lower(ouvrage_hydraulique_id) AND length(replace(ouvrage_hydraulique_id,'-',''))=32 AND replace(ouvrage_hydraulique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_hydraulique_id,9,1)||substr(ouvrage_hydraulique_id,14,1)||substr(ouvrage_hydraulique_id,19,1)||substr(ouvrage_hydraulique_id,24,1)='----'),
    cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT CHECK(length(cheminement_id)=36 AND cheminement_id=lower(cheminement_id) AND length(replace(cheminement_id,'-',''))=32 AND replace(cheminement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cheminement_id,9,1)||substr(cheminement_id,14,1)||substr(cheminement_id,19,1)||substr(cheminement_id,24,1)='----'),
    autre_ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT CHECK(length(autre_ouvrage_hydraulique_id)=36 AND autre_ouvrage_hydraulique_id=lower(autre_ouvrage_hydraulique_id) AND length(replace(autre_ouvrage_hydraulique_id,'-',''))=32 AND replace(autre_ouvrage_hydraulique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(autre_ouvrage_hydraulique_id,9,1)||substr(autre_ouvrage_hydraulique_id,14,1)||substr(autre_ouvrage_hydraulique_id,19,1)||substr(autre_ouvrage_hydraulique_id,24,1)='----'),
    ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT CHECK(length(ouvrage_particulier_id)=36 AND ouvrage_particulier_id=lower(ouvrage_particulier_id) AND length(replace(ouvrage_particulier_id,'-',''))=32 AND replace(ouvrage_particulier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_particulier_id,9,1)||substr(ouvrage_particulier_id,14,1)||substr(ouvrage_particulier_id,19,1)||substr(ouvrage_particulier_id,24,1)='----'),
    equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT CHECK(length(equipement_mesure_id)=36 AND equipement_mesure_id=lower(equipement_mesure_id) AND length(replace(equipement_mesure_id,'-',''))=32 AND replace(equipement_mesure_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(equipement_mesure_id,9,1)||substr(equipement_mesure_id,14,1)||substr(equipement_mesure_id,19,1)||substr(equipement_mesure_id,24,1)='----'),
    berge_id TEXT  CHECK(length(berge_id)=36 AND berge_id=lower(berge_id) AND length(replace(berge_id,'-',''))=32 AND replace(berge_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(berge_id,9,1)||substr(berge_id,14,1)||substr(berge_id,19,1)||substr(berge_id,24,1)='----'),
    berge_id_type TEXT GENERATED ALWAYS AS ('BERGE') STORED,
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    CONSTRAINT fk_ouvrage_lie_berge FOREIGN KEY (berge_id, berge_id_type)
        REFERENCES troncons(id, type_troncon_id) DEFERRABLE INITIALLY DEFERRED,
    CONSTRAINT ck_cible_ouvrage_hydraulique_liee CHECK (((cheminement_id IS NOT NULL) + (autre_ouvrage_hydraulique_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (berge_id IS NOT NULL) + (digue_id IS NOT NULL)) = 1)
) STRICT;

CREATE TABLE prestations (
    cours_eau_id TEXT REFERENCES cours_eau(id) ON DELETE RESTRICT CHECK(length(cours_eau_id)=36 AND cours_eau_id=lower(cours_eau_id) AND length(replace(cours_eau_id,'-',''))=32 AND replace(cours_eau_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cours_eau_id,9,1)||substr(cours_eau_id,14,1)||substr(cours_eau_id,19,1)||substr(cours_eau_id,24,1)='----'),
    digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----'),
    mobilier_id TEXT REFERENCES mobilier(id) ON DELETE RESTRICT CHECK(length(mobilier_id)=36 AND mobilier_id=lower(mobilier_id) AND length(replace(mobilier_id,'-',''))=32 AND replace(mobilier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(mobilier_id,9,1)||substr(mobilier_id,14,1)||substr(mobilier_id,19,1)||substr(mobilier_id,24,1)='----'),
    cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT CHECK(length(cheminement_id)=36 AND cheminement_id=lower(cheminement_id) AND length(replace(cheminement_id,'-',''))=32 AND replace(cheminement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cheminement_id,9,1)||substr(cheminement_id,14,1)||substr(cheminement_id,19,1)||substr(cheminement_id,24,1)='----'),
    vegetation_id TEXT REFERENCES vegetation(id) ON DELETE RESTRICT CHECK(length(vegetation_id)=36 AND vegetation_id=lower(vegetation_id) AND length(replace(vegetation_id,'-',''))=32 AND replace(vegetation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(vegetation_id,9,1)||substr(vegetation_id,14,1)||substr(vegetation_id,19,1)||substr(vegetation_id,24,1)='----'),
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    intitule TEXT,
    type_prestation_id TEXT NOT NULL REFERENCES types_prestations(id) ON DELETE RESTRICT CHECK(length(type_prestation_id)=36 AND type_prestation_id=lower(type_prestation_id) AND length(replace(type_prestation_id,'-',''))=32 AND replace(type_prestation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(type_prestation_id,9,1)||substr(type_prestation_id,14,1)||substr(type_prestation_id,19,1)||substr(type_prestation_id,24,1)='----'),
    prestataire_id TEXT NOT NULL REFERENCES prestataires(id) ON DELETE RESTRICT CHECK(length(prestataire_id)=36 AND prestataire_id=lower(prestataire_id) AND length(replace(prestataire_id,'-',''))=32 AND replace(prestataire_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(prestataire_id,9,1)||substr(prestataire_id,14,1)||substr(prestataire_id,19,1)||substr(prestataire_id,24,1)='----'),
    statut_id TEXT NOT NULL REFERENCES statuts_prestations(id) ON DELETE RESTRICT CHECK(length(statut_id)=36 AND statut_id=lower(statut_id) AND length(replace(statut_id,'-',''))=32 AND replace(statut_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(statut_id,9,1)||substr(statut_id,14,1)||substr(statut_id,19,1)||substr(statut_id,24,1)='----'),
    date_debut TEXT NOT NULL CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut)),
    date_fin TEXT NOT NULL CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin)),
    quantite TEXT  CHECK(quantite IS NULL OR (CASE WHEN json_valid(quantite) THEN json_type(quantite) IN ('integer','real') ELSE quantite IN ('NaN','Infinity','-Infinity') END)),
    unite TEXT,
    description TEXT,
    position TEXT NOT NULL DEFAULT 'Indéfini' CONSTRAINT prestations_position_values CHECK (position IN ('Berge','Talus côté rivière / stockage','Crête','Talus côté terre','Indéfini')),
    rive TEXT NOT NULL DEFAULT 'Indéfinie' CONSTRAINT prestations_rive_values CHECK (rive IN ('Gauche','Droite','Les deux','Indéfinie')),
    photo_1 TEXT,
    photo_1_commentaire TEXT,
    photo_2 TEXT,
    photo_2_commentaire TEXT,
    geom BLOB,
    technicien_id TEXT NOT NULL REFERENCES techniciens(id) ON DELETE RESTRICT CHECK(length(technicien_id)=36 AND technicien_id=lower(technicien_id) AND length(replace(technicien_id,'-',''))=32 AND replace(technicien_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(technicien_id,9,1)||substr(technicien_id,14,1)||substr(technicien_id,19,1)||substr(technicien_id,24,1)='----'),
    cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-')))),
    modifie_par TEXT,
    date_modification TEXT  CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-')))),
    controle_rattachement TEXT GENERATED ALWAYS AS (CASE WHEN (cours_eau_id IS NOT NULL OR digue_id IS NOT NULL OR troncon_id IS NOT NULL OR ah_stockage_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_section_id IS NOT NULL OR site_terrestre_id IS NOT NULL OR mobilier_id IS NOT NULL OR cheminement_id IS NOT NULL OR vegetation_id IS NOT NULL) AND (position='Indéfini' AND rive='Indéfinie' OR cours_eau_id IS NOT NULL OR digue_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_section_id IS NOT NULL) THEN id ELSE '' END) VIRTUAL REFERENCES prestations(id) DEFERRABLE INITIALLY DEFERRED,
    nombre_points INTEGER  CHECK(nombre_points BETWEEN -2147483648 AND 2147483647),
    longueur_m REAL,
    surface_m2 REAL,
    surface_ha REAL GENERATED ALWAYS AS(surface_m2/10000.0) STORED,
    type_geometrie TEXT,
    type_geometrie_postgis TEXT,
    possede_geometrie INTEGER NOT NULL DEFAULT false CHECK(possede_geometrie IN (0,1)),
    origine_mesures TEXT NOT NULL DEFAULT 'Aucune géométrie',
    ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    CHECK(date_fin >= date_debut),
    CONSTRAINT prestations_geom_contract CHECK(geom IS NULL OR (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND ST_SRID(geom)=/*storage_srid*/2154 AND CoordDimension(geom)='XY' AND GeometryType(geom) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON'))),
    CONSTRAINT prestations_direct_modes
CHECK (((cours_eau_id IS NOT NULL) + (digue_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (mobilier_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL))<=1),
    CONSTRAINT prestations_direct_geometry
CHECK ((cours_eau_id IS NULL AND digue_id IS NULL AND troncon_id IS NULL AND site_terrestre_id IS NULL AND ah_section_id IS NULL) OR geom IS NOT NULL),
    CONSTRAINT prestations_site_multi_geometry
CHECK (site_terrestre_id IS NULL OR GeometryType(geom) IN
       ('MULTIPOINT','MULTILINESTRING','MULTIPOLYGON'))
) STRICT;

CREATE TABLE contour_administratif (
    id INTEGER PRIMARY KEY CHECK(id=1),
    geom BLOB NOT NULL CHECK(ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0)
) STRICT;

CREATE TABLE bassin_hydrographique (
    id INTEGER PRIMARY KEY CHECK(id=1),
    geom BLOB NOT NULL CHECK(ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0)
) STRICT;

-- Typmods, SRID et index R-tree.

SELECT RecoverGeometryColumn('communes','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');

SELECT RecoverGeometryColumn('ah_stockage','geom',/*storage_srid*/2154,'POLYGON','XY');

SELECT RecoverGeometryColumn('ah_ouvrage','geom',/*storage_srid*/2154,'LINESTRING','XY');

SELECT RecoverGeometryColumn('sites_terrestres','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');

SELECT RecoverGeometryColumn('cours_eau','geom',/*storage_srid*/2154,'MULTILINESTRING','XY');

SELECT RecoverGeometryColumn('digues_reperes','geom_reference',/*storage_srid*/2154,'LINESTRING','XY');

SELECT RecoverGeometryColumn('ah_sections','geom_reference',/*storage_srid*/2154,'LINESTRING','XY');

SELECT RecoverGeometryColumn('troncons','geometry',/*storage_srid*/2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('troncons','geometry_reperage',/*storage_srid*/2154,'LINESTRING','XY');

SELECT RecoverGeometryColumn('mobilier','geometry',/*storage_srid*/2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('cheminements','geometry',/*storage_srid*/2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('vegetation','geometry',/*storage_srid*/2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('ouvrages_particuliers','geometry',/*storage_srid*/2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('equipements_mesure','geometry',/*storage_srid*/2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('ouvrages_hydrauliques','geometry',/*storage_srid*/2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('desordres','geometry',/*storage_srid*/2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('prestations','geom',/*storage_srid*/2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('contour_administratif','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');

SELECT RecoverGeometryColumn('bassin_hydrographique','geom',/*storage_srid*/2154,'MULTIPOLYGON','XY');

SELECT CreateSpatialIndex('ah_ouvrage','geom');

CREATE INDEX ah_sections_cours_eau_idx ON ah_sections (cours_eau_id);

SELECT CreateSpatialIndex('ah_sections','geom_reference');

SELECT CreateSpatialIndex('ah_stockage','geom');

CREATE INDEX cheminements_ah_ouvrage_id_idx ON cheminements (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);

CREATE INDEX cheminements_ah_section_id_idx ON cheminements (ah_section_id) WHERE (ah_section_id IS NOT NULL);

CREATE INDEX cheminements_ah_stockage_id_idx ON cheminements (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);

SELECT CreateSpatialIndex('cheminements','geometry');

CREATE INDEX cheminements_site_terrestre_id_idx ON cheminements (site_terrestre_id) WHERE (site_terrestre_id IS NOT NULL);

CREATE INDEX cheminements_troncon_id_idx ON cheminements (troncon_id) WHERE (troncon_id IS NOT NULL);

SELECT CreateSpatialIndex('communes','geom');

SELECT CreateSpatialIndex('cours_eau','geom');

CREATE INDEX desordres_ah_ouvrage_id_idx ON desordres (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);

CREATE INDEX desordres_ah_section_id_idx ON desordres (ah_section_id) WHERE (ah_section_id IS NOT NULL);

CREATE INDEX desordres_ah_stockage_id_idx ON desordres (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);

CREATE INDEX desordres_cheminement_id_idx ON desordres (cheminement_id) WHERE (cheminement_id IS NOT NULL);

CREATE INDEX desordres_digue_id_idx ON desordres (digue_id) WHERE (digue_id IS NOT NULL);

CREATE INDEX desordres_equipement_mesure_id_idx ON desordres (equipement_mesure_id) WHERE (equipement_mesure_id IS NOT NULL);

SELECT CreateSpatialIndex('desordres','geometry');

CREATE INDEX desordres_mobilier_id_idx ON desordres (mobilier_id) WHERE (mobilier_id IS NOT NULL);

CREATE INDEX desordres_ouvrage_hydraulique_id_idx ON desordres (ouvrage_hydraulique_id) WHERE (ouvrage_hydraulique_id IS NOT NULL);

CREATE INDEX desordres_ouvrage_particulier_id_idx ON desordres (ouvrage_particulier_id) WHERE (ouvrage_particulier_id IS NOT NULL);

CREATE INDEX desordres_site_terrestre_id_idx ON desordres (site_terrestre_id) WHERE (site_terrestre_id IS NOT NULL);

CREATE INDEX desordres_troncon_id_idx ON desordres (troncon_id) WHERE (troncon_id IS NOT NULL);

CREATE INDEX desordres_vegetation_id_idx ON desordres (vegetation_id) WHERE (vegetation_id IS NOT NULL);

CREATE INDEX digues_systeme_endiguement_idx ON digues (systeme_endiguement_id);

CREATE INDEX digues_reperes_digue_idx ON digues_reperes (digue_id);

SELECT CreateSpatialIndex('digues_reperes','geom_reference');

CREATE INDEX digues_reperes_riviere_rive_idx ON digues_reperes (riviere_id, rive);

SELECT CreateSpatialIndex('equipements_mesure','geometry');

CREATE INDEX equipements_mesure_troncon_id_idx ON equipements_mesure (troncon_id) WHERE (troncon_id IS NOT NULL);

CREATE INDEX mobilier_ah_ouvrage_id_idx ON mobilier (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);

CREATE INDEX mobilier_ah_section_id_idx ON mobilier (ah_section_id) WHERE (ah_section_id IS NOT NULL);

CREATE INDEX mobilier_ah_stockage_id_idx ON mobilier (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);

SELECT CreateSpatialIndex('mobilier','geometry');

CREATE INDEX mobilier_site_terrestre_id_idx ON mobilier (site_terrestre_id) WHERE (site_terrestre_id IS NOT NULL);

CREATE INDEX mobilier_troncon_id_idx ON mobilier (troncon_id) WHERE (troncon_id IS NOT NULL);

CREATE INDEX observations_ah_ouvrage_id_idx ON observations (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);

CREATE INDEX observations_ah_section_id_idx ON observations (ah_section_id) WHERE (ah_section_id IS NOT NULL);

CREATE INDEX observations_ah_stockage_id_idx ON observations (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);

CREATE INDEX observations_cheminement_id_idx ON observations (cheminement_id) WHERE (cheminement_id IS NOT NULL);

CREATE INDEX observations_desordre_id_idx ON observations (desordre_id) WHERE (desordre_id IS NOT NULL);

CREATE INDEX observations_equipement_mesure_id_idx ON observations (equipement_mesure_id) WHERE (equipement_mesure_id IS NOT NULL);

CREATE INDEX observations_mobilier_id_idx ON observations (mobilier_id) WHERE (mobilier_id IS NOT NULL);

CREATE INDEX observations_ouvrage_hydraulique_id_idx ON observations (ouvrage_hydraulique_id) WHERE (ouvrage_hydraulique_id IS NOT NULL);

CREATE INDEX observations_ouvrage_particulier_id_idx ON observations (ouvrage_particulier_id) WHERE (ouvrage_particulier_id IS NOT NULL);

CREATE INDEX observations_site_terrestre_id_idx ON observations (site_terrestre_id) WHERE (site_terrestre_id IS NOT NULL);

CREATE INDEX observations_troncon_id_idx ON observations (troncon_id) WHERE (troncon_id IS NOT NULL);

CREATE INDEX observations_vegetation_id_idx ON observations (vegetation_id) WHERE (vegetation_id IS NOT NULL);

CREATE INDEX ouvrages_hydrauliques_ah_ouvrage_id_idx ON ouvrages_hydrauliques (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);

CREATE INDEX ouvrages_hydrauliques_ah_stockage_id_idx ON ouvrages_hydrauliques (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);

SELECT CreateSpatialIndex('ouvrages_hydrauliques','geometry');

CREATE INDEX ouvrages_hydrauliques_troncon_id_idx ON ouvrages_hydrauliques (troncon_id) WHERE (troncon_id IS NOT NULL);

CREATE INDEX ouvrages_hydrauliques__objets__autre_ouvrage_hydraulique_id_idx ON ouvrages_hydrauliques__objets_lies (autre_ouvrage_hydraulique_id) WHERE (autre_ouvrage_hydraulique_id IS NOT NULL);

CREATE INDEX ouvrages_hydrauliques__objets_lies_berge_id_idx ON ouvrages_hydrauliques__objets_lies (berge_id) WHERE (berge_id IS NOT NULL);

CREATE INDEX ouvrages_hydrauliques__objets_lies_cheminement_id_idx ON ouvrages_hydrauliques__objets_lies (cheminement_id) WHERE (cheminement_id IS NOT NULL);

CREATE INDEX ouvrages_hydrauliques__objets_lies_digue_id_idx ON ouvrages_hydrauliques__objets_lies (digue_id) WHERE (digue_id IS NOT NULL);

CREATE INDEX ouvrages_hydrauliques__objets_lies_equipement_mesure_id_idx ON ouvrages_hydrauliques__objets_lies (equipement_mesure_id) WHERE (equipement_mesure_id IS NOT NULL);

CREATE INDEX ouvrages_hydrauliques__objets_lies_ouvrage_hydraulique_id_idx ON ouvrages_hydrauliques__objets_lies (ouvrage_hydraulique_id);

CREATE INDEX ouvrages_hydrauliques__objets_lies_ouvrage_particulier_id_idx ON ouvrages_hydrauliques__objets_lies (ouvrage_particulier_id) WHERE (ouvrage_particulier_id IS NOT NULL);

SELECT CreateSpatialIndex('ouvrages_particuliers','geometry');

CREATE INDEX ouvrages_particuliers_troncon_id_idx ON ouvrages_particuliers (troncon_id) WHERE (troncon_id IS NOT NULL);

CREATE INDEX photos_observation_id_idx ON photos (observation_id);

CREATE INDEX prestations_ah_ouvrage_id_idx ON prestations (ah_ouvrage_id);

CREATE INDEX prestations_ah_section_id_idx ON prestations (ah_section_id);

CREATE INDEX prestations_ah_stockage_id_idx ON prestations (ah_stockage_id);

CREATE INDEX prestations_cheminement_id_idx ON prestations (cheminement_id) WHERE (cheminement_id IS NOT NULL);

CREATE INDEX prestations_cours_eau_id_idx ON prestations (cours_eau_id);

CREATE INDEX prestations_digue_id_idx ON prestations (digue_id);

SELECT CreateSpatialIndex('prestations','geom');

CREATE INDEX prestations_mobilier_id_idx ON prestations (mobilier_id) WHERE (mobilier_id IS NOT NULL);

CREATE INDEX prestations_prestataire_idx ON prestations (prestataire_id);

CREATE INDEX prestations_site_terrestre_id_idx ON prestations (site_terrestre_id);

CREATE INDEX prestations_statut_idx ON prestations (statut_id);

CREATE INDEX prestations_technicien_idx ON prestations (technicien_id);

CREATE INDEX prestations_troncon_id_idx ON prestations (troncon_id) WHERE (troncon_id IS NOT NULL);

CREATE INDEX prestations_type_idx ON prestations (type_prestation_id);

CREATE INDEX prestations_vegetation_id_idx ON prestations (vegetation_id) WHERE (vegetation_id IS NOT NULL);

SELECT CreateSpatialIndex('sites_terrestres','geom');

CREATE INDEX troncons_digue_id_idx ON troncons (digue_id);

SELECT CreateSpatialIndex('troncons','geometry');

SELECT CreateSpatialIndex('troncons','geometry_reperage');

CREATE INDEX vegetation_ah_ouvrage_id_idx ON vegetation (ah_ouvrage_id) WHERE (ah_ouvrage_id IS NOT NULL);

CREATE INDEX vegetation_ah_section_id_idx ON vegetation (ah_section_id) WHERE (ah_section_id IS NOT NULL);

CREATE INDEX vegetation_ah_stockage_id_idx ON vegetation (ah_stockage_id) WHERE (ah_stockage_id IS NOT NULL);

SELECT CreateSpatialIndex('vegetation','geometry');

CREATE INDEX vegetation_site_terrestre_id_idx ON vegetation (site_terrestre_id) WHERE (site_terrestre_id IS NOT NULL);

CREATE INDEX vegetation_troncon_id_idx ON vegetation (troncon_id) WHERE (troncon_id IS NOT NULL);

-- Support technique commun aux contrôles et clichés hydrographiques.
CREATE VIEW _axes AS
SELECT id, nom, geom, ST_GeometryN(geom,1) AS ligne,
       MD5Checksum(lower(AsEWKB(geom))) AS signature,
       coalesce(direction=1 AND valide=1 AND ST_IsSimple(ST_GeometryN(geom,1))=1
           AND ST_IsClosed(ST_GeometryN(geom,1))=0 AND ST_Length(geom)>0,0) AS admissible
FROM cours_eau;

CREATE VIEW prestations_carte AS
SELECT
    p.id,
    p.intitule,
    p.type_prestation_id,
    p.prestataire_id,
    p.statut_id,
    p.date_debut,
    p.date_fin,
    p.quantite,
    p.unite,
    p.description,
    p.photo_1,
    p.photo_1_commentaire,
    p.photo_2,
    p.photo_2_commentaire,
    COALESCE(p.geom, s.geom, o.geom, m.geometry, ch.geometry, v.geometry) AS geom,
    p.date_modification,
    p.modifie_par,
    p.technicien_id,
    p.position,
    p.rive,
    p.cours_eau_id,
    p.digue_id,
    p.ah_stockage_id,
    p.ah_ouvrage_id,
    p.site_terrestre_id,
    p.troncon_id, p.mobilier_id, p.cheminement_id, p.vegetation_id,
    p.nombre_points,
    p.longueur_m,
    p.surface_m2,
    p.surface_ha,
    p.type_geometrie,
    p.type_geometrie_postgis,
    p.possede_geometrie,
    p.origine_mesures,
    p.ah_section_id
FROM prestations p
LEFT JOIN mobilier m ON m.id=p.mobilier_id
LEFT JOIN cheminements ch ON ch.id=p.cheminement_id
LEFT JOIN vegetation v ON v.id=p.vegetation_id
LEFT JOIN ah_stockage s ON s.id=p.ah_stockage_id
LEFT JOIN ah_ouvrage o ON o.id=p.ah_ouvrage_id;

CREATE VIEW prestations_fiches AS
SELECT
    p.id,
    p.intitule,
    tp.libelle AS type_prestation,
    pr.nom AS prestataire,
    s.libelle AS statut,
    NULLIF(trim(coalesce(trim(t.prenom),'') || ' ' || coalesce(trim(t.nom),'')), '') AS technicien,
    p.date_debut,
    p.date_fin,
    p.quantite,
    p.unite,
    p.description,
    p.photo_1,
    p.photo_1_commentaire,
    p.photo_2,
    p.photo_2_commentaire,
    p.type_prestation_id,
    p.prestataire_id,
    p.statut_id,
    p.technicien_id,
    p.date_modification,
    p.type_geometrie,
    p.type_geometrie_postgis,
    p.possede_geometrie,
    p.longueur_m,
    p.surface_m2,
    p.surface_ha,
    p.modifie_par,
    p.position,
    p.rive,
    p.cours_eau_id, p.digue_id, p.ah_stockage_id, p.ah_ouvrage_id, p.site_terrestre_id, p.troncon_id, p.mobilier_id, p.cheminement_id, p.vegetation_id,
    p.nombre_points,
    p.origine_mesures,
    p.ah_section_id
FROM prestations AS p
JOIN types_prestations AS tp ON tp.id = p.type_prestation_id
JOIN prestataires AS pr ON pr.id = p.prestataire_id
JOIN statuts_prestations AS s ON s.id = p.statut_id
JOIN techniciens AS t ON t.id = p.technicien_id;

CREATE VIEW digues_carte AS
SELECT s.id, s.digue_id, d.nom AS digue_nom, s.riviere_id, r.nom AS riviere_nom,
       s.rive, s.debut_fraction, s.fin_fraction,
       s.geom_reference AS geom,
       CASE
           WHEN r.signature
                IS DISTINCT FROM s.geom_riviere_signature
           THEN 'REFERENTIEL_MODIFIE'
           WHEN NOT r.admissible
           THEN 'COURS_EAU_NON_QUALIFIE'
           ELSE 'CONFORME'
       END AS etat_referentiel
FROM digues_reperes AS s
JOIN digues AS d ON d.id = s.digue_id
JOIN _axes AS r ON r.id = s.riviere_id;

CREATE VIEW ah_sections_carte AS
SELECT s.id,s.ah_id,s.cours_eau_id,s.debut_fraction,s.fin_fraction,s.geom_reference,
       s.geom_cours_eau_signature,s.revision_validation,s.valide_par,s.date_validation,
       s.commentaire,s.modifie_par,s.date_modification, s.geom_reference AS geom,
       r.signature=s.geom_cours_eau_signature AS signature_conforme,
       r.admissible AS cours_eau_qualifie,
       CASE WHEN r.signature IS DISTINCT FROM s.geom_cours_eau_signature
                THEN 'REFERENTIEL_MODIFIE'
            WHEN NOT r.admissible
                THEN 'COURS_EAU_NON_QUALIFIE'
            ELSE 'CONFORME' END AS etat_reference
FROM ah_sections s JOIN _axes r ON r.id=s.cours_eau_id;

CREATE VIEW prestations__ah AS
SELECT substr(h,1,8)||'-'||substr(h,9,4)||'-'||substr(h,13,4)||'-'||substr(h,17,4)||'-'||substr(h,21) AS id, prestation_id, ah_id
FROM (
SELECT MD5Checksum('prestations__ah:' || links.prestation_id || ':' || links.ah_id) AS h,
       links.prestation_id, links.ah_id
FROM (
    SELECT l.id AS prestation_id, s.ah_id
    FROM prestations AS l
    JOIN ah_stockage AS s ON s.id = l.ah_stockage_id
    UNION
    SELECT l.id AS prestation_id, o.ah_id
    FROM prestations AS l
    JOIN ah_ouvrage AS o ON o.id = l.ah_ouvrage_id
    UNION
    SELECT l.id AS prestation_id, s.ah_id
    FROM prestations AS l
    JOIN ah_sections AS s ON s.id = l.ah_section_id
) AS links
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
    JOIN mobilier enfant ON enfant.id=p.mobilier_id WHERE enfant.site_terrestre_id IS NOT NULL
    UNION ALL
    SELECT p.id, enfant.site_terrestre_id FROM prestations p
    JOIN cheminements enfant ON enfant.id=p.cheminement_id WHERE enfant.site_terrestre_id IS NOT NULL
    UNION ALL
    SELECT p.id, enfant.site_terrestre_id FROM prestations p
    JOIN vegetation enfant ON enfant.id=p.vegetation_id WHERE enfant.site_terrestre_id IS NOT NULL
) AS links
);

-- Projection technique pour les recalculs sur la fiche et ses cinq parents.
CREATE VIEW _mesures AS
WITH support AS (
    SELECT c.id, c.geom, GeometryType(c.geom) AS type,
           (c.geom IS NOT NULL AND ST_IsEmpty(c.geom)=0) AS presente,
           p.geom IS NOT NULL AS propre
    FROM prestations_carte c JOIN prestations p ON p.id=c.id
)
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
        WHEN 'GEOMETRYCOLLECTION' THEN 'ST_GeometryCollection' END AS type_geometrie_postgis,
    presente AS possede_geometrie, CASE WHEN NOT presente THEN 'Aucune géométrie'
        WHEN propre THEN 'Prestation' ELSE 'Patrimoine de rattachement' END AS origine_mesures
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

CREATE VIEW qgis_digues_carte AS
SELECT v.*,b.rowid AS qgis_fid
FROM digues_carte v JOIN digues_reperes b ON b.id=v.id;

CREATE VIEW qgis_ah_sections_carte AS
SELECT v.*,b.rowid AS qgis_fid
FROM ah_sections_carte v JOIN ah_sections b ON b.id=v.id;

CREATE VIEW qgis_prestations_fiches AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_fiches v JOIN prestations p ON p.id=v.id;

CREATE VIEW qgis_prestations__ah AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations__ah v JOIN prestations p ON p.id=v.prestation_id;

CREATE VIEW qgis_prestations__sites_terrestres AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations__sites_terrestres v JOIN prestations p ON p.id=v.prestation_id;

INSERT INTO views_geometry_columns VALUES
('qgis_digues_carte','geom','qgis_fid','digues_reperes','geom_reference',1),
('qgis_ah_sections_carte','geom','qgis_fid','ah_sections','geom_reference',1);

CREATE VIEW qgis_prestations_carte_points AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_carte v JOIN prestations p ON p.id=v.id
WHERE ST_Dimension(v.geom)=0;

CREATE VIEW qgis_mobilier_points AS
SELECT *,rowid AS qgis_fid FROM mobilier
WHERE ST_Dimension(geometry)=0;

CREATE VIEW qgis_cheminements_points AS
SELECT *,rowid AS qgis_fid FROM cheminements
WHERE ST_Dimension(geometry)=0;

CREATE VIEW qgis_vegetation_points AS
SELECT *,rowid AS qgis_fid FROM vegetation
WHERE ST_Dimension(geometry)=0;

CREATE VIEW qgis_prestations_carte_lignes AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_carte v JOIN prestations p ON p.id=v.id
WHERE ST_Dimension(v.geom)=1;

CREATE VIEW qgis_mobilier_lignes AS
SELECT *,rowid AS qgis_fid FROM mobilier
WHERE ST_Dimension(geometry)=1;

CREATE VIEW qgis_cheminements_lignes AS
SELECT *,rowid AS qgis_fid FROM cheminements
WHERE ST_Dimension(geometry)=1;

CREATE VIEW qgis_vegetation_lignes AS
SELECT *,rowid AS qgis_fid FROM vegetation
WHERE ST_Dimension(geometry)=1;

CREATE VIEW qgis_prestations_carte_polygones AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_carte v JOIN prestations p ON p.id=v.id
WHERE ST_Dimension(v.geom)=2;

CREATE VIEW qgis_mobilier_polygones AS
SELECT *,rowid AS qgis_fid FROM mobilier
WHERE ST_Dimension(geometry)=2;

CREATE VIEW qgis_cheminements_polygones AS
SELECT *,rowid AS qgis_fid FROM cheminements
WHERE ST_Dimension(geometry)=2;

CREATE VIEW qgis_vegetation_polygones AS
SELECT *,rowid AS qgis_fid FROM vegetation
WHERE ST_Dimension(geometry)=2;

INSERT INTO views_geometry_columns VALUES
('qgis_prestations_carte_points','geom','qgis_fid','_qgis_types','points',1),
('qgis_mobilier_points','geometry','qgis_fid','_qgis_types','points',1),
('qgis_cheminements_points','geometry','qgis_fid','_qgis_types','points',1),
('qgis_vegetation_points','geometry','qgis_fid','_qgis_types','points',1),
('qgis_prestations_carte_lignes','geom','qgis_fid','_qgis_types','lignes',1),
('qgis_mobilier_lignes','geometry','qgis_fid','_qgis_types','lignes',1),
('qgis_cheminements_lignes','geometry','qgis_fid','_qgis_types','lignes',1),
('qgis_vegetation_lignes','geometry','qgis_fid','_qgis_types','lignes',1),
('qgis_prestations_carte_polygones','geom','qgis_fid','_qgis_types','polygones',1),
('qgis_mobilier_polygones','geometry','qgis_fid','_qgis_types','polygones',1),
('qgis_cheminements_polygones','geometry','qgis_fid','_qgis_types','polygones',1),
('qgis_vegetation_polygones','geometry','qgis_fid','_qgis_types','polygones',1);

INSERT INTO prestations_categorie (id, libelle, ordre) VALUES
    ('4946680e-3547-5f25-8508-2929a7f7a79e', 'Entretien manuel', 2),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'Génie écologique', 3),
    ('ae1b972a-e127-5216-9660-7c66583eb893', 'Plantations', 4),
    ('cf2572fb-9365-5ac5-bdf4-0d66581d9aaa', 'Entretien mécanique', 1);
INSERT INTO types_prestations (categorie_id, id, code, libelle, actif) VALUES
    ('cf2572fb-9365-5ac5-bdf4-0d66581d9aaa', '272003ca-7006-5f4b-b5ac-f6d84281a3e2', 'CURAGE', 'Curage', true),
    ('4946680e-3547-5f25-8508-2929a7f7a79e', '6d6fa494-e36e-5ba5-bc50-dbf256d4fc7d', 'ELAGAGE', 'Élagage', true),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'aae7d72e-377e-5cd8-a0fb-326d7bd03c5a', 'SUIVI', 'Suivi de milieu', true),
    ('cf2572fb-9365-5ac5-bdf4-0d66581d9aaa', 'b6ea0cbd-54ef-5bb8-9cc4-42af05fe876e', 'FAUCHE', 'Fauche', true),
    ('4946680e-3547-5f25-8508-2929a7f7a79e', 'cf98e704-4949-54b9-aa02-b65b55e8b83d', 'EMBACLES', 'Retrait d’embâcles', true),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'd2fa2842-9125-5f4a-ad3f-0adffead207c', 'ETUDE', 'Étude', true),
    ('cf2572fb-9365-5ac5-bdf4-0d66581d9aaa', 'd8737de6-7a5e-5892-afc4-b51f5e882e26', 'DEBROUSSAILLAGE', 'Débroussaillage', true),
    ('60410105-fbdd-5890-9d20-a331b4e61e88', 'da65d85b-ecf1-5481-bd2a-a47cf9b14544', 'RESTAURATION', 'Restauration écologique', true),
    ('ae1b972a-e127-5216-9660-7c66583eb893', 'e2659d31-52c3-5f87-884e-56eedd7e1ee9', 'PLANTATION', 'Plantation', true);
INSERT INTO statuts_prestations (id, code, libelle) VALUES
    ('58554fd0-fcc2-45b6-aa19-cc4a897af3fb', 'PLANIFIE', 'Planifié'),
    ('9ee713ca-13a1-4358-b5d8-fa79627fc256', 'EN_COURS', 'En cours'),
    ('421801d8-30be-4a5a-8e18-cb2b9ac0ea37', 'TERMINE', 'Terminé'),
    ('fdd48590-aace-4693-946e-80c1f4d8693f', 'ANNULE', 'Annulé');
INSERT INTO categories_desordre (id, libelle, abrege, designation) VALUES
    ('RefCategorieDesordre:1', 'Érosion externe', 'ERX', '1'),
    ('RefCategorieDesordre:2', 'Érosion interne', 'ERI', '2'),
    ('RefCategorieDesordre:3', 'Désordre affectant la structure', 'DAF', '3'),
    ('RefCategorieDesordre:4', 'Brèche', 'BRE', '4'),
    ('RefCategorieDesordre:5', 'Conditions d''entretien de la digue, détérioration des équipements, activités illégales, gêne à la gestion', 'ENT', '5'),
    ('RefCategorieDesordre:6', 'Autre', 'AUT', '6'),
    ('RefCategorieDesordre:7', 'Défaut sur dispositif de protection', 'DDP', '7');
INSERT INTO cotes (id, designation, abrege, libelle) VALUES
    ('RefCote:1', '1', 'RIV', 'Rivière'),
    ('RefCote:2', '2', 'TER', 'Terre'),
    ('RefCote:3', '3', 'E/C', 'Etang/Canal'),
    ('RefCote:4', '4', 'MER', 'Mer'),
    ('RefCote:5', '5', 'DEU', 'Deux côtés de la digue'),
    ('RefCote:6', '6', 'CRE', 'Crête'),
    ('RefCote:7', '7', 'AMT', 'Amont'),
    ('RefCote:8', '8', 'AVL', 'Aval'),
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
    ('RefMateriau:2', 'GRA', 'Graviers (concassé 0.33 mm)', '2'),
    ('RefMateriau:3', 'PMA', 'Pierres Maçonnées', '3'),
    ('RefMateriau:4', 'PSE', 'Pierres Sèches', '4'),
    ('RefMateriau:5', 'BET', 'Béton', '5'),
    ('RefMateriau:6', 'BOI', 'Bois', '6'),
    ('RefMateriau:7', 'VET', 'Revêtement végétalisé', '7'),
    ('RefMateriau:8', 'ACI', 'Acier', '8'),
    ('RefMateriau:9', 'ENB', 'Enrobé', '9'),
    ('RefMateriau:10', 'REM', 'Remblais', '10'),
    ('RefMateriau:11', 'ROD', 'Roche déversée', '11'),
    ('RefMateriau:12', 'ROA', 'Roche appareillée', '12'),
    ('RefMateriau:13', 'ROB', 'Roche bétonnée', '13'),
    ('RefMateriau:14', 'NAT', 'Lit naturel du fossé', '14'),
    ('RefMateriau:15', 'TVB', 'Tout Venant Brut', '15'),
    ('RefMateriau:16', 'CON', 'Concassé 0.80 mm', '16'),
    ('RefMateriau:17', 'DEC', 'Déchets de carrière en 0/400mm', '17'),
    ('RefMateriau:18', 'MOE', 'Moellons', '18'),
    ('RefMateriau:19', 'PBJ', 'Plaques de béton jointives', '19'),
    ('RefMateriau:21', 'PAV', 'Pavés', '21'),
    ('RefMateriau:22', 'SAB', 'Sables', '22'),
    ('RefMateriau:23', 'LIM', 'Limons', '23'),
    ('RefMateriau:24', 'LSB', 'Limons et sables', '24'),
    ('RefMateriau:25', 'SIL', 'Silts', '25'),
    ('RefMateriau:26', 'GOM', 'Géomembrane', '26'),
    ('RefMateriau:27', 'GEO', 'Géotextile', '27'),
    ('RefMateriau:28', 'DEB', 'Dé bétonné', '28'),
    ('RefMateriau:29', 'GAL', 'Galets 0/100 mm', '29'),
    ('RefMateriau:30', 'PJK', 'Panneaux JK', '30'),
    ('RefMateriau:31', 'FRA', 'Fraisat recyclé', '31'),
    ('RefMateriau:32', 'GRI', 'Grillage', '32'),
    ('RefMateriau:33', 'TUY', 'Tuyau drain', '33'),
    ('RefMateriau:34', 'SCH', 'Schiste 0/100 mm', '34'),
    ('RefMateriau:35', 'BEC', 'Bentonite-ciment', '35'),
    ('RefMateriau:36', 'VGE', 'Végétalisé, enherbé', '36'),
    ('RefMateriau:37', 'VGA', 'Végétalisé, arbustif', '37'),
    ('RefMateriau:38', 'VGB', 'Végétalisé, boisé', '38'),
    ('RefMateriau:39', 'ARG', 'Argile', '39'),
    ('RefMateriau:40', 'MAD', 'Matériau drainant', '40'),
    ('RefMateriau:99', 'IND', 'Indéfini', '99');
INSERT INTO natures_structure (id, code, libelle, designation) VALUES
    ('RefNature:1', 'ABR', 'Absence de revêtement', '1'),
    ('RefNature:2', 'RVT', 'Revêtement', '2'),
    ('RefNature:3', 'PAL', 'Palplanche', '3'),
    ('RefNature:4', 'PIX', 'Pieux', '4'),
    ('RefNature:5', 'RVH', 'Ouvrage de revanche', '5'),
    ('RefNature:6', 'MUR', 'Mur de soutènement', '6'),
    ('RefNature:7', 'DEV', 'Déversoir', '7'),
    ('RefNature:8', 'GAB', 'Gabion', '8'),
    ('RefNature:9', 'ENR', 'Enrochement', '9'),
    ('RefNature:10', 'OUP', 'Ouvrage parafouille', '10'),
    ('RefNature:11', 'FOS', 'Fossé (ou contre-fossé) côté terre en pied de digue', '11'),
    ('RefNature:12', 'FOM', 'Fondation meuble', '12'),
    ('RefNature:13', 'FOR', 'Fondation rocheuse', '13'),
    ('RefNature:14', 'ZUR', 'Zone urbanisée', '14'),
    ('RefNature:15', 'CDD', 'Corps de digue', '15'),
    ('RefNature:16', 'PER', 'Perré', '16'),
    ('RefNature:17', 'REM', 'Remblai', '17'),
    ('RefNature:18', 'PAR', 'Paroi étanche', '18'),
    ('RefNature:19', 'ZDP', 'Zone de dissipation (déversoir)', '19'),
    ('RefNature:20', 'SEU', 'Seuil (déversoir)', '20'),
    ('RefNature:21', 'DIF', 'Dispositif fusible (déversoir)', '21'),
    ('RefNature:99', 'IND', 'Indéfini', '99');
INSERT INTO positions (id, designation, abrege, libelle) VALUES
    ('RefPosition:3', '3', 'PDI', 'Pied de digue'),
    ('RefPosition:4', '4', 'TAR', 'Talus risberme'),
    ('RefPosition:5', '5', 'SOR', 'Sommet risberme'),
    ('RefPosition:6', '6', 'TAD', 'Talus digue'),
    ('RefPosition:7', '7', 'PLU', 'Plusieurs parties de la digue'),
    ('RefPosition:8', '8', 'CRE', 'Crête'),
    ('RefPosition:9', '9', 'HOR', 'Hors de la digue'),
    ('RefPosition:10', '10', 'FRB', 'Franc-bord'),
    ('RefPosition:11', '11', 'BER', 'Berge'),
    ('RefPosition:12', '12', 'TRP', 'Talus/Risberme/Pied de digue'),
    ('RefPosition:13', '13', 'COR', 'Coursier'),
    ('RefPosition:14', '14', 'PCO', 'Pied de Coursier'),
    ('RefPosition:15', '15', 'FOS', 'Fossé'),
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
    ('DVS', 'deversoir_securite', 'DVS', 'Déversoir de sécurité'),
    ('VBT', 'ouverture_batardable', 'VBT', 'Ouverture batardable'),
    ('PAF', 'porte_a_flot', 'PAF', 'Porte à flot'),
    ('BBN', 'barbacane', 'BBN', 'Barbacane'),
    ('TTB', 'tete_buse', 'TTB', 'Tête de buse'),
    ('TVI', 'tour_vidange', 'TVI', 'Tour de vidange'),
    ('FOD', 'fosse_decantation', 'FOD', 'Fosse de décantation'),
    ('PAS', 'passe_poissons', 'PAS', 'Passe à poissons'),
    ('SLT', 'seuil_lit', 'SLT', 'Seuil de lit'),
    ('PDL', 'plage_depot_lit', 'PDL', 'Plage de dépôt'),
    ('AUT', 'autre', 'AUT', 'Autre ouvrage hydraulique'),
    ('IND', 'indefini', 'IND', 'Ouvrage hydraulique indéfini'),
    ('PRISE_D_EAU', 'prise_d_eau', 'PDE', 'Prise d''eau'),
    ('OUVRAGE_HYDRAULIQUE', 'ouvrage_hydraulique', 'OHY', 'Ouvrage hydraulique');
INSERT INTO types_ouvrage_particulier (id, code, libelle, designation) VALUES
    ('RefOuvrageParticulier:2', 'BAT', 'Bâtiment encastré ou très proche de la digue', '2'),
    ('RefOuvrageParticulier:3', 'ESC', 'Escalier', '3'),
    ('RefOuvrageParticulier:4', 'CAV', 'Cave encastrée dans la digue', '4'),
    ('RefOuvrageParticulier:6', 'CLO', 'Clôture privée (mur barbelé, grillage) encastrée dans la digue', '6'),
    ('RefOuvrageParticulier:7', 'PON', 'Ponton pour embarcation', '7'),
    ('RefOuvrageParticulier:8', 'PAN', 'Panneau d''information divers (EDF...)', '8'),
    ('RefOuvrageParticulier:10', 'OUI', 'Ouvrage indéfini', '10'),
    ('RefOuvrageParticulier:11', 'MOU', 'Monument (calvaire, monument aux morts, statue, ...)', '11'),
    ('RefOuvrageParticulier:12', 'BOK', 'Borne PK', '12'),
    ('RefOuvrageParticulier:14', 'SOB', 'Socle en béton', '14'),
    ('RefOuvrageParticulier:15', 'BRE', 'Borne réseau d''eau', '15'),
    ('RefOuvrageParticulier:17', 'PAS', 'Passe à poissons', '17'),
    ('RefOuvrageParticulier:19', 'OUA', 'Ouvrage d''alimentation de CIC', '19'),
    ('RefOuvrageParticulier:20', 'MRE', 'Mobilier à usage récréatif', '20'),
    ('RefOuvrageParticulier:21', 'PAA', 'Panneau d''alerte', '21'),
    ('RefOuvrageParticulier:99', 'IND', 'Indéfini', '99');
INSERT INTO types_troncon (id, code, libelle, designation) VALUES
    ('BERGE', 'BERGE', 'Berge', NULL),
    ('TALUS', 'TALUS', 'Talus', NULL),
    ('TALUS_RISBERME', 'TALUS_RISBERME', 'Talus de risberme', NULL),
    ('RISBERME', 'RISBERME', 'Risberme', NULL),
    ('CRETE', 'CRETE', 'Crête', NULL),
    ('FRANC_BORD', 'FRANC_BORD', 'Franc-bord', NULL),
    ('INDETERMINE', 'INDETERMINE', 'Indéterminé', NULL);
INSERT INTO typologies_troncon (id, designation, abrege, libelle) VALUES
    ('RefTypologieTroncon:1', '1', 'TER', 'Terre'),
    ('RefTypologieTroncon:2', '2', 'TEN', 'Terre – enrochement'),
    ('RefTypologieTroncon:3', '3', 'PAL', 'Palplanche'),
    ('RefTypologieTroncon:4', '4', 'GCI', 'Génie-Civil'),
    ('RefTypologieTroncon:99', '99', 'AUT', 'Autre');
INSERT INTO urgences (id, libelle, abrege, designation) VALUES
    ('RefUrgence:1', 'Faible', '0', '1'),
    ('RefUrgence:3', 'Intermédiaire', '2', '3'),
    ('RefUrgence:4', 'Élevée', '3', '4'),
    ('RefUrgence:99', 'Indéfini', 'IND', '99');
INSERT INTO types_mobilier (id, code, abrege, libelle) VALUES
    ('MRE', 'mobilier_recreatif', 'MRE', 'Mobilier récréatif'),
    ('PAN', 'panneau', 'PAN', 'Panneau'),
    ('CLO', 'cloture', 'CLO', 'Clôture'),
    ('MOU', 'monument', 'MOU', 'Monument'),
    ('SOB', 'socle', 'SOB', 'Socle'),
    ('PON', 'ponton', 'PON', 'Ponton'),
    ('AUT', 'autre', 'AUT', 'Autre mobilier'),
    ('IND', 'indefini', 'IND', 'Mobilier indéfini'),
    ('BAR', 'barriere_chaine', 'BAR', 'Barrière / chaîne'),
    ('POR', 'portail', 'POR', 'Portail'),
    ('BOR', 'borne_voirie', 'BOR', 'Borne de voirie'),
    ('OBS', 'obstruction_passage', 'OBS', 'Ouvrage d’obstruction du passage');
INSERT INTO types_cheminement (id, code, abrege, libelle) VALUES
    ('PNT', 'pont', 'PNT', 'Pont'),
    ('RAM', 'rampe', 'RAM', 'Rampe'),
    ('TUN', 'tunnel', 'TUN', 'Tunnel'),
    ('PAS', 'passage_gue', 'PAS', 'Passage à gué'),
    ('ESC', 'escalier_acces', 'ESC', 'Escalier d''accès'),
    ('CAL', 'cale', 'CAL', 'Cale'),
    ('VAC', 'voie_acces', 'VAC', 'Voie d''accès'),
    ('CAC', 'chemin_acces_technique', 'CAC', 'Chemin d''accès technique'),
    ('CHE', 'voie_sur_digue', 'CHE', 'Voie sur digue'),
    ('AUT', 'autre', 'AUT', 'Autre cheminement'),
    ('IND', 'indefini', 'IND', 'Cheminement indéfini');
INSERT INTO familles_vegetation (id, code, libelle, designation) VALUES
    ('HERBACEES', 'HERBACEES', 'Herbacées', NULL),
    ('BUISSONS_ARBUSTES', 'BUISSONS_ARBUSTES', 'Buissons et arbustes', NULL),
    ('ARBRES', 'ARBRES', 'Arbres', NULL);
CREATE TRIGGER garde_prestations_categorie_INSERT BEFORE INSERT ON prestations_categorie BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations_categorie') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.rowid') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.libelle') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE libelle=NEW.libelle);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.id') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE id=NEW.id);
END;
CREATE TRIGGER garde_prestations_categorie_UPDATE BEFORE UPDATE ON prestations_categorie BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations_categorie') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.rowid') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.libelle') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE libelle=NEW.libelle AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.id') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_prestations_categorie_DELETE BEFORE DELETE ON prestations_categorie BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_prestations_INSERT BEFORE INSERT ON types_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur types_prestations') WHERE NEW.id IS NULL OR NEW.actif IS NULL;
SELECT RAISE(ABORT,'Collision interdite types_prestations.rowid') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_prestations.code') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_prestations.id') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_prestations_UPDATE BEFORE UPDATE ON types_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur types_prestations') WHERE NEW.id IS NULL OR NEW.actif IS NULL;
SELECT RAISE(ABORT,'Collision interdite types_prestations.rowid') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_prestations.code') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_prestations.id') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_prestations_DELETE BEFORE DELETE ON types_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER attribution_types_prestations BEFORE UPDATE OF modifie_par,date_modification ON types_prestations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_types_prestations_INSERT AFTER INSERT ON types_prestations BEGIN
UPDATE types_prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_types_prestations_UPDATE AFTER UPDATE OF id,categorie_id,code,libelle,actif ON types_prestations BEGIN
UPDATE types_prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_statuts_prestations_INSERT BEFORE INSERT ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur statuts_prestations') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.rowid') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.libelle') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE libelle=NEW.libelle);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.code') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.id') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE id=NEW.id);
END;
CREATE TRIGGER garde_statuts_prestations_UPDATE BEFORE UPDATE ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur statuts_prestations') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.rowid') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.libelle') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE libelle=NEW.libelle AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.code') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.id') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_statuts_prestations_DELETE BEFORE DELETE ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER attribution_statuts_prestations BEFORE UPDATE OF modifie_par,date_modification ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_statuts_prestations_INSERT AFTER INSERT ON statuts_prestations BEGIN
UPDATE statuts_prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_statuts_prestations_UPDATE AFTER UPDATE OF id,code,libelle ON statuts_prestations BEGIN
UPDATE statuts_prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_categories_desordre_INSERT BEFORE INSERT ON categories_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite categories_desordre.rowid') WHERE EXISTS(SELECT 1 FROM categories_desordre WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite categories_desordre.id') WHERE EXISTS(SELECT 1 FROM categories_desordre WHERE id=NEW.id);
END;
CREATE TRIGGER garde_categories_desordre_UPDATE BEFORE UPDATE ON categories_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite categories_desordre.rowid') WHERE EXISTS(SELECT 1 FROM categories_desordre WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite categories_desordre.id') WHERE EXISTS(SELECT 1 FROM categories_desordre WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_categories_desordre_DELETE BEFORE DELETE ON categories_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_cotes_INSERT BEFORE INSERT ON cotes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite cotes.rowid') WHERE EXISTS(SELECT 1 FROM cotes WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite cotes.id') WHERE EXISTS(SELECT 1 FROM cotes WHERE id=NEW.id);
END;
CREATE TRIGGER garde_cotes_UPDATE BEFORE UPDATE ON cotes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite cotes.rowid') WHERE EXISTS(SELECT 1 FROM cotes WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite cotes.id') WHERE EXISTS(SELECT 1 FROM cotes WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_cotes_DELETE BEFORE DELETE ON cotes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_fonctions_structure_INSERT BEFORE INSERT ON fonctions_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.rowid') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.code') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.id') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_fonctions_structure_UPDATE BEFORE UPDATE ON fonctions_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.rowid') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.code') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite fonctions_structure.id') WHERE EXISTS(SELECT 1 FROM fonctions_structure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_fonctions_structure_DELETE BEFORE DELETE ON fonctions_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_materiaux_structure_INSERT BEFORE INSERT ON materiaux_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.rowid') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.code') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.id') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_materiaux_structure_UPDATE BEFORE UPDATE ON materiaux_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.rowid') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.code') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite materiaux_structure.id') WHERE EXISTS(SELECT 1 FROM materiaux_structure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_materiaux_structure_DELETE BEFORE DELETE ON materiaux_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_natures_structure_INSERT BEFORE INSERT ON natures_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite natures_structure.rowid') WHERE EXISTS(SELECT 1 FROM natures_structure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite natures_structure.code') WHERE EXISTS(SELECT 1 FROM natures_structure WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite natures_structure.id') WHERE EXISTS(SELECT 1 FROM natures_structure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_natures_structure_UPDATE BEFORE UPDATE ON natures_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite natures_structure.rowid') WHERE EXISTS(SELECT 1 FROM natures_structure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite natures_structure.code') WHERE EXISTS(SELECT 1 FROM natures_structure WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite natures_structure.id') WHERE EXISTS(SELECT 1 FROM natures_structure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_natures_structure_DELETE BEFORE DELETE ON natures_structure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_positions_INSERT BEFORE INSERT ON positions BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite positions.rowid') WHERE EXISTS(SELECT 1 FROM positions WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite positions.id') WHERE EXISTS(SELECT 1 FROM positions WHERE id=NEW.id);
END;
CREATE TRIGGER garde_positions_UPDATE BEFORE UPDATE ON positions BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite positions.rowid') WHERE EXISTS(SELECT 1 FROM positions WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite positions.id') WHERE EXISTS(SELECT 1 FROM positions WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_positions_DELETE BEFORE DELETE ON positions BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_rives_INSERT BEFORE INSERT ON rives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite rives.rowid') WHERE EXISTS(SELECT 1 FROM rives WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite rives.id') WHERE EXISTS(SELECT 1 FROM rives WHERE id=NEW.id);
END;
CREATE TRIGGER garde_rives_UPDATE BEFORE UPDATE ON rives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite rives.rowid') WHERE EXISTS(SELECT 1 FROM rives WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite rives.id') WHERE EXISTS(SELECT 1 FROM rives WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_rives_DELETE BEFORE DELETE ON rives BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_sources_information_INSERT BEFORE INSERT ON sources_information BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite sources_information.rowid') WHERE EXISTS(SELECT 1 FROM sources_information WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite sources_information.id') WHERE EXISTS(SELECT 1 FROM sources_information WHERE id=NEW.id);
END;
CREATE TRIGGER garde_sources_information_UPDATE BEFORE UPDATE ON sources_information BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite sources_information.rowid') WHERE EXISTS(SELECT 1 FROM sources_information WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite sources_information.id') WHERE EXISTS(SELECT 1 FROM sources_information WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_sources_information_DELETE BEFORE DELETE ON sources_information BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_suites_apporter_INSERT BEFORE INSERT ON suites_apporter BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite suites_apporter.rowid') WHERE EXISTS(SELECT 1 FROM suites_apporter WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite suites_apporter.id') WHERE EXISTS(SELECT 1 FROM suites_apporter WHERE id=NEW.id);
END;
CREATE TRIGGER garde_suites_apporter_UPDATE BEFORE UPDATE ON suites_apporter BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite suites_apporter.rowid') WHERE EXISTS(SELECT 1 FROM suites_apporter WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite suites_apporter.id') WHERE EXISTS(SELECT 1 FROM suites_apporter WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_suites_apporter_DELETE BEFORE DELETE ON suites_apporter BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_desordre_INSERT BEFORE INSERT ON types_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_desordre.rowid') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_desordre.id') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_desordre_UPDATE BEFORE UPDATE ON types_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_desordre.rowid') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_desordre.id') WHERE EXISTS(SELECT 1 FROM types_desordre WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_desordre_DELETE BEFORE DELETE ON types_desordre BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_equipement_mesure_INSERT BEFORE INSERT ON types_equipement_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.rowid') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.abrege') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE abrege=NEW.abrege);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.code') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.id') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_equipement_mesure_UPDATE BEFORE UPDATE ON types_equipement_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.rowid') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.abrege') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE abrege=NEW.abrege AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.code') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_equipement_mesure.id') WHERE EXISTS(SELECT 1 FROM types_equipement_mesure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_equipement_mesure_DELETE BEFORE DELETE ON types_equipement_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_ouvrage_hydraulique_INSERT BEFORE INSERT ON types_ouvrage_hydraulique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.rowid') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.abrege') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE abrege=NEW.abrege);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.code') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.id') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_ouvrage_hydraulique_UPDATE BEFORE UPDATE ON types_ouvrage_hydraulique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.rowid') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.abrege') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE abrege=NEW.abrege AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.code') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_hydraulique.id') WHERE EXISTS(SELECT 1 FROM types_ouvrage_hydraulique WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_ouvrage_hydraulique_DELETE BEFORE DELETE ON types_ouvrage_hydraulique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_ouvrage_particulier_INSERT BEFORE INSERT ON types_ouvrage_particulier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.rowid') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.code') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.id') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_ouvrage_particulier_UPDATE BEFORE UPDATE ON types_ouvrage_particulier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.rowid') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.code') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_ouvrage_particulier.id') WHERE EXISTS(SELECT 1 FROM types_ouvrage_particulier WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_ouvrage_particulier_DELETE BEFORE DELETE ON types_ouvrage_particulier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_troncon_INSERT BEFORE INSERT ON types_troncon BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_troncon.rowid') WHERE EXISTS(SELECT 1 FROM types_troncon WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_troncon.code') WHERE EXISTS(SELECT 1 FROM types_troncon WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_troncon.id') WHERE EXISTS(SELECT 1 FROM types_troncon WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_troncon_UPDATE BEFORE UPDATE ON types_troncon BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_troncon.rowid') WHERE EXISTS(SELECT 1 FROM types_troncon WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_troncon.code') WHERE EXISTS(SELECT 1 FROM types_troncon WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_troncon.id') WHERE EXISTS(SELECT 1 FROM types_troncon WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_troncon_DELETE BEFORE DELETE ON types_troncon BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_typologies_troncon_INSERT BEFORE INSERT ON typologies_troncon BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite typologies_troncon.rowid') WHERE EXISTS(SELECT 1 FROM typologies_troncon WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite typologies_troncon.id') WHERE EXISTS(SELECT 1 FROM typologies_troncon WHERE id=NEW.id);
END;
CREATE TRIGGER garde_typologies_troncon_UPDATE BEFORE UPDATE ON typologies_troncon BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite typologies_troncon.rowid') WHERE EXISTS(SELECT 1 FROM typologies_troncon WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite typologies_troncon.id') WHERE EXISTS(SELECT 1 FROM typologies_troncon WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_typologies_troncon_DELETE BEFORE DELETE ON typologies_troncon BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_urgences_INSERT BEFORE INSERT ON urgences BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite urgences.rowid') WHERE EXISTS(SELECT 1 FROM urgences WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite urgences.id') WHERE EXISTS(SELECT 1 FROM urgences WHERE id=NEW.id);
END;
CREATE TRIGGER garde_urgences_UPDATE BEFORE UPDATE ON urgences BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite urgences.rowid') WHERE EXISTS(SELECT 1 FROM urgences WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite urgences.id') WHERE EXISTS(SELECT 1 FROM urgences WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_urgences_DELETE BEFORE DELETE ON urgences BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_mobilier_INSERT BEFORE INSERT ON types_mobilier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_mobilier.rowid') WHERE EXISTS(SELECT 1 FROM types_mobilier WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_mobilier.abrege') WHERE EXISTS(SELECT 1 FROM types_mobilier WHERE abrege=NEW.abrege);
SELECT RAISE(ABORT,'Collision interdite types_mobilier.code') WHERE EXISTS(SELECT 1 FROM types_mobilier WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_mobilier.id') WHERE EXISTS(SELECT 1 FROM types_mobilier WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_mobilier_UPDATE BEFORE UPDATE ON types_mobilier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_mobilier.rowid') WHERE EXISTS(SELECT 1 FROM types_mobilier WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_mobilier.abrege') WHERE EXISTS(SELECT 1 FROM types_mobilier WHERE abrege=NEW.abrege AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_mobilier.code') WHERE EXISTS(SELECT 1 FROM types_mobilier WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_mobilier.id') WHERE EXISTS(SELECT 1 FROM types_mobilier WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_mobilier_DELETE BEFORE DELETE ON types_mobilier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_types_cheminement_INSERT BEFORE INSERT ON types_cheminement BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_cheminement.rowid') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.abrege') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE abrege=NEW.abrege);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.code') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.id') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE id=NEW.id);
END;
CREATE TRIGGER garde_types_cheminement_UPDATE BEFORE UPDATE ON types_cheminement BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite types_cheminement.rowid') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.abrege') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE abrege=NEW.abrege AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.code') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_cheminement.id') WHERE EXISTS(SELECT 1 FROM types_cheminement WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_types_cheminement_DELETE BEFORE DELETE ON types_cheminement BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_familles_vegetation_INSERT BEFORE INSERT ON familles_vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.rowid') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.code') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.id') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE id=NEW.id);
END;
CREATE TRIGGER garde_familles_vegetation_UPDATE BEFORE UPDATE ON familles_vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.rowid') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.code') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite familles_vegetation.id') WHERE EXISTS(SELECT 1 FROM familles_vegetation WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_familles_vegetation_DELETE BEFORE DELETE ON familles_vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_techniciens_INSERT BEFORE INSERT ON techniciens BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur techniciens') WHERE NEW.id IS NULL OR NEW.actif IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite techniciens.rowid') WHERE EXISTS(SELECT 1 FROM techniciens WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite techniciens.login') WHERE EXISTS(SELECT 1 FROM techniciens WHERE login=NEW.login);
SELECT RAISE(ABORT,'Collision interdite techniciens.id') WHERE EXISTS(SELECT 1 FROM techniciens WHERE id=NEW.id);
END;
CREATE TRIGGER garde_techniciens_UPDATE BEFORE UPDATE ON techniciens BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur techniciens') WHERE NEW.id IS NULL OR NEW.actif IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite techniciens.rowid') WHERE EXISTS(SELECT 1 FROM techniciens WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite techniciens.login') WHERE EXISTS(SELECT 1 FROM techniciens WHERE login=NEW.login AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite techniciens.id') WHERE EXISTS(SELECT 1 FROM techniciens WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_techniciens_DELETE BEFORE DELETE ON techniciens BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_techniciens BEFORE UPDATE OF cree_le ON techniciens BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_techniciens BEFORE UPDATE OF modifie_par,date_modification ON techniciens BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_techniciens_INSERT AFTER INSERT ON techniciens BEGIN
UPDATE techniciens SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_techniciens_UPDATE AFTER UPDATE OF id,nom,prenom,login,actif,cree_le ON techniciens BEGIN
UPDATE techniciens SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_communes_INSERT BEFORE INSERT ON communes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur communes') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite communes.rowid') WHERE EXISTS(SELECT 1 FROM communes WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite communes.insee') WHERE EXISTS(SELECT 1 FROM communes WHERE insee=NEW.insee);
SELECT RAISE(ABORT,'Collision interdite communes.id') WHERE EXISTS(SELECT 1 FROM communes WHERE id=NEW.id);
END;
CREATE TRIGGER garde_communes_UPDATE BEFORE UPDATE ON communes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur communes') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite communes.rowid') WHERE EXISTS(SELECT 1 FROM communes WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite communes.insee') WHERE EXISTS(SELECT 1 FROM communes WHERE insee=NEW.insee AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite communes.id') WHERE EXISTS(SELECT 1 FROM communes WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_communes_DELETE BEFORE DELETE ON communes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_communes BEFORE UPDATE OF cree_le ON communes BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_communes BEFORE UPDATE OF modifie_par,date_modification ON communes BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_communes_INSERT AFTER INSERT ON communes BEGIN
UPDATE communes SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_communes_UPDATE AFTER UPDATE OF id,insee,nom,geom,cree_le ON communes BEGIN
UPDATE communes SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_prestataires_INSERT BEFORE INSERT ON prestataires BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestataires') WHERE NEW.id IS NULL OR NEW.actif IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestataires.rowid') WHERE EXISTS(SELECT 1 FROM prestataires WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestataires.id') WHERE EXISTS(SELECT 1 FROM prestataires WHERE id=NEW.id);
END;
CREATE TRIGGER garde_prestataires_UPDATE BEFORE UPDATE ON prestataires BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestataires') WHERE NEW.id IS NULL OR NEW.actif IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestataires.rowid') WHERE EXISTS(SELECT 1 FROM prestataires WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestataires.id') WHERE EXISTS(SELECT 1 FROM prestataires WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_prestataires_DELETE BEFORE DELETE ON prestataires BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_prestataires BEFORE UPDATE OF cree_le ON prestataires BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_prestataires BEFORE UPDATE OF modifie_par,date_modification ON prestataires BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_prestataires_INSERT AFTER INSERT ON prestataires BEGIN
UPDATE prestataires SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_prestataires_UPDATE AFTER UPDATE OF id,nom,actif,cree_le ON prestataires BEGIN
UPDATE prestataires SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ah_INSERT BEFORE INSERT ON ah BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah.rowid') WHERE EXISTS(SELECT 1 FROM ah WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah.id') WHERE EXISTS(SELECT 1 FROM ah WHERE id=NEW.id);
END;
CREATE TRIGGER garde_ah_UPDATE BEFORE UPDATE ON ah BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah.rowid') WHERE EXISTS(SELECT 1 FROM ah WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah.id') WHERE EXISTS(SELECT 1 FROM ah WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ah_DELETE BEFORE DELETE ON ah BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ah BEFORE UPDATE OF cree_le ON ah BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_ah BEFORE UPDATE OF modifie_par,date_modification ON ah BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ah_INSERT AFTER INSERT ON ah BEGIN
UPDATE ah SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_ah_UPDATE AFTER UPDATE OF id,nom,cree_le ON ah BEGIN
UPDATE ah SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ah_stockage_INSERT BEFORE INSERT ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_stockage') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_stockage.rowid') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.ah_id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE ah_id=NEW.ah_id);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE id=NEW.id);
END;
CREATE TRIGGER garde_ah_stockage_UPDATE BEFORE UPDATE ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_stockage') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_stockage.rowid') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.ah_id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE ah_id=NEW.ah_id AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ah_stockage_DELETE BEFORE DELETE ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ah_stockage BEFORE UPDATE OF cree_le ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_ah_stockage BEFORE UPDATE OF modifie_par,date_modification ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ah_stockage_INSERT AFTER INSERT ON ah_stockage BEGIN
UPDATE ah_stockage SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_ah_stockage_UPDATE AFTER UPDATE OF id,ah_id,nom,categorie,surface_ha,geom,cree_le ON ah_stockage BEGIN
UPDATE ah_stockage SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ah_ouvrage_INSERT BEFORE INSERT ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_ouvrage') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.rowid') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.id') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE id=NEW.id);
END;
CREATE TRIGGER garde_ah_ouvrage_UPDATE BEFORE UPDATE ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_ouvrage') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.rowid') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.id') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ah_ouvrage_DELETE BEFORE DELETE ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ah_ouvrage BEFORE UPDATE OF cree_le ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_ah_ouvrage BEFORE UPDATE OF modifie_par,date_modification ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ah_ouvrage_INSERT AFTER INSERT ON ah_ouvrage BEGIN
UPDATE ah_ouvrage SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_ah_ouvrage_UPDATE AFTER UPDATE OF id,ah_id,nom,geom,cree_le ON ah_ouvrage BEGIN
UPDATE ah_ouvrage SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_sites_terrestres_INSERT BEFORE INSERT ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur sites_terrestres') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.rowid') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.id') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE id=NEW.id);
END;
CREATE TRIGGER garde_sites_terrestres_UPDATE BEFORE UPDATE ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur sites_terrestres') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.rowid') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.id') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_sites_terrestres_DELETE BEFORE DELETE ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_sites_terrestres BEFORE UPDATE OF cree_le ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_sites_terrestres BEFORE UPDATE OF modifie_par,date_modification ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_sites_terrestres_INSERT AFTER INSERT ON sites_terrestres BEGIN
UPDATE sites_terrestres SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_sites_terrestres_UPDATE AFTER UPDATE OF id,nom,geom,cree_le ON sites_terrestres BEGIN
UPDATE sites_terrestres SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_cours_eau_INSERT BEFORE INSERT ON cours_eau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cours_eau') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cours_eau.rowid') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite cours_eau.id') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE id=NEW.id);
END;
CREATE TRIGGER garde_cours_eau_UPDATE BEFORE UPDATE ON cours_eau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cours_eau') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cours_eau.rowid') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite cours_eau.id') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_cours_eau_DELETE BEFORE DELETE ON cours_eau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_cours_eau BEFORE UPDATE OF cree_le ON cours_eau BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_cours_eau BEFORE UPDATE OF modifie_par,date_modification ON cours_eau BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_cours_eau_INSERT AFTER INSERT ON cours_eau BEGIN
UPDATE cours_eau SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_cours_eau_UPDATE AFTER UPDATE OF id,nom,type_ecoulement,direction,source,geom,cree_le ON cours_eau BEGIN
UPDATE cours_eau SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_systemes_INSERT BEFORE INSERT ON systemes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur systemes') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite systemes.rowid') WHERE EXISTS(SELECT 1 FROM systemes WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite systemes.id') WHERE EXISTS(SELECT 1 FROM systemes WHERE id=NEW.id);
END;
CREATE TRIGGER garde_systemes_UPDATE BEFORE UPDATE ON systemes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur systemes') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite systemes.rowid') WHERE EXISTS(SELECT 1 FROM systemes WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite systemes.id') WHERE EXISTS(SELECT 1 FROM systemes WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_systemes_DELETE BEFORE DELETE ON systemes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_systemes BEFORE UPDATE OF cree_le ON systemes BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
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
UPDATE systemes SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_systemes_UPDATE AFTER UPDATE OF id,libelle,commentaire,designation,population_protegee,classement,niveau_protection,valid,cree_le ON systemes BEGIN
UPDATE systemes SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_digues_INSERT BEFORE INSERT ON digues BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues.rowid') WHERE EXISTS(SELECT 1 FROM digues WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite digues.id') WHERE EXISTS(SELECT 1 FROM digues WHERE id=NEW.id);
END;
CREATE TRIGGER garde_digues_UPDATE BEFORE UPDATE ON digues BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues.rowid') WHERE EXISTS(SELECT 1 FROM digues WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite digues.id') WHERE EXISTS(SELECT 1 FROM digues WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_digues_DELETE BEFORE DELETE ON digues BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_digues BEFORE UPDATE OF cree_le ON digues BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_digues BEFORE UPDATE OF modifie_par,date_modification ON digues BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_digues_INSERT AFTER INSERT ON digues BEGIN
UPDATE digues SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_digues_UPDATE AFTER UPDATE OF id,systeme_endiguement_id,nom,identifiant_externe,commentaire,cree_le ON digues BEGIN
UPDATE digues SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_digues_reperes_INSERT BEFORE INSERT ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues_reperes') WHERE NEW.id IS NULL OR NEW.revision_validation IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues_reperes.rowid') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite digues_reperes.digue_id') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE digue_id=NEW.digue_id);
SELECT RAISE(ABORT,'Collision interdite digues_reperes.id') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE id=NEW.id);
END;
CREATE TRIGGER garde_digues_reperes_UPDATE BEFORE UPDATE ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues_reperes') WHERE NEW.id IS NULL OR NEW.revision_validation IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues_reperes.rowid') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite digues_reperes.digue_id') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE digue_id=NEW.digue_id AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite digues_reperes.id') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_digues_reperes_DELETE BEFORE DELETE ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_digues_reperes BEFORE UPDATE OF cree_le ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_digues_reperes BEFORE UPDATE OF modifie_par,date_modification ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_digues_reperes_INSERT AFTER INSERT ON digues_reperes BEGIN
UPDATE digues_reperes SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_digues_reperes_UPDATE AFTER UPDATE OF id,digue_id,riviere_id,rive,debut_fraction,fin_fraction,geom_reference,geom_riviere_signature,revision_validation,cree_le ON digues_reperes BEGIN
UPDATE digues_reperes SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ah_sections_INSERT BEFORE INSERT ON ah_sections BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_sections') WHERE NEW.id IS NULL OR NEW.revision_validation IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_sections.rowid') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_sections.ah_id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE ah_id=NEW.ah_id AND cours_eau_id=NEW.cours_eau_id AND debut_fraction=NEW.debut_fraction AND fin_fraction=NEW.fin_fraction);
SELECT RAISE(ABORT,'Collision interdite ah_sections.id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE id=NEW.id);
END;
CREATE TRIGGER garde_ah_sections_UPDATE BEFORE UPDATE ON ah_sections BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_sections') WHERE NEW.id IS NULL OR NEW.revision_validation IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_sections.rowid') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_sections.ah_id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE ah_id=NEW.ah_id AND cours_eau_id=NEW.cours_eau_id AND debut_fraction=NEW.debut_fraction AND fin_fraction=NEW.fin_fraction AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_sections.id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ah_sections_DELETE BEFORE DELETE ON ah_sections BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ah_sections BEFORE UPDATE OF cree_le ON ah_sections BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_ah_sections BEFORE UPDATE OF modifie_par,date_modification ON ah_sections BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ah_sections_INSERT AFTER INSERT ON ah_sections BEGIN
UPDATE ah_sections SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_ah_sections_UPDATE AFTER UPDATE OF id,ah_id,cours_eau_id,debut_fraction,fin_fraction,geom_reference,geom_cours_eau_signature,revision_validation,valide_par,date_validation,commentaire,cree_le ON ah_sections BEGIN
UPDATE ah_sections SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_troncons_INSERT BEFORE INSERT ON troncons BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur troncons') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite troncons.rowid') WHERE EXISTS(SELECT 1 FROM troncons WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite troncons.id') WHERE EXISTS(SELECT 1 FROM troncons WHERE id=NEW.id AND type_troncon_id=NEW.type_troncon_id);
SELECT RAISE(ABORT,'Collision interdite troncons.id') WHERE EXISTS(SELECT 1 FROM troncons WHERE id=NEW.id);
END;
CREATE TRIGGER garde_troncons_UPDATE BEFORE UPDATE ON troncons BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur troncons') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite troncons.rowid') WHERE EXISTS(SELECT 1 FROM troncons WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite troncons.id') WHERE EXISTS(SELECT 1 FROM troncons WHERE id=NEW.id AND type_troncon_id=NEW.type_troncon_id AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite troncons.id') WHERE EXISTS(SELECT 1 FROM troncons WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_troncons_DELETE BEFORE DELETE ON troncons BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_troncons BEFORE UPDATE OF cree_le ON troncons BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_troncons BEFORE UPDATE OF modifie_par,date_modification ON troncons BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_troncons BEFORE UPDATE OF version ON troncons BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_troncons_INSERT AFTER INSERT ON troncons BEGIN
UPDATE troncons SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_troncons_UPDATE AFTER UPDATE OF id,type_troncon_id,digue_id,date_debut,date_fin,commentaire,designation,type_rive_id,typologie_troncon_id,geometry,geometry_reperage,valid,source_id,cote_id,position_id,fonction_id,fonction_haut_id,fonction_bas_id,nature_id,nature_haut_id,nature_bas_id,materiau_id,materiau_haut_id,materiau_bas_id,num_couche,cree_le ON troncons BEGIN
UPDATE troncons SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_mobilier_INSERT BEFORE INSERT ON mobilier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur mobilier') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite mobilier.rowid') WHERE EXISTS(SELECT 1 FROM mobilier WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite mobilier.id') WHERE EXISTS(SELECT 1 FROM mobilier WHERE id=NEW.id);
END;
CREATE TRIGGER garde_mobilier_UPDATE BEFORE UPDATE ON mobilier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur mobilier') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite mobilier.rowid') WHERE EXISTS(SELECT 1 FROM mobilier WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite mobilier.id') WHERE EXISTS(SELECT 1 FROM mobilier WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_mobilier_DELETE BEFORE DELETE ON mobilier BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_mobilier BEFORE UPDATE OF cree_le ON mobilier BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_mobilier BEFORE UPDATE OF modifie_par,date_modification ON mobilier BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER revision_mobilier BEFORE UPDATE OF version ON mobilier BEGIN
SELECT RAISE(ABORT,'Révision incohérente') WHERE NEW.version<>OLD.version+1 OR NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END);
END;
CREATE TRIGGER auteur_mobilier_INSERT AFTER INSERT ON mobilier BEGIN
UPDATE mobilier SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_mobilier_UPDATE AFTER UPDATE OF id,designation,type_id,commentaire,date_debut,date_fin,geometry,troncon_id,ah_ouvrage_id,site_terrestre_id,ah_stockage_id,ah_section_id,valid,cree_le ON mobilier BEGIN
UPDATE mobilier SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_cheminements_INSERT BEFORE INSERT ON cheminements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cheminements') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cheminements.rowid') WHERE EXISTS(SELECT 1 FROM cheminements WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite cheminements.id') WHERE EXISTS(SELECT 1 FROM cheminements WHERE id=NEW.id);
END;
CREATE TRIGGER garde_cheminements_UPDATE BEFORE UPDATE ON cheminements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cheminements') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite cheminements.rowid') WHERE EXISTS(SELECT 1 FROM cheminements WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite cheminements.id') WHERE EXISTS(SELECT 1 FROM cheminements WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_cheminements_DELETE BEFORE DELETE ON cheminements BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_cheminements BEFORE UPDATE OF cree_le ON cheminements BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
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
UPDATE cheminements SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_cheminements_UPDATE AFTER UPDATE OF id,designation,type_cheminement_id,commentaire,date_debut,date_fin,geometry,troncon_id,ah_ouvrage_id,site_terrestre_id,ah_stockage_id,ah_section_id,valid,cree_le ON cheminements BEGIN
UPDATE cheminements SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_vegetation_INSERT BEFORE INSERT ON vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur vegetation') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite vegetation.rowid') WHERE EXISTS(SELECT 1 FROM vegetation WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite vegetation.id') WHERE EXISTS(SELECT 1 FROM vegetation WHERE id=NEW.id);
END;
CREATE TRIGGER garde_vegetation_UPDATE BEFORE UPDATE ON vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur vegetation') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite vegetation.rowid') WHERE EXISTS(SELECT 1 FROM vegetation WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite vegetation.id') WHERE EXISTS(SELECT 1 FROM vegetation WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_vegetation_DELETE BEFORE DELETE ON vegetation BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_vegetation BEFORE UPDATE OF cree_le ON vegetation BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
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
UPDATE vegetation SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_vegetation_UPDATE AFTER UPDATE OF id,designation,famille_vegetation,commentaire,date_debut,date_fin,geometry,troncon_id,ah_ouvrage_id,site_terrestre_id,ah_stockage_id,ah_section_id,valid,cree_le ON vegetation BEGIN
UPDATE vegetation SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ouvrages_particuliers_INSERT BEFORE INSERT ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_particuliers') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_particuliers.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_particuliers WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_particuliers.id') WHERE EXISTS(SELECT 1 FROM ouvrages_particuliers WHERE id=NEW.id);
END;
CREATE TRIGGER garde_ouvrages_particuliers_UPDATE BEFORE UPDATE ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_particuliers') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_particuliers.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_particuliers WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_particuliers.id') WHERE EXISTS(SELECT 1 FROM ouvrages_particuliers WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ouvrages_particuliers_DELETE BEFORE DELETE ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ouvrages_particuliers BEFORE UPDATE OF cree_le ON ouvrages_particuliers BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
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
UPDATE ouvrages_particuliers SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_ouvrages_particuliers_UPDATE AFTER UPDATE OF id,designation,commentaire,date_debut,date_fin,geometry,troncon_id,valid,type_id,cree_le ON ouvrages_particuliers BEGIN
UPDATE ouvrages_particuliers SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_equipements_mesure_INSERT BEFORE INSERT ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur equipements_mesure') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite equipements_mesure.rowid') WHERE EXISTS(SELECT 1 FROM equipements_mesure WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite equipements_mesure.id') WHERE EXISTS(SELECT 1 FROM equipements_mesure WHERE id=NEW.id);
END;
CREATE TRIGGER garde_equipements_mesure_UPDATE BEFORE UPDATE ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur equipements_mesure') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite equipements_mesure.rowid') WHERE EXISTS(SELECT 1 FROM equipements_mesure WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite equipements_mesure.id') WHERE EXISTS(SELECT 1 FROM equipements_mesure WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_equipements_mesure_DELETE BEFORE DELETE ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_equipements_mesure BEFORE UPDATE OF cree_le ON equipements_mesure BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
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
UPDATE equipements_mesure SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_equipements_mesure_UPDATE AFTER UPDATE OF id,type_id,designation,commentaire,date_debut,date_fin,cote_id,position_id,source_id,dimension_horizontale,dimension_verticale,geometry,troncon_id,valid,cree_le ON equipements_mesure BEGIN
UPDATE equipements_mesure SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ouvrages_hydrauliques_INSERT BEFORE INSERT ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_hydrauliques') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques.id') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques WHERE id=NEW.id);
END;
CREATE TRIGGER garde_ouvrages_hydrauliques_UPDATE BEFORE UPDATE ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_hydrauliques') WHERE NEW.id IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques.id') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ouvrages_hydrauliques_DELETE BEFORE DELETE ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_ouvrages_hydrauliques BEFORE UPDATE OF cree_le ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_ouvrages_hydrauliques BEFORE UPDATE OF modifie_par,date_modification ON ouvrages_hydrauliques BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_ouvrages_hydrauliques_INSERT AFTER INSERT ON ouvrages_hydrauliques BEGIN
UPDATE ouvrages_hydrauliques SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_ouvrages_hydrauliques_UPDATE AFTER UPDATE OF id,type_id,designation,commentaire,date_debut,date_fin,geometry,troncon_id,ah_ouvrage_id,ah_stockage_id,valid,longueur,largeur_max,hauteur,annee_construction,cree_le ON ouvrages_hydrauliques BEGIN
UPDATE ouvrages_hydrauliques SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_desordres_INSERT BEFORE INSERT ON desordres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur desordres') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite desordres.rowid') WHERE EXISTS(SELECT 1 FROM desordres WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite desordres.id') WHERE EXISTS(SELECT 1 FROM desordres WHERE id=NEW.id);
END;
CREATE TRIGGER garde_desordres_UPDATE BEFORE UPDATE ON desordres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur desordres') WHERE NEW.id IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite desordres.rowid') WHERE EXISTS(SELECT 1 FROM desordres WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite desordres.id') WHERE EXISTS(SELECT 1 FROM desordres WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_desordres_DELETE BEFORE DELETE ON desordres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_desordres BEFORE UPDATE OF cree_le ON desordres BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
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
UPDATE desordres SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_desordres_UPDATE AFTER UPDATE OF equipement_mesure_id,ouvrage_hydraulique_id,ouvrage_particulier_id,troncon_id,digue_id,ah_ouvrage_id,ah_section_id,ah_stockage_id,site_terrestre_id,id,type_desordre_id,categorie_desordre_id,designation,commentaire,lieu_dit,cote_id,position_id,source_id,date_debut,date_fin,geometry,valid,cree_le,mobilier_id,cheminement_id,vegetation_id ON desordres BEGIN
UPDATE desordres SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_observations_INSERT BEFORE INSERT ON observations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur observations') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite observations.rowid') WHERE EXISTS(SELECT 1 FROM observations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite observations.id') WHERE EXISTS(SELECT 1 FROM observations WHERE id=NEW.id);
END;
CREATE TRIGGER garde_observations_UPDATE BEFORE UPDATE ON observations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur observations') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite observations.rowid') WHERE EXISTS(SELECT 1 FROM observations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite observations.id') WHERE EXISTS(SELECT 1 FROM observations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_observations_DELETE BEFORE DELETE ON observations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_observations BEFORE UPDATE OF cree_le ON observations BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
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
UPDATE observations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_observations_UPDATE AFTER UPDATE OF id,desordre_id,troncon_id,ouvrage_hydraulique_id,equipement_mesure_id,cheminement_id,mobilier_id,vegetation_id,ouvrage_particulier_id,urgence_id,designation,date_observation,evolution,suite,suite_apporter_id,nombre_desordres,valid,cree_le,ah_ouvrage_id,ah_stockage_id,ah_section_id,site_terrestre_id,observateur ON observations BEGIN
UPDATE observations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_photos_INSERT BEFORE INSERT ON photos BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur photos') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite photos.rowid') WHERE EXISTS(SELECT 1 FROM photos WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite photos.storage_key') WHERE EXISTS(SELECT 1 FROM photos WHERE storage_key=NEW.storage_key);
SELECT RAISE(ABORT,'Collision interdite photos.id') WHERE EXISTS(SELECT 1 FROM photos WHERE id=NEW.id);
END;
CREATE TRIGGER garde_photos_UPDATE BEFORE UPDATE ON photos BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur photos') WHERE NEW.id IS NULL OR NEW.valid IS NULL OR NEW.version IS NULL OR NEW.cree_le IS NULL;
SELECT RAISE(ABORT,'Collision interdite photos.rowid') WHERE EXISTS(SELECT 1 FROM photos WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite photos.storage_key') WHERE EXISTS(SELECT 1 FROM photos WHERE storage_key=NEW.storage_key AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite photos.id') WHERE EXISTS(SELECT 1 FROM photos WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_photos_DELETE BEFORE DELETE ON photos BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_photos BEFORE UPDATE OF cree_le ON photos BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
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
UPDATE photos SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_photos_UPDATE AFTER UPDATE OF id,observation_id,date_photo,designation,commentaire,valid,storage_key,cree_le,photographe ON photos BEGIN
UPDATE photos SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END,version=OLD.version+1 WHERE id=NEW.id;
END;
CREATE TRIGGER garde_ouvrages_hydrauliques__objets_lies_INSERT BEFORE INSERT ON ouvrages_hydrauliques__objets_lies BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_hydrauliques__objets_lies') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques__objets_lies.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques__objets_lies WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques__objets_lies.id') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques__objets_lies WHERE id=NEW.id);
END;
CREATE TRIGGER garde_ouvrages_hydrauliques__objets_lies_UPDATE BEFORE UPDATE ON ouvrages_hydrauliques__objets_lies BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ouvrages_hydrauliques__objets_lies') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques__objets_lies.rowid') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques__objets_lies WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ouvrages_hydrauliques__objets_lies.id') WHERE EXISTS(SELECT 1 FROM ouvrages_hydrauliques__objets_lies WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_ouvrages_hydrauliques__objets_lies_DELETE BEFORE DELETE ON ouvrages_hydrauliques__objets_lies BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_prestations_INSERT BEFORE INSERT ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations') WHERE NEW.id IS NULL OR NEW.position IS NULL OR NEW.rive IS NULL OR NEW.cree_le IS NULL OR NEW.possede_geometrie IS NULL OR NEW.origine_mesures IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations.rowid') WHERE EXISTS(SELECT 1 FROM prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations.id') WHERE EXISTS(SELECT 1 FROM prestations WHERE id=NEW.id);
END;
CREATE TRIGGER garde_prestations_UPDATE BEFORE UPDATE ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations') WHERE NEW.id IS NULL OR NEW.position IS NULL OR NEW.rive IS NULL OR NEW.cree_le IS NULL OR NEW.possede_geometrie IS NULL OR NEW.origine_mesures IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations.rowid') WHERE EXISTS(SELECT 1 FROM prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations.id') WHERE EXISTS(SELECT 1 FROM prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_prestations_DELETE BEFORE DELETE ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER creation_prestations BEFORE UPDATE OF cree_le ON prestations BEGIN
SELECT RAISE(ABORT,'Date de création immuable') WHERE NEW.cree_le IS NOT OLD.cree_le;
END;
CREATE TRIGGER attribution_prestations BEFORE UPDATE OF modifie_par,date_modification ON prestations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;
CREATE TRIGGER auteur_prestations_INSERT AFTER INSERT ON prestations BEGIN
UPDATE prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=(SELECT instant FROM _ecriture) WHERE id=NEW.id;
END;
CREATE TRIGGER auteur_prestations_UPDATE AFTER UPDATE OF cours_eau_id,digue_id,ah_stockage_id,ah_ouvrage_id,site_terrestre_id,troncon_id,mobilier_id,cheminement_id,vegetation_id,id,intitule,type_prestation_id,prestataire_id,statut_id,date_debut,date_fin,quantite,unite,description,position,rive,photo_1,photo_1_commentaire,photo_2,photo_2_commentaire,geom,technicien_id,cree_le,ah_section_id ON prestations BEGIN
UPDATE prestations SET modifie_par=(SELECT auteur FROM _ecriture),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture)>OLD.date_modification THEN (SELECT instant FROM _ecriture)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;
CREATE TRIGGER garde_contour_administratif_INSERT BEFORE INSERT ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite contour_administratif.rowid') WHERE EXISTS(SELECT 1 FROM contour_administratif WHERE rowid=NEW.rowid);
END;
CREATE TRIGGER garde_contour_administratif_UPDATE BEFORE UPDATE ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite contour_administratif.rowid') WHERE EXISTS(SELECT 1 FROM contour_administratif WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_contour_administratif_DELETE BEFORE DELETE ON contour_administratif BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER garde_bassin_hydrographique_INSERT BEFORE INSERT ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite bassin_hydrographique.rowid') WHERE EXISTS(SELECT 1 FROM bassin_hydrographique WHERE rowid=NEW.rowid);
END;
CREATE TRIGGER garde_bassin_hydrographique_UPDATE BEFORE UPDATE ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'Collision interdite bassin_hydrographique.rowid') WHERE EXISTS(SELECT 1 FROM bassin_hydrographique WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
END;
CREATE TRIGGER garde_bassin_hydrographique_DELETE BEFORE DELETE ON bassin_hydrographique BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;
CREATE TRIGGER premiere_digues_reperes BEFORE INSERT ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Première révision attendue') WHERE NEW.revision_validation<>1;
SELECT RAISE(ABORT,'Axe inadmissible ou instantané incorrect') WHERE NOT EXISTS(SELECT 1 FROM _axes a WHERE a.id=NEW.riviere_id AND a.admissible
          AND NEW.geom_riviere_signature=a.signature AND AsBinary(NEW.geom_reference)=AsBinary(
          ST_Line_Substring(a.ligne,NEW.debut_fraction,NEW.fin_fraction)));
END;
CREATE TRIGGER figer_digues_reperes BEFORE UPDATE ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Identité immuable') WHERE NEW.id<>OLD.id OR NEW.digue_id<>OLD.digue_id;
SELECT RAISE(ABORT,'Référence figée') WHERE NEW.revision_validation=OLD.revision_validation AND (NEW.riviere_id IS NOT OLD.riviere_id OR NEW.debut_fraction IS NOT OLD.debut_fraction OR NEW.fin_fraction IS NOT OLD.fin_fraction OR NEW.geom_reference IS NOT OLD.geom_reference OR NEW.geom_riviere_signature IS NOT OLD.geom_riviere_signature OR NEW.rive IS NOT OLD.rive);
SELECT RAISE(ABORT,'Incrément de révision invalide') WHERE NEW.revision_validation NOT IN (OLD.revision_validation, OLD.revision_validation+1);
END;
CREATE TRIGGER revalider_digues_reperes BEFORE UPDATE ON digues_reperes WHEN NEW.revision_validation<>OLD.revision_validation BEGIN
SELECT RAISE(ABORT,'Axe inadmissible ou instantané incorrect') WHERE NOT EXISTS(SELECT 1 FROM _axes a WHERE a.id=NEW.riviere_id AND a.admissible
          AND NEW.geom_riviere_signature=a.signature AND AsBinary(NEW.geom_reference)=AsBinary(
          ST_Line_Substring(a.ligne,NEW.debut_fraction,NEW.fin_fraction)));
END;
CREATE TRIGGER premiere_ah_sections BEFORE INSERT ON ah_sections BEGIN
SELECT RAISE(ABORT,'Première révision attendue') WHERE NEW.revision_validation<>1;
SELECT RAISE(ABORT,'Axe inadmissible ou instantané incorrect') WHERE NOT EXISTS(SELECT 1 FROM _axes a WHERE a.id=NEW.cours_eau_id AND a.admissible
          AND NEW.geom_cours_eau_signature=a.signature AND AsBinary(NEW.geom_reference)=AsBinary(
          ST_Line_Substring(a.ligne,NEW.debut_fraction,NEW.fin_fraction)));
SELECT RAISE(ABORT,'Validateur ou date de validation incorrects') WHERE NEW.valide_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_validation IS NOT (SELECT instant FROM _ecriture);
END;
CREATE TRIGGER figer_ah_sections BEFORE UPDATE ON ah_sections BEGIN
SELECT RAISE(ABORT,'Identité immuable') WHERE NEW.id<>OLD.id;
SELECT RAISE(ABORT,'Référence figée') WHERE NEW.revision_validation=OLD.revision_validation AND (NEW.cours_eau_id IS NOT OLD.cours_eau_id OR NEW.debut_fraction IS NOT OLD.debut_fraction OR NEW.fin_fraction IS NOT OLD.fin_fraction OR NEW.geom_reference IS NOT OLD.geom_reference OR NEW.geom_cours_eau_signature IS NOT OLD.geom_cours_eau_signature OR NEW.ah_id IS NOT OLD.ah_id OR NEW.valide_par IS NOT OLD.valide_par OR NEW.date_validation IS NOT OLD.date_validation);
SELECT RAISE(ABORT,'Incrément de révision invalide') WHERE NEW.revision_validation NOT IN (OLD.revision_validation, OLD.revision_validation+1);
END;
CREATE TRIGGER revalider_ah_sections BEFORE UPDATE ON ah_sections WHEN NEW.revision_validation<>OLD.revision_validation BEGIN
SELECT RAISE(ABORT,'Axe inadmissible ou instantané incorrect') WHERE NOT EXISTS(SELECT 1 FROM _axes a WHERE a.id=NEW.cours_eau_id AND a.admissible
          AND NEW.geom_cours_eau_signature=a.signature AND AsBinary(NEW.geom_reference)=AsBinary(
          ST_Line_Substring(a.ligne,NEW.debut_fraction,NEW.fin_fraction)));
SELECT RAISE(ABORT,'Validateur ou date de validation incorrects') WHERE NEW.valide_par IS NOT (SELECT auteur FROM _ecriture) OR NEW.date_validation IS NOT (SELECT instant FROM _ecriture);
END;
CREATE TRIGGER orientation AFTER UPDATE OF geom ON cours_eau WHEN AsBinary(OLD.geom) IS NOT AsBinary(NEW.geom) BEGIN
UPDATE cours_eau SET direction=NULL WHERE id=NEW.id;
END;
CREATE TRIGGER section_prestation_insert BEFORE INSERT ON prestations BEGIN
SELECT RAISE(ABORT,'Section AH à revalider') WHERE NEW.ah_section_id IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM ah_sections s JOIN _axes a ON a.id=s.cours_eau_id
        WHERE s.id=NEW.ah_section_id AND a.admissible AND s.geom_cours_eau_signature=a.signature
        AND ST_Equals(s.geom_reference,ST_Line_Substring(a.ligne,s.debut_fraction,s.fin_fraction))=1);
END;
CREATE TRIGGER section_prestation_update BEFORE UPDATE OF ah_section_id,geom ON prestations WHEN OLD.ah_section_id IS NOT NEW.ah_section_id OR OLD.geom IS NOT NEW.geom BEGIN
SELECT RAISE(ABORT,'Section AH à revalider') WHERE NEW.ah_section_id IS NOT NULL AND NOT EXISTS (
        SELECT 1 FROM ah_sections s JOIN _axes a ON a.id=s.cours_eau_id
        WHERE s.id=NEW.ah_section_id AND a.admissible AND s.geom_cours_eau_signature=a.signature
        AND ST_Equals(s.geom_reference,ST_Line_Substring(a.ligne,s.debut_fraction,s.fin_fraction))=1);
END;
CREATE TRIGGER mesures_coherentes BEFORE UPDATE OF nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures ON prestations BEGIN
SELECT RAISE(ABORT,'Les mesures sont calculées par la base') WHERE (NEW.nombre_points,NEW.longueur_m,NEW.surface_m2,NEW.type_geometrie,NEW.type_geometrie_postgis,NEW.possede_geometrie,NEW.origine_mesures) IS NOT (SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures WHERE id=OLD.id);
END;
CREATE TRIGGER mesures_insert AFTER INSERT ON prestations BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE id=NEW.id;
END;
CREATE TRIGGER mesures_update AFTER UPDATE OF geom,ah_stockage_id,ah_ouvrage_id,mobilier_id,cheminement_id,vegetation_id ON prestations BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE id=NEW.id;
END;
CREATE TRIGGER mesures_ah_stockage AFTER UPDATE OF geom ON ah_stockage WHEN OLD.geom IS NOT NEW.geom BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE geom IS NULL AND ah_stockage_id=NEW.id;
END;
CREATE TRIGGER mesures_ah_ouvrage AFTER UPDATE OF geom ON ah_ouvrage WHEN OLD.geom IS NOT NEW.geom BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE geom IS NULL AND ah_ouvrage_id=NEW.id;
END;
CREATE TRIGGER mesures_mobilier AFTER UPDATE OF geometry ON mobilier WHEN OLD.geometry IS NOT NEW.geometry BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE geom IS NULL AND mobilier_id=NEW.id;
END;
CREATE TRIGGER mesures_cheminements AFTER UPDATE OF geometry ON cheminements WHEN OLD.geometry IS NOT NEW.geometry BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE geom IS NULL AND cheminement_id=NEW.id;
END;
CREATE TRIGGER mesures_vegetation AFTER UPDATE OF geometry ON vegetation WHEN OLD.geometry IS NOT NEW.geometry BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures
                WHERE _mesures.id=prestations.id) WHERE geom IS NULL AND vegetation_id=NEW.id;
END;
PRAGMA application_id=1195724097;
PRAGMA user_version=800;
COMMIT;
