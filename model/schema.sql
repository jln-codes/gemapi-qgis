-- Édition historique GEMAPI, 16 tables de f4b1bf9, EPSG:3950.

PRAGMA foreign_keys=ON;

PRAGMA recursive_triggers=ON;

PRAGMA ignore_check_constraints=OFF;

SELECT InitSpatialMetadata(1,'NONE');

BEGIN IMMEDIATE;

SELECT InsertEpsgSrid(3950);

CREATE TABLE _ecriture_legacy (
    id INTEGER PRIMARY KEY CHECK(id=1),
    auteur TEXT NOT NULL CHECK(trim(auteur)<>''),
    instant TEXT NOT NULL CHECK(length(instant)=32 AND substr(instant,20,1)='.'
        AND substr(instant,21,6) NOT GLOB '*[^0-9]*' AND substr(instant,27)='+00:00'
        AND strftime('%Y-%m-%dT%H:%M:%S',substr(instant,1,19),'+0 seconds') IS substr(instant,1,19)),
    fermeture INTEGER GENERATED ALWAYS AS (2) STORED REFERENCES _ecriture_legacy(id) DEFERRABLE INITIALLY DEFERRED
) STRICT;

CREATE TABLE ah (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    modifie_par TEXT,
    date_modification TEXT
) STRICT;

CREATE TABLE ah_ouvrage (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    nom TEXT,
    geom BLOB NOT NULL CHECK(geom IS NULL OR (ST_SRID(geom)=3950 AND CoordDimension(geom)='XY' AND ST_IsEmpty(geom)=0 AND ST_IsValid(geom)=1 AND GeometryType(geom) IN ('LINESTRING'))),
    modifie_par TEXT,
    date_modification TEXT,
    FOREIGN KEY (ah_id) REFERENCES ah(id) ON DELETE RESTRICT
) STRICT;

CREATE TABLE ah_sections (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    cours_eau_id TEXT NOT NULL CHECK(length(cours_eau_id)=36 AND cours_eau_id=lower(cours_eau_id) AND length(replace(cours_eau_id,'-',''))=32 AND replace(cours_eau_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cours_eau_id,9,1)||substr(cours_eau_id,14,1)||substr(cours_eau_id,19,1)||substr(cours_eau_id,24,1)='----'),
    debut_fraction REAL NOT NULL,
    fin_fraction REAL NOT NULL,
    geom_reference BLOB NOT NULL CHECK(geom_reference IS NULL OR (ST_SRID(geom_reference)=3950 AND CoordDimension(geom_reference)='XY' AND ST_IsEmpty(geom_reference)=0 AND ST_IsValid(geom_reference)=1 AND GeometryType(geom_reference) IN ('LINESTRING') AND ST_Length(geom_reference)>0)),
    geom_cours_eau_signature TEXT NOT NULL,
    revision_validation INTEGER DEFAULT 1 NOT NULL,
    valide_par TEXT NOT NULL,
    date_validation TEXT NOT NULL,
    commentaire TEXT,
    modifie_par TEXT,
    date_modification TEXT,
    FOREIGN KEY (ah_id) REFERENCES ah(id) ON DELETE RESTRICT,
    FOREIGN KEY (cours_eau_id) REFERENCES cours_eau(id) ON DELETE RESTRICT,
    UNIQUE (ah_id, cours_eau_id, debut_fraction, fin_fraction),
    CHECK (debut_fraction>=0 AND debut_fraction<fin_fraction AND fin_fraction<=1),
    CHECK (revision_validation>0)
) STRICT;

CREATE TABLE ah_stockage (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    ah_id TEXT NOT NULL CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----'),
    nom TEXT NOT NULL,
    categorie TEXT,
    surface_ha TEXT CHECK(surface_ha IS NULL OR (CASE WHEN json_valid(surface_ha) THEN json_type(surface_ha) IN ('integer','real') ELSE surface_ha IN ('NaN','Infinity','-Infinity') END)),
    geom BLOB NOT NULL CHECK(geom IS NULL OR (ST_SRID(geom)=3950 AND CoordDimension(geom)='XY' AND ST_IsEmpty(geom)=0 AND ST_IsValid(geom)=1 AND GeometryType(geom) IN ('POLYGON'))),
    modifie_par TEXT,
    date_modification TEXT,
    FOREIGN KEY (ah_id) REFERENCES ah(id) ON DELETE RESTRICT,
    UNIQUE (ah_id)
) STRICT;

CREATE TABLE communes (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    insee TEXT NOT NULL,
    nom TEXT NOT NULL,
    geom BLOB NOT NULL CHECK(geom IS NULL OR (ST_SRID(geom)=3950 AND CoordDimension(geom)='XY' AND ST_IsEmpty(geom)=0 AND ST_IsValid(geom)=1 AND GeometryType(geom) IN ('MULTIPOLYGON'))),
    modifie_par TEXT,
    date_modification TEXT,
    UNIQUE (insee)
) STRICT;

CREATE TABLE cours_eau (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    type_ecoulement TEXT,
    direction INTEGER CHECK(direction IN (0,1)),
    section INTEGER GENERATED ALWAYS AS (ST_NumGeometries(geom)) STORED,
    valide INTEGER GENERATED ALWAYS AS (direction IS 1 AND ST_NumGeometries(geom)=1) STORED NOT NULL CHECK(valide IN (0,1)),
    source TEXT NOT NULL,
    geom BLOB NOT NULL CHECK(geom IS NULL OR (ST_SRID(geom)=3950 AND CoordDimension(geom)='XY' AND ST_IsEmpty(geom)=0 AND ST_IsValid(geom)=1 AND GeometryType(geom) IN ('MULTILINESTRING'))),
    modifie_par TEXT,
    date_modification TEXT,
    CHECK (length(trim(nom,char(9)||char(10)||char(11)||char(12)||char(13)||' '))>0)
) STRICT;

CREATE TABLE digues (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    identifiant_externe TEXT,
    commentaire TEXT,
    modifie_par TEXT,
    date_modification TEXT,
    CHECK (trim(nom)<>'')
) STRICT;

