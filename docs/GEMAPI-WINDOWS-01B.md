# GEMAPI-WINDOWS-01B — qualification ciblée Windows

22 décembre 2026. Correctif qualifié sur le périmètre des chemins réseau décrit
ci-dessous, avec les réserves explicites de ce rapport. Aucune publication.

## Base et isolation

Branche : `fix/gemapi-windows-01b`. Point de départ :
`5b362c461bbf281840d9ab592eec7a949179e706`, commun aux tags
`gemapi-923-0.9.62` et `seah-suivi-923-0.9.62`. Ce socle publié évite d'importer
le chantier Linux simultané. Références distantes récupérées ; travail dans un
worktree dédié. Les branches locales main et development restent inchangées.

Modèle 923, format terrain 16, versions publiques et minimum QGIS 3.44 conservés.
ROADMAP et fichiers de publication inchangés. Exclusivement des fixtures et les
démos publiques Montagny. Les dossiers réseau de test ont été explicitement
autorisés ; leurs adresses ne figurent pas dans ce document. Profils QGIS isolés,
sans remplacement des extensions personnelles ni réglage de sécurité Windows.

## Pile réellement exécutée

Windows 11 build 10.0.26300.9974 ; QGIS 3.44.13-Solothurn ; Python QGIS 3.12.13
64 bits ; Qt 5.15.13 ; PyQt 5.15.11 ; SQLite Python 3.53.4 ; SpatiaLite 5.1.0.
Les ZIP de test portent 0.9.62. Un QGZ créé en 3.44.15 affiche l'avertissement de
version ; aucune relation causale avec le défaut SQLite n'a été établie.

## Cause et correction

`Path.resolve()` transforme le lecteur mappé en UNC. `as_uri()` place alors le
serveur dans l'autorité : `file://serveur/partage/base.sqlite`. SQLite sans
ALLOW_URI_AUTHORITY (valeur mesurée : 0) refuse avec
`sqlite3.OperationalError: invalid uri authority: serveur`, avant SpatiaLite et
la qualification métier. Reproduction initiale sur destination fictive.

`sqlite_uri(path, mode)` encode un chemin absolu ; sous Windows un UNC devient
`file:////serveur/partage/base.sqlite?mode=ro`, avec autorité vide. Les autres
chemins gardent leur représentation as_uri. Les caractères Unicode et réservés
sont encodés une seule fois ; seuls ro, rw, rwc sont acceptés. La représentation
de connexion reste distincte de l'identité canonique : les resolve, stat,
comparaisons et caches de session_data ne sont pas supprimés.

