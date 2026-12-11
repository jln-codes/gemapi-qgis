# Modèle 908 · Transmission métier pour PostgreSQL

Le chemin renseigné d’une photographie est désormais unique. Cette règle remplace explicitement la disposition contraire du [handover 907](GEMAPI-MODELE-907-POSTGRESQL.md). L’unicité porte sur la valeur du chemin. Deux fichiers distincts peuvent contenir exactement les mêmes octets. Les fiches historiques sans fichier conservent leurs métadonnées et utilisent NULL.

Le modèle commun autorise zéro à plusieurs fiches par prestation ou observation. Chaque fiche a exactement un parent, conserve son propre UUID et garde ses métadonnées, son ordre, sa traçabilité et sa révision. La suppression d’une fiche ne supprime pas automatiquement son fichier. Le rapport détaillé d’une prestation retient les deux premières fiches triées par ordre et UUID.

SQLite applique `UNIQUE` à `photos.storage_key` et un `CHECK` qui accepte NULL et refuse un chemin vide. Pour reprendre des données partagées, le convertisseur SQLite alloue un chemin dérivé de l’UUID de chaque fiche, copie les fichiers disponibles et produit un relevé des références indisponibles et historiques. Le dossier local, le format du relevé et la matérialisation de la démonstration sont propres à gemapi-qgis. Une implémentation PostgreSQL peut utiliser un autre stockage et doit conserver l’indépendance des acquisitions.