CREATE TABLE digues_reperes (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    digue_id TEXT NOT NULL CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    riviere_id TEXT NOT NULL CHECK(length(riviere_id)=36 AND riviere_id=lower(riviere_id) AND length(replace(riviere_id,'-',''))=32 AND replace(riviere_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(riviere_id,9,1)||substr(riviere_id,14,1)||substr(riviere_id,19,1)||substr(riviere_id,24,1)='----'),
    rive TEXT NOT NULL,
    debut_fraction REAL NOT NULL,
    fin_fraction REAL NOT NULL,
    geom_reference BLOB NOT NULL CHECK(geom_reference IS NULL OR (ST_SRID(geom_reference)=3950 AND CoordDimension(geom_reference)='XY' AND ST_IsEmpty(geom_reference)=0 AND ST_IsValid(geom_reference)=1 AND GeometryType(geom_reference) IN ('LINESTRING') AND ST_Length(geom_reference)>0)),
    geom_riviere_signature TEXT NOT NULL,
    revision_validation INTEGER DEFAULT 1 NOT NULL,
    modifie_par TEXT,
    date_modification TEXT,
    FOREIGN KEY (digue_id) REFERENCES digues(id) ON DELETE RESTRICT,
    FOREIGN KEY (riviere_id) REFERENCES cours_eau(id) ON DELETE RESTRICT,
    CHECK (rive IN ('G','D')),
    CHECK (debut_fraction>=0 AND debut_fraction<fin_fraction AND fin_fraction<=1),
    CHECK (revision_validation>0)
) STRICT;

CREATE TABLE prestataires (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    actif INTEGER DEFAULT true NOT NULL CHECK(actif IN (0,1)),
    modifie_par TEXT,
    date_modification TEXT
) STRICT;

CREATE TABLE prestations (
    cours_eau_id TEXT CHECK(length(cours_eau_id)=36 AND cours_eau_id=lower(cours_eau_id) AND length(replace(cours_eau_id,'-',''))=32 AND replace(cours_eau_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cours_eau_id,9,1)||substr(cours_eau_id,14,1)||substr(cours_eau_id,19,1)||substr(cours_eau_id,24,1)='----'),
    digue_id TEXT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----'),
    ah_stockage_id TEXT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----'),
    ah_ouvrage_id TEXT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----'),
    site_terrestre_id TEXT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    site_zone_id TEXT CHECK(length(site_zone_id)=36 AND site_zone_id=lower(site_zone_id) AND length(replace(site_zone_id,'-',''))=32 AND replace(site_zone_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_zone_id,9,1)||substr(site_zone_id,14,1)||substr(site_zone_id,19,1)||substr(site_zone_id,24,1)='----'),
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    intitule TEXT,
    type_prestation_id TEXT NOT NULL CHECK(length(type_prestation_id)=36 AND type_prestation_id=lower(type_prestation_id) AND length(replace(type_prestation_id,'-',''))=32 AND replace(type_prestation_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(type_prestation_id,9,1)||substr(type_prestation_id,14,1)||substr(type_prestation_id,19,1)||substr(type_prestation_id,24,1)='----'),
    prestataire_id TEXT NOT NULL CHECK(length(prestataire_id)=36 AND prestataire_id=lower(prestataire_id) AND length(replace(prestataire_id,'-',''))=32 AND replace(prestataire_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(prestataire_id,9,1)||substr(prestataire_id,14,1)||substr(prestataire_id,19,1)||substr(prestataire_id,24,1)='----'),
    statut_id TEXT NOT NULL CHECK(length(statut_id)=36 AND statut_id=lower(statut_id) AND length(replace(statut_id,'-',''))=32 AND replace(statut_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(statut_id,9,1)||substr(statut_id,14,1)||substr(statut_id,19,1)||substr(statut_id,24,1)='----'),
    date_debut TEXT NOT NULL CHECK(length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut),
    date_fin TEXT NOT NULL CHECK(length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin),
    quantite TEXT CHECK(quantite IS NULL OR (CASE WHEN json_valid(quantite) THEN json_type(quantite) IN ('integer','real') ELSE quantite IN ('NaN','Infinity','-Infinity') END)),
    unite TEXT,
    description TEXT,
    position TEXT DEFAULT 'Indéfini' NOT NULL,
    rive TEXT DEFAULT 'Indéfinie' NOT NULL,
    photo_1 TEXT,
    photo_1_commentaire TEXT,
    photo_2 TEXT,
    photo_2_commentaire TEXT,
    geom BLOB CHECK(geom IS NULL OR (ST_SRID(geom)=3950 AND CoordDimension(geom)='XY' AND ST_IsEmpty(geom)=0 AND ST_IsValid(geom)=1 AND GeometryType(geom) IN ('POINT','MULTIPOINT','LINESTRING','MULTILINESTRING','POLYGON','MULTIPOLYGON'))),
    technicien_id TEXT NOT NULL CHECK(length(technicien_id)=36 AND technicien_id=lower(technicien_id) AND length(replace(technicien_id,'-',''))=32 AND replace(technicien_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(technicien_id,9,1)||substr(technicien_id,14,1)||substr(technicien_id,19,1)||substr(technicien_id,24,1)='----'),
    modifie_par TEXT,
    date_modification TEXT,
    nombre_points INTEGER,
    longueur_m REAL,
    surface_m2 REAL,
    surface_ha REAL GENERATED ALWAYS AS (surface_m2/10000.0) STORED,
    type_geometrie TEXT,
    type_geometrie_postgis TEXT,
    possede_geometrie INTEGER DEFAULT false NOT NULL CHECK(possede_geometrie IN (0,1)),
    origine_mesures TEXT DEFAULT 'Aucune géométrie' NOT NULL,
    ah_section_id TEXT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----'),
    _rattachement INTEGER GENERATED ALWAYS AS (CASE WHEN (cours_eau_id IS NOT NULL)+(digue_id IS NOT NULL)+(ah_stockage_id IS NOT NULL)+(ah_ouvrage_id IS NOT NULL)+(site_terrestre_id IS NOT NULL)+(site_zone_id IS NOT NULL)+(ah_section_id IS NOT NULL)<>1 OR ((position<>'Indéfini' OR rive<>'Indéfinie') AND NOT (cours_eau_id IS NOT NULL OR digue_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_section_id IS NOT NULL)) THEN 2 END) VIRTUAL REFERENCES _ecriture_legacy(id) DEFERRABLE INITIALLY DEFERRED,
    FOREIGN KEY (ah_ouvrage_id) REFERENCES ah_ouvrage(id) ON DELETE RESTRICT,
    FOREIGN KEY (ah_section_id) REFERENCES ah_sections(id) ON DELETE RESTRICT,
    FOREIGN KEY (ah_stockage_id) REFERENCES ah_stockage(id) ON DELETE RESTRICT,
    FOREIGN KEY (cours_eau_id) REFERENCES cours_eau(id) ON DELETE RESTRICT,
    FOREIGN KEY (digue_id) REFERENCES digues(id) ON DELETE RESTRICT,
    FOREIGN KEY (prestataire_id) REFERENCES prestataires(id) ON DELETE RESTRICT,
    FOREIGN KEY (site_terrestre_id) REFERENCES sites_terrestres(id) ON DELETE RESTRICT,
    FOREIGN KEY (site_zone_id) REFERENCES sites_zones(id) ON DELETE RESTRICT,
    FOREIGN KEY (statut_id) REFERENCES statuts_prestations(id) ON DELETE RESTRICT,
    FOREIGN KEY (technicien_id) REFERENCES techniciens(id) ON DELETE RESTRICT,
    FOREIGN KEY (type_prestation_id) REFERENCES types_prestations(id) ON DELETE RESTRICT,
    CHECK (date_fin>=date_debut),
    CHECK ((cours_eau_id IS NOT NULL)+(digue_id IS NOT NULL)+(ah_stockage_id IS NOT NULL)+(ah_ouvrage_id IS NOT NULL)+(site_terrestre_id IS NOT NULL)+(site_zone_id IS NOT NULL)+(ah_section_id IS NOT NULL)<=1),
    CHECK ((cours_eau_id IS NULL AND digue_id IS NULL AND site_terrestre_id IS NULL AND ah_section_id IS NULL) OR geom IS NOT NULL),
    CHECK (site_zone_id IS NULL OR geom IS NULL),
    CHECK (site_terrestre_id IS NULL OR GeometryType(geom) IN ('MULTIPOINT','MULTILINESTRING','MULTIPOLYGON')),
    CHECK (position IN ('Berge','Talus côté rivière / stockage','Crête','Talus côté terre','Indéfini')),
    CHECK (rive IN ('Gauche','Droite','Les deux','Indéfinie'))
) STRICT;

CREATE TABLE prestations_categorie (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    libelle TEXT NOT NULL,
    ordre INTEGER NOT NULL,
    UNIQUE (libelle)
) STRICT;

CREATE TABLE sites_terrestres (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    geom BLOB NOT NULL CHECK(geom IS NULL OR (ST_SRID(geom)=3950 AND CoordDimension(geom)='XY' AND ST_IsEmpty(geom)=0 AND ST_IsValid(geom)=1 AND GeometryType(geom) IN ('MULTIPOLYGON'))),
    modifie_par TEXT,
    date_modification TEXT
) STRICT;

CREATE TABLE sites_zones (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    site_terrestre_id TEXT NOT NULL CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----'),
    nom TEXT NOT NULL,
    type_site TEXT,
    surface_ha TEXT CHECK(surface_ha IS NULL OR (CASE WHEN json_valid(surface_ha) THEN json_type(surface_ha) IN ('integer','real') ELSE surface_ha IN ('NaN','Infinity','-Infinity') END)),
    geom BLOB NOT NULL CHECK(geom IS NULL OR (ST_SRID(geom)=3950 AND CoordDimension(geom)='XY' AND ST_IsEmpty(geom)=0 AND ST_IsValid(geom)=1 AND GeometryType(geom) IN ('MULTIPOINT','MULTILINESTRING','MULTIPOLYGON'))),
    modifie_par TEXT,
    date_modification TEXT,
    FOREIGN KEY (site_terrestre_id) REFERENCES sites_terrestres(id) ON DELETE RESTRICT
) STRICT;

CREATE TABLE statuts_prestations (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    code TEXT NOT NULL,
    libelle TEXT NOT NULL,
    modifie_par TEXT,
    date_modification TEXT,
    UNIQUE (code),
    UNIQUE (libelle),
    CHECK (code IN ('PLANIFIE','EN_COURS','TERMINE','ANNULE'))
) STRICT;

CREATE TABLE techniciens (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    nom TEXT NOT NULL,
    prenom TEXT,
    login TEXT,
    actif INTEGER DEFAULT true NOT NULL CHECK(actif IN (0,1)),
    modifie_par TEXT,
    date_modification TEXT,
    UNIQUE (login)
) STRICT;

CREATE TABLE types_prestations (
    id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) NOT NULL CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----'),
    categorie_id TEXT NOT NULL CHECK(length(categorie_id)=36 AND categorie_id=lower(categorie_id) AND length(replace(categorie_id,'-',''))=32 AND replace(categorie_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(categorie_id,9,1)||substr(categorie_id,14,1)||substr(categorie_id,19,1)||substr(categorie_id,24,1)='----'),
    code TEXT NOT NULL,
    libelle TEXT NOT NULL,
    actif INTEGER DEFAULT true NOT NULL CHECK(actif IN (0,1)),
    modifie_par TEXT,
    date_modification TEXT,
    FOREIGN KEY (categorie_id) REFERENCES prestations_categorie(id) ON DELETE RESTRICT,
    UNIQUE (code)
) STRICT;

SELECT RecoverGeometryColumn('ah_ouvrage','geom',3950,'LINESTRING','XY');

SELECT CreateSpatialIndex('ah_ouvrage','geom');

SELECT RecoverGeometryColumn('ah_sections','geom_reference',3950,'LINESTRING','XY');

SELECT CreateSpatialIndex('ah_sections','geom_reference');

SELECT RecoverGeometryColumn('ah_stockage','geom',3950,'POLYGON','XY');

SELECT CreateSpatialIndex('ah_stockage','geom');

SELECT RecoverGeometryColumn('communes','geom',3950,'MULTIPOLYGON','XY');

SELECT CreateSpatialIndex('communes','geom');

SELECT RecoverGeometryColumn('cours_eau','geom',3950,'MULTILINESTRING','XY');

SELECT CreateSpatialIndex('cours_eau','geom');

SELECT RecoverGeometryColumn('digues_reperes','geom_reference',3950,'LINESTRING','XY');

SELECT CreateSpatialIndex('digues_reperes','geom_reference');

SELECT RecoverGeometryColumn('prestations','geom',3950,'GEOMETRY','XY');

SELECT CreateSpatialIndex('prestations','geom');

SELECT RecoverGeometryColumn('sites_terrestres','geom',3950,'GEOMETRY','XY');

SELECT CreateSpatialIndex('sites_terrestres','geom');

SELECT RecoverGeometryColumn('sites_zones','geom',3950,'GEOMETRY','XY');

SELECT CreateSpatialIndex('sites_zones','geom');

CREATE INDEX idx_ah_ouvrage_ah_id ON ah_ouvrage(ah_id);

CREATE INDEX idx_ah_sections_ah_id ON ah_sections(ah_id);

CREATE INDEX idx_ah_sections_cours_eau_id ON ah_sections(cours_eau_id);

CREATE INDEX idx_ah_stockage_ah_id ON ah_stockage(ah_id);

CREATE INDEX idx_digues_reperes_digue_id ON digues_reperes(digue_id);

CREATE INDEX idx_digues_reperes_riviere_id ON digues_reperes(riviere_id);

CREATE INDEX idx_prestations_ah_ouvrage_id ON prestations(ah_ouvrage_id);

CREATE INDEX idx_prestations_ah_section_id ON prestations(ah_section_id);

CREATE INDEX idx_prestations_ah_stockage_id ON prestations(ah_stockage_id);

CREATE INDEX idx_prestations_cours_eau_id ON prestations(cours_eau_id);

CREATE INDEX idx_prestations_digue_id ON prestations(digue_id);

CREATE INDEX idx_prestations_prestataire_id ON prestations(prestataire_id);

CREATE INDEX idx_prestations_site_terrestre_id ON prestations(site_terrestre_id);

CREATE INDEX idx_prestations_site_zone_id ON prestations(site_zone_id);

CREATE INDEX idx_prestations_statut_id ON prestations(statut_id);

CREATE INDEX idx_prestations_technicien_id ON prestations(technicien_id);

CREATE INDEX idx_prestations_type_prestation_id ON prestations(type_prestation_id);

CREATE INDEX idx_sites_zones_site_terrestre_id ON sites_zones(site_terrestre_id);

CREATE INDEX idx_types_prestations_categorie_id ON types_prestations(categorie_id);

CREATE INDEX idx_digues_reperes_riviere_rive ON digues_reperes(riviere_id,rive);

CREATE TABLE _controle_reperes (
    digue_id TEXT PRIMARY KEY REFERENCES digues(id) ON DELETE CASCADE,
    nombre INTEGER NOT NULL,
    anomalie INTEGER GENERATED ALWAYS AS (CASE WHEN nombre<>1 THEN 2 END) VIRTUAL
        REFERENCES _ecriture_legacy(id) DEFERRABLE INITIALLY DEFERRED
) STRICT;

-- Le contrôle différé suit le nombre réel de repères, même en SQL direct.
CREATE TRIGGER controle_reperes_insertion BEFORE INSERT ON _controle_reperes
WHEN NEW.nombre <> (SELECT count(*) FROM digues_reperes WHERE digue_id=NEW.digue_id)
BEGIN
 SELECT RAISE(ABORT,'Nombre de repères incohérent');
END;

CREATE TRIGGER controle_reperes_modification BEFORE UPDATE ON _controle_reperes
WHEN NEW.digue_id IS NOT OLD.digue_id OR NEW.nombre <> (SELECT count(*) FROM digues_reperes WHERE digue_id=NEW.digue_id)
BEGIN
 SELECT RAISE(ABORT,'Contrôle de repères incohérent');
END;

CREATE TRIGGER controle_reperes_suppression BEFORE DELETE ON _controle_reperes
WHEN EXISTS(SELECT 1 FROM digues WHERE id=OLD.digue_id)
BEGIN
 SELECT RAISE(ABORT,'Digue encore présente');
END;

CREATE TRIGGER controle_digue AFTER INSERT ON digues BEGIN
 INSERT INTO _controle_reperes(digue_id,nombre) VALUES(NEW.id,0);
END;

CREATE TRIGGER compte_repere_INSERT AFTER INSERT ON digues_reperes BEGIN
 UPDATE _controle_reperes SET nombre=nombre+1 WHERE digue_id=NEW.digue_id;
END;

CREATE TRIGGER compte_repere_DELETE AFTER DELETE ON digues_reperes BEGIN
 UPDATE _controle_reperes SET nombre=nombre-1 WHERE digue_id=OLD.digue_id;
END;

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
    CASE
        WHEN p.site_zone_id IS NOT NULL THEN z.geom
        WHEN p.ah_stockage_id IS NOT NULL THEN COALESCE(p.geom, s.geom)
        WHEN p.ah_ouvrage_id IS NOT NULL THEN COALESCE(p.geom, o.geom)
        ELSE p.geom
    END AS geom,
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
    p.site_zone_id,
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
LEFT JOIN sites_zones z ON z.id=p.site_zone_id
LEFT JOIN ah_stockage s ON s.id=p.ah_stockage_id
LEFT JOIN ah_ouvrage o ON o.id=p.ah_ouvrage_id;

CREATE VIEW prestations_fiches AS
SELECT
    p.id,
    p.intitule,
    tp.libelle AS type_prestation,
    pr.nom AS prestataire,
    s.libelle AS statut,
    NULLIF(trim(coalesce(trim(t.prenom),'')||' '||coalesce(trim(t.nom),'')), '') AS technicien,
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
    p.cours_eau_id, p.digue_id, p.ah_stockage_id, p.ah_ouvrage_id, p.site_terrestre_id, p.site_zone_id,
    p.nombre_points,
    p.origine_mesures,
    p.ah_section_id
FROM prestations AS p
JOIN types_prestations AS tp ON tp.id = p.type_prestation_id
JOIN prestataires AS pr ON pr.id = p.prestataire_id
JOIN statuts_prestations AS s ON s.id = p.statut_id
JOIN techniciens AS t ON t.id = p.technicien_id;

CREATE VIEW prestations__ah AS
SELECT lower(substr(h,1,8)||'-'||substr(h,9,4)||'-'||substr(h,13,4)||'-'||substr(h,17,4)||'-'||substr(h,21)) AS id,
       prestation_id, ah_id
FROM (SELECT links.*,MD5Checksum('prestations__ah:' || links.prestation_id || ':' || links.ah_id) AS h FROM (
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
) AS links);

CREATE VIEW prestations__sites_terrestres AS
SELECT lower(substr(h,1,8)||'-'||substr(h,9,4)||'-'||substr(h,13,4)||'-'||substr(h,17,4)||'-'||substr(h,21)) AS id,
       prestation_id, site_terrestre_id
FROM (SELECT links.*,MD5Checksum('prestations__sites_terrestres:' || links.prestation_id || ':' || links.site_terrestre_id) AS h FROM (
    SELECT id AS prestation_id, site_terrestre_id FROM prestations WHERE site_terrestre_id IS NOT NULL
    UNION
    SELECT p.id AS prestation_id, z.site_terrestre_id
    FROM prestations AS p
    JOIN sites_zones AS z ON z.id = p.site_zone_id
) AS links);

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

CREATE TABLE _qgis_types (
    points BLOB,
    lignes BLOB,
    polygones BLOB,
    CHECK (0)
) STRICT;

SELECT RecoverGeometryColumn('_qgis_types','points',3950,'MULTIPOINT','XY');

SELECT RecoverGeometryColumn('_qgis_types','lignes',3950,'MULTILINESTRING','XY');

SELECT RecoverGeometryColumn('_qgis_types','polygones',3950,'MULTIPOLYGON','XY');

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

INSERT INTO views_geometry_columns VALUES ('qgis_digues_carte','geom','qgis_fid','digues_reperes','geom_reference',1);

INSERT INTO views_geometry_columns VALUES ('qgis_ah_sections_carte','geom','qgis_fid','ah_sections','geom_reference',1);

CREATE VIEW qgis_prestations_carte_points AS SELECT v.*,p.rowid AS qgis_fid FROM prestations_carte v JOIN prestations p ON v.id=p.id WHERE ST_Dimension(v.geom)=0;

INSERT INTO views_geometry_columns VALUES ('qgis_prestations_carte_points','geom','qgis_fid','_qgis_types','points',1);

CREATE VIEW qgis_sites_zones_points AS SELECT *,rowid AS qgis_fid FROM sites_zones WHERE ST_Dimension(geom)=0;

INSERT INTO views_geometry_columns VALUES ('qgis_sites_zones_points','geom','qgis_fid','_qgis_types','points',1);

CREATE VIEW qgis_prestations_carte_lignes AS SELECT v.*,p.rowid AS qgis_fid FROM prestations_carte v JOIN prestations p ON v.id=p.id WHERE ST_Dimension(v.geom)=1;

INSERT INTO views_geometry_columns VALUES ('qgis_prestations_carte_lignes','geom','qgis_fid','_qgis_types','lignes',1);

CREATE VIEW qgis_sites_zones_lignes AS SELECT *,rowid AS qgis_fid FROM sites_zones WHERE ST_Dimension(geom)=1;

INSERT INTO views_geometry_columns VALUES ('qgis_sites_zones_lignes','geom','qgis_fid','_qgis_types','lignes',1);

CREATE VIEW qgis_prestations_carte_polygones AS SELECT v.*,p.rowid AS qgis_fid FROM prestations_carte v JOIN prestations p ON v.id=p.id WHERE ST_Dimension(v.geom)=2;

INSERT INTO views_geometry_columns VALUES ('qgis_prestations_carte_polygones','geom','qgis_fid','_qgis_types','polygones',1);

CREATE VIEW qgis_sites_zones_polygones AS SELECT *,rowid AS qgis_fid FROM sites_zones WHERE ST_Dimension(geom)=2;

INSERT INTO views_geometry_columns VALUES ('qgis_sites_zones_polygones','geom','qgis_fid','_qgis_types','polygones',1);

CREATE VIEW qgis_zones_libelles AS
WITH libelles AS (SELECT z.*,z.rowid AS qgis_fid,coalesce(z.nom,'Zone sans nom') || ' — ' || coalesce(s.nom,'Site sans nom') AS base
 FROM sites_zones z LEFT JOIN sites_terrestres s ON s.id=z.site_terrestre_id)
SELECT *,base || CASE WHEN count(*) OVER(PARTITION BY base)>1 THEN ' [' ||
 CASE WHEN count(*) OVER(PARTITION BY base,substr(id,1,8))>1 THEN id ELSE substr(id,1,8) END || ']' ELSE '' END AS libelle_selection_sql FROM libelles;

INSERT INTO prestations_categorie (id,libelle,ordre) VALUES ('4946680e-3547-5f25-8508-2929a7f7a79e','Entretien manuel',2);

INSERT INTO prestations_categorie (id,libelle,ordre) VALUES ('60410105-fbdd-5890-9d20-a331b4e61e88','Génie écologique',3);

INSERT INTO prestations_categorie (id,libelle,ordre) VALUES ('ae1b972a-e127-5216-9660-7c66583eb893','Plantations',4);

INSERT INTO prestations_categorie (id,libelle,ordre) VALUES ('cf2572fb-9365-5ac5-bdf4-0d66581d9aaa','Entretien mécanique',1);

INSERT INTO statuts_prestations (id,code,libelle) VALUES ('421801d8-30be-4a5a-8e18-cb2b9ac0ea37','TERMINE','Terminé');

INSERT INTO statuts_prestations (id,code,libelle) VALUES ('58554fd0-fcc2-45b6-aa19-cc4a897af3fb','PLANIFIE','Planifié');

INSERT INTO statuts_prestations (id,code,libelle) VALUES ('9ee713ca-13a1-4358-b5d8-fa79627fc256','EN_COURS','En cours');

INSERT INTO statuts_prestations (id,code,libelle) VALUES ('fdd48590-aace-4693-946e-80c1f4d8693f','ANNULE','Annulé');

CREATE TRIGGER garde_ah_INSERT BEFORE INSERT ON ah BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah.rowid') WHERE EXISTS(SELECT 1 FROM ah WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah.id') WHERE EXISTS(SELECT 1 FROM ah WHERE id=NEW.id);
END;

CREATE TRIGGER garde_ah_UPDATE BEFORE UPDATE ON ah BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah.rowid') WHERE EXISTS(SELECT 1 FROM ah WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah.id') WHERE EXISTS(SELECT 1 FROM ah WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_ah_DELETE BEFORE DELETE ON ah BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_ah BEFORE UPDATE OF modifie_par,date_modification ON ah BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_ah_INSERT AFTER INSERT ON ah BEGIN
UPDATE ah SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_ah_UPDATE AFTER UPDATE OF id,nom ON ah BEGIN
UPDATE ah SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_ah_ouvrage_INSERT BEFORE INSERT ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_ouvrage') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.rowid') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.id') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE id=NEW.id);
END;

CREATE TRIGGER garde_ah_ouvrage_UPDATE BEFORE UPDATE ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_ouvrage') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.rowid') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_ouvrage.id') WHERE EXISTS(SELECT 1 FROM ah_ouvrage WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_ah_ouvrage_DELETE BEFORE DELETE ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_ah_ouvrage BEFORE UPDATE OF modifie_par,date_modification ON ah_ouvrage BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_ah_ouvrage_INSERT AFTER INSERT ON ah_ouvrage BEGIN
UPDATE ah_ouvrage SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_ah_ouvrage_UPDATE AFTER UPDATE OF id,ah_id,nom,geom ON ah_ouvrage BEGIN
UPDATE ah_ouvrage SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_ah_sections_INSERT BEFORE INSERT ON ah_sections BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_sections') WHERE NEW.id IS NULL OR NEW.revision_validation IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_sections.rowid') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_sections.ah_id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE ah_id=NEW.ah_id AND cours_eau_id=NEW.cours_eau_id AND debut_fraction=NEW.debut_fraction AND fin_fraction=NEW.fin_fraction);
SELECT RAISE(ABORT,'Collision interdite ah_sections.id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE id=NEW.id);
END;

CREATE TRIGGER garde_ah_sections_UPDATE BEFORE UPDATE ON ah_sections BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_sections') WHERE NEW.id IS NULL OR NEW.revision_validation IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_sections.rowid') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_sections.ah_id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE ah_id=NEW.ah_id AND cours_eau_id=NEW.cours_eau_id AND debut_fraction=NEW.debut_fraction AND fin_fraction=NEW.fin_fraction AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_sections.id') WHERE EXISTS(SELECT 1 FROM ah_sections WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_ah_sections_DELETE BEFORE DELETE ON ah_sections BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_ah_sections BEFORE UPDATE OF modifie_par,date_modification ON ah_sections BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_ah_sections_INSERT AFTER INSERT ON ah_sections BEGIN
UPDATE ah_sections SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_ah_sections_UPDATE AFTER UPDATE OF id,ah_id,cours_eau_id,debut_fraction,fin_fraction,geom_reference,geom_cours_eau_signature,revision_validation,valide_par,date_validation,commentaire ON ah_sections BEGIN
UPDATE ah_sections SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_ah_stockage_INSERT BEFORE INSERT ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_stockage') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_stockage.rowid') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.ah_id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE ah_id=NEW.ah_id);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE id=NEW.id);
END;

