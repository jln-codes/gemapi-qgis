# Accueil GEMAPI

Cliquer sur l’icône de la barre d’outils. Dans un projet vide ou personnel, le panneau propose trois commandes et l’aide.

- **Créer une base** construit un dossier de projet vierge. Saisir un nom, cliquer sur **Parcourir…** pour choisir un dossier de travail existant, puis sélectionner un SCR de stockage (Lambert-93 ou CC42 à CC50). Le projet sera créé dans un nouveau sous-dossier portant son nom. Les autres projets du dossier de travail restent en place. QGIS ouvre le QGZ une fois la construction vérifiée.
- **Ouvrir une base** accepte un QGZ ou un fichier SQLite GEMAPI. Choisir le projet associé si plusieurs conviennent. Pour une base seule, confirmer la création du QGZ dans le même dossier que la base et sa photothèque.
- **Ouvrir la démo** ouvre une nouvelle copie de Montagny et recrée ses 123 fichiers photographiques à partir des 36 originaux embarqués. Vingt références restent volontairement indisponibles pour la recette PDF. Cette copie est temporaire.

QGIS demande quoi faire des modifications du projet courant avant son remplacement. Annuler conserve le projet ouvert. Avec une base compatible, le panneau affiche les prestations, les rapports, l’assistant et l’aide. Une base en lecture seule permet de consulter les fiches et les rapports. Si plusieurs bases GEMAPI sont présentes, retirer du projet les couches des bases secondaires pour retrouver les commandes métier.

Les copies temporaires sont nettoyées après libération des accès. « Enregistrer sous » peut encore faire pointer un QGZ vers la base temporaire. Pour un travail durable, créer sa propre base ou travailler dans une extraction personnelle de la livraison Montagny.

## Réorganiser le patrimoine

Sélectionner la fiche et vérifier son rattachement. **Modifier dans l’extension…** ouvre directement la fiche de suivi, de prestation ou de photographie. Dans le formulaire d’un désordre ou d’une observation, le choix du parent permet aussi de changer le rattachement. Pour un composant, **Transférer…** ouvre le choix du nouveau parent. **Réorganiser…** donne accès à **Reclasser** pour changer de famille et à **Changer la géométrie** pour changer de dimension, selon la fiche. En partant du catalogue, rechercher l’objet par sa désignation, son type ou son rattachement. Choisir la famille et le type de destination, puis le parent, présélectionné lorsqu’il reste compatible. Vérifier le bilan avant de confirmer. Lorsqu’un désordre devient un composant, le bilan indique le nombre d’observations dont l’urgence est remise à Indéfini après confirmation. La fiche reclassée doit être validée à nouveau.

Un désordre hérité doit recevoir un dessin propre avant reclassement. Une observation avec une urgence définie bloque également le reclassement du désordre. Si cette urgence est erronée, corrigez-la dans la fiche de l’observation avant de recommencer. Une correction de famille conserve les photos et les captures des prestations. Vérifier les collectes en cours avant confirmation. Toute intervention terrain sur un objet reclassé ou ses liens peut provoquer un conflit au retour.

Pour un cours d’eau, indiquer si nécessaire la provenance dans **Traçabilité → Origine de la donnée**.

## Technicien actif

Avant toute saisie, choisir **Extensions → gemapi-qgis → Technicien actif…**. Le panneau affiche le nom et le prénom du technicien choisi. Le choix reste mémorisé dans le profil QGIS pour ce fichier SQLite. La même commande permet de le changer entre deux sessions d’édition.

Dans un projet neuf, la commande permet de saisir le nom et le prénom du premier technicien. Les techniciens suivants sont gérés dans la couche **techniciens**. Un technicien désactivé reste lisible sur les fiches historiques. Les fiches, galeries et rapports restent consultables sans technicien actif.

Les onglets **Traçabilité** indiquent l’auteur de création et celui de dernière modification. Le champ Technicien de suivi de la prestation garde sa propre signification. Lors de la préparation d’un projet terrain, le technicien actif devient l’auteur de cette collecte. Le journal de retour indique séparément le technicien qui l’intègre.

