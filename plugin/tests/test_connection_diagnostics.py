"""Connection stages keep short user messages and no source paths."""
from pathlib import Path
import sqlite3
import unittest
from unittest.mock import patch, Mock

from plugin.gemapi_qgis.project_context import qualify
from plugin.gemapi_qgis.spatialite import load_spatialite, SpatialiteLoadError


class Diagnostics(unittest.TestCase):
    def test_source_stages(self):
        cases = ((FileNotFoundError('private'), 'Source absente ou inaccessible.'),
                 (sqlite3.OperationalError('private'), 'Connexion SQLite impossible.'),
                 (SpatialiteLoadError('private'), 'Chargement SpatiaLite impossible.'),
                 (ValueError('private'), 'Qualification du modèle impossible.'))
        for error, expected in cases:
            for project in (False, True):
                with self.subTest(error=type(error), project=project), patch(
                        'plugin.gemapi_qgis.project_context._source', side_effect=error):
                    result = qualify([Path('fiction.sqlite')], project=project)
                    self.assertIsNone(result.path)
                    self.assertEqual(result.reason, expected)

    def test_load_failure_keeps_cause_and_disables_loading(self):
        db = Mock()
        cause = sqlite3.OperationalError('loader details')
        db.load_extension.side_effect = cause
        with self.assertRaises(SpatialiteLoadError) as error:
            load_spatialite(db)
        self.assertIs(error.exception.__cause__, cause)
        self.assertEqual(db.enable_load_extension.call_args_list[-1].args, (False,))
