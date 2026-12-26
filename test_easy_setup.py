import unittest
from unittest.mock import patch
from pathlib import Path
import easy_setup
class EasySetupTest(unittest.TestCase):
    def test_backend_path(self):
        with patch.dict('os.environ', {'FORMA_TRIPOSR':'~/custom'}):
            self.assertEqual(easy_setup.backend_path(),Path.home()/'custom')
    def test_python_path(self):
        self.assertIn('.venv',easy_setup.backend_python(Path('backend')).parts)
