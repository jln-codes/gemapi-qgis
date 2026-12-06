# Référentiels actifs et correspondances

Les clés cibles conservent les identifiants du catalogue de destination lorsqu’ils existent. Les clés nouvelles sont indiquées explicitement. Les identifiants d’objet ne dépendent pas de ces choix de clés. Les six listes révisées précèdent les quinze catalogues reconduits.

## types_partie_physique (7)

| id | code | libelle | designation |
|---|---|---|---|
| BERGE | BERGE | Berge | NULL |
| TALUS | TALUS | Talus | NULL |
| RISBERME | RISBERME | Risberme | NULL |
| CRETE | CRETE | Crête | NULL |
| FRANC_BORD | FRANC_BORD | Franc-bord | NULL |
| LIT | LIT | Lit | NULL |
| INDETERMINE | INDETERMINE | Indéterminé | NULL |

## types_structure (12)

| id | code | libelle | designation |
|---|---|---|---|
| RefNature:2 | RVT | Revêtement | 2 |
| RefNature:3 | PAL | Palplanches | 3 |
| RefNature:4 | PIX | Pieux | 4 |
| RefNature:6 | MUR | Mur de soutènement | 6 |
| RefNature:8 | GAB | Gabions | 8 |
| RefNature:9 | ENR | Enrochement | 9 |
| RefNature:10 | OUP | Ouvrage parafouille | 10 |
| RefNature:16 | PER | Perré | 16 |
| RefNature:18 | PAR | Paroi étanche | 18 |
| RefNature:12 | FOM | Fondation meuble | 12 |
| RefNature:13 | FOR | Fondation rocheuse | 13 |
| RefNature:99 | IND | Indéfini | 99 |

## types_ouvrage_hydraulique (23)

| id | code | abrege | libelle |
|---|---|---|---|
| VAN | vanne | VAN | Vanne |
| CLA | clapet | CLA | Clapet |
| POS | poste_refoulement | POS | Poste de refoulement |
| STP | station_pompage | STP | Station de pompage |
| SIH | siphon | SIH | Siphon |
| EXR | exutoire | EXR | Exutoire |
| DEV | deversoir | DEV | Déversoir |
| VBT | ouverture_batardable | VBT | Ouverture batardable |
| PAF | porte_a_flot | PAF | Porte à flot |
| BBN | barbacane | BBN | Barbacane |
| TTB | tete_buse | TTB | Tête de buse |
| TVI | tour_vidange | TVI | Tour de vidange |
| FOD | fosse_decantation | FOD | Fosse de décantation |
| PAS | passe_poissons | PAS | Passe à poissons |
| SLT | seuil_lit | SLT | Seuil de lit |
| PDL | plage_depot_lit | PDL | Plage de dépôt |
| PRISE_D_EAU | prise_d_eau | PDE | Prise d'eau |
| FOS | fosse_contre_fosse | FOS | Fossé ou contre-fossé |
| ZDP | zone_dissipation | ZDP | Zone de dissipation |
| SEU | seuil_deversoir | SEU | Seuil de déversoir |
| DIF | dispositif_fusible | DIF | Dispositif fusible |
| RVH | ouvrage_revanche | RVH | Ouvrage de revanche |
| IND | indefini | IND | Indéfini |

## types_cheminement (10)

| id | code | abrege | libelle |
|---|---|---|---|
| PNT | pont | PNT | Pont / passerelle |
| RAM | rampe | RAM | Rampe |
| TUN | tunnel | TUN | Tunnel |
| PAS | passage_gue | PAS | Passage à gué |
| ESC | escalier_acces | ESC | Escaliers |
| CAL | cale | CAL | Cale |
| VAC | voie_acces | VAC | Voie d'accès |
| CAC | chemin_acces_technique | CAC | Chemin d'accès technique |
| CHE | voie_sur_digue | CHE | Voie sur digue |
| IND | indefini | IND | Indéfini |

## types_ouvrage_particulier (13)

| id | code | libelle | designation |
|---|---|---|---|
| RefOuvrageParticulier:20 | MRE | Mobilier récréatif | 20 |
| RefOuvrageParticulier:8 | PAN | Panneau | 8 |
| RefOuvrageParticulier:6 | CLO | Clôture | 6 |
| RefOuvrageParticulier:2 | BAT | Bâtiment ou construction | 2 |
| RefOuvrageParticulier:14 | SOB | Socle en béton | 14 |
| RefOuvrageParticulier:7 | PON | Ponton | 7 |
| BAR | BAR | Barrière / chaîne | NULL |
| POR | POR | Portail | NULL |
| BOR | BOR | Borne de voirie | NULL |
| RefOuvrageParticulier:12 | BOK | Borne PK | 12 |
| RefOuvrageParticulier:15 | BRE | Borne réseau d'eau | 15 |
| OBS | OBS | Ouvrage d'obstruction du passage | NULL |
| RefOuvrageParticulier:99 | IND | Indéfini | 99 |

## materiaux_structure (25)

| id | code | libelle | designation |
|---|---|---|---|
| RefMateriau:1 | TEV | Terre végétale | 1 |
| RefMateriau:10 | REM | Remblai | 10 |
| RefMateriau:15 | TVB | Tout-venant | 15 |
| RefMateriau:16 | CON | Concassé | 16 |
| RefMateriau:17 | DEC | Déchets de carrière | 17 |
| RefMateriau:22 | SAB | Sable | 22 |
| RefMateriau:23 | LIM | Limon | 23 |
| RefMateriau:29 | GAL | Galets | 29 |
| RefMateriau:34 | SCH | Schiste | 34 |
| RefMateriau:39 | ARG | Argile | 39 |
| RefMateriau:3 | PMA | Pierres maçonnées | 3 |
| RefMateriau:4 | PSE | Pierres sèches | 4 |
| ROC | ROC | Roche | NULL |
| RefMateriau:13 | ROB | Roche bétonnée | 13 |
| RefMateriau:21 | PAV | Pavés | 21 |
| RefMateriau:5 | BET | Béton | 5 |
| RefMateriau:6 | BOI | Bois | 6 |
| RefMateriau:8 | ACI | Acier | 8 |
| RefMateriau:9 | ENB | Enrobé | 9 |
| RefMateriau:26 | GOM | Géomembrane | 26 |
| RefMateriau:27 | GEO | Géotextile | 27 |
| RefMateriau:31 | FRA | Fraisat recyclé | 31 |
| RefMateriau:35 | BEC | Bentonite-ciment | 35 |
| RefMateriau:7 | VET | Végétalisé | 7 |
| RefMateriau:99 | IND | Indéfini | 99 |

## categories_desordre (7)

| id | libelle | abrege | designation |
|---|---|---|---|
| RefCategorieDesordre:1 | Érosion externe | ERX | 1 |
| RefCategorieDesordre:2 | Érosion interne | ERI | 2 |
| RefCategorieDesordre:3 | Désordre affectant la structure | DAF | 3 |
| RefCategorieDesordre:4 | Brèche | BRE | 4 |
| RefCategorieDesordre:5 | Conditions d'entretien de la digue, détérioration des équipements, activités illégales, gêne à la gestion | ENT | 5 |
| RefCategorieDesordre:6 | Autre | AUT | 6 |
| RefCategorieDesordre:7 | Défaut sur dispositif de protection | DDP | 7 |

## cotes (9)

| id | designation | abrege | libelle |
|---|---|---|---|
| RefCote:1 | 1 | RIV | Rivière |
| RefCote:2 | 2 | TER | Terre |
| RefCote:3 | 3 | E/C | Etang/Canal |
| RefCote:4 | 4 | MER | Mer |
| RefCote:5 | 5 | DEU | Deux côtés de la digue |
| RefCote:6 | 6 | CRE | Crête |
| RefCote:7 | 7 | AMT | Amont |
| RefCote:8 | 8 | AVL | Aval |
| RefCote:99 | 99 | IND | Indéfini |

## familles_vegetation (3)

| id | code | libelle | designation |
|---|---|---|---|
| ARBRES | ARBRES | Arbres | NULL |
| BUISSONS_ARBUSTES | BUISSONS_ARBUSTES | Buissons et arbustes | NULL |
| HERBACEES | HERBACEES | Herbacées | NULL |

## fonctions_structure (12)

| id | code | libelle | designation |
|---|---|---|---|
| RefFonction:1 | NULL | Drainage | 1 |
| RefFonction:10 | NULL | Filtration | 10 |
| RefFonction:11 | NULL | Accès/gestion | 11 |
| RefFonction:2 | NULL | Protection | 2 |
| RefFonction:3 | NULL | Etanchéité | 3 |
| RefFonction:4 | NULL | Protection contre l'érosion interne | 4 |
| RefFonction:5 | NULL | Anti-fouisseur | 5 |
| RefFonction:6 | NULL | Stabilité d'ensemble | 6 |
| RefFonction:7 | NULL | Dispositif de revanche | 7 |
| RefFonction:8 | NULL | Fondation | 8 |
| RefFonction:9 | NULL | Parafouille | 9 |
| RefFonction:99 | NULL | Indéfini | 99 |

## positions (14)

| id | designation | abrege | libelle |
|---|---|---|---|
| RefPosition:10 | 10 | FRB | Franc-bord |
| RefPosition:11 | 11 | BER | Berge |
| RefPosition:12 | 12 | TRP | Talus/Risberme/Pied de digue |
| RefPosition:13 | 13 | COR | Coursier |
| RefPosition:14 | 14 | PCO | Pied de Coursier |
| RefPosition:15 | 15 | FOS | Fossé |
| RefPosition:3 | 3 | PDI | Pied de digue |
| RefPosition:4 | 4 | TAR | Talus risberme |
| RefPosition:5 | 5 | SOR | Sommet risberme |
| RefPosition:6 | 6 | TAD | Talus digue |
| RefPosition:7 | 7 | PLU | Plusieurs parties de la digue |
| RefPosition:8 | 8 | CRE | Crête |
| RefPosition:9 | 9 | HOR | Hors de la digue |
| RefPosition:99 | 99 | IND | Indéfini |

## prestations_categorie (4)

| id | libelle | ordre |
|---|---|---|
| 4946680e-3547-5f25-8508-2929a7f7a79e | Entretien manuel | 2 |
| 60410105-fbdd-5890-9d20-a331b4e61e88 | Génie écologique | 3 |
| ae1b972a-e127-5216-9660-7c66583eb893 | Plantations | 4 |
| cf2572fb-9365-5ac5-bdf4-0d66581d9aaa | Entretien mécanique | 1 |

## rives (4)