# Assistant IA

Cliquer sur l’icône gemapi-qgis pour afficher le panneau, puis ouvrir **Assistant IA**
et décrire la prestation en français. Un second clic masque l’interface en conservant
la conversation et les brouillons ; le suivant restaure l’interface précédente.
Les correspondances exactes ou normalisées uniques sont prioritaires. Mistral
compare ensuite phonétiquement les noms complets, avec leur famille et leur parent.
Une correspondance phonétique complète et unique peut préremplir le brouillon ;
les autres cas demandent une clarification. Toutes les références et dates encore
manquantes sont présentées ensemble. Choisir les candidats, saisir les dates, puis
cliquer sur **Valider les corrections ensemble**. La date de fin manque ? Le champ
reste vide jusqu'à votre saisie. Rien n'est sauvegardé par cette validation.
Le récapitulatif local indique les champs reconnus et les informations encore nécessaires.
Des espaces différents ou une citation reformulée avec le parent ne demandent pas
de confirmation supplémentaire lorsque l'identité complète est vérifiée localement.
Un article extérieur au nom est accepté si la référence est unique. Deux références
identiques après normalisation restent à départager.
Un prénom seul, un nom incomplet ou des homonymes non départagés restent à préciser.
Une période explicite (par exemple « du 19 au 21 novembre 2026 ») renseigne les deux
dates après contrôle dans votre message. Une fin explicitement annoncée est
acceptée même si sa citation a été légèrement reformulée. Une fin prévue est acceptée pour une prestation
planifiée ou en cours et apparaît comme prévue. Le seul statut Terminé ne fournit
jamais une date de fin. Une date absente, incertaine ou contradictoire reste à vérifier.
Si un nom source est invérifiable, les autres champs restent dans le brouillon ;
seule la référence concernée demande un choix dans les listes, sans sélection automatique.
Décrire un bassin ou des dépôts ne constitue pas une demande de géométrie propre.
**Ouvrir le formulaire de création prérempli** ne sauvegarde rien : vérifier puis utiliser
**Enregistrer la prestation** dans le formulaire habituel. Le bouton de retour restitue
la conversation, conservée en mémoire pendant toute la session du plugin.

**Nouvelle prestation** (commande discrète en bas, raccourci **Alt+N** également
dans le formulaire) interrompt la dictée et les requêtes, puis prépare un brouillon
vide. Une seule confirmation protège une saisie non enregistrée. Refuser conserve
le brouillon et le formulaire. Les échanges restent visibles, séparés par
« Prestation abandonnée — nouvelle prestation », et ne sont pas réutilisés comme
contexte de la prochaine demande. Une sauvegarde réussie du formulaire issu de
l’assistant prépare automatiquement le brouillon suivant, sans confirmation ni
modification de la prestation déjà enregistrée.

**🎙 Dicter** active le microphone par défaut. **■ Arrêter et transcrire** envoie
le WAV à Voxtral ; **Annuler dictée** arrête sans envoyer. Après 60 secondes, la
capture s'arrête et l'audio est transcrit automatiquement. L'indicateur rouge
signale la capture ; pendant l'envoi, **Interrompre Voxtral** arrête la requête.
Le texte reconnu apparaît dans la saisie modifiable et dans l'historique.
Corriger puis cliquer sur **Envoyer** pour Mistral Small : il n'y a pas de soumission
automatique. Le clavier conserve le même brouillon. L'audio reste uniquement en
mémoire. En cas de microphone inaccessible, vérifier les autorisations de QGIS
et l'entrée par défaut du système, ou continuer au clavier.

