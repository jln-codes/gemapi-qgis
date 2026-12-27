"""Informations de fiche, en lecture seule et limitées à l'objet consulté.

La filiation reste celle de patrimoine.py ; les listes éditables restent celles
de form_relations. Aucun calcul de ce module ne commande d'écriture métier.
"""
from collections import Counter
from contextlib import closing
from html import escape
import sqlite3

from qgis.PyQt import sip
from qgis.PyQt.QtCore import QTimer, Qt
from qgis.PyQt.QtWidgets import (QTextBrowser, QTabWidget, QPushButton, QLabel, QHBoxLayout, QVBoxLayout,
                                 QFrame, QGroupBox, QWidget, QSizePolicy)
from qgis.core import QgsDataSourceUri
from qgis.gui import QgsAttributeFormInterface, QgsAttributeEditorContext

from .date_display import display_date
from .measure_display import format_length
from . import patrimoine
from .associations import rows_by_owner
from .admin_dashboard import number, indicator_card, INVENTORY, FOLLOW
from .form_catalog import FORM_TARGETS, PRESTATION_VIEWS, TITLES, RELATIONS
from .linked_objects import SUPPORTS
from .record import TARGETS
from .spatialite import connect
from .suivi import OBSERVATION_ORDER

STRUCTURES = ('digues', 'ah_sections', 'ah_ouvrage', 'ah_stockage', 'milieux_naturels')
FAMILIES = (*STRUCTURES, *SUPPORTS, 'cours_eau', 'desordres', 'observations', 'photos', 'prestations')
PAGE_SIZE = 25


class InfoBanner(QWidget):
    """Mode réel et contexte enregistré, dans un seul bandeau adaptable."""
    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName('gemapi_info_banner')
        self.label=QLabel(self)
        self.label.setWordWrap(True)
        self.label.setTextFormat(Qt.RichText)
        self.label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Maximum)
        bar=QHBoxLayout(self);bar.setContentsMargins(10,8,10,8);bar.setSpacing(8)
        bar.addWidget(self.label,1)

    def update_context(self, context_html, *, readonly=False, module=None):
        mode='Vue en lecture seule.' if readonly else 'Édition native disponible selon la session QGIS.'
        operations='Création, correction et suppression' if module=='Suivi du patrimoine' else 'Création et modification'
        instructions=f' {operations} depuis le module {escape(module)}.' if readonly and module else ''
        self.label.setText(f'<b>{mode}</b>{instructions}<br><b>Patrimoine enregistré</b> · {context_html}')


def expand_native_tabs(tabs):
    """Le texte hors onglet du gabarit crée un spacer extensible dans QGIS.

    Donner l'espace au rang des onglets, sans imposer de hauteur aux champs.
    La note native reste disponible lorsque l'extension est désactivée.
    """
    grid=tabs.parentWidget().layout()
    if grid is None or not hasattr(grid,'getItemPosition'):return
    index=grid.indexOf(tabs)
    if index<0:return
    row,_,span,_=grid.getItemPosition(index)
    for i in range(grid.count()):
        item=grid.itemAt(i)
        if item.spacerItem() is not None:
            spacer_row=grid.getItemPosition(i)[0]
            item.spacerItem().changeSize(0,0,QSizePolicy.Minimum,QSizePolicy.Minimum)
            grid.setRowStretch(spacer_row,0)
    grid.setRowStretch(row,1)
    grid.invalidate()


def text(value):
    return escape(patrimoine.libelle_metier(value)) if value is not None else '—'


def date_label(value):
    return display_date(value) or '—'


def designation(db, objet):
    row = db.execute('SELECT designation FROM v_objets_patrimoine WHERE famille=? AND objet_id=?', objet).fetchone()
    return (patrimoine.libelle_metier(row[0]) if row else None) or TITLES.get(objet[0], 'Objet')


def link(db, objet):
    label = FORM_TARGETS[objet[0]].label if objet[0] in FORM_TARGETS else TITLES.get(objet[0], objet[0])
    return f'{text(label)} · {text(designation(db, objet))}'


def context(db, objet):
    ancestors = patrimoine.ancetres(db, objet)
    if ancestors:
        return ' &nbsp;›&nbsp; '.join(link(db, row[:2]) for row in reversed(ancestors))
    # BEGIN GEMAPI
    if objet[0] == 'milieux_naturels':
        return 'Milieu naturel · racine patrimoniale'
    # END GEMAPI
    return 'Aucun parent enregistré'


