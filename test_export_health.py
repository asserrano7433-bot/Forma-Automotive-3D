import unittest
from unittest.mock import patch
from pathlib import Path
import export_health

class ExportHealthTests(unittest.TestCase):
    def test_healthy_no_install(self):
        with patch('export_health.export_ready',return_value=True), patch('easy_setup.run') as run:
            export_health.repair_export('python',Path('.'))
            run.assert_not_called()
    def test_repair(self):
        with patch('export_health.export_ready',side_effect=[False,True]), patch('easy_setup.run') as run:
            export_health.repair_export('python',Path('.'))
            self.assertIn('trimesh>=4.5,<5',run.call_args.args[0])
    def test_real_export(self):
        import sys
        self.assertTrue(export_health.export_ready(sys.executable,Path('.')))
