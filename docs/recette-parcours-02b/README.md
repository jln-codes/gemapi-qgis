# Preuves de qualification PARCOURS-02B

Les bases, profils et archives de comparaison restent dans `audits/PARCOURS-02/`, hors versionnement. Ce dossier contient uniquement les résultats génériques, captures QGIS réelles et deux exemples PDF. Aucun résultat de saisie n’est incorporé à la démonstration distribuée.

## Avant et après dans QGIS Desktop Windows

Même largeur de 1080 pixels et hauteur de 900 pixels, profils indépendants, pool 16. Les captures 0.9.14 ci-dessous proviennent du ZIP canonique final. Les fichiers `fiches-0913-windows.json` et `fiches-0914-windows.json` donnent les 48 mesures par version et l’empreinte de chaque ZIP. [Comparaison chiffrée](comparaison.md).

| Onglet | 0.9.13 | 0.9.14 |
|---|---|---|
| Fiche | [Avant](captures/prestations-0913-onglet-0.png) | [Après](captures/prestations-0914-onglet-0.png) |
| Photographies | [Avant](captures/prestations-0913-onglet-1.png) | [Après](captures/prestations-0914-onglet-1.png) |
| Mesures historiques | [Avant](captures/prestations-0913-onglet-2.png) | [Après](captures/prestations-0914-onglet-2.png) |
| Traçabilité | [Avant](captures/prestations-0913-onglet-3.png) | [Après](captures/prestations-0914-onglet-3.png) |
| Section AH | [Avant](captures/section-ah-0913.png) | [Après](captures/section-ah-0914.png) |

![Galerie de prestation 0.9.14](captures/prestations-0914-onglet-1.png)

## Écritures et contrôles

- `modele-906.json` : comparaison des 47 tables, huit différences autorisées et mesure dans les dix SCR.
- `native-windows.json`, `native-linux.json` : 32 scénarios par plateforme, relecture indépendante, suppression et annulation.
- `creation-parent-windows.json`, `creation-parent-linux.json` : neuf créations natives depuis le parent, transaction et FK préservées. Captures [secondaire](captures/creation-native-parties_physiques-linux.png), [digue](captures/creation-native-digues-linux.png), [section](captures/creation-native-ah_sections-linux.png).
- `longueur-native-windows.json` : modification géométrique native et actualisation de la longueur.
- `concurrence-windows.json` : limite native reproduite et refus des révisions anciennes par LinkedDialog/LinearDialog. [Refus réel dans l’éditeur conservé](captures/conflit-linked.png).
- `prestations-transfert-windows.json`, `surveillance-windows.json` : parcours opérationnels et transfert confirmé.
- `tests-cibles-linux.json` : codes de sortie par module. Neuf modules, 55 tests réussis ; deux modules historiques incompatibles restent explicitement en échec, comme expliqué dans le rapport.
- `parcours-finaux-linux.json` : non-régression 02A sur le ZIP canonique final, filtres, brouillons, catalogues et lecture seule des prestations.
- `worker-pdf-linux.json`, `pdf-linux.json` : export par le processus réel et mesures des quatre exemples. [Fiches détaillées](fiches-prestations-se.pdf) et [synthèse par tronçon](synthese-troncon.pdf).
- `construction-canonique.json` : commit propre de construction et empreintes des deux constructions identiques.
- `environnement-windows.json`, `environnement-linux.json` : versions réellement testées.

Les JSON comportent l’empreinte du paquet installé. Les tests de source/fournisseur et les premiers parcours utilisent des copies intermédiaires ; les dernières fiches Windows et les parcours Linux utilisent `220b6306dd8183a3977a65077ec3d43bca601ab6fc75f68c1bd9c62a2d00d4e6`. Les captures et tests graphiques sont automatisés et ne remplacent pas la recette humaine.
