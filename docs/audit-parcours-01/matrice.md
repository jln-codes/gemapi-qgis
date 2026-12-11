# Matrice complète des opérations et points d’entrée

Annexe de [GEMAPI-PARCOURS-01](../GEMAPI-PARCOURS-01.md). 156 parcours documentés. Les lignes décrivent le code et la configuration livrée ; seules les opérations identifiées dans le rapport Windows ont été exécutées. Les modes et garanties ci-dessous ne valent pas une requalification de toutes les écritures.

| Identifiant | Famille | Opération | Point d’entrée | Interface | Nature |
|---|---|---|---|---|---|
| [P001](#p001) | Système d’endiguement | Consulter | Panneau des couches → table attributaire / liste des entités | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P002](#p002) | Digue | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P003](#p003) | Tronçon virtuel | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P004](#p004) | Aménagement hydraulique | Consulter | Panneau des couches → table attributaire / liste des entités | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P005](#p005) | Section AH | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P006](#p006) | Ouvrage constitutif AH | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P007](#p007) | Stockage AH | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P008](#p008) | Site terrestre | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P009](#p009) | Cours d’eau | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P010](#p010) | Partie physique | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P011](#p011) | Structure constitutive | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P012](#p012) | Ouvrage hydraulique secondaire | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P013](#p013) | Ouvrage particulier | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P014](#p014) | Équipement de mesure | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P015](#p015) | Cheminement | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P016](#p016) | Végétation | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P017](#p017) | Prestation | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P018](#p018) | Désordre | Consulter | Panneau des couches → table attributaire / liste des entités ; identification sur carte | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P019](#p019) | Observation / visite | Consulter | Panneau des couches → table attributaire / liste des entités | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P020](#p020) | Photographie | Consulter | Panneau des couches → table attributaire / liste des entités | QgsDualView / QgsAttributeDialog enrichi | Natif enrichi |
| [P021](#p021) | Système d’endiguement | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif sans géométrie | Natif enrichi |
| [P022](#p022) | Système d’endiguement | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P023](#p023) | Système d’endiguement | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P024](#p024) | Digue | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P025](#p025) | Digue | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P026](#p026) | Digue | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P027](#p027) | Digue | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P028](#p028) | Aménagement hydraulique | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif sans géométrie | Natif enrichi |
| [P029](#p029) | Aménagement hydraulique | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P030](#p030) | Aménagement hydraulique | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P031](#p031) | Section AH | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P032](#p032) | Section AH | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P033](#p033) | Section AH | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P034](#p034) | Section AH | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P035](#p035) | Ouvrage constitutif AH | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P036](#p036) | Ouvrage constitutif AH | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P037](#p037) | Ouvrage constitutif AH | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P038](#p038) | Ouvrage constitutif AH | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P039](#p039) | Stockage AH | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P040](#p040) | Stockage AH | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P041](#p041) | Stockage AH | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P042](#p042) | Stockage AH | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P043](#p043) | Site terrestre | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P044](#p044) | Site terrestre | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P045](#p045) | Site terrestre | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P046](#p046) | Site terrestre | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P047](#p047) | Cours d’eau | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P048](#p048) | Cours d’eau | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P049](#p049) | Cours d’eau | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P050](#p050) | Cours d’eau | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P051](#p051) | Partie physique | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P052](#p052) | Partie physique | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P053](#p053) | Partie physique | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P054](#p054) | Partie physique | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P055](#p055) | Structure constitutive | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P056](#p056) | Structure constitutive | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P057](#p057) | Structure constitutive | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P058](#p058) | Structure constitutive | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P059](#p059) | Ouvrage hydraulique secondaire | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P060](#p060) | Ouvrage hydraulique secondaire | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P061](#p061) | Ouvrage hydraulique secondaire | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P062](#p062) | Ouvrage hydraulique secondaire | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P063](#p063) | Ouvrage particulier | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P064](#p064) | Ouvrage particulier | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P065](#p065) | Ouvrage particulier | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P066](#p066) | Ouvrage particulier | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P067](#p067) | Équipement de mesure | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P068](#p068) | Équipement de mesure | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P069](#p069) | Équipement de mesure | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P070](#p070) | Équipement de mesure | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P071](#p071) | Cheminement | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P072](#p072) | Cheminement | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P073](#p073) | Cheminement | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P074](#p074) | Cheminement | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P075](#p075) | Végétation | Créer | Couche métier → édition native → ajouter une entité | Formulaire natif et outil QGIS de numérisation | Natif enrichi |
| [P076](#p076) | Végétation | Modifier les attributs | Table / liste des entités / fiche native | QgsAttributeForm | Natif enrichi |
| [P077](#p077) | Végétation | Modifier la géométrie | Couche géométrique → outils natifs de sommets/numérisation | Canevas QGIS | Natif |
| [P078](#p078) | Végétation | Supprimer | Sélection dans la couche → supprimer en édition native | QGIS natif | Natif |
| [P079](#p079) | Digue | Modifier le rattachement | Champ parent de la fiche native | QgsAttributeForm | Natif enrichi |
| [P080](#p080) | Digue | Créer depuis le parent direct | Fiche Système d’endiguement → Relations → famille → Créer depuis cette fiche… | LinearDialog | Personnalisé |
| [P081](#p081) | Section AH | Modifier le rattachement | Champ parent de la fiche native | QgsAttributeForm | Natif enrichi |
| [P082](#p082) | Section AH | Créer depuis le parent direct | Fiche Aménagement hydraulique → Relations → famille → Créer depuis cette fiche… | LinearDialog | Personnalisé |
| [P083](#p083) | Ouvrage constitutif AH | Modifier le rattachement | Champ parent de la fiche native | QgsAttributeForm | Natif enrichi |
| [P084](#p084) | Ouvrage constitutif AH | Créer depuis le parent direct | Fiche Aménagement hydraulique → Relations → famille → Créer depuis cette fiche… | Capture partagée puis formulaire natif | Personnalisé |
| [P085](#p085) | Stockage AH | Modifier le rattachement | Champ parent de la fiche native | QgsAttributeForm | Natif enrichi |
| [P086](#p086) | Stockage AH | Créer depuis le parent direct | Fiche Aménagement hydraulique → Relations → famille → Créer depuis cette fiche… | Capture partagée puis formulaire natif | Personnalisé |
| [P087](#p087) | Partie physique | Transférer / modifier le rattachement | Fiche native → Transférer vers un autre patrimoine… | ReparentDialog | Personnalisé |
| [P088](#p088) | Partie physique | Créer depuis le parent direct | Fiche Digue, Ouvrage constitutif AH, Section AH → Relations → famille → Créer depuis cette fiche… | LinkedDialog | Personnalisé |
| [P089](#p089) | Structure constitutive | Transférer / modifier le rattachement | Fiche native → Transférer vers un autre patrimoine… | ReparentDialog | Personnalisé |
| [P090](#p090) | Structure constitutive | Créer depuis le parent direct | Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH → Relations → famille → Créer depuis cette fiche… | LinkedDialog | Personnalisé |
| [P091](#p091) | Ouvrage hydraulique secondaire | Transférer / modifier le rattachement | Fiche native → Transférer vers un autre patrimoine… | ReparentDialog | Personnalisé |
| [P092](#p092) | Ouvrage hydraulique secondaire | Créer depuis le parent direct | Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH → Relations → famille → Créer depuis cette fiche… | LinkedDialog | Personnalisé |
| [P093](#p093) | Ouvrage particulier | Transférer / modifier le rattachement | Fiche native → Transférer vers un autre patrimoine… | ReparentDialog | Personnalisé |
| [P094](#p094) | Ouvrage particulier | Créer depuis le parent direct | Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH, Site terrestre → Relations → famille → Créer depuis cette fiche… | LinkedDialog | Personnalisé |
| [P095](#p095) | Équipement de mesure | Transférer / modifier le rattachement | Fiche native → Transférer vers un autre patrimoine… | ReparentDialog | Personnalisé |
| [P096](#p096) | Équipement de mesure | Créer depuis le parent direct | Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH → Relations → famille → Créer depuis cette fiche… | LinkedDialog | Personnalisé |
| [P097](#p097) | Cheminement | Transférer / modifier le rattachement | Fiche native → Transférer vers un autre patrimoine… | ReparentDialog | Personnalisé |
| [P098](#p098) | Cheminement | Créer depuis le parent direct | Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH, Site terrestre → Relations → famille → Créer depuis cette fiche… | LinkedDialog | Personnalisé |
| [P099](#p099) | Végétation | Transférer / modifier le rattachement | Fiche native → Transférer vers un autre patrimoine… | ReparentDialog | Personnalisé |
| [P100](#p100) | Végétation | Créer depuis le parent direct | Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH, Site terrestre → Relations → famille → Créer depuis cette fiche… | LinkedDialog | Personnalisé |
| [P101](#p101) | Partie physique | Créer / modifier / supprimer (éditeur alternatif) | Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité | LinkedDialog | Personnalisé |
| [P102](#p102) | Structure constitutive | Créer / modifier / supprimer (éditeur alternatif) | Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité | LinkedDialog | Personnalisé |
| [P103](#p103) | Ouvrage hydraulique secondaire | Créer / modifier / supprimer (éditeur alternatif) | Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité | LinkedDialog | Personnalisé |
| [P104](#p104) | Ouvrage particulier | Créer / modifier / supprimer (éditeur alternatif) | Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité | LinkedDialog | Personnalisé |
| [P105](#p105) | Équipement de mesure | Créer / modifier / supprimer (éditeur alternatif) | Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité | LinkedDialog | Personnalisé |
| [P106](#p106) | Cheminement | Créer / modifier / supprimer (éditeur alternatif) | Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité | LinkedDialog | Personnalisé |
| [P107](#p107) | Végétation | Créer / modifier / supprimer (éditeur alternatif) | Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité | LinkedDialog | Personnalisé |
| [P108](#p108) | Digue | Créer / modifier / supprimer (éditeur alternatif) | Actions Modifier/Supprimer ; menu Créer une digue ou AH → Créer une section manuelle | LinearDialog / confirmation | Personnalisé |
| [P109](#p109) | Section AH | Créer / modifier / supprimer (éditeur alternatif) | Actions Modifier/Supprimer ; menu Créer une digue ou AH → Créer une section manuelle | LinearDialog / confirmation | Personnalisé |
| [P110](#p110) | Tronçon virtuel | Créer / modifier / supprimer / éditer le tracé | Digue ou tronçon → Éditer le tracé et les tronçons virtuels… ; Digue → Relations → créer un tronçon | SectorDialog | Personnalisé |
| [P111](#p111) | Système d’endiguement | Consulter une composante | Synthèse → lien dans le tableau | QgsAttributeDialog modal | Personnalisé |
| [P112](#p112) | Aménagement hydraulique | Consulter une composante | Synthèse → lien dans le tableau | QgsAttributeDialog modal | Personnalisé |
| [P113](#p113) | Système d’endiguement | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P114](#p114) | Digue | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P115](#p115) | Aménagement hydraulique | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P116](#p116) | Section AH | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P117](#p117) | Ouvrage constitutif AH | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P118](#p118) | Stockage AH | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P119](#p119) | Site terrestre | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P120](#p120) | Partie physique | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P121](#p121) | Structure constitutive | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P122](#p122) | Ouvrage hydraulique secondaire | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P123](#p123) | Ouvrage particulier | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P124](#p124) | Équipement de mesure | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P125](#p125) | Cheminement | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P126](#p126) | Végétation | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P127](#p127) | Désordre | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P128](#p128) | Observation / visite | Consulter un enfant | Onglet Relations → famille → Ouvrir la fiche / double-clic | QgsAttributeDialog ; exception prestation : CreationDialog | Personnalisé |
| [P129](#p129) | Digue | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P130](#p130) | Section AH | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P131](#p131) | Ouvrage constitutif AH | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P132](#p132) | Stockage AH | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P133](#p133) | Partie physique | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P134](#p134) | Structure constitutive | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P135](#p135) | Ouvrage hydraulique secondaire | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P136](#p136) | Ouvrage particulier | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P137](#p137) | Équipement de mesure | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P138](#p138) | Cheminement | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P139](#p139) | Végétation | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P140](#p140) | Désordre | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P141](#p141) | Observation / visite | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P142](#p142) | Photographie | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P143](#p143) | Prestation | Consulter un ancêtre | Contexte patrimonial → lien parent / racine | QgsAttributeDialog indépendant | Personnalisé |
| [P144](#p144) | Prestation | Créer | Accueil → Créer une prestation ; gestion → Nouvelle ; assistant → brouillon | CreationDialog | Personnalisé |
| [P145](#p145) | Prestation | Modifier / changer de parent / géométrie | Gérer les prestations → ouvrir ; action Modifier cette prestation sur les trois couches géométriques | CreationDialog en mode edit | Personnalisé |
| [P146](#p146) | Prestation | Supprimer | Gérer les prestations → Supprimer | ManageDialog et confirmation | Personnalisé |
| [P147](#p147) | Désordre | Créer | Surveillance → Signaler un désordre | SurveillanceDialog | Personnalisé |
| [P148](#p148) | Désordre | Modifier / changer de parent | Surveillance → Modifier la fiche ; action enregistrée ; bouton de la fiche native | SurveillanceDialog | Personnalisé |
| [P149](#p149) | Désordre | Créer / modifier / supprimer (natif) | Couche / table / fiche → crayon | QgsAttributeForm et transaction native | Natif enrichi |
| [P150](#p150) | Observation / visite | Créer | Surveillance → Ajouter une observation / Consigner une visite | SurveillanceDialog | Personnalisé |
| [P151](#p151) | Observation / visite | Modifier / changer de parent | Surveillance → Modifier la fiche ; action enregistrée ; bouton de la fiche native | SurveillanceDialog | Personnalisé |
| [P152](#p152) | Observation / visite | Créer / modifier / supprimer (natif) | Couche / table / fiche → crayon | QgsAttributeForm et transaction native | Natif enrichi |
| [P153](#p153) | Désordre | Consulter l’historique | Fiche → Historique ; Surveillance → Fiche, historique et galerie ; éditeur → Historique enregistré | QTextBrowser partagé | Personnalisé |
| [P154](#p154) | Photographie | Ajouter plusieurs photographies | Observation Surveillance → Photographies à ajouter ; observation initiale d’un signalement ; Relations observation → Créer | PendingPhotos dans SurveillanceDialog | Personnalisé |
| [P155](#p155) | Photographie | Modifier les métadonnées / supprimer | Galerie → Ouvrir la fiche photographique ; Relations → photo ; table Photos → édition native | QgsAttributeForm photo | Natif enrichi |
| [P156](#p156) | Photographie | Consulter une image | Galerie → miniature | Visionneuse photo_gallery | Personnalisé |

## P001

**Système d’endiguement — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P002

**Digue — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P003

**Tronçon virtuel — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Lecture seule
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Vue du segment calculé ; utiliser l’éditeur de tronçons pour écrire.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P004

**Aménagement hydraulique — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P005

**Section AH — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P006

**Ouvrage constitutif AH — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P007

**Stockage AH — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P008

**Site terrestre — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P009

**Cours d’eau — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P010

**Partie physique — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Catalogue sans filtre pour toutes les géométries ; couche cartographique pour les objets de sa dimension.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P011

**Structure constitutive — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Catalogue sans filtre pour toutes les géométries ; couche cartographique pour les objets de sa dimension.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P012

**Ouvrage hydraulique secondaire — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Catalogue sans filtre pour toutes les géométries ; couche cartographique pour les objets de sa dimension.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P013

**Ouvrage particulier — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Catalogue sans filtre pour toutes les géométries ; couche cartographique pour les objets de sa dimension.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P014

**Équipement de mesure — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Catalogue sans filtre pour toutes les géométries ; couche cartographique pour les objets de sa dimension.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P015

**Cheminement — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Catalogue sans filtre pour toutes les géométries ; couche cartographique pour les objets de sa dimension.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P016

**Végétation — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Catalogue sans filtre pour toutes les géométries ; couche cartographique pour les objets de sa dimension.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P017

**Prestation — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Lecture seule
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : 4 vues harmonisées, catalogue et trois géométries.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P018

**Désordre — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités ; identification sur carte
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Catalogue sans filtre pour toutes les géométries ; couche cartographique pour les objets de sa dimension.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P019

**Observation / visite — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P020

**Photographie — Consulter**

- **Entrée** : Panneau des couches → table attributaire / liste des entités
- **Interface** : QgsDualView / QgsAttributeDialog enrichi
- **Étapes** : Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.
- **Fenêtres** : Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.
- **Mode** : Consultation ; édition seulement si la session native est ouverte
- **Validation** : Aucune écriture en consultation.
- **Autres entrées** : Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.
- **Différences** : Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[FormsPresentation.present](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L436) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P021

**Système d’endiguement — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif sans géométrie
- **Étapes** : Activer le crayon → ajouter une ligne → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de parent : cette famille est racine.
- **Différences** : Les contraintes propres à la famille restent applicables.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P022

**Système d’endiguement — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Même formulaire depuis les liens de consultation.
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P023

**Système d’endiguement — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de suppression spécialisée inventoriée.
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P024

**Digue — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Les contraintes propres à la famille restent applicables.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P025

**Digue — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Action Modifier la digue/section
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P026

**Digue — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Éditeurs de tracé pour digue/section
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P027

**Digue — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Action Supprimer la digue/section
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P028

**Aménagement hydraulique — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif sans géométrie
- **Étapes** : Activer le crayon → ajouter une ligne → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de parent : cette famille est racine.
- **Différences** : Les contraintes propres à la famille restent applicables.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P029

**Aménagement hydraulique — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Même formulaire depuis les liens de consultation.
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P030

**Aménagement hydraulique — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de suppression spécialisée inventoriée.
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P031

**Section AH — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Les contraintes propres à la famille restent applicables.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P032

**Section AH — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Action Modifier la digue/section
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P033

**Section AH — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Éditeurs de tracé pour digue/section
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P034

**Section AH — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Action Supprimer la digue/section
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P035

**Ouvrage constitutif AH — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Les contraintes propres à la famille restent applicables.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P036

**Ouvrage constitutif AH — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Même formulaire depuis les liens de consultation.
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P037

**Ouvrage constitutif AH — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Capture lors de la création depuis AH.
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P038

**Ouvrage constitutif AH — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de suppression spécialisée inventoriée.
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P039

**Stockage AH — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Les contraintes propres à la famille restent applicables.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P040

**Stockage AH — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Même formulaire depuis les liens de consultation.
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P041

**Stockage AH — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Capture lors de la création depuis AH.
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P042

**Stockage AH — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de suppression spécialisée inventoriée.
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P043

**Site terrestre — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de parent : cette famille est racine.
- **Différences** : Les contraintes propres à la famille restent applicables.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P044

**Site terrestre — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Même formulaire depuis les liens de consultation.
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P045

**Site terrestre — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Capture lors de la création depuis AH.
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P046

**Site terrestre — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de suppression spécialisée inventoriée.
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P047

**Cours d’eau — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de parent : cette famille est racine.
- **Différences** : Les contraintes propres à la famille restent applicables.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P048

**Cours d’eau — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Même formulaire depuis les liens de consultation.
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P049

**Cours d’eau — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Capture lors de la création depuis AH.
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P050

**Cours d’eau — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Pas de suppression spécialisée inventoriée.
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P051

**Partie physique — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Le parent est obligatoire pour les descendants. Le sélecteur générique évite les FK alternatives.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P052

**Partie physique — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Dialogue Objet lié
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P053

**Partie physique — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Redessiner dans Objet lié
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P054

**Partie physique — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Supprimer dans Objet lié
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P055

**Structure constitutive — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Le parent est obligatoire pour les descendants. Le sélecteur générique évite les FK alternatives.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P056

**Structure constitutive — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Dialogue Objet lié
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P057

**Structure constitutive — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Redessiner dans Objet lié
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P058

**Structure constitutive — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Supprimer dans Objet lié
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P059

**Ouvrage hydraulique secondaire — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Le parent est obligatoire pour les descendants. Le sélecteur générique évite les FK alternatives.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P060

**Ouvrage hydraulique secondaire — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Dialogue Objet lié
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P061

**Ouvrage hydraulique secondaire — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Redessiner dans Objet lié
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P062

**Ouvrage hydraulique secondaire — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Supprimer dans Objet lié
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P063

**Ouvrage particulier — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Le parent est obligatoire pour les descendants. Le sélecteur générique évite les FK alternatives.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P064

**Ouvrage particulier — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Dialogue Objet lié
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P065

**Ouvrage particulier — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Redessiner dans Objet lié
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P066

**Ouvrage particulier — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Supprimer dans Objet lié
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P067

**Équipement de mesure — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Le parent est obligatoire pour les descendants. Le sélecteur générique évite les FK alternatives.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P068

**Équipement de mesure — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Dialogue Objet lié
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P069

**Équipement de mesure — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Redessiner dans Objet lié
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P070

**Équipement de mesure — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Supprimer dans Objet lié
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P071

**Cheminement — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Le parent est obligatoire pour les descendants. Le sélecteur générique évite les FK alternatives.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P072

**Cheminement — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Dialogue Objet lié
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P073

**Cheminement — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Redessiner dans Objet lié
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P074

**Cheminement — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Supprimer dans Objet lié
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P075

**Végétation — Créer**

- **Entrée** : Couche métier → édition native → ajouter une entité
- **Interface** : Formulaire natif et outil QGIS de numérisation
- **Étapes** : Activer le crayon → dessiner sur la couche de la bonne dimension → renseigner → valider la fiche → enregistrer la session.
- **Fenêtres** : Une fiche temporaire ; aucun parcours préalable depuis une racine.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Créer depuis le parent direct
- **Différences** : Le parent est obligatoire pour les descendants. Le sélecteur générique évite les FK alternatives.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing._begin](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L93) ; [ParentWrapper](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L255)

## P076

**Végétation — Modifier les attributs**

- **Entrée** : Table / liste des entités / fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.
- **Fenêtres** : La liste native permet de changer d’objet sans empiler des fiches.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Dialogue Objet lié
- **Différences** : Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[ParentSelector.update_enabled](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L120) ; [NativeEditing._before_commit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L120)

## P077

**Végétation — Modifier la géométrie**

- **Entrée** : Couche géométrique → outils natifs de sommets/numérisation
- **Interface** : Canevas QGIS
- **Étapes** : Ouvrir une session → modifier la géométrie typée → enregistrer la session.
- **Fenêtres** : Pas de nouveau formulaire obligatoire.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Redessiner dans Objet lié
- **Différences** : Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [GeometryCapture](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/digitize.py#L325)

## P078

**Végétation — Supprimer**

- **Entrée** : Sélection dans la couche → supprimer en édition native
- **Interface** : QGIS natif
- **Étapes** : Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.
- **Fenêtres** : Messages natifs de confirmation/erreur selon le parcours.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Supprimer dans Objet lié
- **Différences** : Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.
- **Mécanisme** : Natif
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [transaction](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/spatialite.py#L86)

## P079

**Digue — Modifier le rattachement**

- **Entrée** : Champ parent de la fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Édition native → choisir le SE ou l’AH compatible → valider et enregistrer.
- **Fenêtres** : Même fiche.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : LinearDialog pour digue/section ; pas de transfert générique des composantes dans ReparentDialog.
- **Différences** : Le transfert confirmé des sept familles secondaires ne couvre pas automatiquement les composantes structurantes.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56) ; [LinearDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linear_dialog.py#L116)

## P080

**Digue — Créer depuis le parent direct**

- **Entrée** : Fiche Système d’endiguement → Relations → famille → Créer depuis cette fiche…
- **Interface** : LinearDialog
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P081

**Section AH — Modifier le rattachement**

- **Entrée** : Champ parent de la fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Édition native → choisir le SE ou l’AH compatible → valider et enregistrer.
- **Fenêtres** : Même fiche.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : LinearDialog pour digue/section ; pas de transfert générique des composantes dans ReparentDialog.
- **Différences** : Le transfert confirmé des sept familles secondaires ne couvre pas automatiquement les composantes structurantes.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56) ; [LinearDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linear_dialog.py#L116)

## P082

**Section AH — Créer depuis le parent direct**

- **Entrée** : Fiche Aménagement hydraulique → Relations → famille → Créer depuis cette fiche…
- **Interface** : LinearDialog
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P083

**Ouvrage constitutif AH — Modifier le rattachement**

- **Entrée** : Champ parent de la fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Édition native → choisir le SE ou l’AH compatible → valider et enregistrer.
- **Fenêtres** : Même fiche.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : LinearDialog pour digue/section ; pas de transfert générique des composantes dans ReparentDialog.
- **Différences** : Le transfert confirmé des sept familles secondaires ne couvre pas automatiquement les composantes structurantes.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56) ; [LinearDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linear_dialog.py#L116)

## P084

**Ouvrage constitutif AH — Créer depuis le parent direct**

- **Entrée** : Fiche Aménagement hydraulique → Relations → famille → Créer depuis cette fiche…
- **Interface** : Capture partagée puis formulaire natif
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture native assistée
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P085

**Stockage AH — Modifier le rattachement**

- **Entrée** : Champ parent de la fiche native
- **Interface** : QgsAttributeForm
- **Étapes** : Édition native → choisir le SE ou l’AH compatible → valider et enregistrer.
- **Fenêtres** : Même fiche.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : LinearDialog pour digue/section ; pas de transfert générique des composantes dans ReparentDialog.
- **Différences** : Le transfert confirmé des sept familles secondaires ne couvre pas automatiquement les composantes structurantes.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56) ; [LinearDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linear_dialog.py#L116)

## P086

**Stockage AH — Créer depuis le parent direct**

- **Entrée** : Fiche Aménagement hydraulique → Relations → famille → Créer depuis cette fiche…
- **Interface** : Capture partagée puis formulaire natif
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture native assistée
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P087

**Partie physique — Transférer / modifier le rattachement**

- **Entrée** : Fiche native → Transférer vers un autre patrimoine…
- **Interface** : ReparentDialog
- **Étapes** : Fermer la session native → lire le parent actuel et les caractéristiques → choisir famille/objet → confirmer.
- **Fenêtres** : Une fenêtre de confirmation supplémentaire.
- **Mode** : Écriture spécialisée des seules FK
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Toutes les FK sont écrites ensemble par change_parent.
- **Autres entrées** : Même commande depuis LinkedDialog.
- **Différences** : Un seul service de transfert ; conserver identité, géométrie et descendants. Le parent ne peut plus être supprimé pour rendre l’objet autonome en 905.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[ReparentDialog.apply](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/reparent_dialog.py#L172) ; [change_parent](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_objects.py#L91) ; [Details.open_transfer](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L274)

## P088

**Partie physique — Créer depuis le parent direct**

- **Entrée** : Fiche Digue, Ouvrage constitutif AH, Section AH → Relations → famille → Créer depuis cette fiche…
- **Interface** : LinkedDialog
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P089

**Structure constitutive — Transférer / modifier le rattachement**

- **Entrée** : Fiche native → Transférer vers un autre patrimoine…
- **Interface** : ReparentDialog
- **Étapes** : Fermer la session native → lire le parent actuel et les caractéristiques → choisir famille/objet → confirmer.
- **Fenêtres** : Une fenêtre de confirmation supplémentaire.
- **Mode** : Écriture spécialisée des seules FK
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Toutes les FK sont écrites ensemble par change_parent.
- **Autres entrées** : Même commande depuis LinkedDialog.
- **Différences** : Un seul service de transfert ; conserver identité, géométrie et descendants. Le parent ne peut plus être supprimé pour rendre l’objet autonome en 905.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[ReparentDialog.apply](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/reparent_dialog.py#L172) ; [change_parent](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_objects.py#L91) ; [Details.open_transfer](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L274)

## P090

**Structure constitutive — Créer depuis le parent direct**

- **Entrée** : Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH → Relations → famille → Créer depuis cette fiche…
- **Interface** : LinkedDialog
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P091

**Ouvrage hydraulique secondaire — Transférer / modifier le rattachement**

- **Entrée** : Fiche native → Transférer vers un autre patrimoine…
- **Interface** : ReparentDialog
- **Étapes** : Fermer la session native → lire le parent actuel et les caractéristiques → choisir famille/objet → confirmer.
- **Fenêtres** : Une fenêtre de confirmation supplémentaire.
- **Mode** : Écriture spécialisée des seules FK
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Toutes les FK sont écrites ensemble par change_parent.
- **Autres entrées** : Même commande depuis LinkedDialog.
- **Différences** : Un seul service de transfert ; conserver identité, géométrie et descendants. Le parent ne peut plus être supprimé pour rendre l’objet autonome en 905.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[ReparentDialog.apply](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/reparent_dialog.py#L172) ; [change_parent](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_objects.py#L91) ; [Details.open_transfer](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L274)

## P092

**Ouvrage hydraulique secondaire — Créer depuis le parent direct**

- **Entrée** : Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH → Relations → famille → Créer depuis cette fiche…
- **Interface** : LinkedDialog
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P093

**Ouvrage particulier — Transférer / modifier le rattachement**

- **Entrée** : Fiche native → Transférer vers un autre patrimoine…
- **Interface** : ReparentDialog
- **Étapes** : Fermer la session native → lire le parent actuel et les caractéristiques → choisir famille/objet → confirmer.
- **Fenêtres** : Une fenêtre de confirmation supplémentaire.
- **Mode** : Écriture spécialisée des seules FK
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Toutes les FK sont écrites ensemble par change_parent.
- **Autres entrées** : Même commande depuis LinkedDialog.
- **Différences** : Un seul service de transfert ; conserver identité, géométrie et descendants. Le parent ne peut plus être supprimé pour rendre l’objet autonome en 905.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[ReparentDialog.apply](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/reparent_dialog.py#L172) ; [change_parent](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_objects.py#L91) ; [Details.open_transfer](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L274)

## P094

**Ouvrage particulier — Créer depuis le parent direct**

- **Entrée** : Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH, Site terrestre → Relations → famille → Créer depuis cette fiche…
- **Interface** : LinkedDialog
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P095

**Équipement de mesure — Transférer / modifier le rattachement**

- **Entrée** : Fiche native → Transférer vers un autre patrimoine…
- **Interface** : ReparentDialog
- **Étapes** : Fermer la session native → lire le parent actuel et les caractéristiques → choisir famille/objet → confirmer.
- **Fenêtres** : Une fenêtre de confirmation supplémentaire.
- **Mode** : Écriture spécialisée des seules FK
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Toutes les FK sont écrites ensemble par change_parent.
- **Autres entrées** : Même commande depuis LinkedDialog.
- **Différences** : Un seul service de transfert ; conserver identité, géométrie et descendants. Le parent ne peut plus être supprimé pour rendre l’objet autonome en 905.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[ReparentDialog.apply](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/reparent_dialog.py#L172) ; [change_parent](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_objects.py#L91) ; [Details.open_transfer](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L274)

## P096

**Équipement de mesure — Créer depuis le parent direct**

- **Entrée** : Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH → Relations → famille → Créer depuis cette fiche…
- **Interface** : LinkedDialog
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P097

**Cheminement — Transférer / modifier le rattachement**

- **Entrée** : Fiche native → Transférer vers un autre patrimoine…
- **Interface** : ReparentDialog
- **Étapes** : Fermer la session native → lire le parent actuel et les caractéristiques → choisir famille/objet → confirmer.
- **Fenêtres** : Une fenêtre de confirmation supplémentaire.
- **Mode** : Écriture spécialisée des seules FK
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Toutes les FK sont écrites ensemble par change_parent.
- **Autres entrées** : Même commande depuis LinkedDialog.
- **Différences** : Un seul service de transfert ; conserver identité, géométrie et descendants. Le parent ne peut plus être supprimé pour rendre l’objet autonome en 905.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[ReparentDialog.apply](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/reparent_dialog.py#L172) ; [change_parent](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_objects.py#L91) ; [Details.open_transfer](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L274)

## P098

**Cheminement — Créer depuis le parent direct**

- **Entrée** : Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH, Site terrestre → Relations → famille → Créer depuis cette fiche…
- **Interface** : LinkedDialog
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P099

**Végétation — Transférer / modifier le rattachement**

- **Entrée** : Fiche native → Transférer vers un autre patrimoine…
- **Interface** : ReparentDialog
- **Étapes** : Fermer la session native → lire le parent actuel et les caractéristiques → choisir famille/objet → confirmer.
- **Fenêtres** : Une fenêtre de confirmation supplémentaire.
- **Mode** : Écriture spécialisée des seules FK
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Toutes les FK sont écrites ensemble par change_parent.
- **Autres entrées** : Même commande depuis LinkedDialog.
- **Différences** : Un seul service de transfert ; conserver identité, géométrie et descendants. Le parent ne peut plus être supprimé pour rendre l’objet autonome en 905.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[ReparentDialog.apply](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/reparent_dialog.py#L172) ; [change_parent](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_objects.py#L91) ; [Details.open_transfer](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L274)

## P100

**Végétation — Créer depuis le parent direct**

- **Entrée** : Fiche Digue, Ouvrage constitutif AH, Section AH, Stockage AH, Site terrestre → Relations → famille → Créer depuis cette fiche…
- **Interface** : LinkedDialog
- **Étapes** : Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.
- **Fenêtres** : Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.
- **Différences** : Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.create_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L204) ; [Relations.create_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L244)

## P101

**Partie physique — Créer / modifier / supprimer (éditeur alternatif)**

- **Entrée** : Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité
- **Interface** : LinkedDialog
- **Étapes** : Choisir la famille ou sélectionner l’objet → champs et capture → Enregistrer ; suppression après confirmation.
- **Fenêtres** : Un éditeur générique, une seule instance gérée par le plugin.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis Relations ; édition et suppression natives.
- **Différences** : Ouvrir la fiche de l’objet lié… ouvre un éditeur spécialisé, pas la fiche native enrichie. Dates textuelles contre calendriers natifs ; second jeu de widgets et validations.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[LinkedDialog](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L56) ; [LinkedDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L355) ; [SigMilieuxUX.open_linked](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/plugin.py#L464)

## P102

**Structure constitutive — Créer / modifier / supprimer (éditeur alternatif)**

- **Entrée** : Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité
- **Interface** : LinkedDialog
- **Étapes** : Choisir la famille ou sélectionner l’objet → champs et capture → Enregistrer ; suppression après confirmation.
- **Fenêtres** : Un éditeur générique, une seule instance gérée par le plugin.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis Relations ; édition et suppression natives.
- **Différences** : Ouvrir la fiche de l’objet lié… ouvre un éditeur spécialisé, pas la fiche native enrichie. Dates textuelles contre calendriers natifs ; second jeu de widgets et validations.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[LinkedDialog](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L56) ; [LinkedDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L355) ; [SigMilieuxUX.open_linked](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/plugin.py#L464)

## P103

**Ouvrage hydraulique secondaire — Créer / modifier / supprimer (éditeur alternatif)**

- **Entrée** : Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité
- **Interface** : LinkedDialog
- **Étapes** : Choisir la famille ou sélectionner l’objet → champs et capture → Enregistrer ; suppression après confirmation.
- **Fenêtres** : Un éditeur générique, une seule instance gérée par le plugin.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis Relations ; édition et suppression natives.
- **Différences** : Ouvrir la fiche de l’objet lié… ouvre un éditeur spécialisé, pas la fiche native enrichie. Dates textuelles contre calendriers natifs ; second jeu de widgets et validations.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[LinkedDialog](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L56) ; [LinkedDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L355) ; [SigMilieuxUX.open_linked](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/plugin.py#L464)

## P104

**Ouvrage particulier — Créer / modifier / supprimer (éditeur alternatif)**

- **Entrée** : Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité
- **Interface** : LinkedDialog
- **Étapes** : Choisir la famille ou sélectionner l’objet → champs et capture → Enregistrer ; suppression après confirmation.
- **Fenêtres** : Un éditeur générique, une seule instance gérée par le plugin.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis Relations ; édition et suppression natives.
- **Différences** : Ouvrir la fiche de l’objet lié… ouvre un éditeur spécialisé, pas la fiche native enrichie. Dates textuelles contre calendriers natifs ; second jeu de widgets et validations.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[LinkedDialog](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L56) ; [LinkedDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L355) ; [SigMilieuxUX.open_linked](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/plugin.py#L464)

## P105

**Équipement de mesure — Créer / modifier / supprimer (éditeur alternatif)**

- **Entrée** : Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité
- **Interface** : LinkedDialog
- **Étapes** : Choisir la famille ou sélectionner l’objet → champs et capture → Enregistrer ; suppression après confirmation.
- **Fenêtres** : Un éditeur générique, une seule instance gérée par le plugin.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis Relations ; édition et suppression natives.
- **Différences** : Ouvrir la fiche de l’objet lié… ouvre un éditeur spécialisé, pas la fiche native enrichie. Dates textuelles contre calendriers natifs ; second jeu de widgets et validations.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[LinkedDialog](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L56) ; [LinkedDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L355) ; [SigMilieuxUX.open_linked](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/plugin.py#L464)

## P106

**Cheminement — Créer / modifier / supprimer (éditeur alternatif)**

- **Entrée** : Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité
- **Interface** : LinkedDialog
- **Étapes** : Choisir la famille ou sélectionner l’objet → champs et capture → Enregistrer ; suppression après confirmation.
- **Fenêtres** : Un éditeur générique, une seule instance gérée par le plugin.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis Relations ; édition et suppression natives.
- **Différences** : Ouvrir la fiche de l’objet lié… ouvre un éditeur spécialisé, pas la fiche native enrichie. Dates textuelles contre calendriers natifs ; second jeu de widgets et validations.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[LinkedDialog](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L56) ; [LinkedDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L355) ; [SigMilieuxUX.open_linked](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/plugin.py#L464)

## P107

**Végétation — Créer / modifier / supprimer (éditeur alternatif)**

- **Entrée** : Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité
- **Interface** : LinkedDialog
- **Étapes** : Choisir la famille ou sélectionner l’objet → champs et capture → Enregistrer ; suppression après confirmation.
- **Fenêtres** : Un éditeur générique, une seule instance gérée par le plugin.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Création depuis Relations ; édition et suppression natives.
- **Différences** : Ouvrir la fiche de l’objet lié… ouvre un éditeur spécialisé, pas la fiche native enrichie. Dates textuelles contre calendriers natifs ; second jeu de widgets et validations.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[LinkedDialog](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L56) ; [LinkedDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linked_dialog.py#L355) ; [SigMilieuxUX.open_linked](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/plugin.py#L464)

## P108

**Digue — Créer / modifier / supprimer (éditeur alternatif)**

- **Entrée** : Actions Modifier/Supprimer ; menu Créer une digue ou AH → Créer une section manuelle
- **Interface** : LinearDialog / confirmation
- **Étapes** : Choisir l’objet ou le parent → champs réduits → dessin éventuel → Enregistrer ; suppression confirmée.
- **Fenêtres** : Un dialogue ; canevas pendant le dessin.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Formulaire natif ; création depuis Relations.
- **Différences** : Éditeur réduit au tracé et à quelques attributs. La modification attributaire seule conserve la géométrie.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[dispatch](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linear_dialog.py#L155) ; [LinearDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linear_dialog.py#L116)

## P109

**Section AH — Créer / modifier / supprimer (éditeur alternatif)**

- **Entrée** : Actions Modifier/Supprimer ; menu Créer une digue ou AH → Créer une section manuelle
- **Interface** : LinearDialog / confirmation
- **Étapes** : Choisir l’objet ou le parent → champs réduits → dessin éventuel → Enregistrer ; suppression confirmée.
- **Fenêtres** : Un dialogue ; canevas pendant le dessin.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Formulaire natif ; création depuis Relations.
- **Différences** : Éditeur réduit au tracé et à quelques attributs. La modification attributaire seule conserve la géométrie.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[dispatch](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linear_dialog.py#L155) ; [LinearDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/linear_dialog.py#L116)

## P110

**Tronçon virtuel — Créer / modifier / supprimer / éditer le tracé**

- **Entrée** : Digue ou tronçon → Éditer le tracé et les tronçons virtuels… ; Digue → Relations → créer un tronçon
- **Interface** : SectorDialog
- **Étapes** : Lire le tracé et les intervalles → changer les bornes ou redessiner → revalider les bornes si nécessaire → Enregistrer.
- **Fenêtres** : Une fenêtre avec tableau des intervalles ; carte pendant la capture.
- **Mode** : Écriture spécialisée combinée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Comparaison du tracé et des intervalles originaux ; remplacement atomique du découpage.
- **Autres entrées** : Vue cartographique consultative ; formulaire natif de digue pour les attributs.
- **Différences** : Le tronçon n’est pas un support direct des prestations. Ne pas remplacer ce service par des écritures isolées dans la vue calculée.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[SectorDialog.save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/secteurs.py#L149) ; [save_sectors](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/secteurs.py#L33)

## P111

**Système d’endiguement — Consulter une composante**

- **Entrée** : Synthèse → lien dans le tableau
- **Interface** : QgsAttributeDialog modal
- **Étapes** : Ouvrir Synthèse → cliquer sur la composante → consulter → fermer pour revenir.
- **Fenêtres** : Une fiche modale ; boucle exec_ ; la fiche initiale reste présente.
- **Mode** : Consultation, édition selon session
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Relations → famille → objet → Ouvrir ; table native de la famille.
- **Différences** : La synthèse ajoute des mesures et des compteurs agrégés ; Relations montre des liens directs. Les deux ouvertures n’ont pas la même modalité.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Summary.open_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/admin_dashboard.py#L165) ; [component_table](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/admin_dashboard.py#L61)

## P112

**Aménagement hydraulique — Consulter une composante**

- **Entrée** : Synthèse → lien dans le tableau
- **Interface** : QgsAttributeDialog modal
- **Étapes** : Ouvrir Synthèse → cliquer sur la composante → consulter → fermer pour revenir.
- **Fenêtres** : Une fiche modale ; boucle exec_ ; la fiche initiale reste présente.
- **Mode** : Consultation, édition selon session
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Relations → famille → objet → Ouvrir ; table native de la famille.
- **Différences** : La synthèse ajoute des mesures et des compteurs agrégés ; Relations montre des liens directs. Les deux ouvertures n’ont pas la même modalité.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Summary.open_component](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/admin_dashboard.py#L165) ; [component_table](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/admin_dashboard.py#L61)

## P113

**Système d’endiguement — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P114

**Digue — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P115

**Aménagement hydraulique — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P116

**Section AH — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P117

**Ouvrage constitutif AH — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P118

**Stockage AH — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P119

**Site terrestre — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P120

**Partie physique — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P121

**Structure constitutive — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P122

**Ouvrage hydraulique secondaire — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P123

**Ouvrage particulier — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P124

**Équipement de mesure — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P125

**Cheminement — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P126

**Végétation — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P127

**Désordre — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P128

**Observation / visite — Consulter un enfant**

- **Entrée** : Onglet Relations → famille → Ouvrir la fiche / double-clic
- **Interface** : QgsAttributeDialog ; exception prestation : CreationDialog
- **Étapes** : Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.
- **Fenêtres** : Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.
- **Mode** : Consultation ; prestation ouverte en édition si autorisée
- **Validation** : Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.
- **Autres entrées** : Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.
- **Différences** : SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Relations.open_child](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L169) ; [related](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_relations.py#L32)

## P129

**Digue — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P130

**Section AH — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P131

**Ouvrage constitutif AH — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P132

**Stockage AH — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P133

**Partie physique — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P134

**Structure constitutive — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P135

**Ouvrage hydraulique secondaire — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P136

**Ouvrage particulier — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P137

**Équipement de mesure — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P138

**Cheminement — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P139

**Végétation — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P140

**Désordre — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P141

**Observation / visite — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P142

**Photographie — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P143

**Prestation — Consulter un ancêtre**

- **Entrée** : Contexte patrimonial → lien parent / racine
- **Interface** : QgsAttributeDialog indépendant
- **Étapes** : Cliquer la désignation dans le fil hiérarchique → consulter → fermer.
- **Fenêtres** : Nouvelle fenêtre même si cet ancêtre est déjà ouvert.
- **Mode** : Consultation, édition selon session
- **Validation** : Aucune écriture de filiation.
- **Autres entrées** : Panneau des couches, table et filtre sur la famille voulue.
- **Différences** : La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[context](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L49) ; [open_object](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L147)

## P144

**Prestation — Créer**

- **Entrée** : Accueil → Créer une prestation ; gestion → Nouvelle ; assistant → brouillon
- **Interface** : CreationDialog
- **Étapes** : Choisir famille/patrimoine ou le repérer sur carte → attributs → capture/dessin → photos éventuelles → Enregistrer.
- **Fenêtres** : Un formulaire spécialisé ; sélecteurs et dialogues de fichiers ponctuels.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. record.insert_prestation assure capture et mesures historiques.
- **Autres entrées** : Parent direct → Relations → Prestations → Créer, avec préremplissage.
- **Différences** : Cours d’eau et sept familles secondaires sont des supports réels. Aucun parcours hiérarchique préalable imposé. L’assistant ne valide pas à la place du formulaire.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[CreationDialog._save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/creation.py#L1367) ; [insert_prestation](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/record.py#L131) ; [SigMilieuxUX.open_creation_draft](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/plugin.py#L711)

## P145

**Prestation — Modifier / changer de parent / géométrie**

- **Entrée** : Gérer les prestations → ouvrir ; action Modifier cette prestation sur les trois couches géométriques
- **Interface** : CreationDialog en mode edit
- **Étapes** : Rechercher/sélectionner → ouvrir → modifier → Enregistrer.
- **Fenêtres** : Gestion masquée pendant l’éditeur ; retour selon origine.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. record.update_prestation distingue les changements attributaires et la recapture.
- **Autres entrées** : Relations → Ouvrir la fiche appelle aussi cet éditeur ; catalogue natif strictement consultatif.
- **Différences** : Les quatre vues natives ne deviennent pas éditables. Conserver les quantités déclarées et la géométrie historique.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[SigMilieuxUX.open_prestation](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/plugin.py#L825) ; [CreationDialog._save_edit](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/creation.py#L1407) ; [update_prestation](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/record.py#L168)

## P146

**Prestation — Supprimer**

- **Entrée** : Gérer les prestations → Supprimer
- **Interface** : ManageDialog et confirmation
- **Étapes** : Sélectionner → lire la confirmation → confirmer ; vérifier le résultat.
- **Fenêtres** : Une confirmation.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Aucune suppression native dans les quatre vues.
- **Différences** : Suppression transactionnelle avec contrôle de révision ; pas de suppression automatique des fichiers photographiques.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[ManageDialog.delete_selected](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/management.py#L379) ; [delete_prestation](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/record.py#L203)

## P147

**Désordre — Créer**

- **Entrée** : Surveillance → Signaler un désordre
- **Interface** : SurveillanceDialog
- **Étapes** : Choisir le véritable support → caractéristiques et géométrie → observation initiale facultative → photos éventuelles → Enregistrer.
- **Fenêtres** : Module et fiches d’origine masqués pendant la saisie ; retour après fermeture.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Transaction combinée et compensation distincte des fichiers.
- **Autres entrées** : Bouton de fiche, action de carte et Relations convergent vers suivi.ouvrir puis surveillance.dispatch ; création native possible.
- **Différences** : Désordre : 12 parents et géométrie obligatoire. Observation : 13 supports dont désordre, sans géométrie propre ; urgence obligatoire Indéfini par défaut.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[dispatch](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L448) ; [open_editor](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L295) ; [save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance_data.py#L64)

## P148

**Désordre — Modifier / changer de parent**

- **Entrée** : Surveillance → Modifier la fiche ; action enregistrée ; bouton de la fiche native
- **Interface** : SurveillanceDialog
- **Étapes** : Sélectionner l’enregistrement → corriger → Enregistrer ; ne pas utiliser Ajouter une observation pour corriger l’ancienne.
- **Fenêtres** : Un éditeur actif à la fois ; consultation de l’historique disponible.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Édition native depuis couche/table/identification.
- **Différences** : UUID conservé ; révision contrôlée. Les modifications attributaires ne recapturent pas la géométrie du désordre.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[SurveillanceHome.modify](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L404) ; [write_record](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance_data.py#L53)

## P149

**Désordre — Créer / modifier / supprimer (natif)**

- **Entrée** : Couche / table / fiche → crayon
- **Interface** : QgsAttributeForm et transaction native
- **Étapes** : Ouvrir la bonne couche → saisir/modifier ou supprimer → valider la session.
- **Fenêtres** : Formulaire natif enrichi ; outils natifs de géométrie pour désordre.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Module Surveillance pour création et correction, pas de commande de suppression désordre/observation dans SurveillanceHome.
- **Différences** : Second mécanisme de saisie actif. Les règles SQLite sont communes, mais les validations UI et l’import de médias ne sont pas identiques.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [ParentSelector](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L83) ; [SurveillanceHome](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L326)

## P150

**Observation / visite — Créer**

- **Entrée** : Surveillance → Ajouter une observation / Consigner une visite
- **Interface** : SurveillanceDialog
- **Étapes** : Choisir le véritable support → date, urgence, attributs → photos éventuelles → Enregistrer.
- **Fenêtres** : Module et fiches d’origine masqués pendant la saisie ; retour après fermeture.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Transaction combinée et compensation distincte des fichiers.
- **Autres entrées** : Bouton de fiche, action de carte et Relations convergent vers suivi.ouvrir puis surveillance.dispatch ; création native possible.
- **Différences** : Désordre : 12 parents et géométrie obligatoire. Observation : 13 supports dont désordre, sans géométrie propre ; urgence obligatoire Indéfini par défaut.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[dispatch](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L448) ; [open_editor](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L295) ; [save](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance_data.py#L64)

## P151

**Observation / visite — Modifier / changer de parent**

- **Entrée** : Surveillance → Modifier la fiche ; action enregistrée ; bouton de la fiche native
- **Interface** : SurveillanceDialog
- **Étapes** : Sélectionner l’enregistrement → corriger → Enregistrer ; ne pas utiliser Ajouter une observation pour corriger l’ancienne.
- **Fenêtres** : Un éditeur actif à la fois ; consultation de l’historique disponible.
- **Mode** : Écriture spécialisée
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.
- **Autres entrées** : Édition native depuis couche/table/identification.
- **Différences** : UUID conservé ; révision contrôlée. Les modifications attributaires ne recapturent pas la géométrie du désordre.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[SurveillanceHome.modify](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L404) ; [write_record](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance_data.py#L53)

## P152

**Observation / visite — Créer / modifier / supprimer (natif)**

- **Entrée** : Couche / table / fiche → crayon
- **Interface** : QgsAttributeForm et transaction native
- **Étapes** : Ouvrir la bonne couche → saisir/modifier ou supprimer → valider la session.
- **Fenêtres** : Formulaire natif enrichi ; outils natifs de géométrie pour désordre.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : Module Surveillance pour création et correction, pas de commande de suppression désordre/observation dans SurveillanceHome.
- **Différences** : Second mécanisme de saisie actif. Les règles SQLite sont communes, mais les validations UI et l’import de médias ne sont pas identiques.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[NativeEditing](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/native_edit.py#L10) ; [ParentSelector](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/patrimony_forms.py#L83) ; [SurveillanceHome](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L326)

## P153

**Désordre — Consulter l’historique**

- **Entrée** : Fiche → Historique ; Surveillance → Fiche, historique et galerie ; éditeur → Historique enregistré
- **Interface** : QTextBrowser partagé
- **Étapes** : Choisir le désordre → ouvrir l’historique → observation → galerie.
- **Fenêtres** : Historique dans la fiche ; observation ouvre une autre fiche.
- **Mode** : Lecture
- **Validation** : Aucune écriture ; dernières données enregistrées, pagination par 25.
- **Autres entrées** : Relations → observations : même corpus direct, autre présentation.
- **Différences** : Historique chronologique et relations génériques se recouvrent, mais le premier ajoute urgence, évolution et nombre de photos.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[history](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/feature_details.py#L125) ; [SurveillanceDialog.refresh](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L251)

## P154

**Photographie — Ajouter plusieurs photographies**

- **Entrée** : Observation Surveillance → Photographies à ajouter ; observation initiale d’un signalement ; Relations observation → Créer
- **Interface** : PendingPhotos dans SurveillanceDialog
- **Étapes** : Ajouter des fichiers externes → métadonnées par image → retirer les ajouts indésirables → Enregistrer.
- **Fenêtres** : Sélecteur de fichiers, puis même fiche observation.
- **Mode** : Écriture spécialisée et copies de fichiers
- **Validation** : Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS. Préparation, journal, compensation ; SQLite seul ne rend pas les copies atomiques.
- **Autres entrées** : Création native de lignes photos avec références ; pas le même service d’import.
- **Différences** : Relations → Créer une photo ouvre l’édition de l’observation existante avec ajout de médias, pas un dialogue photo vide.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[dispatch](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance.py#L448) ; [PendingPhotos](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance_widgets.py#L162) ; [MediaBatch](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/surveillance_media.py#L43)

## P155

**Photographie — Modifier les métadonnées / supprimer**

- **Entrée** : Galerie → Ouvrir la fiche photographique ; Relations → photo ; table Photos → édition native
- **Interface** : QgsAttributeForm photo
- **Étapes** : Ouvrir la fiche de la photo → édition native → corriger ou supprimer la ligne → enregistrer.
- **Fenêtres** : Fiche photo séparée ; les fichiers ne sont pas supprimés par la simple suppression de la ligne.
- **Mode** : Écriture native
- **Validation** : Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.
- **Autres entrées** : suivi.Fiche offre encore une API spécialisée, mais aucun point d’entrée courant vers elle n’a été trouvé dans le projet 0.9.12.
- **Différences** : Le module Surveillance ajoute des photos ; sa liste d’accueil ne fournit pas un éditeur dédié de chaque photo existante. Point bloquant à résoudre avant une lecture seule généralisée.
- **Mécanisme** : Natif enrichi
- **Preuve** : Code et configuration livrée

[Gallery.navigate](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/photo_gallery.py#L120) ; [ouvrir](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/suivi.py#L229) ; [configure](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/form_layout.py#L56)

## P156

**Photographie — Consulter une image**

- **Entrée** : Galerie → miniature
- **Interface** : Visionneuse photo_gallery
- **Étapes** : Ouvrir l’observation → Photographies → miniature → ajuster/fermer.
- **Fenêtres** : Une visionneuse supplémentaire, distincte de la fiche de métadonnées.
- **Mode** : Lecture
- **Validation** : Résolution des chemins relatifs, traitement des images absentes/illisibles.
- **Autres entrées** : Fiche photo et aperçu natif.
- **Différences** : La galerie partage le composant des prestations, sans fusionner leurs deux emplacements historiques avec les photos d’observation.
- **Mécanisme** : Personnalisé
- **Preuve** : Code et configuration livrée

[Gallery.view_image](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/photo_gallery.py#L131) ; [resolve_photo](https://github.com/jln-codes/gemapi-qgis/blob/a51fc9d4d4b5f6860b47d8691fffe72c716eac8d/plugin/gemapi_qgis/photo_paths.py#L64)
