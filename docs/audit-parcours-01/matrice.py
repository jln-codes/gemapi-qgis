"""Données documentaires de la matrice ; aucune importation du plugin."""
FAMILLES={
 'systemes':'Système d’endiguement','digues':'Digue','troncons_virtuels':'Tronçon virtuel',
 'ah':'Aménagement hydraulique','ah_sections':'Section AH','ah_ouvrage':'Ouvrage constitutif AH',
 'ah_stockage':'Stockage AH','sites_terrestres':'Site terrestre','cours_eau':'Cours d’eau',
 'parties_physiques':'Partie physique','structures_constitutives':'Structure constitutive',
 'ouvrages_hydrauliques':'Ouvrage hydraulique secondaire','ouvrages_particuliers':'Ouvrage particulier',
 'equipements_mesure':'Équipement de mesure','cheminements':'Cheminement','vegetation':'Végétation',
 'prestations':'Prestation','desordres':'Désordre','observations':'Observation / visite','photos':'Photographie'}
SECONDAIRES=list(FAMILLES)[9:16]
STRUCTURANTS=['systemes','digues','ah','ah_sections','ah_ouvrage','ah_stockage','sites_terrestres','cours_eau']
PARENTS={
 'digues':['systemes'],'ah_sections':['ah'],'ah_ouvrage':['ah'],'ah_stockage':['ah'],
 'parties_physiques':['digues','ah_ouvrage','ah_sections'],
 'structures_constitutives':['digues','ah_ouvrage','ah_sections','ah_stockage'],
 'ouvrages_hydrauliques':['digues','ah_ouvrage','ah_sections','ah_stockage'],
 'ouvrages_particuliers':['digues','ah_ouvrage','ah_sections','ah_stockage','sites_terrestres'],
 'equipements_mesure':['digues','ah_ouvrage','ah_sections','ah_stockage'],
 'cheminements':['digues','ah_ouvrage','ah_sections','ah_stockage','sites_terrestres'],
 'vegetation':['digues','ah_ouvrage','ah_sections','ah_stockage','sites_terrestres']}
NATIVE='Formulaire/tampon QGIS, groupe de transaction automatique, contexte NativeEditing, contraintes SQLite au commit. Enregistrer la fiche ne vaut pas nécessairement COMMIT de la base.'
SPECIAL='Connexion métier, contrôles de session et révision, transaction SQL ; refus si une édition native de la même base est ouverte. Pas de validation implicite du tampon QGIS.'
ROWS=[]
def row(family,op,entry,dialog,steps,windows,mode,validation,alternatives,difference,refs,nature='Personnalisé',preuve='Code et configuration livrée'):
    ROWS.append(dict(id=f'P{len(ROWS)+1:03}',famille=FAMILLES[family],table=family,operation=op,
        entree=entry,interface=dialog,etapes=steps,fenetres=windows,mode=mode,validation=validation,
        equivalents=alternatives,difference=difference,references=refs,nature=nature,preuve=preuve))

for family,label in FAMILLES.items():
    geometry=family not in ('systemes','ah','observations','photos')
    ro=family in ('prestations','troncons_virtuels')
    detail=('4 vues harmonisées, catalogue et trois géométries.' if family=='prestations' else
            'Vue du segment calculé ; utiliser l’éditeur de tronçons pour écrire.' if family=='troncons_virtuels' else
            'Catalogue sans filtre pour toutes les géométries ; couche cartographique pour les objets de sa dimension.' if family in SECONDAIRES+['desordres'] else
            'Les objets sans géométrie se consultent dans leur table ; le panneau des couches permet de changer de famille.')
    row(family,'Consulter','Panneau des couches → table attributaire / liste des entités'+(' ; identification sur carte' if geometry else ''),
        'QgsDualView / QgsAttributeDialog enrichi',
        'Choisir la couche → ouvrir la table → mode formulaire → sélectionner une entité ; ou identifier la géométrie.',
        'Une table par famille ; la liste change l’entité dans la même fenêtre. Une identification peut ouvrir une fiche séparée.',
        'Lecture seule' if ro else 'Consultation ; édition seulement si la session native est ouverte',
        'Aucune écriture en consultation.',
        'Liens Synthèse, Relations ou contexte lorsqu’ils existent ; modules métier pour le suivi.',detail,
        [('patrimony_forms','FormsPresentation.present'),('form_layout','configure')],'Natif enrichi')

