# Déclarations installées et définition 08B

Le catalogue de départ provient de la base distribuée. Le catalogue cible a été construit exclusivement en mémoire. Les lignes − et + donnent les déclarations affectées et les FK explicites. Une table sans écart peut changer de contenu, de vues ou de déclencheurs. [Valeurs des nomenclatures](lot08/referentiels.md)

800 — 50 tables, 453 colonnes, 111 FK, 22 colonnes spatiales.

08B — 49 tables, 454 colonnes, 112 FK, 23 colonnes spatiales.

## _ecriture

Déclarations identiques.


## _qgis_types

Déclarations identiques.


## ah

Déclarations identiques.


## ah_ouvrage

Déclarations identiques.


## ah_sections

Déclarations identiques.


## ah_stockage

```text
− ah_id TEXT NOT NULL UNIQUE REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----')
+ ah_id TEXT NOT NULL REFERENCES ah(id) ON DELETE RESTRICT CHECK(length(ah_id)=36 AND ah_id=lower(ah_id) AND length(replace(ah_id,'-',''))=32 AND replace(ah_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_id,9,1)||substr(ah_id,14,1)||substr(ah_id,19,1)||substr(ah_id,24,1)='----')
```


## bassin_hydrographique

Déclarations identiques.


## categories_desordre

Déclarations identiques.


## cheminements

```text
− troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----')
+ digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT
− CONSTRAINT cheminements_parent_unique CHECK (((site_terrestre_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1)
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1)
```

- FK retirée · troncon_id → troncons.id · ON DELETE RESTRICT
- FK ajoutée · digue_id → digues.id · ON DELETE RESTRICT

## communes

Déclarations identiques.


## contour_administratif

Déclarations identiques.


## cotes

Déclarations identiques.


## cours_eau

Déclarations identiques.


## desordres

```text
− troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----')
− mobilier_id TEXT REFERENCES mobilier(id) ON DELETE RESTRICT CHECK(length(mobilier_id)=36 AND mobilier_id=lower(mobilier_id) AND length(replace(mobilier_id,'-',''))=32 AND replace(mobilier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(mobilier_id,9,1)||substr(mobilier_id,14,1)||substr(mobilier_id,19,1)||substr(mobilier_id,24,1)='----')
+ partie_physique_id TEXT REFERENCES parties_physiques(id) ON DELETE RESTRICT CHECK(length(partie_physique_id)=36 AND partie_physique_id=lower(partie_physique_id) AND length(replace(partie_physique_id,'-',''))=32 AND replace(partie_physique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(partie_physique_id,9,1)||substr(partie_physique_id,14,1)||substr(partie_physique_id,19,1)||substr(partie_physique_id,24,1)='----')
+ structure_id TEXT REFERENCES structures_constitutives(id) ON DELETE RESTRICT
− CONSTRAINT ck_desordre_cible_directe CHECK (((troncon_id IS NOT NULL) + (digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (mobilier_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL)) = 1)
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1)
```

- FK retirée · mobilier_id → mobilier.id · ON DELETE RESTRICT
- FK retirée · troncon_id → troncons.id · ON DELETE RESTRICT
- FK ajoutée · partie_physique_id → parties_physiques.id · ON DELETE RESTRICT
- FK ajoutée · structure_id → structures_constitutives.id · ON DELETE RESTRICT

## digues

```text
+ geom BLOB CHECK (geom IS NULL OR (ST_IsValid(geom)=1 AND ST_IsEmpty(geom)=0 AND ST_Length(geom)>0))
+ source_trace TEXT
− FOREIGN KEY (id) REFERENCES digues_reperes(digue_id) DEFERRABLE INITIALLY DEFERRED
```

- FK retirée · id → digues_reperes.digue_id · ON DELETE NO ACTION

## digues_reperes

Déclarations identiques.


## equipements_mesure

```text
− troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----')
+ digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT
+ ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT
+ ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT
+ ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) <= 1)
```

- FK retirée · troncon_id → troncons.id · ON DELETE RESTRICT
- FK ajoutée · ah_ouvrage_id → ah_ouvrage.id · ON DELETE RESTRICT
- FK ajoutée · ah_section_id → ah_sections.id · ON DELETE RESTRICT
- FK ajoutée · ah_stockage_id → ah_stockage.id · ON DELETE RESTRICT
- FK ajoutée · digue_id → digues.id · ON DELETE RESTRICT

