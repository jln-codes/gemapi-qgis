# Recette coordonnée 920 • gemapi-qgis 0.9.51

Préparer et réintégrer les missions au format 14 avec une base SQLite 920. Le projet, le GeoPackage et le bordereau identifient l’édition. Toute autre édition ou mission sans cette identification est refusée. Conserver la base et le bordereau de départ, y compris pour les missions 920/14 déjà préparées. Le format prend en charge les catégories de prestation et le signalement de végétation invasive.

## Préparer au bureau

1. Dans QGIS 3.44, installer le ZIP gemapi-qgis. Pour une mise à jour, désinstaller d’abord l’ancienne extension QField indépendante puis mettre à jour l’extension Desktop. Vérifier les deux commandes terrain dans **Extensions → gemapi-qgis**. Ouvrir la démonstration ou une base 920, enregistrer les modifications en cours et choisir le technicien actif.
2. Choisir **Extensions → gemapi-qgis → Préparer un projet terrain…**. Depuis la démonstration temporaire, créer une copie permanente. Conserver cette copie pendant toute la mission. Choisir un projet complet ou une sélection par objets, communes ou emprise. Vérifier les effectifs et le nombre de prestations verrouillées.
3. Conserver au bureau le dossier `terrain/` avec les bordereaux. Transmettre uniquement le ZIP de la mission. Les ZIP Montagny fournis séparément sont des exercices autonomes de saisie. Pour essayer le retour, préparer sa propre mission depuis la démo permanente.

## Collecter hors connexion

Les nouvelles missions regroupent les couches de composants par famille et montrent les limites et noms des tronçons. Les missions existantes conservent leur légende et leurs symboles.

Importer le ZIP dans QField, ouvrir le projet et autoriser son extension QML de projet après vérification de sa provenance. Le groupe **Fonds de carte** propose OpenStreetMap. Ouvrir ce groupe et toucher l’œil de la couche dans la légende pour l’activer ou le désactiver. Laisser ce fond décoché hors connexion. Le contour du bassin versant est visible au départ lorsqu’il existe, même en mission sélective. Le choix du dernier fichier disponible par fiche privilégie la date de prise de vue puis, si elle manque, la date d’observation ou la fin de prestation. Les égalités sont départagées par UUID croissant.

- Depuis une digue, un autre patrimoine admissible ou un composant, choisir **Depuis cet objet → Créer une prestation**. Le rattachement est déjà rempli. Pour une intervention sur un seul composant, partir directement de sa fiche. Depuis un désordre, la même commande reprend son patrimoine direct et présélectionne le désordre comme objet associé.
- Pour commencer depuis les commandes natives, sélectionner la couche **Prestations** dans le sélecteur de numérisation et ajouter une fiche. Renseigner la famille et le patrimoine de rattachement. Depuis chaque point d’entrée, utiliser **Emprise et associations** dans l’onglet **Prestation**.
- Choisir **Reprendre l’emprise du patrimoine**, **Dessiner l’emprise sur la carte** ou **Utiliser la géométrie des objets associés**. Cocher les objets à associer. Dans le dernier mode, cocher aussi **Emprise** sur les objets dont la géométrie doit être utilisée. Les composants et désordres cochés peuvent contribuer ensemble. Un désordre présélectionné ne contribue que si vous le choisissez explicitement.
- **Période** utilise les dates de début des désordres. La période initiale s’étend du début de prestation moins sept jours à la fin plus sept jours. Modifier les bornes ou désactiver le filtre. Les objets non datés sont inclus par défaut, le filtrage des composants est facultatif. Les objets déjà liés restent disponibles hors période.
- Pour sélectionner directement un composant, le cocher puis choisir **Rattacher directement à ce composant**. La fiche de prestation se réaffiche avec le composant comme patrimoine principal. Son emprise est présélectionnée si elle est disponible. Les autres champs saisis sont conservés. Une prestation créée depuis la fiche d’un composant reprend la même présélection.
- Choisir **Appliquer à la fiche**, remplir les champs métier et valider. En mode dessin, la prestation se rouvre automatiquement sur **Emprise et associations**. Choisir **Dessiner…**, puis Point, Ligne ou Surface. En cas d’interruption, reprendre le dessin ou utiliser **Abandonner la création**. Les photographies d’une nouvelle prestation à dessiner sont accessibles après le dessin.
- Sur la fiche d’un désordre, **Associer à une prestation existante** propose les prestations disponibles du même patrimoine. La recherche peut être étendue à la mission. Le nouveau lien est informatif. **Prestations associées** permet de consulter les prestations liées.
- Depuis une représentation cartographique, ouvrir la prestation propriétaire. Les représentations historiques montrent le cliché de départ. Après changement des sources, retrouver la fiche dans **Prestations**. La nouvelle géométrie associative sera calculée au bureau. Les modifications de liens non contributifs préservent la capture historique.
- Les prestations dont des objets liés sont restés au bureau permettent seulement de corriger désignation, description, statut, quantité, unité et photographies. Préparer une mission avec tous les objets liés pour changer le rattachement, l’emprise, les associations ou supprimer la prestation.
- Dans **Suivi du patrimoine**, saisir les désordres puis les observations, ou consigner une observation directement sur un patrimoine. Ajouter les photos depuis la fiche de prestation ou d’observation. Une référence retirée laisse le fichier historique au bureau.
- Enregistrer normalement l’observation. Si elle concerne directement le patrimoine, sa fiche propose **Localisation facultative**. Ajouter un seul dessin de type point, ligne ou surface. Modifier le dessin sur sa couche ou le supprimer pour suivre à nouveau le parent. Retirer le dessin avant de changer de dimension ou de rattacher l’observation à un désordre. La suppression du dessin conserve la fiche et ses photographies.
- Vérifier la date de début du suivi proposée à la création du patrimoine et la modifier si nécessaire. Laisser la fin vide ou choisir une date égale ou postérieure au début.
- Renseigner le début du désordre au plus tard à la date de sa première observation. Une visite après la fin reste possible. Si une date ou une localisation est devenue incompatible au bureau, traiter le conflit avant de reprendre le retour.
- Pour une prestation ou un désordre, choisissez la catégorie puis le type. Si vous changez de catégorie, vérifiez le nouveau type avant d’enregistrer.
- Sur une fiche de végétation, cochez **Végétation invasive** pour signaler ce caractère. Cette case est décochée à la création. Elle ne crée aucun désordre et reste indépendante du désordre « Végétation invasive ».
- À la création d’un désordre ou d’un composant secondaire, laisser la désignation vide pour la numéroter à l’enregistrement. La série dépend de la famille et du type sur la digue, l’aménagement hydraulique ou le milieu naturel. Le choix unique « Indéfini » est disponible dans toutes les catégories de désordres. Une absence de type et ce choix partagent la même série IND-1, IND-2, etc. Vous pouvez personnaliser la désignation. Un transfert ou un changement de type ultérieur ne renumérote rien.

