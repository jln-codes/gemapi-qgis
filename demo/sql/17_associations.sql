-- Relations fictives pour la recette de Montagny.
INSERT INTO prestations_objets (id, desordre_id, prestation_id, cree_le, contribue_emprise) VALUES
('69041134-f02d-53d0-9080-35d1d8aa6163', '05e6987c-88b6-502f-abcd-149493b56a48', 'a12b93e3-383e-5b6c-9352-bea631c4523b', '2026-01-01T00:00:00.000000+00:00', 1),
('7aa63e6d-de69-59a6-ad7d-cf17de377b44', '08a18d8d-255b-5671-8b00-bb2de90f0cfe', 'a12b93e3-383e-5b6c-9352-bea631c4523b', '2026-01-01T00:00:00.000000+00:00', 1),
('bcefeda0-7ee6-5b67-be56-5a7cc4508c60', '05e6987c-88b6-502f-abcd-149493b56a48', 'dcec24f4-d50e-5ada-9300-aff772a9fc45', '2026-01-01T00:00:00.000000+00:00', 1);

-- Les deux prestations liées reprennent leurs désordres dans la démonstration.
UPDATE prestations
SET (geom, origine_mesures) = (
    SELECT e.geom, e.origine_mesures FROM v_emprises_associations e WHERE e.prestation_id=prestations.id
), capture_le='2026-01-01T00:00:00.000000+00:00'
WHERE id IN (SELECT prestation_id FROM prestations_objets WHERE desordre_id IS NOT NULL);

UPDATE prestations
SET (nombre_points, longueur_m, surface_m2, type_geometrie, type_geometrie_postgis) = (
    SELECT nombre_points, longueur_m, surface_m2, type_geometrie, type_geometrie_postgis
    FROM _mesures WHERE _mesures.id=prestations.id
)
WHERE id IN (SELECT prestation_id FROM prestations_objets WHERE desordre_id IS NOT NULL);