CREATE TRIGGER garde_ah_stockage_UPDATE BEFORE UPDATE ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur ah_stockage') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite ah_stockage.rowid') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.ah_id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE ah_id=NEW.ah_id AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite ah_stockage.id') WHERE EXISTS(SELECT 1 FROM ah_stockage WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_ah_stockage_DELETE BEFORE DELETE ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_ah_stockage BEFORE UPDATE OF modifie_par,date_modification ON ah_stockage BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_ah_stockage_INSERT AFTER INSERT ON ah_stockage BEGIN
UPDATE ah_stockage SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_ah_stockage_UPDATE AFTER UPDATE OF id,ah_id,nom,categorie,surface_ha,geom ON ah_stockage BEGIN
UPDATE ah_stockage SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_communes_INSERT BEFORE INSERT ON communes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur communes') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite communes.rowid') WHERE EXISTS(SELECT 1 FROM communes WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite communes.insee') WHERE EXISTS(SELECT 1 FROM communes WHERE insee=NEW.insee);
SELECT RAISE(ABORT,'Collision interdite communes.id') WHERE EXISTS(SELECT 1 FROM communes WHERE id=NEW.id);
END;

CREATE TRIGGER garde_communes_UPDATE BEFORE UPDATE ON communes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur communes') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite communes.rowid') WHERE EXISTS(SELECT 1 FROM communes WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite communes.insee') WHERE EXISTS(SELECT 1 FROM communes WHERE insee=NEW.insee AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite communes.id') WHERE EXISTS(SELECT 1 FROM communes WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_communes_DELETE BEFORE DELETE ON communes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_communes BEFORE UPDATE OF modifie_par,date_modification ON communes BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_communes_INSERT AFTER INSERT ON communes BEGIN
UPDATE communes SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_communes_UPDATE AFTER UPDATE OF id,insee,nom,geom ON communes BEGIN
UPDATE communes SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_cours_eau_INSERT BEFORE INSERT ON cours_eau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cours_eau') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite cours_eau.rowid') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite cours_eau.id') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE id=NEW.id);
END;

