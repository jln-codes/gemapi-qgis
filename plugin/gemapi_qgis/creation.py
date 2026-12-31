"""Creation and editing screen for prestations with conditional geometry."""

import os
import sqlite3
import traceback
from uuid import UUID
from pathlib import Path

from qgis.PyQt import uic
from qgis.PyQt.QtCore import QDate, QSignalBlocker, Qt, pyqtSignal
from qgis.PyQt.QtWidgets import (QCheckBox, QComboBox, QDialog, QGroupBox, QHBoxLayout, QToolButton,
                                QLabel, QLayout, QListWidgetItem, QMessageBox,
                                QSizePolicy, QVBoxLayout)
from qgis.core import (QgsApplication, QgsDataSourceUri, QgsGeometry, QgsMessageLog,
                       QgsProject, QgsVectorLayer, QgsWkbTypes, Qgis)
from .association_picker import AssociationPanel
from .associations import ConflitAssociations, LinkDraft, candidates, component_choices
from .native_edit import check_linked_write, reload_saved_layer
from .record import CapturePreview
from .session_data import installed_srid, source_path, _connection_info, business_table, DIMENSIONS
from qgis.core import QgsCoordinateReferenceSystem
from .digitize import (GeometryCapture, KINDS, PatrimonyPointTool, append_geometry_part,
                       geometry_from_vertices, map_reference, restore_map_tool,
                       geometry_part_count, remove_last_geometry_part)
from .hydro_groups import build_options, search_key
from .watercourse_labels import section_label_sql, location_label
from .patrimony_spatial import candidate_query, resolve_candidates
from .linked_objects import ALLOWED_KINDS, parent_query
from .record import LINKED_OBJECTS, TARGETS, CATEGORIES, LINKS, LOCATION_DEFAULTS, insert_prestation, update_prestation, PrestationAbsente, validate
from .spatialite_operations import Conflit
from .photo_paths import project_root
from .surveillance_widgets import PendingPhotos
from .management import load_prestation
from .perf import measure, profiled
from .session_data import CACHE_ENABLED, connection_from_project, local_author
from .window_geometry import freeze_fields, initialize_window, reveal, show_recovered_coordinates
from .prestation_focus import focus_prestation


def _patrimony_trace(message):
    """Opt-in diagnosis without logging coordinates, UUIDs or connection details."""
    if os.environ.get("GEMAPI_QGIS_PATRIMOINE_DEBUG") == "1":
        QgsMessageLog.logMessage(message, "gemapi-qgis — patrimoine", Qgis.Info)


def database_error_message(error):
    """Translate common SpatiaLite failures without exposing connection details."""
    message = str(error).lower()
    if "foreign key" in message or "clé étrangère" in message:
        return "Un objet ou référentiel sélectionné n'existe plus. Actualisez les couches puis réessayez."
    if "locked" in message or "busy" in message:
        return "La base est utilisée par une autre édition. Terminez-la ou réessayez."
    if "readonly" in message or "permission denied" in message:
        return "Le fichier de la base locale est en lecture seule."
    if "check constraint" in message or "contrainte de vérification" in message:
        return "Une valeur ne respecte pas une contrainte SpatiaLite. Vérifiez les dates et la quantité."
    if "unique constraint" in message or "clé dupliquée" in message:
        return "Une association existe déjà. Actualisez les couches avant de réessayer."
    return "SpatiaLite a refusé l'enregistrement. Vérifiez les droits et les contraintes de la base."



