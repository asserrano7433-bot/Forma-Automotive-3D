import unittest, os
from unittest.mock import patch
from pathlib import Path
import easy_setup
class PathTests(unittest.TestCase):
    def test_mac_paths(self):
        with patch('easy_setup.platform.system',return_value='Darwin'):
            paths=easy_setup.tool_env('/tmp/backend/.venv/bin/python')['PATH'].split(os.pathsep)
            self.assertEqual(paths[0],str(Path('/tmp/backend/.venv/bin').resolve()))
            self.assertIn('/opt/homebrew/bin',paths)