CREATE TRIGGER garde_cours_eau_UPDATE BEFORE UPDATE ON cours_eau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur cours_eau') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite cours_eau.rowid') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite cours_eau.id') WHERE EXISTS(SELECT 1 FROM cours_eau WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_cours_eau_DELETE BEFORE DELETE ON cours_eau BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_cours_eau BEFORE UPDATE OF modifie_par,date_modification ON cours_eau BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_cours_eau_INSERT AFTER INSERT ON cours_eau BEGIN
UPDATE cours_eau SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_cours_eau_UPDATE AFTER UPDATE OF id,nom,type_ecoulement,direction,source,geom ON cours_eau BEGIN
UPDATE cours_eau SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_digues_INSERT BEFORE INSERT ON digues BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues.rowid') WHERE EXISTS(SELECT 1 FROM digues WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite digues.id') WHERE EXISTS(SELECT 1 FROM digues WHERE id=NEW.id);
END;

CREATE TRIGGER garde_digues_UPDATE BEFORE UPDATE ON digues BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues.rowid') WHERE EXISTS(SELECT 1 FROM digues WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite digues.id') WHERE EXISTS(SELECT 1 FROM digues WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_digues_DELETE BEFORE DELETE ON digues BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_digues BEFORE UPDATE OF modifie_par,date_modification ON digues BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_digues_INSERT AFTER INSERT ON digues BEGIN
UPDATE digues SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_digues_UPDATE AFTER UPDATE OF id,nom,identifiant_externe,commentaire ON digues BEGIN
UPDATE digues SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_digues_reperes_INSERT BEFORE INSERT ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues_reperes') WHERE NEW.id IS NULL OR NEW.revision_validation IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues_reperes.rowid') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite digues_reperes.id') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE id=NEW.id);
END;

