// Réservé au laboratoire A/B jetable. Tester le fournisseur sans modifier ses garanties.
import QtQuick
import org.qfield.core

Item {
    function probe() {
        const generic = qgisProject.mapLayersByName("A · Prestations physiques")[0]
        if (!generic) throw new Error("Laboratoire A/B requis")
        const types = ["Point", "LineString", "Polygon"]
        const forms = ["POINT(833450 6508500)", "LINESTRING(833450 6508500,833453 6508504)",
                       "POLYGON((833450 6508500,833454 6508500,833450 6508503,833450 6508500))"]
        const iterator = QfLayerUtils.createFeatureIterator(generic)
        const reference = iterator.next()
        iterator.close()
        const parents = QfLayerUtils.createFeatureIterator(qgisProject.mapLayersByName("Digue")[0])
        const parent = parents.next().attribute("id")
        parents.close()
        for (let i=0; i<types.length; i++) {
            const uri = qgisProject.homePath + "/montagny.sqlite|layername=prestations|geometrytype=" + types[i]
            const ogr = QfLayerUtils.loadVectorLayer(uri, "Sonde OGR", "ogr")
            for (const layer of [generic, ogr]) {
                const f = QfFeatureUtils.createFeature(layer, QfGeometryUtils.createGeometryFromWkt(forms[i]))
                const id = "560c70b3-d789-457a-a3ea-0a28e000000" + (i*2+(layer === generic ? 0 : 1))
                f.setAttribute("id", id)
                f.setAttribute("digue_id", parent)
                f.setAttribute("intitule", "Sonde QField directe")
                for (const key of ["type_prestation_id","statut_id","prestataire_id","technicien_id",
                                   "date_debut","date_fin","cree_le","capture_le"])
                    f.setAttribute(key, reference.attribute(key))
                f.setAttribute("position", "Indéfini")
                f.setAttribute("rive", "Indéfinie")
                f.setAttribute("origine_mesures", "Prestation")
                const ok = QfLayerUtils.addFeature(layer, f)
                console.log("BANC-DIRECT", types[i], layer === generic ? "SpatiaLite" : "OGR", id, ok)
            }
        }
    }
    Component.onCompleted: Qt.callLater(function() {
        try { probe(); console.log("BANC-DIRECT terminé") }
        catch(e) { console.error("BANC-DIRECT erreur", e.stack, e) }
    })
}