for family in STRUCTURANTS+SECONDAIRES:
    simple=family in ('systemes','ah')
    row(family,'Créer','Couche métier → édition native → ajouter une entité',
        'Formulaire natif et outil QGIS de numérisation' if not simple else 'Formulaire natif sans géométrie',
        'Activer le crayon → '+('ajouter une ligne' if simple else 'dessiner sur la couche de la bonne dimension')+' → renseigner → valider la fiche → enregistrer la session.',
        'Une fiche temporaire ; aucun parcours préalable depuis une racine.', 'Écriture native',NATIVE,
        'Créer depuis le parent direct' if family in PARENTS else 'Pas de parent : cette famille est racine.',
        'Le parent est obligatoire pour les descendants. Le sélecteur générique évite les FK alternatives.' if family in SECONDAIRES else 'Les contraintes propres à la famille restent applicables.',
        [('native_edit','NativeEditing._begin'),('patrimony_forms','ParentWrapper')],'Natif enrichi')
    row(family,'Modifier les attributs','Table / liste des entités / fiche native', 'QgsAttributeForm',
        'Activer la session → modifier les champs métier → valider puis enregistrer, ou annuler la session.',
        'La liste native permet de changer d’objet sans empiler des fiches.','Écriture native',NATIVE,
        'Dialogue Objet lié' if family in SECONDAIRES else 'Action Modifier la digue/section' if family in ('digues','ah_sections') else 'Même formulaire depuis les liens de consultation.',
        'Le transfert des secondaires existants est séparé et leurs sélecteurs de parents sont verrouillés.',
        [('patrimony_forms','ParentSelector.update_enabled'),('native_edit','NativeEditing._before_commit')],'Natif enrichi')
    if not simple:
        row(family,'Modifier la géométrie','Couche géométrique → outils natifs de sommets/numérisation', 'Canevas QGIS',
            'Ouvrir une session → modifier la géométrie typée → enregistrer la session.', 'Pas de nouveau formulaire obligatoire.','Écriture native',NATIVE,
            'Redessiner dans Objet lié' if family in SECONDAIRES else 'Éditeurs de tracé pour digue/section' if family in ('digues','ah_sections') else 'Capture lors de la création depuis AH.',
            'Ne pas déduire qu’un catalogue sans géométrie visible permet de dessiner. Les tronçons bornés peuvent rendre un changement de tracé incompatible.',
            [('native_edit','NativeEditing'),('digitize','GeometryCapture')],'Natif')
    row(family,'Supprimer','Sélection dans la couche → supprimer en édition native','QGIS natif',
        'Vérifier l’objet et ses dépendances → supprimer dans le tampon → valider ou annuler la session.',
        'Messages natifs de confirmation/erreur selon le parcours.','Écriture native',NATIVE,
        'Supprimer dans Objet lié' if family in SECONDAIRES else 'Action Supprimer la digue/section' if family in ('digues','ah_sections') else 'Pas de suppression spécialisée inventoriée.',
        'Les contraintes référentielles ne sont pas un dialogue métier de bilan des impacts. Aucune suppression n’a été exécutée pendant cet audit.',
        [('native_edit','NativeEditing'),('spatialite','transaction')],'Natif')

