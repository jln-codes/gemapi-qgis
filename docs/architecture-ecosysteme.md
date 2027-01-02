# Doctrine architecturale de GEMAPI-QGIS

Gemapi-qgis constitue un écosystème autonome associant QGIS Desktop, l’extension métier gemapi-qgis, QField, SQLite/SpatiaLite et les outils de préparation et de réintégration des données terrain. Son objectif est une expérience métier aussi fonctionnelle et fluide que gemapi-app, autant que possible, sans infrastructure serveur obligatoire. Les services réseau facultatifs conservent leurs propres dépendances.

## Contrat métier commun, implémentations adaptées

Le contrat métier commun couvre identités, nomenclatures, filiations, associations, intégrité et captures historiques. Le catalogue canonique 925 compte 49 tables métier et référentiels applicatifs et deux tables techniques, pour 51 tables au total. [Contrat métier canonique](CONTRAT-METIER-CANONIQUE.md)

Gemapi-qgis et gemapi-app disposent d’architectures techniques indépendantes. La WebApp et sa PWA peuvent devenir les interfaces principales de gemapi-app, QGIS jouant un rôle complémentaire de cartographie et d’analyse. Chaque implémentation choisit ses moyens de respecter le contrat commun.

Les fiches Desktop adaptent leur contenu à la vocation de l’objet. Les synthèses exploitent l’inventaire par famille et UUID et les liens de filiation du sous-arbre concerné.

L’ergonomie exploite pleinement QGIS, QField et Qt : PyQGIS, PyQt, QML, JavaScript, widgets personnalisés, expressions et formulaires natifs enrichis. Aucune technologie n’est exclue par principe lorsqu’elle apporte un bénéfice ergonomique démontré. Les choix se qualifient sur des gestes métier observables, avec correction d’une erreur de rattachement et conservation des identités et médias après retour au bureau.

## Une base SQLite par utilisateur

Chaque utilisateur travaille sur sa propre base SQLite. Les bases individuelles ont vocation à être combinées a posteriori. Le Desktop ne cherche pas à organiser des écritures simultanées sophistiquées de plusieurs utilisateurs dans une même base.

Les contraintes, transactions atomiques, possibilités d’annulation, UUID, traçabilité, révisions et verrouillages standards SQLite restent obligatoires. Les services spécialisés refusent les opérations incompatibles avec une session native en cours, sans la valider ni l’annuler implicitement. La combinaison future devra détecter et traiter les conflits.

Pour les acquisitions photographiques, les projets Desktop et QField utilisent la même [convention de stockage patrimoniale](convention-photographique.md), fondée sur les filiations canoniques et les UUID.

Dans les projets Desktop, le patrimoine demeure éditable nativement, y compris ses catalogues physiques. Prestations, désordres, observations et photographies sont consultatifs ; les modules métier réalisent leurs écritures. Cette politique de couches concerne le projet Desktop. Les missions QField utilisent leurs propres couches éditables et un retour contrôlé.

## Pérennité des documents QGIS

Le maître GEMAPI est généré à partir de la base SQLite courante. Il porte le contrat standard de l’édition. La régénération volontaire sauvegarde le QGZ complet, construit et contrôle le nouveau projet, le place au même chemin et rétablit l’original si la réouverture échoue. La création depuis une base existante produit un nouveau fichier. Les migrations SQL relèvent d’un parcours distinct.

Les projets dérivés personnalisables intègrent les groupes natifs QGIS du maître. Ils portent les couches et relations personnelles, les atlas, les styles et les ressources durables. Le chemin du maître, les identifiants canoniques des couches et des relations ainsi que les groupes intégrables de la 0.9.65 restent stables. Les couches de la base métier sont consultatives dans le dérivé. Les protections d’écriture s’appliquent également aux copies et intégrations de ces couches. L’édition des couches personnelles reste disponible.

## Produits et branches

Les missions complètes ou sélectives emportent un périmètre de travail hors connexion. Le retour compare la mission, le bordereau privé de départ et la base canonique. Le candidat garde une fiche de prestation par UUID, distingue les liens informatifs des sources d’emprise et verrouille les emprises partiellement exportées. Le retour exige la base et le bordereau de départ au format courant. [Qualification du candidat](GEMAPI-REFERENTIELS-01.md)

GEMAPI-QGIS reste le dépôt unique de développement et de distribution, avec une seule chaîne de construction et une CI. SEAH-Suivi est une distribution spécialisée. Le profil SQL 925 exclut les milieux naturels et le bassin hydrographique, tout en conservant le contour administratif. Le constructeur sélectionne les modules et les éléments de catalogue avant assemblage. Les modules Python ont des noms propres à chaque édition et coexistent dans un même profil QGIS. Le projet, le GeoPackage et le bordereau déclarent l’édition. Les retours d’une autre édition ou sans identification sont refusés avant écriture. Les archives spécialisées sont contrôlées récursivement.

Les bases personnelles et médias restent locaux. Les données institutionnelles et configurations privées restent hors du dépôt public ; les recettes utilisent uniquement les données fictives et géographiques publiques documentées. Les rapports distinguent automatisation, parcours graphiques et validations humaines.

[Feuille de route](../ROADMAP.md)
