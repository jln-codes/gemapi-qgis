# Montagny au commit d66cabe

Le QGZ, la base et les cinq JPEG sont identiques octet pour octet dans dist, la référence compressée du ZIP installé et le ZIP autonome INIT-06. SHA-256 de la base : d3a2316231c0ca2c6347433dbc677c092eae39e482fd0af9b1571536eb94df7e.

Lecture SQLite en mode immutable et lecture seule. Intégrité : ok. Violations FK : 0. application_id : 1195724097. user_version : 800.

| Table | Lignes | Rattachements non nuls mesurés |
|---|---|---|
| communes | 64 |  |
| cours_eau | 105 |  |
| digues | 5 |  |
| digues_reperes | 5 | digue_id × 5 |
| ah | 5 |  |
| ah_stockage | 5 |  |
| ah_ouvrage | 6 |  |
| ah_sections | 5 | cours_eau_id × 5 |
| sites_terrestres | 5 |  |
| troncons | 10 | digue_id × 10 |
| mobilier | 6 | troncon_id × 1, ah_stockage_id × 1, ah_ouvrage_id × 1, ah_section_id × 1, site_terrestre_id × 2 |
| ouvrages_particuliers | 1 | troncon_id × 1 |
| equipements_mesure | 2 | troncon_id × 2 |
| ouvrages_hydrauliques | 1 | troncon_id × 1 |
| cheminements | 8 | troncon_id × 2, ah_stockage_id × 1, ah_ouvrage_id × 1, ah_section_id × 1, site_terrestre_id × 3 |
| vegetation | 6 | troncon_id × 1, ah_stockage_id × 1, ah_ouvrage_id × 1, ah_section_id × 1, site_terrestre_id × 2 |
| ouvrages_hydrauliques__objets_lies | 0 |  |
| desordres | 100 | digue_id × 16, troncon_id × 18, ah_stockage_id × 17, ah_ouvrage_id × 16, ah_section_id × 17, site_terrestre_id × 16 |
| observations | 161 | troncon_id × 1, ah_stockage_id × 1, ah_ouvrage_id × 1, ah_section_id × 1, site_terrestre_id × 1, mobilier_id × 1, cheminement_id × 1, vegetation_id × 1, desordre_id × 150, ouvrage_hydraulique_id × 1, equipement_mesure_id × 1, ouvrage_particulier_id × 1 |
| prestations | 100 | cours_eau_id × 38, digue_id × 3, troncon_id × 6, ah_stockage_id × 16, ah_ouvrage_id × 9, ah_section_id × 3, site_terrestre_id × 9, mobilier_id × 1, cheminement_id × 3, vegetation_id × 12 |
| photos | 5 |  |

## Occurrences physiques et attribution

| UUID tronçon | Désignation | Type source | Support digue | Forme | Axe |
|---|---|---|---|---|---|
| 198e6b0f-b642-5b4b-810f-5cd4ab39d361 | Berge du Merdanson occidental | BERGE | e61af9d5-db63-5c5c-8f43-8f712d63b2a1 | LINESTRING | LINESTRING |
| 98e10c99-84ac-51e1-b8a5-982cd19da890 | Crete du Yzeron | CRETE | e14d6f81-86ce-5038-8b3c-3cd7b5375933 | LINESTRING | LINESTRING |
| 45129c32-463a-535a-b08b-49c9c28af6a0 | Talus du Yzeron | TALUS | e14d6f81-86ce-5038-8b3c-3cd7b5375933 | POLYGON | LINESTRING |
| f41c613e-9039-5ab7-85a9-6e3d6d5042d9 | Tron-01 | BERGE | 0b603afc-4782-5b91-a191-1e679fcce037 | LINESTRING | LINESTRING |
| 1024598f-8f4c-5e57-8a28-22c942f6cc5a | Tron-02 | CRETE | 0b603afc-4782-5b91-a191-1e679fcce037 | LINESTRING | LINESTRING |
| fed94aec-fcb8-5963-a467-d8022bbd6b13 | Tron-03 | FRANC_BORD | 0b603afc-4782-5b91-a191-1e679fcce037 | POLYGON | LINESTRING |
| d8029de6-0926-5c84-a3f0-5d7764db7b83 | Tron-04 | INDETERMINE | bf9fb1cd-2beb-5361-bd1f-c8d098ddc9a9 | LINESTRING | LINESTRING |
| 283b5b3c-6d7d-5881-8765-5f56e681cf8b | Tron-05 | RISBERME | bf9fb1cd-2beb-5361-bd1f-c8d098ddc9a9 | POLYGON | LINESTRING |
| 24abd174-e7ba-567b-bdb1-ead66f10827e | Tron-06 | TALUS | bf9fb1cd-2beb-5361-bd1f-c8d098ddc9a9 | POLYGON | LINESTRING |
| e61e3cf4-07e9-5137-8473-a74ae9f8f442 | Tron-07 | TALUS_RISBERME | ba6083cb-d831-5c29-9bdb-3db5c97b4433 | POLYGON | LINESTRING |

