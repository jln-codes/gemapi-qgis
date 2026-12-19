-- Scénario fictif 913 : trois prestations existantes deviennent des inventaires.
-- Aucun changement des identités, parents principaux et photographies.
-- Un équipement fictif supplémentaire au début du cheminement de l’Yzeron.
INSERT INTO equipements_mesure(id,type_id,designation,digue_id,geom_points,cree_le,date_debut)
SELECT 'ed151f04-e4dd-53ac-b208-a4359437710c','ECH','Repère fictif de cartographie 913',digue_id,
       CastToMultiPoint(ST_StartPoint(geometry)),'2026-01-01T00:00:00.000000+00:00','2024-01-01'
FROM cheminements WHERE id='fd79609d-1be2-526f-bf9d-2659acdc38dd';

UPDATE prestations SET description='Inventaire fictif et localisation des composants patrimoniaux associés.',designation='Cartographie de terrain — digue de l’Yzeron',type_prestation_id=(SELECT id FROM types_prestations WHERE code='CARTOGRAPHIE_TERRAIN') WHERE id='a93e4edf-3011-5879-9fa4-0da1189e2c62';
INSERT INTO prestations_objets(id,prestation_id,equipement_mesure_id,cree_le,contribue_emprise) VALUES('968f3840-704c-51b5-bce7-3705cd7261e1','a93e4edf-3011-5879-9fa4-0da1189e2c62','ed151f04-e4dd-53ac-b208-a4359437710c','2026-01-01T00:00:00.000000+00:00',1);
INSERT INTO prestations_objets(id,prestation_id,cheminement_id,cree_le,contribue_emprise) VALUES('3ca969df-569e-513f-9e03-c9f33905d91d','a93e4edf-3011-5879-9fa4-0da1189e2c62','fd79609d-1be2-526f-bf9d-2659acdc38dd','2026-01-01T00:00:00.000000+00:00',1);
INSERT INTO prestations_objets(id,prestation_id,partie_physique_id,cree_le,contribue_emprise) VALUES('05a287eb-f236-5718-ab6a-1b56432eca31','a93e4edf-3011-5879-9fa4-0da1189e2c62','98e10c99-84ac-51e1-b8a5-982cd19da890','2026-01-01T00:00:00.000000+00:00',1);
INSERT INTO prestations_objets(id,prestation_id,partie_physique_id,cree_le,contribue_emprise) VALUES('534b10c1-2a50-53a1-b9c9-3f56224ac0e0','a93e4edf-3011-5879-9fa4-0da1189e2c62','45129c32-463a-535a-b08b-49c9c28af6a0','2026-01-01T00:00:00.000000+00:00',1);

UPDATE prestations SET description='Inventaire fictif et localisation des composants patrimoniaux associés.',designation='Cartographie de terrain — digue du Merdanson',type_prestation_id=(SELECT id FROM types_prestations WHERE code='CARTOGRAPHIE_TERRAIN') WHERE id='efeb96cf-c670-5c43-b170-092501bc04c5';
INSERT INTO prestations_objets(id,prestation_id,equipement_mesure_id,cree_le,contribue_emprise) VALUES('9c97c8f7-178c-5ec4-92d7-c8cbb4c8f95d','efeb96cf-c670-5c43-b170-092501bc04c5','26928aa2-367c-5cc3-bbf3-d25711b7b0b4','2026-01-01T00:00:00.000000+00:00',1);
INSERT INTO prestations_objets(id,prestation_id,partie_physique_id,cree_le,contribue_emprise) VALUES('ea10b0c2-a9a8-5062-bd77-1bafed374850','efeb96cf-c670-5c43-b170-092501bc04c5','198e6b0f-b642-5b4b-810f-5cd4ab39d361','2026-01-01T00:00:00.000000+00:00',1);

UPDATE prestations SET description='Inventaire fictif et localisation des composants patrimoniaux associés.',designation='Cartographie de terrain — secteur amont',type_prestation_id=(SELECT id FROM types_prestations WHERE code='CARTOGRAPHIE_TERRAIN') WHERE id='e93b0ec3-7021-5f4f-adc6-1853bf64bf0a';
INSERT INTO prestations_objets(id,prestation_id,cheminement_id,cree_le,contribue_emprise) VALUES('ab7525c7-6d7c-5a8c-8f78-3ab1e029205e','e93b0ec3-7021-5f4f-adc6-1853bf64bf0a','dfaae562-ea0a-5ca8-95d7-054bf5e8c292','2026-01-01T00:00:00.000000+00:00',1);
INSERT INTO prestations_objets(id,prestation_id,partie_physique_id,cree_le,contribue_emprise) VALUES('d6b0d1f5-fa38-5eee-bd03-9e4077c12833','e93b0ec3-7021-5f4f-adc6-1853bf64bf0a','e61e3cf4-07e9-5137-8473-a74ae9f8f442','2026-01-01T00:00:00.000000+00:00',1);

UPDATE prestations SET (geom,origine_mesures)=(
    SELECT geom,origine_mesures FROM v_emprises_associations WHERE prestation_id=prestations.id
),capture_le='2026-01-01T00:00:00.000000+00:00'
WHERE id IN (SELECT prestation_id FROM prestations_objets WHERE desordre_id IS NULL);
UPDATE prestations SET (nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis)=(
    SELECT nombre_points,longueur_m,surface_m2,type_geometrie,type_geometrie_postgis
    FROM _mesures WHERE id=prestations.id
) WHERE id IN (SELECT prestation_id FROM prestations_objets WHERE desordre_id IS NULL);