CREATE TRIGGER garde_digues_reperes_UPDATE BEFORE UPDATE ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur digues_reperes') WHERE NEW.id IS NULL OR NEW.revision_validation IS NULL;
SELECT RAISE(ABORT,'Collision interdite digues_reperes.rowid') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite digues_reperes.id') WHERE EXISTS(SELECT 1 FROM digues_reperes WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_digues_reperes_DELETE BEFORE DELETE ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_digues_reperes BEFORE UPDATE OF modifie_par,date_modification ON digues_reperes BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_digues_reperes_INSERT AFTER INSERT ON digues_reperes BEGIN
UPDATE digues_reperes SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_digues_reperes_UPDATE AFTER UPDATE OF id,digue_id,riviere_id,rive,debut_fraction,fin_fraction,geom_reference,geom_riviere_signature,revision_validation ON digues_reperes BEGIN
UPDATE digues_reperes SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_prestataires_INSERT BEFORE INSERT ON prestataires BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestataires') WHERE NEW.id IS NULL OR NEW.actif IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestataires.rowid') WHERE EXISTS(SELECT 1 FROM prestataires WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestataires.id') WHERE EXISTS(SELECT 1 FROM prestataires WHERE id=NEW.id);
END;

CREATE TRIGGER garde_prestataires_UPDATE BEFORE UPDATE ON prestataires BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestataires') WHERE NEW.id IS NULL OR NEW.actif IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestataires.rowid') WHERE EXISTS(SELECT 1 FROM prestataires WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestataires.id') WHERE EXISTS(SELECT 1 FROM prestataires WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_prestataires_DELETE BEFORE DELETE ON prestataires BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_prestataires BEFORE UPDATE OF modifie_par,date_modification ON prestataires BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_prestataires_INSERT AFTER INSERT ON prestataires BEGIN
UPDATE prestataires SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_prestataires_UPDATE AFTER UPDATE OF id,nom,actif ON prestataires BEGIN
UPDATE prestataires SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_prestations_INSERT BEFORE INSERT ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations') WHERE NEW.id IS NULL OR NEW.position IS NULL OR NEW.rive IS NULL OR NEW.possede_geometrie IS NULL OR NEW.origine_mesures IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations.rowid') WHERE EXISTS(SELECT 1 FROM prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations.id') WHERE EXISTS(SELECT 1 FROM prestations WHERE id=NEW.id);
END;

CREATE TRIGGER garde_prestations_UPDATE BEFORE UPDATE ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations') WHERE NEW.id IS NULL OR NEW.position IS NULL OR NEW.rive IS NULL OR NEW.possede_geometrie IS NULL OR NEW.origine_mesures IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations.rowid') WHERE EXISTS(SELECT 1 FROM prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations.id') WHERE EXISTS(SELECT 1 FROM prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_prestations_DELETE BEFORE DELETE ON prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_prestations BEFORE UPDATE OF modifie_par,date_modification ON prestations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_prestations_INSERT AFTER INSERT ON prestations BEGIN
UPDATE prestations SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_prestations_UPDATE AFTER UPDATE OF cours_eau_id,digue_id,ah_stockage_id,ah_ouvrage_id,site_terrestre_id,site_zone_id,id,intitule,type_prestation_id,prestataire_id,statut_id,date_debut,date_fin,quantite,unite,description,position,rive,photo_1,photo_1_commentaire,photo_2,photo_2_commentaire,geom,technicien_id,ah_section_id ON prestations BEGIN
UPDATE prestations SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_prestations_categorie_INSERT BEFORE INSERT ON prestations_categorie BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations_categorie') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.rowid') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.libelle') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE libelle=NEW.libelle);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.id') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE id=NEW.id);
END;