for family,parents in PARENTS.items():
    if family in SECONDAIRES:
        row(family,'Transférer / modifier le rattachement','Fiche native → Transférer vers un autre patrimoine…','ReparentDialog',
            'Fermer la session native → lire le parent actuel et les caractéristiques → choisir famille/objet → confirmer.',
            'Une fenêtre de confirmation supplémentaire.','Écriture spécialisée des seules FK',SPECIAL+' Toutes les FK sont écrites ensemble par change_parent.',
            'Même commande depuis LinkedDialog.', 'Un seul service de transfert ; conserver identité, géométrie et descendants. Le parent ne peut plus être supprimé pour rendre l’objet autonome en 905.',
            [('reparent_dialog','ReparentDialog.apply'),('linked_objects','change_parent'),('feature_details','Details.open_transfer')])
    else:
        row(family,'Modifier le rattachement','Champ parent de la fiche native', 'QgsAttributeForm',
            'Édition native → choisir le SE ou l’AH compatible → valider et enregistrer.', 'Même fiche.','Écriture native',NATIVE,
            'LinearDialog pour digue/section ; pas de transfert générique des composantes dans ReparentDialog.',
            'Le transfert confirmé des sept familles secondaires ne couvre pas automatiquement les composantes structurantes.',
            [('form_layout','configure'),('linear_dialog','LinearDialog.save')],'Natif enrichi')
    dialog='LinkedDialog' if family in SECONDAIRES else 'LinearDialog' if family in ('digues','ah_sections') else 'Capture partagée puis formulaire natif'
    row(family,'Créer depuis le parent direct','Fiche '+', '.join(FAMILLES[p] for p in parents)+' → Relations → famille → Créer depuis cette fiche…',dialog,
        'Ouvrir le parent direct → choisir la famille enfant → créer ; parent prérempli → saisir/dessiner → valider.',
        'Une fenêtre enfant ; les composantes ouvrage/stockage AH passent par le canevas puis l’ajout natif.',
        'Écriture spécialisée' if dialog!='Capture partagée puis formulaire natif' else 'Écriture native assistée',
        SPECIAL if dialog!='Capture partagée puis formulaire natif' else NATIVE,
        'Création depuis la couche de l’enfant ; menus spécialisés pour digue et objets liés.',
        'Raccourci utile lorsque le parent est déjà connu. Ce n’est pas une obligation de partir du SE ou de l’AH.',
        [('form_relations','Relations.create_child'),('form_relations','Relations.create_component')])

for family in SECONDAIRES:
    row(family,'Créer / modifier / supprimer (éditeur alternatif)','Extensions → Créer un objet lié… / Ouvrir l’objet lié sélectionné… ; action de l’entité','LinkedDialog',
        'Choisir la famille ou sélectionner l’objet → champs et capture → Enregistrer ; suppression après confirmation.',
        'Un éditeur générique, une seule instance gérée par le plugin.','Écriture spécialisée',SPECIAL,
        'Création depuis Relations ; édition et suppression natives.',
        'Ouvrir la fiche de l’objet lié… ouvre un éditeur spécialisé, pas la fiche native enrichie. Dates textuelles contre calendriers natifs ; second jeu de widgets et validations.',
        [('linked_dialog','LinkedDialog'),('linked_dialog','LinkedDialog.save'),('plugin','SigMilieuxUX.open_linked')])

for family in ('digues','ah_sections'):
    row(family,'Créer / modifier / supprimer (éditeur alternatif)',
        'Actions Modifier/Supprimer ; menu Créer une digue ou AH → Créer une section manuelle', 'LinearDialog / confirmation',
        'Choisir l’objet ou le parent → champs réduits → dessin éventuel → Enregistrer ; suppression confirmée.',
        'Un dialogue ; canevas pendant le dessin.','Écriture spécialisée',SPECIAL,
        'Formulaire natif ; création depuis Relations.',
        'Éditeur réduit au tracé et à quelques attributs. La modification attributaire seule conserve la géométrie.',
        [('linear_dialog','dispatch'),('linear_dialog','LinearDialog.save')])
row('troncons_virtuels','Créer / modifier / supprimer / éditer le tracé','Digue ou tronçon → Éditer le tracé et les tronçons virtuels… ; Digue → Relations → créer un tronçon',
    'SectorDialog','Lire le tracé et les intervalles → changer les bornes ou redessiner → revalider les bornes si nécessaire → Enregistrer.',
    'Une fenêtre avec tableau des intervalles ; carte pendant la capture.','Écriture spécialisée combinée',
    SPECIAL+' Comparaison du tracé et des intervalles originaux ; remplacement atomique du découpage.',
    'Vue cartographique consultative ; formulaire natif de digue pour les attributs.',
    'Le tronçon n’est pas un support direct des prestations. Ne pas remplacer ce service par des écritures isolées dans la vue calculée.',
    [('secteurs','SectorDialog.save'),('secteurs','save_sectors')])

for family in ('systemes','ah'):
    row(family,'Consulter une composante','Synthèse → lien dans le tableau','QgsAttributeDialog modal',
        'Ouvrir Synthèse → cliquer sur la composante → consulter → fermer pour revenir.',
        'Une fiche modale ; boucle exec_ ; la fiche initiale reste présente.','Consultation, édition selon session',NATIVE,
        'Relations → famille → objet → Ouvrir ; table native de la famille.',
        'La synthèse ajoute des mesures et des compteurs agrégés ; Relations montre des liens directs. Les deux ouvertures n’ont pas la même modalité.',
        [('admin_dashboard','Summary.open_component'),('admin_dashboard','component_table')])