class CreationDialog(QDialog):
    saved = pyqtSignal(str)

    @profiled("form.construct")
    def __init__(self, iface, parent=None, mode="create", session=None):
        super().__init__(parent)
        uic.loadUi(str(Path(__file__).with_name("create.ui")), self)
        self._arrange_location()
        self.coteCombo = QComboBox(self.detailsGroup)
        self._arrange_details()
        for index, stretch in enumerate((2, 1, 1)):
            self.amountLayout.setStretch(index, stretch)
        for index in range(4):
            self.detailsLayout.setColumnStretch(index, 1)
        for index, stretch in enumerate((60, 40)):
            self.associationControls.setStretch(index, stretch)
        for index, stretch in enumerate((75, 25)):
            self.associationLists.setStretch(index, stretch)
        for index, button in enumerate((self.saveButton, self.reloadButton, self.backButton)):
            button.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
            self.bottomActions.setStretch(index, 5 if index != 1 else 3)
        self.iface = iface
        self.session = session
        self.verticalLayout.setSizeConstraint(QLayout.SetNoConstraint)
        initialize_window(self, "prestation", parent)
        self.mode = mode
        # BEGIN GEMAPI
        self._assistant_draft = False
        # END GEMAPI
        self._save_completed = False
        self.saved_prestation_id = None
        self._saved_scope_generation = None
        self.current_prestation_id = None
        self._loaded_version = None
        self._edit_connection = None
        self._edit_scope_generation = None
        self._edit_saved = False
        self._edit_refresh_warning = ""
        self.objects = []
        self._object_load_failures = ()
        self._object_layers = {}
        self._spatial_cache = None
        self._location_details = {}
        self._geometry_srid = None
        self.geometry = None  # Always in the installed CRS after capture.
        self._map_reference = None  # Temporary point in the installed CRS, never saved as geom.
        self.geometry_kind = None
        self._capture = None
        self._map_tool = None
        self._previous_map_tool = None
        self._capture_append = False
        self._capture_building_before = False
        self._geometry_building = False
        self._drawing_snapshot = None
        self._disposing = False
        self._retired = False
        self._close_confirmed = False
        self._saved_snapshot = None
        self._empty_date = QDate(1900, 1, 1)
        for widget in (self.debutDate, self.finDate):
            widget.setMinimumDate(self._empty_date)
            widget.setSpecialValueText("— Choisir —")
            widget.setDate(self._empty_date)
        self.typeCombo.addItem("— Choisir un type —", "")
        self.prestataireCombo.addItem("— Choisir un prestataire —", "")
        self.statutCombo.addItem("— Choisir un statut —", "")
        self.technicienCombo.addItem("— Choisir un technicien responsable —", "")
        self._load_locations()
        self._load_types()
        self._load_reference("prestataires", self.prestataireCombo, "nom")
        self._load_statuses()
        self._load_technicians()
        if self.mode == "create":
            self._default_intervention()
        self.searchEdit.setClearButtonEnabled(True)
        self.searchEdit.textChanged.connect(self._filter_objects)
        self.mapSelectButton.clicked.connect(self._toggle_map_selection)
        self.nearbyOnly.toggled.connect(self._filter_objects)
        self.distanceSpin.valueChanged.connect(self._filter_objects)
        self.distanceUnitCombo.addItem("m", 1)
        self.distanceUnitCombo.addItem("km", 1000)
        self.distanceUnitCombo.currentIndexChanged.connect(self._filter_objects)
        self.objectList.itemSelectionChanged.connect(self._update_association_actions)
        self.selectedList.itemSelectionChanged.connect(self._update_association_actions)
        self.addButton.clicked.connect(self._add_objects)
        self.removeButton.clicked.connect(self._remove_objects)
        self.locateButton.clicked.connect(self._locate)
        self.saveButton.clicked.connect(self._save)
        self.reloadButton.clicked.connect(self._reload_existing)
        self.backButton.clicked.connect(self.reject)
        self.pointButton.clicked.connect(lambda: self._begin_capture("point"))
        self.lineButton.clicked.connect(lambda: self._begin_capture("line"))
        self.polygonButton.clicked.connect(lambda: self._begin_capture("polygon"))
        self.removeGeometryButton.clicked.connect(self._remove_geometry)
        self.addPartButton.clicked.connect(self._add_part)
        self.removePartButton.clicked.connect(self._remove_last_part)
        self.finishGeometryButton.clicked.connect(self._finish_geometry)
        self.draft = None
        self._stored_capture = None
        self._inherited_from = None
        self._saved_drawing = (None, None, None)
        self._associated_capture = False
        self._dialogs = set()
        self.sources = AssociationPanel(self)
        self.formLayout.insertWidget(self.formLayout.indexOf(self.locationGroup) + 1, self.sources)
        if self.mode == "create":
            self._new_draft()
        self.photos = PendingPhotos()
        self.photosGroup.layout().addWidget(self.photos)
        self._update_geometry_status()
        self._load_objects()
        self._update_position_state()
        self._update_association_actions()
        self._saved_snapshot = self._snapshot()
        self._set_editable(mode != "view")
        for field in (self.intituleEdit, self.quantiteEdit, self.uniteEdit, self.descriptionEdit):
            field.textChanged.connect(self._update_close_label)
        for field in (self.typeCombo, self.prestataireCombo, self.statutCombo, self.technicienCombo,
                      self.coteCombo, self.positionCombo, self.riveCombo):
            field.currentIndexChanged.connect(self._update_close_label)
        for field in (self.debutDate, self.finDate):
            field.dateChanged.connect(self._update_close_label)
        self.validCheck.toggled.connect(self._update_close_label)
        self.photos.changed.connect(self._update_close_label)

    def _arrange_location(self):
        """Move existing controls into two columns without replacing their widgets."""
        self.formLayout.removeWidget(self.geometryGroup)
        self.formLayout.removeWidget(self.associationGroup)
        self.multipartActions.removeWidget(self.finishGeometryButton)
        self.geometryLayout.insertWidget(3, self.finishGeometryButton)
        self.associationControls.removeWidget(self.searchEdit)
        search_row = QHBoxLayout()
        search_row.setSpacing(4)
        search_row.addWidget(self.searchEdit, 1)
        self.mapSelectButton = QToolButton(self.associationGroup)
        self.mapSelectButton.setObjectName("mapSelectButton")
        self.mapSelectButton.setIcon(QgsApplication.getThemeIcon("/mActionIdentify.svg"))
        self.mapSelectButton.setCheckable(True)
        self.mapSelectButton.setToolTip("Activer la sélection sur la carte")
        self.mapSelectButton.setStyleSheet(
            "QToolButton#mapSelectButton:checked { background-color: rgba(55, 126, 184, 70); }")
        self.mapSelectButton.toggled.connect(
            lambda active: self.mapSelectButton.setToolTip(
                "Désactiver la sélection sur la carte" if active
                else "Activer la sélection sur la carte"))
        search_row.addWidget(self.mapSelectButton)
        self.associationLayout.insertLayout(0, search_row)
        self.locationGroup = QGroupBox("Localisation et rattachement patrimonial", self.formContents)
        contents = QVBoxLayout(self.locationGroup)
        columns = QHBoxLayout()
        columns.addWidget(self.geometryGroup, 1)
        columns.addWidget(self.associationGroup, 1)
        contents.addLayout(columns)
        self.spatialWarning = QLabel(self.locationGroup)
        self.spatialWarning.setWordWrap(True)
        self.spatialWarning.setStyleSheet("color: #8a5300")
        self.spatialWarning.hide()
        contents.addWidget(self.spatialWarning)
        selected_item = self.associationLists.takeAt(2)
        selected_column = selected_item.layout()
        self.associationActions.removeWidget(self.removeButton)
        selected_column.addWidget(self.removeButton)
        self.selectedList.setMinimumHeight(85)
        self.selectedList.setMaximumHeight(115)
        self.selectedLabel.setText("Rattachement patrimonial (obligatoire)")
        contents.addLayout(selected_column)
        self.geometryGroup.setTitle("Géométrie de la prestation")
        self.associationGroup.setTitle("Patrimoine concerné")
        self.geometryStatusLabel.setWordWrap(True)
        self.geometryHintLabel.setToolTip(self.geometryHintLabel.text())
        self.geometryHintLabel.setText(
            "Sur la carte : clic pour un point, clic droit pour terminer une ligne "
            "ou un polygone. Ajoutez une partie pour une géométrie multiple ; "
            "Échap annule le dessin en cours.")
        geometry_help = QLabel("Le dessin définit la localisation saisie. Dans « Emprise et objets liés », vous pouvez aussi reprendre le patrimoine principal ou les sources choisies.")
        geometry_help.setWordWrap(True)
        self.geometryLayout.insertWidget(0, geometry_help)
        patrimony_help = QLabel("Sélectionnez directement un patrimoine ou dessinez une géométrie"
                               " pour rechercher les objets à proximité.")
        patrimony_help.setWordWrap(True)
        self.associationLayout.insertWidget(0, patrimony_help)
        self.formLayout.insertWidget(0, self.locationGroup)

    def _arrange_details(self):
        """Place existing business fields in two compact four-column rows."""
        grid = self.detailsLayout
        while grid.count():
            grid.takeAt(0)
        grid.setVerticalSpacing(4)
        principal = QLabel("Informations principales", self.detailsGroup)
        principal.setStyleSheet("font-weight: bold; color: #536271")
        optional = QLabel("Informations facultatives", self.detailsGroup)
        optional.setStyleSheet("font-weight: bold; color: #536271")
        grid.addWidget(principal, 0, 0, 1, 4)
        for column, (label, widget) in enumerate((
                (self.typeLabel, self.typeCombo),
                (self.prestataireLabel, self.prestataireCombo),
                (self.statutLabel, self.statutCombo),
                (self.technicienLabel, self.technicienCombo))):
            grid.addWidget(label, 1, column)
            grid.addWidget(widget, 2, column)
        for column, (label, widget) in enumerate((
                (self.debutLabel, self.debutDate),
                (self.finLabel, self.finDate),
                (QLabel("Côté", self.detailsGroup), self.coteCombo),
                (self.positionLabel, self.positionCombo),
                (self.riveLabel, self.riveCombo))):
            grid.addWidget(label, 3, column)
            grid.addWidget(widget, 4, column)
        grid.addWidget(optional, 5, 0, 1, 4)
        grid.addLayout(self.amountLayout, 6, 0, 1, 4)
        grid.addWidget(self.descriptionLabel, 7, 0, 1, 4)
        grid.addWidget(self.descriptionEdit, 8, 0, 1, 4)
        self.validCheck = QCheckBox("Validée", self.detailsGroup)
        self.validCheck.setChecked(True)
        grid.addWidget(self.validCheck, 9, 0, 1, 4)
        self.descriptionEdit.setMaximumHeight(70)
        for combo in (self.typeCombo, self.prestataireCombo, self.statutCombo,
                      self.technicienCombo, self.positionCombo, self.riveCombo):
            combo.currentTextChanged.connect(combo.setToolTip)

    def _set_editable(self, editable):
        """Use the same fields and geometry capture for creation and edition."""
        for group in (self.detailsGroup, self.locationGroup):
            group.setEnabled(editable)
        self.photos.set_editable(editable)
        self.sources.editable = editable
        self.sources.refresh()
        self.saveButton.setVisible(editable)
        self.reloadButton.setVisible(self.mode == "edit")
        self.saveButton.setText("Enregistrer les modifications" if self.mode == "edit"
                                else "Enregistrer la prestation")
        self._update_close_label()
        self.setWindowTitle(("Créer" if self.mode == "create" else
                             "Modifier" if self.mode == "edit" else "Consulter") +
                            " une prestation — gemapi-qgis")
        if not editable:
            self.statusLabel.setText("Consultation seule.")
        self._update_save_state()

    def _geometry_error(self):
        geometry = self.geometry
        if geometry is None or geometry.isNull() or geometry.isEmpty():
            return None  # Une emprise peut être capturée sur le patrimoine au moment de la saisie.
        allowed = (QgsWkbTypes.Point, QgsWkbTypes.MultiPoint,
                   QgsWkbTypes.LineString, QgsWkbTypes.MultiLineString,
                   QgsWkbTypes.Polygon, QgsWkbTypes.MultiPolygon)
        if getattr(self, '_associated_capture', False):
            allowed += (QgsWkbTypes.GeometryCollection,)
        if geometry.wkbType() == QgsWkbTypes.GeometryCollection and geometry.isGeosValid():
            return None
        if geometry.wkbType() not in allowed or not geometry.isGeosValid():
            return "Géométrie invalide ou de type non autorisé."
        if geometry.type() == QgsWkbTypes.LineGeometry and geometry.length() <= 0:
            return "La ligne doit avoir une longueur positive."
        if geometry.type() == QgsWkbTypes.PolygonGeometry and geometry.area() <= 0:
            return "Le polygone doit avoir une surface positive."
        return None

    def _update_save_state(self):
        valid = self._geometry_error() is None
        present = self.geometry is not None and not self.geometry.isNull() and not self.geometry.isEmpty()
        drawing = self._capture is not None
        editable = self.mode != "view"
        drawing_allowed = editable and not self._associated_capture
        self.sources.setEnabled(self.draft is not None and not drawing and not self._geometry_building)
        self.removeGeometryButton.setEnabled(drawing_allowed and present and not drawing)
        for button in (self.pointButton, self.lineButton, self.polygonButton):
            button.setEnabled(drawing_allowed and not drawing)
        self.saveButton.setEnabled(not self._save_completed and editable and valid and bool(self._associations())
                                   and self.sources.isEnabled() and self.sources.ready())
        self.addPartButton.setEnabled(drawing_allowed and present and valid and not drawing)
        self.removePartButton.setEnabled(drawing_allowed and present and valid and not drawing and
                                         geometry_part_count(self.geometry) > 1)
        self.finishGeometryButton.setEnabled(editable and present and valid and not drawing and
                                             self._geometry_building)

    def _update_geometry_status(self, drawing=False):
        present = self.geometry is not None and not self.geometry.isNull() and not self.geometry.isEmpty()
        if not self._associated_capture:
            self.sources.clear_preview()
        self._update_spatial_controls()
        self._update_close_label()
        if drawing:
            previous = (f" ; géométrie précédente conservée : {KINDS[self.geometry_kind]}"
                        if self.geometry is not None else "")
            self.geometryStatusLabel.setText("Numérisation d'une partie en cours" + previous)
        elif self._geometry_error():
            self.geometryStatusLabel.setText(self._geometry_error())
        elif self._associated_capture and not self.sources.contributors:
            self.geometryStatusLabel.setText("Sélectionnez une source dans « Objets liés… ».")
        elif self._associated_capture and self.draft and self.draft.sources_changed:
            self.geometryStatusLabel.setText("Emprise à calculer selon les sources choisies. Utilisez l’aperçu.")
        elif not present and self.sources.mode == self.sources.DRAWING:
            self.geometryStatusLabel.setText("Dessinez la localisation sur la carte.")
        elif not present and self._associations() == [self._inherited_from]:
            self.geometryStatusLabel.setText("La localisation suit le patrimoine principal.")
        elif not present and self._associations():
            self.geometryStatusLabel.setText("L’emprise suit la géométrie actuelle du patrimoine principal.")
        elif not present:
            self.geometryStatusLabel.setText("Dessinez une emprise ou utilisez la forme du patrimoine sélectionné.")
        else:
            count = geometry_part_count(self.geometry)
            suffix = (" — construction en cours : terminez la géométrie"
                      if self._geometry_building else " — valide")
            self.geometryStatusLabel.setText(
                f"{KINDS.get(self.geometry_kind, 'Mixte')} : {count} partie{'s' if count > 1 else ''} "
                f"(EPSG:{self._geometry_srid or self._business_srid()}){suffix}")
        self._update_save_state()

    @profiled("form.qgis.begin_capture")
    def _begin_capture(self, kind, append=False):
        if self._associated_capture:
            return
        if self._map_tool is not None:
            self._stop_map_selection()
        if self._capture is not None:
            return
        if append and self._geometry_error():
            self.statusLabel.setText("Dessinez d'abord une première partie valide.")
            return
        try:
            srid = self._business_srid()
            if append and self._geometry_srid != srid:
                raise ValueError("Le SCR du schéma a changé depuis la saisie de la première partie.")
            capture = GeometryCapture(self.iface.mapCanvas(), kind, self._capture_finished,
                                      QgsCoordinateReferenceSystem.fromEpsgId(srid))
        except ValueError as error:
            self.statusLabel.setText(str(error))
            return
        self._drawing_snapshot = self._snapshot()
        self._capture_append = append
        self._capture_building_before = self._geometry_building
        if append:
            self._geometry_building = True
        self._capture = capture
        self._update_geometry_status(drawing=True)
        self.hide()
        capture.start()

    @profiled("form.qgis.capture_finished")
    def _capture_finished(self, geometry, message):
        kind = self._capture.kind if self._capture is not None else None
        srid = self._capture.target_crs.postgisSrid() if self._capture else None
        append = self._capture_append
        self._capture = None
        self._capture_append = False
        self._drawing_snapshot = None
        if geometry is not None:
            try:
                candidate = (append_geometry_part(self.geometry, geometry) if append else
                             QgsGeometry(geometry))
            except ValueError as error:
                message = str(error)
                self._geometry_building = self._capture_building_before
            else:
                self.sources.combo.setCurrentIndex(self.sources.DRAWING)
                self._geometry_srid = srid
                self.geometry = candidate
                self.geometry_kind = kind
                self._map_reference = None
                self._activate_distance()
                self._geometry_building = append
                if append:
                    message = (f"Partie {geometry_part_count(candidate)} ajoutée. "
                               "Ajoutez une partie ou terminez la géométrie.")
        else:
            self._geometry_building = self._capture_building_before
        self._update_geometry_status()
        self.statusLabel.setText(message)
        self._filter_objects()
        if not self._disposing:
            reveal(self)

    def cancel_capture(self, notify=True):
        capture = self._capture
        if capture is not None:
            capture.cancel(notify=notify)
            if self._capture is capture:
                self._capture = None

    @profiled("form.qgis.add_part")
    def _add_part(self, *_):
        if self.geometry_kind:
            self._begin_capture(self.geometry_kind, append=True)

    @profiled("form.qgis.remove_part")
    def _remove_last_part(self, *_):
        try:
            self.geometry = remove_last_geometry_part(self.geometry)
        except ValueError as error:
            self.statusLabel.setText(str(error))
            return
        self.sources.combo.setCurrentIndex(self.sources.DRAWING)
        self._map_reference = None
        self._activate_distance()
        self._update_geometry_status()
        self._filter_objects()
        self.statusLabel.setText("Dernière partie retirée du formulaire.")

    @profiled("form.qgis.finish_geometry")
    def _finish_geometry(self, *_):
        if self._geometry_error() or not self._geometry_building:
            return
        self._geometry_building = False
        self._update_geometry_status()
        self.statusLabel.setText("Géométrie complète et valide ; vous pouvez enregistrer la prestation.")

    def _remove_geometry(self):
        self.sources.combo.setCurrentIndex(self.sources.PARENT)
        self._saved_drawing = (None, None, None)
        self._geometry_srid = None
        self.geometry = None
        self.geometry_kind = None
        self._geometry_building = False
        self._update_geometry_status()
        self._filter_objects()
        self.statusLabel.setText("Géométrie supprimée du formulaire ; aucune donnée SpatiaLite n'a été modifiée.")

    def retire(self):
        """Conserver les saisies d’une ancienne base en consultation jusqu’à fermeture."""
        self._retired = True
        coordinates = self.pending_coordinates()
        self.cancel_capture(notify=False)
        self._stop_map_selection(show_form=False)
        self.photos.set_editable(False)
        freeze_fields(self)
        self.reloadButton.hide()
        self.saveButton.hide()
        self.statusLabel.setText("La base a changé. Cette fiche conserve votre saisie en consultation.")
        self.backButton.setText("Fermer la fiche")
        self.backButton.setEnabled(True)
        show_recovered_coordinates(self, coordinates)
        reveal(self)

    def shutdown(self):
        """Release canvas resources when QGIS unloads the plugin."""
        self._disposing = True
        self.cancel_capture(notify=False)
        self._stop_map_selection(show_form=False)
        self.close()

    def resume(self):
        self._stop_map_selection(show_form=False)

    def suspend_map(self):
        self.resume()
        self.cancel_capture(notify=False)

    def pending_coordinates(self):
        return self._capture.pending_coordinates() if self._capture is not None else ''

    def has_draft(self):
        return (not self._save_completed and self.mode in ('create', 'edit')
                and (bool(self.pending_coordinates()) or self._snapshot() != self._saved_snapshot))

    def _update_close_label(self):
        if self._saved_snapshot is not None and not self._retired:
            self.backButton.setText("Annuler" if self.has_draft() else "Fermer")

    def _toggle_map_selection(self, checked):
        if not checked:
            self._stop_map_selection()
            return
        if self._capture is not None:
            self.cancel_capture()
        canvas = self.iface.mapCanvas()
        self._previous_map_tool = canvas.mapTool()
        self._map_tool = PatrimonyPointTool(
            canvas, self._map_point_selected, self._map_deactivated, self._map_cancelled)
        self.hide()
        canvas.setMapTool(self._map_tool)
        if canvas.mapTool() is not self._map_tool:
            self._stop_map_selection()
            self.statusLabel.setText("L'outil de sélection cartographique est indisponible.")

    def _map_deactivated(self, tool):
        if tool is self._map_tool:
            self._stop_map_selection(restore=False)

    def _map_cancelled(self, tool):
        if tool is self._map_tool:
            self._stop_map_selection()

    def _stop_map_selection(self, restore=True, show_form=True):
        tool = self._map_tool
        if tool is None:
            return
        self._map_tool = None
        self.mapSelectButton.setChecked(False)
        canvas = self.iface.mapCanvas()
        if restore:
            restore_map_tool(canvas, tool, self._previous_map_tool)
        self._previous_map_tool = None
        tool.deleteLater()
        self._update_geometry_status()
        self.distanceSpin.setEnabled(True)
        self.distanceUnitCombo.setEnabled(True)
        self._filter_objects()
        if show_form and not self._disposing:
            reveal(self)

    def _map_point_selected(self, point, tool):
        if tool is not self._map_tool:
            return
        try:
            reference = map_reference(self.iface.mapCanvas(), point, self._business_srid())
            self._map_reference = reference
            self._activate_distance()
            self._update_spatial_controls()
            self.statusLabel.setText(
                "Recherche autour du dernier point cliqué — la géométrie de la prestation est conservée.")
            self._filter_objects()
        except Exception:
            QgsMessageLog.logMessage(traceback.format_exc(), "gemapi-qgis", Qgis.Warning)
            self.statusLabel.setText("Le point cliqué ne peut pas servir de référence spatiale.")
        finally:
            reveal(self)

    def _reference_geometry(self):
        return self._map_reference if self._map_reference is not None else self.geometry

    def _activate_distance(self):
        # Filter only after the new reference and all related controls are ready.
        blocker = QSignalBlocker(self.nearbyOnly)
        self.nearbyOnly.setChecked(True)
        del blocker
        self._spatial_cache = None

    def _update_spatial_controls(self):
        reference = self._reference_geometry()
        present = reference is not None and not reference.isNull() and not reference.isEmpty()
        self.nearbyOnly.setEnabled(present)
        self.nearbyOnly.setToolTip(
            "Distance depuis le dernier point cliqué." if self._map_reference is not None
            else "Distance depuis la géométrie complète de la prestation.")
        if not present:
            blocker = QSignalBlocker(self.nearbyOnly)
            self.nearbyOnly.setChecked(False)
            del blocker

    def _canonical_layer(self, table):
        project = QgsProject.instance()
        try:
            database = _connection_info(project)
        except ValueError:
            return None
        for layer in project.mapLayers().values():
            if not layer.isValid() or layer.providerType() != "spatialite":
                continue
            source = QgsDataSourceUri(layer.source())
            if business_table(source) == table and source_path(source) == database:
                return layer
        return None

    @profiled("form.qgis.object_layer")
    def _object_layer(self, table):
        """Read the current SpatiaLite table, even if it is not in the project."""
        if self.session is not None and CACHE_ENABLED:
            return self.session.get(
                f"family.layer.{table}", lambda: self._create_object_layer(table), 0)
        if table in self._object_layers:
            return self._object_layers[table]
        layer = self._create_object_layer(table)
        self._object_layers[table] = layer
        return layer

    def _linked_object_layers(self, table):
        # A SpatiaLite geometry column can contain all six simple/multi types.
        # Read each dimension even when the project's visible layers are filtered.
        anchor = (self._canonical_layer("prestations_fiches") or self._canonical_layer("prestations_carte")
                  or self._canonical_layer("prestations"))
        if anchor is None:
            raise ValueError("Connexion SpatiaLite des prestations indisponible.")
        connection = source_path(QgsDataSourceUri(anchor.source()))
        available = {}
        for layer in QgsProject.instance().mapLayers().values():
            if not layer.isValid() or layer.providerType() != "spatialite":
                continue
            uri = QgsDataSourceUri(layer.source())
            if (business_table(uri) == table and
                    uri.geometryColumn().startswith("geom_") and source_path(uri) == connection):
                available[layer.subsetString(), layer.wkbType()] = layer
        layers = []
        for dimension, kind in enumerate((QgsWkbTypes.MultiPoint, QgsWkbTypes.MultiLineString,
                                          QgsWkbTypes.MultiPolygon)):
            if ("point", "line", "polygon")[dimension] not in ALLOWED_KINDS.get(table, ("point", "line", "polygon")):
                continue
            column = "geom_" + DIMENSIONS[dimension]
            subset = f"{column} IS NOT NULL"
            if (subset, kind) in available:
                layers.append(available[subset, kind])
                continue
            uri = QgsDataSourceUri(anchor.source())
            uri.setDataSource("", table, column, subset)
            uri.setSrid(str(self._business_srid()))
            uri.setWkbType(kind)
            layer = QgsVectorLayer(uri.uri(False), TARGETS[table].label, "spatialite")
            if not layer.isValid():
                raise ValueError(f"Couche {table} inaccessible.")
            layer.setReadOnly(True)
            layers.append(layer)
        return layers

    def _create_object_layer(self, table):
        existing = self._canonical_layer(table)
        # Hydrographic catalogues use private providers: a later map filter must
        # not truncate them either. Sections include only admissible records.
        if existing is not None and table not in ("cours_eau", "ah_sections") and not existing.subsetString():
            return existing
        anchor = (self._canonical_layer("prestations") or self._canonical_layer("prestations_fiches")
                  or self._canonical_layer("prestations_carte"))
        if not anchor:
            return None
        uri = QgsDataSourceUri(anchor.source())
        uri.setDataSource("", table, TARGETS[table].geometry, "")
        uri.setSrid(str(self._business_srid()))
        # A prestation project layer may be restricted to Point, LineString or
        # Polygon; do not carry that restriction into typed patrimonial tables.
        kind = {"ah_stockage": QgsWkbTypes.Polygon,
                "ah_ouvrage": QgsWkbTypes.LineString,
                "cours_eau": QgsWkbTypes.MultiLineString,
                # BEGIN GEMAPI
                "milieux_naturels": QgsWkbTypes.MultiPolygon,
                # END GEMAPI
                "digues": QgsWkbTypes.LineString,
                "ah_sections": QgsWkbTypes.LineString}.get(table)
        if kind is not None:
            uri.setWkbType(kind)
        layer = QgsVectorLayer(uri.uri(False), table, "spatialite")
        if not layer.isValid():
            raise ValueError(f"La table SpatiaLite {table} est inaccessible.")
        return layer

    def _load_types(self):
        try:
            def fetch():
                connection = self._connection()
                return (
                    tuple(connection.executeSql(
                        "SELECT id,libelle FROM prestations_categorie "
                        "ORDER BY ordre,libelle,id")),
                    tuple(connection.executeSql(
                        "SELECT id,libelle,categorie_id,actif "
                        "FROM types_prestations ORDER BY libelle,id")),
                )
            categories, types = (self.session.get("reference.type_hierarchy", fetch)
                                 if self.session is not None else fetch())
            self.typeCombo.set_reference(categories, types)
        except Exception:
            QgsMessageLog.logMessage(
                traceback.format_exc(), "gemapi-qgis", Qgis.Critical)
            self.statusLabel.setText("Référentiel des types et catégories indisponible.")

    def _load_locations(self):
        try:
            db = self._connection()
            for table, field, combo in (("positions", "position_id", self.positionCombo),
                                        ("cotes", "cote_id", self.coteCombo),
                                        ("rives", "rive_id", self.riveCombo)):
                rows = db.executeSql(f"SELECT id,libelle FROM {table} ORDER BY id != ?,libelle",
                                     (LOCATION_DEFAULTS[field],))
                for uid, label in rows:
                    combo.addItem(label, uid)
        except Exception:
            QgsMessageLog.logMessage(traceback.format_exc(), "gemapi-qgis", Qgis.Warning)
            self.statusLabel.setText("Référentiels de localisation indisponibles.")

    @profiled("form.reference")
    def _load_reference(self, table, combo, label_field):
        try:
            if self.session is not None and table == "prestataires":
                rows = self.session.get(
                    "reference.providers",
                    lambda: tuple(self._connection().executeSql(
                        "SELECT id,nom,actif FROM prestataires ORDER BY nom,id")))
                rows = (row[:2] for row in rows if row[2] in (True, 1, "t", "true"))
            else:
                query = (f"SELECT id,{label_field} FROM {table} "
                         f"WHERE actif ORDER BY {label_field},id")
                rows = (self.session.get(
                    f"reference.{table}", lambda: tuple(self._connection().executeSql(query)))
                    if self.session is not None else self._connection().executeSql(query))
            for uid, label in rows:
                combo.addItem(str(label), str(uid))
        except Exception:
            QgsMessageLog.logMessage(
                f"Référentiel {table} :\n{traceback.format_exc()}",
                "gemapi-qgis", Qgis.Critical)
            self.statusLabel.setText(f"Référentiel {table} indisponible.")

    @profiled("form.statuses")
    def _load_statuses(self):
        """Read the status reference through the prestation's database connection."""
        try:
            query = ("SELECT id, libelle FROM statuts_prestations "
                     "ORDER BY CASE code WHEN 'PLANIFIE' THEN 1 WHEN 'EN_COURS' THEN 2 "
                     "WHEN 'TERMINE' THEN 3 WHEN 'ANNULE' THEN 4 END")
            rows = (self.session.get(
                "reference.statuses", lambda: tuple(self._connection().executeSql(query)))
                if self.session is not None else self._connection().executeSql(query))
            for uid, label in rows:
                self.statutCombo.addItem(str(label), str(uid))
        except Exception:
            QgsMessageLog.logMessage(
                f"Référentiel des statuts :\n{traceback.format_exc()}",
                "gemapi-qgis", Qgis.Critical)
            self.statusLabel.setText("Référentiel des statuts indisponible.")

    @profiled("form.technicians")
    def _load_technicians(self):
        try:
            query = ("SELECT id,concat_ws(' ',prenom,nom),actif "
                     "FROM techniciens ORDER BY nom,prenom,id")
            rows = (self.session.get("reference.technicians",
                                     lambda: tuple(self._connection().executeSql(query)))
                    if self.session is not None else self._connection().executeSql(query))
            for uid, label, active in rows:
                if active in (True, 1, "t", "true"):
                    self.technicienCombo.addItem(str(label), str(uid))
        except Exception:
            QgsMessageLog.logMessage(
                f"Référentiel techniciens :\n{traceback.format_exc()}",
                "gemapi-qgis", Qgis.Critical)
            self.statusLabel.setText("Référentiel des techniciens indisponible.")

    @profiled("form.qgis.load_objects")
    def _load_objects(self, *_):
        self.objects = []
        self._spatial_cache = None

        def parent_names(table):
            layer = self._canonical_layer(table)
            if layer is not None:
                return {str(feature["id"]): str(feature["designation"])
                        for feature in layer.getFeatures()}
            rows = self._connection().executeSql(
                f"SELECT id,designation FROM {table}")
            return {str(uid): str(name) for uid, name in rows}

        try:
            ah_names = parent_names("ah")
        except Exception:
            ah_names = {}
            QgsMessageLog.logMessage(f"Noms des AH indisponibles :\n{traceback.format_exc()}",
                                     "gemapi-qgis", Qgis.Warning)
        try:
            courses = {uid: option.label for option in self._hydro_options() for uid in option.ids}
        except Exception:
            courses = {}
        self._section_labels = {}
        try:
            rows = self._connection().executeSql(
                f"SELECT o.id,{section_label_sql()} AS label FROM ah_sections o "
                "JOIN ah a ON a.id=o.ah_id LEFT JOIN cours_eau r ON r.id=a.cours_eau_id")
            self._section_labels = {str(uid): str(label) for uid, label in rows}
        except Exception:
            QgsMessageLog.logMessage("Libellés des cours d’eau AH indisponibles.", "gemapi-qgis", Qgis.Warning)
        self._location_details = {}
        self._linked_parents = {}
        failed = []
        for table in ("digues", "ah_sections", "cours_eau", "ah_stockage", "ah_ouvrage", "milieux_naturels", *LINKED_OBJECTS):
            try:
                family_objects = []
                if table == "cours_eau":
                    layer = self._object_layer(table)
                    if layer is None:
                        raise ValueError("Chargez prestations depuis SpatiaLite dans QGIS.")
                    for option in self._hydro_options():
                        for number, (uid, fid) in enumerate(zip(option.ids, option.fids), 1):
                            label = (f"{option.label} — tronçon {number}/{len(option.ids)}"
                                     if len(option.ids) > 1 else option.label)
                            family_objects.append((table, (uid,), label,
                                                   (fid,), option.search, layer))
                    self.objects.extend(family_objects)
                    _patrimony_trace(f"Chargement {table} : {len(family_objects)} objets")
                    continue
                if table in LINKED_OBJECTS:
                    self.objects.extend(self._read_linked_objects(table))
                    continue
                layer = self._object_layer(table)
                if layer is None:
                    raise ValueError(f"Couche {table} indisponible.")
                for feature in layer.getFeatures():
                    if table == "ah_sections":
                        object_id = str(feature["id"])
                        label = self._section_labels[object_id]
                        self._location_details[table, object_id] = (
                            '\nCours d’eau AH conforme. Son tracé peut servir d’emprise.'
                            + '\nUUID section : ' + object_id
                            + '\nUUID AH parent : ' + str(feature['ah_id']))
                    else:
                        object_id = str(feature["id"])
                        name = feature[TARGETS[table].name]
                        label = str(name) if name else "Objet sans désignation"
                        if table in ("ah_stockage", "ah_ouvrage"):
                            parent = str(feature['ah_id'])
                            self._location_details[table, object_id] = '\nObjet AH : ' + label
                            name = ah_names.get(parent, 'AH')
                            kind = 'Zone de stockage AH' if table == 'ah_stockage' else 'Ouvrage AH'
                            label = f"{name} — {kind} : {label}"
                    family_objects.append((table, (object_id,), label,
                                           (feature.id(),), search_key(label), layer))
                self.objects.extend(family_objects)
                _patrimony_trace(f"Chargement {table} : {len(family_objects)} objets")
            except Exception:
                failed.append(table)
                _patrimony_trace(f"Chargement {table} : échec")
                QgsMessageLog.logMessage(
                    f"Sélecteur patrimonial {table} :\n{traceback.format_exc()}",
                    "gemapi-qgis", Qgis.Critical)
        self._object_load_failures = tuple(failed)
        self.searchEdit.setPlaceholderText("Rechercher un objet patrimonial")
        self._filter_objects()

    def _read_linked_objects(self, table):
        rows = self._connection().executeSql(parent_query(table))
        parents = {(table, str(uid)): (kind, str(parent_id), name) for uid, kind, parent_id, name in rows}
        labels = dict(self._connection().executeSql(
            f"SELECT objet_id,designation FROM v_objets_patrimoine WHERE famille='{table}'"))
        objects = []
        for layer in self._linked_object_layers(table):
            for feature in layer.getFeatures():
                uid = str(feature["id"])
                name = parents[table, uid][2]
                label = f"{TARGETS[table].label} : {labels[uid]}"
                if name:
                    label = f"{name} — {label}"
                objects.append((table, (uid,), label, (feature.id(),), search_key(label), layer))
        # Les fiches sans géométrie restent accessibles dans le sélecteur.
        for uid, designation in self._connection().executeSql(
                f"SELECT id,designation FROM {table} WHERE geometry IS NULL"):
            label = f"{TARGETS[table].label} : {labels[uid]} (sans géométrie)"
            objects.append((table, (str(uid),), label, (), search_key(label), None))
        self._linked_parents.update(parents)
        return objects

    def refresh_linked_objects(self, table):
        """Actualiser les libellés sans perdre le brouillon de prestation en cours."""
        self._spatial_cache = None
        self._linked_parents = {k: v for k, v in self._linked_parents.items() if k[0] != table}
        objects = self._read_linked_objects(table)
        self.objects = [obj for obj in self.objects if obj[0] != table] + objects
        self._object_load_failures = tuple(f for f in self._object_load_failures if f != table)
        labels = {ids[0]: label for _, ids, label, *_ in objects}
        for index in range(self.selectedList.count()):
            item = self.selectedList.item(index)
            family, ids, old_label, full = item.data(Qt.UserRole)
            if family == table:
                label = labels.get(ids[0], old_label.removesuffix(" (objet supprimé)") + " (objet supprimé)")
                item.setData(Qt.UserRole, (family, ids, label, full))
                item.setText(self._selected_text(family, label, ids, full))
        self._filter_objects()
        self._update_geometry_status()

    def _hydro_options(self):
        def read_hydro():
            layer = self._object_layer("cours_eau")
            if layer is None:
                return ()
            return tuple(build_options(layer.getFeatures()))
        return (self.session.get("family.hydro_catalogue", read_hydro, 0)
                if self.session is not None else read_hydro())

    @profiled("form.qt.filter_objects")
    def _filter_objects(self, *_):
        self.objectList.clear()
        query = search_key(self.searchEdit.text())
        reference = self._reference_geometry()
        has_reference = (reference is not None and not reference.isNull()
                         and not reference.isEmpty() and reference.isGeosValid())
        filtering = self.nearbyOnly.isChecked() and has_reference
        if self._object_load_failures:
            self.statusLabel.setText(
                "Lecture patrimoniale incomplète : " +
                ", ".join(self._object_load_failures) + ".")
        elif self.nearbyOnly.isChecked() and not filtering:
            self.statusLabel.setText("Aucune référence spatiale valide : le filtre de distance ne peut pas être appliqué")
        elif self.statusLabel.text().startswith(("Aucune référence spatiale valide :",
                                                "Recherche spatiale indisponible :")):
            self.statusLabel.clear()
        distance = self.distanceSpin.value() * (self.distanceUnitCombo.currentData() or 1)
        spatial = self._spatial_candidates(distance) if has_reference else None
        allowed = spatial if filtering else None
        active = {table for table, _ in self._associations()}
        seen = set()
        for table, object_ids, label, fids, search, layer in self.objects:
            if active and table not in active:
                continue
            if query not in search:
                continue
            selected_ids, selected_fids = object_ids, fids
            if allowed is not None:
                kept = [(uid, fid) for uid, fid in zip(object_ids, fids)
                        if uid in allowed[table]]
                if not kept:
                    continue
                selected_ids, selected_fids = tuple(uid for uid, _ in kept), tuple(fid for _, fid in kept)
            key = (table, selected_ids)
            if key in seen:
                continue
            seen.add(key)
            shown_label = (label + f" — {len(selected_ids)} tronçon(s) proposé(s)"
                           if table == "cours_eau" and len(selected_ids) < len(object_ids)
                           else label)
            item = QListWidgetItem(shown_label, self.objectList)
            # The unadorned label travels with the selected UUIDs. Spatial AH
            # context must not become a retained/recorded AH association.
            item.setData(Qt.UserRole, (table, selected_ids, label, selected_fids, layer))
            details = self._location_details.get((table, selected_ids[0]), '')
            item.setToolTip(shown_label + details + '\nProposition à sélectionner explicitement ; '
                            'le contexte spatial ne constitue pas un rattachement enregistré.')
        if spatial is not None:
            _patrimony_trace(
                f"Affichage : {sum(map(len, spatial.values()))} candidats retenus, "
                f"{self.objectList.count()} lignes affichées")
            inconsistent = [(table, uid) for table, uid in self._associations()
                            if table in ("cours_eau", "digues", "ah_sections") and uid not in spatial[table]]
            self.selectedLabel.setText(
                "Rattachement patrimonial (obligatoire) — à vérifier" if inconsistent
                else "Rattachement patrimonial (obligatoire)")
            self.selectedLabel.setToolTip(
                "Vérifiez la cohérence du rattachement avec la nouvelle géométrie."
                if inconsistent else "")
        else:
            self.spatialWarning.hide()
            self.selectedLabel.setText("Rattachement patrimonial (obligatoire)")
            self.selectedLabel.setToolTip("")
        self._update_association_actions()

    def _update_association_actions(self):
        self._update_close_label()
        selected = self.objectList.selectedItems()
        categories = {item.data(Qt.UserRole)[0] for item in selected}
        active = {table for table, _ in self._associations()}
        can_add = bool(selected) and len(categories) == 1 and (not active or categories == active)
        if can_add:
            can_add = len(selected) == 1 and not active
        self.addButton.setEnabled(self.mode != "view" and can_add)
        self.locateButton.setEnabled(bool(selected and selected[0].data(Qt.UserRole)[3]))
        self.removeButton.setEnabled(self.mode != "view" and
                                     bool(self.selectedList.selectedItems()))

    @profiled("form.spatialite.spatial_candidates")
    def _spatial_candidates(self, distance):
        reference = self._reference_geometry()
        key = (reference.asWkt(17), distance)
        if self._spatial_cache is not None and self._spatial_cache[0] == key:
            self.spatialWarning.setVisible(bool(self.spatialWarning.text()))
            return self._spatial_cache[1]
        try:
            rows = self._connection().executeSql(candidate_query(key[0], distance))
            _patrimony_trace(f"Distance spatiale : {len(rows)} candidats SQL pour {distance:g} m"
                             if rows else f"Aucun résultat SQL pour {distance:g} m")
            allowed, _ = resolve_candidates(reference, rows)
            conflict = False
            # Intersections can also establish multiple plausible carriers.
            # A site and its children count as one carrier for spatial ambiguity.
            carriers = set()
            for family, ids, _, fids, _, layer in self.objects:
                for oid, fid in zip(ids, fids):
                    if oid not in allowed[family]:
                        continue
                    feature = layer.getFeature(fid)
                    if feature.hasGeometry() and reference.intersects(feature.geometry()):
                        if family in LINKED_OBJECTS:
                            kind, parent_id, _ = self._linked_parents[family, oid]
                            carriers.add((kind, parent_id) if kind else (family, oid))
                        else:
                            carriers.add(("milieu_naturel" if family == "milieux_naturels" else family, oid))
            conflict |= len(carriers)>1
            self.spatialWarning.setText(
                "La référence de recherche peut concerner plusieurs objets patrimoniaux, mais un seul "
                "rattachement est autorisé et sera pris en compte dans les rapports. "
                "Créez des prestations distinctes si nécessaire." if conflict else "")
            self.spatialWarning.setVisible(conflict)
            self._spatial_cache = key, allowed
            return allowed
        except Exception:
            self._spatial_cache = None
            self.spatialWarning.hide()
            QgsMessageLog.logMessage(
                f"Résolution spatiale :\n{traceback.format_exc()}",
                "gemapi-qgis", Qgis.Warning)
            self.statusLabel.setText(
                "Recherche spatiale indisponible : vérifiez la connexion et réessayez.")
            return None

    def _selected_text(self, table, label, selected_ids, full_ids):
        category = dict((table_key, title) for title, table_key in CATEGORIES)[table]
        partial = (f" — partiel {len(selected_ids)}/{len(full_ids)}"
                   if len(selected_ids) < len(full_ids) else "")
        return f"{category} — {label}{partial}"

    def _add_selection(self, table, full_ids, label):
        # Explicit selection upgrades a partial group to all current UUIDs.
        wanted = set(full_ids)
        for index in reversed(range(self.selectedList.count())):
            item = self.selectedList.item(index)
            old_table, selected_ids, old_label, old_full = item.data(Qt.UserRole)
            if old_table != table or not wanted.intersection(selected_ids):
                continue
            remaining = tuple(uid for uid in selected_ids if uid not in wanted)
            if not remaining:
                self.selectedList.takeItem(index)
            else:
                item.setData(Qt.UserRole, (old_table, remaining, old_label, old_full))
                item.setText(self._selected_text(old_table, old_label, remaining, old_full))
                item.setToolTip(item.text())
        selected = QListWidgetItem(self._selected_text(table, label, full_ids, full_ids),
                                   self.selectedList)
        selected.setData(Qt.UserRole, (table, full_ids, label, full_ids))
        selected.setToolTip(selected.text() + self._location_details.get((table, full_ids[0]), ''))

    def _update_position_state(self):
        families = {table for table, _ in self._associations()}
        eligible = families == {"cours_eau"}
        self.riveLabel.setVisible(eligible)
        self.riveCombo.setVisible(eligible)
        if not eligible:
            self.riveCombo.setCurrentIndex(self.riveCombo.findData(LOCATION_DEFAULTS["rive_id"]))

    @profiled("form.qt.add_objects")
    def _add_objects(self, *_):
        chosen = self.objectList.selectedItems()
        if chosen and (len(chosen) > 1 or self._associations()):
            self.statusLabel.setText(
                "Une prestation doit avoir un seul rattachement patrimonial. "
                "Retirez le rattachement actuel pour le remplacer.")
            return
        for item in chosen:
            table, object_ids, label, _, _ = item.data(Qt.UserRole)
            existing = self._associations()
            if any(family != table for family, _ in existing):
                self.statusLabel.setText(
                    "Retirez d'abord les rattachements de l'autre catégorie patrimoniale.")
                return
            self._add_selection(table, tuple(object_ids), label)
        self._update_position_state()
        self._update_geometry_status()
        self._filter_objects()
        self._update_save_state()

    # BEGIN GEMAPI
    @profiled("form.load_existing")
    def load_draft(self, values, associations):
        """Prefill a new, verified assistant draft. This method performs only reads."""
        from .assistant import ALLOWED_FAMILIES, REFERENCES, load_catalog

        if self.mode != "create" or self._snapshot() != self._saved_snapshot:
            raise ValueError("Le brouillon exige un formulaire de création neuf.")
        values, associations = validate(values, associations, None)
        if len(associations) != 1 or associations[0][0] not in ALLOWED_FAMILIES:
            raise ValueError("Rattachement hors périmètre de l’assistant IA.")
        family, uid = associations[0]
        catalog = load_catalog(self._connection(), family)
        combos = {"type_prestation": self.typeCombo, "prestataire": self.prestataireCombo,
                  "statut": self.statutCombo, "technicien": self.technicienCombo}
        for field, column in REFERENCES.items():
            if (values[column] not in {row[0] for row in catalog[field]}
                    or combos[field].findData(values[column]) < 0):
                raise ValueError("Référence absente ou inactive : " + field + ".")
        if uid not in {row[0] for row in catalog["patrimoine"]}:
            raise ValueError("L'objet patrimonial n'existe plus ou n'est pas accessible.")
        obj = next((obj for obj in self.objects if obj[0] == family and obj[1] == (uid,)), None)
        if obj is None:
            raise ValueError("Objet indisponible dans le sélecteur standard. Vérifiez les couches du projet QGIS.")
        dates = [QDate.fromString(values[key], "yyyy-MM-dd") for key in ("date_debut", "date_fin")]
        if any(not day.isValid() or day <= self._empty_date or day > self.finDate.maximumDate() for day in dates):
            raise ValueError("Date hors de la plage du formulaire standard.")
        self._reset()
        self._set_editable(True)
        self._assistant_draft = True
        self.setWindowTitle("Assistant IA — vérifier la prestation avant enregistrement")
        for field, column in REFERENCES.items():
            combos[field].setCurrentIndex(combos[field].findData(values[column]))
        self.intituleEdit.setText(values["designation"])
        self.descriptionEdit.setPlainText(values["description"])
        self.quantiteEdit.setText(values["quantite"])
        self.uniteEdit.setText(values["unite"])
        self.debutDate.setDate(dates[0])
        self.finDate.setDate(dates[1])
        self._geometry_srid = None
        self.geometry = None
        self._add_selection(family, (uid,), obj[2])
        self._update_position_state()
        self._filter_objects()
        self._update_geometry_status()
        self.statusLabel.setText("Brouillon IA prérempli, non enregistré. Vérifiez les champs puis cliquez sur Enregistrer.")

    # END GEMAPI
    def _new_draft(self):
        try:
            self.draft = LinkDraft(self._connection())
            self._draft_scope = self.session.scope_generation if self.session else None
        except (ValueError, sqlite3.Error):
            self.draft = None
            self.statusLabel.setText("Sources indisponibles. Rouvrez la fiche depuis le projet actif.")

    def select_principal(self, parent):
        table, uid = parent
        label = next((title for family, ids, title, *_ in self.objects
                      if family == table and ids == (uid,)), None)
        if label is None:
            raise ValueError("Ce patrimoine est indisponible dans le projet.")
        self.selectedList.clear()
        self._add_selection(table, (uid,), label)
        self._update_position_state()
        self._filter_objects()
        self._update_geometry_status()

    def preselect_disorder(self, uid, parent):
        labels = dict(candidates(self._connection(), include_archived=True, ids=[uid]))
        if uid not in labels:
            raise ValueError("Le désordre n’existe plus.")
        if parent and any(f == parent[0] and ids == (parent[1],) for f, ids, *_ in self.objects):
            self.select_principal(parent)
        self.sources.apply({('desordres', uid): labels[uid]})

    def open_source(self, family, uid):
        from .feature_details import open_object
        layer = self._canonical_layer("prestations_fiches")
        if not layer or not open_object(self, family, uid, self._dialogs, anchor=layer):
            self.statusLabel.setText("Source indisponible dans les couches du projet.")

    def links_changed(self, previous_mode):
        self._update_close_label()
        draft = self.draft
        panel = self.sources
        draft.selected = set(panel.selected)
        draft.contributors = panel.contributors.copy()
        draft.replacement = {panel.PARENT: "parent", panel.DRAWING: "drawing", panel.LINKED: "associations"}[panel.mode]
        self._associated_capture = panel.mode == panel.LINKED
        if previous_mode != panel.mode:
            if previous_mode == panel.DRAWING:
                self._saved_drawing = self.geometry, self.geometry_kind, self._geometry_srid
            self.geometry = self.geometry_kind = self._geometry_srid = None
            if panel.mode == panel.DRAWING:
                self.geometry, self.geometry_kind, self._geometry_srid = self._saved_drawing
        if self._associated_capture:
            self.geometry = self.geometry_kind = None
            self._stored_capture = None
        self._update_geometry_status()
        self._filter_objects()

    def _load_capture(self, row):
        self.geometry = QgsGeometry()
        self.geometry.fromWkb(bytes(row[0]))
        self.geometry_kind = {QgsWkbTypes.PointGeometry: "point", QgsWkbTypes.LineGeometry: "line",
                              QgsWkbTypes.PolygonGeometry: "polygon"}.get(self.geometry.type())
        self.sources.show_geometry(row)

    def _check_sources(self, connection):
        if not self.draft:
            raise ValueError("Rouvrez la fiche pour actualiser les sources.")
        if self.session is not None:
            check_linked_write(self.session, connection)
            if self.session.scope_generation != self._draft_scope:
                raise ValueError("La connexion a changé. Rouvrez la fiche.")
        if not self.sources.ready():
            raise ValueError("Complétez la sélection ou choisissez la nouvelle emprise.")
        if self._capture is not None or self._geometry_building:
            raise ValueError("Terminez d’abord le dessin.")

    def preview_capture(self):
        self.sources.clear_preview()
        if self.mode == 'create':
            self._save(preview=True)
        elif self.mode == 'edit':
            self._save_edit(preview=True)

    def _show_preview(self, preview):
        self.sources.show_geometry(preview.row)
        self.statusLabel.setText("Aperçu calculé sans enregistrement. Les photos seront traitées à la validation.")

    @profiled("form.load_existing")
    def load_existing(self, connection, prestation_id):
        """Replace form state with a single persisted prestation and its links."""
        if self.session is not None:
            connection = self.session.connection()
        with measure("form.load_existing.sql"):
            row, links = load_prestation(connection, prestation_id)
        with measure("form.qt.fields"):
            self._reset()
            self.current_prestation_id = str(row[0])
            valid, = connection.execute('SELECT valid FROM prestations WHERE id=?', (row[0],)).fetchone()
            self.validCheck.setChecked(bool(valid))
            self._associated_capture = row[22] == 'ASSOCIATIONS'
            self._loaded_version = str(row[14])
            self.geometryStatusLabel.setToolTip(f"Mode {row[22]} · {row[19] or 'Héritage dynamique'}")
            self._edit_connection = connection
            self._edit_scope_generation = (self.session.scope_generation
                                           if self.session is not None else None)
            self._edit_saved = False
            self.intituleEdit.setText(str(row[1] or ""))
            for combo, uid, label in ((self.typeCombo, row[2], row[11]),
                                      (self.prestataireCombo, row[3], row[12]),
                                      (self.statutCombo, row[4], row[13]),
                                      (self.technicienCombo, row[15], row[16])):
                if uid:
                    index = combo.findData(str(uid))
                    if index < 0:
                        combo.addItem(str(label or "Référence inactive"), str(uid))
                        index = combo.count() - 1
                    combo.setCurrentIndex(index)
            for widget, value in ((self.quantiteEdit, row[7]),
                                  (self.uniteEdit, row[8])):
                widget.setText(str(value or ""))
            for widget, value in ((self.debutDate, row[5]), (self.finDate, row[6])):
                widget.setDate(QDate.fromString(str(value)[:10], "yyyy-MM-dd")
                               if value else self._empty_date)
            self.descriptionEdit.setPlainText(str(row[9] or ""))
            self.photos.load(connection, 'prestations', self.current_prestation_id)
            self.draft = LinkDraft(connection, self.current_prestation_id)
            self._draft_scope = self._edit_scope_generation
            selected = {}
            ids = [uid for family, uid in self.draft.initial if family == 'desordres']
            if ids:
                selected.update({('desordres', uid): name for uid, name in
                                 candidates(connection, include_archived=True, ids=ids)})
            if len(ids) < len(self.draft.initial):
                choices = component_choices(connection, tuple(links[0][:2]), self.draft.initial)
                selected.update({key: choices[key] for key in self.draft.initial if key[0] != 'desordres'})
            if selected.keys() != self.draft.initial.keys():
                raise ValueError("Un objet associé est indisponible. Rechargez la prestation.")
            mode = (self.sources.LINKED if self._associated_capture else
                    self.sources.DRAWING if row[22] == 'PROPRE' else self.sources.PARENT)
            if mode == self.sources.PARENT:
                self._inherited_from = tuple(links[0][:2])
            self.sources.load(selected, mode, self.draft.initial_contributors)
        with measure("form.qgis.wkt_parse"):
            if self._associated_capture:
                self._geometry_srid = installed_srid(connection)
                self._stored_capture = connection.execute(
                    "SELECT AsBinary(geom),type_geometrie,nombre_points,longueur_m,surface_m2 "
                    "FROM prestations_carte WHERE id=?", (self.current_prestation_id,)).fetchone()
                self._load_capture(self._stored_capture)
            elif row[10] and mode == self.sources.DRAWING:
                self._geometry_srid = installed_srid(connection)
                self.geometry = QgsGeometry.fromWkt(str(row[10]))
                kind = self.geometry.wkbType()
                geom_type = QgsWkbTypes.geometryType(kind)
                self.geometry_kind = {QgsWkbTypes.PointGeometry: "point",
                                      QgsWkbTypes.LineGeometry: "line",
                                      QgsWkbTypes.PolygonGeometry: "polygon"}.get(geom_type)
        self._update_geometry_status()
        labels = {table: label for label, table in CATEGORIES}
        with measure("form.qgis.hydro_grouping"):
            hydro_options = (self._hydro_options()
                             if any(str(table) == "cours_eau" for table, _, _ in links)
                             else ())
        option_by_id = {uid: option for option in hydro_options for uid in option.ids}
        hydro_links = {}
        object_labels = {(table, uid): label for table, ids, label, _, _, _ in self.objects
                         if table in ('digues', 'ah_stockage', 'ah_ouvrage', 'ah_sections', *LINKED_OBJECTS) for uid in ids}
        for table, object_id, label in links:
            table, object_id = str(table), str(object_id)
            if table not in labels:
                raise ValueError("Famille patrimoniale inconnue dans la base.")
            if table == "cours_eau" and object_id in option_by_id:
                option = option_by_id[object_id]
                hydro_links.setdefault(option.ids, (option, set()))[1].add(object_id)
                continue
            full_ids = (object_id,)
            label = object_labels.get((table, object_id), label)
            item = QListWidgetItem(self._selected_text(table, str(label), full_ids, full_ids),
                                   self.selectedList)
            item.setData(Qt.UserRole, (table, full_ids, str(label), full_ids))
            item.setToolTip(item.text() + self._location_details.get((table, object_id), ''))
        for full_ids, (option, selected) in hydro_links.items():
            selected_ids = tuple(uid for uid in full_ids if uid in selected)
            item = QListWidgetItem(self._selected_text("cours_eau", option.label,
                                                       selected_ids, full_ids), self.selectedList)
            item.setData(Qt.UserRole, ("cours_eau", selected_ids, option.label, full_ids))
            item.setToolTip(item.text())
        self.selectedLabel.setText("Rattachement patrimonial (obligatoire)")
        self.selectedLabel.setToolTip("")
        self.coteCombo.setCurrentIndex(self.coteCombo.findData(row[21]))
        self.positionCombo.setCurrentIndex(
            max(0, self.positionCombo.findData(str(row[17] or LOCATION_DEFAULTS["position_id"]))))
        self.riveCombo.setCurrentIndex(
            max(0, self.riveCombo.findData(str(row[18] or LOCATION_DEFAULTS["rive_id"]))))
        self._update_position_state()
        self._update_geometry_status()
        self._saved_snapshot = self._snapshot()
        self._set_editable(self.mode != "view")
        self._filter_objects()
        self._update_association_actions()

    @profiled("form.reload")
    def _reload_existing(self, *_):
        if self.mode != "edit" or not self.current_prestation_id:
            return
        if not self._confirm_abandon():
            return
        try:
            if self.session is not None:
                self.session.connection()
                if self.session.scope_generation != self._edit_scope_generation:
                    raise ValueError("La connexion SpatiaLite a changé.")
                self.session.invalidate_family("cours_eau")
            self.load_existing(self._edit_connection, self.current_prestation_id)
            self._load_objects()
        except Exception:
            QgsMessageLog.logMessage(
                f"Rechargement de la prestation :\n{traceback.format_exc()}",
                "gemapi-qgis", Qgis.Critical)
            self.statusLabel.setText(
                "Impossible de recharger la fiche. Vérifiez l’accès à la base locale.")
        else:
            self.statusLabel.setText("Fiche rechargée depuis SpatiaLite.")

    def _remove_objects(self):
        if not self.selectedList.selectedItems():
            return
        if self.sources.components:
            if not self.sources.confirm_removal("Changer de patrimoine principal retirera ces liens."):
                return
            self.sources.remove_components()
        for item in self.selectedList.selectedItems():
            self.selectedList.takeItem(self.selectedList.row(item))
        self._update_position_state()
        self._update_geometry_status()
        self._filter_objects()
        self._update_save_state()

    @profiled("form.qgis.locate")
    def _locate(self, *_):
        selected = self.objectList.selectedItems()
        if not selected:
            return
        table, _, _, fids, layer = selected[0].data(Qt.UserRole)
        if not layer:
            return
        self.iface.mapCanvas().zoomToFeatureIds(layer, list(fids))

    def _values(self):
        return {
            "designation": self.intituleEdit.text(),
            "type_prestation_id": self.typeCombo.currentData() or "",
            "prestataire_id": self.prestataireCombo.currentData() or "",
            "statut_id": self.statutCombo.currentData() or "",
            "technicien_id": self.technicienCombo.currentData() or "",
            "date_debut": self.debutDate.date().toString("yyyy-MM-dd") if self.debutDate.date() != self._empty_date else "",
            "date_fin": self.finDate.date().toString("yyyy-MM-dd") if self.finDate.date() != self._empty_date else "",
            "quantite": self.quantiteEdit.text(),
            "unite": self.uniteEdit.text(),
            "description": self.descriptionEdit.toPlainText(),
            "position_id": self.positionCombo.currentData(),
            "cote_id": self.coteCombo.currentData(),
            "rive_id": self.riveCombo.currentData(),
            "valid": int(self.validCheck.isChecked()),
        }

    def _associations(self):
        seen = set()
        result = []
        for index in range(self.selectedList.count()):
            table, selected_ids, _, _ = self.selectedList.item(index).data(Qt.UserRole)
            for uid in selected_ids:
                key = (table, uid)
                if key not in seen:
                    seen.add(key)
                    result.append(key)
        return result

    def _snapshot(self):
        geometry_wkt = self._geometry_wkt_for_save()
        return (self._values(), tuple(self._associations()), geometry_wkt,
                repr(self.photos.edits()), frozenset(self.sources.selected),
                self.sources.mode, frozenset(self.sources.contributors))

    def _geometry_wkt_for_save(self):
        geometry = self.geometry
        if geometry is None or self.sources.mode != self.sources.DRAWING:
            return None
        return geometry.asWkt(17)

    @profiled("form.connection")
    def _connection(self):
        if self.session is not None:
            return self.session.connection()
        return connection_from_project()

    def _business_srid(self):
        def detect():
            return installed_srid(self._connection())
        return self.session.get("schema.srid", detect) if self.session is not None else detect()

    def _check_spatial_attachment(self, associations, geometry_wkt, connection=None):
        if len(associations) != 1:
            raise ValueError("Exactement un rattachement patrimonial est obligatoire.")
        # Le choix explicite de l’UUID est conservé. Une association descriptive
        # à un cours d’eau ne crée aucune priorité ou contrainte géométrique.

    @profiled("form.save")
    def _save(self, *_, preview=False):
        if self._save_completed or self._retired:
            return
        if self.mode == "edit":
            self._save_edit(preview=preview)
            return
        if self.mode != "create":
            return
        try:
            if self._geometry_error():
                raise ValueError(self._geometry_error())
            if self._geometry_building:
                raise ValueError("Terminez la construction de la géométrie avant d'enregistrer.")
            geometry_wkt = self._geometry_wkt_for_save()
            values, associations = validate(self._values(), self._associations(), geometry_wkt)
            connection = self._connection()
        except ValueError as error:
            self.statusLabel.setText(str(error))
            return
        except Exception:
            self.statusLabel.setText("Connexion SpatiaLite indisponible dans QGIS.")
            return
        try:
            self._check_sources(connection)
            photos = () if preview else self.photos.values()
            root = project_root() if photos else None
            if photos and root is None:
                raise ValueError('Enregistrez le projet avant d’importer des photographies.')
            uid = insert_prestation(connection, values, associations, geometry_wkt,
                                    photos=photos, media_root=root, draft=self.draft, preview=preview,
                                    valid=self.validCheck.isChecked(),
                                    srid=self._geometry_srid,
                                    check_attachment=lambda links, wkt: self._check_spatial_attachment(
                                        links, wkt, connection))
        except CapturePreview as result:
            return self._show_preview(result)
        except ValueError as error:
            self.statusLabel.setText(str(error))
            return
        except OSError:
            self.statusLabel.setText("Import des photographies impossible. Vérifiez les fichiers et le dossier du projet.")
            return
        except Exception as error:
            # Provider errors can contain a connection URI; do not show credentials.
            QgsMessageLog.logMessage(
                f"Création de prestation :\n{traceback.format_exc()}",
                "gemapi-qgis", Qgis.Critical)
            self.statusLabel.setText(database_error_message(error))
            return
        self._complete_save(uid, connection, self._associations(), "Prestation enregistrée.")

    @profiled("form.save_edit")
    def _save_edit(self, *, preview=False):
        if self._save_completed:
            return
        if not self.current_prestation_id or not self._edit_connection:
            self.statusLabel.setText("Aucune prestation chargée pour l'édition.")
            return
        if self.session is not None:
            try:
                current_connection = self.session.connection()
            except Exception:
                self.statusLabel.setText("Connexion SpatiaLite indisponible ; rechargez la gestion.")
                return
            if (self.session.scope_generation != self._edit_scope_generation or
                    current_connection is not self._edit_connection):
                self.statusLabel.setText("La connexion SpatiaLite a changé ; rouvrez la fiche.")
                return
        try:
            if self._geometry_error():
                raise ValueError(self._geometry_error())
            if self._geometry_building:
                raise ValueError("Terminez la construction de la géométrie avant d'enregistrer.")
            geometry_wkt = self._geometry_wkt_for_save()
            self._check_sources(self._edit_connection)
            previous_values, previous_links, previous_geometry = self._saved_snapshot[:3]
            edits = None if preview else self.photos.edits()
            root = project_root() if edits else None
            if edits and root is None and any('source' in item for item in edits[1]):
                raise ValueError('Enregistrez le projet avant d’importer des photographies.')
            changed = update_prestation(
                self._edit_connection, self.current_prestation_id, self._loaded_version,
                previous_values, self._values(), previous_links, self._associations(),
                previous_geometry, geometry_wkt, srid=self._geometry_srid, photo_edits=edits, media_root=root,
                draft=self.draft, preview=preview,
                check_attachment=lambda links, wkt: self._check_spatial_attachment(
                    links, wkt, self._edit_connection))
        except ConflitAssociations as error:
            self.statusLabel.setText(str(error))
            return
        except Conflit:
            self.statusLabel.setText(
                "Cette prestation ou son rattachement a changé depuis l’ouverture. Rechargez la fiche.")
            return
        except PrestationAbsente:
            self.statusLabel.setText("Cette prestation n’existe plus. Revenez à la recherche.")
            return
        except CapturePreview as result:
            return self._show_preview(result)
        except ValueError as error:
            self.statusLabel.setText(str(error))
            return
        except OSError:
            self.statusLabel.setText("Import des photographies impossible. Vérifiez les fichiers et le dossier du projet.")
            return
        except Exception as error:
            QgsMessageLog.logMessage(f"Modification de prestation :\n{traceback.format_exc()}",
                                     "gemapi-qgis", Qgis.Critical)
            self.statusLabel.setText(database_error_message(error))
            return
        if not changed:
            self.statusLabel.setText("Aucune modification à enregistrer.")
            return
        changed_links = set(previous_links) | set(self._associations())
        self._edit_saved = True
        self._complete_save(self.current_prestation_id, self._edit_connection, changed_links,
                            "Modifications enregistrées.")

    def _complete_save(self, uid, connection, associations, message):
        """Keep this form and the plugin alive; only saved prestation data is invalidated."""
        if self.session is not None:
            self.session.invalidate_prestations()
        self.saved_prestation_id = uid
        self._saved_scope_generation = self.session.scope_generation if self.session is not None else None
        self._save_completed = True
        self._saved_snapshot = self._snapshot()
        self._update_close_label()
        try:
            refreshed = self._refresh_layers(associations)
        except Exception:
            refreshed = False
        warning = "" if refreshed else " Certaines couches doivent être actualisées manuellement."
        self._edit_refresh_warning = warning
        if warning and hasattr(self.iface, "messageBar"):
            self.iface.messageBar().pushMessage("gemapi-qgis", message + warning, level=Qgis.Warning, duration=10)
        self._stop_map_selection(show_form=False)
        self._update_save_state()
        self.statusLabel.setText(message + warning)
        self.hide()
        self.saved.emit(uid)
        if self.mode == 'create':
            focus_prestation(self.iface, connection, uid)

    @profiled("form.qgis.refresh_layers")
    def _refresh_layers(self, associations=None):
        names = {"photos", "prestations", "prestations_fiches", "prestations_carte",
                 "prestations__ah", "prestations__milieux_naturels"}
        links = associations if associations is not None else self._associations()
        names.update(table for table, _ in links)
        names.update(LINKS[table][0] for table, _ in links)
        anchor = (self._canonical_layer("prestations") or self._canonical_layer("prestations_fiches")
                  or self._canonical_layer("prestations_carte"))
        if anchor is None:
            return False
        connection_info = source_path(QgsDataSourceUri(anchor.source()))
        refreshed = True
        for layer in QgsProject.instance().mapLayers().values():
            if not layer.isValid() or layer.providerType() != "spatialite":
                continue
            uri = QgsDataSourceUri(layer.source())
            if (business_table(uri) not in names or
                    source_path(uri) != connection_info):
                continue
            try:
                refreshed = reload_saved_layer(layer) and refreshed
            except Exception:
                refreshed = False
        return refreshed

    def _default_intervention(self):
        today = QDate.currentDate() if self.mode == "create" else self._empty_date
        self.debutDate.setDate(today)
        self.finDate.setDate(today)
        index = 0
        if self.mode == "create":
            try:
                path = _connection_info(QgsProject.instance())
                index = max(0, self.technicienCombo.findData(local_author(path)))
            except ValueError:
                pass
        self.technicienCombo.setCurrentIndex(index)

    def _reset(self):
        self._associated_capture = False
        # BEGIN GEMAPI
        self._assistant_draft = False
        # END GEMAPI
        self._edit_saved = False
        self._edit_refresh_warning = ""
        self._save_completed = False
        self.saved_prestation_id = None
        self._saved_scope_generation = None
        self._stop_map_selection(show_form=False)
        self._geometry_srid = None
        self.geometry = None
        self.geometry_kind = None
        self._map_reference = None
        self._spatial_cache = None
        self.current_prestation_id = None
        self._loaded_version = None
        self._edit_connection = None
        self._edit_scope_generation = None
        for edit in (self.intituleEdit, self.quantiteEdit,
                     self.uniteEdit, self.searchEdit):
            edit.clear()
        self.descriptionEdit.clear()
        self.validCheck.setChecked(True)
        self.photos.load()
        self.geometryStatusLabel.setToolTip("")
        self._stored_capture = None
        self._inherited_from = None
        self._saved_drawing = (None, None, None)
        self.draft = None
        self.sources.load({})
        if self.mode == "create":
            self._new_draft()
        self.typeCombo.setCurrentIndex(0)
        self.prestataireCombo.setCurrentIndex(0)
        self.statutCombo.setCurrentIndex(0)
        self._default_intervention()
        self.selectedList.clear()
        self.coteCombo.setCurrentIndex(0)
        self.positionCombo.setCurrentIndex(0)
        self.riveCombo.setCurrentIndex(0)
        self._update_position_state()
        self.selectedLabel.setText("Rattachement patrimonial (obligatoire)")
        self.selectedLabel.setToolTip("")
        self.nearbyOnly.setChecked(False)
        self.distanceSpin.setValue(500)
        self.distanceUnitCombo.setCurrentIndex(0)
        self._geometry_srid = None
        self.geometry = None
        self.geometry_kind = None
        self._geometry_building = False
        self._update_geometry_status()
        self._saved_snapshot = self._snapshot()

    def _confirm_abandon(self):
        if not self.has_draft():
            return True
        return QMessageBox.question(
            self, "Modifications non enregistrées",
            "Abandonner les modifications et les associations non enregistrées ?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        ) == QMessageBox.Yes

    def reject(self):
        if self._disposing or self._close_confirmed or self._confirm_abandon():
            self.cancel_capture(notify=False)
            self._stop_map_selection(show_form=False)
            super().reject()

    def closeEvent(self, event):
        if not self._disposing and not self._confirm_abandon():
            event.ignore()
            return
        self._close_confirmed = True
        self.cancel_capture(notify=False)
        self._stop_map_selection(show_form=False)
        super().closeEvent(event)
        self._close_confirmed = False