CREATE TRIGGER garde_prestations_categorie_UPDATE BEFORE UPDATE ON prestations_categorie BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur prestations_categorie') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.rowid') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.libelle') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE libelle=NEW.libelle AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite prestations_categorie.id') WHERE EXISTS(SELECT 1 FROM prestations_categorie WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_prestations_categorie_DELETE BEFORE DELETE ON prestations_categorie BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER garde_sites_terrestres_INSERT BEFORE INSERT ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur sites_terrestres') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.rowid') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.id') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE id=NEW.id);
END;

CREATE TRIGGER garde_sites_terrestres_UPDATE BEFORE UPDATE ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur sites_terrestres') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.rowid') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite sites_terrestres.id') WHERE EXISTS(SELECT 1 FROM sites_terrestres WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_sites_terrestres_DELETE BEFORE DELETE ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_sites_terrestres BEFORE UPDATE OF modifie_par,date_modification ON sites_terrestres BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_sites_terrestres_INSERT AFTER INSERT ON sites_terrestres BEGIN
UPDATE sites_terrestres SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_sites_terrestres_UPDATE AFTER UPDATE OF id,nom,geom ON sites_terrestres BEGIN
UPDATE sites_terrestres SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_sites_zones_INSERT BEFORE INSERT ON sites_zones BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur sites_zones') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite sites_zones.rowid') WHERE EXISTS(SELECT 1 FROM sites_zones WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite sites_zones.id') WHERE EXISTS(SELECT 1 FROM sites_zones WHERE id=NEW.id);
END;

CREATE TRIGGER garde_sites_zones_UPDATE BEFORE UPDATE ON sites_zones BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur sites_zones') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite sites_zones.rowid') WHERE EXISTS(SELECT 1 FROM sites_zones WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite sites_zones.id') WHERE EXISTS(SELECT 1 FROM sites_zones WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_sites_zones_DELETE BEFORE DELETE ON sites_zones BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_sites_zones BEFORE UPDATE OF modifie_par,date_modification ON sites_zones BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_sites_zones_INSERT AFTER INSERT ON sites_zones BEGIN
UPDATE sites_zones SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_sites_zones_UPDATE AFTER UPDATE OF id,site_terrestre_id,nom,type_site,surface_ha,geom ON sites_zones BEGIN
UPDATE sites_zones SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_statuts_prestations_INSERT BEFORE INSERT ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur statuts_prestations') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.rowid') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.libelle') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE libelle=NEW.libelle);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.code') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.id') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE id=NEW.id);
END;

