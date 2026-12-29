"""Point d’entrée commun aux transferts et corrections de classification."""
import sqlite3

from qgis.PyQt.QtCore import QDate
from qgis.PyQt.QtWidgets import (QDateEdit, QCheckBox, QComboBox, QDialogButtonBox, QGridLayout, QGroupBox, QLabel,
                                 QInputDialog, QLineEdit, QMessageBox, QPushButton, QScrollArea, QSizePolicy,
                                 QVBoxLayout, QWidget)
from qgis.core import QgsCoordinateReferenceSystem, QgsPointXY

from .date_display import display_date
from .digitize import GeometryCapture, KINDS, append_geometry_part, geometry_from_vertices, geometry_part_count
from .feature_details import designation
from .linked_objects import CLASSIFICATION, DIMENSION_CHANGE, SUPPORTS, change_dimension, linked_record
from .native_edit import check_linked_write
from .patrimoine import ancetres
from .patrimony_picker import PatrimonyResults, catalog_label, catalog_rows, origin_rows
from .record import TARGETS
from .reclassification import DISORDER, preview, reclassify
from .reparent_dialog import FAMILIES, PatrimonyOperation, readonly_label
from .spatialite import installed_srid
from .surveillance_data import demote_disorder, preview_demotion, preview_promotion, promote_observation
from .window_geometry import reveal

OBSERVATION = 'observations'


def populate(combo, items, selected=None):
    combo.blockSignals(True)
    combo.clear()
    for key, text in items:
        combo.addItem(text, key)
    if selected is not None:
        combo.setCurrentIndex(combo.findData(selected))
    combo.blockSignals(False)


def characteristic_choices(db, ref):
    if not ref:
        return [(0, 'Non'), (1, 'Oui')]
    items = list(db.execute(f"SELECT id,libelle FROM {ref} ORDER BY libelle LIKE 'Indéfini%' DESC,libelle"))
    if items and not items[0][1].startswith('Indéfini'):
        items.insert(0, (None, 'Choisir…'))
    return items