## familles_vegetation

Déclarations identiques.


## fonctions_structure

Déclarations identiques.


## materiaux_structure

Déclarations identiques.


## mobilier

```text
− id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----')
− designation TEXT NOT NULL
− type_id TEXT NOT NULL REFERENCES types_mobilier(id) ON DELETE RESTRICT
− commentaire TEXT
− date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))
− date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))
− geometry BLOB NOT NULL
− troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----')
− ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT CHECK(length(ah_ouvrage_id)=36 AND ah_ouvrage_id=lower(ah_ouvrage_id) AND length(replace(ah_ouvrage_id,'-',''))=32 AND replace(ah_ouvrage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_ouvrage_id,9,1)||substr(ah_ouvrage_id,14,1)||substr(ah_ouvrage_id,19,1)||substr(ah_ouvrage_id,24,1)='----')
− site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT CHECK(length(site_terrestre_id)=36 AND site_terrestre_id=lower(site_terrestre_id) AND length(replace(site_terrestre_id,'-',''))=32 AND replace(site_terrestre_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(site_terrestre_id,9,1)||substr(site_terrestre_id,14,1)||substr(site_terrestre_id,19,1)||substr(site_terrestre_id,24,1)='----')
− ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT CHECK(length(ah_stockage_id)=36 AND ah_stockage_id=lower(ah_stockage_id) AND length(replace(ah_stockage_id,'-',''))=32 AND replace(ah_stockage_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_stockage_id,9,1)||substr(ah_stockage_id,14,1)||substr(ah_stockage_id,19,1)||substr(ah_stockage_id,24,1)='----')
− ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT CHECK(length(ah_section_id)=36 AND ah_section_id=lower(ah_section_id) AND length(replace(ah_section_id,'-',''))=32 AND replace(ah_section_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ah_section_id,9,1)||substr(ah_section_id,14,1)||substr(ah_section_id,19,1)||substr(ah_section_id,24,1)='----')
− valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1))
− version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)
− cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))
− modifie_par TEXT
− date_modification TEXT CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
− CHECK (date_fin >= date_debut)
− CHECK (trim(designation, char(9,10,11,12,13,32)) <> '')
− CONSTRAINT mobilier_geom_contract CHECK (NOT ST_IsEmpty(geometry) AND ST_IsValid(geometry) AND GeometryType(geometry) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON'))
− CONSTRAINT mobilier_parent_unique CHECK (((site_terrestre_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1)
```

- FK retirée · ah_ouvrage_id → ah_ouvrage.id · ON DELETE RESTRICT
- FK retirée · ah_section_id → ah_sections.id · ON DELETE RESTRICT
- FK retirée · ah_stockage_id → ah_stockage.id · ON DELETE RESTRICT
- FK retirée · site_terrestre_id → sites_terrestres.id · ON DELETE RESTRICT
- FK retirée · troncon_id → troncons.id · ON DELETE RESTRICT
- FK retirée · type_id → types_mobilier.id · ON DELETE RESTRICT

## natures_structure → types_structure

Déclarations identiques.


## observations

```text
− troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----')
− mobilier_id TEXT REFERENCES mobilier(id) ON DELETE RESTRICT CHECK(length(mobilier_id)=36 AND mobilier_id=lower(mobilier_id) AND length(replace(mobilier_id,'-',''))=32 AND replace(mobilier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(mobilier_id,9,1)||substr(mobilier_id,14,1)||substr(mobilier_id,19,1)||substr(mobilier_id,24,1)='----')
+ partie_physique_id TEXT REFERENCES parties_physiques(id) ON DELETE RESTRICT CHECK(length(partie_physique_id)=36 AND partie_physique_id=lower(partie_physique_id) AND length(replace(partie_physique_id,'-',''))=32 AND replace(partie_physique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(partie_physique_id,9,1)||substr(partie_physique_id,14,1)||substr(partie_physique_id,19,1)||substr(partie_physique_id,24,1)='----')
+ digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT
+ structure_id TEXT REFERENCES structures_constitutives(id) ON DELETE RESTRICT
− CONSTRAINT ck_cible_unique CHECK (((desordre_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (mobilier_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL)) = 1)
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (desordre_id IS NOT NULL)) = 1)
```