for family in FAMILLES:
    if family in ('cours_eau','troncons_virtuels','prestations','photos'):continue
    row(family,'Consulter un enfant','Onglet Relations → famille → Ouvrir la fiche / double-clic','QgsAttributeDialog ; exception prestation : CreationDialog',
        'Choisir une famille enfant → une ligne → Ouvrir ; fermer les fiches ajoutées pour revenir.',
        'Une fenêtre supplémentaire par ouverture ; pas de réutilisation globale par famille–UUID.','Consultation ; prestation ouverte en édition si autorisée',
        'Le tableau lui-même est non éditable. Les écritures éventuelles suivent la destination.',
        'Synthèse SE/AH ; liens de contexte ; couche native de l’enfant.',
        'SE → tronçons passe par les digues : exception indirecte. Ouvrir une prestation appelle le module spécialisé.',
        [('form_relations','Relations.open_child'),('form_relations','related')])
for family in ['digues','ah_sections','ah_ouvrage','ah_stockage',*SECONDAIRES,'desordres','observations','photos','prestations']:
    row(family,'Consulter un ancêtre','Contexte patrimonial → lien parent / racine','QgsAttributeDialog indépendant',
        'Cliquer la désignation dans le fil hiérarchique → consulter → fermer.',
        'Nouvelle fenêtre même si cet ancêtre est déjà ouvert.','Consultation, édition selon session', 'Aucune écriture de filiation.',
        'Panneau des couches, table et filtre sur la famille voulue.',
        'La filiation calculée n’est pas une pile de navigation : aucun bouton Retour commun, aucune déduplication globale des fenêtres.',
        [('feature_details','context'),('feature_details','open_object')])

row('prestations','Créer','Accueil → Créer une prestation ; gestion → Nouvelle ; assistant → brouillon',
    'CreationDialog','Choisir famille/patrimoine ou le repérer sur carte → attributs → capture/dessin → photos éventuelles → Enregistrer.',
    'Un formulaire spécialisé ; sélecteurs et dialogues de fichiers ponctuels.','Écriture spécialisée',SPECIAL+' record.insert_prestation assure capture et mesures historiques.',
    'Parent direct → Relations → Prestations → Créer, avec préremplissage.',
    'Cours d’eau et sept familles secondaires sont des supports réels. Aucun parcours hiérarchique préalable imposé. L’assistant ne valide pas à la place du formulaire.',
    [('creation','CreationDialog._save'),('record','insert_prestation'),('plugin','SigMilieuxUX.open_creation_draft')])
row('prestations','Modifier / changer de parent / géométrie','Gérer les prestations → ouvrir ; action Modifier cette prestation sur les trois couches géométriques',
    'CreationDialog en mode edit','Rechercher/sélectionner → ouvrir → modifier → Enregistrer.',
    'Gestion masquée pendant l’éditeur ; retour selon origine.','Écriture spécialisée',SPECIAL+' record.update_prestation distingue les changements attributaires et la recapture.',
    'Relations → Ouvrir la fiche appelle aussi cet éditeur ; catalogue natif strictement consultatif.',
    'Les quatre vues natives ne deviennent pas éditables. Conserver les quantités déclarées et la géométrie historique.',
    [('plugin','SigMilieuxUX.open_prestation'),('creation','CreationDialog._save_edit'),('record','update_prestation')])
row('prestations','Supprimer','Gérer les prestations → Supprimer','ManageDialog et confirmation',
    'Sélectionner → lire la confirmation → confirmer ; vérifier le résultat.', 'Une confirmation.','Écriture spécialisée',SPECIAL,
    'Aucune suppression native dans les quatre vues.', 'Suppression transactionnelle avec contrôle de révision ; pas de suppression automatique des fichiers photographiques.',
    [('management','ManageDialog.delete_selected'),('record','delete_prestation')])
