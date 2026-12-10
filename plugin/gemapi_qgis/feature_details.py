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
from qgis.PyQt.QtWidgets import QTextBrowser, QTabWidget, QPushButton, QLabel
from qgis.core import QgsDataSourceUri
from qgis.gui import QgsAttributeFormInterface, QgsAttributeEditorContext

from . import patrimoine
from .admin_dashboard import number, indicator_card, INVENTORY, FOLLOW
from .form_catalog import FORM_TARGETS, TITLES, RELATIONS
from .linked_objects import SUPPORTS
from .spatialite import connect

STRUCTURES = ('digues', 'ah_sections', 'ah_ouvrage', 'ah_stockage', 'sites_terrestres')
FAMILIES = (*STRUCTURES, *SUPPORTS, 'desordres', 'observations', 'photos', 'prestations')
PAGE_SIZE = 25


def text(value):
    return escape(str(value)) if value is not None else '—'


def date_label(value):
    if value and len(value) == 10:
        return '/'.join(reversed(value.split('-')))
    return str(value or '—')


def designation(db, objet):
    row = db.execute('SELECT designation FROM v_objets_patrimoine WHERE famille=? AND objet_id=?', objet).fetchone()
    return row[0] if row else TITLES.get(objet[0], 'Objet')


def link(db, objet):
    label = FORM_TARGETS[objet[0]].label if objet[0] in FORM_TARGETS else TITLES.get(objet[0], objet[0])
    return f'<a href="{objet[0]}/{objet[1]}">{text(label)} · {text(designation(db, objet))}</a>'


def context(db, objet):
    ancestors = patrimoine.ancetres(db, objet)
    if ancestors:
        return ' &nbsp;›&nbsp; '.join(link(db, row[:2]) for row in reversed(ancestors))
    if objet[0] in ('ouvrages_particuliers', 'equipements_mesure'):
        return 'Objet autonome'
    if objet[0] == 'sites_terrestres':
        return 'Site terrestre · racine patrimoniale'
    return 'Aucun parent enregistré'


def geometry_details(db, objet):
    family, uid = objet
    if family == 'ah_stockage':
        row = db.execute('SELECT surface_ha,surface_m2,surface_km2 FROM ah_stockage WHERE id=?', (uid,)).fetchone()
        return [('Surface', f'{number(row[0])} ha · {number(row[1])} m² · {number(row[2])} km²')] if row else []
    if family not in FORM_TARGETS:
        return []
    column = FORM_TARGETS[family].geometry
    row = db.execute(f'SELECT ST_Dimension({column}),ST_Length({column}),ST_Area({column}),'
                     f'ST_NumGeometries({column}) FROM {family} WHERE id=?', (uid,)).fetchone()
    if not row:
        return []
    dimension, length, area, parts = row
    if dimension == 1:
        measure = number(length / 1000) + ' km' if length >= 1000 else number(length) + ' m'
        return [('Tracé propre' if family == 'digues' else 'Longueur géométrique', measure)]
    if dimension == 2:
        return [('Surface géométrique', f'{number(area / 10000)} ha · {number(area)} m²')]
    if dimension == 0 and parts > 1:
        return [('Points de la géométrie', str(parts))]
    return []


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
        course = db.execute('SELECT c.nom FROM digues d JOIN cours_eau c ON c.id=d.cours_eau_id WHERE d.id=?', (uid,)).fetchone()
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
        inventory = {'troncons_virtuels':'Tronçons virtuels', **inventory}
    parts.extend(('<table width="98%" cellspacing="3"><tr>',
                  indicator_card('Inventaire associé', 'mIconLayerTree', '#d4e6f4',
                                 [(title, total[key]) for key, title in inventory.items()], width=50),
                  indicator_card('Suivi direct et indirect', 'mActionIdentify', '#e7dcf1',
                                 [(title, total[key]) for key, title in FOLLOW.items()], width=50), '</tr></table>',
                  '<p><small>Suivi agrégé de cet objet et de son patrimoine secondaire, dédupliqué par famille et UUID. '
                  'Désordres tous états confondus. Les listes de l’onglet Relations correspondent aux liens directs.</small></p>'))
    return ''.join(parts)


def observation_rows(db, uid, offset=0, limit=PAGE_SIZE):
    return db.execute('''SELECT o.id,o.date_observation,o.observateur,o.designation,u.libelle,o.evolution,
                         s.libelle,o.suite,(SELECT count(*) FROM photos p WHERE p.observation_id=o.id)
                         FROM observations o LEFT JOIN urgences u ON u.id=o.urgence_id
                         LEFT JOIN suites_apporter s ON s.id=o.suite_apporter_id
                         WHERE o.desordre_id=? ORDER BY o.date_observation DESC,o.id LIMIT ? OFFSET ?''',
                      (uid, limit, offset)).fetchall()


