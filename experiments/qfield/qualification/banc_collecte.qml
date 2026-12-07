import QtQuick
import org.qfield.core

Item {
    function first(layer, filter) {
        const it = filter ? QfLayerUtils.createFeatureIteratorFromExpression(layer, filter)
                          : QfLayerUtils.createFeatureIterator(layer)
        const feature = it.next()
        it.close()
        return feature
    }
    function run() {
        // Une ouverture ultérieure conserve le premier lot de recette.
        for (const suffix of ["Point", "Ligne", "Surface"]) {
            const layer = qgisProject.mapLayersByName("Saisie · " + suffix)[0]
            const existing = QfLayerUtils.createFeatureIterator(layer)
            const populated = existing.hasNext()
            existing.close()
            if (populated) return
        }
        const names = ["Saisie · Point", "Saisie · Ligne", "Saisie · Surface"]
        const forms = ["MULTIPOINT((833450 6508500),(833451 6508501))",
                       "MULTILINESTRING((833450 6508500,833453 6508504),(833455 6508510,833461 6508518))",
                       "MULTIPOLYGON(((833450 6508500,833454 6508500,833450 6508503,833450 6508500)),((833460 6508510,833468 6508510,833460 6508513,833460 6508510)))"]
        const refs = {type_prestation_id: "type_prestation", prestataire_id: "prestataire",
                      technicien_id: "technicien", statut_id: "statut"}
        const families = ["cours_eau", "digues", "ah_ouvrage", "ah_sections", "ah_stockage",
                          "sites_terrestres", "ouvrages_particuliers", "cheminements", "parties_physiques",
                          "structures_constitutives", "ouvrages_hydrauliques", "equipements_mesure", "vegetation"]
        const catalogue = qgisProject.mapLayersByName("Catalogue patrimonial")[0]
        if (!catalogue) throw new Error("Catalogue introuvable")
        for (let i=0; i<families.length; i++) {
            const dim = i % 3
            const layer = qgisProject.mapLayersByName(names[dim])[0]
            const geometry = QfGeometryUtils.createGeometryFromWkt(forms[dim])
            const feature = QfFeatureUtils.createFeature(layer, geometry)
            for (const field in refs) {
                const reference = qgisProject.mapLayersByName("Référentiel — " + refs[field])[0]
                feature.setAttribute(field, first(reference).attribute("id"))
            }
            feature.setAttribute("famille", families[i])
            feature.setAttribute("parent_id", first(catalogue, '"famille" = \'' + families[i] + "'").attribute("id"))
            feature.setAttribute("intitule", "Banc QML · " + families[i])
            feature.setAttribute("photo_1", "photos/photo_4x3.jpg")
            feature.setAttribute("photo_1_commentaire", "Image fictive de Montagny")
            const ok = QfLayerUtils.addFeature(layer, feature)
            console.log("BANC-QFIELD", families[i], feature.attribute("id"), feature.attribute("capture_le"), ok)
            if (!ok) throw new Error("Échec " + families[i])
        }
    }
    Component.onCompleted: Qt.callLater(function() {
        try { run(); console.log("BANC-QFIELD terminé") }
        catch(e) { console.error("BANC-QFIELD erreur", e.stack, e) }
    })
}
