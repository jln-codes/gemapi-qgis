import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Controls.Material
import org.qfield.core
import org.qfield.gui

Item {
    id: action
    readonly property var fiche: iface.findItemByObjectName("featureForm")
    readonly property var panneau: iface.findItemByObjectName("overlayFeatureFormDrawer")
    readonly property var tableau: iface.findItemByObjectName("dashBoard")
    readonly property var mode: iface.findItemByObjectName("stateMachine")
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
        anchors.bottomMargin: 3
        visible: {
            const couches = iface.mapCanvas().mapSettings.layers
            for (let i = 0; i < couches.length; i++)
                if (couches[i].name === "OpenStreetMap") return true
            return false
        }
        padding: 3
        textFormat: Text.RichText
        text: '<a href="https://www.openstreetmap.org/copyright">© les contributeurs d’OpenStreetMap</a>'
        onLinkActivated: link => Qt.openUrlExternally(link)
        background: Rectangle { color: "white"; opacity: 0.94 }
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
        const multiple = parties[1] && (initial >= 4 || parent.famille === "sites_terrestres"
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
        const choixInitial = identifiant(desordre)
            ? JSON.stringify({mode: "", liens: ["desordres/" + desordre], sources: []}) : null
        rattachementInitial = {famille: parent.famille, id: parent.id, choixInitial: choixInitial,
            defaults: defaults}
        panneau.state = "Add"
        panneau.open()
    }

    function ouvrirChoixEmprise() {
        const cible = couche("Prestations")
        if (panneau.opened && panneau.state === "Add" && panneau.featureModel.currentLayer === cible) {
            const f = panneau.featureModel.feature
            const famille = f.attribute("famille")
            const parent = f.attribute("parent_id")
            if (!admissible(famille) || !identifiant(parent)) {
                iface.mainWindow().displayToast("Choisissez d’abord le patrimoine de rattachement.")
                return
            }
            liens.ouvrir({famille: "prestations", nouvelle: true, parent: famille, parentId: parent,
                id: f.attribute("id"), origine: f.attribute("origine"),
                desir: f.attribute("selection_initiale"), debut: liens.jour(f.attribute("date_debut")),
                fin: liens.jour(f.attribute("date_fin"))})
        } else if (consultation && consultation.famille === "prestations") {
            liens.ouvrir(consultation)
        }
    }

    Connections {
        target: iface
        function onExecuteAction(url) {
            if (url === "qfield://gemapi-emprise") action.ouvrirChoixEmprise()
        }
    }

    Connections {
        target: action.panneau ? action.panneau.featureForm : null
        function onAboutToSave() {
            action.dessinASauver = ""
            if (action.panneau.state !== "Add"
                || action.panneau.featureModel.currentLayer !== action.couche("Prestations")) return
            const f = action.panneau.featureModel.feature
            if (f.attribute("origine") === "À dessiner")
                action.dessinASauver = f.attribute("id")
        }
        function onCreated() {
            if (action.dessinASauver) {
                action.dessinApresValidation = action.dessinASauver
                apresCreation.restart()
            }
            action.dessinASauver = ""
        }
    }

    Timer {
        id: apresCreation
        interval: 150
        repeat: true
        onTriggered: {
            if (action.panneau.visible) return
            stop()
            const uid = action.dessinApresValidation
            action.dessinApresValidation = ""
            action.revenirAuDessin(uid)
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
        target: action.panneau
        function onOpened() {
            const rattachement = action.rattachementInitial
            action.rattachementInitial = null
            if (rattachement && action.panneau.state === "Add"
                && action.panneau.featureModel.currentLayer === action.couche("Prestations")) {
                // Renseigner le parent après l’initialisation de la liste filtrée par famille.
                const modele = action.panneau.featureForm.model
                // QField peut réinitialiser les champs lors de la réouverture du tiroir.
                for (const champ of ["id", "categorie_prestation_id", "type_prestation_id", "statut_id", "technicien_id", "date_debut", "date_fin",
                    "cote_id", "position_id", "rive_id", "instant", "auteur_id"]) {
                    if (!modele.attribute(champ))
                        modele.changeAttribute(champ, rattachement.defaults.attribute(champ))
                }
                modele.changeAttribute("famille", rattachement.famille)
                modele.changeAttribute("parent_id", rattachement.id)
                if (rattachement.choixInitial)
                    modele.changeAttribute("selection_initiale", rattachement.choixInitial)
            }
            const parent = action.enAttente
            action.enAttente = null
            if (!parent || action.panneau.state !== "Add" || action.panneau.featureModel.currentLayer !== parent.couche)
                return
            const f = action.panneau.featureModel.feature
            if (parent.prestation) f.setAttribute("prestation_id", parent.prestation)
            else {
                f.setAttribute("famille", parent.famille)
                f.setAttribute("parent_id", parent.id)
            }
            action.panneau.featureModel.feature = f
        }
        function onClosed() {
            const uid = action.dessinEnCours
            action.dessinEnCours = ""
            if (uid) Qt.callLater(action.revenirAuDessin, uid)
        }
    }
    Connections {
        target: action.panneau ? action.panneau.digitizingToolbar : null
        function onCancel() { action.interrompreRattachement() }
    }
    Connections {
        target: action.tableau
        function onActiveLayerChanged() { action.interrompreRattachement() }
    }
    Connections {
        target: action.mode
        function onStateChanged() { action.interrompreRattachement() }
    }

    component BoutonFiche: Button {
        id: commande
        parent: iface.mainWindow().contentItem
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.horizontalCenterOffset: commande.parent.width > commande.parent.height && action.fiche.visible
            ? Math.min(0, Math.max(commande.width / 2 + 60,
                (action.fiche.x - 8) / 2) - commande.parent.width / 2) : 0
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
        visible: (action.depuisObjet || !!action.enAttente) && !action.panneau.visible
        text: action.dessinEnCours ? "Revenir à la prestation"
            : action.enAttente ? "Annuler le rattachement" : "Depuis cet objet"
        onClicked: {
            if (action.enAttente) action.interrompreRattachement()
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
                visible: !!action.parentPrestation
                height: visible ? implicitHeight : 0
                onTriggered: action.nouvelle(action.parentPrestation,
                    action.objet.famille === "desordres" ? action.objet.id : "")
            }
            MenuItem {
                text: "Associer à une prestation existante"
                visible: !!action.objet && action.objet.famille === "desordres"
                height: visible ? implicitHeight : 0
                onTriggered: prestationsExistantes.ouvrir(action.objet)
            }
            MenuItem {
                text: "Consigner une observation"
                visible: !!action.creationPossible.Observation
                height: visible ? implicitHeight : 0
                onTriggered: action.demarrer("Observation", "Consigner une observation", true)
            }
            MenuItem {
                text: "Créer un objet lié…"
                visible: action.actionsObjetsLies.length > 0
                height: visible ? implicitHeight : 0
                onTriggered: {
                    creation.options = action.creationPossible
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
                action.demarrer(variantes[Math.max(0,dimension.currentIndex)].layer,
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
        if (/^(Historique|Dessin) · (Point|Ligne|Surface)$/.test(couche.name))
            return {projection: f.attribute("prestation_id")}
        const id = f.attribute("id")
        if (!identifiant(id)) return null
        if (couche.name === "Prestations") return {famille: "prestations", id: id, readOnly: couche.readOnly}
        if (f.attribute("terrain_famille") === "desordres") return {famille: "desordres", id: id}
        return null
    }

    BoutonFiche {
        y: bouton.visible ? bouton.y + bouton.height + 4 : bouton.y
        visible: !!action.consultation && !action.panneau.visible
            && action.consultation.famille !== "prestations"
        text: action.consultation && action.consultation.projection ? "Ouvrir la prestation"
            : "Prestations associées"
        onClicked: {
            const c = action.consultation
            if (c.projection) action.ouvrirFiche(action.couche("Prestations"), c.projection)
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
            const f = action.couche("Prestations")
            if (!f || f.readOnly) return
            const deja = new Set(action.lire(action.couche("Associations des prestations"),
                '"famille" = \'desordres\' AND "objet_id" = \'' + objet.id + '\'',
                feature => feature.attribute("prestation_id")))
            resultats = action.lire(f, '"verrou" IS NULL AND "origine" <> \'À dessiner\'', feature => ({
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
                    text: modelData.libelle + (modelData.date ? " · " + modelData.date : "")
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
            "ah_stockage", "sites_terrestres"].includes(source.parent)
        // Les deux familles restent liées, indépendamment de la page ou de la période affichée.
        readonly property var choix: Object.keys(selection)
        readonly property var sources: choix.filter(k => selection[k] === 1)
        readonly property bool modifies: origine !== origineInitiale || choix.length !== Object.keys(initiaux).length
            || choix.some(k => !initiaux[k] || !initiaux[k].endsWith("/" + selection[k]))
        readonly property bool nouvelleEmprise: origine !== origineInitiale
            || sources.some(k => !initiaux[k] || !initiaux[k].endsWith("/1"))
            || Object.keys(initiaux).some(k => initiaux[k].endsWith("/1") && selection[k] !== 1)
        readonly property bool autreCategorie: sources.length > 0 && sources[0].startsWith("desordres/") === composants
        readonly property bool dessin: editable && !source.nouvelle && source.origine === "À dessiner" && !modifies
        readonly property bool abandon: dessin && source.fid > Number(expressions.evaluate("@gemapi_derniere_prestation_exportee"))

        function trouver(famille, uid) {
            if (!action.identifiant(uid)) return null
            for (const nom of configuration[famille] || []) {
                const couche = action.couche(nom)
                const rows = action.lire(couche, '"id" = \'' + uid + '\'', f => f)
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
                for (const lien of action.lire(action.couche("Associations des prestations"), filtre, f => [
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
                : ["Désordres associés","Composants associés"].includes(source.origine) ? "sources" : ""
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
            composants = prestation && !source.ajout && (source.origine === "Composants associés"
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
                const rows = action.lire(action.couche("Catalogue patrimonial"), "TRUE", f => ({
                    id: f.attribute("famille") + "/" + f.attribute("id"), famille: f.attribute("famille"),
                    date: jour(f.attribute("date_metier")), nom: f.attribute("libelle"), parent: f.attribute("parent_famille") + "/" + f.attribute("parent_id")
                }))
                for (const row of rows) patrimoine[row.id] = row
                const support = source.parent + "/" + source.parentId
                for (const row of rows) {
                    const famille = configuration.composants[row.famille]
                    if (famille) {
                        if (row.parent === support || associes[row.id])
                            items.push({id: row.id, nom: row.nom, date: row.date, sousArbre: true, composant: true,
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

        function parentEffectif(famille, id) {
            const cible = trouver(famille, id)
            if (cible)
                return action.emprise({famille: famille, id: id, mobile: true, couche: cible.couche,
                    feature: cible.feature, fid: Number(cible.feature.attribute("fid")),
                    nom: QfFeatureUtils.displayName(cible.couche, cible.feature)})
            const rows = action.lire(action.couche("Catalogue patrimonial"),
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
            action.ouvrirFiche(cible.couche, uid)
            close()
        }

        function jour(valeur) {
            if (QfFeatureUtils.attributeIsNull(valeur)) return ""
            return typeof valeur === "string" ? valeur.slice(0, 10) : Qt.formatDate(valeur, "yyyy-MM-dd")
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
            if (valeur !== "sources") {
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
            if (heritage && (!parent || !parent.emprise || !(parent.type >= 1 && parent.type <= 6))) {
                message.text = "Emprise du patrimoine indisponible."
                return
            }
            if (source.nouvelle) {
                const f = action.panneau.featureModel.feature
                if (f.attribute("id") !== source.id || f.attribute("famille") !== source.parent
                    || f.attribute("parent_id") !== source.parentId) {
                    message.text = "Le rattachement a changé. Rouvrez les choix d’emprise."
                    return
                }
                const modele = action.panneau.featureForm.model
                modele.changeAttribute("selection_initiale", JSON.stringify(liste))
                modele.changeAttribute("parent_capture", heritage ? source.parent + "/" + source.parentId : null)
                modele.changeAttribute("type_capture", heritage ? parent.type : null)
                modele.changeAttribute("emprise", heritage ? parent.emprise : null)
                modele.changeAttribute("capture_terrain", heritage ? new Date().toISOString() : null)
                modele.changeAttribute("origine", heritage ? "Patrimoine de rattachement"
                    : origine === "dessin" ? "À dessiner"
                    : sources[0].startsWith("desordres/") ? "Désordres associés" : "Composants associés")
                close()
                iface.mainWindow().displayToast(origine === "dessin"
                    ? "Après validation de la fiche, dessinez son emprise sur la carte."
                    : "Emprise et associations prêtes. Validez la fiche pour enregistrer.")
                return
            }
            if (!confirmation) {
                confirmation = true
                message.text = !nouvelleEmprise ? "Modifier les liens en conservant l’emprise ?"
                    : heritage ? "Reprendre l’emprise du patrimoine principal ?"
                    : sources.length ? "Recalculer l’emprise à partir des sources cochées au retour ?"
                    : "Remplacer l’emprise actuelle ? Ajoutez ensuite un dessin à cette fiche."
                return
            }
            if (appliquer(liste, heritage ? parent : null)) {
                close()
                action.ouvrirFiche(action.couche("Prestations"), source.id)
                iface.mainWindow().displayToast(origine === "dessin" && nouvelleEmprise
                    ? "Ajoutez maintenant un dessin." : "Choix enregistrés.")
            } else {
                message.text = "Enregistrement refusé. Annulez puis rouvrez les associations."
            }
        }

        function appliquer(liste, parent) {
            const commande = action.couche("Choix des associations")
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
                action.fiche.state = "Hidden"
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
                    model: ["Reprendre l’emprise du patrimoine", "Dessiner l’emprise sur la carte",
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
                                    action.dessiner(liens.source, modelData)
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
                        du.text = liens.debut
                        au.text = liens.fin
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
                function valide(texte) {
                    const d = new Date(texte + "T12:00:00")
                    return !isNaN(d.getTime()) && Qt.formatDate(d, "yyyy-MM-dd") === texte
                }
                readonly property bool correcte: valide(du.text) && valide(au.text) && du.text <= au.text
                contentItem: ColumnLayout {
                    CheckBox { id: periodeActive; text: "Filtrer par période" }
                    Label {
                        Layout.fillWidth: true
                        wrapMode: Text.Wrap
                        text: "Du / au · AAAA-MM-JJ. Les liens restent visibles hors période."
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
                            du.text = liens.decalage(liens.source.debut, -7)
                            au.text = liens.decalage(liens.source.fin || liens.source.debut, 7)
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
                                    liens.debut = du.text
                                    liens.fin = au.text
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
                    return objets + (liens.autreCategorie && !seulementLiens.checked && !liens.confirmation
                        ? " · L’emprise utilise des objets de l’autre catégorie." : "")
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
                            + (liens.prestation ? " · " + (modelData.date || "Non daté") : "")
                            + ((!liens.editable || liens.confirmation) && liens.selection[modelData.id] === 1
                               ? " · Contribue à l’emprise" : "")
                        textFormat: Text.PlainText
                    }
                    CheckBox {
                        visible: liens.editable && !liens.confirmation && liens.origine === "sources"
                        text: "Emprise"
                        Accessible.name: "Utiliser " + modelData.nom + " pour l’emprise"
                        checked: liens.selection[modelData.id] === 1
                        enabled: !liens.sources.length || liens.sources[0].startsWith("desordres/") !== modelData.composant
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
                visible: liens.editable && !!liens.source.nouvelle && liens.choix.length === 1
                    && !liens.choix[0].startsWith("desordres/") && !liens.confirmation
                text: "Rattacher directement à ce composant"
                onClicked: {
                    const [famille, id] = liens.choix[0].split("/")
                    const modele = action.panneau.featureForm.model
                    modele.changeAttribute("selection_initiale", null)
                    modele.changeAttribute("parent_capture", null)
                    modele.changeAttribute("type_capture", null)
                    modele.changeAttribute("emprise", null)
                    modele.changeAttribute("capture_terrain", null)
                    modele.changeAttribute("origine", "")
                    modele.changeAttribute("famille", famille)
                    modele.changeAttribute("parent_id", id)
                    liens.ouvrir(Object.assign({}, liens.source, {parent: famille, parentId: id, origine: "", desir: ""}))
                }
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
