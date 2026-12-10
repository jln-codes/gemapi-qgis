"""Synthèse en lecture seule du patrimoine enregistré d'un SE ou d'un AH."""
from collections import Counter
from contextlib import closing
from html import escape
import sqlite3

from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtWidgets import QTextBrowser, QTabWidget
from qgis.core import QgsDataSourceUri, QgsFeatureRequest, QgsProject, QgsExpression, NULL
from qgis.gui import QgsAttributeFormInterface, QgsAttributeEditorContext
from qgis.utils import iface

from .spatialite import connect
from .patrimoine import descendants

COMPONENTS = {'digues': 'Digues', 'ah_sections': 'Sections AH', 'ah_ouvrage': 'Ouvrages AH',
              'ah_stockage': 'Stockages AH'}
INVENTORY = {'parties_physiques': 'Parties physiques', 'structures_constitutives': 'Structures constitutives',
             'ouvrages_hydrauliques': 'Ouvrages hydrauliques', 'ouvrages_particuliers': 'Ouvrages particuliers',
             'equipements_mesure': 'Équipements de mesure', 'cheminements': 'Cheminements', 'vegetation': 'Végétation'}
FOLLOW = {'desordres': 'Désordres', 'observations': 'Observations', 'prestations': 'Prestations'}


def snapshot(db, table, uid):
    counts = {}
    total = Counter()
    for membre in descendants(db, (table, uid), inclure_photos=False):
        family, _ = membre.objet
        counts.setdefault(membre.composante, Counter())[family] += 1
        total[family] += 1
    if table == 'systemes':
        sql = "SELECT 'digues',id,designation,ST_Length(geom) FROM digues WHERE systeme_endiguement_id=?"
        args = (uid,)
    else:
        sql = """SELECT 'ah_sections',id,coalesce(nullif(trim(designation),''),nullif(commentaire,''),'Section'),ST_Length(geom_reference)
                 FROM ah_sections WHERE ah_id=? UNION ALL
                 SELECT 'ah_ouvrage',id,coalesce(designation,'Ouvrage'),ST_Length(geom) FROM ah_ouvrage WHERE ah_id=?
                 UNION ALL SELECT 'ah_stockage',id,designation,surface_ha FROM ah_stockage WHERE ah_id=?"""
        args = (uid, uid, uid)
    return total, counts, list(db.execute(sql + ' ORDER BY 1,3,2', args))


def number(value):
    return f'{value:,.2f}'.replace(',', ' ').replace('.', ',')


def indicator_card(title, icon, tint, values, width=33):
    icon_path = f':/images/themes/default/{icon}.svg'
    parts = [
        f'<td valign="top" width="{width}%"><table width="100%" cellspacing="0" cellpadding="3">',
        f'<tr bgcolor="{tint}"><td colspan="2"><img width="19" height="19" src="{icon_path}">'
        f' &nbsp;<b>{title}</b></td></tr>',
    ]
    for index, (label, value) in enumerate(values):
        background = '#f1f5f7' if index % 2 == 0 else '#ffffff'
        parts.append(f'<tr bgcolor="{background}"><td>{label}</td>'
                     f'<td align="right"><b>{value}</b></td></tr>')
    return ''.join(parts) + '</table></td>'


def component_table(family, rows, counts):
    is_digue = family == 'digues'
    members = [row for row in rows if row[0] == family]
    title = f'<h3>{COMPONENTS[family]} ({len(members)})</h3>'
    if not members:
        return title
    measure = 'Surface (ha)' if family == 'ah_stockage' else 'Longueur (m)'
    headings = ['Désignation', measure]
    if is_digue:
        headings.append('Tronçons')
    headings.extend(('Désordres', 'Prestations'))
    parts = [title, '<table width="98%" cellspacing="1" cellpadding="3"><tr bgcolor="#dae3e8">',
             ''.join(f'<th>{heading}</th>' for heading in headings), '</tr>']
    for index, (_, uid, designation, size) in enumerate(members):
        children = counts[(family, uid)]
        values = [number(size)]
        if is_digue:
            values.append(children.get('troncons_virtuels', 0))
        values.extend(children.get(key, 0) for key in ('desordres', 'prestations'))
        background = '#edf3f5' if index % 2 else '#ffffff'
        parts.append(f'<tr bgcolor="{background}"><td><a href="{family}/{uid}">{escape(designation)}</a></td>')
        parts.extend(f'<td align="right">{value}</td>' for value in values)
        parts.append('</tr>')
    return ''.join(parts) + '</table>'


