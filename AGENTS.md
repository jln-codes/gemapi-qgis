# GEMAPI-QGIS

Sous Windows, exécuter les commandes exclusivement avec `cmd.exe`. Ne jamais utiliser PowerShell.

Sur `development`, appliquer le [contrat canonique](docs/CONTRAT-METIER-CANONIQUE.md), la [doctrine de l’écosystème](docs/architecture-ecosysteme.md) et la [feuille de route](ROADMAP.md). Le modèle SQLite 925, l’extension unifiée 0.9.68 de chaque édition et le format terrain 16 forment le socle courant. Le modèle se construit à neuf.

## Rétrocompatibilité

**Une seule implémentation active du modèle et du format terrain courants.**

Maintenir une seule implémentation active du modèle courant et remplacer les versions candidates obsolètes. Ne pas introduire de mécanismes de compatibilité avec les versions antérieures, notamment de conversion entre versions intermédiaires ou de maintenance d’anciens formats, sans autorisation explicite de l’utilisateur.

Les mécanismes existants devenus inutiles doivent être identifiés et supprimés.

Lorsque la rétrocompatibilité deviendra nécessaire, cette règle sera remplacée par une exigence explicite définissant son périmètre et les versions et formats à prendre en charge.

Cette règle ne concerne pas la conservation de l’historique Git ni les migrations de données expressément autorisées.

### Pérennité des projets QGIS

Un QGZ est un document de l’utilisateur. À modèle SQLite inchangé, les projets existants doivent rester utilisables lors des évolutions logicielles des deux éditions. Préserver leurs couches et relations personnelles, identifiants, styles, organisation, formulaires, mises en page, ressources embarquées et chemins relatifs. Identifier les couches canoniques par leurs identifiants stables et leurs sources qualifiées, indépendamment des noms affichés. Les protections d’intégrité et d’édition restent applicables à toutes les couches de la base métier.

Éviter toute régénération systématique ou écriture silencieuse à l’ouverture. Les corrections nécessaires à l’intégrité restent ciblées. Les autres adaptations indispensables font l’objet d’un aperçu, d’une confirmation et d’une sauvegarde du QGZ, avec détection des conflits et respect des sessions d’édition. Les améliorations graphiques restent facultatives. Conserver les identifiants de couches et relations lorsque leurs sources restent compatibles. La récupération d’un projet perdu utilise la base existante, et la restauration des personnalisations nécessite une sauvegarde du QGZ. Les reprises de modèles SQL demeurent explicites et distinctes. Maintenir des contrôles de non-régression sur des QGZ personnalisés du modèle courant.


Les groupes intégrables d’un maître conservent les noms exacts et l’arborescence standard de la 0.9.65. Les identifiants canoniques des couches et relations restent stables. Toute évolution de l’arborescence exige une qualification des dérivés à maître remplacé au même chemin. L’ordre de rendu suit la charte indépendamment de la légende. Les couches de la base métier sont en lecture seule dans les dérivés. Les couches personnelles restent éditables.

## Intégrité et parcours

Chaque utilisateur travaille sur sa base SQLite. Préserver transactions atomiques, révisions, annulations, traçabilité, verrouillages et protections entre éditions natives et services métier. La combinaison de bases relève d’un chantier distinct. Sur connexion protégée, ne jamais affecter `defer_foreign_keys` sous `transaction`. Conserver les tests négatifs et la [réserve SQLite 3.53.4](docs/GEMAPI-SQLITE-INTEGRITE-01.md).

Dans QGIS Desktop, distinguer les fenêtres temporairement masquées, les consultations, les brouillons modifiés, les opérations enregistrées et les contextes révoqués. Ramener un brouillon bloquant au premier plan. À la révocation d’un contexte, arrêter la capture, libérer les connexions et conserver les saisies utiles en consultation. Confirmer l’abandon d’un brouillon avant sa fermeture volontaire.

Le pivot prestations_objets admet les contributions simultanées de désordres et de composants. Vérifier la filiation des composants lors d’un ajout ou d’une promotion. Le reclassement contrôlé préserve la création, les liens et les captures. Au retour, contrôler les familles des fiches touchées et de leurs rattachements sous transaction. Préserver les UUID des liens maintenus, contrôler les révisions et résoudre dynamiquement `v_emprises_associations` en mode ASSOCIATIONS et préserver le BLOB en mode PROPRE. Un lien informatif ou un filtre ne modifie jamais la capture historique. Conserver la fiche terrain unique par UUID, ses dessins typés et le verrou des emprises partielles. Sous AutomaticGroups, conserver la saisie par formulaire avant insertion et la numérisation des géométries obligatoires. Employer « Suivi du patrimoine » dans l’interface.