Champs constructifs renseignés sur les dix tronçons : nature_id = 0, materiau_id = 0, fonction_id = 0, nature_haut_id = 0, nature_bas_id = 0, materiau_haut_id = 0, materiau_bas_id = 0, fonction_haut_id = 0, fonction_bas_id = 0, num_couche = 0.

| Famille | UUID enfant | Objet | Ancienne partie | Type partie | Digue déduite par FK |
|---|---|---|---|---|---|
| mobilier | 54d3c974-2e17-5218-b865-b5f311eabf18 | Panneaux du point d’observation | Tron-05 | RISBERME | bf9fb1cd-2beb-5361-bd1f-c8d098ddc9a9 |
| ouvrages_particuliers | 6fde92b1-c157-5c08-874f-ee65acaa302b | Escalier de visite | Tron-02 | CRETE | 0b603afc-4782-5b91-a191-1e679fcce037 |
| ouvrages_hydrauliques | fa31f0ec-1a72-58e0-a7cb-ecc4851f7f1d | Vanne de régulation | Tron-03 | FRANC_BORD | 0b603afc-4782-5b91-a191-1e679fcce037 |
| equipements_mesure | 26928aa2-367c-5cc3-bbf3-d25711b7b0b4 | Échelle du Merdanson occidental | Berge du Merdanson occidental | BERGE | e61af9d5-db63-5c5c-8f43-8f712d63b2a1 |
| equipements_mesure | e43d23b2-5cc1-500c-a324-364729938bd2 | Échelle de suivi | Tron-01 | BERGE | 0b603afc-4782-5b91-a191-1e679fcce037 |
| cheminements | dfaae562-ea0a-5ca8-95d7-054bf5e8c292 | Emprise de voie d’entretien | Tron-07 | TALUS_RISBERME | ba6083cb-d831-5c29-9bdb-3db5c97b4433 |
| cheminements | fd79609d-1be2-526f-bf9d-2659acdc38dd | Accès de visite en crête | Crete du Yzeron | CRETE | e14d6f81-86ce-5038-8b3c-3cd7b5375933 |
| vegetation | 21b20688-2f42-5c93-be99-b9dd66c92f77 | Boisement | Tron-06 | TALUS | bf9fb1cd-2beb-5361-bd1f-c8d098ddc9a9 |

## Prestations avec reprise de la forme du parent

Chaque ligne compare la métrique déjà enregistrée à celle de la géométrie physique du parent désigné par sa FK. Point(s) = nombre de points, ligne = mètres, surface = m². L’instant de cette comparaison ne permet pas de dater la forme d’origine.

