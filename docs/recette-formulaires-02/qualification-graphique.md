# Recette graphique des formulaires patrimoniaux

Le banc ouvre le projet autonome déplacé dans QGIS Desktop 3.44.15-Solothurn sous Linux avec un profil neuf, en français. Chaque essai dispose de sa propre copie de la démonstration et des photographies. Le banc pilote les widgets Qt des fenêtres QGIS. Une capture représente la fenêtre affichée par l'application sur un serveur X virtuel.

## Reproduire

Depuis la racine du dépôt, utiliser un dossier de sortie encore inexistant. Le banc extrait le ZIP, son archive de démonstration et démarre l'exécutable QGIS installé. La préférence de sécurité Python conserve la valeur « Demander ». Les demandes détectées, les chronométrages et la liste des captures sont écrits dans `resultat.json`.

```sh
xvfb-run -a /usr/bin/python3 plugin/tests/qualifier_formulaires_02.py \
  dist/gemapi-qgis-0.9.6.zip audits/form02/rejouer-096
```

Pour la comparaison, extraire le ZIP 0.9.5 de la révision `2fcc37d` et ajouter `--avant`. Dans le profil vierge Linux, le démarrage avec la 0.9.5 déjà activée a provoqué un arrêt avant l'ouverture du projet. La pile native relevée par GDB passe par `QgisApp::QgisApp`, `QCoreApplicationPrivate::sendThroughApplicationEventFilters` et la conversion dynamique SIP. L'essai de référence active donc la 0.9.5 une fois la fenêtre principale initialisée. Les mesures commencent à l'ouverture des formulaires. [Mesures de référence](desktop-095.json)

## Périmètre des mesures

L'ouverture va de la demande de fiche jusqu'au traitement des événements Qt de son affichage. Un changement d'entité réutilise le même formulaire. La mesure Relations inclut la première sélection de l'onglet et le rendu de sa liste. Les valeurs sont des mesures unitaires, sensibles à la charge de la machine. Les deux versions sont examinées dans le même ordre de familles. L'expérience avec dix mille observations supplémentaires utilise une copie de travail de Montagny.

La recette automatisée Linux est distincte de la validation humaine Windows. Cette dernière porte notamment sur le confort au clavier et à la souris, la préférence de taille des panneaux et l'identification des actions de rattachement par un gestionnaire novice.

Dans le profil Linux 0.9.5, la liste native des cinq digues était visible. Dans les captures à 643 × 351 pixels, une partie de la fiche se trouvait hors de la zone visible à droite. La différence avec la recette humaine est importante pour reproduire le défaut sur un profil qui a mémorisé une autre largeur de séparateur. [Table en mode formulaire avant intervention](navigation-095.png)

Dans un second profil 0.9.6, le banc a réduit le volet des entités à **0 pixel** avant de passer du tableau au formulaire. À l’ouverture, la liste des deux digues filtrées occupait **206 pixels**. Le changement d’entité a conservé la saisie en cours jusqu’à l’annulation de la session. Cette variante se rejoue avec l’option `--navigation`. [Mesures du séparateur](volet-replie.json)

## Résultats Desktop 0.9.6

Le ZIP 0.9.6 démarre avec l’extension activée dans le profil neuf. Les fiches s’ouvrent avec la politique de sécurité « Demander » et aucune boîte de dialogue de confiance Python détectée. Les temps ci-dessous sont en secondes. Un tiret correspond à un onglet absent dans la version concernée. [Mesures détaillées et empreinte du ZIP](desktop-096.json)