**Réponses vocales**, désactivé par défaut, lit une phrase courte après la
vérification locale d'une proposition. Ce choix est conservé dans le profil QGIS.
Le récapitulatif texte reste affiché. **Arrêter la lecture** interrompt l'audio et
la requête TTS en cours. **Relire** réutilise la dernière réponse audio en mémoire,
ou la redemande à Voxtral si nécessaire, sans nouvel appel à Mistral Small.
Seule la courte phrase est transmise au TTS, sans noms, référentiels, UUID ou géométries.
Une nouvelle demande, une correction, la dictée, un nouveau brouillon ou le masquage
de l'assistant arrêtent l'ancienne réponse. Aucun audio n'est écrit sur disque.
Sans clé, réseau ou sortie audio utilisable, continuer au clavier : le brouillon
et le formulaire restent disponibles. Une réponse vocale ne sauvegarde jamais la prestation.

Le brouillon propose une seule cible patrimoniale parmi les familles du modèle. La prestation enregistrée conserve la géométrie dessinée ou récupérée sur cette cible. Les messages et les libellés nécessaires des référentiels et du patrimoine sont transmis à Mistral.
Les UUID, secrets et géométries restent locaux. Sélectionner le fichier privé avec **Fichier de clé Mistral…**
après installation ; la clé reste hors du plugin et de son ZIP. En cas d'échec ou de délai
dépassé, réessayer le message. Les appels Mistral ne bloquent pas la fenêtre.

# Aide — gemapi-qgis

Le plugin permet de créer, consulter, modifier et supprimer les prestations réalisées sur les cours d'eau, digues, aménagements hydrauliques et milieux naturels, ainsi que de produire des rapports PDF sur la base locale SpatiaLite.

La description est proposée dans la même analyse : elle conserve les précisions
métier complémentaires, sans répéter les champs structurés. Elle reste modifiable
dans le formulaire standard avant sauvegarde humaine.

## Navigation et retour à la carte

L’accueil compact est intégré en haut à droite du canevas, sans barre de titre
ni déplacement manuel. Il suit le redimensionnement et laisse la carte interactive
en dehors du panneau.
L’icône principale est cochable : un clic affiche le panneau, un second masque
les interfaces en conservant la saisie. Un nouveau clic restaure l’interface
précédente ; l’état enfoncé suit les fenêtres réellement visibles.
Il propose deux ensembles : Prestations (Créer une prestation, Gérer les prestations) et Suivi du patrimoine (Signaler un désordre, Consigner une observation, Gérer les fiches), avec un bouton Rapports commun, ainsi que Assistant IA et Aide.
Une seule fenêtre fonctionnelle est visible à la fois. Fermer une fiche non
sauvegardée revient à son écran d’origine après confirmation si nécessaire.
Après une sauvegarde réussie, le formulaire est masqué : la carte se centre sur
l’emprise enregistrée de la prestation et l’accueil
réapparaît. Sans géométrie exploitable, l’emprise est conservée et un message
non bloquant l’indique. Le plugin, la connexion et les caches restent chargés.
Créer une prestation démarre une nouvelle saisie ; une fiche d’édition est
relue à sa réouverture pour respecter le contrôle de version.

## Créer une prestation

Une nouvelle prestation propose le technicien actif comme responsable et la date locale du jour pour le début et la fin. Modifiez ces valeurs selon l’intervention. Le choix du responsable est indépendant de l’auteur enregistré dans la traçabilité.

Pour intervenir sur un seul équipement ou composant, choisissez-le directement comme **patrimoine principal**. Depuis sa fiche, ouvrez les relations, choisissez **Prestations directes** puis **Créer depuis cette fiche…**. L’onglet **Prestations associées** distingue les rattachements directs des interventions où cet objet est un composant secondaire.

**1. Localiser l'intervention**

En mode **Localisation saisie**, vous pouvez dessiner un point, une ligne ou un polygone. Les géométries multiples (multipoints, multilignes, multipolygones) sont également autorisées.

Chaque prestation possède une géométrie effective obligatoire. Un dessin propre reste indépendant. Les modes patrimoine principal et objets associés suivent les formes actuelles de leurs sources. Une ancienne capture conservée reste une géométrie propre avec sa provenance et sa date d’acquisition.

Le plugin assure le tracé Point, Ligne, Polygone et multipartie. L'accrochage
aux sommets et segments relève de la configuration native du projet QGIS : il
est désactivé dans les projets livrés et peut être activé dans QGIS si le
travail exige des sommets coïncidents. Le filtre **Distance** et la sélection
de localisation du plugin fonctionnent séparément de cet accrochage.

