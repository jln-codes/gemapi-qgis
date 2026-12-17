"""Parcours du dialogue installé, avec le lanceur Desktop de FORMULAIRES-02."""
import os,sys
from pathlib import Path
if 'GEMAPI_FORM02' not in os.environ:
    import subprocess
    raise SystemExit(subprocess.call([sys.executable,str(Path(__file__).with_name('qualifier_formulaires_02.py')),
                                     *sys.argv[1:],'--script',str(Path(__file__).resolve())]))
os.environ['GEMAPI_FORM03']='1'
sys.path.insert(0,str(Path(os.environ['GEMAPI_TEST_SCRIPT']).parent))
import qualifier_formulaires_02 as base
from qualifier_formulaires_02 import *


def run_reports():
    try:
        assert project.read(str(out/'Montagny de recette/prestations_demo.qgz'))
        from gemapi_qgis.report_dialog import ReportDialog
        from gemapi_qgis.report_scope import STRUCTURAL
        from gemapi_qgis.linked_objects import SUPPORTS
        dialog=ReportDialog(iface);dialog.resize(1050,760);dialog.show();settle()
        assert dialog.connection is not None,dialog.statusLabel.text()
        dialog.refresh_count();assert dialog.match_count==100
        assert dialog.reportKindCombo.count()==2
        assert set(STRUCTURAL)<=set(dialog.pickers)
        assert not set(SUPPORTS).intersection(dialog.pickers)
        grab(dialog,'preselection')
        dialog.reportKindCombo.setCurrentIndex(1)
        for combo,family in zip(dialog.group_combos,('systemes','digues','troncons_virtuels')):
            combo.setCurrentIndex(combo.findData(family))
        assert dialog.filters()['groups']==('systemes','digues','troncons_virtuels')
        picker=dialog.pickers['troncons_virtuels']
        picker.list.item(0).setCheckState(Qt.Checked);settle()
        dialog.refresh_count()
        expected=dialog.connection.executeSql(__import__('gemapi_qgis.report_data',fromlist=['build_report_query']).build_report_query(dialog.filters(),count_only=True))[0][0]
        assert dialog.match_count==expected
        dialog.mapBackgroundCombo.setCurrentIndex(dialog.mapBackgroundCombo.findData('sans'))
        dialog.refresh_count()
        grab(dialog,'troncons-regroupements')
        report['effectif_troncon']=dialog.match_count
        report['deux_types']=True
        report['groupes']=dialog.filters()['groups']
        # Le vrai processus PDF et son enregistrement final sont exercés.
        from unittest.mock import patch
        from qgis.PyQt.QtWidgets import QFileDialog
        destination=out/'dialogue-export.pdf'
        with patch.object(QFileDialog,'getSaveFileName',return_value=(str(destination),'PDF')):
            dialog.export()
        report['export_demarre']=dialog._busy
        def finish_export():
            for widget in QApplication.topLevelWidgets():
                if isinstance(widget,QMessageBox) and widget.isVisible():widget.accept()
            if dialog._busy:
                QTimer.singleShot(100,finish_export);return
            try:
                assert destination.is_file(),dialog.statusLabel.text()
                assert not errors,errors
                assert not report['demandes_python']
                report['worker_export']=True
                (out/'resultat.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
            except Exception:(out/'echec.txt').write_text(traceback.format_exc(),encoding='utf-8')
            dialog.reject();project.setDirty(False);iface.actionExit().trigger()
        QTimer.singleShot(100,finish_export)
    except Exception:
        (out/'echec.txt').write_text(traceback.format_exc()+'\n'+str(errors),encoding='utf-8')
        project.setDirty(False);iface.actionExit().trigger()

timer=QTimer(iface.mainWindow());timer.timeout.connect(monitor);timer.start(100)
QTimer.singleShot(1000,run_reports)