for family in ('desordres','observations'):
    row(family,'Créer','Surveillance → Signaler un désordre' if family=='desordres' else 'Surveillance → Ajouter une observation / Consigner une visite',
        'SurveillanceDialog','Choisir le véritable support → '+('caractéristiques et géométrie → observation initiale facultative → ' if family=='desordres' else 'date, urgence, attributs → ')+'photos éventuelles → Enregistrer.',
        'Module et fiches d’origine masqués pendant la saisie ; retour après fermeture.','Écriture spécialisée',SPECIAL+' Transaction combinée et compensation distincte des fichiers.',
        'Bouton de fiche, action de carte et Relations convergent vers suivi.ouvrir puis surveillance.dispatch ; création native possible.',
        'Désordre : 12 parents et géométrie obligatoire. Observation : 13 supports dont désordre, sans géométrie propre ; urgence obligatoire Indéfini par défaut.',
        [('surveillance','dispatch'),('surveillance','open_editor'),('surveillance_data','save')])
    row(family,'Modifier / changer de parent','Surveillance → Modifier la fiche ; action enregistrée ; bouton de la fiche native',
        'SurveillanceDialog','Sélectionner l’enregistrement → corriger → Enregistrer ; ne pas utiliser Ajouter une observation pour corriger l’ancienne.',
        'Un éditeur actif à la fois ; consultation de l’historique disponible.','Écriture spécialisée',SPECIAL,
        'Édition native depuis couche/table/identification.',
        'UUID conservé ; révision contrôlée. Les modifications attributaires ne recapturent pas la géométrie du désordre.',
        [('surveillance','SurveillanceHome.modify'),('surveillance_data','write_record')])
    row(family,'Créer / modifier / supprimer (natif)','Couche / table / fiche → crayon','QgsAttributeForm et transaction native',
        'Ouvrir la bonne couche → saisir/modifier ou supprimer → valider la session.',
        'Formulaire natif enrichi ; outils natifs de géométrie pour désordre.','Écriture native',NATIVE,
        'Module Surveillance pour création et correction, pas de commande de suppression désordre/observation dans SurveillanceHome.',
        'Second mécanisme de saisie actif. Les règles SQLite sont communes, mais les validations UI et l’import de médias ne sont pas identiques.',
        [('native_edit','NativeEditing'),('patrimony_forms','ParentSelector'),('surveillance','SurveillanceHome')],'Natif enrichi')
row('desordres','Consulter l’historique','Fiche → Historique ; Surveillance → Fiche, historique et galerie ; éditeur → Historique enregistré',
    'QTextBrowser partagé','Choisir le désordre → ouvrir l’historique → observation → galerie.',
    'Historique dans la fiche ; observation ouvre une autre fiche.','Lecture','Aucune écriture ; dernières données enregistrées, pagination par 25.',
    'Relations → observations : même corpus direct, autre présentation.',
    'Historique chronologique et relations génériques se recouvrent, mais le premier ajoute urgence, évolution et nombre de photos.',
    [('feature_details','history'),('surveillance','SurveillanceDialog.refresh')])
row('photos','Ajouter plusieurs photographies','Observation Surveillance → Photographies à ajouter ; observation initiale d’un signalement ; Relations observation → Créer',
    'PendingPhotos dans SurveillanceDialog','Ajouter des fichiers externes → métadonnées par image → retirer les ajouts indésirables → Enregistrer.',
    'Sélecteur de fichiers, puis même fiche observation.','Écriture spécialisée et copies de fichiers',SPECIAL+' Préparation, journal, compensation ; SQLite seul ne rend pas les copies atomiques.',
    'Création native de lignes photos avec références ; pas le même service d’import.',
    'Relations → Créer une photo ouvre l’édition de l’observation existante avec ajout de médias, pas un dialogue photo vide.',
    [('surveillance','dispatch'),('surveillance_widgets','PendingPhotos'),('surveillance_media','MediaBatch')])
row('photos','Modifier les métadonnées / supprimer','Galerie → Ouvrir la fiche photographique ; Relations → photo ; table Photos → édition native',
    'QgsAttributeForm photo','Ouvrir la fiche de la photo → édition native → corriger ou supprimer la ligne → enregistrer.',
    'Fiche photo séparée ; les fichiers ne sont pas supprimés par la simple suppression de la ligne.','Écriture native',NATIVE,
    'suivi.Fiche offre encore une API spécialisée, mais aucun point d’entrée courant vers elle n’a été trouvé dans le projet 0.9.12.',
    'Le module Surveillance ajoute des photos ; sa liste d’accueil ne fournit pas un éditeur dédié de chaque photo existante. Point bloquant à résoudre avant une lecture seule généralisée.',
    [('photo_gallery','Gallery.navigate'),('suivi','ouvrir'),('form_layout','configure')],'Natif enrichi')
