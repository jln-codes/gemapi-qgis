import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Material
import org.qfield.core

Item {
    id: action
    readonly property var fiche: iface.findItemByObjectName("featureForm")
    readonly property var panneau: iface.findItemByObjectName("overlayFeatureFormDrawer")
    readonly property var tableau: iface.findItemByObjectName("dashBoard")
    readonly property var mode: iface.findItemByObjectName("stateMachine")
    property var enAttente: null
    property var apercu: null
    readonly property var objet: {
        if (!fiche || fiche.state !== "FeatureForm" || fiche.selection.focusedItem < 0)
            return null
        const couche = fiche.selection.focusedLayer
        if (!couche || !couche.readOnly)
            return null
        const feature = fiche.selection.focusedFeature
        const id = feature.attribute("id")
        const famille = feature.attribute("famille")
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
            emprise: parent.attribute("emprise"), type: Number(parent.attribute("type_capture")),
            couche: couche, fid: Number(feature.attribute("terrain_fid"))
        } : null
    }

    function reprendre() {
        const parent = objet
        if (!parent || !parent.emprise || parent.type < 1 || parent.type > 6)
            return
        const dimension = ["Point", "Ligne", "Surface"][(parent.type - 1) % 3]
        const cible = qgisProject.mapLayersByName("Saisie · " + dimension)[0]
        if (!cible || cible.readOnly || !tableau.allowActiveLayerChange || panneau.opened)
            return
        const geometrie = QfGeometryUtils.createGeometryFromWkt(parent.emprise)
        const f = QfFeatureUtils.createFeature(cible, geometrie)
        if (QfFeatureUtils.attributeIsNull(f.attribute("id"))) {
            iface.mainWindow().displayToast("Impossible de préparer la géométrie du patrimoine.")
            return
        }
        enAttente = null
        fiche.state = "Hidden"
        tableau.activeLayer = cible
        iface.mainWindow().changeMode("digitize")
        if (tableau.activeLayer !== cible) return
        panneau.featureModel.currentLayer = cible
        panneau.featureModel.feature = f
        panneau.featureModel.resetAttributes(true)
        const brouillon = panneau.featureModel.feature
        brouillon.setAttribute("famille", parent.famille)
        brouillon.setAttribute("parent_id", parent.id)
        brouillon.setAttribute("parent_capture", parent.famille + "/" + parent.id)
        brouillon.setAttribute("type_capture", parent.type)
        brouillon.setAttribute("capture_terrain", new Date().toISOString())
        panneau.featureModel.feature = brouillon
        apercu = { couche: parent.couche, fid: parent.fid, cible: cible, feature: brouillon }
        panneau.state = "Add"
        panneau.open()
        iface.mainWindow().displayToast("Vérifiez sur la carte l’emprise de " + parent.nom)
    }

    function demarrer(dimension) {
        const parent = objet
        const cible = qgisProject.mapLayersByName("Saisie · " + dimension)[0]
        if (!parent || !cible || cible.readOnly || !tableau.allowActiveLayerChange || panneau.opened)
            return
        fiche.state = "Hidden"
        tableau.activeLayer = cible
        iface.mainWindow().changeMode("digitize")
        if (tableau.activeLayer !== cible) return
        enAttente = { id: parent.id, famille: parent.famille, couche: cible, nom: parent.nom }
        iface.mainWindow().displayToast("Dessinez la prestation pour " + parent.nom)
    }

    Connections {
        target: action.panneau
        function onOpened() {
            const capture = action.apercu
            if (capture && action.panneau.featureModel.currentLayer === capture.cible) {
                const settings = iface.mapCanvas().mapSettings
                settings.setExtent(QfFeatureUtils.extent(settings, capture.cible, capture.feature), true)
                if (Number.isSafeInteger(capture.fid))
                    QfLayerUtils.selectFeaturesInLayer(capture.couche, [capture.fid])
            }
            const parent = action.enAttente
            action.enAttente = null
            if (!parent || action.panneau.state !== "Add" || action.panneau.featureModel.currentLayer !== parent.couche)
                return
            const f = action.panneau.featureModel.feature
            f.setAttribute("famille", parent.famille)
            f.setAttribute("parent_id", parent.id)
            action.panneau.featureModel.feature = f
        }
        function onClosed() {
            if (action.apercu && Number.isSafeInteger(action.apercu.fid))
                QfLayerUtils.selectFeaturesInLayer(action.apercu.couche, [])
            action.apercu = null
        }
    }
    Connections {
        target: action.panneau ? action.panneau.digitizingToolbar : null
        function onCancel() { action.enAttente = null }
    }
    Connections {
        target: action.tableau
        function onActiveLayerChanged() { action.enAttente = null }
    }
    Connections {
        target: action.mode
        function onStateChanged() { action.enAttente = null }
    }

    Button {
        id: bouton
        parent: iface.mainWindow().contentItem
        anchors.left: parent.left
        anchors.leftMargin: mainButtonMargin()
        function mainButtonMargin() {
            return Math.max(60, Math.min((parent.width - width) / 2,
                action.fiche.visible && parent.width > parent.height ? action.fiche.x - width - 8 : parent.width))
        }
        anchors.top: parent.top
        anchors.topMargin: 8
        visible: (!!action.objet || !!action.enAttente) && !action.panneau.visible
        z: 90
        implicitHeight: 44
        implicitWidth: contentItem.implicitWidth + 26
        background: Rectangle { radius: 8; color: bouton.down ? "#184535" : "#255D47" }
        contentItem: Text {
            text: bouton.text
            color: "white"
            font.bold: true
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
        }
        text: action.enAttente ? "Annuler le rattachement" : "Depuis cet objet"
        onClicked: {
            if (action.enAttente) action.enAttente = null
            else choix.open()
        }
        Menu {
            id: choix
            y: bouton.height
            width: 275
            Material.theme: Material.Light
            background: Rectangle { color: "white"; border.color: "#64766B"; radius: 6 }
            MenuItem { text: "Saisir un point"; onTriggered: action.demarrer("Point") }
            MenuItem { text: "Saisir une ligne"; onTriggered: action.demarrer("Ligne") }
            MenuItem { text: "Saisir une surface"; onTriggered: action.demarrer("Surface") }
            MenuItem {
                text: "Reprendre la géométrie du patrimoine"
                enabled: !!(action.objet && action.objet.emprise)
                onTriggered: action.reprendre()
            }
        }
    }
}
