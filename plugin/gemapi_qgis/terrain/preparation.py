"""Paramètres et aperçu d'une mission dans QGIS Desktop."""
from contextlib import closing
import sqlite3

from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsDataSourceUri,
                       QgsApplication, QgsFeatureRequest, QgsProject)
from qgis.PyQt.QtCore import QDate, QSignalBlocker, Qt
from qgis.PyQt.QtWidgets import (QCheckBox, QComboBox, QDateEdit, QDialog, QDialogButtonBox,
    QFormLayout, QGroupBox, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMessageBox,
    QProgressDialog, QSpinBox, QVBoxLayout, QWidget)

from ..project_context import layer_path
from ..session_data import business_table
from ..spatialite import connect, installed_srid
from .data import historical_file
from .heritage import LABELS
from .scope import PATRIMONY, Selection, calculate
from . import rasters

TITLES = {**LABELS, 'systemes': 'Système d’endiguement', 'troncons_virtuels': 'Tronçons'}


class PreparationCancelled(Exception):
    """Annulation avant la publication du répertoire de mission."""


def qgis_selection(project, source):
    selected = set()
    for layer in project.mapLayers().values():
        if (layer.providerType() not in ('spatialite', 'virtual') or not layer.selectedFeatureCount()
                or layer_path(layer, project) != source):
            continue
        family = ('troncons_virtuels' if layer.providerType() == 'virtual' else
                  business_table(QgsDataSourceUri(layer.source())))
        if family == 'troncons_virtuels_carte':
            family = 'troncons_virtuels'
        if family in PATRIMONY and layer.fields().indexFromName('id') >= 0:
            request = (QgsFeatureRequest().setFilterFids(layer.selectedFeatureIds())
                       .setFlags(QgsFeatureRequest.NoGeometry).setSubsetOfAttributes(['id'], layer.fields()))
            selected.update((family, str(feature['id'])) for feature in layer.getFeatures(request))
    return selected