- FK retirée · mobilier_id → mobilier.id · ON DELETE RESTRICT
- FK retirée · troncon_id → troncons.id · ON DELETE RESTRICT
- FK ajoutée · digue_id → digues.id · ON DELETE RESTRICT
- FK ajoutée · partie_physique_id → parties_physiques.id · ON DELETE RESTRICT
- FK ajoutée · structure_id → structures_constitutives.id · ON DELETE RESTRICT

## ouvrages_hydrauliques

```text
− troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----')
+ digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT
+ ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT
− CONSTRAINT ck_ouvrage_parent_unique CHECK (((troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL)) = 1)
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1)
```

- FK retirée · troncon_id → troncons.id · ON DELETE RESTRICT
- FK ajoutée · ah_section_id → ah_sections.id · ON DELETE RESTRICT
- FK ajoutée · digue_id → digues.id · ON DELETE RESTRICT

## ouvrages_hydrauliques__objets_lies

```text
− id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----')
− ouvrage_hydraulique_id TEXT NOT NULL REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT CHECK(length(ouvrage_hydraulique_id)=36 AND ouvrage_hydraulique_id=lower(ouvrage_hydraulique_id) AND length(replace(ouvrage_hydraulique_id,'-',''))=32 AND replace(ouvrage_hydraulique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_hydraulique_id,9,1)||substr(ouvrage_hydraulique_id,14,1)||substr(ouvrage_hydraulique_id,19,1)||substr(ouvrage_hydraulique_id,24,1)='----')
− cheminement_id TEXT REFERENCES cheminements(id) ON DELETE RESTRICT CHECK(length(cheminement_id)=36 AND cheminement_id=lower(cheminement_id) AND length(replace(cheminement_id,'-',''))=32 AND replace(cheminement_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(cheminement_id,9,1)||substr(cheminement_id,14,1)||substr(cheminement_id,19,1)||substr(cheminement_id,24,1)='----')
− autre_ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT CHECK(length(autre_ouvrage_hydraulique_id)=36 AND autre_ouvrage_hydraulique_id=lower(autre_ouvrage_hydraulique_id) AND length(replace(autre_ouvrage_hydraulique_id,'-',''))=32 AND replace(autre_ouvrage_hydraulique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(autre_ouvrage_hydraulique_id,9,1)||substr(autre_ouvrage_hydraulique_id,14,1)||substr(autre_ouvrage_hydraulique_id,19,1)||substr(autre_ouvrage_hydraulique_id,24,1)='----')
− ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT CHECK(length(ouvrage_particulier_id)=36 AND ouvrage_particulier_id=lower(ouvrage_particulier_id) AND length(replace(ouvrage_particulier_id,'-',''))=32 AND replace(ouvrage_particulier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(ouvrage_particulier_id,9,1)||substr(ouvrage_particulier_id,14,1)||substr(ouvrage_particulier_id,19,1)||substr(ouvrage_particulier_id,24,1)='----')
− equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT CHECK(length(equipement_mesure_id)=36 AND equipement_mesure_id=lower(equipement_mesure_id) AND length(replace(equipement_mesure_id,'-',''))=32 AND replace(equipement_mesure_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(equipement_mesure_id,9,1)||substr(equipement_mesure_id,14,1)||substr(equipement_mesure_id,19,1)||substr(equipement_mesure_id,24,1)='----')
− berge_id TEXT CHECK(length(berge_id)=36 AND berge_id=lower(berge_id) AND length(replace(berge_id,'-',''))=32 AND replace(berge_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(berge_id,9,1)||substr(berge_id,14,1)||substr(berge_id,19,1)||substr(berge_id,24,1)='----')
− berge_id_type TEXT GENERATED ALWAYS AS ('BERGE') STORED
− digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----')
− CONSTRAINT ck_cible_ouvrage_hydraulique_liee CHECK (((cheminement_id IS NOT NULL) + (autre_ouvrage_hydraulique_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (berge_id IS NOT NULL) + (digue_id IS NOT NULL)) = 1)
− CONSTRAINT fk_ouvrage_lie_berge FOREIGN KEY (berge_id, berge_id_type) REFERENCES troncons(id, type_troncon_id) DEFERRABLE INITIALLY DEFERRED
```