**2. Choisir le patrimoine**

Chaque prestation doit être rattachée à **un seul objet patrimonial**.

Vous pouvez choisir un cours d’eau, une digue, un milieu naturel, un ouvrage AH, une zone de stockage AH, un cours d’eau AH ou un composant du patrimoine. Les composants comprennent les parties physiques, structures constitutives, ouvrages hydrauliques, ouvrages particuliers, réseaux et équipements, équipements de mesure, cheminements et végétation. Un tronçon sert à l’analyse des prestations sur la digue.

Dans **Emprise et objets liés**, choisissez un mode.

- **Ensemble du patrimoine principal** suit la géométrie actuelle du patrimoine choisi.
- **Localisation saisie** utilise le dessin de la prestation.
- **Géométrie des objets liés sélectionnés** utilise uniquement les lignes cochées dans **Utiliser pour l’emprise**. Vous pouvez combiner des désordres et des composants de plusieurs familles.

Dans les trois modes, **Objets liés…** permet d’associer simultanément des désordres et des composants directs du patrimoine principal. Cocher une source crée aussi le lien. Décocher la source laisse le lien en place. Retirer le lien conserve l’objet lui-même.

Le filtre porte sur la date de début métier de l’objet, entre sept jours avant le début de la prestation et sept jours après sa fin. Modifiez les bornes ou cochez **Toutes les dates**. **Sans date** inclut les objets non datés. **Composants aussi** applique la période aux composants. **Tous les patrimoines** et **Désordres archivés inclus** élargissent la recherche de désordres. Les objets déjà liés restent visibles même hors période.

**Aperçu de l’emprise** calcule les mesures du mode choisi. Une correction de la description, des photographies ou des liens informatifs conserve la géométrie propre et le mode de localisation. Un changement des contributeurs actualise une emprise héritée. En cas de conflit, rechargez la fiche et vérifiez les sources.

La mesure cartographiée porte sur la géométrie effective. La quantité déclarée et son unité figurent séparément.

Le filtre **Distance** utilise le rayon configuré (500 m au départ). Il s'active
automatiquement après un dessin ou un clic avec **Activer la sélection sur la carte**.
Le dessin utilise toute la géométrie de la prestation ; le clic utilise un point
temporaire et ne modifie pas cette géométrie. Le dernier dessin ou clic définit
la référence. Modifier le rayon recalcule les propositions ; décocher Distance
suspend la restriction. Sans géométrie ni point cliqué, Distance est inactif.
Les propositions ne créent aucun rattachement automatiquement.

Les digues et les sections affichent leur désignation. Pour une section sans désignation, la fiche affiche celle de son AH et un identifiant court. Le sélecteur conserve l’UUID de l’objet choisi. La recherche de proximité utilise sa géométrie propre ; elle ne crée aucun rattachement automatiquement. Le cours d’eau principal d’une digue ou d’un AH est une association descriptive facultative, sans contrainte de proximité ni règle de revalidation.

**3. Renseigner la prestation**

Complétez les champs obligatoires (*), puis les informations utiles : dates, intervenants, nature des travaux, description, etc.

Dans **Photographies**, ajoutez plusieurs originaux, consultez leur aperçu et renseignez les métadonnées. Chaque acquisition reçoit son propre fichier, y compris si le même original est importé plusieurs fois. La galerie présente les prises de vue les plus récentes en premier. Sans date photographique, le tri utilise la date de l’observation ou la fin de la prestation, sans compléter la date manquante. Les égalités sont départagées par UUID. **Retirer la référence** retire seulement la fiche lors de l’enregistrement.

Enregistrez la prestation.

## Gérer les prestations

Recherchez une prestation à l'aide des filtres, puis ouvrez sa fiche pour la consulter ou la modifier.

