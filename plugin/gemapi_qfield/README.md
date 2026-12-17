# Recette coordonnée 917 • gemapi-qgis 0.9.38 et gemapi-qfield 0.9.4

Ces candidats préparent au format terrain 11. Les missions antérieures restent attachées à leur couple de départ. Le format 11 inclut le filtre de catégorie des prestations et le signalement de la végétation invasive. Achever les missions 915 aux formats 8 et 9 avec leurs bases et extensions d’origine avant conversion. Pour toute mission 911 en circulation, conserver la base, son dossier terrain et les bordereaux avec gemapi-qgis 0.9.27 et gemapi-qfield 0.5.1. Terminer ses retours au format 6 dans cet environnement avant de convertir la base. Pour les missions 913 au format 7, terminer de même avec gemapi-qgis 0.9.31 et gemapi-qfield 0.6.0 sur la base de départ. Il n’existe aucune conversion automatique des missions.

## Préparer au bureau

1. Dans un profil QGIS 3.44 distinct, installer les ZIP des deux extensions dans cet ordre. Ne pas activer en parallèle l’ancienne extension GEMAPI Terrain. Ouvrir la démonstration ou une base 917, enregistrer les modifications en cours et choisir le technicien actif.
2. Choisir **QField → Préparer un projet terrain…**. Depuis la démonstration temporaire, créer une copie permanente. Conserver cette copie pendant toute la mission. Choisir un projet complet ou une sélection par objets, communes ou emprise. Vérifier les effectifs et le nombre de prestations verrouillées.
3. Conserver au bureau le dossier `terrain/` avec les bordereaux. Transmettre uniquement le ZIP de la mission. Les ZIP Montagny fournis séparément sont des exercices autonomes de saisie. Pour essayer le retour, préparer sa propre mission depuis la démo permanente.

## Collecter hors connexion

Importer le ZIP dans QField, ouvrir le projet et autoriser son extension QML de projet après vérification de sa provenance. Le groupe **Fonds de carte** propose OpenStreetMap sur demande en ligne. Laisser ce fond décoché hors connexion. Le contour du bassin versant est visible au départ lorsqu’il existe, même en mission sélective. Le choix du dernier fichier disponible par fiche privilégie la date de prise de vue puis, si elle manque, la date d’observation ou la fin de prestation. Les égalités sont départagées par UUID croissant.

- Depuis une digue, un autre patrimoine admissible ou un composant, choisir **Depuis cet objet → Créer une prestation**. Le rattachement est déjà rempli. Pour une intervention sur un seul composant, partir directement de sa fiche. Depuis un désordre, la même commande reprend son patrimoine direct et présélectionne le désordre comme objet associé.
- Pour commencer depuis les commandes natives, sélectionner la couche **Prestations** dans le sélecteur de numérisation et ajouter une fiche. Renseigner la famille et le patrimoine de rattachement. Depuis chaque point d’entrée, utiliser **Emprise et associations** dans l’onglet **Prestation**.
- Choisir **Reprendre l’emprise du patrimoine**, **Dessiner l’emprise sur la carte** ou **Utiliser la géométrie des objets associés**. Cocher les objets à associer. Dans le dernier mode, cocher aussi **Emprise** sur les objets dont la géométrie doit être utilisée. Une seule catégorie de contributeurs est autorisée. Un désordre présélectionné ne contribue que si vous le choisissez explicitement.
- **Période** utilise les dates de début des désordres. La période initiale s’étend du début de prestation moins sept jours à la fin plus sept jours. Modifier les bornes ou désactiver le filtre. Les objets non datés sont inclus par défaut, le filtrage des composants est facultatif. Les objets déjà liés restent disponibles hors période.
- Choisir **Appliquer à la fiche**, remplir les champs métier et valider. En mode dessin, la prestation se rouvre automatiquement sur **Emprise et associations**. Choisir **Dessiner…**, puis Point, Ligne ou Surface. En cas d’interruption, reprendre le dessin ou utiliser **Abandonner la création**. Les photographies d’une nouvelle prestation à dessiner sont accessibles après le dessin.
- Sur la fiche d’un désordre, **Associer à une prestation existante** propose les prestations disponibles du même patrimoine. La recherche peut être étendue à la mission. Le nouveau lien est informatif. **Prestations associées** permet de consulter les prestations liées.
- Depuis une représentation cartographique, ouvrir la prestation propriétaire. Les représentations historiques montrent le cliché de départ. Après changement des sources, retrouver la fiche dans **Prestations**. La nouvelle géométrie associative sera calculée au bureau. Les modifications de liens non contributifs préservent la capture historique.
- Les prestations dont des objets liés sont restés au bureau permettent seulement de corriger désignation, description, statut, quantité, unité et photographies. Préparer une mission avec tous les objets liés pour changer le rattachement, l’emprise, les associations ou supprimer la prestation.
- Dans **Suivi du patrimoine**, saisir les désordres puis les observations, ou consigner une observation directement sur un patrimoine. Ajouter les photos depuis la fiche de prestation ou d’observation. Une référence retirée laisse le fichier historique au bureau.
- Pour une prestation ou un désordre, choisissez la catégorie puis le type. Si vous changez de catégorie, vérifiez le nouveau type avant d’enregistrer.
- Sur une fiche de végétation, cochez **Végétation invasive** pour signaler ce caractère. Cette case est décochée à la création. Elle ne crée aucun désordre et reste indépendante du désordre « Végétation invasive ».
- À la création d’un désordre ou d’un composant secondaire, laisser la désignation vide pour la numéroter à l’enregistrement. La série dépend de la famille et du type sur la digue, l’aménagement hydraulique ou le site terrestre. Le choix unique « Indéfini » est disponible dans toutes les catégories de désordres. Une absence de type et ce choix partagent la même série IND-1, IND-2, etc. Vous pouvez personnaliser la désignation. Un transfert ou un changement de type ultérieur ne renumérote rien.

## Identifier sur la carte

Un appui identifie les entités des couches métier visibles. Le contour administratif, les communes, le bassin versant et le fond de carte s’affichent selon les choix de légende sans apparaître dans les résultats. Les digues et les tronçons virtuels sont consultables depuis la carte lorsque leur couche est visible.

Pour conserver l’échelle après identification, désactiver **Zoom automatique sur l’entité identifiée** dans les paramètres généraux de QField. Depuis une fiche identifiée, la même préférence est accessible dans **⋮ → Zoom automatique sur l’entité**.

## Réintégrer

Fermer la mission et exporter son dossier complet depuis QField. Dans le projet permanent d’origine, choisir **Réintégrer une collecte…** puis le dossier ou le ZIP du retour. Vérifier le bilan avant confirmation. En cas de déplacement du bordereau, fournir exclusivement celui de cette mission. Un conflit bloque le lot entier. Conserver le retour original et les journaux.

Le technicien de terrain doit encore être actif. Une nouvelle reprise du patrimoine doit correspondre à sa géométrie lors du retour. Toute modification concurrente incompatible des sources d’une nouvelle emprise associative doit être résolue avant intégration. Si deux missions ont attribué le même numéro sur un même patrimoine, le retour en conflit est refusé. Personnaliser la désignation de la nouvelle fiche dans QField, conserver son UUID et réessayer.

Une mission 914 reste à terminer avec sa base et ses extensions de départ. Le bordereau identifie le format et le modèle canonique exact. Les nouvelles acquisitions utilisent les dossiers patrimoniaux sous `medias/`. Les missions 915 déjà parties au format 8 conservent la convention `photos/`.