def render(db, table, feature):
    se = table == 'systemes'
    total, counts, rows = snapshot(db, table, str(feature['id']))
    families = ('digues',) if se else ('ah_sections', 'ah_ouvrage', 'ah_stockage')
    structure = [(COMPONENTS[key], total[key]) for key in families]
    if se:
        length = sum(row[3] for row in rows)
        structure.extend((('Tronçons virtuels', total['troncons_virtuels']),
                          ('Linéaire des digues', number(length / 1000) + ' km')))
        details = [(label, feature[field]) for label, field in (
            ('Classement', 'classement'), ('Population protégée', 'population_protegee'),
            ('Niveau de protection', 'niveau_protection'))]
    else:
        m2, ha, km2 = db.execute(
            'SELECT surface_m2,surface_ha,surface_km2 FROM v_ah_surfaces WHERE ah_id=?',
            (str(feature['id']),)).fetchone()
        structure.append(('Surface des stockages', number(ha) + ' ha'))
        structure.append(('Autres unités', f'<small>{number(m2)} m² · {number(km2)} km²</small>'))
        course = db.execute("SELECT designation FROM cours_eau WHERE id=?", (str(feature['cours_eau_id']),)).fetchone()
        details = [('Catégorie', feature['categorie']), ('Cours d’eau principal', course[0] if course else None)]
    administrative = ' &nbsp; · &nbsp; '.join(
        f'{label} <b>{escape(str(value)) if value is not None and value != NULL else "—"}</b>'
        for label, value in details)
    title = 'Système d’endiguement' if se else 'Aménagement hydraulique'
    name = escape(str(feature['designation']))
    parts = [f'<small>{title}</small><h2>{name}</h2>', f'<p>{administrative}</p>' if administrative else '',
             '<table width="98%" cellspacing="3" cellpadding="0"><tr>',
             indicator_card('Patrimoine structurant' if se else 'Composantes AH',
                            'mActionMeasure' if se else 'mActionMeasureArea', '#d2e8de', structure),
             indicator_card('Inventaire patrimonial', 'mIconLayerTree', '#d4e6f4',
                            [(label, total[key]) for key, label in INVENTORY.items()]),
             indicator_card('Suivi et interventions', 'mActionIdentify', '#e7dcf1',
                            [(label, total[key]) for key, label in FOLLOW.items()]),
             '</tr></table>']
    parts.extend(component_table(family, rows, counts) for family in families)
    return ''.join(parts)


class Summary(QgsAttributeFormInterface):
    def __init__(self, form, tabs, table):
        super().__init__(form)
        self.form, self.tabs, self.table = form, tabs, table
        self.browser = QTextBrowser(tabs)
        self.browser.setAccessibleName('Synthèse du patrimoine')
        self.browser.setToolTip('Indicateurs calculés sur les données enregistrées.')
        self.browser.setOpenLinks(False)
        self.browser.anchorClicked.connect(self.open_component)
        self.timer = QTimer(self.browser)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.refresh)
        database = QgsDataSourceUri(form.layer().source()).database()
        for layer in QgsProject.instance().mapLayers().values():
            if layer.providerType() == 'spatialite' and QgsDataSourceUri(layer.source()).database() == database:
                layer.editingStopped.connect(self.timer.start)
        tabs.insertTab(0, self.browser, 'Synthèse')
        tabs.currentChanged.connect(self.refresh)
        form.modeChanged.connect(self.refresh)
        tabs.setCurrentIndex(0)
        self.featureChanged()

    def featureChanged(self):
        self.timer.start(0)

    def refresh(self, *args):
        if self.tabs.currentWidget() != self.browser:
            return
        feature = self.form.feature()
        if self.form.mode() == QgsAttributeEditorContext.AddFeatureMode or not feature.isValid():
            self.tabs.setCurrentIndex(1)
            return
        uri = QgsDataSourceUri(self.form.layer().source())
        try:
            with closing(connect(uri.database(), 'Synthèse', readonly=True, timeout=0.2)) as db:
                db.execute('BEGIN')
                self.browser.setHtml(render(db, self.table, feature))
        except (sqlite3.Error, ValueError):
            self.browser.setText("Synthèse indisponible. Rouvrez l’onglet après avoir enregistré la session.")

    def open_component(self, url):
        table, key = url.path().split('/', 1)
        source = QgsDataSourceUri(self.form.layer().source())
        for layer in QgsProject.instance().mapLayers().values():
            uri = QgsDataSourceUri(layer.source())
            if uri.database() == source.database() and uri.table() == table:
                expression = QgsExpression.createFieldEqualityExpression('id', key)
                request = QgsFeatureRequest().setFilterExpression(expression)
                feature = next(layer.getFeatures(request), None)
                if feature is not None:
                    dialog = iface.getFeatureForm(layer, feature)
                    dialog.exec_()
                    dialog.deleteLater()
                    self.refresh()
                return


def install(form, table):
    tabs = next((widget for widget in form.findChildren(QTabWidget)
                 if widget.tabText(0) == 'Fiche'), None)
    if tabs is not None and not hasattr(form, '_gemapi_summary'):
        interface = Summary(form, tabs, table)
        form._gemapi_summary = interface
        form.addInterface(interface)