CREATE TRIGGER garde_statuts_prestations_UPDATE BEFORE UPDATE ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur statuts_prestations') WHERE NEW.id IS NULL;
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.rowid') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.libelle') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE libelle=NEW.libelle AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.code') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite statuts_prestations.id') WHERE EXISTS(SELECT 1 FROM statuts_prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_statuts_prestations_DELETE BEFORE DELETE ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_statuts_prestations BEFORE UPDATE OF modifie_par,date_modification ON statuts_prestations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_statuts_prestations_INSERT AFTER INSERT ON statuts_prestations BEGIN
UPDATE statuts_prestations SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_statuts_prestations_UPDATE AFTER UPDATE OF id,code,libelle ON statuts_prestations BEGIN
UPDATE statuts_prestations SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_techniciens_INSERT BEFORE INSERT ON techniciens BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur techniciens') WHERE NEW.id IS NULL OR NEW.actif IS NULL;
SELECT RAISE(ABORT,'Collision interdite techniciens.rowid') WHERE EXISTS(SELECT 1 FROM techniciens WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite techniciens.login') WHERE EXISTS(SELECT 1 FROM techniciens WHERE login=NEW.login);
SELECT RAISE(ABORT,'Collision interdite techniciens.id') WHERE EXISTS(SELECT 1 FROM techniciens WHERE id=NEW.id);
END;

CREATE TRIGGER garde_techniciens_UPDATE BEFORE UPDATE ON techniciens BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur techniciens') WHERE NEW.id IS NULL OR NEW.actif IS NULL;
SELECT RAISE(ABORT,'Collision interdite techniciens.rowid') WHERE EXISTS(SELECT 1 FROM techniciens WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite techniciens.login') WHERE EXISTS(SELECT 1 FROM techniciens WHERE login=NEW.login AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite techniciens.id') WHERE EXISTS(SELECT 1 FROM techniciens WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_techniciens_DELETE BEFORE DELETE ON techniciens BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_techniciens BEFORE UPDATE OF modifie_par,date_modification ON techniciens BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_techniciens_INSERT AFTER INSERT ON techniciens BEGIN
UPDATE techniciens SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_techniciens_UPDATE AFTER UPDATE OF id,nom,prenom,login,actif ON techniciens BEGIN
UPDATE techniciens SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
END;

CREATE TRIGGER garde_types_prestations_INSERT BEFORE INSERT ON types_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur types_prestations') WHERE NEW.id IS NULL OR NEW.actif IS NULL;
SELECT RAISE(ABORT,'Collision interdite types_prestations.rowid') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE rowid=NEW.rowid);
SELECT RAISE(ABORT,'Collision interdite types_prestations.code') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE code=NEW.code);
SELECT RAISE(ABORT,'Collision interdite types_prestations.id') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE id=NEW.id);
END;