def history(db, uid, offset=0):
    total, = db.execute('SELECT count(*) FROM observations WHERE desordre_id=?', (uid,)).fetchone()
    rows = observation_rows(db, uid, offset)
    parts = [f'<h3>Historique des observations ({total})</h3>']
    if not rows:
        return '<p>Aucune observation enregistrée pour ce désordre.</p>'
    parts.append('<p>De la plus récente à la plus ancienne. À date égale, ordre stable des fiches.</p>')
    for index, (key, date, observer, label, urgency, evolution, suite, action, photos) in enumerate(rows):
        latest = index == 0 and offset == 0
        parts.append(f'<table width="98%" cellpadding="5"><tr bgcolor="{"#d2e8de" if latest else "#edf3f5"}"><td>'
                     f'{"<b>Dernière observation</b> · " if latest else ""}<a href="observations/{key}">{date_label(date)}'
                     f' · {text(label or "Observation")}</a><br>Observateur : {text(observer)} · Photographies : {photos}'
                     f'<br>{"Urgence de la dernière observation" if latest else "Urgence"} : <b>{text(urgency)}</b>'
                     f'<br>Évolution : {text(evolution)}<br>Suite à apporter : {text(suite)}'
                     f'<br>Suite : {text(action)}</td></tr></table><br>')
    if offset:
        parts.append(f'<a href="page/{max(0, offset-PAGE_SIZE)}">← Plus récentes</a> &nbsp; ')
    if offset + PAGE_SIZE < total:
        parts.append(f'<a href="page/{offset+PAGE_SIZE}">Plus anciennes →</a>')
    return ''.join(parts)