## Identifier sur la carte

Un appui identifie les entités des couches métier visibles. Le contour administratif, les communes, le bassin versant et le fond de carte s’affichent selon les choix de légende sans apparaître dans les résultats. Les digues et les tronçons sont consultables depuis la carte lorsque leur couche est visible.

Pour conserver l’échelle après identification, désactiver **Zoom automatique sur l’entité identifiée** dans les paramètres généraux de QField. Depuis une fiche identifiée, la même préférence est accessible dans **⋮ → Zoom automatique sur l’entité**.

## Réintégrer

Fermer la mission et exporter son dossier complet depuis QField. Dans le projet permanent d’origine, choisir **Extensions → gemapi-qgis → Réintégrer une collecte…** puis le dossier ou le ZIP du retour. Vérifier le bilan avant confirmation. En cas de déplacement du bordereau, fournir exclusivement celui de cette mission. Un conflit bloque le lot entier. Si un objet a changé de famille au bureau, contrôler les saisies concernées, notamment observations, photos et associations. Une fiche inchangée sans incidence sur les saisies peut rester dans la mission. Conserver le retour original et les journaux.

Après un reclassement, la photo d’une observation conservée peut suivre son observation. Pour une nouvelle observation compatible, vérifiez dans le bilan le patrimoine proposé et sa nouvelle famille avant de choisir **Confirmer la reprise et réintégrer le lot**. L’annulation conserve la collecte. Une urgence autre qu’Indéfini sur un composant, une cible incertaine ou un nouveau lien vers l’ancienne famille bloquent le lot. Gardez les fichiers terrain et faites examiner la saisie concernée avant toute nouvelle tentative.

Le technicien de terrain doit encore être actif. Une nouvelle reprise du patrimoine doit correspondre à sa géométrie lors du retour. Toute modification concurrente incompatible des sources d’une nouvelle emprise associative doit être résolue avant intégration. Si deux missions ont attribué le même numéro sur un même patrimoine, le retour en conflit est refusé. Personnaliser la désignation de la nouvelle fiche dans QField, conserver son UUID et réessayer.

Les nouvelles acquisitions utilisent les dossiers patrimoniaux sous `medias/`. Les projets de mission conservent les dimensions des nouvelles photos. Le réglage natif de QField limite une dimension en pixels et utilise une qualité JPEG fixe lors du redimensionnement. La taille obtenue dépend du contenu photographié.


Sur la carte, le bouton **Toutes** de la barre des extensions utilise les couches métier identifiables du projet. Basculer sur **Couche active** pour limiter l’identification à la couche choisie dans la légende ou la barre native de numérisation. Le mode **Toutes** rétablit les drapeaux initiaux. Les couches de contexte restent exclues.
