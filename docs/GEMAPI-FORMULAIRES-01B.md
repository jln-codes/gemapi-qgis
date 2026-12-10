# GEMAPI-FORMULAIRES-01B — Formulaires sans autorisations Python répétées

Le correctif **0.9.5 de recette Windows** conserve le sélecteur **Famille → Patrimoine** et le modèle **902**. Le composant est maintenant enregistré par l’extension dans QGIS ; les formulaires livrés n’exécutent plus une initialisation Python embarquée dans le QGZ. Aucune préférence de confiance ou de sécurité Python n’est modifiée par l’extension.

## Reprendre la recette

Installer [gemapi-qgis 0.9.5](https://github.com/jln-codes/gemapi-qgis/blob/1690d6242bab0019fdd1b159c574063d2024b3c5/dist/gemapi-qgis-0.9.5.zip) depuis le gestionnaire d’extensions. Fermer les anciennes fiches, puis rouvrir le projet ou ouvrir une nouvelle démonstration depuis le plugin. Conserver la politique Python habituelle de QGIS, notamment **Demander**.

Le [QGZ livré](https://github.com/jln-codes/gemapi-qgis/blob/1690d6242bab0019fdd1b159c574063d2024b3c5/dist/prestations_demo.qgz) et les projets vierges nouvellement générés désignent le widget `GemapiPatrimonyParent`. Pour un QGZ 0.9.4 existant, l’extension remplace en mémoire uniquement l’initialisation exacte produite par FORMULAIRES-01, lors de son activation ou du chargement des couches. Enregistrer le projet pour conserver la nouvelle présentation. Le fichier personnel n’est pas écrasé automatiquement ; une initialisation personnalisée différente est préservée et reste soumise à la politique habituelle de QGIS.

Les listes nécessitent l’extension active. Après désactivation ou mise à jour, rouvrir les fiches ; une ancienne fiche est désactivée et doit rester fermée après réactivation. En l’absence du composant, suivre la notice du formulaire et ne pas saisir de rattachement sous forme d’UUID. Les contraintes transactionnelles de la base restent inchangées.

## Cause et audit

Le QGZ 0.9.4 avait **27 initialisations actives** : 20 variantes de couches correspondant aux sept familles secondaires et sept couches structurantes. `form_layout.configure()` ajoutait à toutes `editforminit=gemapi_form`, une source Dialog et le code d’import puis d’appel du composant. Pour les structurants, ce code ne servait qu’au dimensionnement et à la présentation. Le formulaire QGIS demande la permission d’exécuter cette source lors de sa construction ; les formulaires des relations multiplient les constructions. Une permission ponctuelle ne supprime pas les demandes suivantes en mode Demander.

La recette précédente autorisait le Python dans son profil isolé : elle validait l’ergonomie et la persistance, mais masquait cette anomalie d’utilisation. Ce correctif retire cette préautorisation des deux bancs graphiques concernés.

Après génération 0.9.5 : **zéro initialisation de formulaire active**, zéro macro de projet et 20 références au type de widget enregistré. Le gabarit et les configurations non concernées peuvent garder le texte d’exemple Python inactif de QGIS, sans nom de fonction ni source exécutable. Les **71 actions Python explicites** du projet sont conservées : outils de digues et sections, prestations et suivi existant. Elles ne s’exécutent pas à l’ouverture d’un formulaire. Dans QGIS 3.44.13, leur branche `GenericPython` appelle le moteur Python lors du déclenchement de l’action, distinctement du contrôle de confiance des initialisations. Les 71 actions ne font pas l’objet d’une nouvelle recette exhaustive dans ce correctif.

L’[audit avant/après](recette-formulaires-01b/audit.json) conserve l’inventaire. Les formulaires et actions de surveillance, le module Prestations et le prototype QField ne sont pas modifiés.

## Solution qualifiée

`QgsGui.editorWidgetRegistry()` reçoit une fabrique `QgsEditorWidgetFactory`. Le `QgsEditorWidgetWrapper` porte une FK principale et déclare les alternatives avec `additionalFields()` ; `additionalFieldValues()` fournit leurs valeurs. Le signal `valuesChanged`, émis par `emitValueChanged()`, transmet le choix et les NULL à QGIS. Une seule représentation du rattachement figure dans le formulaire ; les autres FK n’ont pas de champ visible ni de widget concurrent dans sa disposition.

Le sélecteur PyQt de FORMULAIRES-01 est réutilisé. Il lit les couches du même fichier, y compris les objets présents dans la transaction native, sans écriture SQL directe. Le formulaire natif garde l’état modifié, l’annulation, la sauvegarde et les relations. L’interface de validation contrôle toujours l’existence du parent et l’exclusivité du rattachement avant sauvegarde. Objet autonome reste limité aux ouvrages particuliers et équipements de mesure.

Une particularité vérifiée dans les bindings 3.44 est que `updateValues` n’est pas exposée à Python. Une méthode Python portant ce nom ne suffit donc pas à restaurer les valeurs. Le wrapper utilise la méthode virtuelle exposée `setFeature()` pour reprendre toutes les FK, ainsi que `setValue()` pour la valeur principale. La qualification vérifie aussi une modification du commentaire seul : le parent doit rester enregistré, pas seulement apparaître correctement dans les listes.

Les tailles et présentations sont appliquées par l’extension lors de l’affichage du formulaire. Les structurants gardent leurs groupes, onglets, nomenclatures et relations, sans initialisation de projet. Aucun widget Qt Quick supplémentaire n’est nécessaire à ce correctif.

QGIS 3.44 ne propose pas de désenregistrement public d’une fabrique. Une seule fabrique demeure donc dans le registre jusqu’à la fermeture de QGIS ; à chaque activation, sa fonction de construction est remplacée par celle du module courant. À la désactivation, cette fonction est retirée, les sélecteurs ouverts sont invalidés et le filtre de présentation est déconnecté. La fabrique inactive ne construit qu’une notice, avec conservation des valeurs. Le déchargement avant `initGui()` est également protégé. Le banc vérifie l’identité de la fabrique, le nombre d’entrées du registre, le nouveau constructeur et la persistance après plusieurs rechargements.

Références : [registre PyQGIS 3.44](https://qgis.org/pyqgis/3.44/gui/QgsEditorWidgetRegistry.html), [fabrique](https://qgis.org/pyqgis/3.44/gui/QgsEditorWidgetFactory.html), [wrapper](https://qgis.org/pyqgis/3.44/gui/QgsEditorWidgetWrapper.html), [bindings exacts 3.44.13](https://github.com/qgis/QGIS/blob/final-3_44_13/python/gui/auto_generated/editorwidgets/core/qgseditorwidgetwrapper.sip.in), [initialisation du formulaire](https://github.com/qgis/QGIS/blob/final-3_44_13/src/gui/qgsattributeform.cpp), [contrôle de confiance](https://github.com/qgis/QGIS/blob/final-3_44_13/src/gui/qgsgui.cpp), [actions explicites](https://github.com/qgis/QGIS/blob/final-3_44_13/src/core/actions/qgsaction.cpp).

## Qualification Windows

Environnement : QGIS Desktop 3.44.13-Solothurn, Python 3.12.13, SQLite 3.53.4, SpatiaLite 5.1.0, Windows 10.0.26300.9974. Commandes exécutées exclusivement avec cmd.exe. Chaque processus graphique utilise son propre profil vierge et une copie de la démonstration sous audits ; aucun profil utilisateur n’est modifié.

Le banc ne définit plus SessionOnly, Always ni aucune approbation automatique. Il vérifie la politique Demander et surveille les boîtes Python : toute demande est comptée, refusée et fait échouer le contrôle. Il compare également les paramètres de sécurité avant et après. Les sept familles sont ouvertes plusieurs fois en création et modification ; les sept structurants sont ouverts en consultation et création. Les écritures sont relues par une connexion indépendante.

Les parcours couvrent : choix explicite sans présélection, changement de famille et de parent, NULL des FK alternatives, parent absent ou inexistant refusé, annulation, deux modes autonomes, modification attributaire conservant le parent et la géométrie, enfants observations depuis les relations, parent créé avant COMMIT, table attributaire, réouverture et identification, désactivation et réactivations. Un parcours complémentaire modifie le rattachement d’une partie physique depuis la relation d’une digue. Le banc du crayon natif contrôle une base vierge CC50 affichée en EPSG:4326, avec observation et photographie enfants.

Les trois parcours finaux sortent normalement avec code 0. **Zéro demande Python**, sans préautorisation et avec paramètres inchangés pour les parcours complet et de mise à niveau.

| Parcours | Affichages de formulaires observés | Demandes Python | Sortie |
| --- | --- | --- | --- |
| formulaires | 90 | 0 | Code 0 |
| mise-a-niveau | 30 | 0 | Code 0 |
| crayon | crayon, observation, photo | 0 | Code 0 |

[Résultats par famille](recette-formulaires-01b/resultats.json) · [Comptage complet](recette-formulaires-01b/formulaires-securite.json) · [Mise à niveau du QGZ 0.9.4](recette-formulaires-01b/mise-a-niveau-securite.json) · [Crayon natif](recette-formulaires-01b/crayon-securite.json).

La mise à jour réelle du ZIP 0.9.4 vers 0.9.5 passe également : trois rechargements, intégrité des archives, baux, fournisseurs ouverts, reprise après interruption et fermeture. Le test existant émet un ResourceWarning sur un collecteur intermédiaire, puis termine ses assertions avec code 0.

Captures réelles : [partie physique](recette-formulaires-01b/parties_physiques.png), [structure](recette-formulaires-01b/structures_constitutives.png), [ouvrage hydraulique](recette-formulaires-01b/ouvrages_hydrauliques.png), [ouvrage particulier](recette-formulaires-01b/ouvrages_particuliers.png), [équipement](recette-formulaires-01b/equipements_mesure.png), [cheminement](recette-formulaires-01b/cheminements.png), [végétation](recette-formulaires-01b/vegetation.png), [digue structurante](recette-formulaires-01b/digues-structurant-0.png).

Les six tests de présentation, matrice et mise à niveau ciblée, ainsi que les 33 tests existants de prestations, captures, PDF, chemins photo, sessions, contrats et modèle passent : **39 tests réussis**. Un test prouve qu’une initialisation personnelle différente n’est pas convertie et que la conversion connue est idempotente. Aucun contrôle d’intégrité n’a été assoupli.

Les essais intermédiaires sont conservés sous audits et ne sont pas comptés comme réussis lorsqu’ils échouent. Ils ont permis de corriger la réception d’une sélection vide lors du nettoyage de la table et le déchargement du plugin avant son initialisation. Un essai complet a subi une violation d’accès avant sa fin ; son origine n’est pas établie. Il n’est pas reproduit dans le parcours complet final ni dans le rejeu de mise à niveau et relations, qui ferment normalement QGIS et ne produisent aucune erreur asynchrone ou trace native. Cette réserve est conservée ; aucun correctif de QGIS ni qualification interactive humaine n’est revendiqué. Le premier essai du parcours relationnel complémentaire cherchait la couche cartographique au lieu de la couche auxiliaire de la relation : le banc a été corrigé puis rejoué avec persistance vérifiée. Le test de conversion utilise une copie de Montagny : l’ouverture initiale directe par le fournisseur ayant changé son empreinte, les octets canoniques ont été rétablis depuis le ZIP de référence puis vérifiés contre Git. Le livrable conserve l’empreinte originale.

## Distribution, périmètre et réserves

Le banc du crayon recherchait initialement le sélecteur par son ancien nom d’objet Qt. QGIS nomme le widget enregistré d’après sa FK principale : le banc le recherche désormais par sa classe, choisit explicitement Objet autonome et valide l’écriture. Le premier refus lié à cette recherche n’est pas compté comme réussite ; le rejeu final passe sans modification supplémentaire du plugin.

La base Montagny reste strictement identique : SHA-256 `f6cc60b5ae54ecec5eff36d7848ff89b4e3a273e1e45c91c1df2854045fd7802`. Le schéma, les photographies canoniques et les ressources QField sont identiques au commit de départ `af760cd`. Le projet conserve 67 couches et 184 relations. Le ZIP et le TAR embarqué portent les nouvelles empreintes du QGZ ; les contrôles de taille et SHA-256 restent obligatoires. Voir les [empreintes de livraison](recette-formulaires-01b/empreintes.json).

Linux demeure l’environnement canonique de construction ; cette archive est un ZIP **de recette Windows**. La construction et la qualification Linux 0.9.5 restent à effectuer. Les parcours décrits sont automatisés, même lorsqu’ils utilisent de vraies fenêtres QGIS ; la recette interactive de l’utilisateur reprend après livraison. L’audio matériel Windows reste hors périmètre et non qualifié.

Les autres observations de recette (contour et bassin, champs nom, relations sections/désordres, formulaire observations, urgence obligatoire) ne sont pas traitées. SURVEILLANCE-01 n’est pas commencé. La livraison est réservée à development ; main reste `cb862969d15a89e6fa7fd6a12c883b42783255cf`, legacy reste `103bd5ac6f77d0c7347f2a8dc349a2e4787ac9b2`.
