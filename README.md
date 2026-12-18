# GEMAPI-QGIS

Deux éditions partagent le modèle 918 et la [construction Linux](docs/construction.md). GEMAPI-QGIS conserve l’assistant, les sites terrestres et le bassin hydrographique. SEAH-Suivi conserve le contour administratif et les familles patrimoniales communes. Installer un seul couple d’extensions par profil QGIS. Les missions 11 identifiées ne sont échangeables qu’au sein de leur édition. Terminer les missions antérieures avec leur couple d’origine.

GEMAPI-QGIS réunit la gestion patrimoniale, les prestations, le suivi du patrimoine et les rapports dans QGIS Desktop. gemapi-qfield prépare et réintègre les missions hors connexion.

| Modèle SQLite | Desktop | QField | Format terrain |
| --- | --- | --- | --- |
| 918 | 0.9.44 | 0.9.10 | 12 |

- [Installer et utiliser Desktop](plugin/README.md)
- [Préparer et réintégrer une mission](plugin/gemapi_qfield/README.md)
- [Créer une prestation dans QField](docs/NOTICE-QFIELD-PRESTATIONS.md)
- [Contrat métier](docs/CONTRAT-METIER-CANONIQUE.md) et [architecture](docs/architecture-ecosysteme.md)
- [Construction et qualification](docs/construction.md) et [publication des distributions](docs/publication.md)
- [Ressources officielles du modèle 918](model/README.md#ressources-officielles-du-modèle-918)
- [Feuille de route](docs/feuille-de-route.md) et [références historiques](docs/historique.md)

La démo de Montagny utilise des données fictives et des ressources géographiques attribuées. La construction Linux produit les candidats sous `dist/gemapi/` et `dist/seah-suivi/`. Les preuves détaillées restent sous `audits/`. Elles contiennent leurs notices, licences et attributions.

Les extensions sont sous GPL-2.0-or-later. Le code amont conserve ses attributions et sa licence. Voir [LICENSE](LICENSE), [NOTICE](NOTICE) et les [sources de Montagny](demo/data/SOURCES.md).
