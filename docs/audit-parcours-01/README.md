# Supports documentaires de PARCOURS-01

Ces fichiers servent uniquement à reproduire l’inventaire et les observations de l’audit. Ils ne sont pas importés par l’extension et ne changent aucun produit livré.

- `inventorier.py` : lecture AST des sources, du QGZ embarqué et empreintes des fichiers versionnés hors documents. Sortie sous `audits/`.
- `qualifier_windows.py` : parcours automatisés dans le véritable exécutable QGIS, via le lanceur isolé existant `plugin/tests/qualifier_formulaires_02.py`. Ouvertures, navigation, brouillon puis annulation ; pas de validation métier définitive.
- `matrice.py` : descriptions documentaires des 156 parcours, 12 scénarios et 9 propositions.
- `publier.py` et `rapport.html.in` : génération des annexes et de l’HTML autonome, avec validation des références contre l’inventaire des symboles.
- `inventaire.json`, `resultats-windows.json`, `matrice.json`, annexes Markdown et `captures/` : preuves publiées. Les profils et bases de test ne sont jamais copiés ici.

## Reproduction sous Windows

Utiliser **cmd.exe**, avec l’environnement Python/PyQGIS de QGIS 3.44 configuré (`o4w_env.bat`, `QGIS_PREFIX_PATH`, `QT_PLUGIN_PATH`, `PYTHONPATH` vers QGIS et `plugin`). Depuis la racine du dépôt :

```bat
python docs\audit-parcours-01\inventorier.py audits\parcours-01
python docs\audit-parcours-01\qualifier_windows.py dist\gemapi-qgis-0.9.12.zip audits\parcours-01\nouvel-essai --qgis CHEMIN_QGIS\bin\qgis-ltr-bin.exe
python docs\audit-parcours-01\publier.py audits\parcours-01 audits\parcours-01\nouvel-essai
```

Le dossier d’essai doit être nouveau. Le lanceur extrait une copie du ZIP et de Montagny, crée un profil sans accord global aux macros, puis démarre QGIS avec le script d’audit. Ce script de confiance est fourni explicitement au processus de test ; il n’est pas embarqué comme fonction de formulaire dans le projet.

Le moniteur recherche les boîtes de dialogue d’autorisation Python. Il ne garantit pas de capturer toutes les notifications du panneau de messages, et les actions Python historiques du projet ne sont pas toutes exécutées. Une capture de widget Qt exclut les autres applications du poste.

Les mesures incluent les traitements Qt locaux et parfois une stabilisation de 20 ms ; elles ne certifient pas la fin de composition graphique de Windows. Le transfert et les créations sont annulés. Le nom `transfert_confirme` dans les données désigne l’ouverture du dialogue de transfert avec confirmation, **pas un transfert enregistré**. Une seule modification native temporaire est effectuée, puis annulée.

Le contrôle de conservation compare le schéma et les contenus de toutes les tables non virtuelles. Cinq tables de métadonnées SpatiaLite sont les seules différences autorisées et sont explicitement publiées. Cette tolérance concerne uniquement la copie d’audit : l’intégrité des produits canoniques est contrôlée séparément par leurs empreintes.

## Limites

Le banc dépend des composants et contrats du commit `a51fc9d`, en particulier des attributs privés des widgets. Il n’est pas un nouveau banc général de non-régression. Les premières exécutions ont corrigé son intégration au lanceur et le contrôle trop strict des octets SQLite. La série finale publiée se termine normalement sans erreur Qt capturée.

Les documents ne qualifient ni Linux 3.44.15, ni QField 905, ni des volumes supérieurs à Montagny, ni l’ensemble des opérations d’écriture. Le contexte de l’audit et les décisions attendues figurent dans [le rapport principal](../GEMAPI-PARCOURS-01.md).