class DepartureDialog(QDialog):
    def __init__(self, parent, source, root, canvas):
        super().__init__(parent)
        self.setWindowTitle('Préparer un projet terrain')
        self.setMinimumWidth(530)
        self.source, self.root, self.canvas = source, root, canvas
        self.options = {}
        self.title = QLineEdit()
        self.mode = QComboBox()
        self.mode.addItem('Projet complet', False)
        self.mode.addItem('Mission sélective', True)
        main = QVBoxLayout(self)
        top = QFormLayout()
        top.addRow('Intitulé de la mission', self.title)
        top.addRow('Mode de préparation', self.mode)
        main.addLayout(top)
        self.selective = QWidget()
        main.addWidget(self.selective)
        self.parameters = QFormLayout(self.selective)
        self.basis = QComboBox()
        self.basis.addItem('Objets patrimoniaux', 'objects')
        self.basis.addItem('Communes', 'communes')
        self.basis.addItem('Emprise actuellement visible dans QGIS', 'extent')
        self.parameters.addRow('Périmètre', self.basis)
        self.search = QLineEdit()
        self.search.setPlaceholderText('Filtrer la liste par désignation…')
        self.parameters.addRow(self.search)
        self.objects = QListWidget()
        self.objects.setMinimumHeight(155)
        self.parameters.addRow(self.objects)
        self.selection_count = QLabel()
        self.parameters.addRow(self.selection_count)
        self.extent_info = QLabel('La mission utilisera la vue cartographique ouverte dans QGIS.')
        self.extent_info.setWordWrap(True)
        self.parameters.addRow(self.extent_info)
        self.descendants = self.add_check('Inclure les descendants des objets sélectionnés')
        self.prestations = self.add_check('Prestations')
        self.desordres = self.add_check('Désordres')
        self.observations = self.add_check('Observations')
        self.filter_date = self.add_check('Limiter les prestations et observations par date', False)
        self.since = QDateEdit(QDate.currentDate().addYears(-1))
        self.since.setCalendarPopup(True)
        self.since.setDisplayFormat('dd/MM/yyyy')
        self.since.setEnabled(False)
        self.parameters.addRow('Depuis le', self.since)
        self.photos = QComboBox()
        self.photos.addItem('Aucun fichier historique', 'none')
        self.photos.addItem('Dernière photographie disponible par fiche', 'first')
        self.photos.addItem('Tous les fichiers des fiches embarquées', 'all')
        self.photos.setCurrentIndex(1)
        self.parameters.addRow('Fichiers photo', self.photos)
        text = QLabel('Les fiches photo des prestations et observations emportées gardent leurs métadonnées.')
        text.setWordWrap(True)
        self.parameters.addRow(text)
        self.raster_group = QGroupBox('Rasters complémentaires hors connexion')
        self.raster_group.setCheckable(True)
        self.raster_group.setChecked(False)
        main.addWidget(self.raster_group)
        raster_layout = QVBoxLayout(self.raster_group)
        self.raster_options = QWidget()
        raster_form = QFormLayout(self.raster_options)
        self.raster_list = QListWidget()
        self.raster_list.setMaximumHeight(110)
        for layer in rasters.candidates(QgsProject.instance()):
            item = QListWidgetItem(layer.name(), self.raster_list)
            item.setData(Qt.UserRole, layer.id())
            item.setCheckState(Qt.Unchecked)
        raster_form.addRow(self.raster_list)
        self.raster_buffer = QSpinBox()
        self.raster_buffer.setRange(0, 100)
        self.raster_buffer.setValue(25)
        self.raster_buffer.setSuffix(' m')
        raster_form.addRow('Tampon', self.raster_buffer)
        raster_layout.addWidget(self.raster_options)
        self.raster_options.hide()
        self.raster_group.setVisible(self.raster_list.count() > 0)
        self.raster_group.toggled.connect(self.change_rasters)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.next = buttons.button(QDialogButtonBox.Ok)
        buttons.accepted.connect(self.review)
        buttons.rejected.connect(self.reject)
        main.addWidget(buttons)
        self.selection_cache = {key: set() for key in ('objects', 'communes')}
        self.list_basis = None
        self.mode.currentIndexChanged.connect(self.change_mode)
        self.basis.currentIndexChanged.connect(self.change_list)
        self.search.textChanged.connect(self.apply_filter)
        self.objects.itemChanged.connect(self.update_selection_count)
        self.filter_date.toggled.connect(self.since.setEnabled)
        self.change_mode()

    def add_check(self, text, checked=True):
        box = QCheckBox(text)
        box.setChecked(checked)
        self.parameters.addRow(box)
        return box

    def change_mode(self):
        selective = self.mode.currentData()
        self.selective.setVisible(selective)
        self.next.setText('Voir l’aperçu…' if selective or self.raster_group.isChecked() else 'Préparer')
        if selective and self.list_basis is None:
            self.selection_cache['objects'] = qgis_selection(QgsProject.instance(), self.source)
            self.change_list()
        self.adjustSize()

    def change_rasters(self, enabled):
        self.raster_options.setVisible(enabled)
        self.change_mode()

    def raster_requests(self):
        if not self.raster_group.isChecked():
            return (), ()
        selected = [self.raster_list.item(index).data(Qt.UserRole) for index in range(self.raster_list.count())
                    if self.raster_list.item(index).checkState() == Qt.Checked]
        if not selected:
            raise ValueError('Cochez les rasters à embarquer ou désactivez cette option.')
        requests, warnings = [], []
        for identifier in selected:
            layer = QgsProject.instance().mapLayer(identifier)
            if layer is None:
                warnings.append('Une couche raster sélectionnée a été retirée du projet.')
                continue
            try:
                requests.append(rasters.snapshot(layer))
            except (ValueError, RuntimeError, OSError) as exc:
                warnings.append(str(exc))
        return tuple(requests), tuple(warnings)

    def checked(self):
        return {self.objects.item(index).data(Qt.UserRole) for index in range(self.objects.count())
                if self.objects.item(index).checkState() == Qt.Checked}

    def change_list(self):
        if self.list_basis in self.selection_cache:
            self.selection_cache[self.list_basis] = self.checked()
        kind = self.basis.currentData()
        self.list_basis = kind
        for widget in (self.search, self.objects, self.selection_count):
            widget.setVisible(kind != 'extent')
        self.extent_info.setVisible(kind == 'extent')
        self.descendants.setVisible(kind == 'objects')
        if kind == 'extent':
            self.objects.clear()
            return
        with closing(connect(self.source, readonly=True)) as db:
            if kind == 'communes':
                rows = [(uid, name) for uid, name in db.execute('SELECT id,nom FROM communes ORDER BY nom,id')]
            else:
                rows = [((family, uid), f'{TITLES[family]} · {name}')
                        for family, uid, name in db.execute(
                            'SELECT famille,objet_id,designation FROM v_objets_patrimoine ORDER BY famille,designation,objet_id')
                        if family in PATRIMONY]
        selected = self.selection_cache[kind]
        rows.sort(key=lambda row: row[0] not in selected)
        with QSignalBlocker(self.objects):
            self.objects.clear()
            for key, text in rows:
                item = QListWidgetItem(text, self.objects)
                item.setData(Qt.UserRole, key)
                item.setCheckState(Qt.Checked if key in selected else Qt.Unchecked)
        self.update_selection_count()
        self.apply_filter()

    def update_selection_count(self):
        label = 'Commune(s) cochée(s)' if self.list_basis == 'communes' else 'Objet(s) coché(s)'
        self.selection_count.setText(f'{label} · {len(self.checked())}')

    def apply_filter(self):
        query = self.search.text().strip().casefold()
        for index in range(self.objects.count()):
            item = self.objects.item(index)
            item.setHidden(query not in item.text().casefold())

    def review(self):
        if not self.title.text().strip():
            QMessageBox.warning(self, self.windowTitle(), 'Saisissez un intitulé de mission.')
            return
        selective = self.mode.currentData()
        if not selective and not self.raster_group.isChecked():
            self.accept()
            return
        kind = self.basis.currentData() if selective else None
        try:
            checked = tuple(sorted(self.checked()))
            if selective and kind != 'extent' and not checked:
                raise ValueError('Cochez au moins un objet ou une commune.')
            with closing(connect(self.source, readonly=True)) as db:
                db.execute('BEGIN')
                srid = installed_srid(db)
                extent = None
                if kind == 'extent':
                    settings = self.canvas.mapSettings()
                    crs = QgsCoordinateReferenceSystem(f'EPSG:{srid}')
                    transform = QgsCoordinateTransform(settings.destinationCrs(), crs, QgsProject.instance())
                    view = transform.transformBoundingBox(self.canvas.extent())
                    extent = (view.xMinimum(), view.yMinimum(), view.xMaximum(), view.yMaximum())
                selection = Selection(
                    objects=checked if kind == 'objects' else (), communes=checked if kind == 'communes' else (),
                    extent=extent, descendants=self.descendants.isChecked(), prestations=self.prestations.isChecked(),
                    desordres=self.desordres.isChecked(), observations=self.observations.isChecked(),
                    since=(self.since.date().toString(Qt.ISODate) if self.filter_date.isChecked() else None),
                    photos=self.photos.currentData()) if selective else None
                confirmed = calculate(db, self.root, selection, srid, historical_file) if selective else None
                requests, warnings = self.raster_requests()
                plan = None
                if requests:
                    progress = QProgressDialog('Analyse des rasters', 'Annuler', 0, 0, self)
                    progress.setWindowModality(Qt.WindowModal)
                    progress.setMinimumDuration(0)
                    progress.show()

                    def checkpoint(label):
                        progress.setLabelText(label)
                        QgsApplication.processEvents()
                        if progress.wasCanceled():
                            raise PreparationCancelled()

                    try:
                        plan = rasters.analyse(db, selection, confirmed, srid, requests, self.raster_buffer.value(), checkpoint)
                    finally:
                        progress.close()
        except PreparationCancelled:
            return
        except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
            QMessageBox.warning(self, self.windowTitle(), str(exc))
            return
        summary = confirmed.summary() if confirmed else 'Projet métier complet.'
        if confirmed is not None:
            summary += '\nDésordres en rouge générique : l’historique embarqué peut être partiel.'
        if plan is not None:
            summary += '\n\n' + plan.summary()
        if warnings:
            summary += '\n' + '\n'.join(warnings)
        box = QMessageBox(QMessageBox.Question, 'Aperçu de la mission', summary, parent=self)
        prepare = box.addButton('Préparer la mission', QMessageBox.AcceptRole)
        back = box.addButton('Revenir aux paramètres', QMessageBox.RejectRole)
        box.setDefaultButton(back)
        box.exec()
        if box.clickedButton() == prepare:
            self.options = {'selection': selection, 'confirmed': confirmed}
            if requests:
                self.options.update(raster_requests=requests, raster_plan=plan, raster_buffer=self.raster_buffer.value())
            self.accept()
