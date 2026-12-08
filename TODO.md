# TODO — SIG-Prestations

La [feuille de route actuelle](docs/feuille-de-route.md) définit les prochains lots. **GEMAPI-FORMULAIRES-01** est le prochain chantier ; Surveillance et les évolutions QField sont documentées, sans démarrage dans la stabilisation. La [doctrine de l’écosystème](docs/architecture-ecosysteme.md) fixe le contrat métier commun et les adaptations physiques possibles.

Les notes ci-dessous sont historiques et restent à réévaluer dans les lots concernés ; elles ne constituent pas une autorisation d’engager de nouveaux développements pendant la stabilisation.

## Stabilisation avant démonstration
- [ ] **Gel fonctionnel** : aucun nouveau chantier ; corriger uniquement les anomalies bloquantes.
- [ ] Corriger `digitize.py` : `CaptureTool` reçoit encore des événements après destruction de `_snap_marker` (`AttributeError: NoneType.hide`) ; tester fin, annulation et retour à l'outil QGIS précédent.

## Après démonstration
- [ ] **NULLABLE** — AH ouvrage ne devrait pas etre nullable. verifier autres. ah_section geometrie devrait etre facultatif
- [ ] **PERF-QGIS-09C** — Retirer `prestations_fiches` des deux QGZ après remplacement des relations et navigations nécessaires ; conserver la vue SQL ; mesurer le gain.
- [ ] **DIGITIZE-TRACE-01** — Ajouter le *tracé automatique* QGIS (reprise des sommets intermédiaires), distinct de l'accrochage qui fonctionne déjà.
- [ ] **AH** — Ajouter « Créer une section AH… » dans **Extensions > Prestations DMNR**, sur le modèle de « Créer une digue… » ; réutiliser les contrôles de validation existants.
- [ ] **Gestionnaire** — Ajouter un filtre spatial autour d'un point cliqué sur la carte, combiné par **ET** aux filtres métier existants et facilement réinitialisable.
- [ ] **Carte → plugin** — Étudier un outil d'identification en un clic ouvrant directement la prestation dans le plugin ; gérer les superpositions et le profil Lecture. Conserver l'action « Modifier cette prestation » existante.
- [ ] **PDF / fonds IGN** — Profiler les rapports longs et les erreurs IGN Épuré intermittentes ; comparer IGN classique/Épuré/orthophoto à paramètres égaux avant tout changement de fond par défaut.
- [ ] **Référentiels** — Autoriser le profil Patrimoine à gérer les cinq référentiels métier, avec chargement à la demande ; communes réservées à l'administration SIG.
- [ ] **Rationalisation QGIS** — Étudier les autres couches non spatiales et réaliser le benchmark final après simplification.
- [ ] Qualifier sur un poste Windows réel le plugin, les formulaires, la capture, les photos et les rapports PDF.