CREATE TRIGGER garde_types_prestations_UPDATE BEFORE UPDATE ON types_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
SELECT RAISE(ABORT,'NULL explicite interdit sur types_prestations') WHERE NEW.id IS NULL OR NEW.actif IS NULL;
SELECT RAISE(ABORT,'Collision interdite types_prestations.rowid') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE rowid=NEW.rowid AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_prestations.code') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE code=NEW.code AND rowid<>OLD.rowid);
SELECT RAISE(ABORT,'Collision interdite types_prestations.id') WHERE EXISTS(SELECT 1 FROM types_prestations WHERE id=NEW.id AND rowid<>OLD.rowid);
END;

CREATE TRIGGER garde_types_prestations_DELETE BEFORE DELETE ON types_prestations BEGIN
SELECT RAISE(ABORT,'Connexion GEMAPI avec intégrité active requise') WHERE NOT EXISTS(SELECT 1 FROM _ecriture_legacy WHERE id=1) OR (SELECT foreign_keys FROM pragma_foreign_keys)<>1
        OR (SELECT recursive_triggers FROM pragma_recursive_triggers)<>1
        OR (SELECT ignore_check_constraints FROM pragma_ignore_check_constraints)<>0;
END;

CREATE TRIGGER attribution_types_prestations BEFORE UPDATE OF modifie_par,date_modification ON types_prestations BEGIN
SELECT RAISE(ABORT,'Horodatage ou auteur incorrect') WHERE NEW.modifie_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR (NEW.date_modification IS NOT (SELECT instant FROM _ecriture_legacy) AND NEW.date_modification IS NOT (CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END));
END;

CREATE TRIGGER auteur_types_prestations_INSERT AFTER INSERT ON types_prestations BEGIN
UPDATE types_prestations SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=(SELECT instant FROM _ecriture_legacy) WHERE id=NEW.id;
END;

CREATE TRIGGER auteur_types_prestations_UPDATE AFTER UPDATE OF id,categorie_id,code,libelle,actif ON types_prestations BEGIN
UPDATE types_prestations SET modifie_par=(SELECT auteur FROM _ecriture_legacy),date_modification=CASE WHEN OLD.date_modification IS NULL OR (SELECT instant FROM _ecriture_legacy)>OLD.date_modification THEN (SELECT instant FROM _ecriture_legacy)
        WHEN substr(OLD.date_modification,21,6)='999999' THEN
            strftime('%Y-%m-%dT%H:%M:%S',substr(OLD.date_modification,1,19),'+1 second')||'.000000+00:00'
        ELSE substr(OLD.date_modification,1,20)||printf('%06d',cast(substr(OLD.date_modification,21,6) AS INTEGER)+1)||'+00:00' END WHERE id=NEW.id;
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
SELECT RAISE(ABORT,'Validateur ou date de validation incorrects') WHERE NEW.valide_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR NEW.date_validation IS NOT (SELECT instant FROM _ecriture_legacy);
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
SELECT RAISE(ABORT,'Validateur ou date de validation incorrects') WHERE NEW.valide_par IS NOT (SELECT auteur FROM _ecriture_legacy) OR NEW.date_validation IS NOT (SELECT instant FROM _ecriture_legacy);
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

CREATE TRIGGER mesures_update AFTER UPDATE OF geom,cours_eau_id,digue_id,ah_stockage_id,ah_ouvrage_id,site_terrestre_id,site_zone_id,ah_section_id ON prestations BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures WHERE id=prestations.id) WHERE id=NEW.id;
END;

CREATE TRIGGER mesures_ah_stockage AFTER UPDATE OF geom ON ah_stockage WHEN AsBinary(OLD.geom) IS NOT AsBinary(NEW.geom) BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures WHERE id=prestations.id) WHERE geom IS NULL AND ah_stockage_id=NEW.id;
END;

CREATE TRIGGER mesures_ah_ouvrage AFTER UPDATE OF geom ON ah_ouvrage WHEN AsBinary(OLD.geom) IS NOT AsBinary(NEW.geom) BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures WHERE id=prestations.id) WHERE geom IS NULL AND ah_ouvrage_id=NEW.id;
END;

CREATE TRIGGER mesures_sites_zones AFTER UPDATE OF geom ON sites_zones WHEN AsBinary(OLD.geom) IS NOT AsBinary(NEW.geom) BEGIN
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures)=(SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis,possede_geometrie,origine_mesures FROM _mesures WHERE id=prestations.id) WHERE geom IS NULL AND site_zone_id=NEW.id;
END;

PRAGMA application_id=1195724108;

PRAGMA user_version=1;

COMMIT;
