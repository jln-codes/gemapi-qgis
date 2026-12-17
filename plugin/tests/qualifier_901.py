"""Recette automatisée 901 depuis les sources, avec le Python de QGIS."""
import argparse,os,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'plugin'),str(ROOT/'plugin/tests')]
MODULES=('test_linked_contract test_record test_assistant test_assistant_validation test_assistant_linguistics '
         'test_report_data test_hydro_groups test_photo_paths test_patrimony_spatial test_simplification_reports_901 '
         'test_capture_lifecycle test_session_data test_browser_connection test_watercourse_labels').split()
VOICE_MODULES=['test_voice','test_voice_stability']

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('distribution',type=Path,nargs='?');p.add_argument('sortie',type=Path,nargs='?')
    p.add_argument('--temoin-900',type=Path);p.add_argument('--unit',action='store_true');p.add_argument('--module',choices=MODULES+VOICE_MODULES);p.add_argument('--include-voice',action='store_true');a=p.parse_args()
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    if a.module:
        # Chaque module possède son application Qt et ses fournisseurs.
        if a.module not in ('test_capture_lifecycle','test_session_data','test_voice','test_voice_stability'):
            from qgis.core import QgsApplication
            global APP
            APP=QgsApplication([],False);APP.initQgis()
        result=unittest.TextTestRunner(verbosity=2).run(unittest.TestLoader().loadTestsFromName(a.module))
        return 0 if result.wasSuccessful() else 1
    if a.unit:
        for module in MODULES+(VOICE_MODULES if a.include_voice else []):
            result=subprocess.run([sys.executable,__file__,'--module',module],cwd=ROOT)
            if result.returncode:return result.returncode
        return 0
    if not a.distribution or not a.sortie:p.error('distribution et sortie sont requises')
    output=a.sortie.resolve();output.mkdir(parents=True,exist_ok=True)
    distribution=a.distribution.resolve()
    archive,=distribution.glob('gemapi-qgis-*.zip')
    jobs=[('public',['scripts/check_public_content.py']),('public-tests',['tests/test_public_content.py']),
          ('model',['tests/model/test_simplification_901.py']),('unit',[__file__,'--unit',*(['--include-voice'] if a.include_voice else [])]),
          ('projects',['plugin/tests/qualifier_projets_901.py']),
          ('package',['plugin/tests/qualifier_distribution_901.py',str(archive),str(output)]),
          ('update',['plugin/tests/test_demo_update.py','--new-zip',str(archive),'--output',str(output)]),
          ('pdf',['plugin/tests/qualifier_rapports_901.py',str(distribution/'montagny.sqlite'),str(distribution/'prestations_demo.qgz'),str(output/'PDF')])]
    for test in ('digitize_preview','digitize_snapping','digitize_trace','type_picker'):
        jobs.append((test,['plugin/tests/test_'+test+'.py']))
    if a.temoin_900:jobs.append(('history',['tests/model/test_montagny_901.py',str(a.temoin_900.resolve()),str(distribution/'montagny.sqlite')]))
    for name,args in jobs:
        with (output/(name+'.log')).open('w',encoding='utf8') as log:
            result=subprocess.run([sys.executable,*args],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        print(name,':',result.returncode,flush=True)
        if result.returncode:return result.returncode
    return 0
if __name__=='__main__':sys.exit(main())
