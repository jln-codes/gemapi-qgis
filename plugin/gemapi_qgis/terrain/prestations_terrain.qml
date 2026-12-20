import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Controls.Material
import org.qgis
import org.qfield.core
import org.qfield.gui

Item {
    id: missionTerrain
    readonly property var fiche: iface.findItemByObjectName("featureForm")
    readonly property var panneau: iface.findItemByObjectName("overlayFeatureFormDrawer")
    readonly property var tableau: iface.findItemByObjectName("dashBoard")
    readonly property var mode: iface.findItemByObjectName("stateMachine")
    readonly property var infoProjet: iface.findItemByObjectName("projectInfo")
    property var couchesIdentifiables: []
    property var enAttente: null
    property var rattachementInitial: null
    property string dessinApresValidation: ""
    property string dessinASauver: ""
    property string dessinEnCours: ""
    readonly property var parentPrestation: objet && admissible(objet.famille) ? objet
        : objet && objet.famille === "desordres" && admissible(objet.parent) && identifiant(objet.parentId)
            ? {famille: objet.parent, id: objet.parentId} : null
    readonly property var creationPossible: enfants(objet)
    readonly property var actionsObjetsLies: Object.keys(creationPossible).filter(label => label !== "Observation")
    readonly property bool depuisObjet: !!objet && (!!parentPrestation
        || objet.famille === "desordres" || !!creationPossible.Observation || actionsObjetsLies.length > 0)

    function admissible(famille) {
        const familles = JSON.parse(expressions.evaluate("@gemapi_parents_prestation") || "[]")
        return familles.includes(famille)
    }

    QfExpressionEvaluator { id: expressions; project: qgisProject }
    // L’attribution suit la visibilité réelle de la couche, y compris au retour sur la carte.
    Label {
        parent: iface.mainWindow().contentItem
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: iface.mainWindow().sceneBottomMargin + 24
        visible: {
            const couches = iface.mapCanvas().mapSettings.layers
            for (let i = 0; i < couches.length; i++)
                if (couches[i].name === "OpenStreetMap") return true
            return false
        }
        padding: 3
        textFormat: Text.RichText
        text: '<a style="color: #205b9d" href="https://www.openstreetmap.org/copyright">© les contributeurs d’OpenStreetMap</a>'
        onLinkActivated: link => Qt.openUrlExternally(link)
        background: Rectangle { color: "white"; opacity: 0.94 }
    }
    function identifierCoucheActive() {
        const active = identification.checked && infoProjet ? infoProjet.activeLayer : null
        for (const layer of couchesIdentifiables) {
            if (!layer) continue
            const identifiable = !identification.checked || layer === active
            layer.flags = identifiable ? layer.flags | MapLayer.Identifiable
                                       : layer.flags & ~MapLayer.Identifiable
        }
    }

    ToolButton {
        id: identification
        objectName: "gemapiIdentification"
        // La colonne native est ancrée à droite et sa largeur peut rester nulle.
        anchors.right: parent.right
        checkable: true
        enabled: !!missionTerrain.infoProjet && missionTerrain.couchesIdentifiables.length > 0
        text: checked ? "Couche active" : "Toutes"
        contentItem: Label {
            text: identification.text
            color: "white"
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle {
            radius: 5
            color: identification.checked ? "#34654c" : "#222222"
        }
        ToolTip.text: "Couches interrogées sur la carte"
        ToolTip.visible: hovered
        onToggled: missionTerrain.identifierCoucheActive()
    }

    Connections {
        target: missionTerrain.infoProjet
        function onActiveLayerChanged() { missionTerrain.identifierCoucheActive() }
    }

    Component.onCompleted: {
        couchesIdentifiables = Object.values(QfProjectUtils.mapLayers(qgisProject))
            .filter(layer => layer.flags & MapLayer.Identifiable)
        iface.addItemToPluginsToolbar(identification)
    }

    Component.onDestruction: {
        if (identification.checked) {
            for (const layer of couchesIdentifiables)
                if (layer) layer.flags = layer.flags | MapLayer.Identifiable
        }
    }

    readonly property var objet: {
        if (!fiche || fiche.state !== "FeatureForm" || fiche.selection.focusedItem < 0)
            return null
        const couche = fiche.selection.focusedLayer
        if (!couche)
            return null
        const feature = fiche.selection.focusedFeature
        const id = feature.attribute("id")
        const mobile = feature.attribute("terrain_famille")
        const famille = typeof mobile === "string" ? mobile : feature.attribute("famille")
        if (typeof famille !== "string" || !/^[a-z_]+$/.test(famille)) return null
        if (typeof id !== "string" || !/^[a-f0-9-]{36}$/.test(id))
            return null
        const catalogue = qgisProject.mapLayersByName("Catalogue patrimonial")[0]
        if (!catalogue) return null
        const it = QfLayerUtils.createFeatureIteratorFromExpression(catalogue,
            "\"id\" = '" + id + "' AND \"famille\" = '" + famille + "'")
        const parent = it.hasNext() ? it.next() : null
        it.close()
        return parent ? {
            id: id, famille: parent.attribute("famille"), nom: parent.attribute("libelle"),
            parent: parent.attribute("parent_famille"), parentId: parent.attribute("parent_id"),
            emprise: parent.attribute("emprise"), type: Number(parent.attribute("type_capture")),
            couche: couche, feature: feature, mobile: typeof mobile === "string",
            fid: Number(feature.attribute(typeof mobile === "string" ? "fid" : "terrain_fid"))
        } : null
    }

    function emprise(parent) {
        if (!parent || !parent.mobile) return parent
        expressions.layer = parent.couche
        expressions.feature = parent.feature
        const texte = expressions.evaluate("geom_to_wkt($geometry,17)")
        if (typeof texte !== "string") return parent
        const parties = /^(MULTI)?(POINT|LINESTRING|POLYGON)\s*(\(.*\))$/i.exec(texte)
        if (!parties) return parent
        const simple = ["POINT", "LINESTRING", "POLYGON"].indexOf(parties[2].toUpperCase()) + 1
        const initial = Number(parent.feature.attribute("type_initial"))
        const multiple = parties[1] && (initial >= 4 || parent.famille === "milieux_naturels"
            || expressions.evaluate("num_geometries($geometry)") > 1)
        return Object.assign({}, parent, {
            emprise: parties[1] ? texte : "MULTI" + parties[2] + " (" + parties[3] + ")",
            type: simple + (multiple ? 3 : 0)
        })
    }

    function enfants(parent) {
        if (!parent) return {}
        const index = expressions.evaluate("@gemapi_enfants")
        return typeof index === "string" ? (JSON.parse(index)[parent.famille] || {}) : {}
    }

    function nouvelle(parent, desordre) {
        const cible = couche("Prestations")
        if (!parent || !cible || cible.readOnly || !tableau.allowActiveLayerChange || panneau.opened)
            return
        fiche.state = "Hidden"
        tableau.activeLayer = cible
        iface.mainWindow().changeMode("digitize")
        if (panneau.featureModel.currentLayer !== cible) return
        const defaults = QfFeatureUtils.createFeature(cible)
        panneau.featureModel.feature = defaults
        panneau.featureModel.resetAttributes(true)
        const association = identifiant(desordre) ? ["desordres/" + desordre] : []
        const config = JSON.parse(expressions.evaluate("@gemapi_associations") || "{}")
        const composant = (config.composants || {})[parent.famille]
            ? liens.parentEffectif(parent.famille, parent.id, config) : null
        const reprise = empriseDisponible(composant) ? composant : null
        rattachementInitial = {famille: parent.famille, id: parent.id, defaults: defaults,
            capture: attributsEmprise({mode: reprise ? "patrimoine" : "", liens: association, sources: []}, reprise)}
        panneau.state = "Add"
        panneau.open()
    }

    function brouillonPrestation() {
        if (!panneau || !panneau.opened || panneau.state !== "Add"
            || panneau.featureModel.currentLayer !== couche("Prestations")) return null
        const modele = panneau.featureForm.model
        return {id: modele.attribute("id"), parent: modele.attribute("famille"),
            parentId: modele.attribute("parent_id"), origine: modele.attribute("origine"),
            desir: modele.attribute("selection_initiale"),
            debut: liens.jour(modele.attribute("date_debut")), fin: liens.jour(modele.attribute("date_fin"))}
    }

    function memeBrouillon(source) {
        const actuel = brouillonPrestation()
        return actuel && actuel.id === source.id && actuel.parent === source.parent && actuel.parentId === source.parentId
    }

    function modifierBrouillon(attributs) {
        // Le formulaire et ses relations filtrées relisent la même entité mise à jour.
        const modele = panneau.featureModel
        const feature = modele.feature
        for (const [champ, valeur] of Object.entries(attributs))
            feature.setAttribute(champ, valeur)
        modele.feature = feature
    }

    function attributsEmprise(liste, parent) {
        return {
            selection_initiale: liste.mode || liste.liens.length ? JSON.stringify(liste) : null,
            parent_capture: parent ? parent.famille + "/" + parent.id : null,
            type_capture: parent ? parent.type : null,
            emprise: parent ? parent.emprise : null,
            capture_terrain: parent ? new Date().toISOString() : null,
            origine: parent ? "Patrimoine de rattachement"
                : liste.mode === "dessin" ? "À dessiner"
                : liste.mode === "sources" && liste.sources.length
                    ? "Objets associés"
                    : ""
        }
    }

    function empriseDisponible(parent) {
        return parent && typeof parent.emprise === "string" && parent.emprise.length > 0
            && parent.type >= 1 && parent.type <= 6
    }

    function ouvrirChoixEmprise() {
        const source = brouillonPrestation()
        if (source) {
            if (!admissible(source.parent) || !identifiant(source.parentId)) {
                iface.mainWindow().displayToast("Choisissez d’abord le patrimoine de rattachement.")
                return
            }
            liens.ouvrir(Object.assign({famille: "prestations", nouvelle: true}, source))
        } else if (consultation && consultation.famille === "prestations") {
            liens.ouvrir(consultation)
        }
    }

    Connections {
        target: iface
        function onExecuteAction(url) {
            if (url === "qfield://gemapi-emprise") missionTerrain.ouvrirChoixEmprise()
        }
    }

    Connections {
        target: missionTerrain.panneau ? missionTerrain.panneau.featureForm : null
        function onAboutToSave() {
            missionTerrain.dessinASauver = ""
            if (missionTerrain.panneau.state !== "Add"
                || missionTerrain.panneau.featureModel.currentLayer !== missionTerrain.couche("Prestations")) return
            const f = missionTerrain.panneau.featureModel.feature
            if (f.attribute("origine") === "À dessiner")
                missionTerrain.dessinASauver = f.attribute("id")
        }
        function onCreated() {
            if (missionTerrain.dessinASauver) {
                missionTerrain.dessinApresValidation = missionTerrain.dessinASauver
                apresCreation.restart()
            }
            missionTerrain.dessinASauver = ""
        }
    }

    Timer {
        id: apresCreation
        interval: 150
        repeat: true
        onTriggered: {
            if (missionTerrain.panneau.visible) return
            stop()
            const uid = missionTerrain.dessinApresValidation
            missionTerrain.dessinApresValidation = ""
            missionTerrain.revenirAuDessin(uid)
        }
    }

    function revenirAuDessin(uid) {
        if (!identifiant(uid)) return
        ouvrirFiche(couche("Prestations"), uid)
        liens.ouvrir({famille: "prestations", id: uid})
    }

    function interrompreRattachement() {
        enAttente = null
        const uid = dessinEnCours
        dessinEnCours = ""
        if (uid) Qt.callLater(revenirAuDessin, uid)
    }

    function dessiner(source, dimension) {
        const cible = couche("Dessin · " + dimension)
        if (!source || !cible || cible.readOnly || !tableau.allowActiveLayerChange || panneau.opened)
            return
        fiche.state = "Hidden"
        tableau.activeLayer = cible
        iface.mainWindow().changeMode("digitize")
        dessinEnCours = source.id
        enAttente = { prestation: source.id, couche: cible }
        iface.mainWindow().displayToast("Dessinez sur la carte puis validez la géométrie.")
    }

    function demarrer(nomCouche, operation, sansGeometrie) {
        const parent = objet
        const cible = qgisProject.mapLayersByName(nomCouche)[0]
        if (!parent || !cible || cible.readOnly || !tableau.allowActiveLayerChange || panneau.opened)
            return
        fiche.state = "Hidden"
        tableau.activeLayer = cible
        iface.mainWindow().changeMode("digitize")
        if (panneau.featureModel.currentLayer !== cible) return
        if (sansGeometrie) {
            // Garder la liaison native du formulaire à la couche active.
            panneau.featureModel.feature = QfFeatureUtils.createFeature(cible)
            panneau.featureModel.resetAttributes(true)
            const brouillon = panneau.featureModel.feature
            brouillon.setAttribute("famille", parent.famille)
            brouillon.setAttribute("parent_id", parent.id)
            panneau.featureModel.feature = brouillon
            panneau.state = "Add"
            panneau.open()
            return
        }
        enAttente = { id: parent.id, famille: parent.famille, couche: cible, nom: parent.nom }
        iface.mainWindow().displayToast(operation + " pour " + parent.nom)
    }

    Connections {
        target: missionTerrain.panneau
        function onOpened() {
            const rattachement = missionTerrain.rattachementInitial
            missionTerrain.rattachementInitial = null
            if (rattachement && missionTerrain.panneau.state === "Add"
                && missionTerrain.panneau.featureModel.currentLayer === missionTerrain.couche("Prestations")) {
                // Les valeurs par défaut peuvent être réinitialisées lors de l’ouverture native.
                const modele = missionTerrain.panneau.featureForm.model
                const attributs = Object.assign({famille: rattachement.famille, parent_id: rattachement.id},
                    rattachement.capture)
                for (const champ of ["id", "categorie_prestation_id", "type_prestation_id", "statut_id",
                    "technicien_id", "date_debut", "date_fin", "cote_id", "position_id", "rive_id", "instant", "auteur_id"]) {
                    if (QfFeatureUtils.attributeIsNull(modele.attribute(champ)))
                        attributs[champ] = rattachement.defaults.attribute(champ)
                }
                missionTerrain.modifierBrouillon(attributs)
            }
            const parent = missionTerrain.enAttente
            missionTerrain.enAttente = null
            if (!parent || missionTerrain.panneau.state !== "Add" || missionTerrain.panneau.featureModel.currentLayer !== parent.couche)
                return
            const f = missionTerrain.panneau.featureModel.feature
            if (parent.prestation) f.setAttribute("prestation_id", parent.prestation)
            else {
                f.setAttribute("famille", parent.famille)
                f.setAttribute("parent_id", parent.id)
            }
            missionTerrain.panneau.featureModel.feature = f
        }
        function onClosed() {
            const uid = missionTerrain.dessinEnCours
            missionTerrain.dessinEnCours = ""
            if (uid) Qt.callLater(missionTerrain.revenirAuDessin, uid)
        }
    }
    Connections {
        target: missionTerrain.panneau ? missionTerrain.panneau.digitizingToolbar : null
        function onCancel() { missionTerrain.interrompreRattachement() }
    }
    Connections {
        target: missionTerrain.tableau
        function onActiveLayerChanged() { missionTerrain.interrompreRattachement() }
    }
    Connections {
        target: missionTerrain.mode
        function onStateChanged() { missionTerrain.interrompreRattachement() }
    }

    component BoutonFiche: Button {
        id: commande
        parent: iface.mainWindow().contentItem
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.horizontalCenterOffset: commande.parent.width > commande.parent.height && missionTerrain.fiche.visible
            ? Math.min(0, Math.max(commande.width / 2 + 60,
                (missionTerrain.fiche.x - 8) / 2) - commande.parent.width / 2) : 0
        z: 90
        implicitHeight: 44
        implicitWidth: contentItem.implicitWidth + 26
        background: Rectangle { radius: 8; color: commande.down ? "#184535" : "#255D47" }
        contentItem: Text {
            text: commande.text
            color: "white"
            font.bold: true
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
        }
    }

    BoutonFiche {
        id: bouton
        y: 8
        visible: (missionTerrain.depuisObjet || !!missionTerrain.enAttente) && !missionTerrain.panneau.visible
        text: missionTerrain.dessinEnCours ? "Revenir à la prestation"
            : missionTerrain.enAttente ? "Annuler le rattachement" : "Depuis cet objet"
        onClicked: {
            if (missionTerrain.enAttente) missionTerrain.interrompreRattachement()
            else choixParent.open()
        }
        Menu {
            id: choixParent
            y: bouton.height
            width: Math.min(300, iface.mainWindow().contentItem.width - 12)
            Material.theme: Material.Light
            background: Rectangle { color: "white"; border.color: "#64766B"; radius: 6 }
            MenuItem {
                text: "Créer une prestation"
                visible: !!missionTerrain.parentPrestation
                height: visible ? implicitHeight : 0
                onTriggered: missionTerrain.nouvelle(missionTerrain.parentPrestation,
                    missionTerrain.objet.famille === "desordres" ? missionTerrain.objet.id : "")
            }
            MenuItem {
                text: "Associer à une prestation existante"
                visible: !!missionTerrain.objet && missionTerrain.objet.famille === "desordres"
                height: visible ? implicitHeight : 0
                onTriggered: prestationsExistantes.ouvrir(missionTerrain.objet)
            }
            MenuItem {
                text: "Consigner une observation"
                visible: !!missionTerrain.creationPossible.Observation
                height: visible ? implicitHeight : 0
                onTriggered: missionTerrain.demarrer("Observation", "Consigner une observation", true)
            }
            MenuItem {
                text: "Créer un objet lié…"
                visible: missionTerrain.actionsObjetsLies.length > 0
                height: visible ? implicitHeight : 0
                onTriggered: {
                    creation.options = missionTerrain.creationPossible
                    famille.currentIndex = 0
                    dimension.currentIndex = 0
                    creation.open()
                }
            }
        }
    }

    Dialog {
        id: creation
        parent: iface.mainWindow().contentItem
        anchors.centerIn: parent
        modal: true
        title: "Créer un objet lié"
        standardButtons: Dialog.Ok | Dialog.Cancel
        property var options: ({})
        contentItem: Column {
            spacing: 8
            ComboBox {
                id: famille
                width: 240
                model: Object.keys(creation.options).filter(label => label !== "Observation").sort()
                onActivated: dimension.currentIndex = 0
            }
            ComboBox {
                id: dimension
                width: famille.width
                model: creation.options[famille.currentText] || []
                textRole: "geometry"
                visible: count > 1
            }
        }
        onAccepted: {
            const variantes = options[famille.currentText]
            if (variantes && variantes.length)
                missionTerrain.demarrer(variantes[Math.max(0,dimension.currentIndex)].layer,
                    famille.currentText === "Désordre" ? "Dessinez le désordre" : "Dessinez l’objet")
        }
    }

    function identifiant(value) {
        return typeof value === "string" && /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(value)
    }

    function lire(couche, filtre, lireEntite) {
        const it = QfLayerUtils.createFeatureIteratorFromExpression(couche, filtre)
        const lignes = []
        try {
            while (it.hasNext()) lignes.push(lireEntite(it.next()))
        } finally {
            it.close()
        }
        return lignes
    }

    function couche(nom) {
        return qgisProject.mapLayersByName(nom)[0]
    }

    function ouvrirFiche(cible, id) {
        if (!cible || !identifiant(id)) return
        fiche.selection.clear()
        fiche.selection.model.setFeatures(cible, '"id" = \'' + id + '\'')
        fiche.selection.focusedItem = 0
        fiche.state = "FeatureForm"
    }

    readonly property var consultation: {
        if (!fiche || fiche.state !== "FeatureForm" || fiche.selection.focusedItem < 0)
            return null
        const couche = fiche.selection.focusedLayer
        if (!couche) return null
        const f = fiche.selection.focusedFeature
        if (/^(Emprise au départ|Dessin) · (Point|Ligne|Surface)$/.test(couche.name))
            return {projection: f.attribute("prestation_id")}
        const id = f.attribute("id")
        if (couche.name.startsWith("Dessins de désordres · ")) return {disorderProjection: f.attribute("desordre_id")}
        if (couche.name.startsWith("Désordres hérités au départ · ")) return {disorderProjection: id}
        if (!identifiant(id)) return null
        if (couche.name === "Prestations") return {famille: "prestations", id: id, readOnly: couche.readOnly}
        if (f.attribute("terrain_famille") === "desordres") return {famille: "desordres", id: id}
        return null
    }

    BoutonFiche {
        y: bouton.visible ? bouton.y + bouton.height + 4 : bouton.y
        visible: !!missionTerrain.consultation && !missionTerrain.panneau.visible
            && missionTerrain.consultation.famille !== "prestations"
        text: missionTerrain.consultation && missionTerrain.consultation.projection ? "Ouvrir la prestation"
            : missionTerrain.consultation && missionTerrain.consultation.disorderProjection ? "Ouvrir le désordre"
            : "Prestations associées"
        onClicked: {
            const c = missionTerrain.consultation
            if (c.projection) missionTerrain.ouvrirFiche(missionTerrain.couche("Prestations"), c.projection)
            else if (c.disorderProjection) missionTerrain.ouvrirFiche(missionTerrain.couche("Désordre"), c.disorderProjection)
            else liens.ouvrir(c)
        }
    }

    Dialog {
        id: prestationsExistantes
        parent: iface.mainWindow().contentItem
        anchors.centerIn: parent
        width: Math.min(490, parent.width - 18)
        height: Math.min(560, parent.height - 18)
        modal: true
        title: "Associer à une prestation existante"
        standardButtons: Dialog.Cancel
        property var desordre
        property var resultats: []

        function ouvrir(objet) {
            desordre = objet
            recherchePrestation.clear()
            autres.checked = false
            const f = missionTerrain.couche("Prestations")
            if (!f || f.readOnly) return
            const deja = new Set(missionTerrain.lire(missionTerrain.couche("Associations des prestations"),
                '"famille" = \'desordres\' AND "objet_id" = \'' + objet.id + '\'',
                feature => feature.attribute("prestation_id")))
            resultats = missionTerrain.lire(f, '"verrou" IS NULL AND "origine" <> \'À dessiner\'', feature => ({
                id: feature.attribute("id"), libelle: QfFeatureUtils.displayName(f, feature),
                date: liens.jour(feature.attribute("date_debut")),
                memePatrimoine: feature.attribute("famille") === objet.parent
                    && feature.attribute("parent_id") === objet.parentId
            })).filter(row => !deja.has(row.id))
                .sort((a, b) => b.date.localeCompare(a.date) || a.libelle.localeCompare(b.libelle))
            open()
        }

        contentItem: ColumnLayout {
            TextField {
                id: recherchePrestation
                Layout.fillWidth: true
                placeholderText: "Rechercher une prestation"
            }
            CheckBox {
                id: autres
                text: "Inclure les autres patrimoines de la mission"
            }
            ListView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                model: prestationsExistantes.resultats.filter(row => (autres.checked || row.memePatrimoine)
                    && liens.cle(row.libelle + " " + row.date).includes(liens.cle(recherchePrestation.text)))
                delegate: ItemDelegate {
                    width: ListView.view.width
                    text: modelData.libelle + (modelData.date ? " · " + liens.dateAffichee(modelData.date) : "")
                    onClicked: {
                        prestationsExistantes.close()
                        liens.ouvrir({famille: "prestations", id: modelData.id, ajout: prestationsExistantes.desordre.id})
                    }
                }
                Label {
                    anchors.centerIn: parent
                    visible: parent.count === 0
                    text: "Aucune prestation disponible."
                }
                ScrollBar.vertical: ScrollBar {}
            }
        }
    }

    Dialog {
        id: liens
        parent: iface.mainWindow().contentItem
        anchors.centerIn: parent
        width: Math.min(520, parent.width - 18)
        height: Math.min(650, parent.height - 18)
        modal: true
        closePolicy: Popup.NoAutoClose
        title: prestation ? "Emprise et associations" : "Prestations associées"
        property var source: null
        property var configuration: ({})
        property var initiaux: ({})
        property var selection: ({})
        property var candidats: []
        property bool composants: false
        property bool confirmation: false
        property bool confirmerAbandon: false
        property string origine: "sources"
        property string origineInitiale: "sources"
        property string debut: ""
        property string fin: ""
        property bool filtre: true
        property bool inclureSansDate: true
        property bool daterComposants: false
        readonly property bool prestation: !!source && source.famille === "prestations"
        readonly property bool retenus: !!source && (!!source.verrou || (configuration.retenues || []).includes(source.famille + "/" + source.id))
        readonly property bool editable: prestation && !source.readOnly && !retenus
        readonly property bool principal: prestation && ["digues", "ah_sections", "ah_ouvrage",
            "ah_stockage", "milieux_naturels"].includes(source.parent)
        // Les deux familles restent liées, indépendamment de la page ou de la période affichée.
        readonly property var choix: Object.keys(selection)
        readonly property var sources: choix.filter(k => selection[k] === 1)
        readonly property bool modifies: origine !== origineInitiale || choix.length !== Object.keys(initiaux).length
            || choix.some(k => !initiaux[k] || !initiaux[k].endsWith("/" + selection[k]))
        readonly property bool nouvelleEmprise: origine !== origineInitiale
            || sources.some(k => !initiaux[k] || !initiaux[k].endsWith("/1"))
            || Object.keys(initiaux).some(k => initiaux[k].endsWith("/1") && selection[k] !== 1)
        readonly property bool dessin: editable && !source.nouvelle && source.origine === "À dessiner" && !modifies
        readonly property bool abandon: dessin && source.fid > Number(expressions.evaluate("@gemapi_derniere_prestation_exportee"))

        function trouver(famille, uid, config = configuration) {
            if (!missionTerrain.identifiant(uid)) return null
            for (const nom of config[famille] || []) {
                const couche = missionTerrain.couche(nom)
                const rows = missionTerrain.lire(couche, '"id" = \'' + uid + '\'', f => f)
                if (rows.length) return {couche: couche, feature: rows[0]}
            }
            return null
        }

        function ouvrir(ficheSource) {
            configuration = JSON.parse(expressions.evaluate("@gemapi_associations") || "{}")
            // Les déclencheurs du GeoPackage peuvent avoir modifié la fiche affichée.
            if (ficheSource.famille === "prestations" && !ficheSource.nouvelle) {
                const cible = trouver("prestations", ficheSource.id)
                if (!cible) {
                    iface.mainWindow().displayToast("Rouvrez la fiche enregistrée.")
                    return
                }
                const f = cible.feature
                ficheSource = Object.assign({}, ficheSource, {parent: f.attribute("famille"),
                    parentId: f.attribute("parent_id"), origine: f.attribute("origine"),
                    fid: Number(f.attribute("fid")),
                    debut: jour(f.attribute("date_debut")), fin: jour(f.attribute("date_fin")),
                    verrou: QfFeatureUtils.attributeIsNull(f.attribute("verrou")) ? "" : f.attribute("verrou")})
            }
            source = ficheSource
            const associes = {}
            if (!source.nouvelle) {
                const filtre = prestation ? '"prestation_id" = \'' + source.id + '\''
                    : '"famille" = \'desordres\' AND "objet_id" = \'' + source.id + '\''
                for (const lien of missionTerrain.lire(missionTerrain.couche("Associations des prestations"), filtre, f => [
                        prestation ? f.attribute("famille") + "/" + f.attribute("objet_id")
                                   : "prestations/" + f.attribute("prestation_id"),
                        f.attribute("id") + "/" + Number(f.attribute("contribue_emprise"))]))
                    associes[lien[0]] = lien[1]
            }
            initiaux = associes
            const roles = {}
            for (const k of Object.keys(associes)) roles[k] = associes[k].endsWith("/1") ? 1 : 0
            const modeEnregistre = source.origine === "Patrimoine de rattachement" ? "patrimoine"
                : ["Prestation","À dessiner"].includes(source.origine) ? "dessin"
                : source.origine === "Objets associés" ? "sources" : ""
            origineInitiale = modeEnregistre
            origine = modeEnregistre
            if (source.nouvelle && typeof source.desir === "string" && source.desir) {
                const souhait = JSON.parse(source.desir)
                for (const id of souhait.liens) roles[id] = souhait.sources.includes(id) ? 1 : 0
                origine = souhait.mode
            }
            if (source.ajout && editable && roles["desordres/" + source.ajout] === undefined)
                roles["desordres/" + source.ajout] = 0
            selection = roles
            filtre = true
            inclureSansDate = true
            daterComposants = false
            debut = decalage(source.debut, -7)
            fin = decalage(source.fin || source.debut, 7)
            composants = prestation && !source.ajout && (sources.some(key => !key.startsWith("desordres/"))
                || (source.nouvelle && principal && Object.keys(roles).some(key => !key.startsWith("desordres/")))
                || (principal && !retenus && !Object.keys(roles).length))
            tous.checked = false
            seulementLiens.checked = !!source.ajout
            recherche.clear()
            message.text = ""
            confirmation = false
            confirmerAbandon = false
            const items = []
            if (prestation) {
                const patrimoine = {}
                const rows = missionTerrain.lire(missionTerrain.couche("Catalogue patrimonial"), "TRUE", f => ({
                    id: f.attribute("famille") + "/" + f.attribute("id"), famille: f.attribute("famille"),
                    date: jour(f.attribute("date_metier")), nom: f.attribute("libelle"), parent: f.attribute("parent_famille") + "/" + f.attribute("parent_id")
                }))
                for (const row of rows) patrimoine[row.id] = row
                const support = source.parent + "/" + source.parentId
                for (const row of rows) {
                    const famille = configuration.composants[row.famille]
                    if (famille) {
                        if (row.parent === support || associes[row.id])
                            items.push({id: row.id, nom: row.nom, date: row.date, sousArbre: true, composant: true, direct: row.parent === support,
                                contexte: famille + (row.parent === support ? "" : " · historique hors parent")})
                    } else if (row.famille === "desordres") {
                        const vus = new Set()
                        let parent = row.parent
                        while (parent && parent !== support && !vus.has(parent)) {
                            vus.add(parent)
                            parent = patrimoine[parent] ? patrimoine[parent].parent : null
                        }
                        const contexte = patrimoine[row.parent]
                        items.push({id: row.id, nom: row.nom, date: row.date, sousArbre: parent === support, composant: false,
                                    contexte: contexte ? contexte.nom : ""})
                    }
                }
            } else {
                for (const cle of Object.keys(associes)) {
                    const cible = trouver("prestations", cle.split("/")[1])
                    if (cible) items.push({id: cle, nom: QfFeatureUtils.displayName(cible.couche, cible.feature)})
                }
            }
            candidats = items.sort((a, b) => a.nom.localeCompare(b.nom))
            if (source.nouvelle && composants && !items.some(i => i.composant)) composants = false
            open()
        }

        function parentEffectif(famille, id, config = configuration) {
            const cible = trouver(famille, id, config)
            if (cible)
                return missionTerrain.emprise({famille: famille, id: id, mobile: true, couche: cible.couche,
                    feature: cible.feature, fid: Number(cible.feature.attribute("fid")),
                    nom: QfFeatureUtils.displayName(cible.couche, cible.feature)})
            const rows = missionTerrain.lire(missionTerrain.couche("Catalogue patrimonial"),
                '"famille" = \'' + famille + '\' AND "id" = \'' + id + '\'',
                f => ({famille: famille, id: id, nom: f.attribute("libelle"),
                       type: Number(f.attribute("type_capture")), emprise: f.attribute("emprise")}))
            return rows[0]
        }

        function ficheLiee(cle) {
            const [famille, uid] = cle.split("/")
            const cible = trouver(famille, uid)
            if (!cible) {
                message.text = "Cette fiche n’est plus disponible."
                return
            }
            missionTerrain.ouvrirFiche(cible.couche, uid)
            close()
        }

        function jour(valeur) {
            if (QfFeatureUtils.attributeIsNull(valeur)) return ""
            return typeof valeur === "string" ? valeur.slice(0, 10) : Qt.formatDate(valeur, "yyyy-MM-dd")
        }

        function dateAffichee(jourIso) {
            return jourIso ? jourIso.split("-").reverse().join("/") : ""
        }

        function decalage(jour, jours) {
            const date = jour ? new Date(jour + "T12:00:00") : new Date()
            date.setDate(date.getDate() + jours)
            return Qt.formatDate(date, "yyyy-MM-dd")
        }

        function basculer(uid, role) {
            const copie = Object.assign({}, selection)
            if (role < 0) delete copie[uid]
            else copie[uid] = role
            selection = copie
            message.text = ""
        }

        function modeEmprise(valeur) {
            if (valeur === "patrimoine") {
                const copie = {}
                for (const uid of choix) copie[uid] = 0
                selection = copie
            }
            origine = valeur
            message.text = ""
        }

        function enregistrer() {
            const liste = {mode: origine, liens: choix, sources: sources}
            const heritage = origine === "patrimoine" && (source.nouvelle || nouvelleEmprise)
            const parent = heritage ? parentEffectif(source.parent, source.parentId) : null
            if (heritage && !missionTerrain.empriseDisponible(parent)) {
                message.text = "Emprise du patrimoine indisponible."
                return
            }
            if (source.nouvelle) {
                if (!missionTerrain.memeBrouillon(source)) {
                    message.text = "Le rattachement a changé. Rouvrez les choix d’emprise."
                    return
                }
                missionTerrain.modifierBrouillon(missionTerrain.attributsEmprise(liste, parent))
                close()
                iface.mainWindow().displayToast(origine === "dessin"
                    ? "Après validation de la fiche, dessinez son emprise sur la carte."
                    : "Emprise et associations prêtes. Validez la fiche pour enregistrer.")
                return
            }
            if (!confirmation) {
                confirmation = true
                message.text = !nouvelleEmprise ? "Modifier les liens en conservant l’emprise ?"
                    : heritage ? "Suivre la géométrie du patrimoine principal ?"
                    : sources.length ? "Recalculer l’emprise à partir des sources cochées au retour ?"
                    : "Remplacer l’emprise actuelle ? Ajoutez ensuite un dessin à cette fiche."
                return
            }
            if (appliquer(liste, heritage ? parent : null)) {
                close()
                missionTerrain.ouvrirFiche(missionTerrain.couche("Prestations"), source.id)
                iface.mainWindow().displayToast(origine === "dessin" && nouvelleEmprise
                    ? "Ajoutez maintenant un dessin." : "Choix enregistrés.")
            } else {
                message.text = "Enregistrement refusé. Annulez puis rouvrez les associations."
            }
        }

        function rattacherComposant(cle) {
            if (!missionTerrain.memeBrouillon(source)) {
                message.text = "Le rattachement a changé. Rouvrez les choix d’emprise."
                return
            }
            const [famille, id] = cle.split("/")
            const parent = parentEffectif(famille, id)
            if (!parent || !missionTerrain.admissible(famille)) {
                message.text = "Le composant de rattachement n’est plus disponible."
                return
            }
            const reprise = missionTerrain.empriseDisponible(parent) ? parent : null
            const liste = {mode: reprise ? "patrimoine" : "",
                liens: choix.filter(key => key.startsWith("desordres/")), sources: []}
            missionTerrain.modifierBrouillon(Object.assign({famille: famille, parent_id: id},
                missionTerrain.attributsEmprise(liste, reprise)))
            close()
            iface.mainWindow().displayToast(reprise ? "Composant et emprise repris dans la fiche."
                : "Composant rattaché. Choisissez une emprise pour cette prestation.")
        }

        function appliquer(liste, parent) {
            const commande = missionTerrain.couche("Choix des associations")
            const feature = QfFeatureUtils.createFeature(commande)
            feature.setAttribute("prestation_id", source.id)
            feature.setAttribute("initial", JSON.stringify(Object.values(initiaux)))
            feature.setAttribute("selection", JSON.stringify(liste))
            if (parent) {
                feature.setAttribute("parent_capture", parent.famille + "/" + parent.id)
                feature.setAttribute("type_capture", parent.type)
                feature.setAttribute("emprise", parent.emprise)
            }
            return QfLayerUtils.addFeature(commande, feature)
        }

        function abandonner() {
            if (appliquer({mode: "abandon"}, null)) {
                close()
                missionTerrain.fiche.state = "Hidden"
                iface.mainWindow().displayToast("Création annulée.")
            } else {
                message.text = "Annulation refusée. Rouvrez la fiche pour vérifier son état."
            }
        }

        function cle(texte) {
            return (texte || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")
        }

        contentItem: ColumnLayout {
            spacing: 3
            Label {
                visible: liens.retenus
                Layout.fillWidth: true
                wrapMode: Text.Wrap
                text: liens.source && liens.source.verrou ? liens.source.verrou
                    : "Des associations sont conservées au bureau. Emprise et liens verrouillés."
            }
            RowLayout {
                visible: liens.editable && !liens.confirmation
                ComboBox {
                    Layout.fillWidth: true
                    Layout.minimumWidth: 0
                    displayText: currentIndex < 0 ? "Choisir l’emprise" : currentText
                    model: ["Suivre la géométrie du patrimoine", "Dessiner l’emprise sur la carte",
                            "Utiliser la géométrie des objets associés"]
                    currentIndex: ["patrimoine", "dessin", "sources"].indexOf(liens.origine)
                    onActivated: index => liens.modeEmprise(["patrimoine", "dessin", "sources"][index])
                }
                Button {
                    visible: liens.dessin
                    text: "Dessiner…"
                    onClicked: dimensions.open()
                    Menu {
                        id: dimensions
                        Repeater {
                            model: ["Point", "Ligne", "Surface"]
                            MenuItem {
                                text: modelData
                                onTriggered: {
                                    liens.close()
                                    missionTerrain.dessiner(liens.source, modelData)
                                }
                            }
                        }
                    }
                }
            }
            RowLayout {
                visible: liens.editable && liens.principal && !liens.confirmation
                RadioButton {
                    text: "Composants"
                    checked: liens.composants
                    onClicked: liens.composants = true
                }
                RadioButton {
                    text: "Désordres"
                    checked: !liens.composants
                    onClicked: liens.composants = false
                }
            }
            RowLayout {
                visible: liens.editable && !liens.confirmation
                TextField {
                    id: recherche
                    Layout.fillWidth: true
                    Layout.minimumWidth: 0
                    placeholderText: liens.composants ? "Composant…" : "Désordre…"
                }
                Button {
                    text: liens.filtre && (!liens.composants || liens.daterComposants) ? "Période ✓" : "Période…"
                    onClicked: {
                        periodeActive.checked = liens.filtre
                        nonDates.checked = liens.inclureSansDate
                        filtrerComposants.checked = liens.daterComposants
                        du.text = liens.dateAffichee(liens.debut)
                        au.text = liens.dateAffichee(liens.fin)
                        periode.open()
                    }
                }
            }
            Dialog {
                id: periode
                parent: iface.mainWindow().contentItem
                anchors.centerIn: parent
                width: Math.min(380, parent.width - 18)
                modal: true
                title: "Date de début des objets"
                function dateIso(texte) {
                    if (!/^\d{2}\/\d{2}\/\d{4}$/.test(texte)) return ""
                    const iso = texte.split("/").reverse().join("-")
                    const date = new Date(iso + "T12:00:00")
                    return !isNaN(date.getTime()) && Qt.formatDate(date, "yyyy-MM-dd") === iso ? iso : ""
                }
                readonly property string debutIso: dateIso(du.text)
                readonly property string finIso: dateIso(au.text)
                readonly property bool correcte: !!debutIso && !!finIso && debutIso <= finIso
                contentItem: ColumnLayout {
                    CheckBox { id: periodeActive; text: "Filtrer par période" }
                    Label {
                        Layout.fillWidth: true
                        wrapMode: Text.Wrap
                        text: "Du / au · JJ/MM/AAAA. Les liens restent visibles hors période."
                    }
                    RowLayout {
                        enabled: periodeActive.checked
                        TextField { id: du; Layout.fillWidth: true; Layout.minimumWidth: 0 }
                        TextField { id: au; Layout.fillWidth: true; Layout.minimumWidth: 0 }
                    }
                    Label { visible: periodeActive.checked && !periode.correcte; text: "Vérifiez les dates et leur ordre." }
                    Button {
                        enabled: periodeActive.checked
                        text: liens.source && liens.source.nouvelle ? "Aujourd’hui ± 7 jours" : "Prestation ± 7 jours"
                        onClicked: {
                            du.text = liens.dateAffichee(liens.decalage(liens.source.debut, -7))
                            au.text = liens.dateAffichee(liens.decalage(liens.source.fin || liens.source.debut, 7))
                        }
                    }
                    CheckBox { id: nonDates; text: "Inclure les objets non datés"; enabled: periodeActive.checked }
                    CheckBox { id: filtrerComposants; text: "Filtrer aussi les composants"; enabled: periodeActive.checked }
                    RowLayout {
                        Button { text: "Annuler"; onClicked: periode.close() }
                        Button {
                            text: "Appliquer"
                            enabled: !periodeActive.checked || periode.correcte
                            onClicked: {
                                liens.filtre = periodeActive.checked
                                liens.daterComposants = filtrerComposants.checked
                                liens.inclureSansDate = nonDates.checked
                                if (periode.correcte) {
                                    liens.debut = periode.debutIso
                                    liens.fin = periode.finIso
                                }
                                periode.close()
                            }
                        }
                    }
                }
            }
            CheckBox {
                id: tous
                visible: liens.editable && !liens.composants && !liens.confirmation
                text: "Tous les patrimoines de la mission"
            }
            CheckBox {
                id: seulementLiens
                visible: liens.editable && !liens.confirmation
                text: "Afficher seulement la sélection"
            }
            Label {
                Layout.fillWidth: true
                wrapMode: Text.Wrap
                visible: liens.prestation || liens.candidats.length > 0
                text: {
                    const n = liens.prestation ? liens.choix.length : liens.candidats.length
                    if (!liens.prestation) return n === 1 ? "1 prestation associée" : n + " prestations associées"
                    const objets = n === 1 ? "1 objet associé" : n + " objets associés"
                    return objets + " · " + liens.sources.length + " source(s) d’emprise"
                }
            }
            ListView {
                Layout.fillHeight: true
                Layout.fillWidth: true
                clip: true
                model: {
                    const query = liens.cle(recherche.text)
                    return liens.candidats.filter(row => {
                        const choisi = liens.selection[row.id] !== undefined
                        if (!liens.editable || seulementLiens.checked || liens.confirmation) return choisi
                        if (row.composant !== liens.composants) return false
                        const dateOk = !liens.filtre || (row.composant && !liens.daterComposants)
                            || (!row.date ? liens.inclureSansDate : (row.date >= liens.debut && row.date <= liens.fin))
                        return choisi || (dateOk && (tous.checked || row.sousArbre)
                            && liens.cle(row.nom + " " + row.contexte).includes(query))
                    })
                }
                ScrollBar.vertical: ScrollBar {}
                delegate: RowLayout {
                    width: ListView.view.width - 10
                    height: Math.max(50, titre.implicitHeight)
                    CheckBox {
                        visible: liens.editable && !liens.confirmation
                        checked: liens.selection[modelData.id] !== undefined
                        Accessible.name: "Lier " + modelData.nom
                        onToggled: liens.basculer(modelData.id, checked ? 0 : -1)
                    }
                    Label {
                        id: titre
                        Layout.fillWidth: true
                        wrapMode: Text.Wrap
                        text: modelData.nom + (modelData.contexte ? "\n" + modelData.contexte : "")
                            + (liens.prestation ? " · " + (liens.dateAffichee(modelData.date) || "Non daté") : "")
                            + ((!liens.editable || liens.confirmation) && liens.selection[modelData.id] === 1
                               ? " · Contribue à l’emprise" : "")
                        textFormat: Text.PlainText
                    }
                    CheckBox {
                        visible: liens.editable && !liens.confirmation && liens.origine !== "patrimoine"
                        text: "Emprise"
                        Accessible.name: "Utiliser " + modelData.nom + " pour l’emprise"
                        checked: liens.selection[modelData.id] === 1
                        enabled: !modelData.composant || modelData.direct || checked || (liens.initiaux[modelData.id] || "").endsWith("/1")
                        onToggled: liens.basculer(modelData.id, checked ? 1 : 0)
                    }
                    ToolButton {
                        text: "Ouvrir"
                        enabled: !liens.modifies && !liens.confirmation
                        onClicked: liens.ficheLiee(modelData.id)
                    }
                }
                Label {
                    anchors.centerIn: parent
                    visible: parent.count === 0 && !liens.confirmation
                    text: liens.editable ? "Aucun objet dans cette sélection."
                        : liens.prestation ? "Aucun objet associé dans cette mission."
                        : "Aucune prestation associée dans cette mission."
                }
            }
            Button {
                readonly property var objets: liens.choix.filter(key => !key.startsWith("desordres/"))
                visible: liens.editable && !!liens.source.nouvelle && objets.length === 1 && !liens.confirmation
                text: "Rattacher directement à ce composant"
                onClicked: liens.rattacherComposant(objets[0])
            }
            Label {
                visible: liens.dessin
                Layout.fillWidth: true
                wrapMode: Text.Wrap
                text: "Il reste à dessiner l’emprise pour terminer cette prestation."
            }
            Button {
                visible: liens.abandon
                text: liens.confirmerAbandon ? "Confirmer l’abandon" : "Abandonner la création"
                onClicked: {
                    if (liens.confirmerAbandon) liens.abandonner()
                    else {
                        liens.confirmerAbandon = true
                        message.text = "Supprimer cette fiche en cours et ses associations ?"
                    }
                }
            }
            Label {
                id: message
                visible: !!text
                Layout.fillWidth: true
                wrapMode: Text.Wrap
            }
            RowLayout {
                Layout.alignment: Qt.AlignRight
                Button {
                    text: liens.confirmation ? "Retour" : liens.editable ? "Annuler" : "Fermer"
                    onClicked: {
                        if (liens.confirmation) {
                            liens.confirmation = false
                            message.text = ""
                        } else liens.close()
                    }
                }
                Button {
                    visible: liens.editable
                    enabled: liens.editable && !!liens.origine && (liens.confirmation || liens.modifies || !!liens.source.nouvelle)
                        && (liens.origine !== "sources" || liens.sources.length > 0)
                    text: liens.confirmation ? "Confirmer" : liens.source && liens.source.nouvelle
                        ? "Appliquer à la fiche" : "Enregistrer"
                    onClicked: liens.enregistrer()
                }
            }
        }
    }
}
