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
    readonly property var carte: iface.findItemByObjectName("mapCanvas")
    property string fichierMission: ""
    readonly property bool missionOuverte: !!contrat.mission && !!infoProjet &&
        !!fichierMission && infoProjet.filePath === fichierMission
    // QField conserve le projet chargé lorsqu’il affiche l’accueil ou un sélecteur.
    readonly property bool contexteCarte: missionOuverte && !!carte && carte.isEnabled
    property var couchesIdentifiables: []
    QfExpressionEvaluator { id: expressions; project: qgisProject }
    // La carte porte son attribution sous les contrôles et les fenêtres natifs.
    Label {
        id:attributionOsm
        objectName:"gemapiAttributionOsm"
        parent:iface.findItemByObjectName("mapCanvasContainer")
        z:5
        anchors.horizontalCenter:parent.horizontalCenter
        anchors.bottom:parent.bottom
        anchors.bottomMargin:Math.max(missionTerrain.carte.bottomMargin,iface.mainWindow().sceneBottomMargin)+56
        visible:missionTerrain.contexteCarte && !missionTerrain.fiche.visible && !missionTerrain.panneau.visible &&
            !menu.visible && !edition.visible && !recherche.visible && !historique.visible && !creationPatrimoine.visible &&
            missionTerrain.carte.mapSettings.layers.some(layer=>layer.name==="OpenStreetMap")
        font.pixelSize:12
        padding:3
        textFormat:Text.RichText
        text:'<a style="color: #205b9d" href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>'
        onLinkActivated:link=>Qt.openUrlExternally(link)
        background:Rectangle {color:"white";opacity:0.85;radius:3}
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
        visible: missionTerrain.contexteCarte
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
        Qt.callLater(()=>{
            const configuration=JSON.parse(expressions.evaluate("@gemapi_mission") || "{}")
            if (!identifiant(configuration.mission) || !configuration.roles) {
                message("Mission incompatible. Préparez un nouveau projet terrain.")
                return
            }
            couches=QfProjectUtils.mapLayers(qgisProject)
            fichierMission=infoProjet.filePath || qgisProject.fileName
            contrat=configuration
            couchesIdentifiables = Object.values(couches).filter(layer => layer.flags & MapLayer.Identifiable)
            iface.addItemToPluginsToolbar(identification)
        })
    }

    Component.onDestruction: {
        if (identification.checked) {
            for (const layer of couchesIdentifiables)
                if (layer) layer.flags = layer.flags | MapLayer.Identifiable
        }
    }

    function identifiant(value) {
        return typeof value === "string" && /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(value)
    }

    function lire(couche, filtre, lireEntite, limite = Infinity) {
        if (!couche) return []
        const it = QfLayerUtils.createFeatureIteratorFromExpression(couche, filtre)
        const lignes = []
        try {
            while (lignes.length < limite && it.hasNext()) lignes.push(lireEntite(it.next()))
        } finally {
            it.close()
        }
        return lignes
    }

    // Le contrat du projet indexe les rôles par identifiant de couche, indépendamment du libellé.
    property var contrat: ({roles:{},familles:{},tables:{},parents:{},libelles:{}})
    property var couches: ({})
    readonly property var dimensions: ["points", "lignes", "polygones"]
    readonly property var formes: ["Point", "Ligne", "Surface"]
    readonly property var projections: ({suivi:"desordres", visites:"observations", interventions:"prestations"})
    readonly property var references: ({
        categorie_desordre_id:"categories_desordre", type_desordre_id:"types_desordre",
        cote_id:"cotes", position_id:"positions", rive_id:"rives", urgence_id:"urgences",
        suite_apporter_id:"suites_apporter", type_prestation_id:"types_prestations",
        statut_id:"statuts_prestations", prestataire_id:"prestataires", technicien_id:"techniciens"
    })
    readonly property var champs: ({
        desordres: ["categorie_desordre_id","type_desordre_id","designation","cote_id","position_id","date_debut","date_fin","commentaire"],
        observations: ["date_observation","designation","urgence_id","suite_apporter_id","commentaire"],
        prestations: ["categorie_prestation_id","type_prestation_id","designation","statut_id","date_debut","date_fin",
            "prestataire_id","technicien_id","quantite","unite","description","cote_id","position_id","rive_id"]
    })
    function couche(role) { return couches[contrat.roles[role]] }
    function roleDe(l) { return Object.keys(contrat.roles).find(k => couche(k) === l) || "" }
    function familleDe(l) {
        const role = roleDe(l)
        return projections[role.split("_")[0]] || Object.keys(contrat.tables).find(k => contrat.tables[k][role])
    }
    function etiquette(fam) { return contrat.familles[fam] || "" }
    function valeur(f, k) { const v=f.attribute(k); return QfFeatureUtils.attributeIsNull(v) ? null : v }
    function filtreId(uid, champ="id") { return identifiant(uid) ? '"'+champ+'" = \''+uid+"'" : "FALSE" }
    function uid() { return expressions.evaluate("lower(uuid('WithoutBraces'))") }
    function dateJour() { return Qt.formatDate(new Date(), "yyyy-MM-dd") }
    function horodatage() {
        // L'horloge JS fournit des millisecondes. Ne jamais convertir ici un instant historique.
        return new Date().toISOString().replace("Z","000Z")
    }
    function retrouver(fam, id) {
        for (const role of Object.keys(contrat.tables[fam] || {})) {
            const l=couche(role)
            const rows=lire(l,filtreId(id),f=>f,2)
            if (rows.length === 1) return {couche:l, feature:rows[0], famille:fam, id:id}
        }
        return null
    }
    function situer(obj) {
        const prefixe=Object.keys(projections).find(k=>projections[k]===obj.famille)
        if (!prefixe) {
            ouvrir(obj)
            fiche.extentController.zoomToSelected()
            return
        }
        const formes=[]
        for (const d of dimensions) {
            const l=couche(prefixe+"_"+d)
            if (lire(l,filtreId(obj.id),f=>true,1).length) formes.push({couche:l,id:obj.id,dimension:d})
        }
        if (!formes.length) {
            if (obj.famille==="observations") situer(ficheParent(obj))
            else message("Aucune forme disponible dans la mission.")
        } else if (formes.length===1) centrer(formes[0])
        else {dimensionsCarte.choix=formes;dimensionsCarte.open()}
    }
    function centrer(forme) {
        ouvrir(forme)
        fiche.extentController.zoomToSelected()
    }
    // Les vues cartographiques servent à identifier la fiche, le formulaire
    // natif s’ouvre toujours sur la couche métier correspondante.
    property bool navigationEnCours:false
    function formulaireNatif(item=fiche) {
        if (item.currentTab!==undefined && typeof item.confirm==="function") return item
        for (const enfant of item.children || []) {
            const resultat=formulaireNatif(enfant)
            if (resultat) return resultat
        }
        return null
    }
    function ongletNatif() {
        const formulaire=formulaireNatif()
        return formulaire?formulaire.currentTab:0
    }
    function ongletPhotos(obj) { return obj.famille==="prestations"?2:1 }
    function ouvrir(obj, onglet=null) {
        if (!obj) return
        const parcours=contexteConsultation
        if (parcours && parcours.enfant && obj.famille) {
            if (onglet===null && parcours.enfant.id===obj.id) onglet=parcours.enfant.onglet
            parcours.enfant={famille:obj.famille,id:obj.id,onglet:onglet===null?0:onglet}
            parcours.dernier=obj.id
        }
        navigationEnCours=true
        menu.close()
        // Fermer l’ancien formulaire avant de changer de fournisseur. Le
        // modèle natif et ses widgets se reconstruisent à l’événement suivant.
        fiche.state="Hidden"
        fiche.selection.clear()
        fiche.selection.model.setFeatures(obj.couche,filtreId(obj.id))
        fiche.selection.focusedItem=0
        Qt.callLater(()=>{
            fiche.state="FeatureForm"
            if (onglet===null) {
                navigationEnCours=false
                controleFiche.restart()
            } else {
                synchroniserOnglet.cible=obj
                synchroniserOnglet.onglet=onglet
                synchroniserOnglet.essais=0
                synchroniserOnglet.restart()
            }
        })
    }
    Timer {
        id:synchroniserOnglet
        interval:80
        property var cible:null
        property int onglet:0
        property int essais:0
        onTriggered:{
            const formulaire=missionTerrain.formulaireNatif()
            if (formulaire && formulaire.model.featureModel.currentLayer===cible.couche &&
                    formulaire.model.featureModel.feature.attribute("id")===cible.id) {
                formulaire.currentTab=onglet
                missionTerrain.navigationEnCours=false
                controleFiche.restart()
            } else if (++essais<12 && missionTerrain.fiche.state==="FeatureForm") restart()
            else {missionTerrain.navigationEnCours=false;controleFiche.restart()}
        }
    }
    function controleConsultation() {
        if (navigationEnCours || !fiche || demande || ajout || prise || edition.visible ||
                recherche.visible || panneau.visible || historique.visible) return
        if (fiche.state==="FeatureForm" && fiche.selection.focusedItem>=0) {
            const l=fiche.selection.focusedLayer
            const famille=projections[roleDe(l).split("_")[0]]
            if (famille) {
                const f=fiche.selection.focusedFeature
                const cible=retrouver(famille,f.attribute("id"))
                if (cible) ouvrir(cible)
                else message("Fiche métier indisponible. Rouvrez la mission si le problème persiste.")
            }
            return
        }
        if (contexteConsultation && contexteConsultation.enfant &&
                ["Hidden","FeatureList"].includes(fiche.state))
            revenirHistorique()
    }
    Timer {id:controleFiche;interval:0;onTriggered:missionTerrain.controleConsultation()}
    Connections {
        target:missionTerrain.fiche
        function onStateChanged() {controleFiche.restart()}
    }
    Connections {
        target:missionTerrain.fiche ? missionTerrain.fiche.selection : null
        function onFocusedItemChanged() {controleFiche.restart()}
    }
    readonly property var objet: {
        if (!fiche || fiche.state!=="FeatureForm" || fiche.selection.focusedItem<0 || !fiche.selection.focusedLayer) return null
        const l=fiche.selection.focusedLayer
        const famille=familleDe(l)
        if (!famille) return null
        const id=fiche.selection.focusedFeature.attribute("id")
        return identifiant(id) ? retrouver(famille,id) : null
    }
    function nom(obj) {
        return obj ? QfFeatureUtils.displayName(obj.couche,obj.feature) || etiquette(obj.famille) : ""
    }
    function ficheParent(obj) {
        return retrouver(obj.feature.attribute("famille"),obj.feature.attribute("parent_id"))
    }
    function support(obj) { return obj && obj.famille==="desordres" ? ficheParent(obj) : obj }
    function admissible(fam,obj) { return obj && (contrat.parents[fam] || []).includes(obj.famille) }
    function message(t) { iface.mainWindow().displayToast(t) }

    // Recherche explicite seulement. La navigation contextuelle passe directement par la clé du parent.
    function normaliser(s) { return String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase() }
    function indexMission(familles, parent) {
        const rows=[]
        const types=familles.filter(f=>!["observations","prestations","systemes"].includes(f))
        if (types.length) {
            let filtre='"famille" IN (\''+types.join("','")+"')"
            if (parent) filtre+=" AND "+filtreId(parent.id,"parent_id")+' AND "parent_famille" = \''+parent.famille+"'"
            rows.push(...lire(couche("catalogue"),filtre,f=>({
                famille:f.attribute("famille"), id:f.attribute("id"), titre:f.attribute("libelle"),
                date:valeur(f,"date_metier"), parent:valeur(f,"parent_famille"), parentId:valeur(f,"parent_id")
            })))
        }
        for (const famille of ["observations","prestations","systemes"]) {
            if (!familles.includes(famille) || (parent && famille==="systemes")) continue
            const l=couche(Object.keys(contrat.tables[famille])[0])
            const filtre=parent ? filtreId(parent.id,"parent_id")+' AND "famille" = \''+parent.famille+"'" : "TRUE"
            rows.push(...lire(l,filtre,f=>({
                famille:famille,id:f.attribute("id"),titre:valeur(f,"designation") || etiquette(famille),
                date:valeur(f,famille==="observations"?"date_observation":"date_debut"),
                datePhoto:famille==="prestations"?valeur(f,"date_fin"):null,
                parent:famille==="systemes"?null:valeur(f,"famille"),parentId:famille==="systemes"?null:valeur(f,"parent_id")
            })))
        }
        return rows
    }
    function objetsLies(familles,parent) {
        const liste=indexMission(familles,parent)
        if (parent && familles.includes("prestations") && (parent.famille==="desordres" || contrat.composants.includes(parent.famille))) {
            const connus=new Set(liste.filter(o=>o.famille==="prestations").map(o=>o.id))
            const filtre=filtreId(parent.id,"objet_id")+' AND "famille" = '+ "'"+parent.famille+"'"
            for (const id of lire(couche("collecte_liens_prestation"),filtre,f=>f.attribute("prestation_id"))) {
                if (connus.has(id)) continue
                const obj=retrouver("prestations",id)
                if (obj) {
                    connus.add(id)
                    liste.push({famille:"prestations",id:id,titre:nom(obj),date:valeur(obj.feature,"date_debut"),
                        datePhoto:valeur(obj.feature,"date_fin"),parent:valeur(obj.feature,"famille"),parentId:valeur(obj.feature,"parent_id")})
                }
            }
        }
        return liste
    }
    function repertoire(familles, action, parent=null) {
        recherche.action=action
        recherche.texte=""
        terme.clear()
        recherche.elements=[]
        recherche.open()
        Qt.callLater(()=>{
            if (!recherche.visible) return
            const liste=objetsLies(familles,parent)
            const annuaire={}
            for (const ligne of liste) {
                ligne.cle=ligne.famille+"/"+ligne.id
                ligne.support=ligne.parent+"/"+ligne.parentId
                annuaire[ligne.cle]=ligne
                ligne.index=normaliser(ligne.titre+" "+etiquette(ligne.famille)+" "+(ligne.date || ""))
            }
            recherche.annuaire=annuaire
            recherche.elements=liste.sort((a,b)=>(b.date || "").localeCompare(a.date || "") || a.titre.localeCompare(b.titre))
        })
    }
    function filiation(ligne) {
        let suite=[],cle=ligne.support
        while (suite.length<5 && cle && cle!=="null/null") {
            let item=recherche.annuaire[cle]
            if (!item) {
                const [fam,id]=cle.split("/")
                item=lire(couche("catalogue"),filtreId(id)+' AND "famille" = \''+fam+"'",f=>({
                    titre:f.attribute("titre"),support:valeur(f,"parent_famille")+"/"+valeur(f,"parent_id")
                }))[0]
                if (!item && fam==="systemes") item={titre:nom(retrouver(fam,id))}
            }
            if (!item) break
            suite.unshift(item.titre)
            cle=item.support
        }
        return suite.join(" › ")
    }
    function releveDuPrincipal(ligne, principal) {
        let cle=ligne.support
        const vus=new Set()
        while (cle && cle!=="null/null" && !vus.has(cle)) {
            if (cle===principal) return true
            vus.add(cle)
            const connus=recherche.annuaire[cle]
            if (connus) {cle=connus.support;continue}
            const [fam,id]=cle.split("/")
            if (!contrat.tables[fam] || !identifiant(id)) break
            cle=lire(couche("catalogue"),filtreId(id)+' AND "famille" = \''+fam+"'",f=>
                valeur(f,"parent_famille")+"/"+valeur(f,"parent_id"))[0]
        }
        return false
    }

    // Les seuls états conservés sont les consultations ouvertes pendant la
    // session : identité de la fiche, onglet et position de la liste.
    property var consultations:[]
    readonly property var contexteConsultation:consultations.length?consultations[consultations.length-1]:null
    function historiqueDisponible(obj) {
        return obj && (obj.famille==="prestations" || admissible("observations",obj) || admissible("prestations",obj))
    }
    function dateLisible(date) {
        return date ? String(date).split("-").reverse().join("/") : ""
    }
    function libelleReference(champ,id) {
        if (!id) return ""
        const resultat=choix(champ).find(o=>o.id===id)
        return resultat?resultat.libelle:""
    }
    function photosObservation(id) {
        return lire(couche("collecte_photos"),filtreId(id,"observation_id"),f=>({
            chemin:valeur(f,"storage_key"),date:valeur(f,"date_photo"),id:f.attribute("id")
        })).sort((a,b)=>(b.date || "").localeCompare(a.date || "") || a.id.localeCompare(b.id))
    }
    function categoriesPhotos(obj) {
        if (!obj || ["observations","prestations"].includes(obj.famille)) return []
        if (obj.famille==="desordres") return [{cle:"observations",libelle:"Photographies des observations"}]
        const categories=[]
        if (admissible("observations",obj)) categories.push({cle:"observations",libelle:"Observations directes"})
        if (admissible("desordres",obj)) categories.push({cle:"desordres",libelle:"Désordres"})
        if (admissible("prestations",obj)) categories.push({cle:"prestations",libelle:"Prestations"})
        return categories
    }
    // Employer des filtres bornés par les UUID de la mission. Les lots limitent
    // la taille des expressions et les miniatures restent propres aux délégués visibles.
    function lireParIds(layer, champ, ids, convert, suffixe="") {
        const uniques=[...new Set(ids.filter(identifiant))]
        const resultat=[]
        for (let debut=0;debut<uniques.length;debut+=200) {
            const lot=uniques.slice(debut,debut+200)
            const filtre='"'+champ+'" IN (\''+lot.join("','")+"')"+suffixe
            resultat.push(...lire(layer,filtre,convert))
        }
        return resultat
    }
    function galeriePhotos(racine, categorie) {
        const proprietaires=categorie==="desordres"?
            lireParIds(couche("p_observations_100"),"parent_id",indexMission(["desordres"],racine).map(o=>o.id),f=>({
                id:f.attribute("id"),titre:valeur(f,"designation"),date:valeur(f,"date_observation"),parent:valeur(f,"famille"),parentId:valeur(f,"parent_id")
            }), ' AND "famille" = \'desordres\''):
            objetsLies([categorie],racine)
        const famille=categorie==="prestations"?"prestations":"observations"
        const champ=famille==="prestations"?"prestation_id":"observation_id"
        const parId=new Map(proprietaires.map(o=>[o.id,o]))
        return lireParIds(couche("collecte_photos"),champ,[...parId.keys()],f=>{
            const parent=parId.get(f.attribute(champ))
            return {famille:"photos",id:f.attribute("id"),proprietaire:parent.id,typeProprietaire:famille,
                desordre:parent.parent==="desordres"?parent.parentId:null,
                chemin:valeur(f,"storage_key"),date:valeur(f,"date_photo"),
                ordre:valeur(f,"date_photo") || (famille==="prestations"?parent.datePhoto:parent.date) || "",
                titre:valeur(f,"designation"),commentaire:valeur(f,"commentaire"),
                titreProprietaire:parent.titre,dateProprietaire:parent.date}
        }).sort((a,b)=>b.ordre.localeCompare(a.ordre) || a.id.localeCompare(b.id))
    }
    function miniature(chemin) {
        if (!chemin || !/^(photos|medias)\//.test(chemin) ||
                chemin.split("/").some(part=>part===".." || part==="") || chemin.includes("\\"))
            return ""
        return Qt.resolvedUrl(chemin.split("/").map(encodeURIComponent).join("/"))
    }
    function lignesHistorique(racine,onglet) {
        if (onglet===2) {
            const categories=categoriesPhotos(racine)
            const choix=categories[contexteConsultation.categorie]
            return choix?galeriePhotos(racine,choix.cle):[]
        }
        if (racine.famille==="prestations") {
            return lire(couche("collecte_liens_prestation"),filtreId(racine.id,"prestation_id"),f=>{
                const famille=f.attribute("famille"),id=f.attribute("objet_id")
                const obj=retrouver(famille,id)
                return {famille:famille,id:id,titre:obj?nom(obj):etiquette(famille),
                        role:Number(f.attribute("contribue_emprise"))?"Pour l’emprise":"Informatif",
                        disponible:!!obj}
            }).sort((a,b)=>a.titre.localeCompare(b.titre))
        }
        if (onglet===1)
            return objetsLies(Object.keys(contrat.tables).filter(k=>k!=="observations"),racine)
                .sort((a,b)=>etiquette(a.famille).localeCompare(etiquette(b.famille)) ||
                             (b.date || "").localeCompare(a.date || "") || a.titre.localeCompare(b.titre))
        const l=couche("p_observations_100")
        const filtre=filtreId(racine.id,"parent_id")+' AND "famille" = \''+racine.famille+"'"
        return lire(l,filtre,f=>({
            famille:"observations",id:f.attribute("id"),titre:valeur(f,"designation"),
            date:valeur(f,"date_observation"),commentaire:valeur(f,"commentaire"),
            urgence:racine.famille==="desordres"?libelleReference("urgence_id",valeur(f,"urgence_id")):"",
            suite:libelleReference("suite_apporter_id",valeur(f,"suite_apporter_id"))
        })).sort((a,b)=>(b.date || "").localeCompare(a.date || "") || a.id.localeCompare(b.id))
    }
    function ouvrirHistorique(obj,onglet=0) {
        if (!historiqueDisponible(obj)) return
        menu.close()
        consultations=consultations.concat([{racine:{famille:obj.famille,id:obj.id},onglet:onglet,categorie:0,
            ongletNatif:ongletNatif(),position:0,dernier:"",enfant:null}])
        afficherHistorique()
    }
    function afficherHistorique() {
        const contexte=contexteConsultation
        if (!contexte) return
        const racine=retrouver(contexte.racine.famille,contexte.racine.id)
        if (!racine) {quitterHistorique();return}
        historique.racine=racine
        historique.suspendu=false
        categoriesGalerie.currentIndex=contexte.categorie
        ongletsHistorique.currentIndex=contexte.onglet
        historique.elements=lignesHistorique(racine,contexte.onglet)
        historique.actualisationPhotos++
        historique.dernier=contexte.dernier
        historique.open()
        Qt.callLater(()=>{
            if (historique.visible) {
                listeHistorique.forceLayout()
                listeHistorique.contentY=Math.max(0,Math.min(contexte.position,
                    listeHistorique.contentHeight-listeHistorique.height))
            }
        })
    }
    function suspendreHistorique(obj,onglet=0,ouvrirFiche=true) {
        const contexte=contexteConsultation
        if (!contexte) return
        contexte.position=listeHistorique.contentY
        contexte.enfant=obj?{famille:obj.famille,id:obj.id,onglet:onglet}:{id:null,onglet:0}
        if (obj) contexte.dernier=obj.id
        historique.suspendu=true
        historique.close()
        if (obj && ouvrirFiche) ouvrir(obj,onglet)
    }
    function revenirHistorique() {
        const contexte=contexteConsultation
        if (!contexte) return
        contexte.enfant=null
        afficherHistorique()
    }
    function quitterHistorique() {
        const contexte=contexteConsultation
        if (!contexte) return
        consultations=consultations.slice(0,-1)
        const obj=retrouver(contexte.racine.famille,contexte.racine.id)
        if (obj) ouvrir(obj,contexte.ongletNatif)
        else if (contexteConsultation) revenirHistorique()
    }
    function retenirOngletEnfant() {
        const contexte=contexteConsultation
        if (contexte && contexte.enfant && objet && contexte.enfant.id===objet.id)
            contexte.enfant.onglet=ongletNatif()
    }
    function annulerEdition() {
        edition.close()
        if (contexteConsultation && contexteConsultation.enfant)
            Qt.callLater(()=>revenirHistorique())
    }

    property string famille: ""
    property var donnees: ({})
    property var visite: ({})
    property bool premiere: false
    property string revision: ""
    property string verrou: ""
    property string erreur: ""
    property string origine: ""
    property var initiaux: []
    property var selection: ({})
    property var dessins: ({})
    property var changements: ({})
    property bool modifie: false
    property string rattachement: ""
    property bool occupe: false
    readonly property bool prestation: famille==="prestations"
    readonly property bool desordre: famille==="desordres"
    readonly property bool localisation: famille!=="observations" || donnees.famille!=="desordres"
    readonly property var sources: Object.keys(selection).filter(k=>selection[k]===1)
    function champ(n,v,initiale=false) {
        const copie=Object.assign({},initiale?visite:donnees)
        copie[n]=v
        if (n==="categorie_desordre_id") copie.type_desordre_id="RefTypeDesordre:99"
        if (n==="categorie_prestation_id") copie.type_prestation_id=null
        if (initiale) visite=copie
        else donnees=copie
        modifie=true
    }
    property var listes: ({})
    function choix(n) {
        if (n==="categorie_prestation_id") return contrat.categories
        const type=n==="type_desordre_id" || n==="type_prestation_id"
        if (!listes[n]) listes[n]=lire(couche(references[n]),"TRUE",f=>({
            id:f.attribute("id"),libelle:f.attribute("libelle"),categorie:type?valeur(f,"categorie_id"):null
        }))
        const options=listes[n].filter(o=>!type || o.id==="RefTypeDesordre:99" ||
            o.categorie===donnees[n.replace("type_","categorie_")] || o.id===donnees[n])
        options.sort((a,b)=>a.libelle.localeCompare(b.libelle))
        if (["categorie_desordre_id","suite_apporter_id"].includes(n))
            return [{id:"@gemapi:absent",libelle:"Indéfini"}].concat(options.filter(o=>o.libelle!=="Indéfini"))
        return options
    }
    function nouvelleVisite() {
        return {id:uid(),date_observation:dateJour(),urgence_id:"RefUrgence:99",suite_apporter_id:"@gemapi:absent"}
    }
    function modifier(fam,parent,obj=null,lien=null) {
        if (!admissible(fam,parent)) {message("Choisissez le patrimoine de rattachement.");return}
        retenirOngletEnfant()
        menu.close()
        famille=fam
        erreur=""
        revision=obj?obj.feature.attribute("instant"):""
        verrou=obj && prestation ? valeur(obj.feature,"verrou") || "" : ""
        let v=fam==="observations"?nouvelleVisite():Object.assign({id:uid(),date_debut:dateJour()},
            desordre?{categorie_desordre_id:"@gemapi:absent",type_desordre_id:"RefTypeDesordre:99",
                      cote_id:"RefCote:99",position_id:"RefPosition:99"}:Object.assign({date_fin:dateJour()},contrat.defauts))
        if (obj) {
            v.id=obj.id
            for (const n of champs[fam]) v[n]=valeur(obj.feature,n)
        }
        v.famille=parent.famille
        v.parent_id=parent.id
        donnees=v
        rattachement=etiquette(parent.famille)+" · "+nom(parent)
        premiere=false
        visite=nouvelleVisite()
        const formesPropres={}
        if (obj) for (const d of dimensions) {
            const f=lire(dessin(d),filtreId(v.id,cleDessin()),f=>f,1)[0]
            if (f) formesPropres[d]=true
        }
        dessins=formesPropres
        changements={}
        origine=prestation && obj ? ({"Prestation":"dessin","Objets associés":"sources","Patrimoine de rattachement":"patrimoine"})[obj.feature.attribute("origine")]
                : Object.keys(dessins).length?"dessin":"patrimoine"
        let roles={},liens=[]
        if (obj && prestation) lire(couche("collecte_liens_prestation"),filtreId(v.id,"prestation_id"),f=>{
            const role=Number(f.attribute("contribue_emprise"))
            roles[f.attribute("famille")+"/"+f.attribute("objet_id")]=role
            liens.push(f.attribute("id")+"/"+role)
        })
        if (lien && roles["desordres/"+lien.id]===undefined) roles["desordres/"+lien.id]=0
        selection=roles
        initiaux=liens
        modifie=!!lien
        fiche.state="Hidden"
        defilement.contentItem.contentY=0
        edition.open()
    }
    function commencer(fam,obj) {
        if (!obj) repertoire(contrat.parents[fam],p=>modifier(fam,p))
        else if (fam==="prestations" && obj.famille==="desordres") modifier(fam,support(obj),null,obj)
        else modifier(fam,obj)
    }
    function cleDessin() { return famille.slice(0,-1)+"_id" }
    function dessin(d) { return couche((prestation?"dessin":famille.slice(0,-1)+"_geom")+"_"+d) }
    function changerMode(mode) {
        origine=mode
        modifie=true
        if (mode==="patrimoine") {
            let roles={}
            for (const k of Object.keys(selection)) roles[k]=0
            selection=roles
        }
    }
    function retirer(d) {
        changements=Object.assign({},changements,{[d]:null})
        dessins=Object.assign({},dessins,{[d]:false})
        modifie=true
    }
    function verifier() {
        const v=donnees
        function jour(t) {
            if (!/^\d{4}-\d\d-\d\d$/.test(t) || t < "0001-01-01") return false
            const d=new Date(t+"T00:00:00Z")
            return !isNaN(d.getTime()) && d.toISOString().slice(0,10)===t
        }
        for (const n of champs[famille]) {
            if (n.startsWith("date_") && (v[n] || n!=="date_fin" || prestation) && !jour(v[n]))
                return contrat.libelles[n]+" · Utilisez le format AAAA-MM-JJ."
        }
        if (v.date_fin && v.date_fin<v.date_debut) return "La fin précède le début."
        if (premiere && (!jour(visite.date_observation) || visite.date_observation<v.date_debut))
            return "Vérifiez la date de première observation et le début du désordre."
        if (famille==="observations" && v.famille==="desordres") {
            const cible=retrouver(v.famille,v.parent_id)
            if (!cible || v.date_observation<cible.feature.attribute("date_debut")) return "Cette observation précède le début du désordre."
        }
        if (desordre && revision && lire(couche("p_observations_100"),filtreId(v.id,"parent_id")+
            " AND \"famille\"='desordres' AND \"date_observation\"<'"+v.date_debut+"'",f=>true,1).length)
            return "Le début du désordre est postérieur à une observation."
        if (prestation) {
            for (const n of ["type_prestation_id","statut_id","technicien_id","prestataire_id"])
                if (!v[n]) return "Choisissez une valeur pour « "+contrat.libelles[n]+" »."
            if (v.quantite && !isFinite(Number(String(v.quantite).replace(",",".")))) return "La quantité doit être un nombre."
            if (origine==="sources" && !sources.length && !verrou) return "Choisissez au moins un objet pour l’emprise ou changez de localisation."
        }
        if (origine==="dessin" && !Object.values(dessins).some(Boolean)) return "Dessinez une forme ou choisissez une autre localisation."
        return ""
    }
    function enregistrer(suppression=false, photo=false) {
        if (occupe) return
        erreur=suppression?"":verifier()
        if (erreur) return
        if (suppression && prestation && initiaux.length) {
            erreur="Enregistrez d’abord le retrait des objets liés."
            return
        }
        const l=couche("collecte_validation")
        if (!l || l.readOnly || !donnees.id || l.isEditable===true) {erreur="Fermez et rouvrez la mission avant de réessayer.";return}
        const op={fiche:donnees,revision:revision || null,suppression:suppression,initial:initiaux,
            selection:{mode:origine,liens:Object.keys(selection),sources:sources},
            formes:origine==="dessin"?changements:{}}
        if (!prestation && origine!=="dessin") for (const d of dimensions) op.formes[d]=null
        if (premiere) op.visite=Object.assign({},visite,{famille:"desordres",parent_id:donnees.id})
        const demande=QfFeatureUtils.createFeature(l)
        const valeurs={mission:contrat.mission,auteur_id:contrat.auteur,instant:horodatage(),famille:famille,operation:JSON.stringify(op)}
        for (const k in valeurs) demande.setAttribute(k,valeurs[k])
        occupe=true
        try {
            if (!QfLayerUtils.addFeature(l,demande)) {
                if (typeof l.rollBack==="function") l.rollBack()
                erreur="Enregistrement refusé. Vérifiez les dates, les formes et les objets liés. Rouvrez la mission si le refus persiste."
                return
            }
            rafraichir.restart()
            const cible=op.visite || donnees
            const obj=retrouver(op.visite?"observations":famille,cible.id)
            if (!!obj===suppression) {erreur="Écriture non confirmée. Rouvrez la mission.";return}
            edition.close()
            if (obj) Qt.callLater(()=>photo ? photographier(obj) : ouvrir(obj))
            else if (contexteConsultation && contexteConsultation.enfant)
                Qt.callLater(()=>revenirHistorique())
            message(suppression?"Suppression enregistrée.":"Fiche enregistrée.")
        } finally {occupe=false}
    }
    function actualiser() {
        // GDAL identifie la clé OGC_FID d’une vue seulement lorsqu’elle
        // contient une ligne. Recharger aussi les champs du fournisseur après
        // les écritures, notamment lors du passage de zéro à une géométrie.
        for (const prefixe of Object.keys(projections)) for (const d of dimensions) {
            const l=couche(prefixe+"_"+d)
            if (l) {
                l.reload()
                l.triggerRepaint()
            }
        }
        iface.mapCanvas().refresh(true)
    }

    // Le propriétaire est déjà enregistré. Le widget externe de QField reste
    // responsable du fichier, de son nom et de la caméra choisie par l'opérateur.
    property var prise:null
    function photographier(obj) {
        const l=couche("collecte_photos")
        if (!l || l.readOnly || prise || panneau.visible || !tableau.allowActiveLayerChange ||
                !["observations","prestations"].includes(obj.famille)) {
            message("Terminez la saisie en cours puis choisissez Prendre une photo depuis la fiche.")
            return
        }
        retenirOngletEnfant()
        menu.close()
        fiche.state="Hidden"
        prise={objet:obj,ancienne:tableau.activeLayer,mode:mode.state}
        iface.mainWindow().changeMode("digitize")
        tableau.activeLayer=l
        const modele=panneau.featureModel
        if (modele.currentLayer!==l) {
            retourPhoto()
            message("La caméra est indisponible. La fiche reste enregistrée.")
            return
        }
        modele.feature=QfFeatureUtils.createFeature(l)
        modele.resetAttributes(true)
        const f=modele.feature
        f.setAttribute(obj.famille==="observations"?"observation_id":"prestation_id",obj.id)
        modele.feature=f
        panneau.state="Add"
        panneau.open()
    }
    function photoNative(item) {
        if (typeof item.capturePhoto==="function") return item
        for (const enfant of item.children || []) {
            const editeur=photoNative(enfant)
            if (editeur) return editeur
        }
        return null
    }
    Timer {
        id:camera
        interval:120
        property int essais:0
        onTriggered:{
            if (!missionTerrain.prise || !missionTerrain.panneau.opened) return
            const editeur=missionTerrain.photoNative(missionTerrain.panneau.featureForm)
            if (editeur) editeur.capturePhoto()
            else if (++essais<12) restart()
            else missionTerrain.message("Utilisez l’appareil photo du formulaire. La fiche est enregistrée.")
        }
    }
    function retourPhoto() {
        camera.stop()
        const contexte=prise
        prise=null
        tableau.activeLayer=contexte.ancienne
        iface.mainWindow().changeMode(contexte.mode==="digitize"?"digitize":"browse")
        ouvrir(contexte.objet)
    }
    Connections {
        target:missionTerrain.panneau.featureForm
        function onCreated() {
            missionTerrain.patrimoineCree()
        }
        function onConfirmed() {
            if (missionTerrain.prise) missionTerrain.prise.sauvee=true
        }
    }
    Dialog {
        id:encore
        parent:iface.mainWindow().contentItem
        anchors.centerIn:parent
        width:Math.min(390,parent.width-22)
        title:"Photographie enregistrée"
        modal:true
        closePolicy:Popup.NoAutoClose
        contentItem:ColumnLayout {
            Action {
                text:"Prendre une autre photo"
                enabled:encore.opened && !!missionTerrain.prise && !missionTerrain.panneau.visible && missionTerrain.tableau.allowActiveLayerChange
                onClicked:{
                    if (!enabled) return
                    encore.close()
                    const obj=missionTerrain.prise.objet
                    const precedent=missionTerrain.prise
                    missionTerrain.prise=null
                    missionTerrain.photographier(obj)
                    if (missionTerrain.prise) {
                        missionTerrain.prise.ancienne=precedent.ancienne
                        missionTerrain.prise.mode=precedent.mode
                    } else {
                        missionTerrain.prise=precedent
                        missionTerrain.retourPhoto()
                    }
                }
            }
            Button {Layout.fillWidth:true;text:"Revenir à la fiche";enabled:encore.opened && !!missionTerrain.prise;onClicked:{encore.close();missionTerrain.retourPhoto()}}
        }
    }
    Dialog {
        id:dimensionsCarte
        parent:iface.mainWindow().contentItem
        anchors.centerIn:parent
        width:Math.min(390,parent.width-22)
        property var choix:[]
        title:"Voir sur la carte"
        modal:true
        contentItem:ColumnLayout {
            Repeater {
                model:dimensionsCarte.choix
                Action {
                    text:missionTerrain.formes[missionTerrain.dimensions.indexOf(modelData.dimension)]
                    onClicked:{dimensionsCarte.close();missionTerrain.centrer(modelData)}
                }
            }
        }
        standardButtons:Dialog.Cancel
    }

    // Adaptateur QField. Le modèle temporaire reçoit une copie avant la remise à zéro du viseur.
    readonly property var barre: panneau ? panneau.digitizingToolbar : null
    property var demande: null
    property var ajout: null
    QfFeatureModel { id: tampon; project:qgisProject }
    function debut(d, correction) {
        const l=dessin(d)
        if (!barre || barre.geometryRequested || barre.isDigitizing || !tableau.allowActiveLayerChange ||
            !l || l.readOnly || demande || verrou || panneau.opened) {
            erreur="Terminez l’opération de carte en cours avant de localiser la fiche."
            return
        }
        demande={couche:l,dimension:d,id:donnees.id,ancienne:tableau.activeLayer,
                 mode:mode.state,correction:correction}
        edition.close()
        fiche.state="Hidden"
        iface.mainWindow().changeMode("digitize")
        tableau.activeLayer=l
        if (correction) {
            fiche.selection.clear()
            fiche.selection.model.setFeatures(l,filtreId(donnees.id,cleDessin()))
            fiche.selection.focusedItem=0
            fiche.editGeometry()
            Qt.callLater(()=>{if (demande && tableau.allowActiveLayerChange) terminer()})
        } else {
            barre.geometryRequestedItem=missionTerrain
            barre.geometryRequestedLayer=l
            barre.geometryRequested=true
        }
    }
    function requestedGeometryReceived(g) {
        if (ajout && ajout.trace) {
            const modele=panneau.featureModel
            if (modele.currentLayer!==ajout.couche) return
            modele.feature=QfFeatureUtils.createFeature(ajout.couche)
            modele.geometry=g
            modele.applyGeometry()
            expressions.layer=ajout.couche
            expressions.feature=modele.feature
            const d=(contrat.tables[familleDe(ajout.couche)][roleDe(ajout.couche)]-1)%3
            const test=expressions.evaluate("is_valid($geometry) AND NOT is_empty($geometry)"+
                (d===1?" AND length($geometry)>0":d===2?" AND area($geometry)>0":""))
            if (Number(test)!==1) {
                message("Forme invalide. Reprenez le tracé du patrimoine.")
                return
            }
            modele.resetAttributes(true)
            ajout.traceValide=true
            return
        }
        if (!demande || demande.correction || demande.couche!==barre.geometryRequestedLayer ||
                demande.id!==donnees.id || demande.couche!==tableau.activeLayer) return
        const d=demande.dimension
        tampon.currentLayer=demande.couche
        tampon.feature=QfFeatureUtils.createFeature(demande.couche)
        tampon.geometry=g
        tampon.applyGeometry(false,true)
        expressions.layer=demande.couche
        expressions.feature=tampon.feature
        const test=expressions.evaluate("is_valid($geometry) AND NOT is_empty($geometry)"+
            (d==="lignes"?" AND length($geometry)>0":d==="polygones"?" AND area($geometry)>0":""))
        if (Number(test)!==1) {
            erreur="Forme invalide. Vérifiez les sommets puis reprenez le tracé."
            return
        }
        const wkt=expressions.evaluate("geom_to_wkt($geometry,17)")
        if (!prestation) for (const autre of dimensions) if (autre!==d && dessins[autre]) retirer(autre)
        changements=Object.assign({},changements,{[d]:wkt})
        dessins=Object.assign({},dessins,{[d]:true})
        erreur=""
        changerMode("dessin")
    }
    function terminer() {
        const contexte=demande
        if (!contexte) return
        demande=null
        if (!contexte.correction) {
            barre.rubberbandModel.reset()
            barre.digitizingLogger.clearCoordinates()
            barre.geometryRequestedItem=null
            barre.geometryRequestedLayer=null
        }
        tableau.activeLayer=contexte.ancienne
        iface.mainWindow().changeMode(contexte.mode==="digitize"?"digitize":"browse")
        if (contexte.correction) {
            actualiser()
            ouvrir(retrouver(famille,contexte.id))
        } else edition.open()
    }
    Connections {
        target:missionTerrain.barre
        function onGeometryRequestedChanged() {
            if (missionTerrain.barre.geometryRequested) return
            if (missionTerrain.ajout && missionTerrain.ajout.trace)
                Qt.callLater(missionTerrain.finTracePatrimoine)
            else if (missionTerrain.demande && !missionTerrain.demande.correction)
                Qt.callLater(missionTerrain.terminer)
        }
    }
    Connections {
        target:missionTerrain.tableau
        function onAllowActiveLayerChangeChanged() {
            if (missionTerrain.demande && missionTerrain.demande.correction && missionTerrain.tableau.allowActiveLayerChange)
                Qt.callLater(missionTerrain.terminer)
        }
    }
    function rolesPatrimoine(fam) {
        return Object.keys(contrat.tables[fam] || {}).filter(role=>role.startsWith("p_") &&
            !["ah","desordres","observations"].includes(fam) && couche(role) && !couche(role).readOnly)
    }
    function famillesCreation(parent) {
        return Object.keys(contrat.tables).filter(fam=>rolesPatrimoine(fam).length && (!parent || admissible(fam,parent)))
    }
    function libelleDimension(fam,role) {
        return ["Point","Ligne","Polygone"][(contrat.tables[fam][role]-1)%3]
    }
    function choisirPatrimoine(fam,parent) {
        const roles=rolesPatrimoine(fam)
        if (!roles.length) return
        menu.close()
        if (roles.length===1) ajouterPatrimoine(roles[0],parent)
        else {
            creationPatrimoine.famille=fam
            creationPatrimoine.rattachement=parent
            creationPatrimoine.roles=roles
            creationPatrimoine.open()
        }
    }
    function ajouterPatrimoine(role,parent) {
        const l=couche(role)
        if (!l || l.readOnly || !tableau.allowActiveLayerChange || panneau.opened || demande || ajout ||
            barre.geometryRequested || barre.isDigitizing) return
        ajout={couche:l,objet:parent,ancienne:tableau.activeLayer,mode:mode.state,trace:contrat.tables[familleDe(l)][role]!==100}
        fiche.state="Hidden"
        menu.close()
        iface.mainWindow().changeMode("digitize")
        tableau.activeLayer=l
        if (!ajout.trace) {
            panneau.featureModel.feature=QfFeatureUtils.createFeature(l)
            panneau.featureModel.resetAttributes(true)
            ouvrirCreationPatrimoine()
        } else {
            barre.geometryRequestedItem=missionTerrain
            barre.geometryRequestedLayer=l
            barre.geometryRequested=true
        }
    }
    function finTracePatrimoine() {
        if (!ajout || !ajout.trace) return
        barre.rubberbandModel.reset()
        barre.geometryRequestedItem=null
        barre.geometryRequestedLayer=null
        if (ajout.traceValide) {
            ajout=Object.assign({},ajout,{trace:false})
            ouvrirCreationPatrimoine()
        } else {
            barre.digitizingLogger.clearCoordinates()
            terminerPatrimoine()
        }
    }
    function ouvrirCreationPatrimoine() {
        if (ajout.objet) {
            const f=panneau.featureModel.feature
            f.setAttribute("famille",ajout.objet.famille)
            f.setAttribute("parent_id",ajout.objet.id)
            panneau.featureModel.feature=f
        }
        panneau.state="Add"
        panneau.open()
    }
    property bool suitePatrimoine:false
    property var patrimoineEnregistre:null
    readonly property string familleAjout:panneau ? familleDe(panneau.featureModel.currentLayer) || "" : ""
    readonly property bool actionsPatrimoineDisponibles:missionOuverte && !!panneau && panneau.state==="Add" && !prise &&
        (contrat.parents.observations || []).includes(familleAjout) &&
        rolesPatrimoine(familleAjout).includes(roleDe(panneau.featureModel.currentLayer))
    function validerPatrimoine(avecObservation) {
        const formulaire=panneau.featureForm
        if (!actionsPatrimoineDisponibles || !formulaire.model.constraintsHardValid ||
                formulaire.model.featureModel.featureAdditionLocked) return
        suitePatrimoine=avecObservation
        formulaire.confirm()
        suitePatrimoine=false
    }
    function patrimoineCree() {
        if (prise || !rolesPatrimoine(familleAjout).length || (!ajout && !actionsPatrimoineDisponibles)) return
        const id=panneau.featureModel.feature.attribute("id")
        if (identifiant(id)) patrimoineEnregistre={famille:familleAjout,id:id,observation:suitePatrimoine}
    }
    function terminerPatrimoine() {
        const contexte=ajout, resultat=patrimoineEnregistre
        ajout=null
        patrimoineEnregistre=null
        if (contexte) {
            tableau.activeLayer=contexte.ancienne
            iface.mainWindow().changeMode(contexte.mode==="digitize"?"digitize":"browse")
        }
        if (!resultat) {
            if (contexte && contexte.objet) ouvrir(contexte.objet)
            return
        }
        actualiser()
        const obj=retrouver(resultat.famille,resultat.id)
        if (!obj) {message("Fiche enregistrée. Rouvrez la mission pour la consulter.");return}
        if (resultat.observation && admissible("observations",obj)) {
            consultations=consultations.concat([{racine:{famille:obj.famille,id:obj.id},onglet:0,
                ongletNatif:0,position:0,dernier:"",enfant:{id:null,onglet:0}}])
            modifier("observations",obj)
        } else ouvrir(obj)
    }
    Connections {
        target:missionTerrain.panneau
        function onOpened() {
            if (missionTerrain.prise) {camera.essais=0;camera.restart();return}
        }
        function onClosed() {
            Qt.callLater(()=>{
                if (missionTerrain.prise) {
                    if (missionTerrain.prise.sauvee) encore.open()
                    else missionTerrain.retourPhoto()
                } else if (missionTerrain.ajout || missionTerrain.patrimoineEnregistre)
                    missionTerrain.terminerPatrimoine()
            })
        }
    }
    // Le Page natif réserve la place du pied de formulaire, même sur smartphone.
    Binding {
        target:missionTerrain.panneau.featureForm
        property:"footer"
        value:validationPatrimoine
        when:missionTerrain.actionsPatrimoineDisponibles
    }
    ColumnLayout {
        id:validationPatrimoine
        visible:missionTerrain.actionsPatrimoineDisponibles
        spacing:4
        Action {
            highlighted:true
            text:"Enregistrer"
            enabled:missionTerrain.panneau.featureForm.model.constraintsHardValid
            onClicked:missionTerrain.validerPatrimoine(false)
        }
        Action {
            text:"Enregistrer et ajouter une observation"
            enabled:missionTerrain.panneau.featureForm.model.constraintsHardValid
            onClicked:missionTerrain.validerPatrimoine(true)
        }
        Item {Layout.preferredHeight:iface.mainWindow().sceneBottomMargin}
    }
    Dialog {
        id:creationPatrimoine
        parent:iface.mainWindow().contentItem
        anchors.centerIn:parent
        width:Math.min(390,parent.width-22)
        modal:true
        property string famille:""
        property var rattachement:null
        property var roles:[]
        title:missionTerrain.etiquette(famille)
        contentItem:ColumnLayout {
            Information {
                visible:!!creationPatrimoine.rattachement
                text:missionTerrain.nom(creationPatrimoine.rattachement)
            }
            Information {text:"Localisation";font.bold:true}
            Repeater {
                model:creationPatrimoine.roles
                Action {
                    text:missionTerrain.libelleDimension(creationPatrimoine.famille,modelData)
                    onClicked:{creationPatrimoine.close();missionTerrain.ajouterPatrimoine(modelData,creationPatrimoine.rattachement)}
                }
            }
        }
        standardButtons:Dialog.Cancel
    }
    Timer {id:rafraichir; interval:250; onTriggered:missionTerrain.actualiser()}
    Instantiator {
        model: Object.keys(contrat.roles).filter(k=>k.startsWith("p_") || k.startsWith("dessin_") || k.includes("_geom_"))
        delegate: Connections {
            required property string modelData
            target:missionTerrain.couche(modelData)
            function onAfterCommitChanges() {rafraichir.restart()}
        }
    }
    Label {
        parent:iface.mainWindow().contentItem
        z:100
        visible:missionTerrain.contexteCarte && (!!missionTerrain.demande || !!(missionTerrain.ajout && missionTerrain.ajout.trace))
        x:6
        anchors.bottom:parent.bottom
        anchors.bottomMargin:iface.mainWindow().sceneBottomMargin+2
        width:Math.min(280,parent.width-114)
        height:46
        padding:8
        elide:Text.ElideRight
        verticalAlignment:Text.AlignVCenter
        text:missionTerrain.demande?missionTerrain.etiquette(missionTerrain.famille)+" · "+missionTerrain.formes[missionTerrain.dimensions.indexOf(missionTerrain.demande.dimension)]:missionTerrain.ajout?missionTerrain.ajout.couche.name:""
        color:"white"
        background:Rectangle {color:"#245c48";radius:6}
    }
    component Fenetre: Dialog {
        parent:iface.mainWindow().contentItem
        anchors.centerIn:parent
        width:Math.min(570,parent.width-12)
        height:Math.min(770,parent.height-90)
        modal:true
        padding:12
        closePolicy:Popup.NoAutoClose
        Material.theme:Material.Light
        Material.accent:"#22644c"
        background:Rectangle {color:"#fafbf9";radius:10}
    }
    component Action: Button {
        Layout.fillWidth:true
        implicitHeight:Math.max(46,contentItem.implicitHeight+15)
        contentItem:Label {
            text:parent.text
            color:parent.highlighted?"white":"#174733"
            font.bold:true
            horizontalAlignment:Text.AlignHCenter
            verticalAlignment:Text.AlignVCenter
            wrapMode:Text.WordWrap
        }
        background:Rectangle {radius:6;color:parent.down?"#71a88b":parent.highlighted?"#245c48":"#e4f0e9"}
    }
    component Information: Label {
        Layout.fillWidth:true
        wrapMode:Text.WordWrap
        color:"#244c3e"
        textFormat:Text.PlainText
    }
    Row {
        objectName:"gemapiCommandesTerrain"
        parent:iface.mainWindow().contentItem
        anchors.horizontalCenter:parent.horizontalCenter
        y:(iface.mainWindow().sceneTopMargin || 0)+4
        z:90
        visible:missionTerrain.contexteCarte && !missionTerrain.navigationEnCours && !missionTerrain.demande && !missionTerrain.ajout && !creationPatrimoine.visible && !missionTerrain.prise && !missionTerrain.panneau.visible && !menu.visible &&
            !edition.visible && !recherche.visible && !historique.visible &&
            !!missionTerrain.mode && missionTerrain.mode.state !== "digitize" &&
            !!missionTerrain.barre &&
            !missionTerrain.barre.isDigitizing && !missionTerrain.barre.geometryRequested &&
            (missionTerrain.objet!==null || !missionTerrain.fiche.visible)
        spacing:6
        Button {
            text:missionTerrain.objet?"Depuis cet objet":"Ajouter · Rechercher"
            highlighted:true
            Material.accent:"#245c48"
            onClicked:{
                menu.cible=missionTerrain.objet
                menu.patrimoine=false
                menu.open()
            }
        }
        Button {
            objectName:"gemapiHistorique"
            visible:!missionTerrain.ajout && missionTerrain.historiqueDisponible(missionTerrain.objet)
            text:missionTerrain.objet && missionTerrain.objet.famille==="prestations"?"Objets associés":"Historique"
            highlighted:true
            Material.accent:"#245c48"
            onClicked:missionTerrain.ouvrirHistorique(missionTerrain.objet)
        }
        Button {
            objectName:"gemapiPhotographies"
            visible:!missionTerrain.ajout && missionTerrain.objet &&
                (["observations","prestations"].includes(missionTerrain.objet.famille) ||
                 missionTerrain.categoriesPhotos(missionTerrain.objet).length>0)
            text:parent.parent.width<400?"Photos":"Photographies"
            onClicked:{
                const obj=missionTerrain.objet
                if (["observations","prestations"].includes(obj.famille))
                    missionTerrain.ouvrir(obj,missionTerrain.ongletPhotos(obj))
                else missionTerrain.ouvrirHistorique(obj,2)
            }
        }
    }

    Fenetre {
        id:menu
        property var cible:null
        property bool patrimoine:false
        readonly property string typeObjet:cible?cible.famille:""
        title:cible?missionTerrain.etiquette(typeObjet):"Suivi du patrimoine"
        contentItem:ScrollView {
            clip:true
            contentWidth:availableWidth
            ColumnLayout {
                width:menu.availableWidth
                Information {visible:!!menu.cible;text:missionTerrain.nom(menu.cible);font.bold:true}
                Action {
                    visible:!!menu.cible && !!missionTerrain.champs[menu.typeObjet]
                    text:"Modifier la fiche et sa localisation"
                    highlighted:true
                    onClicked:missionTerrain.modifier(menu.typeObjet,missionTerrain.ficheParent(menu.cible),menu.cible)
                }
                Action {
                    visible:["prestations","observations"].includes(menu.typeObjet) && !missionTerrain.couche("collecte_photos").readOnly
                    text:"Prendre une photo"
                    onClicked:missionTerrain.photographier(menu.cible)
                }
                Action {
                    visible:!!menu.cible && !["systemes","ah"].includes(menu.typeObjet)
                    text:"Voir sur la carte"
                    onClicked:missionTerrain.situer(menu.cible)
                }
                Action {
                    visible:!menu.cible
                    text:"Rechercher une fiche"
                    onClicked:missionTerrain.repertoire(Object.keys(missionTerrain.contrat.tables),o=>missionTerrain.ouvrir(o))
                }
                Action {
                    visible:!menu.cible || !!missionTerrain.admissible("desordres",menu.cible)
                    text:"Signaler un désordre"
                    highlighted:true
                    onClicked:missionTerrain.commencer("desordres",menu.cible)
                }
                Action {
                    visible:!menu.cible || !!missionTerrain.admissible("observations",menu.cible)
                    text:"Consigner une observation"
                    onClicked:missionTerrain.commencer("observations",menu.cible)
                }
                Action {
                    visible:!menu.cible || !!missionTerrain.admissible("prestations",missionTerrain.support(menu.cible))
                    text:"Créer une prestation"
                    onClicked:missionTerrain.commencer("prestations",menu.cible)
                }
                Action {
                    visible:menu.typeObjet==="desordres"
                    text:"Associer à une prestation existante"
                    onClicked:missionTerrain.repertoire(["prestations"],o=>{
                        if (missionTerrain.valeur(o.feature,"verrou")) {
                            missionTerrain.message("Les associations de cette prestation sont verrouillées.")
                            return
                        }
                        missionTerrain.modifier("prestations",missionTerrain.ficheParent(o),o,menu.cible)
                    })
                }
                Action {
                    visible:!!menu.cible && !missionTerrain.historiqueDisponible(menu.cible) && menu.typeObjet!=="observations"
                    text:"Objets liés"
                    onClicked:missionTerrain.repertoire(Object.keys(missionTerrain.contrat.tables),o=>missionTerrain.ouvrir(o),menu.cible)
                }
                Action {
                    visible:!!menu.cible && !!missionTerrain.champs[menu.typeObjet]
                    text:"Voir le rattachement"
                    onClicked:missionTerrain.ouvrir(missionTerrain.ficheParent(menu.cible))
                }
                Action {
                    visible:options.count>0
                    text:menu.cible?"Ajouter un composant":"Ajouter un patrimoine"
                    onClicked:menu.patrimoine=!menu.patrimoine
                }
                Repeater {
                    id:options
                    model:missionTerrain.famillesCreation(menu.cible)
                    Action {
                        visible:menu.patrimoine
                        text:missionTerrain.etiquette(modelData)
                        onClicked:missionTerrain.choisirPatrimoine(modelData,menu.cible)
                    }
                }
            }
        }
        footer:Button {text:"Retour à la carte";onClicked:menu.close()}
    }

    Fenetre {
        id:historique
        objectName:"gemapiHistoriqueDialogue"
        margins:0
        // Le redimensionnement animé du Dialog Material décale son ancrage
        // lors des réouvertures depuis le formulaire natif de QField.
        enter:Transition {}
        exit:Transition {}
        property var racine:null
        property var elements:[]
        property bool suspendu:false
        property int actualisationPhotos:0
        property string dernier:""
        title:racine?missionTerrain.nom(racine):"Historique"
        closePolicy:Popup.CloseOnEscape
        onClosed:if (!suspendu) missionTerrain.quitterHistorique()
        contentItem:ColumnLayout {
            Information {
                text:historique.racine?missionTerrain.etiquette(historique.racine.famille):""
                font.bold:true
            }
            TabBar {
                id:ongletsHistorique
                Layout.fillWidth:true
                visible:historique.racine && historique.racine.famille!=="prestations"
                TabButton {text:"Observations directes"}
                TabButton {text:"Objets liés"}
                TabButton {text:"Photographies"}
                onCurrentIndexChanged:{
                    const contexte=missionTerrain.contexteConsultation
                    if (!historique.visible || !contexte || !historique.racine ||
                            contexte.onglet===currentIndex) return
                    contexte.onglet=currentIndex
                    contexte.position=0
                    historique.elements=missionTerrain.lignesHistorique(historique.racine,currentIndex)
                    listeHistorique.positionViewAtBeginning()
                }
            }
            ComboBox {
                id:categoriesGalerie
                objectName:"gemapiCategoriePhotos"
                Layout.fillWidth:true
                model:missionTerrain.categoriesPhotos(historique.racine)
                textRole:"libelle"
                visible:ongletsHistorique.currentIndex===2 && count>1
                onActivated:{
                    const contexte=missionTerrain.contexteConsultation
                    if (!contexte) return
                    contexte.categorie=currentIndex
                    contexte.position=0
                    historique.elements=missionTerrain.lignesHistorique(historique.racine,2)
                    listeHistorique.positionViewAtBeginning()
                }
            }
            Information {
                visible:!!historique.racine && historique.racine.famille==="prestations"
                text:"Objets associés à la prestation"
            }
            Information {
                visible:!!historique.racine && historique.racine.famille==="prestations" &&
                    !!missionTerrain.valeur(historique.racine.feature,"verrou")
                text:visible?missionTerrain.valeur(historique.racine.feature,"verrou"):""
            }
            Information {
                visible:historique.elements.length===0
                text:ongletsHistorique.currentIndex===2?"Aucune photographie associée.":
                    ongletsHistorique.currentIndex===0 && historique.racine &&
                    historique.racine.famille!=="prestations"?"Aucune observation directe.":"Aucun objet lié disponible."
            }
            ListView {
                id:listeHistorique
                objectName:"gemapiListeHistorique"
                clip:true
                Layout.fillWidth:true
                Layout.fillHeight:true
                spacing:8
                model:historique.elements
                ScrollBar.vertical:ScrollBar {}
                delegate:Frame {
                    id:carteHistorique
                    width:listeHistorique.width
                    readonly property var ligne:modelData
                    readonly property bool observation:ligne.famille==="observations"
                    readonly property bool photographie:ligne.famille==="photos"
                    // Une ligne peut garder le même UUID et être réutilisée par
                    // ListView après l'ajout ou le retrait d'une photographie.
                    readonly property var photos:observation && historique.actualisationPhotos>0?
                        missionTerrain.photosObservation(ligne.id):[]
                    readonly property bool disponible:ligne.disponible!==false
                    background:Rectangle {
                        radius:6
                        color:historique.dernier===carteHistorique.ligne.id?"#e4f0e9":"white"
                        border.color:"#dce5df"
                    }
                    ColumnLayout {
                        width:parent.width
                        spacing:5
                        RowLayout {
                            visible:carteHistorique.photographie
                            Layout.fillWidth:true
                            ToolButton {
                                id:photoGalerie
                                Layout.preferredWidth:144
                                Layout.preferredHeight:110
                                readonly property string chemin:carteHistorique.photographie?missionTerrain.miniature(carteHistorique.ligne.chemin):""
                                contentItem:Item {
                                    Image {
                                        id:imageGalerie
                                        anchors.fill:parent
                                        source:photoGalerie.chemin
                                        sourceSize.width:320;sourceSize.height:240
                                        fillMode:Image.PreserveAspectFit
                                        asynchronous:true;cache:false
                                    }
                                    Label {
                                        anchors.centerIn:parent
                                        visible:imageGalerie.status===Image.Error || !photoGalerie.chemin
                                        text:"Indisponible"
                                    }
                                }
                                onClicked:{
                                    apercuHistorique.chemin=chemin
                                    apercuHistorique.date=missionTerrain.dateLisible(carteHistorique.ligne.date)
                                    apercuHistorique.open()
                                }
                            }
                            ColumnLayout {
                                Layout.fillWidth:true
                                Information {font.bold:true;text:carteHistorique.ligne.titre || "Photographie"}
                                Information {text:missionTerrain.dateLisible(carteHistorique.ligne.date)}
                                Information {text:missionTerrain.etiquette(carteHistorique.ligne.typeProprietaire)+" · "+
                                    (carteHistorique.ligne.titreProprietaire || missionTerrain.dateLisible(carteHistorique.ligne.dateProprietaire))}
                                Information {visible:!!carteHistorique.ligne.commentaire;text:carteHistorique.ligne.commentaire || ""}
                            }
                        }
                        Action {
                            visible:carteHistorique.photographie && !!carteHistorique.ligne.desordre && historique.racine.famille!=="desordres"
                            text:"Ouvrir le désordre"
                            onClicked:{
                                const obj=missionTerrain.retrouver("desordres",carteHistorique.ligne.desordre)
                                if (obj) missionTerrain.suspendreHistorique(obj)
                            }
                        }
                        Action {
                            visible:carteHistorique.photographie
                            text:carteHistorique.ligne.typeProprietaire==="prestations"?"Ouvrir la prestation":"Observation"
                            onClicked:{
                                const obj=missionTerrain.retrouver(carteHistorique.ligne.typeProprietaire,carteHistorique.ligne.proprietaire)
                                if (obj) missionTerrain.suspendreHistorique(obj,missionTerrain.ongletPhotos(obj))
                            }
                        }
                        ItemDelegate {
                            visible:!carteHistorique.photographie
                            Layout.fillWidth:true
                            enabled:carteHistorique.disponible
                            contentItem:ColumnLayout {
                                Information {
                                    font.bold:true
                                    text:carteHistorique.observation?missionTerrain.dateLisible(carteHistorique.ligne.date):
                                        missionTerrain.etiquette(carteHistorique.ligne.famille)+" · "+carteHistorique.ligne.titre
                                }
                                Information {
                                    visible:carteHistorique.observation && !!carteHistorique.ligne.titre
                                    font.bold:true;text:carteHistorique.ligne.titre || ""
                                }
                                Information {
                                    visible:!!carteHistorique.ligne.commentaire
                                    text:carteHistorique.ligne.commentaire || ""
                                }
                                Information {
                                    visible:!!carteHistorique.ligne.urgence
                                    text:"Urgence · "+(carteHistorique.ligne.urgence || "")
                                }
                                Information {
                                    visible:!!carteHistorique.ligne.suite && carteHistorique.ligne.suite!=="Indéfini"
                                    text:"Suite à apporter · "+(carteHistorique.ligne.suite || "")
                                }
                                Information {
                                    visible:!!carteHistorique.ligne.role
                                    text:carteHistorique.ligne.role || ""
                                }
                                Information {
                                    visible:!carteHistorique.disponible
                                    text:"Objet conservé au bureau"
                                }
                            }
                            onClicked:{
                                const obj=missionTerrain.retrouver(carteHistorique.ligne.famille,carteHistorique.ligne.id)
                                if (obj) missionTerrain.suspendreHistorique(obj)
                            }
                        }
                        RowLayout {
                            visible:carteHistorique.observation && carteHistorique.photos.length>0
                            Repeater {
                                model:carteHistorique.photos.filter(p=>!!p.chemin).slice(0,3)
                                ToolButton {
                                    id:vignettePhoto
                                    Layout.preferredWidth:Math.min(120,(carteHistorique.availableWidth-12)/3)
                                    Layout.preferredHeight:90
                                    readonly property string chemin:missionTerrain.miniature(modelData.chemin)
                                    contentItem:Item {
                                        Image {
                                            id:apercuPhoto
                                            anchors.fill:parent
                                            source:vignettePhoto.chemin
                                            sourceSize.width:320
                                            sourceSize.height:240
                                            fillMode:Image.PreserveAspectFit
                                            asynchronous:true
                                            cache:false
                                        }
                                        Label {
                                            anchors.centerIn:parent
                                            visible:apercuPhoto.status===Image.Error || !apercuPhoto.source.toString()
                                            text:"Indisponible"
                                        }
                                    }
                                    onClicked:{
                                        apercuHistorique.chemin=chemin
                                        apercuHistorique.date=missionTerrain.dateLisible(carteHistorique.ligne.date)
                                        apercuHistorique.open()
                                    }
                                }
                            }
                            Item {Layout.fillWidth:true}
                        }
                        RowLayout {
                            visible:carteHistorique.observation
                            Action {
                                objectName:"gemapiGalerieHistorique"
                                text:"Photographies ("+carteHistorique.photos.length+")"
                                onClicked:{
                                    const obj=missionTerrain.retrouver("observations",carteHistorique.ligne.id)
                                    if (obj) missionTerrain.suspendreHistorique(obj,missionTerrain.ongletPhotos(obj))
                                }
                            }
                            Action {
                                text:"Modifier"
                                onClicked:{
                                    const obj=missionTerrain.retrouver("observations",carteHistorique.ligne.id)
                                    if (obj) {
                                        missionTerrain.suspendreHistorique(obj,0,false)
                                        missionTerrain.modifier("observations",missionTerrain.ficheParent(obj),obj)
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        footer:ColumnLayout {
            Action {
                visible:historique.racine && missionTerrain.admissible("observations",historique.racine)
                text:"Consigner une observation"
                onClicked:{
                    missionTerrain.suspendreHistorique(null)
                    missionTerrain.commencer("observations",historique.racine)
                }
            }
            Button {Layout.fillWidth:true;text:"Retour à la fiche";onClicked:historique.close()}
        }
    }

    Dialog {
        id:apercuHistorique
        parent:iface.mainWindow().contentItem
        margins:0
        enter:Transition {}
        exit:Transition {}
        anchors.centerIn:parent
        width:parent.width
        height:parent.height
        padding:0
        modal:true
        focus:true
        closePolicy:Popup.CloseOnEscape
        property string chemin:""
        property string date:""
        readonly property bool chargee:photoAgrandie.status===Image.Ready
        title:"Photographie · "+date
        contentItem:Item {
            Image {
                id:photoAgrandie
                anchors.fill:parent
                source:apercuHistorique.visible?apercuHistorique.chemin:""
                sourceSize.width:Math.max(1,width*Screen.devicePixelRatio)
                sourceSize.height:Math.max(1,height*Screen.devicePixelRatio)
                fillMode:Image.PreserveAspectFit
                asynchronous:true
                cache:false
            }
            BusyIndicator {
                anchors.centerIn:parent
                running:photoAgrandie.status===Image.Loading
                visible:running
            }
            Label {
                anchors.centerIn:parent
                visible:photoAgrandie.status===Image.Error || !apercuHistorique.chemin
                text:"Photographie indisponible"
            }
        }
        footer:Button {text:"Revenir aux photographies";onClicked:apercuHistorique.close()}
        onClosed:chemin=""
    }

    Fenetre {
        id:recherche
        property string texte:""
        function decalage(jour,n) {
            const d=new Date(jour+"T00:00:00Z")
            if (isNaN(d.getTime())) return ""
            d.setUTCDate(d.getUTCDate()+n)
            return d.toISOString().slice(0,10)
        }
        property var elements:[]
        property var annuaire:({})
        property var action:null
        readonly property bool multiple:!action
        title:multiple?"Emprise et objets liés":"Choisir une fiche"
        contentItem:ColumnLayout {
            TextField {
                id:terme
                Layout.fillWidth:true
                placeholderText:"Désignation, famille ou date"
                onTextChanged:delai.restart()
                Timer {id:delai;interval:180;onTriggered:recherche.texte=missionTerrain.normaliser(terme.text)}
            }
            ComboBox {
                id:portee
                visible:recherche.multiple
                Layout.fillWidth:true
                model:["Patrimoine principal","Déjà liés"]
            }
            Information {
                visible:recherche.multiple
                text:Object.keys(missionTerrain.selection).length+" lien(s) · "+missionTerrain.sources.length+" contribution(s)"
            }
            CheckBox {
                id:periode
                visible:recherche.multiple
                text:"Filtrer par période"
            }
            RowLayout {
                visible:recherche.multiple && periode.checked
                TextField {id:debut;Layout.fillWidth:true;placeholderText:"Du AAAA-MM-JJ"}
                TextField {id:fin;Layout.fillWidth:true;placeholderText:"Au AAAA-MM-JJ"}
            }
            RowLayout {
                visible:recherche.multiple && periode.checked
                CheckBox {id:sansDate;text:"Sans date";checked:true}
                CheckBox {id:composants;text:"Composants"}
            }
            ListView {
                id:liste
                clip:true
                Layout.fillWidth:true
                Layout.fillHeight:true
                model:recherche.elements.filter(o=>{
                    if (recherche.texte && !o.index.includes(recherche.texte)) return false
                    if (!recherche.multiple) return true
                    const cle=missionTerrain.donnees.famille+"/"+missionTerrain.donnees.parent_id
                    const direct=o.support===cle
                    const lie=missionTerrain.selection[o.cle]!==undefined
                    if (!lie && (o.famille==="desordres" ? !missionTerrain.releveDuPrincipal(o,cle)
                        : (!direct || !missionTerrain.contrat.principaux.includes(missionTerrain.donnees.famille)))) return false
                    if (!lie && periode.checked && (o.famille==="desordres" || composants.checked) &&
                        (!o.date ? !sansDate.checked : ((debut.text && o.date<debut.text) || (fin.text && o.date>fin.text)))) return false
                    return portee.currentIndex===0 || lie
                })
                delegate:ColumnLayout {
                    width:liste.width
                    spacing:0
                    readonly property var ligne:modelData
                    readonly property var roleLien:missionTerrain.selection[ligne.cle]
                    function choisir(valeur) {
                        const copie=Object.assign({},missionTerrain.selection)
                        if (valeur===undefined) delete copie[ligne.cle]
                        else copie[ligne.cle]=valeur
                        missionTerrain.selection=copie
                        missionTerrain.modifie=true
                    }
                    ItemDelegate {
                        Layout.fillWidth:true
                        contentItem:ColumnLayout {
                            Information {text:ligne.titre;font.bold:true}
                            Information {text:[missionTerrain.etiquette(ligne.famille),missionTerrain.filiation(ligne),ligne.date].filter(Boolean).join(" · ")}
                        }
                        onClicked:{
                            if (recherche.multiple) {choisir(roleLien===undefined?0:undefined);return}
                            const obj=missionTerrain.retrouver(ligne.famille,ligne.id)
                            if (obj) {recherche.close();recherche.action(obj)}
                        }
                    }
                    RowLayout {
                        visible:recherche.multiple
                        CheckBox {text:"Lier";checked:roleLien!==undefined;onClicked:choisir(checked?0:undefined)}
                        CheckBox {
                            visible:missionTerrain.origine!=="patrimoine"
                            text:"Pour l’emprise"
                            checked:roleLien===1
                            enabled:checked || ligne.famille!=="desordres" || missionTerrain.releveDuPrincipal(
                                ligne,missionTerrain.donnees.famille+"/"+missionTerrain.donnees.parent_id)
                            onClicked:choisir(checked?1:0)
                        }
                    }
                    Button {
                        visible:recherche.multiple && ligne.famille!=="desordres" && !missionTerrain.revision
                        text:"Rattacher directement à ce composant"
                        onClicked:{
                            const cible=missionTerrain.retrouver(ligne.famille,ligne.id)
                            if (!cible) return
                            const conserver={}
                            for (const k of Object.keys(missionTerrain.selection))
                                if (k.startsWith("desordres/")) conserver[k]=0
                            confirmation.ouvrir("Choisir ce composant comme patrimoine principal et conserver uniquement les liens aux désordres ?",()=>{
                                recherche.close()
                                missionTerrain.selection=conserver
                                missionTerrain.rattacher(cible)
                                missionTerrain.changerMode("patrimoine")
                            })
                        }
                    }
                    Rectangle {Layout.fillWidth:true;height:1;color:"#dce5df"}
                }
                ScrollBar.vertical:ScrollBar {}
            }
            Information {visible:liste.count===0;text:"Aucun résultat dans cette sélection."}
        }
        footer:Button {text:recherche.multiple?"Revenir à la fiche":"Retour";onClicked:recherche.close()}
    }
    component Saisie: ColumnLayout {
        required property string modelData
        readonly property string nomChamp:modelData
        property bool initiale:false
        readonly property var valeurs:initiale?missionTerrain.visite:missionTerrain.donnees
        readonly property bool reference:!!missionTerrain.references[nomChamp] || nomChamp==="categorie_prestation_id"
        readonly property var valeur:valeurs[nomChamp]
        Layout.fillWidth:true
        spacing:0
        visible:(nomChamp!=="urgence_id" || initiale || valeurs.famille==="desordres") &&
            (nomChamp!=="rive_id" || valeurs.famille==="cours_eau")
        enabled:!missionTerrain.verrou || ["designation","description","statut_id","quantite","unite"].includes(nomChamp)
        Information {text:missionTerrain.contrat.libelles[nomChamp] || "Désignation"}
        TextField {
            visible:!parent.reference
            Layout.fillWidth:true
            text:parent.valeur || ""
            placeholderText:parent.nomChamp.startsWith("date_")?"AAAA-MM-JJ":
                parent.nomChamp==="designation" && missionTerrain.desordre && !parent.initiale?"Numérotation automatique":""
            onTextEdited:missionTerrain.champ(parent.nomChamp,text || null,parent.initiale)
        }
        ComboBox {
            visible:parent.reference
            Layout.fillWidth:true
            textRole:"libelle"
            model:parent.reference?missionTerrain.choix(parent.nomChamp):[]
            currentIndex:model.findIndex(o=>o.id===parent.valeur)
            displayText:currentIndex<0?"Choisir…":currentText
            onActivated:i=>missionTerrain.champ(parent.nomChamp,model[i].id,parent.initiale)
        }
    }
    function rattacher(obj) {
        if (prestation && Object.keys(selection).some(k=>!k.startsWith("desordres/"))) {
            erreur="Retirez les composants liés avant de changer de patrimoine."
            return
        }
        if (famille==="observations" && obj.famille==="desordres") {
            if (origine==="dessin") {erreur="Choisissez d’abord de suivre le patrimoine.";return}
        } else if (famille==="observations") champ("urgence_id","RefUrgence:99")
        champ("famille",obj.famille)
        champ("parent_id",obj.id)
        rattachement=etiquette(obj.famille)+" · "+nom(obj)
    }
    Fenetre {
        id:edition
        title:missionTerrain.etiquette(missionTerrain.famille)
        contentItem:ScrollView {
            id:defilement
            clip:true
            contentWidth:availableWidth
            ColumnLayout {
                width:defilement.availableWidth
                spacing:10
                Information {text:missionTerrain.rattachement;font.bold:true}
                Information {visible:!!missionTerrain.verrou;text:missionTerrain.verrou}
                Action {
                    visible:!missionTerrain.verrou
                    text:"Changer le rattachement"
                    onClicked:missionTerrain.repertoire(missionTerrain.contrat.parents[missionTerrain.famille],o=>missionTerrain.rattacher(o))
                }
                Information {text:missionTerrain.prestation?"Emprise et objets liés":"Localisation";font.bold:true}
                Information {visible:!missionTerrain.localisation;text:"Localisation du désordre"}
                ComboBox {
                    id:choixMode
                    Layout.fillWidth:true
                    visible:missionTerrain.localisation
                    enabled:!missionTerrain.verrou
                    model:missionTerrain.prestation?["Suivre le patrimoine principal","Dessiner sur la carte","Suivre les objets liés"]:
                        ["Suivre le patrimoine","Dessiner sur la carte"]
                    currentIndex:["patrimoine","dessin","sources"].indexOf(missionTerrain.origine)
                    onActivated:i=>{
                        if (!i && missionTerrain.sources.length) confirmation.ouvrir("Conserver les liens à titre informatif ?",()=>missionTerrain.changerMode("patrimoine"))
                        else missionTerrain.changerMode(["patrimoine","dessin","sources"][i])
                    }
                }
                RowLayout {
                    visible:missionTerrain.origine==="dessin" && !missionTerrain.verrou
                    Repeater {
                        model:missionTerrain.dimensions
                        Action {
                            text:missionTerrain.formes[index]+(missionTerrain.dessins[modelData]?" ✓":"")
                            onClicked:{
                                if (missionTerrain.dessins[modelData])
                                    confirmation.ouvrir("Remplacer la totalité de cette forme, y compris ses différentes parties ?",()=>missionTerrain.debut(modelData,false))
                                else missionTerrain.debut(modelData,false)
                            }
                        }
                    }
                }
                Repeater {
                    model:missionTerrain.dimensions
                    RowLayout {
                        visible:missionTerrain.origine==="dessin" && !!missionTerrain.dessins[modelData] && !missionTerrain.verrou
                        Action {
                            visible:!!missionTerrain.revision && !missionTerrain.modifie
                            text:"Corriger les sommets · "+missionTerrain.formes[index]
                            onClicked:confirmation.ouvrir("La validation dans l’éditeur de sommets enregistre directement cette correction.",()=>missionTerrain.debut(modelData,true))
                        }
                        Action {
                            text:"Retirer · "+missionTerrain.formes[index]
                            onClicked:missionTerrain.retirer(modelData)
                        }
                    }
                }
                Action {
                    visible:missionTerrain.prestation && !missionTerrain.verrou
                    text:"Objets liés ("+Object.keys(missionTerrain.selection).length+") · Emprise ("+missionTerrain.sources.length+")"
                    onClicked:{
                        portee.currentIndex=0
                        periode.checked=true
                        debut.text=recherche.decalage(missionTerrain.donnees.date_debut,-7)
                        fin.text=recherche.decalage(missionTerrain.donnees.date_fin,7)
                        missionTerrain.repertoire(["desordres"].concat(missionTerrain.contrat.composants),null)
                    }
                }
                Information {text:"Identification et suivi";font.bold:true}
                Repeater {
                    model:missionTerrain.champs[missionTerrain.famille] || []
                    Saisie {}
                }
                CheckBox {
                    visible:missionTerrain.desordre && !missionTerrain.revision
                    text:"Première observation"
                    checked:missionTerrain.premiere
                    onClicked:{missionTerrain.premiere=checked;missionTerrain.modifie=true}
                }
                Repeater {
                    model:missionTerrain.premiere?missionTerrain.champs.observations:[]
                    Saisie {initiale:true}
                }
                Information {
                    visible:missionTerrain.premiere || !missionTerrain.desordre
                    text:"La fiche reste enregistrée si vous annulez la prise de vue."
                }
                Button {
                    visible:!!missionTerrain.revision && !missionTerrain.verrou
                    text:"Supprimer la fiche"
                    onClicked:confirmation.ouvrir("Supprimer cette fiche et sa localisation ?",()=>missionTerrain.enregistrer(true))
                }
            }
        }
        footer:ColumnLayout {
            Information {visible:!!missionTerrain.erreur;color:"#ac241b";text:missionTerrain.erreur}
            RowLayout {
                Button {
                    Layout.fillWidth:true
                    text:"Annuler"
                    onClicked:confirmation.ouvrir("Abandonner la saisie et les tracés en attente ?",()=>missionTerrain.annulerEdition())
                }
                Action {
                    highlighted:true
                    enabled:!missionTerrain.occupe
                    text:"Enregistrer"
                    onClicked:missionTerrain.enregistrer()
                }
            }
            Action {
                visible:missionTerrain.premiere || !missionTerrain.desordre
                enabled:!missionTerrain.occupe
                text:"Enregistrer et prendre une photo"
                onClicked:missionTerrain.enregistrer(false,true)
            }
        }
    }
    Dialog {
        id:confirmation
        parent:iface.mainWindow().contentItem
        anchors.centerIn:parent
        width:Math.min(390,parent.width-22)
        modal:true
        property var action
        function ouvrir(t,a) {question.text=t;action=a;open()}
        contentItem:Label {id:question;wrapMode:Text.WordWrap}
        standardButtons:Dialog.Ok | Dialog.Cancel
        onAccepted:action()
    }
}