- FK retirée · autre_ouvrage_hydraulique_id → ouvrages_hydrauliques.id · ON DELETE RESTRICT
- FK retirée · berge_id → troncons.id · ON DELETE NO ACTION
- FK retirée · berge_id_type → troncons.type_troncon_id · ON DELETE NO ACTION
- FK retirée · cheminement_id → cheminements.id · ON DELETE RESTRICT
- FK retirée · digue_id → digues.id · ON DELETE RESTRICT
- FK retirée · equipement_mesure_id → equipements_mesure.id · ON DELETE RESTRICT
- FK retirée · ouvrage_hydraulique_id → ouvrages_hydrauliques.id · ON DELETE RESTRICT
- FK retirée · ouvrage_particulier_id → ouvrages_particuliers.id · ON DELETE RESTRICT

## ouvrages_particuliers

```text
− troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----')
+ digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT
+ ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT
+ ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT
+ ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT
+ site_terrestre_id TEXT REFERENCES sites_terrestres(id) ON DELETE RESTRICT
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) <= 1)
```

- FK retirée · troncon_id → troncons.id · ON DELETE RESTRICT
- FK ajoutée · ah_ouvrage_id → ah_ouvrage.id · ON DELETE RESTRICT
- FK ajoutée · ah_section_id → ah_sections.id · ON DELETE RESTRICT
- FK ajoutée · ah_stockage_id → ah_stockage.id · ON DELETE RESTRICT
- FK ajoutée · digue_id → digues.id · ON DELETE RESTRICT
- FK ajoutée · site_terrestre_id → sites_terrestres.id · ON DELETE RESTRICT

## photos

Déclarations identiques.


## positions

Déclarations identiques.


## prestataires

Déclarations identiques.


## prestations

```text
− troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----')
− mobilier_id TEXT REFERENCES mobilier(id) ON DELETE RESTRICT CHECK(length(mobilier_id)=36 AND mobilier_id=lower(mobilier_id) AND length(replace(mobilier_id,'-',''))=32 AND replace(mobilier_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(mobilier_id,9,1)||substr(mobilier_id,14,1)||substr(mobilier_id,19,1)||substr(mobilier_id,24,1)='----')
− geom BLOB
+ geom BLOB NOT NULL
− controle_rattachement TEXT GENERATED ALWAYS AS (CASE WHEN (cours_eau_id IS NOT NULL OR digue_id IS NOT NULL OR troncon_id IS NOT NULL OR ah_stockage_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_section_id IS NOT NULL OR site_terrestre_id IS NOT NULL OR mobilier_id IS NOT NULL OR cheminement_id IS NOT NULL OR vegetation_id IS NOT NULL) AND (position='Indéfini' AND rive='Indéfinie' OR cours_eau_id IS NOT NULL OR digue_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_section_id IS NOT NULL) THEN id ELSE '' END) VIRTUAL REFERENCES prestations(id) DEFERRABLE INITIALLY DEFERRED
+ controle_rattachement TEXT GENERATED ALWAYS AS (CASE WHEN (digue_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_stockage_id IS NOT NULL OR ah_section_id IS NOT NULL OR partie_physique_id IS NOT NULL OR structure_id IS NOT NULL OR ouvrage_particulier_id IS NOT NULL OR ouvrage_hydraulique_id IS NOT NULL OR equipement_mesure_id IS NOT NULL OR cheminement_id IS NOT NULL OR vegetation_id IS NOT NULL OR site_terrestre_id IS NOT NULL OR cours_eau_id IS NOT NULL) AND (position='Indéfini' AND rive='Indéfinie' OR cours_eau_id IS NOT NULL OR digue_id IS NOT NULL OR ah_ouvrage_id IS NOT NULL OR ah_section_id IS NOT NULL) THEN id ELSE '' END) VIRTUAL REFERENCES prestations(id) DEFERRABLE INITIALLY DEFERRED
− possede_geometrie INTEGER NOT NULL DEFAULT false CHECK(possede_geometrie IN (0,1))
− origine_mesures TEXT NOT NULL DEFAULT 'Aucune géométrie'
+ origine_mesures TEXT NOT NULL CHECK (origine_mesures IN ('Prestation','Patrimoine de rattachement'))
+ partie_physique_id TEXT REFERENCES parties_physiques(id) ON DELETE RESTRICT CHECK(length(partie_physique_id)=36 AND partie_physique_id=lower(partie_physique_id) AND length(replace(partie_physique_id,'-',''))=32 AND replace(partie_physique_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(partie_physique_id,9,1)||substr(partie_physique_id,14,1)||substr(partie_physique_id,19,1)||substr(partie_physique_id,24,1)='----')
+ structure_id TEXT REFERENCES structures_constitutives(id) ON DELETE RESTRICT
+ ouvrage_particulier_id TEXT REFERENCES ouvrages_particuliers(id) ON DELETE RESTRICT
+ ouvrage_hydraulique_id TEXT REFERENCES ouvrages_hydrauliques(id) ON DELETE RESTRICT
+ equipement_mesure_id TEXT REFERENCES equipements_mesure(id) ON DELETE RESTRICT
+ capture_le TEXT NOT NULL CHECK (julianday(capture_le) IS NOT NULL)
− CONSTRAINT prestations_direct_geometry CHECK ((cours_eau_id IS NULL AND digue_id IS NULL AND troncon_id IS NULL AND site_terrestre_id IS NULL AND ah_section_id IS NULL) OR geom IS NOT NULL)
− CONSTRAINT prestations_direct_modes CHECK (((cours_eau_id IS NOT NULL) + (digue_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (mobilier_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL))<=1)
− CONSTRAINT prestations_geom_contract CHECK(geom IS NULL OR (NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND ST_SRID(geom)=2154 AND CoordDimension(geom)='XY' AND GeometryType(geom) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON')))
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (partie_physique_id IS NOT NULL) + (structure_id IS NOT NULL) + (ouvrage_particulier_id IS NOT NULL) + (ouvrage_hydraulique_id IS NOT NULL) + (equipement_mesure_id IS NOT NULL) + (cheminement_id IS NOT NULL) + (vegetation_id IS NOT NULL) + (site_terrestre_id IS NOT NULL) + (cours_eau_id IS NOT NULL)) <= 1)
+ CONSTRAINT prestations_geom_contract CHECK((NOT ST_IsEmpty(geom) AND ST_IsValid(geom) AND ST_SRID(geom)=2154 AND CoordDimension(geom)='XY' AND GeometryType(geom) IN ('POINT','LINESTRING','POLYGON','MULTIPOINT','MULTILINESTRING','MULTIPOLYGON')))
```