class Reorganization(PatrimonyOperation):
    def __init__(self, plugin, family=None, uid=None):
        super().__init__(plugin.iface.mainWindow())
        self.plugin = plugin
        self.db = plugin.session.connection()
        check_linked_write(plugin.session, self.db)
        self.fixed_origin = bool(family and uid)
        self.capture = self.geometry = None
        self.setWindowTitle('Réorganiser')
        self.resize(800, 552)
        layout = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        form = QVBoxLayout(body)
        form.setContentsMargins(6, 4, 6, 4)
        scroll.setWidget(body)
        layout.addWidget(scroll)

        def section(title):
            box = QGroupBox(title)
            grid = QGridLayout(box)
            grid.setVerticalSpacing(4)
            grid.setColumnStretch(1, 1)
            grid.setColumnStretch(3, 1)
            form.addWidget(box)
            return box, grid

        _, origin = section('Objet d’origine')
        self.family, self.operation = QComboBox(), QComboBox()
        search = QLineEdit()
        self.object = PatrimonyResults(search, self.origin_options, self.origin_label, self)
        search.setPlaceholderText('Désignation, type ou patrimoine…')
        self.object.setMaxVisibleItems(12)
        self.context = readonly_label('')
        self.field(origin, 0, 0, 'Famille', self.family)
        self.field(origin, 0, 2, 'Objet', self.object)
        for label, widget in (('Opération', self.operation), ('Recherche', search)):
            row = self.field(origin, 1, 0 if widget is self.operation else 2, label, widget)
            visible = widget is self.operation or not self.fixed_origin
            row.setVisible(visible)
            widget.setVisible(visible)
        self.field(origin, 2, 0, 'Rattachement', self.context)

        self.details, details = section('Destination')
        self.target, self.target_type, self.support = QComboBox(), QComboBox(), QComboBox()
        search_parent = QLineEdit()
        self.parent_object = PatrimonyResults(search_parent, self.options, self.object_label, self)
        self.name = QLineEdit()
        self.field(details, 0, 0, 'Famille de destination', self.target)
        self.target_type_label = self.field(details, 1, 0, 'Type de destination', self.target_type)
        self.field(details, 2, 0, 'Famille du patrimoine parent', self.support)
        self.field(details, 3, 0, 'Patrimoine parent', self.parent_object)
        self.field(details, 3, 2, 'Rechercher le parent', search_parent)
        self.name_label = self.field(details, 4, 0, 'Désignation de destination', self.name)
        self.lineage = readonly_label('')
        details.addWidget(self.lineage, 5, 0, 1, 4)
        self.attributes = QGridLayout()
        self.attributes.setColumnStretch(1, 1)
        self.attributes.setColumnStretch(3, 1)
        details.addLayout(self.attributes, 6, 0, 1, 4)

        self.drawing, drawing = section('Nouvelle géométrie')
        self.dimension = QComboBox()
        self.field(drawing, 0, 0, 'Dimension cible', self.dimension)
        self.drawing_status = readonly_label('')
        drawing.addWidget(self.drawing_status, 0, 2, 1, 2)
        self.drawing_buttons = []
        for column, (title, action) in enumerate((
                ('Dessiner / redessiner', lambda: self.draw_geometry(False)),
                ('Ajouter une partie', lambda: self.draw_geometry(True)),
                ('Saisir des coordonnées…', self.enter_coordinates))):
            button = QPushButton(title)
            button.clicked.connect(action)
            self.drawing_buttons.append(button)
            drawing.addWidget(button, 1, column)
        self.dimension.currentIndexChanged.connect(self.reset_geometry)

        self.effects, consequences = section('Conséquences de l’opération')
        self.summary, self.note = readonly_label(''), readonly_label('')
        self.append = QCheckBox('Ajouter les informations ci-dessus au commentaire.')
        self.message = readonly_label('')
        for row, widget in enumerate((self.summary, self.note, self.append, self.message)):
            consequences.addWidget(widget, row, 0, 1, 4)
        form.addStretch()
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.ok = buttons.button(QDialogButtonBox.Ok)
        buttons.accepted.connect(self.submit)
        buttons.rejected.connect(self.reject)
        self.confirmation, self.feedback = self.ok, self.message
        layout.addWidget(buttons)
        populate(self.family, [(None, 'Choisir une famille…'), (DISORDER, 'Désordre'),
                               (OBSERVATION, 'Observation'), *FAMILIES.items()], family)
        self.family.setEnabled(not self.fixed_origin)
        self.family.currentIndexChanged.connect(lambda: self.load_objects())
        self.object.chosen.connect(self.choose_object)
        self.operation.currentIndexChanged.connect(self.choose_operation)
        self.target.currentIndexChanged.connect(self.choose_target)
        self.target_type.currentIndexChanged.connect(self.update_confirmation)
        self.support.currentIndexChanged.connect(self.choose_support)
        self.parent_object.chosen.connect(self.review)
        self.append.toggled.connect(self.update_confirmation)
        self.name.textChanged.connect(self.update_confirmation)
        self.load_objects(uid)

    @staticmethod
    def field(layout, row, column, title, widget):
        label = QLabel(title)
        label.setBuddy(widget)
        if isinstance(widget, QComboBox):
            widget.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
            widget.setMinimumWidth(140)
        layout.addWidget(label, row, column)
        layout.addWidget(widget, row, column + 1)
        return label

    def options(self, family, text, limit):
        return catalog_rows(self.db, family, text, limit)

    def object_label(self, family, uid):
        return catalog_label(self.db, family, uid)

    def origin_options(self, family, text, limit):
        return origin_rows(self.db, family, text, limit)

    def origin_label(self, family, uid):
        rows = origin_rows(self.db, family, identity=uid)
        return rows[0][1] if rows else None

    def load_objects(self, uid=None):
        family = self.family.currentData()
        self.object.set_family(family, uid)
        self.object.setEnabled(bool(family) and not self.fixed_origin)
        operations = [] if self.fixed_origin else [(None, 'Choisir une opération…')]
        if family in SUPPORTS or family == DISORDER:
            operations.append(('class', 'Reclasser'))
        if family == OBSERVATION:
            operations.append(('promote', 'Promouvoir en désordre'))
        if family == DISORDER:
            operations.append(('demote', 'Revenir à une observation'))
        if family in SUPPORTS and not self.fixed_origin:
            operations.append(('move', 'Transférer'))
        if family in DIMENSION_CHANGE:
            operations.append(('dimension', 'Changer la géométrie'))
        populate(self.operation, operations)
        populate(self.target, [(None, 'Choisir une famille…'),
                               *((f, text) for f, text in FAMILIES.items() if f != family)])
        self.choose_object()

    def choose_object(self, *_):
        family, uid = self.family.currentData(), self.object.selected
        self.trail = [r[:2] for r in ancetres(self.db, (family, uid))] if uid else []
        self.context.setText('  ›  '.join(designation(self.db, x) for x in reversed(self.trail)) or '—')
        self.choose_operation()

    def choose_operation(self):
        operation = self.operation.currentData()
        self.ok.setText({'move': 'Transférer…', 'dimension': 'Changer la géométrie…',
                         'promote': 'Promouvoir en désordre…', 'demote': 'Revenir à une observation…'}
                        .get(operation, 'Reclasser…'))
        self.details.setVisible(operation == 'class')
        self.drawing.setVisible(operation == 'dimension')
        self.target.blockSignals(True)
        self.target.setCurrentIndex(0)
        self.target.blockSignals(False)
        self.choose_target()
        if operation == 'dimension':
            self.prepare_dimension()
        if operation in ('promote', 'demote'):
            self.prepare_followup(operation)

    def prepare_followup(self, operation):
        self.followup = None
        self.effects.show()
        if self.object.selected:
            try:
                if operation == 'promote':
                    self.followup = preview_promotion(self.db, self.object.selected)
                    observation = self.followup.observation
                    location = ('Le dessin devient celui du désordre.' if observation['geometry'] else
                                'Le désordre hérite de la géométrie du même patrimoine.')
                    summary = (
                        f'Création d’un désordre de type Indéfini, débutant le {display_date(observation["date_observation"])}.\n'
                        f'{location}\nL’observation devient sa première observation. Sa date, son commentaire et les suites '
                        'sont conservés. Les deux fiches seront à vérifier.')
                else:
                    self.followup = preview_demotion(self.db, self.object.selected)
                    location = ('Le dessin du désordre sera reporté sur l’observation.' if self.followup.disorder['geometry']
                                else 'L’observation héritera de la géométrie du même patrimoine.')
                    summary = (
                        'Le désordre et son identité distincte seront retirés. L’observation existante sera directement '
                        'rattachée au patrimoine. Elle conserve sa date, son urgence Indéfini et ses suites. '
                        f'{location}\nL’observation sera à vérifier.')
                    for label, field in (('Désignation reprise', 'designation'), ('Commentaire repris', 'commentaire')):
                        if self.followup.text[field] != self.followup.observation[field]:
                            summary += f'\n{label} · {self.followup.text[field]}'
                self.summary.setText(summary + f'\nIdentité de l’observation et {len(self.followup.photos)} '
                                     'référence(s) photographique(s) conservées.')
                self.summary.show()
            except (ValueError, sqlite3.Error) as error:
                self.message.setText(str(error))
        self.update_confirmation()

    def prepare_dimension(self):
        family, uid = self.family.currentData(), self.object.selected
        current = None
        self.geometry_revision = None
        if uid:
            try:
                self.geometry_revision = linked_record(self.db, family, uid)['revision']
                index, = self.db.execute(f'SELECT ST_Dimension(geometry) FROM {family} WHERE id=?', (uid,)).fetchone()
                current = tuple(KINDS)[index]
            except (ValueError, sqlite3.Error) as error:
                self.message.setText(str(error))
        populate(self.dimension, [(None, 'Choisir une dimension…'),
                                  *((kind, KINDS[kind]) for kind in DIMENSION_CHANGE[family]
                                    if current and kind != current)])
        self.reset_geometry()
        self.effects.show()
        self.summary.setText(
            f'Dimension actuelle · {KINDS[current]}\n'
            'Le dessin actuel sera remplacé. Les rattachements et les captures historiques sont conservés. '
            'Les localisations et emprises héritées suivent la nouvelle géométrie.'
            if current else 'Choisissez un objet à modifier.')
        self.summary.show()

    def reset_geometry(self, *_):
        self.geometry = None
        self.geometry_status()

    def geometry_status(self):
        selected = self.dimension.currentData() is not None and not self.retired
        self.drawing_status.setText(f'{geometry_part_count(self.geometry)} partie(s) dessinée(s)'
                                    if self.geometry is not None else 'Aucun nouveau dessin')
        for button in self.drawing_buttons:
            button.setEnabled(selected)
        self.drawing_buttons[1].setEnabled(selected and self.geometry is not None)
        self.update_confirmation()

    def draw_geometry(self, append):
        try:
            check_linked_write(self.plugin.session, self.db)
            def completed(geometry, message):
                self.capture = None
                try:
                    check_linked_write(self.plugin.session, self.db)
                    if geometry is not None:
                        self.geometry = append_geometry_part(self.geometry, geometry) if append else geometry
                        self.geometry_status()
                except (ValueError, sqlite3.Error, RuntimeError) as error:
                    message = str(error)
                self.message.setText(message)
                reveal(self)
            self.capture = GeometryCapture(self.plugin.iface.mapCanvas(), self.dimension.currentData(), completed,
                                          QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.db)))
            self.hide()
            self.capture.start()
        except (ValueError, sqlite3.Error, RuntimeError) as error:
            self.message.setText(str(error))

    def enter_coordinates(self):
        text, accepted = QInputDialog.getMultiLineText(
            self, 'Coordonnées', 'Coordonnées X Y dans le SCR d’affichage, un sommet par ligne :')
        if not accepted:
            return
        try:
            check_linked_write(self.plugin.session, self.db)
            points = [QgsPointXY(*map(float, line.split())) for line in text.splitlines() if line.strip()]
            canvas = self.plugin.iface.mapCanvas()
            self.geometry = geometry_from_vertices(
                self.dimension.currentData(), points, canvas.mapSettings().destinationCrs(),
                QgsCoordinateReferenceSystem.fromEpsgId(installed_srid(self.db)))
            self.geometry_status()
            self.message.clear()
        except (ValueError, TypeError, sqlite3.Error, RuntimeError) as error:
            self.message.setText(str(error))

    def pending_coordinates(self):
        return self.capture.pending_coordinates() if self.capture is not None else ''

    def suspend_map(self):
        if self.capture is not None:
            self.capture.cancel(notify=False)
            self.capture = None

    def retire(self):
        coordinates = self.pending_coordinates()
        self.suspend_map()
        super().retire()
        if coordinates:
            self.drawing_status.setText(coordinates)
        for button in self.drawing_buttons:
            button.setEnabled(False)

    def choose_target(self):
        target = self.target.currentData()
        families = SUPPORTS.get(target, ())
        classification = CLASSIFICATION.get(target)
        self.type_key = classification[0] if classification else None
        self.target_type.setVisible(bool(classification))
        self.target_type_label.setVisible(bool(classification))
        if classification:
            populate(self.target_type, characteristic_choices(self.db, classification[1]))
        current = self.support.currentData()
        if current not in families:
            current = self.trail[0][0] if self.trail and self.trail[0][0] in families else None
        populate(self.support, [(None, 'Choisir une famille…'),
                                *((f, TARGETS[f].label) for f in families)], current)
        self.support.setEnabled(bool(families))
        self.choose_support()

    def choose_support(self):
        family = self.support.currentData()
        selected = self.parent_object.selected if self.parent_object.family == family else None
        if not selected and self.trail and self.trail[0][0] == family:
            selected = self.trail[0][1]
        self.parent_object.set_family(family, selected)
        self.review()

    def update_confirmation(self):
        if self.operation.currentData() in ('promote', 'demote'):
            self.ok.setEnabled(bool(getattr(self, 'followup', None)) and not self.retired)
            return
        if self.operation.currentData() == 'dimension':
            self.ok.setEnabled(self.geometry is not None and not self.retired)
            return
        if self.operation.currentData() == 'move':
            self.ok.setEnabled(bool(self.object.selected))
            return
        self.ok.setEnabled(bool(self.plan and not self.plan.blockers and self.name.text().strip()
                                and (not self.plan.note or self.append.isChecked())
                                and all(combo.currentData() is not None for combo in self.inputs.values())))

    def review(self, *_):
        self.plan = None
        self.effects.hide()
        self.message.clear()
        self.lineage.clear()
        self.name.clear()
        for widget in (self.name, self.name_label, self.summary, self.note, self.append):
            widget.hide()
        self.append.setChecked(False)
        while self.attributes.count():
            widget = self.attributes.takeAt(0).widget()
            widget.hide()
            widget.deleteLater()
        self.inputs = {}
        self.tracking_start = None
        self.update_confirmation()
        if not self.object.selected or not self.parent_object.selected:
            return
        self.effects.show()
        try:
            parent = self.support.currentData(), self.parent_object.selected
            trail = [row[:2] for row in reversed(ancetres(self.db, parent))] + [parent]
            self.lineage.setText('  ›  '.join(designation(self.db, identity) for identity in trail))
            self.plan = preview(self.db, self.family.currentData(), self.object.selected,
                                self.target.currentData(), parent)
            if self.plan.blockers:
                self.message.setText('\n'.join(self.plan.blockers))
                return
            self.name.setText(self.plan.original['designation'] or '')
            self.name_label.show()
            self.name.show()
            self.summary.setText(self.plan.summary() + '\nLa fiche sera à valider de nouveau.')
            self.summary.show()
            self.note.setText(self.plan.note)
            self.note.setVisible(bool(self.plan.note))
            self.append.setVisible(bool(self.plan.note))
            if self.plan.source == DISORDER:
                self.tracking_start = QDateEdit(QDate.currentDate())
                self.tracking_start.setCalendarPopup(True)
                self.tracking_start.setDisplayFormat('dd/MM/yyyy')
                self.field(self.attributes, 0, 0, 'Début du suivi *', self.tracking_start)
            if self.type_key in self.plan.missing:
                self.inputs[self.type_key] = self.target_type
            missing = [(key, spec) for key, spec in self.plan.missing.items() if key != self.type_key]
            for i, (key, (title, ref)) in enumerate(missing, int(self.tracking_start is not None)):
                combo = QComboBox()
                populate(combo, characteristic_choices(self.db, ref))
                self.inputs[key] = combo
                self.field(self.attributes, i // 2, 2 * (i % 2), title, combo)
                combo.currentIndexChanged.connect(self.update_confirmation)
            self.update_confirmation()
        except (ValueError, sqlite3.Error, OSError) as exc:
            self.plan = None
            self.ok.setEnabled(False)
            self.message.setText(str(exc))

    def submit(self):
        if self.retired:
            return
        if not self.ok.isEnabled():
            return
        try:
            check_linked_write(self.plugin.session, self.db)
            operation = self.operation.currentData()
            if operation in ('promote', 'demote'):
                if QMessageBox.question(self, self.windowTitle(), self.summary.text() + '\nConfirmer l’opération ?',
                                        QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
                    return
                check_linked_write(self.plugin.session, self.db)
                action = promote_observation if operation == 'promote' else demote_disorder
                result = action(self.db, self.followup)
                self.accept()
                self.refresh_followup(DISORDER if operation == 'promote' else OBSERVATION, result)
                return
            if self.operation.currentData() == 'dimension':
                if QMessageBox.question(self, self.windowTitle(), self.summary.text() + '\nConfirmer le remplacement ?',
                                        QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
                    return
                check_linked_write(self.plugin.session, self.db)
                family, uid = self.family.currentData(), self.object.selected
                column = change_dimension(self.db, family, uid, self.geometry_revision, bytes(self.geometry.asWkb()))
                self.plugin._patrimony_saved(family, self.db, previous=family, locate=(uid, column))
                self.accept()
                return
            if self.operation.currentData() == 'move':
                self.accept()
                self.plugin.open_reparent(None, self.family.currentData(), self.object.selected)
                return
            values = {key: combo.currentData() for key, combo in self.inputs.items()}
            if None in values.values() or not self.name.text().strip():
                raise ValueError('Complétez la désignation et les caractéristiques.')
            if self.plan.note and not self.append.isChecked():
                raise ValueError('Confirmez la conservation des données spécifiques.')
            if QMessageBox.question(self, self.windowTitle(),
                                    f'{self.object.currentText()} → {self.target.currentText()}\n'
                                    f'{self.parent_object.currentText()}\n{self.summary.text()}\nDes collectes encore utilisées peuvent entrer en conflit.\nConfirmer ?',
                                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
                return
            check_linked_write(self.plugin.session, self.db)
            reclassify(self.db, self.plan, self.name.text(), values, append_note=self.append.isChecked(),
                       tracking_start=self.tracking_start.date().toString('yyyy-MM-dd') if self.tracking_start else None,
                       reset_urgencies=bool(self.plan.reset_urgencies))
            self.accept()
            self.plugin._patrimony_saved(self.plan.target, self.db, previous=self.plan.source)
        except (ValueError, sqlite3.Error, OSError) as exc:
            self.message.setText(str(exc))

    def has_draft(self):
        return (self.target.currentData() is not None or self.geometry is not None
                or bool(self.pending_coordinates()))

    def done(self, result):
        self.suspend_map()
        super().done(result)

    def refresh_followup(self, family, uid):
        from .feature_details import open_object
        from .surveillance import anchor_layer, refresh
        try:
            refresh(self.db, {OBSERVATION, DISORDER})
            anchor = anchor_layer()
            open_object(None, family, uid, set(), anchor=anchor)
        except (ValueError, OSError, RuntimeError, sqlite3.Error) as error:
            self.plugin.iface.messageBar().pushWarning('Opération enregistrée', f'Actualisation incomplète : {error}')
        else:
            self.plugin.iface.messageBar().pushInfo('Suivi du patrimoine', 'L’opération a été enregistrée.')