row('photos','Consulter une image','Galerie → miniature','Visionneuse photo_gallery','Ouvrir l’observation → Photographies → miniature → ajuster/fermer.',
    'Une visionneuse supplémentaire, distincte de la fiche de métadonnées.','Lecture','Résolution des chemins relatifs, traitement des images absentes/illisibles.',
    'Fiche photo et aperçu natif.', 'La galerie partage le composant des prestations, sans fusionner leurs deux emplacements historiques avec les photos d’observation.',
    [('photo_gallery','Gallery.view_image'),('photo_paths','resolve_photo')])

SCENARIOS=[
 ('S01','Consulter les digues d’un SE','Synthèse SE → lien digue → fermer → autre lien ; Relations SE → digue → fermer ; couche Digues filtrée → liste des entités.','La table filtrée permet la série dans une seule fenêtre. La synthèse reste utile pour choisir une digue à partir de ses indicateurs.','Natif pour la série ; lien conservé comme raccourci ponctuel.'),
 ('S02','Digue puis parties physiques','Digue → Relations → Parties physiques → Ouvrir ; couche Parties physiques → filtre digue.','Le premier conserve le contexte mais ajoute une fenêtre par objet ; le second facilite le balayage d’une famille.','Conserver le raccourci direct et étudier une ouverture de liste filtrée.'),
 ('S03','Créer un ouvrage particulier sur digue','Couche ouvrages particuliers → crayon/dessin → famille/digue ; Digue → Relations → créer ; menu Créer un objet lié.','Le raccourci parent préremplit ; le natif évite l’éditeur alternatif mais nécessite la bonne variante géométrique.','Choix utilisateur entre natif et raccourci direct ; aucun départ par SE nécessaire.'),
 ('S04','Modifier un équipement','Table Équipements → fiche native ; action Ouvrir la fiche de l’objet lié → LinkedDialog.','Deux jeux de widgets et validations ; le formulaire natif possède déjà calendrier et nomenclatures.','Privilégier la fiche native pour l’inventaire courant ; inventorier les écarts avant retrait de LinkedDialog.'),
 ('S05','Transférer une partie physique','Fiche native → Transférer ; LinkedDialog → même transfert.','Même service atomique, parent existant verrouillé en saisie native.','Conserver le service et un accès intelligible ; pas de remplacement par plusieurs modifications de FK.'),
 ('S06','Prestation sur cours d’eau','Accueil → Créer une prestation → cours d’eau et objet ; gestion → nouvelle ; assistant → brouillon contrôlé.','Cours d’eau racine ; les références hydrographiques d’une digue/AH ne changent pas la filiation.','Module Prestations, sans hiérarchie préalable.'),
 ('S07','Prestation sur objet secondaire','Accueil → créer → famille/objet ; objet déjà consulté → Relations → créer une prestation.','Le raccourci évite une sélection répétée ; le parent secondaire reste le véritable rattachement.','Conserver les deux si les libellés disent clairement créer ou modifier.'),
 ('S08','Signaler un désordre sur digue','Surveillance → signaler → digue ; sélection carte ; bouton de fiche ; action Surveillance ; Relations.','Les raccourcis convergent vers le même éditeur ; visite/observation divergent dans les libellés.','Module principal et un raccourci contextuel : harmoniser avant de supprimer.'),
 ('S09','Nouvelle observation du même désordre','Surveillance → chercher désordre → Ajouter une observation ; fiche désordre → bouton ; Relations → créer observation ; action carte.','Même UUID désordre, nouvelle observation. La correction est une opération distincte.','Préserver le raccourci d’activité fréquente et rendre Ajouter/Modifier explicites.'),
 ('S10','Historique et photos','Désordre → Historique → observation → galerie → image ou fiche photo ; Relations propose aussi les observations.','L’historique apporte la chronologie ; la galerie charge à la demande. Les ouvertures ajoutent des fenêtres.','Conserver le contenu spécialisé, étudier la navigation et le retour.'),
 ('S11','Revenir au patrimoine initial','Fermer les enfants ; choisir la fenêtre initiale ; cliquer sur un ancêtre du contexte.','Le lien d’ancêtre crée une nouvelle fenêtre, il ne revient pas à l’instance précédente.','Évaluer activation de l’instance existante ou accès explicite à la liste familiale ; conflits d’édition à traiter.'),
 ('S12','Changer de famille','Panneau natif des couches → table/identification ; liens ascendants/descendants.','Le panneau des couches évite le parcours obligatoire d’une hiérarchie. Les catalogues regroupent les variantes géométriques.','Conserver et mieux documenter les moyens natifs ; pas de catalogue global supplémentaire.')]