- FK retirée · mobilier_id → mobilier.id · ON DELETE RESTRICT
- FK retirée · troncon_id → troncons.id · ON DELETE RESTRICT
- FK ajoutée · equipement_mesure_id → equipements_mesure.id · ON DELETE RESTRICT
- FK ajoutée · ouvrage_hydraulique_id → ouvrages_hydrauliques.id · ON DELETE RESTRICT
- FK ajoutée · ouvrage_particulier_id → ouvrages_particuliers.id · ON DELETE RESTRICT
- FK ajoutée · partie_physique_id → parties_physiques.id · ON DELETE RESTRICT
- FK ajoutée · structure_id → structures_constitutives.id · ON DELETE RESTRICT

## prestations_categorie

Déclarations identiques.


## rives

Déclarations identiques.


## sites_terrestres

Déclarations identiques.


## sources_information

Déclarations identiques.


## statuts_prestations

Déclarations identiques.


## suites_apporter

Déclarations identiques.


## systemes

Déclarations identiques.


## techniciens

Déclarations identiques.


## troncons → parties_physiques

```text
− type_troncon_id TEXT NOT NULL REFERENCES types_troncon(id) ON DELETE RESTRICT
− digue_id TEXT NOT NULL REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----')
+ digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----')
− fonction_id TEXT REFERENCES fonctions_structure(id) ON DELETE RESTRICT
− fonction_haut_id TEXT REFERENCES fonctions_structure(id) ON DELETE RESTRICT
− fonction_bas_id TEXT REFERENCES fonctions_structure(id) ON DELETE RESTRICT
− nature_id TEXT REFERENCES natures_structure(id) ON DELETE RESTRICT
− nature_haut_id TEXT REFERENCES natures_structure(id) ON DELETE RESTRICT
− nature_bas_id TEXT REFERENCES natures_structure(id) ON DELETE RESTRICT
− materiau_id TEXT REFERENCES materiaux_structure(id) ON DELETE RESTRICT
− materiau_haut_id TEXT REFERENCES materiaux_structure(id) ON DELETE RESTRICT
− materiau_bas_id TEXT REFERENCES materiaux_structure(id) ON DELETE RESTRICT
− num_couche INTEGER CHECK(num_couche BETWEEN -2147483648 AND 2147483647)
+ type_partie_id TEXT NOT NULL REFERENCES types_partie_physique(id) ON DELETE RESTRICT
+ ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT
+ ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT
− CONSTRAINT ck_troncons_crete_fields CHECK (type_troncon_id <> 'CRETE' OR ((cote_id IS NOT NULL) + (position_id IS NOT NULL) + (fonction_haut_id IS NOT NULL) + (fonction_bas_id IS NOT NULL) + (nature_haut_id IS NOT NULL) + (nature_bas_id IS NOT NULL) + (materiau_haut_id IS NOT NULL) + (materiau_bas_id IS NOT NULL)) = 0)
− CONSTRAINT ck_troncons_geometry_b4 CHECK ( NOT valid OR type_troncon_id NOT IN ('RISBERME','FRANC_BORD') OR (geometry IS NOT NULL AND GeometryType(geometry) IN ('LINESTRING','POLYGON') AND ST_IsValid(geometry) AND NOT ST_IsEmpty(geometry)))
− CONSTRAINT ck_troncons_type CHECK (type_troncon_id IN ('BERGE','TALUS','TALUS_RISBERME','RISBERME','CRETE','FRANC_BORD','INDETERMINE'))
− CONSTRAINT uq_troncons_type UNIQUE (id, type_troncon_id)
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1)
+ CHECK (type_partie_id <> 'CRETE' OR (cote_id IS NULL AND position_id IS NULL))
+ CONSTRAINT ck_troncons_geometry_b4 CHECK ( NOT valid OR type_partie_id NOT IN ('RISBERME','FRANC_BORD') OR (geometry IS NOT NULL AND GeometryType(geometry) IN ('LINESTRING','POLYGON') AND ST_IsValid(geometry) AND NOT ST_IsEmpty(geometry)))
```