Un fichier ouvert en lecture seule permet de consulter la fiche. Le formulaire est modifiable lorsque le fichier est accessible en écriture. Pour une prestation visible sur la carte,
l'action **Modifier cette prestation** des couches points, lignes et polygones
ouvre directement le même formulaire ; fermez-le pour revenir à QGIS. La
consultation des huit mesures stockées reste disponible dans le formulaire
QGIS natif des couches cartographiques et dans **Prestations (fiches)**.

Pour supprimer une prestation, sélectionnez-la dans le gestionnaire et
cliquez sur **Supprimer**. Vérifiez le libellé et l'UUID dans la confirmation :
la suppression est définitive. **Non** annule sans écriture. Si la prestation
a été modifiée ou supprimée depuis la recherche, actualisez la liste avant
de recommencer. Retirez d’abord les références photographiques de la prestation. Son patrimoine, ses référentiels et les fichiers restent disponibles.

## Produire un rapport

Choisissez aucune photo, la dernière ou les deux dernières (par défaut) pour chaque prestation. Les fiches détaillées présentent la carte de l’emprise enregistrée à sa date de capture et les photographies disponibles. Le rapport synthétique regroupe les prestations selon les filtres choisis. Le registre des observations inclut les observations directes et celles rattachées à un désordre. Le bilan par tronçon utilise les intersections avec le découpage métrique des digues. Une prestation traversant deux tronçons compte une seule fois dans le total général. Les quantités déclarées conservent leurs unités.

Les regroupements AH suivent les rattachements explicites aux ouvrages, stockages, sections et objets liés. Les regroupements par cours d’eau suivent les associations descriptives renseignées dans les digues et les AH. Une intersection spatiale ne crée aucun rattachement patrimonial.

Le bilan distingue fiches, parties géométriques, points, longueurs, surfaces et quantités déclarées par unité. Une quantité est comptée une seule fois par prestation dans le total global et n’est pas ventilée entre tronçons. Les intersections sont réunies au sein d’une même fiche ; les interventions distinctes restent distinctes.

## Utilisation dans QGIS

Les couches et tables attributaires permettent de consulter les données et leurs relations.

Dans la table attributaire, activez le crayon puis choisissez **Ajouter une entité par formulaire…** pour renseigner un prestataire, un technicien, un type de prestation, un système ou un aménagement hydraulique. Validez la fiche, puis enregistrez le groupe de modifications dans QGIS. Annuler la fiche laisse les autres modifications en cours. Les quatre codes de statut sont prédéfinis.

Pour saisir le patrimoine, sélectionnez sa couche de points, de lignes ou de polygones, activez le crayon puis **Ajouter une entité**. Chaque sous-groupe de composants réunit les géométries et la couche **(fiches)** pour corriger les attributs. Depuis une fiche de prestation ou de désordre, **Ouvrir dans l’extension…** affiche directement son éditeur. Pour les écritures régulières, utilisez Prestations ou Suivi du patrimoine. Leurs couches Desktop sont en lecture seule. Enregistrez ou abandonnez explicitement le groupe de modifications natives avant une écriture spécialisée.

Le plugin lit la base SpatiaLite des couches de prestations du projet. Gardez le QGZ, le fichier SQLite et le dossier de photos dans le même dossier. Le menu **Technicien actif…** permet de choisir l’auteur des modifications.


## Mises en page cartographiques

Les cartes A3 automatiques sont accessibles dans le gestionnaire de mises en page de QGIS. Elles évoluent après validation des patrimoines structurants et utilisent les couches vivantes des désordres. Enregistrez le projet QGZ pour les conserver. Dupliquez une carte sous un autre nom pour préserver une version personnelle. Dans **Actualiser le projet actuel…**, l’option **Restaurer la configuration standard…** restaure les cartes automatiques après aperçu et confirmation.

## Digues et cours d’eau AH

Utilisez les formulaires natifs et les outils de numérisation QGIS pour les opérations ordinaires. Dans Relations du parent direct, **Créer depuis cette fiche…** préremplit le rattachement. Les cours d’eau AH possèdent une désignation physique et une longueur calculée distincte.