PROPOSITIONS=[
 dict(id='R01',categorie='Conserver',titre='Synthèses multiniveaux et filiation',probleme='Risque de confondre richesse analytique et obligation de navigation.',composants='patrimoine, admin_dashboard, feature_details',modification='Préserver les calculs, distinguer indicateurs agrégés et listes directes.',acquis='Identités, filiation, surfaces, statistiques et rapports.',suppression='Aucune.',benefices='Garder la valeur de pilotage.',risques='Un changement de libellé pourrait suggérer de faux liens directs.',dependances='Contrats 905 et futurs périmètres QField.',complexite='Faible pour la clarification ; aucun recalcul demandé.',qfield='Partager les règles de périmètre, pas les tableaux Qt.',arbitrage='Confirmer la séparation synthèse / relations.'),
 dict(id='R02',categorie='Simplifier',titre='Donner une vocation stable à Synthèse et Relations',probleme='Même composante ouvrable dans les deux onglets, avec modalité différente ; exception SE–tronçons indirecte.',composants='Summary.open_component, Relations.open_child/related',modification='Synthèse pour le diagnostic ; Relations pour liens directs et gestion. Renommer/identifier la consultation indirecte des tronçons.',acquis='Toutes les statistiques et les raccourcis utiles.',suppression='Éventuellement un lien redondant, seulement après choix utilisateur.',benefices='Moins d’ambiguïté sur le contenu et le retour.',risques='Retirer un raccourci peut augmenter les gestes.',dependances='Choix de la destination des liens.',complexite='Faible à moyenne.',qfield='Principe de distinction réutilisable ; interface différente.',arbitrage='Conserver les liens de synthèse, les limiter, ou ouvrir une liste filtrée ?'),
 dict(id='R03',categorie='Simplifier',titre='Clarifier les verbes et les raccourcis opérationnels',probleme='Visite/observation et Ouvrir/Modifier ne désignent pas toujours le même geste.',composants='feature_details, surveillance, form_relations, plugin.open_prestation',modification='Libellés Ajouter une observation au désordre / Consigner une visite du patrimoine ; séparer consultation et modification d’une prestation.',acquis='Préremplissage depuis la carte ou le parent et modules spécialisés.',suppression='Un doublon visuel éventuel entre bouton et action, pas le service partagé.',benefices='Prévisibilité pour un novice.',risques='Habitudes à accompagner ; accès clavier/menu à préserver.',dependances='Inventaire des appels et recette des droits.',complexite='Faible à moyenne.',qfield='Vocabulaire partagé pertinent.',arbitrage='Quel raccourci garder visible sur les fiches ?'),
 dict(id='R04',categorie='Approfondir avant décision',titre='Rejoindre une liste native filtrée plutôt qu’empiler',probleme='Chaque lien ajoute une fiche ; un ancêtre déjà ouvert est dupliqué.',composants='form_relations, feature_details.open_object, QgisInterface.showAttributeTable, QgsDualView',modification='Étudier une fenêtre de famille réutilisable, avec filtre et activation d’entité ; conserver une ouverture séparée volontaire.',acquis='Édition native, contextes, contraintes et synthèses.',suppression='Aucune suppression immédiate de liens.',benefices='Moins de fenêtres, navigation sérielle plus simple.',risques='Écraser filtre, sélection ou brouillon ; vues et FID différents pour un UUID ; fenêtre modale existante.',dependances='Politique explicite de retour et de validation, couches visibles/catalogues, tests multi-projets.',complexite='Moyenne à élevée ; API disponible mais orchestration non qualifiée.',qfield='Ne pas porter cette gestion de fenêtres sur mobile.',arbitrage='Réutiliser une fenêtre par famille ? Conserver des comparaisons côte à côte ?'),
 dict(id='R05',categorie='Approfondir avant décision',titre='Réduire les éditeurs alternatifs du patrimoine stable',probleme='LinkedDialog et LinearDialog recouvrent une partie des formulaires natifs.',composants='linked_dialog, linear_dialog, form_relations, plugin menus',modification='Comparer champ par champ et geste par geste ; privilégier le natif pour les attributs puis retirer seulement les parcours devenus équivalents.',acquis='Capture multi-géométrie, préremplissage, contrôles de révision et intégrité.',suppression='À terme certains menus/éditeurs patrimoniaux, jamais avant couverture native démontrée.',benefices='Moins de maintenance et de différences de widgets.',risques='Perdre les garanties de concurrence, la création depuis parent ou un cas de géométrie.',dependances='Essais d’écriture indépendants sur chaque famille et couche.',complexite='Moyenne à élevée.',qfield='Définitions de champs partageables ; aucun dialogue Python transposable.',arbitrage='Quelles opérations patrimoniales nécessitent réellement l’éditeur spécialisé ?'),
 dict(id='R06',categorie='Conserver',titre='Transfert et éditeur tracé–tronçons atomiques',probleme='Une simplification visuelle pourrait supprimer des garanties transactionnelles spécifiques.',composants='reparent_dialog, linked_objects.change_parent, secteurs.save_sectors',modification='Conserver les services ; seulement harmoniser leur accès après décision.',acquis='FK atomiques, révision, identité, descendants et cohérence des intervalles.',suppression='Aucune fonctionnalité métier.',benefices='Éviter un retour à des écritures incohérentes.',risques='Trop cacher les commandes les rendrait introuvables.',dependances='Contraintes du modèle 905.',complexite='Faible pour l’accès ; service inchangé.',qfield='Même contrat à garantir au retour terrain, pas le même écran.',arbitrage='Valider ces exceptions au principe du tout natif.'),
 dict(id='R07',categorie='Approfondir avant décision',titre='Lecture seule des données opérationnelles Desktop',probleme='Prestations consultatives, surveillance éditable de deux manières.',composants='form_layout, native_edit, SurveillanceHome, photos, relations',modification='Comparer maintien mixte, consultation seule par défaut avec mode expert, ou exclusivité des modules. Aucun changement dans cet audit.',acquis='Consultation native, historique, galeries et intégrité.',suppression='Si choisie : création/édition/suppression natives sur toutes les variantes concernées.',benefices='Validation métier plus homogène et points d’entrée clarifiés.',risques='Perte de suppression des désordres/observations et de correction des photos, non couvertes dans l’accueil Surveillance actuel ; blocage des relations natives.',dependances='Couverture CRUD complète, traitement de médias, droits et secours en absence du plugin.',complexite='Élevée si exclusivité complète ; pas un simple drapeau readOnly.',qfield='Politique de projet Desktop distincte : mobile doit conserver ses formulaires de collecte qualifiés.',arbitrage='Doit-on réserver l’édition régulière aux modules ? Quel mode expert et quelles suppressions ?'),
 dict(id='R08',categorie='Supprimer',titre='Branches historiques inaccessibles, après vérification des appelants',probleme='suivi.Fiche conserve les anciennes saisies désordre/observation redirigées par ouvrir.',composants='suivi.Fiche, suivi.destination/FIELDS, tests historiques',modification='Proposer la suppression ciblée des seules branches sans appel courant, dans un chantier validé.',acquis='Contrats FIELDS/REFS/destination et métadonnées photographiques à préserver ou remplacer explicitement.',suppression='Code ancien démontré sans usage ; pas de suppression pendant l’audit.',benefices='Réduire la confusion technique.',risques='Anciens projets/actions externes ou tests appelant directement Fiche.',dependances='Recherche des usages et décision de compatibilité des projets existants.',complexite='Moyenne.',qfield='Aucun code Python mobile à retirer.',arbitrage='Accepter de retirer ces anciens points d’API après inventaire ?'),
 dict(id='R09',categorie='Approfondir avant décision',titre='Mesurer les requêtes et fenêtres sur des volumes adaptés',probleme='Relations rematérialise sa liste ; changements d’onglet et éditionStopped déclenchent plusieurs lecteurs.',composants='Relations.refresh, Details.refresh, Summary.refresh, parent_rows',modification='Mesurer hors audit avant tout cache, pagination ou mutualisation supplémentaire.',acquis='Données validées, absence de chargement photographique global.',suppression='Aucune.',benefices='Traiter un coût prouvé plutôt qu’une hypothèse.',risques='Caches périmés et confusion des tampons transactionnels.',dependances='Linux 3.44.15 et scénarios fictifs dimensionnés, protocole comparable.',complexite='Moyenne.',qfield='Mesures propres à chaque appareil ; ne pas extrapoler les chiffres Desktop.',arbitrage='Volumes et temps d’attente acceptables à définir.')]