- FK retirée · fonction_bas_id → fonctions_structure.id · ON DELETE RESTRICT
- FK retirée · fonction_haut_id → fonctions_structure.id · ON DELETE RESTRICT
- FK retirée · fonction_id → fonctions_structure.id · ON DELETE RESTRICT
- FK retirée · materiau_bas_id → materiaux_structure.id · ON DELETE RESTRICT
- FK retirée · materiau_haut_id → materiaux_structure.id · ON DELETE RESTRICT
- FK retirée · materiau_id → materiaux_structure.id · ON DELETE RESTRICT
- FK retirée · nature_bas_id → natures_structure.id · ON DELETE RESTRICT
- FK retirée · nature_haut_id → natures_structure.id · ON DELETE RESTRICT
- FK retirée · nature_id → natures_structure.id · ON DELETE RESTRICT
- FK retirée · type_troncon_id → types_troncon.id · ON DELETE RESTRICT
- FK ajoutée · ah_ouvrage_id → ah_ouvrage.id · ON DELETE RESTRICT
- FK ajoutée · ah_section_id → ah_sections.id · ON DELETE RESTRICT
- FK ajoutée · type_partie_id → types_partie_physique.id · ON DELETE RESTRICT

## types_cheminement

Déclarations identiques.


## types_desordre

Déclarations identiques.


## types_equipement_mesure

Déclarations identiques.


## types_mobilier

```text
− id TEXT PRIMARY KEY
− code TEXT NOT NULL UNIQUE
− abrege TEXT NOT NULL UNIQUE
− libelle TEXT NOT NULL
```


## types_ouvrage_hydraulique

Déclarations identiques.


## types_ouvrage_particulier

Déclarations identiques.


## types_prestations

Déclarations identiques.


## types_troncon → types_partie_physique

Déclarations identiques.


## typologies_troncon

Déclarations identiques.


## urgences

Déclarations identiques.


## vegetation

```text
− troncon_id TEXT REFERENCES troncons(id) ON DELETE RESTRICT CHECK(length(troncon_id)=36 AND troncon_id=lower(troncon_id) AND length(replace(troncon_id,'-',''))=32 AND replace(troncon_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(troncon_id,9,1)||substr(troncon_id,14,1)||substr(troncon_id,19,1)||substr(troncon_id,24,1)='----')
+ digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT
− CONSTRAINT vegetation_parent_unique CHECK (((site_terrestre_id IS NOT NULL) + (troncon_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1)
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL) + (site_terrestre_id IS NOT NULL)) = 1)
```

- FK retirée · troncon_id → troncons.id · ON DELETE RESTRICT
- FK ajoutée · digue_id → digues.id · ON DELETE RESTRICT

## structures_constitutives

