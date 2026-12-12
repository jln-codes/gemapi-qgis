// Banc pour une copie de qualification. Ce QML remplace temporairement le raccourci livré.
import QtQuick
import org.qfield.core

Item {
    function first(layer, filter) {
        const it = filter ? QfLayerUtils.createFeatureIteratorFromExpression(layer, filter)
                          : QfLayerUtils.createFeatureIterator(layer)
        const feature = it.hasNext() ? it.next() : null
        it.close()
        return feature
    }
    function run() {
        const catalogue = qgisProject.mapLayersByName("Catalogue patrimonial")[0]
        const photoLayer = qgisProject.mapLayersByName("Photographies terrain")[0]
        const dimensions = ["Point", "Ligne", "Surface"]
        const forms = ["MULTIPOINT((833450 6508500),(833451 6508501))",
                       "MULTILINESTRING((833450 6508500,833453 6508504),(833455 6508510,833461 6508518))",
                       "MULTIPOLYGON(((833450 6508500,833454 6508500,833450 6508503,833450 6508500)),((833460 6508510,833468 6508510,833460 6508513,833460 6508510)))"]
        const refs = {
            type_prestation_id: "types_prestations", prestataire_id: "prestataires",
            technicien_id: "techniciens", statut_id: "statuts_prestations"
        }
        const families = ["cours_eau", "digues", "ah_ouvrage", "ah_sections", "ah_stockage",
                          "sites_terrestres", "ouvrages_particuliers", "cheminements", "parties_physiques",
                          "structures_constitutives", "ouvrages_hydrauliques", "equipements_mesure", "vegetation"]
        for (let i = 0; i < families.length; i++) {
            const dim = i % 3
            const label = "Banc 909 · " + families[i]
            const layer = qgisProject.mapLayersByName("Saisie · " + dimensions[dim])[0]
            if (first(layer, "\"designation\" = '" + label + "'")) continue
            const feature = QfFeatureUtils.createFeature(layer, QfGeometryUtils.createGeometryFromWkt(forms[dim]))
            for (const field in refs) {
                const reference = qgisProject.mapLayersByName("Référentiel — " + refs[field])[0]
                feature.setAttribute(field, first(reference).attribute("id"))
            }
            feature.setAttribute("famille", families[i])
            feature.setAttribute("parent_id", first(catalogue, '"famille" = \'' + families[i] + "'").attribute("id"))
            feature.setAttribute("designation", label)
            feature.setAttribute("multiple", 1)
            const author = first(layer).attribute("auteur_id")
            if (!author || feature.attribute("auteur_id") !== author) throw new Error("Auteur absent ou incorrect")
            const uid = feature.attribute("id")
            if (!QfLayerUtils.addFeature(layer, feature)) throw new Error("Échec " + families[i])
            console.log("BANC-909", dimensions[dim], families[i], uid)
            if (i === 0) {
                for (const order of [1, 2]) {
                    const photo = QfFeatureUtils.createFeature(photoLayer)
                    if (photo.attribute("auteur_id") !== author) throw new Error("Auteur photo absent ou incorrect")
                    photo.setAttribute("prestation_id", uid)
                    photo.setAttribute("ordre", order)
                    photo.setAttribute("commentaire", "Photo du banc " + order)
                    photo.setAttribute("storage_key", "photos/00000000-0000-4000-8000-00000000000" + order + ".jpg")
                    if (!QfLayerUtils.addFeature(photoLayer, photo)) throw new Error("Photo " + order)
                    console.log("BANC-909 photo", order, photo.attribute("id"))
                }
            }
        }
        console.log("BANC-909 terminé")
    }

    Component.onCompleted: Qt.callLater(function() {
        try { run() }
        catch(e) { console.error("BANC-909 erreur", e.stack, e) }
    })
}
