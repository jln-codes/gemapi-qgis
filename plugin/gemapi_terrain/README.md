# GEMAPI Terrain 0.1.2

Installer cette extension avec gemapi-qgis 0.9.19. Ouvrir un projet GEMAPI 909 et sélectionner le technicien actif.

1. Choisir **Préparer un projet terrain…** puis donner un intitulé à la mission. Depuis la démonstration temporaire, cette commande propose d’abord de copier le projet ouvert vers un nouveau dossier permanent. Enregistrer le projet et terminer les saisies avant la bascule.
2. Transférer le ZIP affiché vers QField et l’importer comme projet local. Le dossier `terrain/` du bureau conserve les bordereaux et journaux.
3. Depuis une fiche patrimoniale, choisir **Depuis cet objet**, puis une dimension pour dessiner, ou **Reprendre la géométrie du patrimoine**. Cette dernière commande ouvre le formulaire avec l’emprise capturée et le parent prérempli. Vérifier la carte et compléter les champs avant d’enregistrer.
4. Utiliser **Supprimer** dans les actions de la fiche QField. Pour retirer une prestation avec des photos, supprimer d’abord les fiches photo depuis la relation. Les références et les fichiers photographiques sont traités séparément.
5. Exporter le projet complet de QField. Au bureau, choisir **Réintégrer une collecte…**, sélectionner le dossier ou le ZIP et examiner le bilan. L’extension retrouve le bordereau par l’UUID de mission. Si le bordereau a été déplacé, choisir celui de cette mission à l’invite de récupération.

Un lot avec conflit reste en attente. Le modèle 909 exige un technicien actif pour toute nouvelle écriture. Si l’emprise d’un parent a changé au bureau depuis le départ, une nouvelle capture héritée ne peut être intégrée que lorsque l’emprise actuelle correspond au cliché. Terminer les départs préparés avec Terrain 0.1.1 au moyen de cette même version.