Depuis la fiche de la digue, ouvrez **Gestion des tronçons…**. **Ajouter une séparation** permet de cliquer sur le tracé, même entre deux sommets. Le premier clic crée deux tronçons couvrant toute la digue. Pour déplacer une limite, sélectionnez le tronçon qui commence à cette limite puis **Déplacer la séparation**. Vous pouvez aussi saisir directement son début en mètres. Contrôlez l’aperçu sur la carte avant d’enregistrer. Échap annule le pointage.

Retirer un tronçon intérieur partage sa longueur entre ses voisins. À une extrémité, le voisin récupère toute la longueur. La segmentation ne change jamais la géométrie de la digue. Pour une correction volontaire, utilisez **Modifier le tracé…** depuis la fiche de digue et revérifiez les bornes sur le nouveau tracé orienté.

Les **Réseaux et équipements** ont trois listes indépendantes. Renseignez la nature, le service et l’implantation si connus. Sans désignation, le code de nature sert de préfixe, par exemple CAN-1. Une visite directe du patrimoine conserve une urgence indéfinie. Le choix de l’urgence apparaît pour les observations de désordre.

## Cours d’eau

La fiche affiche l’orientation confirmée, le nombre calculé de composantes et la qualification calculée (orientation et composante unique). Une modification géométrique invalide l’orientation. Ces informations ne constituent pas un prérequis nouveau pour saisir une prestation ; le cours d’eau principal d’une digue ou d’un AH reste descriptif.

## Formulaires patrimoniaux

Ouvrir une entité de la couche des systèmes d’endiguement ou des aménagements hydrauliques. **Synthèse** présente les compteurs des objets enregistrés. Les désignations sont informatives ; utiliser Relations pour consulter les enfants directs dans une liste native filtrée. Pour saisir les informations administratives, utiliser **Fiche**. L’AH affiche le total des stockages en hectares, mètres carrés et kilomètres carrés. Chaque stockage présente son aire dans les mêmes unités. Les formulaires des deux périmètres territoriaux présentent leur aire en kilomètres carrés.

À la création d’un objet secondaire en édition native, choisir **Famille du patrimoine**, puis **Patrimoine de rattachement**. Chaque objet secondaire exige exactement un parent. Pour modifier ensuite les caractéristiques, ouvrir la fiche et activer le crayon QGIS.

Dans **Relations**, choisissez une famille puis **Créer depuis cette fiche…**. Cette commande préremplit le parent d’un enfant patrimonial, d’une prestation, d’un désordre ou d’une observation directe lorsque le rattachement est autorisé. Dans l’onglet **Historique** d’un désordre, **Ajouter une observation…** ouvre la saisie rattachée au désordre. Les commandes de l’extension exigent un parent enregistré et un projet maître modifiable hors édition native. Pour une numérisation patrimoniale, la fiche s’efface temporairement. Utilisez **Annuler et revenir à la fiche** dans la barre de messages ou la touche Échap pour interrompre le dessin. Depuis la fiche d’un objet déjà rattaché, **Transférer…** affiche le parent enregistré et la destination proposée.

Les listes utilisent les objets du projet, y compris les parents déjà créés dans sa transaction non encore enregistrée. Les composantes AH indiquent leur AH ; les homonymes reçoivent une référence complémentaire. Les UUID et révisions sont en lecture seule dans Traçabilité. Les astérisques signalent les champs obligatoires ; les contraintes de la base restent applicables.

Le composant est fourni par l’extension active : aucune autorisation de macros ou de fonctions Python de projet n’est nécessaire à ces formulaires. Conserver la politique de sécurité habituelle de QGIS. L’extension ne change jamais la politique Python du profil. Si les deux listes ne sont pas visibles, la notice de rattachement explique de fermer la fiche et d’activer l’extension. Après désactivation ou rechargement, rouvrir les fiches ; ne pas poursuivre dans une ancienne fiche. Le changement de rattachement en modification multiple n’est pas proposé : traiter les fiches une par une.