def geometry_details(db, objet):
    family, uid = objet
    if family in ('ah_sections','digues'):
        row=db.execute(f'SELECT longueur_m FROM {family} WHERE id=?',(uid,)).fetchone()
        return [('Longueur géométrique', format_length(row[0])+' m')] if row and row[0] is not None else []
    if family == 'ah_stockage':
        row = db.execute('SELECT surface_ha,surface_m2,surface_km2 FROM ah_stockage WHERE id=?', (uid,)).fetchone()
        return [('Surface', f'{number(row[0])} ha · {number(row[1])} m² · {number(row[2])} km²')] if row else []
    if family in ('observations','desordres'):
        shape = db.execute(f'SELECT geometry IS NOT NULL FROM {family} WHERE id=?', (uid,)).fetchone()
        if shape is None:
            return []
        if not shape[0]:
            parent = patrimoine.parent(db, objet)
            origin = 'Désordre' if parent and parent[0] == 'desordres' else 'Patrimoine'
            return [('Localisation', origin)] + (geometry_details(db, parent) if parent else [])
        column = 'geometry'
        location = [('Localisation', 'Dessin de l’observation' if family == 'observations' else 'Dessin propre')]
    elif family in FORM_TARGETS:
        column = FORM_TARGETS[family].geometry
        location = []
    else:
        return []
    row = db.execute(f'SELECT ST_Dimension({column}),ST_Length({column}),ST_Area({column}),'
                     f'ST_NumGeometries({column}) FROM {family} WHERE id=?', (uid,)).fetchone()
    if not row:
        return []
    dimension, length, area, parts = row
    if dimension == 1:
        measure = format_length(length) + ' m'
        return location + [('Tracé propre' if family == 'digues' else 'Longueur géométrique', measure)]
    if dimension == 2:
        return location + [('Surface géométrique', f'{number(area / 10000)} ha · {number(area)} m²')]
    if dimension == 0 and parts > 1:
        return location + [('Points de la géométrie', str(parts))]
    return location


def snapshot(db, objet):
    """Même parcours indexé que les tableaux de bord, sans charger les photos."""
    counts = Counter(m.objet[0] for m in patrimoine.descendants(db, objet, inclure_photos=False))
    return counts


def render(db, objet):
    family, uid = objet
    name = designation(db, objet)
    parts = [f'<small>{text(TITLES[family])}</small><h2>{text(name)}</h2>',
             f'<p>{context(db, objet)}</p>']
    measures = geometry_details(db, objet)
    if family == 'digues':
        course = db.execute('SELECT c.designation FROM digues d JOIN cours_eau c ON c.id=d.cours_eau_id WHERE d.id=?', (uid,)).fetchone()
        if course:
            measures.append(('Cours d’eau principal', text(course[0])))
    if family == 'ah_stockage':
        category = db.execute('SELECT a.categorie FROM ah_stockage s JOIN ah a ON a.id=s.ah_id WHERE s.id=?', (uid,)).fetchone()
        if category and category[0]:
            measures.append(('Catégorie de l’AH parent', text(category[0])))
    parts.append('<p>' + ' &nbsp; · &nbsp; '.join(f'{label} <b>{value}</b>' for label, value in measures) + '</p>')
    total = snapshot(db, objet)
    inventory = {key: title for key, title in INVENTORY.items() if key in RELATIONS[family]}
    if family == 'digues':
        inventory = {'troncons_virtuels':'Tronçons', **inventory}
    parts.extend(('<table width="98%" cellspacing="3"><tr>',
                  indicator_card('Inventaire associé', 'mIconLayerTree', '#d4e6f4',
                                 [(title, total[key]) for key, title in inventory.items()], width=50),
                  indicator_card('Suivi direct et indirect', 'mActionIdentify', '#e7dcf1',
                                 [(title, total[key]) for key, title in FOLLOW.items()], width=50), '</tr></table>',
                  '<p><small>Suivi agrégé de cet objet et de son patrimoine secondaire, dédupliqué par famille et UUID. '
                  'Désordres tous états confondus. Les listes de l’onglet Relations correspondent aux liens directs.</small></p>'))
    return ''.join(parts)