| id | designation | abrege | libelle |
|---|---|---|---|
| RefRive:1 | 1 | NULL | Gauche |
| RefRive:2 | 2 | NULL | Droite |
| RefRive:3 | 3 | NULL | Les deux |
| RefRive:99 | 99 | NULL | Indéfini |

## sources_information (6)

| id | designation | abrege | libelle |
|---|---|---|---|
| RefSource:0 | 0 | NOB | Non observable |
| RefSource:1 | 1 | DED | Déduction de l'observateur sur le terrain |
| RefSource:2 | 2 | DOC | Document externe - archives |
| RefSource:3 | 3 | TEM | Témoignage externe |
| RefSource:4 | 4 | VUO | Vu sur le terrain par l'observateur |
| RefSource:99 | 99 | IND | Indéfini |

## statuts_prestations (4)

| id | code | libelle | modifie_par | date_modification |
|---|---|---|---|---|
| 421801d8-30be-4a5a-8e18-cb2b9ac0ea37 | TERMINE | Terminé | NULL | NULL |
| 58554fd0-fcc2-45b6-aa19-cc4a897af3fb | PLANIFIE | Planifié | NULL | NULL |
| 9ee713ca-13a1-4358-b5d8-fa79627fc256 | EN_COURS | En cours | NULL | NULL |
| fdd48590-aace-4693-946e-80c1f4d8693f | ANNULE | Annulé | NULL | NULL |

## suites_apporter (8)

| id | designation | abrege | libelle |
|---|---|---|---|
| RefSuiteApporter:1 | 1 | AUC | Aucune |
| RefSuiteApporter:2 | 2 | SUR | Surveillance |
| RefSuiteApporter:3 | 3 | ENT | Entretien |
| RefSuiteApporter:4 | 4 | ETU | Etudes |
| RefSuiteApporter:5 | 5 | TRA | Travaux |
| RefSuiteApporter:6 | 6 | ARH | Archivé |
| RefSuiteApporter:7 | 7 | PRI | Prioritaire |
| RefSuiteApporter:8 | 8 | CST | Constat |

## types_desordre (74)

| id | categorie_id | libelle | abrege | designation |
|---|---|---|---|---|
| RefTypeDesordre:1 | RefCategorieDesordre:1 | Erosion longitudinale diverse, autre que celle due au cours d'eau | ERD | 1 |
| RefTypeDesordre:10 | RefCategorieDesordre:2 | Indice de fuite (ex: zone humide, laisse de fuite) | IFU | 10 |
| RefTypeDesordre:11 | RefCategorieDesordre:1 | Erosion (longitudinale) due au fleuve | ERF | 11 |
| RefTypeDesordre:12 | RefCategorieDesordre:3 | Rupture de réseaux | RUP | 12 |
| RefTypeDesordre:13 | RefCategorieDesordre:3 | Crête bombée (redant) | CEB | 13 |
| RefTypeDesordre:14 | RefCategorieDesordre:3 | Point bas | PTB | 14 |
| RefTypeDesordre:15 | RefCategorieDesordre:7 | Altération des pierres ou du béton d'un ouvrage de maçonnerie, corrosion d'un ouvrage métallique | ALT | 15 |
| RefTypeDesordre:16 | RefCategorieDesordre:7 | Décollement, dissociation, mauvais contact entre deux éléments d'ouvrage de nature différente | DEC | 16 |
| RefTypeDesordre:17 | RefCategorieDesordre:7 | Déjointement, pierres enlevées sur maçonnerie | DEJ | 17 |
| RefTypeDesordre:18 | RefCategorieDesordre:3 | Déstructuration d'un ouvrage (effondrement, démantèlement...) | DES | 18 |
| RefTypeDesordre:19 | RefCategorieDesordre:5 | Prélèvement de matériau de la digue | PRV | 19 |
| RefTypeDesordre:2 | RefCategorieDesordre:3 | Fissure dans le terrain ou sur une structure rigide | FIS | 2 |
| RefTypeDesordre:20 | RefCategorieDesordre:5 | Tête de piézomètre découverte ou observée lors de la visite | PZO | 20 |
| RefTypeDesordre:21 | RefCategorieDesordre:6 | Sondage (en principe à la tarière manuelle) effectué dans la digue au cours de la visite | SDG | 21 |
| RefTypeDesordre:22 | RefCategorieDesordre:1 | Surverse directe | SUD | 22 |
| RefTypeDesordre:23 | RefCategorieDesordre:1 | Surverse par retour | SUR | 23 |
| RefTypeDesordre:24 | RefCategorieDesordre:4 | Brèche par renard direct | BRD | 24 |
| RefTypeDesordre:25 | RefCategorieDesordre:4 | Brèche par renard en retour | BRR | 25 |
| RefTypeDesordre:26 | RefCategorieDesordre:4 | Brèche par surverse directe | BSD | 26 |
| RefTypeDesordre:27 | RefCategorieDesordre:4 | Brèche par surverse en retour | BSR | 27 |
| RefTypeDesordre:28 | RefCategorieDesordre:5 | Dépôt sauvage | DSA | 28 |
| RefTypeDesordre:29 | RefCategorieDesordre:3 | Renard Hydraulique | RDH | 29 |
| RefTypeDesordre:3 | RefCategorieDesordre:2 | Fontis, indice d'activité karstique (infiltration) | FON | 3 |
| RefTypeDesordre:30 | RefCategorieDesordre:3 | Canalisation hors service | CHS | 30 |
| RefTypeDesordre:31 | RefCategorieDesordre:4 | Brèche par cause indéterminée | BRE | 31 |
| RefTypeDesordre:32 | RefCategorieDesordre:3 | Corps étranger affectant l'intégrité de la structure | COR | 32 |
| RefTypeDesordre:33 | RefCategorieDesordre:4 | Brèche provoquée | BPR | 33 |
| RefTypeDesordre:34 | RefCategorieDesordre:4 | Brèche par affouillement | BAF | 34 |
| RefTypeDesordre:35 | RefCategorieDesordre:3 | Arrachement d'une partie de la digue lié à une chute d'arbre | ARR | 35 |
| RefTypeDesordre:36 | RefCategorieDesordre:5 | Passage sauvage d'engins motorisés | PAS | 36 |
| RefTypeDesordre:37 | RefCategorieDesordre:2 | Fossé en pied de digue | FOS | 37 |
| RefTypeDesordre:38 | RefCategorieDesordre:5 | Vandalisme sur ouvrage de voirie | VAN | 38 |
| RefTypeDesordre:39 | RefCategorieDesordre:5 | Borne manquante | BMQ | 39 |
| RefTypeDesordre:4 | RefCategorieDesordre:3 | Affaissement, glissement, tassement, tout indice de mouvement du terrain ou d'une structure rigide | MVT | 4 |
| RefTypeDesordre:40 | RefCategorieDesordre:5 | Borne détériorée | BDT | 40 |
| RefTypeDesordre:41 | RefCategorieDesordre:6 | Inondation par refoulement | INR | 41 |
| RefTypeDesordre:42 | RefCategorieDesordre:5 | Clôture "sauvage"sur la digue | CLO | 42 |
| RefTypeDesordre:43 | RefCategorieDesordre:5 | Bâtiment encastré dans la digue | BAT | 43 |
| RefTypeDesordre:44 | RefCategorieDesordre:3 | Vide important entre blocs d'enrochement | VID | 44 |
| RefTypeDesordre:45 | RefCategorieDesordre:3 | Nid de poule | NID | 45 |
| RefTypeDesordre:46 | RefCategorieDesordre:6 | Canalisation traversante | CAT | 46 |
| RefTypeDesordre:47 | RefCategorieDesordre:6 | Canalisation longitudinale | CAL | 47 |
| RefTypeDesordre:48 | RefCategorieDesordre:5 | Labour | LAB | 48 |
| RefTypeDesordre:49 | RefCategorieDesordre:5 | Remblais non autorisé contre la digue | REM | 49 |
| RefTypeDesordre:5 | RefCategorieDesordre:1 | Piétinements d'animaux sur la digue | PIE | 5 |
| RefTypeDesordre:50 | RefCategorieDesordre:5 | Présence de végétation gênante | VEG | 50 |
| RefTypeDesordre:51 | RefCategorieDesordre:1 | Piétinements anthropiques | PIT | 51 |
| RefTypeDesordre:52 | RefCategorieDesordre:5 | Escalier sauvage | ESS | 52 |
| RefTypeDesordre:53 | RefCategorieDesordre:3 | Souches | SOU | 53 |
| RefTypeDesordre:54 | RefCategorieDesordre:5 | Escalier maçonné dans la digue | ESC | 54 |
| RefTypeDesordre:55 | RefCategorieDesordre:5 | Mur de soutènement | MUR | 55 |
| RefTypeDesordre:56 | RefCategorieDesordre:4 | En limite de surverse | ELS | 56 |
| RefTypeDesordre:57 | RefCategorieDesordre:1 | Affouillement | AFF | 57 |
| RefTypeDesordre:58 | RefCategorieDesordre:7 | Anomalie sur matelas de gabions | AMG | 58 |
| RefTypeDesordre:59 | RefCategorieDesordre:7 | Enrochement gélif | ERG | 59 |
| RefTypeDesordre:6 | RefCategorieDesordre:1 | Indice de ravinement sur talus ou plateforme (a priori dans le sens transversal) | RAV | 6 |
| RefTypeDesordre:60 | RefCategorieDesordre:7 | Anomalie sur géo-grille | AGG | 60 |
| RefTypeDesordre:61 | RefCategorieDesordre:7 | Anomalie sur matériaux drainant | AMD | 61 |
| RefTypeDesordre:62 | RefCategorieDesordre:7 | Anomalie sur couvert végétal | ACV | 62 |
| RefTypeDesordre:63 | RefCategorieDesordre:4 | Défaut de bouclage de la digue (lien avec structure adjacente inexistant...) | DBD | 63 |
| RefTypeDesordre:64 | RefCategorieDesordre:5 | Défaut d'entretien de la végétation | DEV | 64 |
| RefTypeDesordre:65 | RefCategorieDesordre:6 | Ouvrage hydraulique privé (morceaux de digues, merlon...) | OHP | 65 |
| RefTypeDesordre:66 | RefCategorieDesordre:5 | Absence/désorganisation sucres bétons | SUC | 66 |
| RefTypeDesordre:67 | RefCategorieDesordre:6 | Dysfonctionnement d’ouvrage hydraulique | DOH | 67 |
| RefTypeDesordre:68 | RefCategorieDesordre:6 | Géométrie de la digue non adaptée | GDA | 68 |
| RefTypeDesordre:69 | RefCategorieDesordre:5 | Occupation sauvage de l’ouvrage | OSO | 69 |
| RefTypeDesordre:7 | RefCategorieDesordre:3 | Débouché de TERrier ou galerie d'animaux fouisseurs | TRR | 7 |
| RefTypeDesordre:70 | RefCategorieDesordre:5 | Végétation invasive | VEI | 70 |
| RefTypeDesordre:71 | RefCategorieDesordre:1 | Détérioration/dégradation de surface (trous, bauges etc.) | DTS | 71 |
| RefTypeDesordre:72 | RefCategorieDesordre:7 | Anomalie sur Grillage Anti-fouisseur | AGA | 72 |
| RefTypeDesordre:73 | RefCategorieDesordre:5 | Défaut sur batardeau et/ou glissière (manquant, dégradé, cassé etc.) | DFB | 73 |
| RefTypeDesordre:8 | RefCategorieDesordre:3 | Présence de Végétation dangereuse (arbustive et/ou arborescente, ou de souches)  | VED | 8 |
| RefTypeDesordre:9 | RefCategorieDesordre:6 | Dépression, étang, zone d'emprunt (au delà du pied de digue) | DEP | 9 |
| RefTypeDesordre:99 | RefCategorieDesordre:6 | Indéfini | IND | 99 |