Dans **Relations**, choisir la famille puis **Ouvrir la fiche** : la table native filtrée s’ouvre en mode formulaire, positionnée sur l’enfant sélectionné. Utiliser sa liste d’entités pour consulter les autres enfants. Les filtres de couche et sélections préexistants sont conservés ; un filtre utilisateur peut donc masquer certains enfants. Chaque ouverture crée une table native indépendante, sans remplacer une table déjà ouverte. Le fil d’Ariane reste informatif. Dans les fiches patrimoniales, **Photographies** présente les images des observations directement rattachées à l'objet consulté, par pages de douze. Les photos des objets enfants, des désordres et des prestations restent accessibles depuis leurs propres fiches. Les prestations conservent leur fenêtre de saisie dédiée. Les outils de tracé des digues et cours d’eau AH restent disponibles. La création des patrimoines structurants demeure une opération Desktop.
# Suivi du patrimoine

À la création d’un composant ou d’un désordre, laissez la désignation vide pour enregistrer un nom numéroté sur la digue, l’AH ou le site. Par exemple, Piézomètre-1 ou EMB-1. Vous pouvez ensuite le modifier. Un transfert conserve ce nom.

Renseignez le **Début du suivi** du patrimoine. La date du jour proposée à la création peut être corrigée. La fin reste facultative et ne peut précéder le début. Chaque objet possède sa propre période, indépendante de celle du parent. Ces dates ne s’appliquent pas aux cours d’eau génériques et restent facultatives sur les tronçons.

La date locale du jour est proposée lors d’une nouvelle observation ou d’un nouveau signalement. La date de fin d’un désordre reste à renseigner si elle est connue. À l’ajout d’une photo, la date de prise de vue EXIF est reprise lorsqu’elle peut être lue. Sinon, la date reste vide. Ces dates restent modifiables.

Depuis l’accueil, **Signaler un désordre** et **Consigner une observation** ouvrent directement leur saisie. **Gérer les fiches** permet la recherche et le suivi. **Signaler un désordre** demande un patrimoine de rattachement, des caractéristiques et, si nécessaire, un dessin propre. Pour rattacher un désordre ou une observation, utilisez les sélecteurs ou **Choisir le patrimoine sur la carte…**. Le clic propose les candidats dans un rayon ajustable. Sélectionnez-en un et confirmez. Échap rend la main à l’outil précédent. Pour un désordre, l’onglet **Localisation** permet de dessiner une forme propre, ou de la retirer pour suivre le patrimoine. Vous pouvez ajouter une première observation et plusieurs photographies dans les onglets suivants. L’urgence concerne l’observation ; son défaut est « Indéfini ».

La date de début du désordre est obligatoire. Une observation du désordre peut être postérieure à sa fin, jamais antérieure à son début. Elle suit toujours la géométrie effective du désordre.

Sur un patrimoine, enregistrez directement l’observation pour suivre la localisation du parent. Pour préciser le lieu, utilisez **Localiser l'observation…**. Dessinez un point, une ligne ou une surface et, si nécessaire, ajoutez des parties. Rouvrez l’observation pour redessiner ou choisir **Retirer la localisation propre**. Enregistrez le changement. Seules les observations avec dessin possèdent leur propre représentation sur la carte.

Pour un désordre déjà connu, recherchez sa désignation, sélectionnez-le puis choisissez **Ajouter une observation**. Cette action enrichit son historique sans créer un autre désordre. **Modifier** corrige l’enregistrement choisi, sans créer un nouvel événement. **Consigner une observation** permet une observation directe d’un patrimoine, même sans désordre.

Démarrer ces parcours depuis le module Suivi du patrimoine, avec ses sélecteurs ou **Choisir le patrimoine sur la carte…**. Les fiches patrimoniales donnent accès aux prestations directes. La saisie des désordres et des observations relève du module Suivi du patrimoine. Les désordres disposent de deux onglets indépendants, **Historique** et **Photographies**. La galerie réunit les photos de leurs observations, avec un lien vers l'observation d'origine. Les observations et prestations présentent leurs propres photos. Les miniatures sont chargées à l'ouverture de l'onglet. Une date de prise de vue inconnue reste absente même si la date de l'observation sert au classement. Les fiches de consultation sont en lecture seule ; les corrections passent par le module Suivi du patrimoine. Enregistrez ou annulez vos éditions natives QGIS avant une écriture depuis le module. La géométrie d’un désordre n’est pas changée par une simple correction attributaire.