def observation_rows(db, uid, offset=0, limit=PAGE_SIZE):
    return db.execute(f'''SELECT o.id,o.date_observation,v.designation,u.libelle,o.commentaire,
                         s.libelle,(SELECT count(*) FROM photos p WHERE p.observation_id=o.id)
                         FROM observations o JOIN v_objets_patrimoine v ON v.famille='observations' AND v.objet_id=o.id
                         LEFT JOIN urgences u ON u.id=o.urgence_id
                         LEFT JOIN suites_apporter s ON s.id=o.suite_apporter_id
                         WHERE o.desordre_id=? ORDER BY {OBSERVATION_ORDER} LIMIT ? OFFSET ?''',
                      (uid, limit, offset)).fetchall()


def history(db, uid, offset=0):
    total, = db.execute('SELECT count(*) FROM observations WHERE desordre_id=?', (uid,)).fetchone()
    rows = observation_rows(db, uid, offset)
    parts = [f'<h3>Historique des observations ({total})</h3>']
    if not rows:
        return '<p>Aucune observation enregistrée pour ce désordre.</p>'
    parts.append('<p>De la plus récente à la plus ancienne. À date égale, ordre stable des fiches.</p>')
    for index, (key, date, label, urgency, comment, action, photos) in enumerate(rows):
        latest = index == 0 and offset == 0
        parts.append(f'<table width="98%" cellpadding="5"><tr bgcolor="{"#d2e8de" if latest else "#edf3f5"}"><td>'
                     f'{"<b>Dernière observation</b> · " if latest else ""}<a href="observations/{key}">{date_label(date)}'
                     f' · {text(label or "Observation")}</a><br>Photographies : {photos}'
                     f'<br>{"Urgence de la dernière observation" if latest else "Urgence"} : <b>{text(urgency)}</b>'
                     f'<br>Suite à apporter : {text(action or "Indéfini")}'
                     f'<br>Commentaire : {text(comment)}</td></tr></table><br>')
    if offset:
        parts.append(f'<a href="page/{max(0, offset-PAGE_SIZE)}">← Plus récentes</a> &nbsp; ')
    if offset + PAGE_SIZE < total:
        parts.append(f'<a href="page/{offset+PAGE_SIZE}">Plus anciennes →</a>')
    return ''.join(parts)


def association_role(contributes, mode):
    if not contributes:
        return 'Lien informatif'
    if mode == 'ASSOCIATIONS':
        return 'Source de l’emprise'
    return 'Rôle contributif'


def associated_html(db, family, uid):
    if family in SUPPORTS or family == 'cours_eau':
        return component_prestations(db, family, uid)
    parts = []
    if family == 'prestations':
        last = None
        for source, key, label, contributes, mode in db.execute("""
                SELECT a.famille,a.objet_id,o.designation,a.contribue_emprise,p.mode FROM v_prestations_objets a
                JOIN prestations p ON p.id=a.prestation_id
                JOIN v_objets_patrimoine o USING(famille,objet_id)
                WHERE a.prestation_id=? AND a.famille<>'desordres' ORDER BY a.famille,o.designation,a.objet_id""", (uid,)):
            if source != last:
                parts.append(f"<h4>{text(TITLES[source])}</h4>")
            last = source
            role = association_role(contributes, mode)
            parts.append(f'<p><a href="{source}/{key}">{text(label)}</a> · {role}</p>')
    target = 'desordres' if family == 'prestations' else 'prestations'
    records = rows_by_owner(db, family, (uid,)).get(uid, ())
    if not records:
        return ''.join(parts) or '<p>Aucune association enregistrée.</p>'
    items = []
    for row in records:
        label = text(row['designation'])
        details = ' · '.join(text(value) for value in (date_label(row['date']), row['statut']) if value)
        details += ' · ' + association_role(row['contribue_emprise'], row['mode'])
        href = f"{target}/{row['id']}"
        items.append(f'<li><a href="{href}">{label}</a> <small>{details}</small></li>')
    return ''.join(parts) + f"<h4>{text(TITLES[target])} ({len(records)})</h4><ul>{''.join(items)}</ul>"


PRESTATION_LINKS = (
        ("Rattachement direct", "SELECT objet_id AS prestation_id,NULL AS contribue_emprise "
                                "FROM v_liens_patrimoine WHERE famille='prestations' "
                                "AND parent_famille=? AND parent_id=?"),
        ("Composant secondaire", "SELECT prestation_id,contribue_emprise FROM v_prestations_objets "
                                 "WHERE famille=? AND objet_id=?"),
    )


