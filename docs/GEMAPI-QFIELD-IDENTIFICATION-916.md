# Identification cartographique dans QField 4.4

Le candidat gemapi-qfield 0.9.2 génère des missions complètes et sélectives au format 10 pour le modèle 916. Il enregistre le drapeau natif `QgsMapLayer::Identifiable` dans le projet QGIS.

| Couches de la mission | Identification par appui sur la carte |
| --- | --- |
| Contour administratif, communes, bassin versant et fonds cartographiques | Non |
| Digues, tronçons virtuels, désordres, composants patrimoniaux et représentations des prestations | Oui |

La visibilité se règle dans la légende. Les digues et les tronçons se consultent en lecture seule. La mission complète utilise la vue existante des tronçons virtuels. Une mission sélective affiche les tronçons compris dans son périmètre. Leur couche peut être activée dans la légende comme les autres couches.

## Échelle après identification

Dans les paramètres généraux de QField, désactiver **Zoom automatique sur l’entité identifiée**. La même préférence se règle depuis le menu **⋮** de la fiche identifiée, en décochant **Zoom automatique sur l’entité**. Elle est désactivée par défaut dans un profil neuf. Elle s’applique à tous les projets de ce profil. Le réglage **Navigation à échelle fixe** concerne la recherche et la navigation vers ses résultats.

