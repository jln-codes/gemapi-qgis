# Extension GEMAPI historique 0.8.5
Utiliser QGIS 3.44 et un profil réservé à cette édition. Activer le plugin après installation de `gemapi-legacy-0.8.5.zip`, puis ouvrir le projet extrait. La connexion vérifie l’identité de la base historique et active les clés étrangères. Pour saisir une prestation, choisir un seul des sept rattachements. Pour une zone terrestre, la géométrie provient de la zone. Les rapports PDF et la saisie manuelle fonctionnent localement.

La configuration facultative de Mistral et la dictée sont décrites dans l’[aide du plugin](gemapi_app/help.md). Garder la clé dans un fichier privé extérieur à la démonstration. Pour reconstruire les livrables, exécuter `python3 plugin/tools/build_plugin.py --distribution dist` avec le Python QGIS. La qualification Windows est reportée.

## Profils d’utilisation

Dans les paramètres avancés du profil utilisateur QGIS, définir la clé texte `gemapi_legacy/profil` à `consultation` (par défaut), `prestations` ou `patrimoine`. Redémarrer QGIS et rouvrir le projet après changement. Consultation ouvre la connexion en lecture seule. Prestations autorise la création, la modification et la suppression de prestations. Patrimoine autorise aussi les neuf tables de patrimoine. Les six tables de référentiels sont consultables dans les trois profils. Les vues de consultation restent en lecture seule.

Le système de fichiers contrôle l’accès au fichier. Un fichier distribué en lecture seule reste en lecture seule dans les trois profils. Un utilisateur ayant accès en écriture peut modifier son profil ou utiliser un autre logiciel. L’auteur local est déclaratif. Pour un même projet, utiliser des profils QGIS distincts par usage et réserver l’écriture sur le fichier aux personnes habilitées.