def component_prestations(db, family, uid):
    entries = []
    for title, query in PRESTATION_LINKS:
        rows = db.execute(f"SELECT p.id,v.designation,p.date_debut,a.contribue_emprise,p.mode FROM prestations p JOIN v_objets_patrimoine v ON v.famille='prestations' AND v.objet_id=p.id "
                          f"JOIN ({query}) a ON a.prestation_id=p.id ORDER BY p.date_debut DESC,p.id",
                          (family, uid)).fetchall()
        entries.append(f"<h4>{title} ({len(rows)})</h4>")
        for key, name, when, contributes, mode in rows:
            role = '' if contributes is None else ' · ' + association_role(contributes, mode)
            entries.append(f'<p><a href="prestations/{key}">{text(name)}</a> · {date_label(when)}{role}</p>')
    return ''.join(entries)


def open_object(form, family, uid, dialogs, *, anchor=None):
    """Ouvrir une fiche séparée, sans toucher au tampon d'édition du parent."""
    from qgis.utils import iface
    from .form_relations import sources, request_equal
    candidates = sources(anchor if anchor is not None else form.layer(), family)
    for layer in candidates:
        feature = next(layer.getFeatures(request_equal('id', uid)), None)
        if feature is not None:
            dialog = iface.getFeatureForm(layer, feature)
            dialog.setObjectName('gemapi_context_dialog')
            dialog.setAttribute(Qt.WA_DeleteOnClose)
            dialogs.add(dialog)
            dialog.finished.connect(lambda *_, d=dialog: dialogs.discard(d))
            dialog.destroyed.connect(lambda *_, d=dialog: dialogs.discard(d))
            dialog.show()
            return dialog


