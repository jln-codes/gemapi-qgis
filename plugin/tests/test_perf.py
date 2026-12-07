"""Safe timing traces for the plugin."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gemapi_qgis import perf  # noqa: E402


class FakeConnection:
    def executeSql(self, _sql):
        return [[1], [2]]


class FakeMetadata:
    def createConnection(self, _info, _options):
        return FakeConnection()


class PerfTests(unittest.TestCase):
    def test_nested_spans_and_safe_query_trace(self):
        messages = []
        with patch.object(perf, "ENABLED", True), patch.object(perf, "_log", messages.append):
            with perf.measure("parent"):
                with perf.measure("child"):
                    connection = perf.connect(FakeMetadata().createConnection, "secret connection", {})
                    self.assertEqual(connection.executeSql("SELECT 'private prestation'"), [[1], [2]])
        self.assertEqual(len(messages), 4)
        self.assertIn("rows=2", messages[1])
        for message in messages[2:]:
            self.assertIn("queries=1 connections=1", message)
        self.assertNotIn("private prestation", " ".join(messages))
        self.assertNotIn("secret connection", " ".join(messages))

    def test_disabled_connection_has_no_proxy(self):
        with patch.object(perf, "ENABLED", False):
            self.assertIsInstance(perf.connect(FakeMetadata().createConnection, "connection", {}), FakeConnection)


if __name__ == "__main__":
    unittest.main()
