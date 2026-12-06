# Divergence des branches

Ancêtre commun 6e8b380c8f18f25503b1319c9ea3838c9154c411

## Application

HEAD d66cabe7902bbb7c2a3d784963e1a1803550ec66

```text
4963f03cefe564f2ad0c5ad28a3db5044fc02faa GEMAPI-PUBLIC-CLEAN-01 : séparer les sources publiques des données privées
f6ffbf412a0ee6b2383cc4e13bd7a59c51a9a1b3 GEMAPI-PUBLIC-CLEAN-01 : attribuer des UUID propres aux prestataires fictifs
e84bcb52e37ff5fba30abb88e9ff328f7f2928f4 Reconstruire la démonstration QGIS de Montagny sur son réseau réel
6f619befc50a8cac88633f4a73c25377e34f8ac4 Corriger les sections et confluences de Montagny et documenter le scénario dispersé
f89b17f45c13236e1ba36796581005e68eaa28ad Déployer le scénario dispersé de Montagny dans la démonstration QGIS
261755434ac5a21db9fadc9ecd37ae2df398aa26 Rendre Montagny accessible depuis l’explorateur natif et distinguer les objets liés
e83b086bb47a1ca29fe9203ba9f87a819c2a0864 Séparer les sources de Montagny de la distribution QGIS ouvrable
4b29f40187454c9815bf36bcbc1873f06c95c25d Corriger l’édition des limites et les parcours des objets liés dans QGIS
696f9d291e6b30819ca985f9515de00260691284 Éditer les objets liés par UUID depuis les couches et catalogues QGIS
e11eebed0f637d581027d02cc45a83bafc41fda0 Généraliser le SCR de stockage des projets GEMAPI (INIT-04)
021e23305290091fa75a413e68516dcc1c359c2b Construire les projets GEMAPI depuis l’extension installée (INIT-05)
f309e76e1d6573a890679bc06a8fb4a6368a86de Adapter l’accueil au projet actif et isoler les démonstrations temporaires
d66cabe7902bbb7c2a3d784963e1a1803550ec66 Livrer l’accueil 0.8.16 et qualifier Montagny avec cinq photos et vingt références indisponibles
```

Décompte par chemin avant rapprochement des renommages : A = 104, D = 270, M = 79

450 files changed, 36301 insertions(+), 5992 deletions(-)

Pour reproduire la liste exacte des chemins et des renommages depuis le dépôt principal :

```sh
git diff -M --name-status 6e8b380c8f18f25503b1319c9ea3838c9154c411 d66cabe7902bbb7c2a3d784963e1a1803550ec66
```

## Expérience

HEAD e59c24f025c70b6d8c792fff0a276619f4a6ff1a

```text
4ece4cbd2307d24aafc9b0d78bd53a7dc3a0625d SCHEMA-PHYSIQUE-01 : éprouver le suivi par support physique sur Montagny
a3830b068ef77d8499c8d4fca4c70afda524565a SCHEMA-PHYSIQUE-02 : sélectionner et localiser le suivi sur la carte
aab7fa8aba88920c609c1ac2e93b0a045e0660d3 SCHEMA-PHYSIQUE-03 : formaliser le patrimoine, le suivi et le repérage
5c2779a35d97e8ac7248db7cacb4c49e05c932b7 SCHEMA-PHYSIQUE-03 : distinguer règles métier, historique et reprise
57cdb3cb89ecaf8971b66cc0018f04acc9714fad SCHEMA-PHYSIQUE-04 : proposer le modèle logique du patrimoine et du suivi
0e7b5c9f0572e52708d5ddd3766a875afb27a1f9 SCHEMA-PHYSIQUE-04 : ancrer les évolutions dans les familles GEMAPI existantes
42d36984d7333e776f4487c0858cda57f065787c SCHEMA-PHYSIQUE-05 : auditer la conservation des informations GEMAPI
a0a215c9bf2e19442ec3b9fb5f7101d9e4808f04 SCHEMA-PHYSIQUE-06 : éprouver la migration réversible de Montagny
42b77c4bf16bfb6853c9753fd4fd3ca92aedd182 SCHEMA-PHYSIQUE-06B : représenter et vérifier le modèle implémenté
043f4b50e5d39ec7296487820fd4e779fc3a1c27 SCHEMA-PHYSIQUE-07 : consolider le patrimoine et les référentiels
5d7de24938a9597a4944ccd4c5206d4adcfd9996 SCHEMA-PHYSIQUE-08 : définir le modèle physique cible et ses correspondances
432f42791124991ead22d725d2bc8bb571a9f5e8 SCHEMA-PHYSIQUE-08 : documenter la convergence avec INIT-05
e59c24f025c70b6d8c792fff0a276619f4a6ff1a SCHEMA-PHYSIQUE-08B: stabiliser le modèle cible et clôturer la conception
```

Décompte par chemin avant rapprochement des renommages : A = 58, M = 1

59 files changed, 15881 insertions(+), 13 deletions(-)

Pour reproduire la liste exacte des chemins et des renommages depuis le dépôt principal :

```sh
git diff -M --name-status 6e8b380c8f18f25503b1319c9ea3838c9154c411 e59c24f025c70b6d8c792fff0a276619f4a6ff1a
```

## Chemins touchés de part et d’autre

Aucun, y compris en décomposant les renommages en suppressions et ajouts.