Dans **Photographies**, sélectionnez plusieurs fichiers depuis n’importe quel dossier, puis renseignez leurs désignations et commentaires individuels. Les copies sont effectuées lors de l’enregistrement, dans le dossier `medias/` du projet, sans modifier les originaux. **Retirer la référence** modifie le brouillon. Une photographie déjà enregistrée conserve son fichier lors de la validation. La galerie donne accès à la fiche individuelle et à la visionneuse. Corrigez les métadonnées dans le module indiqué par le bandeau de la fiche.

Après une interruption, le bouton **Examiner les imports interrompus** propose de vérifier les lots incomplets. Il demande confirmation avant de retirer des copies intactes sans référence ; les images référencées ou modifiées sont conservées. Gardez une sauvegarde du dossier complet du projet avec sa base et ses photos. Les brouillons non enregistrés ne constituent pas une sauvegarde durable.

Dans la galerie d’une observation enregistrée, choisissez la photographie puis **Corriger les métadonnées…** ou **Retirer la référence…**. Le chemin enregistré et l’identité restent conservés lors d’une correction. Retirer une référence conserve toujours le fichier physique.

Depuis une fiche enregistrée ou la gestion du suivi, ouvrir **Cycle de vie**. Les commandes suppriment la branche, archivent à la date choisie, désarchivent, valident ou remettent à vérifier. La suppression depuis la gestion des prestations ou du suivi ouvre le même aperçu. Déployer un groupe du bilan pour consulter les fiches, les liens retirés et les objets conservés affectés. Annuler pour garder les données en l’état. Le dernier contributeur d’une prestation conservée en mode ASSOCIATIONS bloque la suppression. Modifier d’abord cette prestation dans son parcours habituel.

Le désarchivage efface aussi les dates historiques des descendants éligibles. La validation descendante inclut les fiches archivées. Les commandes requièrent le projet maître, un technicien actif et une session native terminée. Les suppressions de références photographiques conservent les fichiers.

Chaque utilisateur travaille sur sa propre base SQLite. Conservez une sauvegarde du dossier complet. La combinaison future de bases nécessitera un traitement explicite des conflits.

## Rapports de suivi du patrimoine

Dans le panneau principal, ouvrez **Rapports**, puis sélectionnez **Suivi du patrimoine**.
Choisissez **Fiches de désordres** ou **Rapport synthétique**. La génération prend
en compte les données enregistrées. Les désordres actifs sont proposés par défaut.
Le filtre d’état permet également de sélectionner les désordres archivés.

Pour les prestations, choisissez **Fiches de prestations** ou **Rapport synthétique**.
Les fiches présentent les effectifs associés et l’origine de l’emprise.
Activez **Inclure la liste des objets associés** pour ajouter les désignations
par famille dans les annexes de chaque fiche.


Vous pouvez combiner plusieurs valeurs dans chaque filtre. Les critères
distincts se croisent. L’urgence correspond à la dernière observation liée au
désordre. **Jamais observé** distingue l’absence d’observation de la valeur
**Indéfini**. Les communes correspondent aux intersections avec la géométrie
du désordre. Les groupes communaux peuvent se recouper.

Les fiches commencent chacune sur une nouvelle page. Par désordre, choisissez aucune photo, les N dernières, la première et la dernière ou toutes. Une photo unique apparaît une seule fois.
**Sans fond (hors ligne)** conserve la géométrie du désordre et, lorsqu’il est
visible dans le cadre, le patrimoine de rattachement. Pendant la génération
Suivi du patrimoine, **Annuler la génération** conserve le fichier de destination
s’il existait déjà. Sélectionnez **Ouvrir le PDF** après la génération pour
l’afficher dans le lecteur configuré sur votre poste.