| Prestation | Famille | Parent | Forme | Valide | Valeur en 800 | Mesurée | Écart absolu |
|---|---|---|---|---|---|---|---|
| 3d0aa2cb-9b82-50b1-9214-73534984ce6d | mobilier | 04bfcb97-f9d8-5b3a-afd4-ffc9a5eccbbf | MULTIPOINT | 1 | 3 | 3 | 0 |
| 454f4772-bd6b-51f0-81b9-2cd5a01351f2 | cheminements | 433f073b-5ab1-5800-bbf1-0e4529b2116e | MULTIPOLYGON | 1 | 640.0 | 640.0 | 0.0 |
| 60a6c622-d646-5791-8f88-49e4e2b1c54b | vegetation | 0ffdbbf2-1dd5-567d-884b-65a24bd27d7d | MULTIPOLYGON | 1 | 1919.93511 | 1919.93511 | 0.0 |
| 7f0dd352-476a-5b0b-9518-099296df3d4b | vegetation | 1c9d8376-72fa-595c-b103-b23378397d26 | MULTILINESTRING | 1 | 86.47285 | 86.47285 | 0.0 |
| 810f2f86-df40-5389-8a81-572c52bae0f5 | vegetation | 21b20688-2f42-5c93-be99-b9dd66c92f77 | MULTIPOLYGON | 1 | 26.70344 | 26.70344 | 0.0 |
| 8b36ab40-2f75-5a11-a4af-83dcced846be | vegetation | 01d3583e-9708-5404-8512-092779b87fde | MULTIPOLYGON | 1 | 1920.0 | 1920.0 | 0.0 |
| 8e904660-31d5-5160-a894-9bdb08da2278 | vegetation | 07115a09-9b63-5cf0-a6a3-169c19669cbf | MULTIPOLYGON | 1 | 1920.0 | 1920.0 | 0.0 |
| 95851a76-ea21-5a25-9c76-8be0aad4004a | vegetation | 0ffdbbf2-1dd5-567d-884b-65a24bd27d7d | MULTIPOLYGON | 1 | 1919.93511 | 1919.93511 | 0.0 |
| 97668893-eee1-5eb1-b788-a11617eb7552 | vegetation | 07115a09-9b63-5cf0-a6a3-169c19669cbf | MULTIPOLYGON | 1 | 1920.0 | 1920.0 | 0.0 |
| a98738cf-9e4e-5639-8bd2-a4da37f7bb39 | vegetation | 21b20688-2f42-5c93-be99-b9dd66c92f77 | MULTIPOLYGON | 1 | 26.70344 | 26.70344 | 0.0 |
| b8c1cd4f-6b09-5a0f-aaf4-6012400a4c5c | vegetation | 07115a09-9b63-5cf0-a6a3-169c19669cbf | MULTIPOLYGON | 1 | 1920.0 | 1920.0 | 0.0 |
| bd96d3be-e9d7-5637-91a3-a681243805d7 | vegetation | 07115a09-9b63-5cf0-a6a3-169c19669cbf | MULTIPOLYGON | 1 | 1920.0 | 1920.0 | 0.0 |

Les 88 dessins propres couvrent les six types simples et multiples. Répartition ci-dessous.

| Forme | Nombre |
|---|---|
| LINESTRING | 24 |
| MULTILINESTRING | 8 |
| MULTIPOINT | 10 |
| MULTIPOLYGON | 10 |
| POINT | 23 |
| POLYGON | 13 |

## Sections AH

| Section | Stockage du même AH | Intersection linéaire fusionnée | Distance de Hausdorff (m) | Longueur du cliché (m) | Longueur en bassin (m) |
|---|---|---|---|---|---|
| 9f4b02cf-58f1-5940-bdf7-01d9d54d39a3 | 3dd9be54-dc18-5b38-a705-04e89f65bbcd | LINESTRING | 0.0 | 321.4731 | 321.4731 |
| b0e238a8-89ae-541e-aa22-6d1449c6ae15 | 21a868f8-c213-56dd-91ce-a7edbc7b6dad | LINESTRING | 1.1641532182693481e-10 | 454.1879 | 454.1879 |
| be15a86e-82e1-5483-acfc-52e0c0b8fb87 | d6bf8bf6-76fa-5129-b1a3-7481a9e24e35 | LINESTRING | 1.1641532182693481e-10 | 178.4395 | 178.4395 |
| bf9304f0-cc53-56e9-bad8-1dc06fc71db5 | 19880be4-f81e-58a8-be6a-4b09b031fd31 | LINESTRING | 0.0 | 2315.7331 | 2315.7331 |
| e61cca58-359c-5f85-9685-5221287cbfa8 | 9eb9f189-eb55-5329-a3ac-81db1476d746 | LINESTRING | 1.1641532182693481e-10 | 497.7302 | 497.7302 |

## Médias et observations

| Fichier | Références des prestations | SHA-256 du JPEG |
|---|---|---|
| photos/photo_16x9.jpg | 5 | eed126c8a7052c8a0360732753bd1898d819435fe03101406aae07a39724245e |
| photos/photo_1x1.jpg | 10 | 5aa47d7a987a573150091288ae4888cee8bfdbdda6c51151b0332aa6d80912bf |
| photos/photo_3x4.jpg | 15 | 6eac21f17c62b9e42a0a172ce25c3ac1b7ed1e9dbd43dc24bc7de7c0235a50ae |
| photos/photo_4x3.jpg | 50 | 999b2b893621219db51c5192fd43a13404d28a13cd5282a7c67b6bd17826032a |
| photos/photo_9x16.jpg | 5 | 1e6269eee44a96b5bf7dbc5ee2fb2585c0863bdefa883d0634ad0c5f3e421938 |

85 emplacements résolus et 20 manques volontaires sur 20 prestations distinctes. Autre référence obsolète : zéro.

| Photos par observation | Nombre d’observations |
|---|---|
| 0 | 158 |
| 1 | 1 |
| 2 | 2 |

L’escalier porte la visite 1ba9cf34-ce7c-5934-b48e-d6c03f537a40. Cette visite a zéro photo en INIT-06.