## types_equipement_mesure (6)

| id | code | abrege | libelle |
|---|---|---|---|
| AUT | autre | AUT | Autre équipement de mesure |
| ECH | echelle_limnimetrique | ECH | Échelle limnimétrique |
| IND | indefini | IND | Équipement de mesure indéfini |
| PIE | piezometre | PIE | Piézomètre |
| RDN | repere_nivellement | RDN | Repère de nivellement |
| STA | station_mesure | STA | Station de mesure |

## types_prestations (9)

| id | categorie_id | code | libelle | actif | modifie_par | date_modification |
|---|---|---|---|---|---|---|
| 272003ca-7006-5f4b-b5ac-f6d84281a3e2 | cf2572fb-9365-5ac5-bdf4-0d66581d9aaa | CURAGE | Curage | 1 | NULL | NULL |
| 6d6fa494-e36e-5ba5-bc50-dbf256d4fc7d | 4946680e-3547-5f25-8508-2929a7f7a79e | ELAGAGE | Élagage | 1 | NULL | NULL |
| aae7d72e-377e-5cd8-a0fb-326d7bd03c5a | 60410105-fbdd-5890-9d20-a331b4e61e88 | SUIVI | Suivi de milieu | 1 | NULL | NULL |
| b6ea0cbd-54ef-5bb8-9cc4-42af05fe876e | cf2572fb-9365-5ac5-bdf4-0d66581d9aaa | FAUCHE | Fauche | 1 | NULL | NULL |
| cf98e704-4949-54b9-aa02-b65b55e8b83d | 4946680e-3547-5f25-8508-2929a7f7a79e | EMBACLES | Retrait d’embâcles | 1 | NULL | NULL |
| d2fa2842-9125-5f4a-ad3f-0adffead207c | 60410105-fbdd-5890-9d20-a331b4e61e88 | ETUDE | Étude | 1 | NULL | NULL |
| d8737de6-7a5e-5892-afc4-b51f5e882e26 | cf2572fb-9365-5ac5-bdf4-0d66581d9aaa | DEBROUSSAILLAGE | Débroussaillage | 1 | NULL | NULL |
| da65d85b-ecf1-5481-bd2a-a47cf9b14544 | 60410105-fbdd-5890-9d20-a331b4e61e88 | RESTAURATION | Restauration écologique | 1 | NULL | NULL |
| e2659d31-52c3-5f87-884e-56eedd7e1ee9 | ae1b972a-e127-5216-9660-7c66583eb893 | PLANTATION | Plantation | 1 | NULL | NULL |

## typologies_troncon (5)

| id | designation | abrege | libelle |
|---|---|---|---|
| RefTypologieTroncon:1 | 1 | TER | Terre |
| RefTypologieTroncon:2 | 2 | TEN | Terre – enrochement |
| RefTypologieTroncon:3 | 3 | PAL | Palplanche |
| RefTypologieTroncon:4 | 4 | GCI | Génie-Civil |
| RefTypologieTroncon:99 | 99 | AUT | Autre |

## urgences (4)

| id | libelle | abrege | designation |
|---|---|---|---|
| RefUrgence:1 | Faible | 0 | 1 |
| RefUrgence:3 | Intermédiaire | 2 | 3 |
| RefUrgence:4 | Élevée | 3 | 4 |
| RefUrgence:99 | Indéfini | IND | 99 |

## Valeurs sources et destinations

La valeur source JSON conserve toutes les colonnes et les NULL. Une destination absente désigne une valeur retirée à qualifier pour les données réellement reprises.

