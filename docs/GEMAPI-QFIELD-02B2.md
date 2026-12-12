# GEMAPI-QFIELD-02B2 — Parcours bureau-terrain

GEMAPI Terrain **0.1.2** fonctionne avec gemapi-qgis **0.9.19** et SQLite **909**. Le nouveau format de collecte et le bordereau concernent uniquement les dossiers terrain. [Notice installée](../plugin/gemapi_terrain/README.md)

## Préparer puis réintégrer une mission

1. Dans QGIS, choisir le technicien actif et ouvrir **GEMAPI Terrain → Préparer un projet terrain…**. Depuis Montagny temporaire, accepter la proposition de copie, choisir le dossier parent et nommer la copie. Si QGIS demande de confirmer la sortie du projet temporaire, la base et la photothèque de la copie ont déjà été vérifiées. Terminer l’édition native et les brouillons, et enregistrer le QGZ avant la bascule.
2. Saisir un intitulé de mission. Transférer le ZIP affiché vers QField. Le dossier `terrain/<UUID-de-mission>/` du projet Desktop contient ce ZIP, `reception.json` et, après réintégration, les journaux. Chaque mission est indépendante. L’extension n’enregistre pas une deuxième copie décompressée au bureau.
3. Dans QField, importer le ZIP comme projet local. Accepter le plugin de projet pour utiliser **Depuis cet objet**. Le paquet Montagny téléchargeable sert à tester la saisie. Préparer son propre départ depuis Desktop pour tester la réintégration.
4. Retourner le dossier complet ou le ZIP exporté par QField. Choisir **Réintégrer une collecte…**, sélectionner ce retour et examiner le bilan. L’extension retrouve le bordereau par l’UUID du GeoPackage et vérifie son empreinte et l’identité du fichier SQLite destinataire. Si le bordereau a été déplacé, il peut être choisi exceptionnellement. Un bordereau différent est refusé. [Partage des projets locaux dans QField](https://docs.qfield.org/fieldwork/general/projects/)

La copie permanente prend une sauvegarde SQLite de la base ouverte, conserve ses écritures validées, recopie la photothèque et conserve le QGZ enregistré avec une URI relative vers la nouvelle base. Le technicien sélectionné est repris pour la copie. Le cycle de nettoyage de la démonstration temporaire continue après la bascule. Les couches temporaires supplémentaires doivent être enregistrées dans QGIS si leur contenu doit être conservé.

Le GeoPackage contient l’identifiant de collecte, l’auteur, le SCR et l’empreinte du bordereau. Les états de référence restent sur le poste Desktop. L’extraction du ZIP vérifie les chemins, les types d’entrée, les noms en double et les fichiers attendus. La vignette générée par QField est ignorée. Elle accepte une enveloppe de dossier autour du projet. Elle retire ses fichiers de travail à la fermeture du bilan. Les départs au format précédent se terminent avec Terrain 0.1.1.

## Capture et géométries

**Depuis cet objet → Reprendre la géométrie du patrimoine** ouvre la fiche avec le parent et son emprise, sans numérisation préalable. Le catalogue contient l’emprise disponible au départ. Le raccourci détermine la couche Point, Ligne ou Surface, initialise le formulaire natif et enregistre l’heure terrain de la capture. L’import compare le cliché à l’empreinte de départ, restaure son type exact et l’insère avec l’origine **Patrimoine de rattachement**. La géométrie dépend du SCR de stockage de la mission. Les champs techniques de provenance sont masqués.

| Situation | Type canonique au retour |
| --- | --- |
| Géométrie exportée inchangée | Type d’origine, y compris un multi à une seule partie |
| Nouveau dessin d’une partie | Simple |
| Nouveau dessin de plusieurs parties | Multiple |
| Géométrie existante redessinée | Plusieurs parties donnent un multi. Pour une seule partie, le caractère multiple déjà enregistré est conservé |
| Capture patrimoniale | Type exact du parent, y compris un multi à une seule partie |

L’aperçu recadre la carte et surligne le parent dont provient le cliché. L’essai qui sollicitait directement le dessin en cours faisait fermer QField sur une surface. Le parcours livré utilise les outils de sélection et de cadrage de QField. La partie de carte visible dépend de la place occupée par le formulaire.

Une édition des attributs conserve la capture existante. Le déplacement d’un parent après la réintégration ne modifie pas rétroactivement la prestation. Une édition de tracé ou un changement de parent d’une prestation héritée transforme son emprise historique en géométrie propre à la prestation, avec une date de capture modifiée seulement si le tracé change.

## Suppression et conflits

L’action **Supprimer** de QField demande confirmation. Une suppression validée retire la fiche de la liste et crée un marqueur horodaté dans la même transaction GeoPackage. Une fiche de départ absente sans marqueur bloque le bilan. Une création abandonnée avant son premier retour ne produit aucune écriture Desktop. Une prestation avec des fiches photo doit être traitée après la suppression explicite de ces références. Les associations QGIS et les déclencheurs du GeoPackage préservent cette règle sans cascade. Les fichiers photo historiques du bureau sont conservés. [Suppression native dans QField](https://docs.qfield.org/fieldwork/data-collection/digitize/)

Un renommage ou une révision descriptive du parent ne suffit plus à bloquer une intervention. Le retour contrôle l’existence de l’UUID, l’appartenance au catalogue de départ, la validité des références et les écritures concurrentes incompatibles. Les collisions, suppressions incohérentes et pièces jointes invalides restent bloquantes. Les marqueurs provenant d’une mission ayant déjà intégré une création nécessitent un nouveau départ pour supprimer ensuite cet objet.

Le modèle 909 exige une égalité binaire avec la géométrie courante du parent lors de la première intégration d’une capture héritée. En cas de divergence, le bilan bloque le lot et le cliché terrain reste intact. Un parent dont seule la désignation a changé est compatible. Le modèle exige aussi un technicien actif pour ouvrir le contexte d’écriture. L’importateur doit être actif et une collecte dont l’auteur a été désactivé reste bloquée pour de nouvelles écritures. Accepter ces deux cas nécessiterait d’étendre explicitement le contrat SQL de capture et d’attribution. [Contrat 909](../model/schema.sql)

## Qualification et distributions

QGIS Desktop **3.44.15** et QField **4.4.0** sous Ubuntu 24.04. Qualification Linux automatisée et graphique, avec projets fictifs et profils isolés. La recette Android de cette livraison reste à effectuer.

- La recette QGIS a confirmé la copie permanente de Montagny avec une modification métier enregistrée, 90 fichiers photo, la protection d’un brouillon et le refus pendant édition native. Le ZIP retourné a retrouvé son bordereau sans dialogue de récupération. L’original temporaire a été nettoyé après fermeture du profil de recette.
- Les essais automatisés contrôlent les retours multi-missions et par dossier ou ZIP, l’incompatibilité de bordereau, les chemins d’archive dangereux, les trois dimensions des géométries, les captures exactes, le renommage du parent, le conflit sur une emprise patrimoniale nouvelle, les auteurs, les photos, le rollback, la réimportation et deux SCR de stockage. Les six tests PDF ciblés passent également. [Script de qualification](../plugin/tests/qualifier_qfield_02b.py)

- QField Linux a créé et enregistré une prestation à partir du panneau fictif de Montagny via **Depuis cet objet**, sans dessin. La connexion indépendante retrouve un multipoint à une seule partie, sa géométrie exacte et son heure de capture après réintégration par ZIP. La suppression native du brouillon devenu fiche a demandé confirmation et créé un marqueur horodaté. Le retour de cet abandon seul n’a proposé aucune écriture. Le même ZIP de capture réintégré ne crée pas de doublon. Un brouillon surfacique a affiché son emprise en surbrillance avant validation et son annulation n’a laissé ni fiche ni marqueur.

[Copie permanente dans QGIS Desktop](recette-qfield-02b2/montagny-permanent.png) · [Menu de capture QField](recette-qfield-02b2/capture-menu.png) · [Formulaire prérempli](recette-qfield-02b2/capture-formulaire.png) · [Confirmation de suppression QField](recette-qfield-02b2/suppression-confirmation.png) · [Aperçu de la capture surfacique](recette-qfield-02b2/apercu-surface.png)

- [GEMAPI Terrain 0.1.2](https://github.com/jln-codes/gemapi-qgis/blob/314551c/dist-terrain/gemapi-terrain-0.1.2.zip)
- [Montagny 909 pour QField](https://github.com/jln-codes/gemapi-qgis/blob/314551c/dist-terrain/montagny-terrain-909.zip)
- [gemapi-qgis 0.9.19](https://github.com/jln-codes/gemapi-qgis/blob/314551c/dist/gemapi-qgis-0.9.19.zip)

Les deux ZIP Terrain sont construits depuis un clone propre Linux du commit `8078747`. Les contrôles du paquet décompressé retrouvent les 13 familles de rattachement, 100 prestations et 105 fiches photo de prestations, dont 85 JPEG disponibles. Les quatre couches de collecte sont éditables. La référence du bureau reste externe au paquet.

| ZIP | SHA-256 |
| --- | --- |
| `gemapi-terrain-0.1.2.zip` | `47a2d57001edce2c30c96a5fbdfa59295a864e8c8861246a8e1810dc611083e0` |
| `montagny-terrain-909.zip` | `c5a7e4161fb92026926fc4bd0660627c1d7722cd7aeeeb8d34287ea1b7c8ddda` |

Les ZIP de référence et leurs empreintes sont archivés localement sous `audits/qfield-02b2/original/`.
