# GEMAPI-QGIS-GIT-CLEAN-01 · réorganisation Git

## Sauvegarde et références publiques

Le bundle local `audits/sauvegarde-git-clean-01/gemapi-qgis.bundle` contient les 15 références inventoriées avant intervention et HEAD. Son SHA-256 est `36aff394d0908791da6f69294af32e48ad6908e6ce7eeee9e3afca6cac06cffc`. La restauration dans un dépôt indépendant puis `git fsck --full` et la comparaison des références ont réussi. La sauvegarde reste locale car son historique contient les fichiers historiques CABBALR.

Les trois objets annotés ont été publiés puis lus depuis un clone indépendant de GitHub.

| Tag | Objet annoté | Commit conservé |
| --- | --- | --- |
| archive/sirs-final | a3378ae | 90bf369 |
| archive/legacy-postgresql | 8b1b989 | f4b1bf9 |
| archive/complete-dist-01 | 4fd2fbb | 7b64c4b |

Les trois workflows GitHub de synchronisation (428359120, 425609338, 425539567) ont été désactivés avant la promotion. Dans les deux éditions, les scripts de synchronisation ont été retirés. Le contrôle `branch-policy` dispose de la seule permission de lecture. Il vérifie la provenance des éditions, les 24 commits propres à SIRS et l’identité des fichiers historiques CABBALR. La politique de travail est commune aux trois branches permanentes.

## Éditions permanentes

| Branches | Origine | Contenu qualifié |
| --- | --- | --- |
| development puis main | 7b64c4b | Modèle v0.8.0 à 48 tables, plugin 0.8.9, Montagny en EPSG:2154 |
| legacy | f4b1bf9 | Modèle historique à 16 tables, plugin 0.8.5, démonstration en EPSG:3950 |

Les anciens sommets de main et development sont ancêtres de l’édition complète. La branche legacy porte une lignée distincte issue directement de l’ancien development. Le lot des 37 fichiers de `cabbalr/` conserve l’arbre Git `39a006d455c609c3391d118df88b6a43e13b0623`. La notice et les deux corpus CABBALR sont aussi contrôlés. Les archives de distribution utilisent uniquement la démo fictive. La qualification Windows est reportée pour les deux éditions.

Les résultats techniques et les empreintes des ZIP figurent dans le [bilan complet](GEMAPI-QGIS-GIT-CLEAN-01-COMPLETE.md) et dans le [bilan de la branche legacy](https://github.com/jln-codes/gemapi-qgis/blob/legacy/audits/GEMAPI-QGIS-GIT-CLEAN-01-LEGACY.md).

## Élagage soumis à validation finale

| Branche distante | Ancien sommet | Référence conservatrice |
| --- | --- | --- |
| gemapi-app-sirs | 90bf369 | archive/sirs-final |
| gemapi-qgis-sqlite-01 | 7910dbf | archive/complete-dist-01 |
| gemapi-qgis-sqlite-02 | 82ab92b | archive/complete-dist-01 |
| gemapi-qgis-sqlite-03 | 39f95e6 | archive/complete-dist-01 |
| gemapi-qgis-sqlite-04 | 9e72f44 | archive/complete-dist-01 |
| gemapi-qgis-dist-01 | 7b64c4b | archive/complete-dist-01 |

Le sommet local de SYNC-01, `032b288`, est également accessible depuis le tag de l’édition complète. Le périmètre d’élagage proposé contient les six branches distantes du tableau. Leur suppression requiert une décision distincte.

## Contrôle depuis un clone neuf

```sh
git fsck --full
git merge-base --is-ancestor archive/legacy-postgresql origin/legacy
git merge-base --is-ancestor archive/complete-dist-01 origin/development
git merge-base --is-ancestor origin/main origin/development
git merge-base --is-ancestor origin/gemapi-app-sirs archive/sirs-final
for ref in gemapi-qgis-sqlite-01 gemapi-qgis-sqlite-02 gemapi-qgis-sqlite-03 gemapi-qgis-sqlite-04 gemapi-qgis-dist-01
do
  git merge-base --is-ancestor "origin/$ref" archive/complete-dist-01 || exit 1
done
for ref in main development legacy
do
  git diff --exit-code archive/legacy-postgresql "origin/$ref" -- cabbalr CABBALR_ACCES.md 'gemapi_assistant_text_cabbalr.*' || exit 1
done
```
