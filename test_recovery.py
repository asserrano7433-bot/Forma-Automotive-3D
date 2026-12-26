import unittest
from unittest.mock import patch
from pathlib import Path
import easy_setup, visual
class RecoveryTests(unittest.TestCase):
    def test_auto_ram(self):
        for ram,expected in [(None,64),(4,64),(8,128),(16,256)]:
            with patch('ultimate.available_memory',return_value=None), patch('easy_setup.memory_bytes',return_value=None if ram is None else ram*1024**3): self.assertEqual(easy_setup.auto_resolution(),expected)
    def test_cache_hit(self):
        with patch('easy_setup.subprocess.run') as run, patch('easy_setup.run') as install:
            run.return_value.returncode=0
            easy_setup.weights('python',Path('.')); install.assert_not_called()
    def test_auto_gui(self):
        self.assertNotIn('--resolution',visual.command('reconstruct','a.jpg','new.glb','Automatic'))
    def test_missing_backend(self):
        self.assertFalse(easy_setup.healthy(Path('/nonexistent'),Path('/nonexistent/python')))
