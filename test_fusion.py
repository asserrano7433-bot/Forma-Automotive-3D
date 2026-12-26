import tempfile, unittest
from pathlib import Path
from unittest.mock import Mock, patch
import numpy as np
from PIL import Image
import fusion

class FusionTests(unittest.TestCase):
    def test_low_memory(self):
        self.assertFalse(fusion.select_profile(8*fusion.GIB,fusion.GIB)['retain'])
    def test_small_profile(self):
        self.assertEqual(fusion.select_profile(8*fusion.GIB,4*fusion.GIB)['size'],392)
    def test_batch_reuse(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'photo.png'
            Image.new('RGB',(8,8)).save(p)
            adapter=Mock()
            adapter.predict.return_value=np.ones((8,8),dtype=np.float32)
            with patch('fusion.available_memory',return_value=4*fusion.GIB):
                result=fusion.run_batch([p,p],Path(d)/'out',adapter=adapter)
            self.assertEqual(adapter.predict.call_count,2)
            adapter.close.assert_called_once()
            self.assertEqual(len(result),2)
            self.assertEqual(np.load(result[0]['depth']).shape,(8,8))
    def test_cleanup_on_error(self):
        with tempfile.TemporaryDirectory() as d:
            adapter=Mock()
            with self.assertRaises(FileNotFoundError):
                fusion.run_batch([Path(d)/'missing.png'],Path(d)/'out',adapter=adapter)
            self.assertTrue(adapter.close.called)