def open_object(form, family, uid, dialogs):
    """Ouvrir une fiche séparée, sans toucher au tampon d'édition du parent."""
    from qgis.utils import iface
    from .form_relations import sources, request_equal
    candidates = sources(form.layer(), family)
    for layer in candidates:
        feature = next(layer.getFeatures(request_equal('id', uid)), None)
        if feature is not None:
            dialog = iface.getFeatureForm(layer, feature)
            dialog.setObjectName('gemapi_context_dialog')
            dialog.setAttribute(Qt.WA_DeleteOnClose)
            dialogs.add(dialog)
            dialog.finished.connect(lambda *_, d=dialog: dialogs.discard(d))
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
        self.browser.anchorClicked.connect(self.navigate)
        self.timer = QTimer(self.browser)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.refresh)
        self.page = None
        if family in STRUCTURES:
            tabs.insertTab(0, self.browser, 'Synthèse')
            tabs.setCurrentIndex(0)
        else:
            self.browser.setFixedHeight(65)
            form.layout().insertWidget(0, self.browser)
        if family == 'desordres':
            self.page = QTextBrowser(tabs)
            self.page.setObjectName('gemapi_history')
            self.page.setOpenLinks(False)
            self.page.anchorClicked.connect(self.navigate)
            tabs.insertTab(1, self.page, 'Historique')
        elif family in ('observations','prestations','photos'):
            from .photo_gallery import Gallery
            self.page = Gallery(form, family)
            tabs.insertTab(1, self.page, 'Photographies')
        self.refresh_button = QPushButton('Actualiser les informations enregistrées', form)
        form.layout().insertWidget(1 if family not in STRUCTURES else 0, self.refresh_button)
        self.refresh_button.clicked.connect(self.refresh)
        # Actions de l’extension : aucun script de projet et aucun formulaire imbriqué.
        from .surveillance_data import PARENTS
        from qgis.PyQt.QtWidgets import QHBoxLayout
        self.surveillance_buttons = []
        operations = [('Signaler un désordre', 'signaler'), ('Consigner une visite', 'visiter')] if family in PARENTS else (
            [('Modifier le désordre', 'éditer'), ('Ajouter une observation', 'visiter')] if family == 'desordres' else
            [('Corriger / ajouter des photographies', 'éditer')] if family == 'observations' else [])
        if operations:
            bar = QHBoxLayout()
            for title, operation in operations:
                button = QPushButton(title, form)
                button.clicked.connect(lambda _, op=operation: self.surveillance(op))
                bar.addWidget(button); self.surveillance_buttons.append(button)
            form.layout().insertLayout(2, bar)
        if family == 'prestations':
            from .form_layout import PRESTATION_NOTICE
            native_note = next((w for w in form.findChildren(QLabel) if w.text()==PRESTATION_NOTICE), None)
            if native_note is not None:
                # La même note native reste disponible sans extension ; avec le
                # contexte actif, elle conserve sa place en tête de la fiche.
                native_note.setParent(form)
                native_note.setWordWrap(True)
                form.layout().insertWidget(0, native_note)
                native_note.show()
        tabs.currentChanged.connect(self.refresh)
        form.modeChanged.connect(self.schedule)
        form.attributeChanged.connect(self.pending)
        from qgis.core import QgsProject
        source = QgsDataSourceUri(form.layer().source()).database()
        for layer in QgsProject.instance().mapLayers().values():
            if layer.providerType() == 'spatialite' and QgsDataSourceUri(layer.source()).database() == source:
                # Receiver owned by the browser: Qt disconnects when the form dies.
                layer.editingStopped.connect(self.timer.start)
                self.connections.append(layer)
        self.featureChanged()

    def schedule(self, *_):
        if not self.closed:
            self.timer.start(0)

    def surveillance(self, operation):
        from .suivi import ouvrir
        from qgis.utils import iface
        if self.closed or self.form.mode() == QgsAttributeEditorContext.AddFeatureMode:
            iface.messageBar().pushWarning('Surveillance', 'Enregistrez le patrimoine avant de démarrer son suivi.')
            return
        ouvrir(iface, self.form.layer().id(), str(self.form.feature()['id']), operation)

    def pending(self, *_):
        self.refresh_button.setText('Informations enregistrées · actualiser après validation')

    def featureChanged(self):
        self.offset = 0
        if self.page is not None and hasattr(self.page, 'reset'):
            self.page.reset()
        self.schedule()

    def refresh(self, *_):
        if self.closed or sip.isdeleted(self.form):
            return
        feature = self.form.feature()
        if self.form.mode() == QgsAttributeEditorContext.AddFeatureMode or not feature.isValid():
            self.browser.setText('Nouvel objet : le contexte et les mesures seront disponibles après enregistrement.')
            if self.family in STRUCTURES and self.tabs.currentWidget() == self.browser:
                self.tabs.setCurrentIndex(1)
            if self.page is not None:
                if hasattr(self.page, 'clear'): self.page.clear()
            return
        objet = self.family, str(feature['id'])
        uri = QgsDataSourceUri(self.form.layer().source())
        try:
            with closing(connect(uri.database(), 'Fiche patrimoniale', readonly=True, timeout=0.2)) as db:
                db.execute('BEGIN')
                if self.family in STRUCTURES:
                    if self.tabs.currentWidget() == self.browser:
                        self.browser.setHtml(render(db, objet))
                else:
                    measures = ' · '.join(f'{label} : {val}' for label, val in geometry_details(db, objet))
                    self.browser.setHtml(f'<b>Contexte patrimonial enregistré</b><br>{context(db, objet)}'
                                         f'<br><small>{measures}</small>')
                if self.page is not None and self.tabs.currentWidget() == self.page:
                    if self.family == 'desordres':
                        self.page.setHtml(history(db, objet[1], self.offset))
                    else:
                        self.page.load(db, objet[1])
            self.refresh_button.setText('Actualiser les informations enregistrées')
        except (sqlite3.Error, ValueError):
            self.browser.setText('Informations indisponibles. Enregistrez la session puis actualisez.')
            if self.page is not None and hasattr(self.page, 'clear'): self.page.clear()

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
            open_object(self.form, family, key, self.dialogs)

    def close(self):
        self.closed = True
        self.timer.stop()
        for layer in self.connections:
            if not sip.isdeleted(layer):
                try: layer.editingStopped.disconnect(self.timer.start)
                except (TypeError, RuntimeError): pass
        for widget in (self.browser, self.page, self.refresh_button):
            if widget is not None:
                widget.setEnabled(False)
        for button in self.surveillance_buttons:
            button.setEnabled(False)
        self.browser.setText('Activez gemapi-qgis puis rouvrez cette fiche pour consulter son contexte.')


def install(form, table):
    family = 'prestations' if table == 'qgis_prestations_fiches' else table
    if family not in FAMILIES or hasattr(form, '_gemapi_details'):
        return
    tabs = next((w for w in form.findChildren(QTabWidget) if w.tabText(0) == 'Fiche'), None)
    if tabs is not None:
        interface = Details(form, tabs, family)
        form._gemapi_details = interface
        form.addInterface(interface)