[Contrat SQLite des URI](https://www.sqlite.org/uri.html).

Les diagnostics de contexte distinguent source absente/inaccessible, connexion
SQLite, chargement SpatiaLite et qualification du modèle. L'erreur de chargement
conserve sa cause technique, sans l'inclure dans le message utilisateur. Aucun
journal de chemins métier n'a été ajouté.

## Fichiers et factorisation

- Nouveau `plugin/gemapi_qgis/sqlite_uri.py` ; raccordement de spatialite,
  project_service, terrain/data, terrain/package.
- project_context : diagnostic court par étape et protection de la résolution.
- plugin/tools/build_plugin et projet_qgis : lectures SQLite et manifeste du
  nouveau module ; model/profils et comparer_catalogues : lecteurs de catalogue.
- Deux anciens bancs SQLite utilisent aussi le constructeur commun (lecture
  immutable et ATTACH). Aucun remplacement d'URI Qt ou photographique.
- Nouveaux tests URI/diagnostics/intégrité et qualificateurs réseau, Desktop,
  PDF et retour modifié sous plugin/tests et tests/model.

Le socle 0.9.62 ne contient plus gemapi_qfield : ses modules sont intégrés dans
gemapi_qgis/terrain. La composition SEAH sélectionne les mêmes sources et les
renomme ; aucune seconde implémentation d'URI. photo_paths et session_data n'ont
pas nécessité de modification.

## Essais réels

Matrice SQLite dans Python QGIS sur un vrai partage : lecteur mappé, UNC direct,
chemin canonique, ro/rw/rwc, espaces, accents, Unicode, dièse et pour cent : OK.
ro refuse l'écriture ; rw refuse un fichier absent sans le créer ; rwc le crée.
Le constructeur de production a été rejoué après l'essai expérimental préalable.

| Parcours dans QGIS Desktop Windows | GEMAPI | SEAH |
|---|---|---|
| Disque local | OK | OK |
| Lecteur réseau mappé | OK | OK |
| UNC direct | OK | OK |
| Sources SQLite relatives au QGZ, identification canonique | OK | OK |
| Couches SpatiaLite valides | 73 | 70 |
| Fiches digue, désordre points et prestation ; galeries | OK | OK |
| Photographies accessibles / absences intentionnelles | 123 / 20 | 123 / 20 |
| Commit métier, rollback, relecture indépendante | OK | OK |
| Préparation et retour sans modification, format 16, trois emplacements | OK | OK |
| Fermeture/réouverture et QGZ conservé octet pour octet | OK | OK |
| Retour effectivement modifié sur réseau et rejeu idempotent (Python QGIS) | OK | OK |
| PDF réseau, deux pages, images et absence volontaire | OK | OK |

Les fiches sont ouvertes par iface et capturées dans le processus Desktop réel.
Les opérations métier/terrain sont pilotées par leurs services Python ; ce n'est
pas une recette humaine de tous les boutons. Les rattachements et captures sont
couverts par les tests métier existants de fermeture et rollback. Aucun appareil
QField ni scénario multiutilisateur concurrent n'est qualifié.

Le chargement réseau QGIS sans extension sert de témoin : 76 couches valides,
environ 18 secondes, avertissement de version uniquement. Les parcours avec
extension sont plus longs sur SMB ; aucune optimisation réseau dans ce chantier.

Les premiers lanceurs Desktop ont terminé leurs trois emplacements puis échoué
dans leur orchestration PDF (mauvais déballage d'une requête SQL). Le banc est
corrigé ; les PDF ont ensuite été rejoués séparément avec succès sur les mêmes
extensions installées. Ne pas interpréter le code de sortie de ces premiers
lanceurs comme un échec applicatif, ni le présenter comme un lancement global vert.

Les quatre pages finales ont été rendues avec Ghostscript 10.06.0 et inspectées
visuellement. pypdf 6.14.2 confirme les images et « Photographie indisponible ».
Les vingt seules références absentes sont les fichiers intentionnels du scénario.

## Intégrité SQLite 3.53.4

Tests négatifs sur les deux profils fictifs, sur disque local puis partage réel :
PRAGMA protégés refusés hors transaction, commit avec contexte ouvert refusé,
FK invalide refusée, annulation atomique et relecture après fermeture : OK.
Les tests existants closure_and_recovery et rollback_after_rejected_final_commit
sont aussi passés sur les deux profils. Captures associatives et conservation des
états antérieurs contrôlées. Aucun contexte _ecriture résiduel, foreign_key_check
vide et integrity_check=ok dans les relectures indépendantes.

Aucune affectation de defer_foreign_keys sous transaction sur une connexion
applicative protégée. Les tests existants qui effectuent cette tentative n'ont
pas été exécutés ; un précontrôle adapté couvre le refus hors transaction.

Le diagnostic moteur seul en mémoire reproduit le défaut documenté après OFF,
y compris OFF seul avec FK différée. **La réserve générale SQLite 3.53.4 reste
ouverte**, notamment pour les écritures SQL natives. Aucune défaillance
d'intégrité applicative observée ; aucun modèle ni protection assoupli.

## Construction et réserves

Deux ZIP de test construits et contrôlés sous audits, installés en profils neufs.
Les démos fictives figées ont été extraites des ZIP publics 0.9.62 et vérifiées.
Une reconstruction Windows à neuf ne reproduit pas leur empreinte Linux interne ;
aucune empreinte de référence n'a été changée. Les octets Git des deux SVG
qualifiés et du manifeste photo ont été rétablis pour éviter les conversions de
fins de ligne du checkout Windows. Ces ressources ne font pas partie du correctif.

Un nom de mission fictive très long a fait dépasser la limite de chemin Windows
lors de la création du journal, avant transaction. Le retour effectif passe avec
un nom court. Réserve distincte : chemins Windows très longs non qualifiés ; aucun
changement du système ni traitement général de ces chemins dans ce correctif.

Une capture complète du bureau a été refusée par la revue automatique pour risque
de contenu professionnel ; seules les captures des formulaires fictifs du banc
ont été utilisées. Aucun écran complet n'est inclus dans Git.

## Réintégration Linux et proposition ROADMAP

Examiner le diff depuis le point de départ, puis cherry-pick du commit dédié sur
le development Linux courant, après sauvegarde de son travail. Aucune fusion ou
réinitialisation automatique. Conflits possibles : project_context,
project_service, spatialite, build_plugin et les utilitaires de catalogue.

Sous Linux : tests unitaires URI (dont POSIX), diagnostics, intégrité des deux
profils ; reconstruction canonique depuis un clone propre ; réinstallation des
ZIP, photos, PDF, retours 16 et coexistence. Rejouer la qualification de la
révision réintégrée exacte. QGIS 3.34 et versions intermédiaires : chantier séparé
sur les trois images Docker disponibles, sans abaisser le minimum 3.44 ici.

Proposition d'actualisation ultérieure de ROADMAP : inscrire le support UNC comme
réalisé sur le périmètre ciblé Windows, conserver l'intégrité 3.53.4 et les chemins
très longs comme réserves distinctes ; laisser la qualification multiplateforme,
la rétrocompatibilité, les versions et la publication à validation humaine.

Le rapport demandé reste sous audits/GEMAPI-WINDOWS-01B/RAPPORT.md. Sa copie
versionnée est docs/GEMAPI-WINDOWS-01B.md : le contrôle public interdit tout
fichier indexé sous audits, y compris un rapport générique. Aucun assouplissement
du contrôle ni du gitignore. Les ZIP, bases, profils, images, journaux détaillés
et adresses réseau restent exclus de Git. Aucun artefact CI ni release publié.

Réserve de test historique : test_groupes_et_couleurs_par_geometrie échoue
contre la démo publique GEMAPI inchangée, car il attend l’absence de Milieux
naturels. Le test et le gabarit concernés ne sont pas modifiés dans ce chantier.
Le test generation_et_synchronisation et les sept autres tests de cette série
sont passés. La série complète compte donc huit succès et un échec documenté ;
ne pas la présenter comme entièrement verte.
