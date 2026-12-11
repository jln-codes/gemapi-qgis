# Mesures comparatives

Un délai de 60 ms et les traitements Qt locaux sont inclus. Séries successives dans des profils indépendants ; une observation par opération ci-dessous. La première ouverture est retenue pour les opérations répétées. Aucun gain global de vitesse n’est affirmé.

| Opération | 0.9.12 (ms) | Fenêtres | 0.9.13 (ms) | Fenêtres |
|---|---:|---:|---:|---:|
| SE | 442.3 | 1 | 549.7 | 1 |
| AH | 451.4 | 1 | 393.7 | 1 |
| Digue | 368.8 | 1 | 430.7 | 1 |
| Partie physique | 360.6 | 1 | 396.5 | 1 |
| Désordre | 391.6 | 1 | 383.1 | 1 |
| Observation | 352.0 | 1 | 354.7 | 1 |
| Relation → digues | 270.8 | 2 | 479.8 | 2 |
| Relation → parties physiques | 335.7 | 2 | 757.9 | 2 |
| Relation → structures | 358.7 | 2 | 577.3 | 2 |
| Relation → ouvrages hydrauliques | 334.6 | 2 | 560.2 | 2 |
| Relation → ouvrages particuliers | 335.9 | 2 | 592.5 | 2 |
| Relation → équipements | 335.0 | 2 | 639.0 | 2 |
| Relation → cheminements | 383.1 | 2 | 560.8 | 2 |
| Relation → végétation | 354.1 | 2 | 699.9 | 2 |
| Relation → prestations | 1638.5 | 2 | 741.0 | 2 |

La seconde fiche digue de référence est ouverte en **275.5 ms**, avec **3 fenêtres** (SE et deux digues). Dans la table 0.9.13, les sélections successives prennent **75.1 / 200.4 ms**, en gardant **deux fenêtres** (SE et table). La première sélection peut déjà être courante ; elle n’équivaut pas nécessairement à un changement complet.

La table native peut coûter davantage à la première ouverture que la fiche isolée de référence. Elle offre ensuite une liste filtrée et évite une nouvelle fiche pour chaque enfant. Les durées incluent construction et événements, sans séparer SQL, rendu Qt et composition Windows. Les modifications de brouillon sont annulées explicitement par le banc.

Étapes : depuis une fiche de parent, les deux versions demandent Relations → famille → ligne → Ouvrir. Pour un enfant suivant, 0.9.12 demande une autre ligne puis Ouvrir (et éventuellement la fermeture du précédent) ; 0.9.13 demande une sélection dans la liste native. Le fil d’Ariane 0.9.13 ne produit aucune ouverture ; le retour est la fermeture de la table. Ces nombres décrivent le parcours contrôlé, pas une étude chronométrée des gestes humains.