Le SQL natif dans `model/schema.sql` définit le modèle. Régénérer dictionnaire et diagrammes depuis le catalogue installé. Conserver les désignations enregistrées des composants et désordres lors des transferts ou changements de type. Le signalement patrimonial de végétation invasive et le désordre VEI sont indépendants. Classer les nouvelles acquisitions sous `medias/` par filiation et conserver les références relatives existantes.

## Présentation et édition QGIS

- Réserver les UUID complets et leurs fragments aux sections Traçabilité, avec une seule exception : un fragment d’UUID est admissible comme identifiant de dernier recours d’un cours d’eau effectivement sans nom. Dans l’interface métier, utiliser les désignations, dates, filiations et autres éléments de contexte. Pour les cours d’eau nommés homonymes, privilégier le contexte métier lorsqu’il est aisément disponible, sans imposer un chantier spécifique de désambiguïsation. Les UUID restent les identités internes.
- Après modification, conserver la sélection par identité métier, la fiche et l’onglet actifs, les filtres, la position de consultation et l’emprise cartographique lorsqu’ils restent pertinents. Respecter les changements de contexte volontaires. Actualiser les fiches masquées au moment sûr, en préservant les saisies natives non enregistrées.
- Conserver les brouillons non enregistrés et ramener au premier plan tout formulaire réellement bloquant. Désactiver l’écriture lorsque son contexte est devenu invalide.
- Préserver le collage natif dans les couches métier. Toute nouvelle entité reçoit une identité et une traçabilité propres. Les rattachements restent soumis aux contrôles canoniques, y compris lors de la correction d’un collage.
- Utiliser la charte cartographique commune versionnée et vérifiée par empreinte. Les distributions et leur construction restent autonomes.

## Discipline du dépôt

