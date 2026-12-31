#!/usr/bin/env bash
# Rejouer les mêmes étapes en local et dans GitHub Actions.
set -euo pipefail

if [[ $# != 3 ]]; then
    printf '%s\n' 'Usage : qualifier_distribution.sh LOT SORTIE reference|desktop|graphique|terrain|reinstallation' >&2
    exit 2
fi
distribution=$(realpath -- "$1")
output=$(realpath -m -- "$2")
phase=$3
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."
mkdir -p "$output" audits

export QT_QPA_PLATFORM=offscreen QGIS_PREFIX_PATH=/usr PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD:$PWD/plugin"
export GEMAPI_RECETTE_DIST="$output/montagny"

edition=$(/usr/bin/python3 -c 'from gemapi_qgis.spatialite import EDITION; print(EDITION)')
desktop=gemapi-qgis
if [[ $edition == seah-suivi ]]; then desktop=seah-suivi-qgis; fi
shopt -s nullglob
desktop_archives=("$distribution"/$desktop-*.zip)
if (( ${#desktop_archives[@]} != 1 )); then
    printf '%s\n' 'Le lot doit contenir exactement une extension de cette édition.' >&2
    exit 1
fi
desktop_zip=${desktop_archives[0]}

qualifier_qgis() {
    local sortie=$1
    shift
    local -a runner=(/usr/bin/python3)
    # QGIS Desktop exige DISPLAY, même avec le pilote Qt hors écran.
    if [[ -z ${DISPLAY:-} ]]; then
        runner=(xvfb-run -a "${runner[@]}")
    fi
    if ! "${runner[@]}" plugin/tests/qualifier_formulaires_02.py "$desktop_zip" "$sortie" "$@"; then
        for trace in etapes.txt echec.txt progression.json; do
            if [[ -f "$sortie/$trace" ]]; then
                cat "$sortie/$trace"
            fi
        done
        return 1
    fi
    cat "$sortie/resultat.json"
}

case "$phase" in
    reference)
        revision=()
        if [[ -n ${GEMAPI_SOURCE_REVISION:-} ]]; then
            revision=(--revision "$GEMAPI_SOURCE_REVISION")
        fi
        /usr/bin/python3 plugin/tools/build_plugin.py --missions-qualification "$desktop_zip" --sortie "$output/missions"
        /usr/bin/python3 tests/model/verifier_distribution.py "$distribution" --missions "$output/missions" "${revision[@]}"
        /usr/bin/python3 scripts/check_public_content.py "$distribution"
        /usr/bin/python3 plugin/tools/build_plugin.py --extraire "$desktop_zip" --sortie "$GEMAPI_RECETTE_DIST"
        /usr/bin/python3 plugin/tools/build_plugin.py --demo "$output/montagny-reconstruit"
        diff -qr "$GEMAPI_RECETTE_DIST" "$output/montagny-reconstruit"
        /usr/bin/python3 tests/model/test_demo_import.py
        /usr/bin/python3 plugin/tests/qualifier_cartographie_01.py "$GEMAPI_RECETTE_DIST" "$output/missions" "$output/cartographie"
        ;;
    desktop)
        if [[ $edition == gemapi ]]; then
            for module in test_assistant test_assistant_validation test_assistant_linguistics test_assistant_integration test_assistant_qgis test_voice test_voice_stability; do
                PYTHONPATH="$PYTHONPATH:$PWD/plugin/tests" /usr/bin/python3 -m unittest -v "$module"
            done
            /usr/bin/python3 -m unittest -v tests.model.test_profils_923 tests.model.test_integrite_seah
        fi
        /usr/bin/python3 -m unittest -v \
            tests.model.test_domaines_923 tests.model.test_prestations_mixtes_913 tests.model.test_referentiels_923 tests.model.test_secteurs_900 \
            tests.model.test_geometries_923 tests.model.test_observations_923 tests.model.test_reclassement_923 tests.model.test_integrite_913 tests.model.test_contributions_914 tests.model.test_formulaires_913 \
            tests.model.test_correctifs_926 \
            plugin.tests.test_projet_913
        /usr/bin/python3 tests/model/qualifier_desktop_913.py "$GEMAPI_RECETTE_DIST" "$output/recette-desktop"
        /usr/bin/python3 tests/model/qualifier_formulaires_913.py "$desktop_zip" \
            "$GEMAPI_RECETTE_DIST" "$output/formulaires-qt"
        /usr/bin/python3 -m unittest -v \
            plugin.tests.test_medias_01 plugin.tests.test_surveillance plugin.tests.test_surveillance_reports \
            plugin.tests.test_linked_contract plugin.tests.test_operation_policy_02c \
            plugin.tests.test_referentiels_desktop plugin.tests.test_patrimony_layout tests.model.test_lifecycle_925
        # Les bancs de rendu s'exécutent dans des processus Qt distincts.
        for module in test_reports_916 test_reports_914 test_report_data test_report_maps test_synthetic_report test_synthetic_portrait_report test_report_logo; do
            /usr/bin/python3 -m unittest -v "plugin.tests.$module"
        done
        /usr/bin/python3 plugin/tests/qualifier_rapports_02.py "$GEMAPI_RECETTE_DIST" "$output/rapports-02"
        ;;
    graphique)
        # Le formulaire des statuts est qualifié dans une session dédiée.
        GEMAPI_RECETTE_TABLES=hors-statuts qualifier_qgis "$output/tables" --script plugin/tests/qualifier_tables_913.py
        GEMAPI_RECETTE_TABLES=statuts qualifier_qgis "$output/statuts" --script plugin/tests/qualifier_tables_913.py
        qualifier_qgis "$output/galeries" --script plugin/tests/qualifier_galeries_01.py
        qualifier_qgis "$output/desordres-cartographiques" --script plugin/tests/qualifier_desordres_cartographiques.py
        qualifier_qgis "$output/consolidation-02" --script plugin/tests/qualifier_consolidation_02.py
        qualifier_qgis "$output/referentiels" --script plugin/tests/qualifier_referentiels_desktop.py
        qualifier_qgis "$output/projets" --delai 3600 --script plugin/tests/qualifier_projets_915.py
        qualifier_qgis "$output/perennite" --delai 1200 --script plugin/tests/qualifier_perennite_01.py
        qualifier_qgis "$output/cartographie-native" --delai 1200 --script plugin/tests/qualifier_cartographie_native_01.py
        qualifier_qgis "$output/rapports-interface" --script plugin/tests/qualifier_rapports_01b.py
        ;;
    terrain)
        /usr/bin/python3 -m unittest -v tests.terrain_913.test_editions tests.terrain_913.test_format tests.terrain_913.test_retour
        /usr/bin/python3 -m unittest -v tests.terrain_913.test_rasters
        /usr/bin/python3 plugin/tests/qualifier_rasters_01.py "$GEMAPI_RECETTE_DIST" "$output/rasters"
        /usr/bin/python3 plugin/tests/qualifier_terrain_16.py "$output/commandes-terrain"
        /usr/bin/python3 plugin/tests/qualifier_terrain_913.py "$GEMAPI_RECETTE_DIST" "$output/cycle-terrain" --scr
        /usr/bin/python3 plugin/tests/qualifier_series_916.py "$GEMAPI_RECETTE_DIST" "$output/series-terrain"
        /usr/bin/python3 plugin/tests/qualifier_referentiels_terrain.py "$GEMAPI_RECETTE_DIST" "$output/referentiels-terrain"
        for lot in 02b 03a 03b 02a; do
            /usr/bin/python3 "plugin/tests/qualifier_qfield_${lot}.py" "$GEMAPI_RECETTE_DIST" "$output/terrain-$lot"
        done
        ;;
    reinstallation)
        desktop_release=${desktop_zip##*/$desktop-}
        export GEMAPI_UPDATE_BEFORE="${desktop_release%.zip}" GEMAPI_UPDATE_AFTER="${desktop_release%.zip}"
        export GEMAPI_UPDATE_SCENARIO=projet-ouvert
        export GEMAPI_UPDATE_ZIP="$desktop_zip"
        qualifier_qgis "$output/rechargement" --script plugin/tests/qualifier_rechargement_915.py
        ;;
    *)
        printf 'Phase inconnue · %s\n' "$phase" >&2
        exit 2
        ;;
esac
