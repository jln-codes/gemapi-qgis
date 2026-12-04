-- GEMAPI v0.8.0 • SpatiaLite 5 • Montagny • EPSG:2154

-- Métadonnées spatiales initialisées par generer.py avant le DDL.

-- Le générateur installe ensuite les référentiels et les déclencheurs,
-- puis marque la version au terme de la transaction d’installation.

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
    CONSTRAINT prestations_geom_contract CHECK(geom IS NULL OR (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND ST_SRID(geom)=2154 AND CoordDimension(geom)='XY' AND GeometryType(geom) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON'))),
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

SELECT RecoverGeometryColumn('communes','geom',2154,'MULTIPOLYGON','XY');

SELECT RecoverGeometryColumn('ah_stockage','geom',2154,'POLYGON','XY');

SELECT RecoverGeometryColumn('ah_ouvrage','geom',2154,'LINESTRING','XY');

SELECT RecoverGeometryColumn('sites_terrestres','geom',2154,'MULTIPOLYGON','XY');

SELECT RecoverGeometryColumn('cours_eau','geom',2154,'MULTILINESTRING','XY');

SELECT RecoverGeometryColumn('digues_reperes','geom_reference',2154,'LINESTRING','XY');

SELECT RecoverGeometryColumn('ah_sections','geom_reference',2154,'LINESTRING','XY');

SELECT RecoverGeometryColumn('troncons','geometry',2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('troncons','geometry_reperage',2154,'LINESTRING','XY');

SELECT RecoverGeometryColumn('mobilier','geometry',2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('cheminements','geometry',2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('vegetation','geometry',2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('ouvrages_particuliers','geometry',2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('equipements_mesure','geometry',2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('ouvrages_hydrauliques','geometry',2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('desordres','geometry',2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('prestations','geom',2154,'GEOMETRY','XY');

SELECT RecoverGeometryColumn('contour_administratif','geom',2154,'MULTIPOLYGON','XY');

SELECT RecoverGeometryColumn('bassin_hydrographique','geom',2154,'MULTIPOLYGON','XY');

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

SELECT RecoverGeometryColumn('_qgis_types','points',2154,'MULTIPOINT','XY');

SELECT RecoverGeometryColumn('_qgis_types','lignes',2154,'MULTILINESTRING','XY');

SELECT RecoverGeometryColumn('_qgis_types','polygones',2154,'MULTIPOLYGON','XY');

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
WHERE site_terrestre_id IS NOT NULL AND ST_Dimension(geometry)=0;

CREATE VIEW qgis_cheminements_points AS
SELECT *,rowid AS qgis_fid FROM cheminements
WHERE site_terrestre_id IS NOT NULL AND ST_Dimension(geometry)=0;

CREATE VIEW qgis_vegetation_points AS
SELECT *,rowid AS qgis_fid FROM vegetation
WHERE site_terrestre_id IS NOT NULL AND ST_Dimension(geometry)=0;

CREATE VIEW qgis_prestations_carte_lignes AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_carte v JOIN prestations p ON p.id=v.id
WHERE ST_Dimension(v.geom)=1;

CREATE VIEW qgis_mobilier_lignes AS
SELECT *,rowid AS qgis_fid FROM mobilier
WHERE site_terrestre_id IS NOT NULL AND ST_Dimension(geometry)=1;

CREATE VIEW qgis_cheminements_lignes AS
SELECT *,rowid AS qgis_fid FROM cheminements
WHERE site_terrestre_id IS NOT NULL AND ST_Dimension(geometry)=1;

CREATE VIEW qgis_vegetation_lignes AS
SELECT *,rowid AS qgis_fid FROM vegetation
WHERE site_terrestre_id IS NOT NULL AND ST_Dimension(geometry)=1;

CREATE VIEW qgis_prestations_carte_polygones AS
SELECT v.*,p.rowid AS qgis_fid
FROM prestations_carte v JOIN prestations p ON p.id=v.id
WHERE ST_Dimension(v.geom)=2;

CREATE VIEW qgis_mobilier_polygones AS
SELECT *,rowid AS qgis_fid FROM mobilier
WHERE site_terrestre_id IS NOT NULL AND ST_Dimension(geometry)=2;

CREATE VIEW qgis_cheminements_polygones AS
SELECT *,rowid AS qgis_fid FROM cheminements
WHERE site_terrestre_id IS NOT NULL AND ST_Dimension(geometry)=2;

CREATE VIEW qgis_vegetation_polygones AS
SELECT *,rowid AS qgis_fid FROM vegetation
WHERE site_terrestre_id IS NOT NULL AND ST_Dimension(geometry)=2;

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