| Catalogue source | Valeur source complète | Catalogue et clé cibles | Disposition |
|---|---|---|---|
| categories_desordre | `{"id": "RefCategorieDesordre:1", "libelle": "Érosion externe", "abrege": "ERX", "designation": "1"}` | categories_desordre.RefCategorieDesordre:1 | Continuité. |
| categories_desordre | `{"id": "RefCategorieDesordre:2", "libelle": "Érosion interne", "abrege": "ERI", "designation": "2"}` | categories_desordre.RefCategorieDesordre:2 | Continuité. |
| categories_desordre | `{"id": "RefCategorieDesordre:3", "libelle": "Désordre affectant la structure", "abrege": "DAF", "designation": "3"}` | categories_desordre.RefCategorieDesordre:3 | Continuité. |
| categories_desordre | `{"id": "RefCategorieDesordre:4", "libelle": "Brèche", "abrege": "BRE", "designation": "4"}` | categories_desordre.RefCategorieDesordre:4 | Continuité. |
| categories_desordre | `{"id": "RefCategorieDesordre:5", "libelle": "Conditions d'entretien de la digue, détérioration des équipements, activités illégales, gêne à la gestion", "abrege": "ENT", "designation": "5"}` | categories_desordre.RefCategorieDesordre:5 | Continuité. |
| categories_desordre | `{"id": "RefCategorieDesordre:6", "libelle": "Autre", "abrege": "AUT", "designation": "6"}` | categories_desordre.RefCategorieDesordre:6 | Continuité. |
| categories_desordre | `{"id": "RefCategorieDesordre:7", "libelle": "Défaut sur dispositif de protection", "abrege": "DDP", "designation": "7"}` | categories_desordre.RefCategorieDesordre:7 | Continuité. |
| cotes | `{"id": "RefCote:1", "designation": "1", "abrege": "RIV", "libelle": "Rivière"}` | cotes.RefCote:1 | Continuité. |
| cotes | `{"id": "RefCote:2", "designation": "2", "abrege": "TER", "libelle": "Terre"}` | cotes.RefCote:2 | Continuité. |
| cotes | `{"id": "RefCote:3", "designation": "3", "abrege": "E/C", "libelle": "Etang/Canal"}` | cotes.RefCote:3 | Continuité. |
| cotes | `{"id": "RefCote:4", "designation": "4", "abrege": "MER", "libelle": "Mer"}` | cotes.RefCote:4 | Continuité. |
| cotes | `{"id": "RefCote:5", "designation": "5", "abrege": "DEU", "libelle": "Deux côtés de la digue"}` | cotes.RefCote:5 | Continuité. |
| cotes | `{"id": "RefCote:6", "designation": "6", "abrege": "CRE", "libelle": "Crête"}` | cotes.RefCote:6 | Continuité. |
| cotes | `{"id": "RefCote:7", "designation": "7", "abrege": "AMT", "libelle": "Amont"}` | cotes.RefCote:7 | Continuité. |
| cotes | `{"id": "RefCote:8", "designation": "8", "abrege": "AVL", "libelle": "Aval"}` | cotes.RefCote:8 | Continuité. |
| cotes | `{"id": "RefCote:99", "designation": "99", "abrege": "IND", "libelle": "Indéfini"}` | cotes.RefCote:99 | Continuité. |
| familles_vegetation | `{"id": "ARBRES", "code": "ARBRES", "libelle": "Arbres", "designation": null}` | familles_vegetation.ARBRES | Continuité. |
| familles_vegetation | `{"id": "BUISSONS_ARBUSTES", "code": "BUISSONS_ARBUSTES", "libelle": "Buissons et arbustes", "designation": null}` | familles_vegetation.BUISSONS_ARBUSTES | Continuité. |
| familles_vegetation | `{"id": "HERBACEES", "code": "HERBACEES", "libelle": "Herbacées", "designation": null}` | familles_vegetation.HERBACEES | Continuité. |
| fonctions_structure | `{"id": "RefFonction:1", "code": null, "libelle": "Drainage", "designation": "1"}` | fonctions_structure.RefFonction:1 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:10", "code": null, "libelle": "Filtration", "designation": "10"}` | fonctions_structure.RefFonction:10 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:11", "code": null, "libelle": "Accès/gestion", "designation": "11"}` | fonctions_structure.RefFonction:11 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:2", "code": null, "libelle": "Protection", "designation": "2"}` | fonctions_structure.RefFonction:2 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:3", "code": null, "libelle": "Etanchéité", "designation": "3"}` | fonctions_structure.RefFonction:3 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:4", "code": null, "libelle": "Protection contre l'érosion interne", "designation": "4"}` | fonctions_structure.RefFonction:4 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:5", "code": null, "libelle": "Anti-fouisseur", "designation": "5"}` | fonctions_structure.RefFonction:5 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:6", "code": null, "libelle": "Stabilité d'ensemble", "designation": "6"}` | fonctions_structure.RefFonction:6 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:7", "code": null, "libelle": "Dispositif de revanche", "designation": "7"}` | fonctions_structure.RefFonction:7 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:8", "code": null, "libelle": "Fondation", "designation": "8"}` | fonctions_structure.RefFonction:8 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:9", "code": null, "libelle": "Parafouille", "designation": "9"}` | fonctions_structure.RefFonction:9 | Continuité. |
| fonctions_structure | `{"id": "RefFonction:99", "code": null, "libelle": "Indéfini", "designation": "99"}` | fonctions_structure.RefFonction:99 | Continuité. |
| materiaux_structure | `{"id": "RefMateriau:1", "code": "TEV", "libelle": "Terre végétale", "designation": "1"}` | materiaux_structure.RefMateriau:1 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:10", "code": "REM", "libelle": "Remblais", "designation": "10"}` | materiaux_structure.RefMateriau:10 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:11", "code": "ROD", "libelle": "Roche déversée", "designation": "11"}` | materiaux_structure.ROC | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:12", "code": "ROA", "libelle": "Roche appareillée", "designation": "12"}` | materiaux_structure.ROC | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:13", "code": "ROB", "libelle": "Roche bétonnée", "designation": "13"}` | materiaux_structure.RefMateriau:13 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:14", "code": "NAT", "libelle": "Lit naturel du fossé", "designation": "14"}` | — | Retiré sans équivalence. Matériau actif NULL. |
| materiaux_structure | `{"id": "RefMateriau:15", "code": "TVB", "libelle": "Tout Venant Brut", "designation": "15"}` | materiaux_structure.RefMateriau:15 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:16", "code": "CON", "libelle": "Concassé 0.80 mm", "designation": "16"}` | materiaux_structure.RefMateriau:16 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:17", "code": "DEC", "libelle": "Déchets de carrière en 0/400mm", "designation": "17"}` | materiaux_structure.RefMateriau:17 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:18", "code": "MOE", "libelle": "Moellons", "designation": "18"}` | materiaux_structure.ROC | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:19", "code": "PBJ", "libelle": "Plaques de béton jointives", "designation": "19"}` | materiaux_structure.RefMateriau:5 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:2", "code": "GRA", "libelle": "Graviers (concassé 0.33 mm)", "designation": "2"}` | materiaux_structure.RefMateriau:16 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:21", "code": "PAV", "libelle": "Pavés", "designation": "21"}` | materiaux_structure.RefMateriau:21 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:22", "code": "SAB", "libelle": "Sables", "designation": "22"}` | materiaux_structure.RefMateriau:22 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:23", "code": "LIM", "libelle": "Limons", "designation": "23"}` | materiaux_structure.RefMateriau:23 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:24", "code": "LSB", "libelle": "Limons et sables", "designation": "24"}` | — | Retiré sans équivalence. Matériau actif NULL. |
| materiaux_structure | `{"id": "RefMateriau:25", "code": "SIL", "libelle": "Silts", "designation": "25"}` | materiaux_structure.RefMateriau:23 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:26", "code": "GOM", "libelle": "Géomembrane", "designation": "26"}` | materiaux_structure.RefMateriau:26 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:27", "code": "GEO", "libelle": "Géotextile", "designation": "27"}` | materiaux_structure.RefMateriau:27 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:28", "code": "DEB", "libelle": "Dé bétonné", "designation": "28"}` | materiaux_structure.RefMateriau:5 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:29", "code": "GAL", "libelle": "Galets 0/100 mm", "designation": "29"}` | materiaux_structure.RefMateriau:29 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:3", "code": "PMA", "libelle": "Pierres Maçonnées", "designation": "3"}` | materiaux_structure.RefMateriau:3 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:30", "code": "PJK", "libelle": "Panneaux JK", "designation": "30"}` | — | Retiré sans équivalence. Matériau actif NULL. |
| materiaux_structure | `{"id": "RefMateriau:31", "code": "FRA", "libelle": "Fraisat recyclé", "designation": "31"}` | materiaux_structure.RefMateriau:31 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:32", "code": "GRI", "libelle": "Grillage", "designation": "32"}` | — | Retiré sans équivalence. Matériau actif NULL. |
| materiaux_structure | `{"id": "RefMateriau:33", "code": "TUY", "libelle": "Tuyau drain", "designation": "33"}` | — | Retiré sans équivalence. Matériau actif NULL. |
| materiaux_structure | `{"id": "RefMateriau:34", "code": "SCH", "libelle": "Schiste 0/100 mm", "designation": "34"}` | materiaux_structure.RefMateriau:34 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:35", "code": "BEC", "libelle": "Bentonite-ciment", "designation": "35"}` | materiaux_structure.RefMateriau:35 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:36", "code": "VGE", "libelle": "Végétalisé, enherbé", "designation": "36"}` | materiaux_structure.RefMateriau:7 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:37", "code": "VGA", "libelle": "Végétalisé, arbustif", "designation": "37"}` | materiaux_structure.RefMateriau:7 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:38", "code": "VGB", "libelle": "Végétalisé, boisé", "designation": "38"}` | materiaux_structure.RefMateriau:7 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:39", "code": "ARG", "libelle": "Argile", "designation": "39"}` | materiaux_structure.RefMateriau:39 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:4", "code": "PSE", "libelle": "Pierres Sèches", "designation": "4"}` | materiaux_structure.RefMateriau:4 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:40", "code": "MAD", "libelle": "Matériau drainant", "designation": "40"}` | — | Retiré sans équivalence. Matériau actif NULL. |
| materiaux_structure | `{"id": "RefMateriau:5", "code": "BET", "libelle": "Béton", "designation": "5"}` | materiaux_structure.RefMateriau:5 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:6", "code": "BOI", "libelle": "Bois", "designation": "6"}` | materiaux_structure.RefMateriau:6 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:7", "code": "VET", "libelle": "Revêtement végétalisé", "designation": "7"}` | materiaux_structure.RefMateriau:7 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:8", "code": "ACI", "libelle": "Acier", "designation": "8"}` | materiaux_structure.RefMateriau:8 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:9", "code": "ENB", "libelle": "Enrobé", "designation": "9"}` | materiaux_structure.RefMateriau:9 | Conserver code, libellé et granulométrie sources. |
| materiaux_structure | `{"id": "RefMateriau:99", "code": "IND", "libelle": "Indéfini", "designation": "99"}` | materiaux_structure.RefMateriau:99 | Conserver code, libellé et granulométrie sources. |
| natures_structure | `{"id": "RefNature:1", "code": "ABR", "libelle": "Absence de revêtement", "designation": "1"}` | — | Nature historique hors liste active. |
| natures_structure | `{"id": "RefNature:10", "code": "OUP", "libelle": "Ouvrage parafouille", "designation": "10"}` | types_structure.RefNature:10 | Continuité. |
| natures_structure | `{"id": "RefNature:11", "code": "FOS", "libelle": "Fossé (ou contre-fossé) côté terre en pied de digue", "designation": "11"}` | types_ouvrage_hydraulique.FOS | Transfert de concept. Examiner la fiche composite. |
| natures_structure | `{"id": "RefNature:12", "code": "FOM", "libelle": "Fondation meuble", "designation": "12"}` | types_structure.RefNature:12 | Continuité. |
| natures_structure | `{"id": "RefNature:13", "code": "FOR", "libelle": "Fondation rocheuse", "designation": "13"}` | types_structure.RefNature:13 | Continuité. |
| natures_structure | `{"id": "RefNature:14", "code": "ZUR", "libelle": "Zone urbanisée", "designation": "14"}` | — | Nature historique hors liste active. |
| natures_structure | `{"id": "RefNature:15", "code": "CDD", "libelle": "Corps de digue", "designation": "15"}` | — | Nature historique hors liste active. |
| natures_structure | `{"id": "RefNature:16", "code": "PER", "libelle": "Perré", "designation": "16"}` | types_structure.RefNature:16 | Continuité. |
| natures_structure | `{"id": "RefNature:17", "code": "REM", "libelle": "Remblai", "designation": "17"}` | — | Nature historique hors liste active. |
| natures_structure | `{"id": "RefNature:18", "code": "PAR", "libelle": "Paroi étanche", "designation": "18"}` | types_structure.RefNature:18 | Continuité. |
| natures_structure | `{"id": "RefNature:19", "code": "ZDP", "libelle": "Zone de dissipation (déversoir)", "designation": "19"}` | types_ouvrage_hydraulique.ZDP | Transfert de concept. Examiner la fiche composite. |
| natures_structure | `{"id": "RefNature:2", "code": "RVT", "libelle": "Revêtement", "designation": "2"}` | types_structure.RefNature:2 | Continuité. |
| natures_structure | `{"id": "RefNature:20", "code": "SEU", "libelle": "Seuil (déversoir)", "designation": "20"}` | types_ouvrage_hydraulique.SEU | Transfert de concept. Examiner la fiche composite. |
| natures_structure | `{"id": "RefNature:21", "code": "DIF", "libelle": "Dispositif fusible (déversoir)", "designation": "21"}` | types_ouvrage_hydraulique.DIF | Transfert de concept. Examiner la fiche composite. |
| natures_structure | `{"id": "RefNature:3", "code": "PAL", "libelle": "Palplanche", "designation": "3"}` | types_structure.RefNature:3 | Continuité. |
| natures_structure | `{"id": "RefNature:4", "code": "PIX", "libelle": "Pieux", "designation": "4"}` | types_structure.RefNature:4 | Continuité. |
| natures_structure | `{"id": "RefNature:5", "code": "RVH", "libelle": "Ouvrage de revanche", "designation": "5"}` | types_ouvrage_hydraulique.RVH | Transfert de concept. Examiner la fiche composite. |
| natures_structure | `{"id": "RefNature:6", "code": "MUR", "libelle": "Mur de soutènement", "designation": "6"}` | types_structure.RefNature:6 | Continuité. |
| natures_structure | `{"id": "RefNature:7", "code": "DEV", "libelle": "Déversoir", "designation": "7"}` | types_ouvrage_hydraulique.DEV | Transfert de concept. Examiner la fiche composite. |
| natures_structure | `{"id": "RefNature:8", "code": "GAB", "libelle": "Gabion", "designation": "8"}` | types_structure.RefNature:8 | Continuité. |
| natures_structure | `{"id": "RefNature:9", "code": "ENR", "libelle": "Enrochement", "designation": "9"}` | types_structure.RefNature:9 | Continuité. |
| natures_structure | `{"id": "RefNature:99", "code": "IND", "libelle": "Indéfini", "designation": "99"}` | types_structure.RefNature:99 | Continuité. |
| positions | `{"id": "RefPosition:10", "designation": "10", "abrege": "FRB", "libelle": "Franc-bord"}` | positions.RefPosition:10 | Continuité. |
| positions | `{"id": "RefPosition:11", "designation": "11", "abrege": "BER", "libelle": "Berge"}` | positions.RefPosition:11 | Continuité. |
| positions | `{"id": "RefPosition:12", "designation": "12", "abrege": "TRP", "libelle": "Talus/Risberme/Pied de digue"}` | positions.RefPosition:12 | Continuité. |
| positions | `{"id": "RefPosition:13", "designation": "13", "abrege": "COR", "libelle": "Coursier"}` | positions.RefPosition:13 | Continuité. |
| positions | `{"id": "RefPosition:14", "designation": "14", "abrege": "PCO", "libelle": "Pied de Coursier"}` | positions.RefPosition:14 | Continuité. |
| positions | `{"id": "RefPosition:15", "designation": "15", "abrege": "FOS", "libelle": "Fossé"}` | positions.RefPosition:15 | Continuité. |
| positions | `{"id": "RefPosition:3", "designation": "3", "abrege": "PDI", "libelle": "Pied de digue"}` | positions.RefPosition:3 | Continuité. |
| positions | `{"id": "RefPosition:4", "designation": "4", "abrege": "TAR", "libelle": "Talus risberme"}` | positions.RefPosition:4 | Continuité. |
| positions | `{"id": "RefPosition:5", "designation": "5", "abrege": "SOR", "libelle": "Sommet risberme"}` | positions.RefPosition:5 | Continuité. |
| positions | `{"id": "RefPosition:6", "designation": "6", "abrege": "TAD", "libelle": "Talus digue"}` | positions.RefPosition:6 | Continuité. |
| positions | `{"id": "RefPosition:7", "designation": "7", "abrege": "PLU", "libelle": "Plusieurs parties de la digue"}` | positions.RefPosition:7 | Continuité. |
| positions | `{"id": "RefPosition:8", "designation": "8", "abrege": "CRE", "libelle": "Crête"}` | positions.RefPosition:8 | Continuité. |
| positions | `{"id": "RefPosition:9", "designation": "9", "abrege": "HOR", "libelle": "Hors de la digue"}` | positions.RefPosition:9 | Continuité. |
| positions | `{"id": "RefPosition:99", "designation": "99", "abrege": "IND", "libelle": "Indéfini"}` | positions.RefPosition:99 | Continuité. |
| prestations_categorie | `{"id": "4946680e-3547-5f25-8508-2929a7f7a79e", "libelle": "Entretien manuel", "ordre": 2}` | prestations_categorie.4946680e-3547-5f25-8508-2929a7f7a79e | Continuité. |
| prestations_categorie | `{"id": "60410105-fbdd-5890-9d20-a331b4e61e88", "libelle": "Génie écologique", "ordre": 3}` | prestations_categorie.60410105-fbdd-5890-9d20-a331b4e61e88 | Continuité. |
| prestations_categorie | `{"id": "ae1b972a-e127-5216-9660-7c66583eb893", "libelle": "Plantations", "ordre": 4}` | prestations_categorie.ae1b972a-e127-5216-9660-7c66583eb893 | Continuité. |
| prestations_categorie | `{"id": "cf2572fb-9365-5ac5-bdf4-0d66581d9aaa", "libelle": "Entretien mécanique", "ordre": 1}` | prestations_categorie.cf2572fb-9365-5ac5-bdf4-0d66581d9aaa | Continuité. |
| rives | `{"id": "RefRive:1", "designation": "1", "abrege": null, "libelle": "Gauche"}` | rives.RefRive:1 | Continuité. |
| rives | `{"id": "RefRive:2", "designation": "2", "abrege": null, "libelle": "Droite"}` | rives.RefRive:2 | Continuité. |
| rives | `{"id": "RefRive:3", "designation": "3", "abrege": null, "libelle": "Les deux"}` | rives.RefRive:3 | Continuité. |
| rives | `{"id": "RefRive:99", "designation": "99", "abrege": null, "libelle": "Indéfini"}` | rives.RefRive:99 | Continuité. |
| sources_information | `{"id": "RefSource:0", "designation": "0", "abrege": "NOB", "libelle": "Non observable"}` | sources_information.RefSource:0 | Continuité. |
| sources_information | `{"id": "RefSource:1", "designation": "1", "abrege": "DED", "libelle": "Déduction de l'observateur sur le terrain"}` | sources_information.RefSource:1 | Continuité. |
| sources_information | `{"id": "RefSource:2", "designation": "2", "abrege": "DOC", "libelle": "Document externe - archives"}` | sources_information.RefSource:2 | Continuité. |
| sources_information | `{"id": "RefSource:3", "designation": "3", "abrege": "TEM", "libelle": "Témoignage externe"}` | sources_information.RefSource:3 | Continuité. |
| sources_information | `{"id": "RefSource:4", "designation": "4", "abrege": "VUO", "libelle": "Vu sur le terrain par l'observateur"}` | sources_information.RefSource:4 | Continuité. |
| sources_information | `{"id": "RefSource:99", "designation": "99", "abrege": "IND", "libelle": "Indéfini"}` | sources_information.RefSource:99 | Continuité. |
| statuts_prestations | `{"id": "421801d8-30be-4a5a-8e18-cb2b9ac0ea37", "code": "TERMINE", "libelle": "Terminé", "modifie_par": null, "date_modification": null}` | statuts_prestations.421801d8-30be-4a5a-8e18-cb2b9ac0ea37 | Continuité. |
| statuts_prestations | `{"id": "58554fd0-fcc2-45b6-aa19-cc4a897af3fb", "code": "PLANIFIE", "libelle": "Planifié", "modifie_par": null, "date_modification": null}` | statuts_prestations.58554fd0-fcc2-45b6-aa19-cc4a897af3fb | Continuité. |
| statuts_prestations | `{"id": "9ee713ca-13a1-4358-b5d8-fa79627fc256", "code": "EN_COURS", "libelle": "En cours", "modifie_par": null, "date_modification": null}` | statuts_prestations.9ee713ca-13a1-4358-b5d8-fa79627fc256 | Continuité. |
| statuts_prestations | `{"id": "fdd48590-aace-4693-946e-80c1f4d8693f", "code": "ANNULE", "libelle": "Annulé", "modifie_par": null, "date_modification": null}` | statuts_prestations.fdd48590-aace-4693-946e-80c1f4d8693f | Continuité. |
| suites_apporter | `{"id": "RefSuiteApporter:1", "designation": "1", "abrege": "AUC", "libelle": "Aucune"}` | suites_apporter.RefSuiteApporter:1 | Continuité. |
| suites_apporter | `{"id": "RefSuiteApporter:2", "designation": "2", "abrege": "SUR", "libelle": "Surveillance"}` | suites_apporter.RefSuiteApporter:2 | Continuité. |
| suites_apporter | `{"id": "RefSuiteApporter:3", "designation": "3", "abrege": "ENT", "libelle": "Entretien"}` | suites_apporter.RefSuiteApporter:3 | Continuité. |
| suites_apporter | `{"id": "RefSuiteApporter:4", "designation": "4", "abrege": "ETU", "libelle": "Etudes"}` | suites_apporter.RefSuiteApporter:4 | Continuité. |
| suites_apporter | `{"id": "RefSuiteApporter:5", "designation": "5", "abrege": "TRA", "libelle": "Travaux"}` | suites_apporter.RefSuiteApporter:5 | Continuité. |
| suites_apporter | `{"id": "RefSuiteApporter:6", "designation": "6", "abrege": "ARH", "libelle": "Archivé"}` | suites_apporter.RefSuiteApporter:6 | Continuité. |
| suites_apporter | `{"id": "RefSuiteApporter:7", "designation": "7", "abrege": "PRI", "libelle": "Prioritaire"}` | suites_apporter.RefSuiteApporter:7 | Continuité. |
| suites_apporter | `{"id": "RefSuiteApporter:8", "designation": "8", "abrege": "CST", "libelle": "Constat"}` | suites_apporter.RefSuiteApporter:8 | Continuité. |
| types_cheminement | `{"id": "AUT", "code": "autre", "abrege": "AUT", "libelle": "Autre cheminement"}` | types_cheminement.IND | Fusion, conserver Autre cheminement. |
| types_cheminement | `{"id": "CAC", "code": "chemin_acces_technique", "abrege": "CAC", "libelle": "Chemin d'accès technique"}` | types_cheminement.CAC | Continuité. |
| types_cheminement | `{"id": "CAL", "code": "cale", "abrege": "CAL", "libelle": "Cale"}` | types_cheminement.CAL | Continuité. |
| types_cheminement | `{"id": "CHE", "code": "voie_sur_digue", "abrege": "CHE", "libelle": "Voie sur digue"}` | types_cheminement.CHE | Continuité. |
| types_cheminement | `{"id": "ESC", "code": "escalier_acces", "abrege": "ESC", "libelle": "Escalier d'accès"}` | types_cheminement.ESC | Continuité. |
| types_cheminement | `{"id": "IND", "code": "indefini", "abrege": "IND", "libelle": "Cheminement indéfini"}` | types_cheminement.IND | Continuité. |
| types_cheminement | `{"id": "PAS", "code": "passage_gue", "abrege": "PAS", "libelle": "Passage à gué"}` | types_cheminement.PAS | Continuité. |
| types_cheminement | `{"id": "PNT", "code": "pont", "abrege": "PNT", "libelle": "Pont"}` | types_cheminement.PNT | Continuité. |
| types_cheminement | `{"id": "RAM", "code": "rampe", "abrege": "RAM", "libelle": "Rampe"}` | types_cheminement.RAM | Continuité. |
| types_cheminement | `{"id": "TUN", "code": "tunnel", "abrege": "TUN", "libelle": "Tunnel"}` | types_cheminement.TUN | Continuité. |
| types_cheminement | `{"id": "VAC", "code": "voie_acces", "abrege": "VAC", "libelle": "Voie d'accès"}` | types_cheminement.VAC | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:1", "categorie_id": "RefCategorieDesordre:1", "libelle": "Erosion longitudinale diverse, autre que celle due au cours d'eau", "abrege": "ERD", "designation": "1"}` | types_desordre.RefTypeDesordre:1 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:10", "categorie_id": "RefCategorieDesordre:2", "libelle": "Indice de fuite (ex: zone humide, laisse de fuite)", "abrege": "IFU", "designation": "10"}` | types_desordre.RefTypeDesordre:10 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:11", "categorie_id": "RefCategorieDesordre:1", "libelle": "Erosion (longitudinale) due au fleuve", "abrege": "ERF", "designation": "11"}` | types_desordre.RefTypeDesordre:11 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:12", "categorie_id": "RefCategorieDesordre:3", "libelle": "Rupture de réseaux", "abrege": "RUP", "designation": "12"}` | types_desordre.RefTypeDesordre:12 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:13", "categorie_id": "RefCategorieDesordre:3", "libelle": "Crête bombée (redant)", "abrege": "CEB", "designation": "13"}` | types_desordre.RefTypeDesordre:13 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:14", "categorie_id": "RefCategorieDesordre:3", "libelle": "Point bas", "abrege": "PTB", "designation": "14"}` | types_desordre.RefTypeDesordre:14 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:15", "categorie_id": "RefCategorieDesordre:7", "libelle": "Altération des pierres ou du béton d'un ouvrage de maçonnerie, corrosion d'un ouvrage métallique", "abrege": "ALT", "designation": "15"}` | types_desordre.RefTypeDesordre:15 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:16", "categorie_id": "RefCategorieDesordre:7", "libelle": "Décollement, dissociation, mauvais contact entre deux éléments d'ouvrage de nature différente", "abrege": "DEC", "designation": "16"}` | types_desordre.RefTypeDesordre:16 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:17", "categorie_id": "RefCategorieDesordre:7", "libelle": "Déjointement, pierres enlevées sur maçonnerie", "abrege": "DEJ", "designation": "17"}` | types_desordre.RefTypeDesordre:17 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:18", "categorie_id": "RefCategorieDesordre:3", "libelle": "Déstructuration d'un ouvrage (effondrement, démantèlement...)", "abrege": "DES", "designation": "18"}` | types_desordre.RefTypeDesordre:18 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:19", "categorie_id": "RefCategorieDesordre:5", "libelle": "Prélèvement de matériau de la digue", "abrege": "PRV", "designation": "19"}` | types_desordre.RefTypeDesordre:19 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:2", "categorie_id": "RefCategorieDesordre:3", "libelle": "Fissure dans le terrain ou sur une structure rigide", "abrege": "FIS", "designation": "2"}` | types_desordre.RefTypeDesordre:2 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:20", "categorie_id": "RefCategorieDesordre:5", "libelle": "Tête de piézomètre découverte ou observée lors de la visite", "abrege": "PZO", "designation": "20"}` | types_desordre.RefTypeDesordre:20 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:21", "categorie_id": "RefCategorieDesordre:6", "libelle": "Sondage (en principe à la tarière manuelle) effectué dans la digue au cours de la visite", "abrege": "SDG", "designation": "21"}` | types_desordre.RefTypeDesordre:21 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:22", "categorie_id": "RefCategorieDesordre:1", "libelle": "Surverse directe", "abrege": "SUD", "designation": "22"}` | types_desordre.RefTypeDesordre:22 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:23", "categorie_id": "RefCategorieDesordre:1", "libelle": "Surverse par retour", "abrege": "SUR", "designation": "23"}` | types_desordre.RefTypeDesordre:23 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:24", "categorie_id": "RefCategorieDesordre:4", "libelle": "Brèche par renard direct", "abrege": "BRD", "designation": "24"}` | types_desordre.RefTypeDesordre:24 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:25", "categorie_id": "RefCategorieDesordre:4", "libelle": "Brèche par renard en retour", "abrege": "BRR", "designation": "25"}` | types_desordre.RefTypeDesordre:25 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:26", "categorie_id": "RefCategorieDesordre:4", "libelle": "Brèche par surverse directe", "abrege": "BSD", "designation": "26"}` | types_desordre.RefTypeDesordre:26 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:27", "categorie_id": "RefCategorieDesordre:4", "libelle": "Brèche par surverse en retour", "abrege": "BSR", "designation": "27"}` | types_desordre.RefTypeDesordre:27 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:28", "categorie_id": "RefCategorieDesordre:5", "libelle": "Dépôt sauvage", "abrege": "DSA", "designation": "28"}` | types_desordre.RefTypeDesordre:28 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:29", "categorie_id": "RefCategorieDesordre:3", "libelle": "Renard Hydraulique", "abrege": "RDH", "designation": "29"}` | types_desordre.RefTypeDesordre:29 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:3", "categorie_id": "RefCategorieDesordre:2", "libelle": "Fontis, indice d'activité karstique (infiltration)", "abrege": "FON", "designation": "3"}` | types_desordre.RefTypeDesordre:3 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:30", "categorie_id": "RefCategorieDesordre:3", "libelle": "Canalisation hors service", "abrege": "CHS", "designation": "30"}` | types_desordre.RefTypeDesordre:30 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:31", "categorie_id": "RefCategorieDesordre:4", "libelle": "Brèche par cause indéterminée", "abrege": "BRE", "designation": "31"}` | types_desordre.RefTypeDesordre:31 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:32", "categorie_id": "RefCategorieDesordre:3", "libelle": "Corps étranger affectant l'intégrité de la structure", "abrege": "COR", "designation": "32"}` | types_desordre.RefTypeDesordre:32 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:33", "categorie_id": "RefCategorieDesordre:4", "libelle": "Brèche provoquée", "abrege": "BPR", "designation": "33"}` | types_desordre.RefTypeDesordre:33 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:34", "categorie_id": "RefCategorieDesordre:4", "libelle": "Brèche par affouillement", "abrege": "BAF", "designation": "34"}` | types_desordre.RefTypeDesordre:34 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:35", "categorie_id": "RefCategorieDesordre:3", "libelle": "Arrachement d'une partie de la digue lié à une chute d'arbre", "abrege": "ARR", "designation": "35"}` | types_desordre.RefTypeDesordre:35 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:36", "categorie_id": "RefCategorieDesordre:5", "libelle": "Passage sauvage d'engins motorisés", "abrege": "PAS", "designation": "36"}` | types_desordre.RefTypeDesordre:36 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:37", "categorie_id": "RefCategorieDesordre:2", "libelle": "Fossé en pied de digue", "abrege": "FOS", "designation": "37"}` | types_desordre.RefTypeDesordre:37 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:38", "categorie_id": "RefCategorieDesordre:5", "libelle": "Vandalisme sur ouvrage de voirie", "abrege": "VAN", "designation": "38"}` | types_desordre.RefTypeDesordre:38 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:39", "categorie_id": "RefCategorieDesordre:5", "libelle": "Borne manquante", "abrege": "BMQ", "designation": "39"}` | types_desordre.RefTypeDesordre:39 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:4", "categorie_id": "RefCategorieDesordre:3", "libelle": "Affaissement, glissement, tassement, tout indice de mouvement du terrain ou d'une structure rigide", "abrege": "MVT", "designation": "4"}` | types_desordre.RefTypeDesordre:4 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:40", "categorie_id": "RefCategorieDesordre:5", "libelle": "Borne détériorée", "abrege": "BDT", "designation": "40"}` | types_desordre.RefTypeDesordre:40 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:41", "categorie_id": "RefCategorieDesordre:6", "libelle": "Inondation par refoulement", "abrege": "INR", "designation": "41"}` | types_desordre.RefTypeDesordre:41 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:42", "categorie_id": "RefCategorieDesordre:5", "libelle": "Clôture \"sauvage\"sur la digue", "abrege": "CLO", "designation": "42"}` | types_desordre.RefTypeDesordre:42 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:43", "categorie_id": "RefCategorieDesordre:5", "libelle": "Bâtiment encastré dans la digue", "abrege": "BAT", "designation": "43"}` | types_desordre.RefTypeDesordre:43 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:44", "categorie_id": "RefCategorieDesordre:3", "libelle": "Vide important entre blocs d'enrochement", "abrege": "VID", "designation": "44"}` | types_desordre.RefTypeDesordre:44 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:45", "categorie_id": "RefCategorieDesordre:3", "libelle": "Nid de poule", "abrege": "NID", "designation": "45"}` | types_desordre.RefTypeDesordre:45 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:46", "categorie_id": "RefCategorieDesordre:6", "libelle": "Canalisation traversante", "abrege": "CAT", "designation": "46"}` | types_desordre.RefTypeDesordre:46 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:47", "categorie_id": "RefCategorieDesordre:6", "libelle": "Canalisation longitudinale", "abrege": "CAL", "designation": "47"}` | types_desordre.RefTypeDesordre:47 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:48", "categorie_id": "RefCategorieDesordre:5", "libelle": "Labour", "abrege": "LAB", "designation": "48"}` | types_desordre.RefTypeDesordre:48 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:49", "categorie_id": "RefCategorieDesordre:5", "libelle": "Remblais non autorisé contre la digue", "abrege": "REM", "designation": "49"}` | types_desordre.RefTypeDesordre:49 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:5", "categorie_id": "RefCategorieDesordre:1", "libelle": "Piétinements d'animaux sur la digue", "abrege": "PIE", "designation": "5"}` | types_desordre.RefTypeDesordre:5 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:50", "categorie_id": "RefCategorieDesordre:5", "libelle": "Présence de végétation gênante", "abrege": "VEG", "designation": "50"}` | types_desordre.RefTypeDesordre:50 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:51", "categorie_id": "RefCategorieDesordre:1", "libelle": "Piétinements anthropiques", "abrege": "PIT", "designation": "51"}` | types_desordre.RefTypeDesordre:51 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:52", "categorie_id": "RefCategorieDesordre:5", "libelle": "Escalier sauvage", "abrege": "ESS", "designation": "52"}` | types_desordre.RefTypeDesordre:52 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:53", "categorie_id": "RefCategorieDesordre:3", "libelle": "Souches", "abrege": "SOU", "designation": "53"}` | types_desordre.RefTypeDesordre:53 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:54", "categorie_id": "RefCategorieDesordre:5", "libelle": "Escalier maçonné dans la digue", "abrege": "ESC", "designation": "54"}` | types_desordre.RefTypeDesordre:54 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:55", "categorie_id": "RefCategorieDesordre:5", "libelle": "Mur de soutènement", "abrege": "MUR", "designation": "55"}` | types_desordre.RefTypeDesordre:55 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:56", "categorie_id": "RefCategorieDesordre:4", "libelle": "En limite de surverse", "abrege": "ELS", "designation": "56"}` | types_desordre.RefTypeDesordre:56 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:57", "categorie_id": "RefCategorieDesordre:1", "libelle": "Affouillement", "abrege": "AFF", "designation": "57"}` | types_desordre.RefTypeDesordre:57 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:58", "categorie_id": "RefCategorieDesordre:7", "libelle": "Anomalie sur matelas de gabions", "abrege": "AMG", "designation": "58"}` | types_desordre.RefTypeDesordre:58 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:59", "categorie_id": "RefCategorieDesordre:7", "libelle": "Enrochement gélif", "abrege": "ERG", "designation": "59"}` | types_desordre.RefTypeDesordre:59 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:6", "categorie_id": "RefCategorieDesordre:1", "libelle": "Indice de ravinement sur talus ou plateforme (a priori dans le sens transversal)", "abrege": "RAV", "designation": "6"}` | types_desordre.RefTypeDesordre:6 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:60", "categorie_id": "RefCategorieDesordre:7", "libelle": "Anomalie sur géo-grille", "abrege": "AGG", "designation": "60"}` | types_desordre.RefTypeDesordre:60 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:61", "categorie_id": "RefCategorieDesordre:7", "libelle": "Anomalie sur matériaux drainant", "abrege": "AMD", "designation": "61"}` | types_desordre.RefTypeDesordre:61 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:62", "categorie_id": "RefCategorieDesordre:7", "libelle": "Anomalie sur couvert végétal", "abrege": "ACV", "designation": "62"}` | types_desordre.RefTypeDesordre:62 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:63", "categorie_id": "RefCategorieDesordre:4", "libelle": "Défaut de bouclage de la digue (lien avec structure adjacente inexistant...)", "abrege": "DBD", "designation": "63"}` | types_desordre.RefTypeDesordre:63 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:64", "categorie_id": "RefCategorieDesordre:5", "libelle": "Défaut d'entretien de la végétation", "abrege": "DEV", "designation": "64"}` | types_desordre.RefTypeDesordre:64 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:65", "categorie_id": "RefCategorieDesordre:6", "libelle": "Ouvrage hydraulique privé (morceaux de digues, merlon...)", "abrege": "OHP", "designation": "65"}` | types_desordre.RefTypeDesordre:65 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:66", "categorie_id": "RefCategorieDesordre:5", "libelle": "Absence/désorganisation sucres bétons", "abrege": "SUC", "designation": "66"}` | types_desordre.RefTypeDesordre:66 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:67", "categorie_id": "RefCategorieDesordre:6", "libelle": "Dysfonctionnement d’ouvrage hydraulique", "abrege": "DOH", "designation": "67"}` | types_desordre.RefTypeDesordre:67 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:68", "categorie_id": "RefCategorieDesordre:6", "libelle": "Géométrie de la digue non adaptée", "abrege": "GDA", "designation": "68"}` | types_desordre.RefTypeDesordre:68 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:69", "categorie_id": "RefCategorieDesordre:5", "libelle": "Occupation sauvage de l’ouvrage", "abrege": "OSO", "designation": "69"}` | types_desordre.RefTypeDesordre:69 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:7", "categorie_id": "RefCategorieDesordre:3", "libelle": "Débouché de TERrier ou galerie d'animaux fouisseurs", "abrege": "TRR", "designation": "7"}` | types_desordre.RefTypeDesordre:7 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:70", "categorie_id": "RefCategorieDesordre:5", "libelle": "Végétation invasive", "abrege": "VEI", "designation": "70"}` | types_desordre.RefTypeDesordre:70 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:71", "categorie_id": "RefCategorieDesordre:1", "libelle": "Détérioration/dégradation de surface (trous, bauges etc.)", "abrege": "DTS", "designation": "71"}` | types_desordre.RefTypeDesordre:71 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:72", "categorie_id": "RefCategorieDesordre:7", "libelle": "Anomalie sur Grillage Anti-fouisseur", "abrege": "AGA", "designation": "72"}` | types_desordre.RefTypeDesordre:72 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:73", "categorie_id": "RefCategorieDesordre:5", "libelle": "Défaut sur batardeau et/ou glissière (manquant, dégradé, cassé etc.)", "abrege": "DFB", "designation": "73"}` | types_desordre.RefTypeDesordre:73 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:8", "categorie_id": "RefCategorieDesordre:3", "libelle": "Présence de Végétation dangereuse (arbustive et/ou arborescente, ou de souches) ", "abrege": "VED", "designation": "8"}` | types_desordre.RefTypeDesordre:8 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:9", "categorie_id": "RefCategorieDesordre:6", "libelle": "Dépression, étang, zone d'emprunt (au delà du pied de digue)", "abrege": "DEP", "designation": "9"}` | types_desordre.RefTypeDesordre:9 | Continuité. |
| types_desordre | `{"id": "RefTypeDesordre:99", "categorie_id": "RefCategorieDesordre:6", "libelle": "Indéfini", "abrege": "IND", "designation": "99"}` | types_desordre.RefTypeDesordre:99 | Continuité. |
| types_equipement_mesure | `{"id": "AUT", "code": "autre", "abrege": "AUT", "libelle": "Autre équipement de mesure"}` | types_equipement_mesure.AUT | Continuité. |
| types_equipement_mesure | `{"id": "ECH", "code": "echelle_limnimetrique", "abrege": "ECH", "libelle": "Échelle limnimétrique"}` | types_equipement_mesure.ECH | Continuité. |
| types_equipement_mesure | `{"id": "IND", "code": "indefini", "abrege": "IND", "libelle": "Équipement de mesure indéfini"}` | types_equipement_mesure.IND | Continuité. |
| types_equipement_mesure | `{"id": "PIE", "code": "piezometre", "abrege": "PIE", "libelle": "Piézomètre"}` | types_equipement_mesure.PIE | Continuité. |
| types_equipement_mesure | `{"id": "RDN", "code": "repere_nivellement", "abrege": "RDN", "libelle": "Repère de nivellement"}` | types_equipement_mesure.RDN | Continuité. |
| types_equipement_mesure | `{"id": "STA", "code": "station_mesure", "abrege": "STA", "libelle": "Station de mesure"}` | types_equipement_mesure.STA | Continuité. |
| types_mobilier | `{"id": "AUT", "code": "autre", "abrege": "AUT", "libelle": "Autre mobilier"}` | types_ouvrage_particulier.RefOuvrageParticulier:99 | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "BAR", "code": "barriere_chaine", "abrege": "BAR", "libelle": "Barrière / chaîne"}` | types_ouvrage_particulier.BAR | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "BOR", "code": "borne_voirie", "abrege": "BOR", "libelle": "Borne de voirie"}` | types_ouvrage_particulier.BOR | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "CLO", "code": "cloture", "abrege": "CLO", "libelle": "Clôture"}` | types_ouvrage_particulier.RefOuvrageParticulier:6 | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "IND", "code": "indefini", "abrege": "IND", "libelle": "Mobilier indéfini"}` | types_ouvrage_particulier.RefOuvrageParticulier:99 | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "MOU", "code": "monument", "abrege": "MOU", "libelle": "Monument"}` | types_ouvrage_particulier.RefOuvrageParticulier:2 | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "MRE", "code": "mobilier_recreatif", "abrege": "MRE", "libelle": "Mobilier récréatif"}` | types_ouvrage_particulier.RefOuvrageParticulier:20 | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "OBS", "code": "obstruction_passage", "abrege": "OBS", "libelle": "Ouvrage d’obstruction du passage"}` | types_ouvrage_particulier.OBS | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "PAN", "code": "panneau", "abrege": "PAN", "libelle": "Panneau"}` | types_ouvrage_particulier.RefOuvrageParticulier:8 | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "PON", "code": "ponton", "abrege": "PON", "libelle": "Ponton"}` | types_ouvrage_particulier.RefOuvrageParticulier:7 | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "POR", "code": "portail", "abrege": "POR", "libelle": "Portail"}` | types_ouvrage_particulier.POR | Conserver la classe et la famille d’origine. |
| types_mobilier | `{"id": "SOB", "code": "socle", "abrege": "SOB", "libelle": "Socle"}` | types_ouvrage_particulier.RefOuvrageParticulier:14 | Conserver la classe et la famille d’origine. |
| types_ouvrage_hydraulique | `{"id": "AUT", "code": "autre", "abrege": "AUT", "libelle": "Autre ouvrage hydraulique"}` | types_ouvrage_hydraulique.IND | Candidat générique, revoir l’occurrence avant affectation. |
| types_ouvrage_hydraulique | `{"id": "BBN", "code": "barbacane", "abrege": "BBN", "libelle": "Barbacane"}` | types_ouvrage_hydraulique.BBN | Continuité. |
| types_ouvrage_hydraulique | `{"id": "CLA", "code": "clapet", "abrege": "CLA", "libelle": "Clapet"}` | types_ouvrage_hydraulique.CLA | Continuité. |
| types_ouvrage_hydraulique | `{"id": "DEV", "code": "deversoir", "abrege": "DEV", "libelle": "Déversoir"}` | types_ouvrage_hydraulique.DEV | Continuité. |
| types_ouvrage_hydraulique | `{"id": "DVS", "code": "deversoir_securite", "abrege": "DVS", "libelle": "Déversoir de sécurité"}` | types_ouvrage_hydraulique.DEV | Conserver la qualification de sécurité. |
| types_ouvrage_hydraulique | `{"id": "EXR", "code": "exutoire", "abrege": "EXR", "libelle": "Exutoire"}` | types_ouvrage_hydraulique.EXR | Continuité. |
| types_ouvrage_hydraulique | `{"id": "FOD", "code": "fosse_decantation", "abrege": "FOD", "libelle": "Fosse de décantation"}` | types_ouvrage_hydraulique.FOD | Continuité. |
| types_ouvrage_hydraulique | `{"id": "IND", "code": "indefini", "abrege": "IND", "libelle": "Ouvrage hydraulique indéfini"}` | types_ouvrage_hydraulique.IND | Continuité. |
| types_ouvrage_hydraulique | `{"id": "OUVRAGE_HYDRAULIQUE", "code": "ouvrage_hydraulique", "abrege": "OHY", "libelle": "Ouvrage hydraulique"}` | types_ouvrage_hydraulique.IND | Candidat générique, revoir l’occurrence avant affectation. |
| types_ouvrage_hydraulique | `{"id": "PAF", "code": "porte_a_flot", "abrege": "PAF", "libelle": "Porte à flot"}` | types_ouvrage_hydraulique.PAF | Continuité. |
| types_ouvrage_hydraulique | `{"id": "PAS", "code": "passe_poissons", "abrege": "PAS", "libelle": "Passe à poissons"}` | types_ouvrage_hydraulique.PAS | Continuité. |
| types_ouvrage_hydraulique | `{"id": "PDL", "code": "plage_depot_lit", "abrege": "PDL", "libelle": "Plage de dépôt"}` | types_ouvrage_hydraulique.PDL | Continuité. |
| types_ouvrage_hydraulique | `{"id": "POS", "code": "poste_refoulement", "abrege": "POS", "libelle": "Poste de refoulement"}` | types_ouvrage_hydraulique.POS | Continuité. |
| types_ouvrage_hydraulique | `{"id": "PRISE_D_EAU", "code": "prise_d_eau", "abrege": "PDE", "libelle": "Prise d'eau"}` | types_ouvrage_hydraulique.PRISE_D_EAU | Continuité. |
| types_ouvrage_hydraulique | `{"id": "SIH", "code": "siphon", "abrege": "SIH", "libelle": "Siphon"}` | types_ouvrage_hydraulique.SIH | Continuité. |
| types_ouvrage_hydraulique | `{"id": "SLT", "code": "seuil_lit", "abrege": "SLT", "libelle": "Seuil de lit"}` | types_ouvrage_hydraulique.SLT | Continuité. |
| types_ouvrage_hydraulique | `{"id": "STP", "code": "station_pompage", "abrege": "STP", "libelle": "Station de pompage"}` | types_ouvrage_hydraulique.STP | Continuité. |
| types_ouvrage_hydraulique | `{"id": "TTB", "code": "tete_buse", "abrege": "TTB", "libelle": "Tête de buse"}` | types_ouvrage_hydraulique.TTB | Continuité. |
| types_ouvrage_hydraulique | `{"id": "TVI", "code": "tour_vidange", "abrege": "TVI", "libelle": "Tour de vidange"}` | types_ouvrage_hydraulique.TVI | Continuité. |
| types_ouvrage_hydraulique | `{"id": "VAN", "code": "vanne", "abrege": "VAN", "libelle": "Vanne"}` | types_ouvrage_hydraulique.VAN | Continuité. |
| types_ouvrage_hydraulique | `{"id": "VBT", "code": "ouverture_batardable", "abrege": "VBT", "libelle": "Ouverture batardable"}` | types_ouvrage_hydraulique.VBT | Continuité. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:10", "code": "OUI", "libelle": "Ouvrage indéfini", "designation": "10"}` | types_ouvrage_particulier.RefOuvrageParticulier:99 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:11", "code": "MOU", "libelle": "Monument (calvaire, monument aux morts, statue, ...)", "designation": "11"}` | types_ouvrage_particulier.RefOuvrageParticulier:2 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:12", "code": "BOK", "libelle": "Borne PK", "designation": "12"}` | types_ouvrage_particulier.RefOuvrageParticulier:12 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:14", "code": "SOB", "libelle": "Socle en béton", "designation": "14"}` | types_ouvrage_particulier.RefOuvrageParticulier:14 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:15", "code": "BRE", "libelle": "Borne réseau d'eau", "designation": "15"}` | types_ouvrage_particulier.RefOuvrageParticulier:15 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:17", "code": "PAS", "libelle": "Passe à poissons", "designation": "17"}` | types_ouvrage_hydraulique.PAS | Passe à poissons. Examiner la fiche et ses liens. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:19", "code": "OUA", "libelle": "Ouvrage d'alimentation de CIC", "designation": "19"}` | — | Hors liste. Sens de CIC et destination en migration inconnus. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:2", "code": "BAT", "libelle": "Bâtiment encastré ou très proche de la digue", "designation": "2"}` | types_ouvrage_particulier.RefOuvrageParticulier:2 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:20", "code": "MRE", "libelle": "Mobilier à usage récréatif", "designation": "20"}` | types_ouvrage_particulier.RefOuvrageParticulier:20 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:21", "code": "PAA", "libelle": "Panneau d'alerte", "designation": "21"}` | types_ouvrage_particulier.RefOuvrageParticulier:8 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:3", "code": "ESC", "libelle": "Escalier", "designation": "3"}` | types_cheminement.ESC | Examiner la fiche et ses liens entrants. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:4", "code": "CAV", "libelle": "Cave encastrée dans la digue", "designation": "4"}` | types_ouvrage_particulier.RefOuvrageParticulier:2 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:6", "code": "CLO", "libelle": "Clôture privée (mur barbelé, grillage) encastrée dans la digue", "designation": "6"}` | types_ouvrage_particulier.RefOuvrageParticulier:6 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:7", "code": "PON", "libelle": "Ponton pour embarcation", "designation": "7"}` | types_ouvrage_particulier.RefOuvrageParticulier:7 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:8", "code": "PAN", "libelle": "Panneau d'information divers (EDF...)", "designation": "8"}` | types_ouvrage_particulier.RefOuvrageParticulier:8 | Conserver la classe et la famille d’origine. |
| types_ouvrage_particulier | `{"id": "RefOuvrageParticulier:99", "code": "IND", "libelle": "Indéfini", "designation": "99"}` | types_ouvrage_particulier.RefOuvrageParticulier:99 | Conserver la classe et la famille d’origine. |
| types_prestations | `{"id": "272003ca-7006-5f4b-b5ac-f6d84281a3e2", "categorie_id": "cf2572fb-9365-5ac5-bdf4-0d66581d9aaa", "code": "CURAGE", "libelle": "Curage", "actif": 1, "modifie_par": null, "date_modification": null}` | types_prestations.272003ca-7006-5f4b-b5ac-f6d84281a3e2 | Continuité. |
| types_prestations | `{"id": "6d6fa494-e36e-5ba5-bc50-dbf256d4fc7d", "categorie_id": "4946680e-3547-5f25-8508-2929a7f7a79e", "code": "ELAGAGE", "libelle": "Élagage", "actif": 1, "modifie_par": null, "date_modification": null}` | types_prestations.6d6fa494-e36e-5ba5-bc50-dbf256d4fc7d | Continuité. |
| types_prestations | `{"id": "aae7d72e-377e-5cd8-a0fb-326d7bd03c5a", "categorie_id": "60410105-fbdd-5890-9d20-a331b4e61e88", "code": "SUIVI", "libelle": "Suivi de milieu", "actif": 1, "modifie_par": null, "date_modification": null}` | types_prestations.aae7d72e-377e-5cd8-a0fb-326d7bd03c5a | Continuité. |
| types_prestations | `{"id": "b6ea0cbd-54ef-5bb8-9cc4-42af05fe876e", "categorie_id": "cf2572fb-9365-5ac5-bdf4-0d66581d9aaa", "code": "FAUCHE", "libelle": "Fauche", "actif": 1, "modifie_par": null, "date_modification": null}` | types_prestations.b6ea0cbd-54ef-5bb8-9cc4-42af05fe876e | Continuité. |
| types_prestations | `{"id": "cf98e704-4949-54b9-aa02-b65b55e8b83d", "categorie_id": "4946680e-3547-5f25-8508-2929a7f7a79e", "code": "EMBACLES", "libelle": "Retrait d’embâcles", "actif": 1, "modifie_par": null, "date_modification": null}` | types_prestations.cf98e704-4949-54b9-aa02-b65b55e8b83d | Continuité. |
| types_prestations | `{"id": "d2fa2842-9125-5f4a-ad3f-0adffead207c", "categorie_id": "60410105-fbdd-5890-9d20-a331b4e61e88", "code": "ETUDE", "libelle": "Étude", "actif": 1, "modifie_par": null, "date_modification": null}` | types_prestations.d2fa2842-9125-5f4a-ad3f-0adffead207c | Continuité. |
| types_prestations | `{"id": "d8737de6-7a5e-5892-afc4-b51f5e882e26", "categorie_id": "cf2572fb-9365-5ac5-bdf4-0d66581d9aaa", "code": "DEBROUSSAILLAGE", "libelle": "Débroussaillage", "actif": 1, "modifie_par": null, "date_modification": null}` | types_prestations.d8737de6-7a5e-5892-afc4-b51f5e882e26 | Continuité. |
| types_prestations | `{"id": "da65d85b-ecf1-5481-bd2a-a47cf9b14544", "categorie_id": "60410105-fbdd-5890-9d20-a331b4e61e88", "code": "RESTAURATION", "libelle": "Restauration écologique", "actif": 1, "modifie_par": null, "date_modification": null}` | types_prestations.da65d85b-ecf1-5481-bd2a-a47cf9b14544 | Continuité. |
| types_prestations | `{"id": "e2659d31-52c3-5f87-884e-56eedd7e1ee9", "categorie_id": "ae1b972a-e127-5216-9660-7c66583eb893", "code": "PLANTATION", "libelle": "Plantation", "actif": 1, "modifie_par": null, "date_modification": null}` | types_prestations.e2659d31-52c3-5f87-884e-56eedd7e1ee9 | Continuité. |
| types_troncon | `{"id": "BERGE", "code": "BERGE", "libelle": "Berge", "designation": null}` | types_partie_physique.BERGE | Continuité. |
| types_troncon | `{"id": "CRETE", "code": "CRETE", "libelle": "Crête", "designation": null}` | types_partie_physique.CRETE | Continuité. |
| types_troncon | `{"id": "FRANC_BORD", "code": "FRANC_BORD", "libelle": "Franc-bord", "designation": null}` | types_partie_physique.FRANC_BORD | Continuité. |
| types_troncon | `{"id": "INDETERMINE", "code": "INDETERMINE", "libelle": "Indéterminé", "designation": null}` | types_partie_physique.INDETERMINE | Continuité. |
| types_troncon | `{"id": "RISBERME", "code": "RISBERME", "libelle": "Risberme", "designation": null}` | types_partie_physique.RISBERME | Continuité. |
| types_troncon | `{"id": "TALUS", "code": "TALUS", "libelle": "Talus", "designation": null}` | types_partie_physique.TALUS | Continuité. |
| types_troncon | `{"id": "TALUS_RISBERME", "code": "TALUS_RISBERME", "libelle": "Talus de risberme", "designation": null}` | — | Classement précis à instruire, conserver le talus de risberme. |
| typologies_troncon | `{"id": "RefTypologieTroncon:1", "designation": "1", "abrege": "TER", "libelle": "Terre"}` | typologies_troncon.RefTypologieTroncon:1 | Continuité. |
| typologies_troncon | `{"id": "RefTypologieTroncon:2", "designation": "2", "abrege": "TEN", "libelle": "Terre – enrochement"}` | typologies_troncon.RefTypologieTroncon:2 | Continuité. |
| typologies_troncon | `{"id": "RefTypologieTroncon:3", "designation": "3", "abrege": "PAL", "libelle": "Palplanche"}` | typologies_troncon.RefTypologieTroncon:3 | Continuité. |
| typologies_troncon | `{"id": "RefTypologieTroncon:4", "designation": "4", "abrege": "GCI", "libelle": "Génie-Civil"}` | typologies_troncon.RefTypologieTroncon:4 | Continuité. |
| typologies_troncon | `{"id": "RefTypologieTroncon:99", "designation": "99", "abrege": "AUT", "libelle": "Autre"}` | typologies_troncon.RefTypologieTroncon:99 | Continuité. |
| urgences | `{"id": "RefUrgence:1", "libelle": "Faible", "abrege": "0", "designation": "1"}` | urgences.RefUrgence:1 | Continuité. |
| urgences | `{"id": "RefUrgence:3", "libelle": "Intermédiaire", "abrege": "2", "designation": "3"}` | urgences.RefUrgence:3 | Continuité. |
| urgences | `{"id": "RefUrgence:4", "libelle": "Élevée", "abrege": "3", "designation": "4"}` | urgences.RefUrgence:4 | Continuité. |
| urgences | `{"id": "RefUrgence:99", "libelle": "Indéfini", "abrege": "IND", "designation": "99"}` | urgences.RefUrgence:99 | Continuité. |
