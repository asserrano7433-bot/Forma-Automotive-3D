import unittest, os
from unittest.mock import patch
import reconstruction
class PerformanceTests(unittest.TestCase):
    def test_cpu_threads_bounded(self):
        with patch.dict(os.environ,{},clear=True), patch('reconstruction.os.cpu_count',return_value=16):
            self.assertEqual(reconstruction.inference_env('cpu')['OMP_NUM_THREADS'],'4')
    def test_user_override(self):
        with patch.dict(os.environ,{'OMP_NUM_THREADS':'2'},clear=True):
            self.assertEqual(reconstruction.inference_env('cpu')['OMP_NUM_THREADS'],'2')
    def test_gpu_unchanged(self):
        with patch.dict(os.environ,{},clear=True):
            self.assertEqual(reconstruction.inference_env('mps'),{})