Le dépôt n’est ni un espace de travail temporaire ni une archive des chantiers. Les anomalies et demandes d’amélioration peuvent être suivies dans [GitHub Issues](https://github.com/jln-codes/gemapi-qgis/issues). [ROADMAP.md](ROADMAP.md) est l’unique feuille de route du dépôt. Actualiser les documents de référence existants. Ajouter un document Markdown seulement sur demande explicite de l’utilisateur ou pour remplacer un document canonique existant dans le cadre d’une tâche autorisée.

- Placer les distributions reconstruites, leurs manifestes et leurs rapports finaux de qualification sous `dist/gemapi/` et `dist/seah-suivi/`. Construire depuis une seule révision et qualifier les deux lots sous `audits/` avant tout remplacement. Aucune publication avant qualification technique de la révision exacte, validation de la recette humaine et autorisation explicite de l’utilisateur. Les missions de format 16 portent obligatoirement leur édition. Distribuer un seul ZIP installable par édition. Construire les deux ZIP de missions Montagny (complète et sélective) uniquement sous `audits/` pour la qualification, jamais dans `dist/`, le manifeste de distribution, l’artefact de livraison ni les actifs de publication. Les commandes terrain du sous-module interne `terrain` partagent le menu Extensions et le cycle de vie de l’extension.
- Placer les rapports de travail, travaux intermédiaires, captures d’essais, journaux et preuves détaillées sous `audits/`.
- Exclure intégralement `dist/` et `audits/` de Git, à toute profondeur et sans exception. Interdire l’ajout forcé d’un fichier ignoré et tout assouplissement opportuniste du `.gitignore`. Toute nouvelle exception de versionnement ailleurs nécessite une validation explicite de l’utilisateur.
- Avant chaque commit, examiner les fichiers indexés et exécuter le [contrôle de contenu](scripts/check_public_content.py). Rejouer ce contrôle à chaque construction. Conserver uniquement les sources génériques et les ressources fictives ou géographiques redistribuables, avec licences et attributions. Les données institutionnelles, corpus réels, secrets et configurations privées restent dans des espaces externes.
- Relever l’état Git de chaque dépôt utilisé au début et à la fin de la mission. Travailler sur des copies des ressources versionnées sous `audits/` ou dans un espace temporaire approprié. Préserver les modifications préexistantes, laisser les autres dépôts en lecture seule sauf autorisation et retirer uniquement les fichiers temporaires introduits par la mission. Les changements destinés à la livraison doivent être commités.

## Entretien de la feuille de route

Au début d'un lot autorisé, relire [ROADMAP.md](ROADMAP.md), seule feuille de route du dépôt ; actualiser les statuts et le bilan en fin de lot, ou lorsqu'un arbitrage, une suspension ou un blocage le justifie. Ne pas imposer de mise à jour documentaire après chaque sous-tâche. Donner à chaque entrée un statut explicite qui détermine sa règle de conservation. Actualiser les chantiers ouverts, arbitrages, réserves et dépendances. Distinguer les travaux réalisés des réserves non levées et conserver ces dernières comme sujets ouverts distincts. Retirer les travaux terminés ou abandonnés, sauf rappel minimal utile à la poursuite des travaux. Tout rappel de clôture doit mentionner la date réelle de clôture et sa durée de rétention est limitée à 30 jours calendaires à compter de cette date. Lors de chaque entretien, vérifier les statuts, retirer les entrées clôturées devenues inutiles et purger les rappels ayant atteint leur durée maximale de rétention. Conserver les décisions durables dans les contrats spécialisés ou les règles permanentes. Utiliser Git pour l’historique des chantiers, sans créer de seconde feuille de route ni de registre historique.

Respecter l’ordre et le périmètre du chantier autorisé. Une inscription dans ROADMAP.md ne vaut pas autorisation d’engager un chantier, de modifier le modèle ou les données professionnelles, de pousser une branche ou de publier une distribution. Les arbitrages en attente nécessitent une validation explicite.

## Organisation du développement et qualification proportionnée

Regrouper les chantiers autorisés en lots techniquement cohérents. Conserver les identifiants individuels dans la feuille de route pour la traçabilité, sans en faire systématiquement des cycles de livraison indépendants. Réutiliser les résultats d'audits et de qualifications antérieurs applicables à la révision et au périmètre concernés ; ne pas relancer un chantier déjà engagé ni rejouer des essais probants si leur implémentation et leurs conditions sont inchangées. Préférer une correction minimale et un essai discriminant à un inventaire exhaustif sans besoin identifié.

- Pendant le développement, exécuter les tests automatisés et essais réels ciblés sur les comportements, dépendances et risques affectés, y compris les refus et annulations pertinents. Mutualiser la préparation des environnements, des données fictives et des essais entre éditions et sous-tâches ; élargir lorsqu'une dépendance ou un risque le justifie.
- Ne pas reconstruire les ZIP installables, incrémenter les versions, répéter les recettes générales ou produire de volumineux rapports intermédiaires après chaque correction. Une exception se justifie par un besoin technique concret, par exemple un défaut propre à l'installation distribuée.
- Prévoir un cycle global de qualification et de construction par jalon de publication (plusieurs lots si cohérents), sur la révision candidate exacte et dans les deux éditions. Ne pas réduire les critères de publication ni transformer une qualification ciblée en validation globale. La CI automatique existante, les contrôles d'intégrité et de sécurité, le contrôle du contenu publiable avant commit et à chaque construction, ainsi que l'autorisation humaine de publication restent obligatoires ; ne pas désactiver les contrôles pour économiser des crédits.
- Les changements de modèle, opérations destructives, transactions et protections d'intégrité nécessitent un cadrage et des essais négatifs adaptés à leurs risques ; préserver les validations explicites des arbitrages sensibles. En cas de blocage, consigner le périmètre non qualifié, sans multiplier les explorations ni extrapoler les résultats.
- Fournir un bilan consolidé et succinct par lot ou jalon : changements, preuves utiles, tests réellement exécutés, anomalies restantes et décisions attendues. Afficher les réserves, sans créer de nouveaux dossiers de documentation versionnée ni répéter les rapports existants.

### Qualification des distributions

La qualification officielle et la CI construisent sous Linux depuis un clone propre. La construction locale Windows utilise `build.cmd gemapi` ou `build.cmd seah-suivi`, sans configuration permanente et dans une sortie neuve, sans remplacer de lot existant. Par défaut sous Windows, reprendre la seule démonstration canonique de l’édition publiée, téléchargée sous `audits/` et vérifiée contre son empreinte figée ; `--reference-demo` accepte un ZIP ou dossier local vérifié. La reconstruction à neuf reste disponible avec `--rebuild-demo`, sans adaptation des empreintes. Voir [construction](docs/construction.md). Tester l’installation des ZIP en profil QGIS vierge, le déplacement du projet, les photos, les transactions et les rendus PDF. Indiquer les versions réellement testées et distinguer tests automatisés, parcours graphiques automatisés et recette utilisateur. Publier après validation de la recette.

La bibliothèque des originaux JPEG embarqués a un objectif global de 6 Mo et un plafond de 8 000 000 octets, sauf validation explicite de l’utilisateur. Le budget inclut tous les originaux historiques et nouveaux, sans plafond individuel. Contrôler le poids cumulé à la construction et refuser tout dépassement non autorisé. Préserver la qualité visuelle pour les galeries et rapports PDF. Générer les copies indépendantes à la construction ou à l’ouverture de Montagny ; embarquer uniquement les originaux. Les vingt fichiers du [scénario PDF](demo/README.md#photographies-et-cas-de-recette-pdf) restent volontairement absents. Vérifier le message « Photographie indisponible » et contrôler toute autre référence manquante.