```text
+ id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----')
+ designation TEXT
+ commentaire TEXT
+ date_debut TEXT CHECK(date_debut IS NULL OR (length(date_debut)=10 AND date(date_debut,'+0 days') IS date_debut))
+ date_fin TEXT CHECK(date_fin IS NULL OR (length(date_fin)=10 AND date(date_fin,'+0 days') IS date_fin))
+ fonction_id TEXT REFERENCES fonctions_structure(id) ON DELETE RESTRICT
+ materiau_id TEXT REFERENCES materiaux_structure(id) ON DELETE RESTRICT
+ position_id TEXT REFERENCES positions(id) ON DELETE RESTRICT
+ cote_id TEXT REFERENCES cotes(id) ON DELETE RESTRICT
+ source_id TEXT REFERENCES sources_information(id) ON DELETE RESTRICT
+ valid INTEGER NOT NULL DEFAULT false CHECK(valid IN (0,1))
+ version INTEGER NOT NULL DEFAULT 1 CONSTRAINT ck_version_bornee CHECK (version BETWEEN 1 AND 9007199254740991)
+ cree_le TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%f000+00:00','now')) CHECK(cree_le IS NULL OR (julianday(cree_le) IS NOT NULL AND (substr(cree_le,-1)='Z' OR substr(cree_le,-6,1) IN ('+','-'))))
+ modifie_par TEXT
+ date_modification TEXT CHECK(date_modification IS NULL OR (julianday(date_modification) IS NOT NULL AND (substr(date_modification,-1)='Z' OR substr(date_modification,-6,1) IN ('+','-'))))
+ type_structure_id TEXT NOT NULL REFERENCES types_structure(id) ON DELETE RESTRICT
+ geometry BLOB CHECK (geometry IS NULL OR (ST_IsValid(geometry)=1 AND ST_IsEmpty(geometry)=0))
+ digue_id TEXT REFERENCES digues(id) ON DELETE RESTRICT
+ ah_ouvrage_id TEXT REFERENCES ah_ouvrage(id) ON DELETE RESTRICT
+ ah_stockage_id TEXT REFERENCES ah_stockage(id) ON DELETE RESTRICT
+ ah_section_id TEXT REFERENCES ah_sections(id) ON DELETE RESTRICT
+ CHECK (((digue_id IS NOT NULL) + (ah_ouvrage_id IS NOT NULL) + (ah_stockage_id IS NOT NULL) + (ah_section_id IS NOT NULL)) = 1)
+ CHECK (date_fin >= date_debut)
```

- FK ajoutée · ah_ouvrage_id → ah_ouvrage.id · ON DELETE RESTRICT
- FK ajoutée · ah_section_id → ah_sections.id · ON DELETE RESTRICT
- FK ajoutée · ah_stockage_id → ah_stockage.id · ON DELETE RESTRICT
- FK ajoutée · cote_id → cotes.id · ON DELETE RESTRICT
- FK ajoutée · digue_id → digues.id · ON DELETE RESTRICT
- FK ajoutée · fonction_id → fonctions_structure.id · ON DELETE RESTRICT
- FK ajoutée · materiau_id → materiaux_structure.id · ON DELETE RESTRICT
- FK ajoutée · position_id → positions.id · ON DELETE RESTRICT
- FK ajoutée · source_id → sources_information.id · ON DELETE RESTRICT
- FK ajoutée · type_structure_id → types_structure.id · ON DELETE RESTRICT

## troncons_virtuels

```text
+ id TEXT PRIMARY KEY DEFAULT (lower(CreateUUID())) CHECK(length(id)=36 AND id=lower(id) AND length(replace(id,'-',''))=32 AND replace(id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(id,9,1)||substr(id,14,1)||substr(id,19,1)||substr(id,24,1)='----')
+ digue_id TEXT NOT NULL REFERENCES digues(id) ON DELETE RESTRICT CHECK(length(digue_id)=36 AND digue_id=lower(digue_id) AND length(replace(digue_id,'-',''))=32 AND replace(digue_id,'-','') NOT GLOB '*[^0-9a-f]*' AND substr(digue_id,9,1)||substr(digue_id,14,1)||substr(digue_id,19,1)||substr(digue_id,24,1)='----')
+ debut_m REAL NOT NULL
+ fin_m REAL NOT NULL
+ CHECK (0 <= debut_m AND debut_m < fin_m)
+ UNIQUE (digue_id,debut_m)
```

- FK ajoutée · digue_id → digues.id · ON DELETE RESTRICT