class Details(QgsAttributeFormInterface):
    def __init__(self, form, tabs, family):
        super().__init__(form)
        self.form, self.tabs, self.family = form, tabs, family
        self.dialogs, self.connections = set(), []
        self.offset = 0
        self.closed = False
        self.browser = QTextBrowser(form)
        self.browser.setObjectName('gemapi_context')
        self.browser.setOpenLinks(False)
        self.timer = QTimer(self.browser)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.refresh)
        self.page = None
        self.history_page = None
        self.history_tab = None
        self.prestation_button = None
        self.associated = None
        self.banner = None
        if family in STRUCTURES:
            tabs.insertTab(0, self.browser, 'Synthèse')
            tabs.setCurrentIndex(0)
        else:
            self.browser.setFrameShape(QFrame.NoFrame)
            self.browser.setFixedHeight(32)
            self.browser.document().documentLayout().documentSizeChanged.connect(
                lambda size: self.browser.setFixedHeight(max(32, min(80, int(size.height()) + 4))))
        if family == 'desordres':
            from .form_relations import ContextualButton, create_follow_up
            self.history_tab = QWidget(tabs)
            layout = QVBoxLayout(self.history_tab)
            self.history_page = QTextBrowser(self.history_tab)
            self.history_page.setObjectName('gemapi_history')
            self.history_page.setOpenLinks(False)
            self.history_page.anchorClicked.connect(self.navigate)
            layout.addWidget(self.history_page)
            add = ContextualButton('Ajouter une observation…', form, self.history_tab)
            add.setObjectName('gemapi_add_observation')
            add.clicked.connect(lambda: create_follow_up(form, 'observations'))
            layout.addWidget(add, alignment=Qt.AlignLeft)
            tabs.insertTab(1, self.history_tab, 'Historique')
        from .photo_gallery import Gallery, SinglePhoto
        self.page = SinglePhoto(form) if family == 'photos' else Gallery(form, family)
        default_index = 2 if self.history_page is not None else tabs.count() if family in (*STRUCTURES, *SUPPORTS) else 1
        index = next((i for i in range(tabs.count()) if tabs.tabText(i) == 'Photographies'), default_index)
        if index < tabs.count() and tabs.tabText(index) == 'Photographies':
            fallback = tabs.widget(index)
            tabs.removeTab(index)
            fallback.hide()
        tabs.insertTab(index, self.page, 'Photographie' if family == 'photos' else 'Photographies')
        if family in ('prestations', 'desordres', 'cours_eau') or family in SUPPORTS:
            self.associated = QTextBrowser(tabs)
            self.associated.setObjectName('gemapi_associations')
            self.associated.setOpenLinks(False)
            self.associated.anchorClicked.connect(self.navigate)
            tabs.insertTab(1, self.associated,
                           'Objets liés' if family == 'prestations' else 'Prestations associées')
        bar = QHBoxLayout()
        consultation=family in ('prestations','desordres','observations','photos')
        if family not in STRUCTURES and not consultation and family not in SUPPORTS:
            bar.addWidget(self.browser, 1)
        else:
            bar.addStretch()
        self.shortcuts = []
        if family in TARGETS:
            from .form_relations import ContextualButton
            action = self.prestation_button = ContextualButton("Créer une prestation…", form, form)
            action.clicked.connect(self.open_prestation)
            self.shortcuts.append(action)
            bar.addWidget(action, alignment=Qt.AlignTop)
        if family == 'digues':
            trace = QPushButton("Modifier le tracé…", form)
            trace.clicked.connect(self.edit_trace)
            self.shortcuts.append(trace)
            bar.addWidget(trace, alignment=Qt.AlignTop)
        self.transfer = None
        if family in SUPPORTS:
            self.transfer = QPushButton('Changer le rattachement…', form)
            self.transfer.setToolTip('Choisir un autre parent patrimonial')
            self.transfer.setObjectName('gemapi_transfer')
            self.transfer.hide()
            self.transfer.clicked.connect(self.open_transfer)
            bar.addWidget(self.transfer, alignment=Qt.AlignTop)
        if family in SUPPORTS:
            bar.addWidget(self.reclass_button(form), alignment=Qt.AlignTop)
        bar.setContentsMargins(10,8,10,8);bar.setSpacing(8)
        if not consultation and (self.shortcuts or family not in STRUCTURES):
            form.layout().insertLayout(0, bar)
            if family in SUPPORTS:
                form.layout().insertWidget(0, self.browser)
        # Actions de l’extension : aucun script de projet et aucun formulaire imbriqué.
        self.surveillance_buttons = []
        if consultation:
            from .form_layout import PHOTO_NOTICE, PRESTATION_NOTICE, SURVEILLANCE_NOTICE
            notices = (PHOTO_NOTICE, PRESTATION_NOTICE, SURVEILLANCE_NOTICE,
                       PHOTO_NOTICE.replace('Suivi du patrimoine', 'Surveillance'),
                       SURVEILLANCE_NOTICE.replace('Suivi du patrimoine', 'Surveillance'))
            native_note = next((w for w in form.findChildren(QLabel) if w.text() in notices), None)
            if native_note is not None:
                native_note.hide()
            self.browser.hide()
            self.banner=InfoBanner(form)
            form.layout().insertWidget(0,self.banner)
            if family in ('prestations', 'desordres', 'observations'):
                action = QPushButton("Modifier dans l’extension…", form)
                action.setObjectName('gemapi_edit_in_extension')
                action.clicked.connect(self.open_in_extension)
                self.shortcuts.append(action)
                bar.addWidget(action)
                if family == 'observations':
                    bar.addWidget(self.reclass_button(form))
                if family == 'desordres':
                    creation = self.prestation_button = ContextualButton("Créer une prestation…", form, form)
                    creation.clicked.connect(self.open_prestation)
                    self.shortcuts.append(creation)
                    bar.addWidget(creation)
                    bar.addWidget(self.reclass_button(form))
                form.layout().insertLayout(1, bar)
            for group in form.findChildren(QGroupBox):
                if family=='prestations' and group.title() == 'Rattachement':
                    group.hide()
        expand_native_tabs(tabs)
        tabs.currentChanged.connect(self.tab_changed)
        form.modeChanged.connect(self.schedule)
        if self.transfer is not None:
            for signal in (form.layer().editingStarted, form.layer().editingStopped):
                signal.connect(self.schedule)
                self.connections.append(signal)
        self.featureChanged()

    def tab_changed(self, *_):
        if not self.widgets_available():
            return
        if self.tabs.currentWidget() != self.page:
            self.page.clear()
        self.schedule()

    def schedule(self, *_):
        if self.widgets_available():
            self.timer.start(0)

    def widgets_available(self):
        return not self.closed and not any(sip.isdeleted(widget) for widget in (self.form, self.tabs, self.timer))

    def reclass_button(self, form):
        from .linked_objects import DIMENSION_CHANGE
        action = QPushButton('Réorganiser…' if self.family in DIMENSION_CHANGE or self.family == 'observations'
                             else 'Reclasser…', form)
        action.setObjectName('gemapi_reclassify')
        action.clicked.connect(self.open_reclassification)
        self.shortcuts.append(action)
        return action

    def open_reclassification(self):
        from .plugin import _active_plugin
        if _active_plugin is not None:
            _active_plugin.reorganize(self.family, str(self.form.feature()['id']), self.form.layer())

    def edit_trace(self):
        from qgis.utils import iface
        from . import secteurs
        secteurs.ouvrir(iface, self.form.layer().id(), str(self.form.feature()['id']), edit_trace=True)

    def open_in_extension(self):
        if self.family == 'prestations':
            return self.open_prestation()
        from qgis.utils import iface
        from .plugin import _active_plugin
        from .surveillance import dispatch
        try:
            if _active_plugin is None or not _active_plugin.context or not _active_plugin.context.path:
                raise ValueError("Ouvrez le projet de cette édition.")
            return dispatch(iface, self.form.layer().id(), str(self.form.feature()['id']), 'éditer',
                            origin=self.form.window())
        except (ValueError, sqlite3.Error, RuntimeError) as error:
            iface.messageBar().pushWarning("Suivi du patrimoine", str(error))

    def open_prestation(self):
        from .plugin import _active_plugin
        from .native_edit import check_contextual_creation, ensure_saved
        from qgis.utils import iface
        try:
            if _active_plugin is None:
                raise ValueError("Activez gemapi-qgis.")
            if self.family == 'prestations':
                ensure_saved(self.form.layer(), for_write=False)
                _active_plugin.open_prestation(str(self.form.feature()['id']))
            elif self.family in TARGETS:
                uid = check_contextual_creation(self.form)
                _active_plugin.open_native_prestation(self.form, (self.family, uid))
            else:
                uid = check_contextual_creation(self.form)
                db = _active_plugin.session.connection()
                _active_plugin.open_native_prestation(self.form, patrimoine.parent(db, ('desordres', uid)), disorder=uid)
        except (ValueError, sqlite3.Error, OSError, RuntimeError) as error:
            iface.messageBar().pushWarning("Prestations", str(error))

    def open_transfer(self):
        from .plugin import _active_plugin
        layer = self.form.layer()
        key = str(self.form.feature()['id'])
        if _active_plugin:
            _active_plugin.open_reparent(layer, self.family, key)

    def featureChanged(self):
        if not self.widgets_available():
            return
        feature = self.form.feature()
        identity = str(feature['id']) if feature.isValid() and 'id' in feature.fields().names() else None
        if identity != getattr(self, 'identity', None):
            self.identity = identity
            self.offset = 0
            if self.history_page is not None:
                self.history_page.clear()
            if self.page is not None and hasattr(self.page, 'reset'):
                self.page.reset()
        self.schedule()

    def refresh(self, *_):
        if not self.widgets_available():
            return
        from .photo_gallery import Gallery
        from .session_data import source_path
        feature = self.form.feature()
        for button in self.shortcuts:
            if not sip.isdeleted(button):
                button.hide()
        if self.form.mode() == QgsAttributeEditorContext.AddFeatureMode or not feature.isValid():
            if self.transfer is not None:
                self.transfer.hide()
            self.browser.setText('Nouvel objet : le contexte et les mesures seront disponibles après enregistrement.')
            if self.family in STRUCTURES and self.tabs.currentWidget() == self.browser:
                self.tabs.setCurrentIndex(1)
            if self.page is not None:
                self.page.clear()
            if self.history_page is not None:
                self.history_page.clear()
            return
        objet = self.family, str(feature['id'])
        module = {'prestations': 'Prestations', 'desordres': 'Suivi du patrimoine',
                  'observations': 'Suivi du patrimoine'}.get(self.family)
        uri = QgsDataSourceUri(self.form.layer().source())
        try:
            with closing(connect(source_path(uri), 'Fiche patrimoniale', readonly=True, timeout=0.2)) as db:
                db.execute('BEGIN')
                if db.execute(f"SELECT 1 FROM {self.family} WHERE id=?", (objet[1],)).fetchone() is None:
                    self.show_unavailable('Cette fiche n’existe plus dans cette famille.', module)
                    return
                if self.family in STRUCTURES:
                    if self.tabs.currentWidget() == self.browser:
                        self.browser.setHtml(render(db, objet))
                else:
                    measures = ' · '.join(f'{label} : {val}' for label, val in geometry_details(db, objet))
                    breadcrumb=context(db,objet)
                    self.browser.setHtml(f'<small><b>Patrimoine enregistré</b></small> · {breadcrumb}'
                                         + (f'<br><small>{measures}</small>' if measures else ''))
                    if self.banner is not None:
                        if self.family == 'photos':
                            parent = patrimoine.parent(db, objet)
                            if parent:
                                module = {'prestations': 'Prestations', 'observations': 'Suivi du patrimoine'}.get(parent[0])
                        self.banner.update_context(breadcrumb,readonly=self.form.layer().readOnly(),
                                                   module=module)
                for button in self.shortcuts:
                    if sip.isdeleted(button):
                        continue
                    button.show()
                    if button is self.prestation_button:
                        button.update_availability()
                    else:
                        button.setEnabled(not self.form.layer().isEditable())
                if self.transfer is not None:
                    self.transfer.setVisible(patrimoine.parent(db, objet) is not None)
                    self.transfer.setEnabled(not self.form.layer().isEditable() and not self.form.layer().readOnly())
                if self.associated is not None and self.tabs.currentWidget() == self.associated:
                    self.associated.setHtml(associated_html(db, *objet))
                if self.history_page is not None and self.tabs.currentWidget() == self.history_tab:
                    scroll = self.history_page.verticalScrollBar()
                    position = scroll.value()
                    self.history_page.setHtml(history(db, objet[1], self.offset))
                    scroll.setValue(position)
                if self.tabs.currentWidget() == self.page and self.page.isVisible():
                    if isinstance(self.page, Gallery):
                        self.page.read_page(db, objet[1])
                    else:
                        self.page.load(db, objet[1])
            # Fermer la lecture SQLite avant le décodage des images.
            if isinstance(self.page, Gallery) and self.tabs.currentWidget() == self.page and self.page.isVisible():
                self.page.render()
        except (sqlite3.Error, ValueError):
            self.show_unavailable('Informations indisponibles. Changez d’onglet ou rouvrez la fiche.', module)

    def show_unavailable(self, message, module):
        self.browser.setText(message)
        if self.transfer is not None:
            self.transfer.hide()
        if self.banner is not None:
            self.banner.update_context(message, readonly=True, module=module)
        if self.associated is not None:
            self.associated.setText(message)
        if self.history_page is not None:
            self.history_page.setText(message)
        if self.page is not None:
            self.page.clear()

    def navigate(self, url):
        if self.closed:
            return
        pieces = url.path().split('/', 1)
        if len(pieces) != 2:
            return
        family, key = pieces
        if family == 'page' and key.isdigit():
            self.offset = int(key)
            self.refresh()
        elif family in TITLES or family in FORM_TARGETS:
            dialog = open_object(self.form, family, key, self.dialogs)
            if dialog is None and self.associated is not None and self.tabs.currentWidget() == self.associated:
                from qgis.utils import iface
                iface.messageBar().pushWarning("Associations", "Fiche indisponible dans les couches du projet.")

    def close(self):
        available = self.widgets_available()
        self.closed = True
        layer = None if sip.isdeleted(self.form) else self.form.layer()
        if self.connections and layer is not None and not sip.isdeleted(layer):
            for signal in self.connections:
                signal.disconnect(self.schedule)
        self.connections.clear()
        if not available:
            return
        self.timer.stop()
        if self.page is not None:
            self.page.clear()
        for widget in (self.browser, self.page, self.history_tab, self.associated):
            if widget is not None:
                widget.setEnabled(False)
        if self.banner is not None:self.banner.setEnabled(False)
        for button in self.surveillance_buttons:
            button.setEnabled(False)
        if self.transfer is not None:
            self.transfer.setEnabled(False)
        self.browser.setText('Activez gemapi-qgis puis rouvrez cette fiche pour consulter son contexte.')


def install(form, table):
    family = 'prestations' if table in PRESTATION_VIEWS else table
    if family not in FAMILIES:
        return
    previous = getattr(form, '_gemapi_details', None)
    if previous is not None:
        if previous.widgets_available() or previous.closed:
            return
        previous.close()
    tabs = next((w for w in form.findChildren(QTabWidget) if w.tabText(0) == 'Fiche'), None)
    if tabs is not None:
        interface = Details(form, tabs, family)
        form._gemapi_details = interface
        form.addInterface(interface)
