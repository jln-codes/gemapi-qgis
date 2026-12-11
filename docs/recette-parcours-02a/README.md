# Reproduire PARCOURS-02A

Les bases, profils et archives de travail restent sous `audits/PARCOURS-02/`. Les JSON, journaux et captures publiés décrivent uniquement des données fictives. Les opérations d’écriture des bancs se font sur des extractions indépendantes, jamais sur la base de distribution.

## Distribution de recette

Depuis la racine du dépôt, disposer du ZIP original 0.9.12 dans `audits/PARCOURS-02/reference-0.9.12/`. Vérifier son SHA-256 `778d79aedc81d889a4d0dd37f24d99bdc912320775fa29ee32559943ca2fcbfe` avant toute utilisation. L’archive se retrouve aussi au commit `a51fc9d` dans Git.

Avec Python/PyQGIS configuré, exécuter :

```text
python docs/recette-parcours-02a/construire_recette.py
python docs/recette-parcours-02a/verifier_distribution.py
```

Le premier script réutilise la base et les JPEG originaux, génère le QGZ avec les sources courantes et appelle le constructeur existant. Il vérifie l’empreinte stricte versionnée du TAR et produit deux ZIP identiques sous audits. Il ne modifie aucune constante de sécurité ni aucun fichier source. Le second contrôle la conservation des données, des styles et des relations. Sa comparaison des sources protégées utilise HEAD ; pour une vérification historique, conserver également le témoin Git `a51fc9d` et les empreintes JSON livrées.

Sous Linux, partir d’un état Git propre, utiliser le Python de QGIS avec un environnement graphique approprié et produire le ZIP avec ce même constructeur et les ressources vérifiées. Si la reconstruction ne respecte pas l’empreinte stricte, arrêter et analyser la différence plutôt que retirer le contrôle. Qualifier ensuite le ZIP réellement construit sous Linux avant de le déclarer canonique. Aucune construction Linux n’est attestée par ce dossier.

## Parcours comparatifs dans QGIS Desktop

Le script `plugin/tests/qualifier_parcours_02a.py` réutilise le lanceur isolé FORMULAIRES-02. Dans un environnement Windows PyQGIS, utiliser cmd.exe et adapter le chemin de QGIS :

```bat
python plugin\tests\qualifier_parcours_02a.py audits\PARCOURS-02\reference-0.9.12\gemapi-qgis-0.9.12.zip audits\PARCOURS-02\comparaison-avant --qgis CHEMIN_QGIS\bin\qgis-ltr-bin.exe
python plugin\tests\qualifier_parcours_02a.py dist\gemapi-qgis-0.9.13.zip audits\PARCOURS-02\comparaison-apres --qgis CHEMIN_QGIS\bin\qgis-ltr-bin.exe
```

Les dossiers doivent être neufs. Exécuter les deux séries successivement. Un délai de 60 ms stabilise les widgets ; il fait partie des mesures. Le banc contrôle les ouvertures et les tampons, puis annule explicitement son brouillon de test. Il ne sauvegarde aucune prestation ni donnée de surveillance.

Les bancs existants suivants qualifient les écritures réelles, chacun dans un profil/copie distincts, avec les mêmes arguments ZIP, sortie et `--qgis` :

- `qualifier_patrimoine_905_desktop.py` : création depuis parent et écriture native ;
- `qualifier_recette_01.py` : quatre vues, création/modification Prestations et transfert confirmé ;
- `qualifier_surveillance_01.py` : captures, observations successives, photographies et cycle de réactivation.

Les attentes de ces deux derniers bancs sont adaptées à 0.9.13, tout en conservant les branches historiques nécessaires à leur référence. Les fermetures passent par l’action de sortie normale de QGIS.

Pour les tests unitaires, placer une extraction indépendante de la démonstration courante dans `GEMAPI_RECETTE_DIST`, ajouter la racine et `plugin/` au chemin Python, puis lancer `test_feature_details`, `test_reparent`, `test_surveillance`, `test_record` et `test_edit_integration`. Les deux scénarios 904 signalés dans `tests-historiques-904.json` ne qualifient pas le modèle 905.

Les résultats graphiques d’écriture portent sur les mêmes services transactionnels, avec une aide antérieure ou sans le dimensionnement final de table. Les JSON `avant.json` et `apres.json` identifient les ZIP effectivement utilisés pour la comparaison finale ; les autres archives intermédiaires sont confinées à audits. Les services d’écriture sont conservés dans le ZIP final et son intégrité est vérifiée séparément.