Dans QField 4.4.0, l’identification consulte directement cette préférence pour cadrer tous les résultats. Le formulaire la consulte aussi pour cadrer l’entité ouverte. Le code ne lit aucune option de projet pour ce comportement. Sources de la version examinée. [Préférence](https://github.com/opengisch/QField/blob/v4.4.0/src/app/qml/QfAppSettings.qml#L117-L130) · [Identification](https://github.com/opengisch/QField/blob/v4.4.0/src/app/qml/QgisMobileapp.qml#L1143-L1174) · [Menu natif](https://github.com/opengisch/QField/blob/v4.4.0/src/gui/qml/QfNavigationBar.qml#L748-L763)

## Couche active et sélection multiple

L’outil natif parcourt les couches de la carte dont le drapeau `Identifiable` est actif. `selectedLayer()` désigne la couche de la sélection multiple déjà engagée dans la liste des entités. Le filtre disparaît quand cette sélection est vidée. La couche active de la légende et de la barre de numérisation relève de `QfProjectInfo.activeLayer`. [Outil d’identification](https://github.com/opengisch/QField/blob/v4.4.0/src/core/qfidentifytool.cpp#L106-L117) · [Filtre de sélection multiple](https://github.com/opengisch/QField/blob/v4.4.0/src/core/qfmultifeaturelistmodel.cpp#L209-L237) · [API QfProjectInfo](https://api.qfield.org/QField/classQfProjectInfo/)

Une preuve de faisabilité locale utilise `iface.findItemByObjectName("projectInfo")` pour accéder à l’instance de `QfProjectInfo`. Elle relit `activeLayer` à chaque signal `activeLayerChanged` et bascule uniquement le drapeau `MapLayer.Identifiable` de la propriété publique `flags` des couches. Elle sauvegarde les drapeaux initiaux pour les rétablir en mode Toutes. Elle n’active jamais l’identification d’une couche exclue dans le projet. Si aucune couche active n’est disponible, aucune couche n’est identifiable en mode Couche active.

Sous QField 4.4.0 Linux, un appui sur le désordre placé sur une digue, dans un contour administratif visible, renvoie la digue et le désordre en mode Toutes. En sélectionnant successivement le désordre et la digue depuis la légende, le mode Couche active ne renvoie que l’objet correspondant. La bascule respecte la lecture seule de la digue. En mode zoom automatique désactivé, le dénominateur affiché par QField reste à 10 874 après identification et ouverture de la fiche. En activant le réglage natif et en ouvrant la fiche de la digue, il passe à 87 072.

Sur un Samsung Galaxy A13 sous QField 4.4.1, le prototype a suivi le désordre sélectionné depuis la légende puis le composant choisi dans **Map Layers**, dans la barre native de numérisation. Au retour en consultation, un appui sur la superposition a identifié le seul composant. Le mode **Toutes** a rétabli les trois résultats initiaux. Le contour administratif visible est resté exclu. Après avoir quitté le projet en mode **Couche active**, sa réouverture a affiché **Toutes**. Les empreintes SHA-256 des QGZ d’essai sont restées identiques aux originaux.

Une variante Android qui simule l’absence de `QfProjectInfo` rend la commande indisponible et conserve l’identification ordinaire. Le nom d’objet `projectInfo` constitue le point d’accès à vérifier pour chaque version ciblée. Le prototype laisse le moteur natif traiter les appuis sur la carte. Les missions candidates conservent le mode **Toutes**. Les captures, les QGZ fictifs et leurs empreintes sont conservés sous `audits/identification-916/` et `audits/qfield-ergo-02/android/`.

Le [contrôle de distribution](../tests/model/verifier_distribution.py) relit les drapeaux et la lecture seule dans les deux QGZ. Le [banc terrain](../plugin/tests/qualifier_terrain_913.py) prépare un projet complet et un périmètre comprenant un tronçon. Il contrôle la réintégration de nouvelles fiches et les modifications des prestations et de leurs objets liés. Les essais graphiques ci-dessus utilisent des géométries fictives isolées. La création et la modification par la barre native de QField sur Android restent à éprouver.

## Dimension des nouvelles photographies

Le pilote Linux de QField 4.4.0 a exécuté directement `QfFileUtils.restrictImageSize` sur trois copies de chacun des 27 JPEG échantillonnés dans le fonds historique. L’échantillon couvre plusieurs classes de dimensions sources et plusieurs poids par classe. Il surreprésente les grandes images afin d’éprouver le redimensionnement. Dans le fonds, 3 605 des 3 815 JPEG lisibles mesuraient déjà au plus 1 600 px sur leur plus grand côté. Le plus grand côté a respecté chaque plafond. Les images déjà sous le plafond conservent une empreinte identique à leur original.

| Maximum par côté | JPEG redimensionnés | Moins de 500 Ko | De 500 à 800 Ko | Plus de 800 Ko | Médiane des JPEG redimensionnés |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 600 px | 19 | 1 | 4 | 14 | 1 014 Ko |
| 1 920 px | 17 | 0 | 1 | 16 | 1 394 Ko |
| 2 048 px | 16 | 0 | 1 | 15 | 1 571 Ko |

Poids exprimés en milliers d’octets. Les copies à 1 600 px conservaient les détails visibles des quatre exemples comparés côte à côte, dont une zone érodée et un repère de mesure. Cette comparaison visuelle ne mesure pas la lisibilité des désordres fins ou lointains.

Pour les fichiers redimensionnés, l’orientation et la date de prise de vue sont conservées lorsqu’elles étaient présentes. La réécriture EXIF arrondit les coordonnées GPS valides du lot d’au plus 0,00000028 degré. Un encodage GPS source atypique n’a pas été reproduit à l’identique. La paire marque et modèle diffère sur un fichier. Ces contrôles ciblés ne certifient pas l’intégralité des balises EXIF.

Les sources 4.4.0 montrent que la caméra interne et le retour de la caméra native appellent le même redimensionnement via `qfieldsync/maximumImageWidthHeight`. Le sélecteur d’images peut aussi redimensionner la copie nouvellement jointe. QField encode les JPEG redimensionnés à qualité 90 et réapplique les balises lues par QGIS. La clé fixe une dimension, sans budget en octets. L’essai Linux porte sur ce traitement partagé. Les deux acquisitions avec un appareil Android restent à qualifier. [Widget de capture](https://github.com/opengisch/QField/blob/v4.4.0/src/gui/qml/editorwidgets/QfEditorWidgetExternalResource.qml#L705-L744) · [Choix de la caméra](https://github.com/opengisch/QField/blob/v4.4.0/src/gui/qml/editorwidgets/QfEditorWidgetExternalResource.qml#L812-L825) · [Redimensionnement](https://github.com/opengisch/QField/blob/v4.4.0/src/core/utils/qffileutils.cpp#L351-L371)

Le candidat conserve les dimensions des nouvelles photos. Parmi les plafonds testés sous Linux, 1 600 px est le plus proche de la cible. Quatorze des dix-neuf JPEG redimensionnés dépassent encore 800 Ko. Les fichiers du fonds sont restés intacts et les mesures anonymisées sont sous `audits/`.

Le paquet `audits/qfield-ergo-02/android/recette-android.zip` contient deux projets fictifs, avec et sans plafond de 1 600 px, et une grille de relevé. Les deux ZIP d’essai sont également disponibles dans les téléchargements du téléphone sous `GEMAPI-Recette-916-02`. Le protocole prévoit des acquisitions appariées avec chaque caméra, au même cadrage, en portrait et paysage. Il relève le poids, les détails fins lisibles, l’orientation affichée, la date de prise de vue et la présence du GPS. Cette comparaison sur de nouvelles prises de vue Android reste à exécuter.
