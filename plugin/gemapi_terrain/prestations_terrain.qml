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
    readonly property var objet: {
        if (!fiche || fiche.state !== "FeatureForm" || fiche.selection.focusedItem < 0)
            return null
        const couche = fiche.selection.focusedLayer
        if (!couche || !couche.readOnly)
            return null
        const id = fiche.selection.focusedFeature.attribute("id")
        const famille = fiche.selection.focusedFeature.attribute("famille")
        if (typeof famille !== "string" || !/^[a-z_]+$/.test(famille)) return null
        if (typeof id !== "string" || !/^[a-f0-9-]{36}$/.test(id))
            return null
        const catalogue = qgisProject.mapLayersByName("Catalogue patrimonial")[0]
        if (!catalogue) return null
        const it = QfLayerUtils.createFeatureIteratorFromExpression(catalogue,
            "\"id\" = '" + id + "' AND \"famille\" = '" + famille + "'")
        const parent = it.hasNext() ? it.next() : null
        it.close()
        return parent ? { id: id, famille: parent.attribute("famille"), nom: parent.attribute("libelle") } : null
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
            const parent = action.enAttente
            action.enAttente = null
            if (!parent || action.panneau.state !== "Add" || action.panneau.featureModel.currentLayer !== parent.couche)
                return
            const f = action.panneau.featureModel.feature
            f.setAttribute("famille", parent.famille)
            f.setAttribute("parent_id", parent.id)
            action.panneau.featureModel.feature = f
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
            width: 180
            Material.theme: Material.Light
            background: Rectangle { color: "white"; border.color: "#64766B"; radius: 6 }
            MenuItem { text: "Saisir un point"; onTriggered: action.demarrer("Point") }
            MenuItem { text: "Saisir une ligne"; onTriggered: action.demarrer("Ligne") }
            MenuItem { text: "Saisir une surface"; onTriggered: action.demarrer("Surface") }
        }
    }
}
