"""Comparer la création d'un formulaire minimal pour trois widgets natifs QGIS."""
from statistics import median
from time import perf_counter

from qgis.core import (Qgis, QgsApplication, QgsAttributeEditorHtmlElement,
                       QgsAttributeEditorQmlElement, QgsAttributeEditorTextElement,
                       QgsFeature, QgsVectorLayer)
from qgis.gui import QgsAttributeForm, QgsGui
from qgis.PyQt.QtWidgets import QWidget


def measure(element_class, setter, content):
    layer = QgsVectorLayer('None?field=nom:string', 'Essai', 'memory')
    feature = QgsFeature(layer.fields())
    feature['nom'] = 'Montagny'
    config = layer.editFormConfig()
    config.setLayout(Qgis.AttributeFormLayout.DragAndDrop)
    root = config.invisibleRootContainer()
    element = element_class('Synthèse', root)
    getattr(element, setter)(content)
    root.addChildElement(element)
    layer.setEditFormConfig(config)
    samples = []
    for _ in range(4):
        start = perf_counter()
        form = QgsAttributeForm(layer, feature)
        form.show()
        QgsApplication.processEvents()
        samples.append(1000 * (perf_counter() - start))
        types = {w.metaObject().className() for w in form.findChildren(QWidget)}
        form.close()
        del form
    print(element_class.__name__, 'premier (ms)', round(samples[0], 1),
          'médiane suivante (ms)', round(median(samples[1:]), 1),
          types.intersection({'QLabel', 'QgsWebView', 'QQuickWidget'}), flush=True)


if __name__ == '__main__':
    app = QgsApplication([], False)
    app.initQgis()
    QgsGui.editorWidgetRegistry().initEditors()
    measure(QgsAttributeEditorTextElement, 'setText', 'Patrimoine [% "nom" %]')
    measure(QgsAttributeEditorHtmlElement, 'setHtmlCode', '<h3>Patrimoine</h3>')
    measure(QgsAttributeEditorQmlElement, 'setQmlCode', 'import QtQuick 2.0\nText { text: "Patrimoine" }')
    app.exitQgis()
