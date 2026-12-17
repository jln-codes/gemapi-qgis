"""Présélection du rapport depuis la fiche native enregistrée."""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QPushButton
from qgis.core import QgsExpression
from qgis.gui import QgsAttributeEditorContext, QgsAttributeFormInterface

from .surveillance_report_data import PARENT_LABELS


class _ReportAction(QgsAttributeFormInterface):
    def __init__(self, form, family):
        super().__init__(form)
        self.form, self.family = form, family
        self.button = QPushButton("Rapports de suivi du patrimoine…", form)
        self.button.setObjectName("gemapi_surveillance_report")
        self.button.clicked.connect(self.open)
        banner = getattr(getattr(form, "_gemapi_details", None), "banner", None)
        if banner:
            banner.layout().addWidget(self.button)
        else:
            form.layout().insertWidget(0, self.button, 0, Qt.AlignRight)
        form.modeChanged.connect(self.featureChanged)
        self.featureChanged()

    def featureChanged(self, *_):
        self.button.setVisible(self.form.mode() != QgsAttributeEditorContext.AddFeatureMode
                               and self.form.feature().isValid())

    def open(self):
        from .plugin import _active_plugin
        feature = self.form.feature()
        if _active_plugin is not None and feature.isValid():
            layer = self.form.layer()
            expression = layer.displayExpression()
            context = layer.createExpressionContext()
            context.setFeature(feature)
            value = QgsExpression(expression).evaluate(context) if expression else None
            if not isinstance(value, str) or not value.strip() or value == str(feature["id"]):
                value = PARENT_LABELS.get(self.family, "Désordre")
            _active_plugin.show_report(family="surveillance", selection=(
                self.family, str(feature["id"]), value))


def install(form, family):
    if (family not in PARENT_LABELS or family == "cours_eau") and family != "desordres":
        return
    if not hasattr(form, "_gemapi_surveillance_report"):
        action = _ReportAction(form, family)
        form._gemapi_surveillance_report = action
        form.addInterface(action)