| Fiche | Ouverture 0.9.5 | Ouverture 0.9.6 | Changement 0.9.5 | Changement 0.9.6 | Relations 0.9.5 | Relations 0.9.6 |
|---|---:|---:|---:|---:|---:|---:|
| Système d’endiguement | 5,416 | 5,110 | 0,411 | 0,236 | 10,389 | 0,051 |
| Aménagement hydraulique | 3,226 | 1,098 | 0,088 | 0,286 | 28,338 | 0,028 |
| Digue | 6,037 | 0,544 | 0,110 | 0,045 | 47,231 | 0,028 |
| Section AH | 2,265 | 0,468 | 0,041 | 0,053 | 18,147 | 0,025 |
| Partie physique | 6,024 | 1,119 | 0,410 | 0,153 | 4,450 | 0,061 |
| Désordre | 15,618 | 1,065 | 0,457 | 0,154 | — | 0,049 |
| Observation | 9,375 | 0,802 | 0,350 | 0,187 | — | 0,148 |
| Photographie | 2,781 | 2,025 | 0,072 | 0,095 | — | — |

Pour le tableau suivant, le calcul inclut l’ouverture de la connexion SpatiaLite en lecture seule et la composition du HTML. Le rendu HTML mesure l’affectation du document au navigateur Qt et l’affichage. La copie de charge comprend 5 000 observations supplémentaires sur une digue et 5 000 sur un stockage. Une observation issue du parcours de création est également présente. Les durées de la copie de charge incluent la construction de la fiche réelle et son affichage complet.

| Synthèse | Calcul et HTML sur Montagny (s) | Rendu Qt (s) | Ouverture avec 10 000 observations supplémentaires (s) | Relations sur cette copie (s) |
|---|---:|---:|---:|---:|
| SE | 0,323 | 0,350 | 2,144 | 0,265 |
| AH | 0,147 | 0,201 | 2,707 | 0,054 |

## Parcours vérifiés

- Ouverture de la synthèse, changement de SE et d’AH, puis ouverture d’une fiche vierge pour chaque famille. La fiche de création s’ouvre sur les attributs à saisir. Le clic sur le nom d’une digue dans la synthèse SE a ouvert sa propre fiche. [Système d’endiguement](systemes.png) · [Aménagement hydraulique](ah.png)
- Table des digues filtrée sur deux entités. Le mode formulaire conserve une liste visible. Une modification de nom reste dans la session lors du changement de digue puis disparaît après annulation. [Table attributaire](table.png) · [Navigation entre les deux digues](navigation.png)
- Consultation des relations directes sur trois niveaux de patrimoine. [Digue](digues-relations.png) · [Section AH](ah_sections-relations.png) · [Partie physique](parties_physiques-relations.png)
- Ouverture des fiches de suivi et des photographies. Une photographie fictive existante a été rattachée sur la seule copie de recette pour compléter une chaîne SE → Digue → Désordre → Observation → Photographies. L’UUID de chaque enfant ouvert, l’absence de formulaire descendant visible dans sa parente et la miniature photographique ont été contrôlés. Les fenêtres ont été refermées dans l’ordre inverse. [Désordre](desordres.png) · [Observation](observations.png) · [Photographie dans la fiche Observation](observation-photos.png)
- Création d’une observation depuis son désordre. L’action préremplit le parent, la date de visite et l’urgence « Indéfini ». Une connexion indépendante retrouve l’UUID du désordre et la valeur `RefUrgence:99` après validation.
- Modification du rattachement d’un désordre, d’une partie physique vers une digue, puis d’une observation, d’un désordre vers une digue. La sélection du nouveau parent était vide immédiatement après le changement de famille. Une connexion indépendante retrouve chaque nouvelle FK et vérifie que l’ancienne est NULL. Les contrôles SQLite d’intégrité et de clés étrangères passent après les deux validations.
- Ouverture d’une synthèse SE pendant une édition native de digue. Le nom affiché reste celui de la base validée pendant la transaction, conserve son ancienne valeur après annulation, puis change automatiquement après validation. Les hectares affichés dans le champ virtuel QGIS de tous les stockages correspondent à la colonne calculée par SpatiaLite.

| Ouverture de la fiche enfant depuis le parent | Secondes |
|---|---:|
| Digue du SE | 0,803 |
| Désordre de la digue | 1,460 |
| Observation du désordre | 1,782 |
| Photographie de l’observation | 1,425 |
