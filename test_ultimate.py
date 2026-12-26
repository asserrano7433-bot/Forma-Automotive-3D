import unittest
from unittest.mock import patch
from pathlib import Path
import ultimate
class UltimateTests(unittest.TestCase):
    def test_pressure(self):
        self.assertEqual(ultimate.adaptive_resolution(8*1024**3,2*1024**3),64)
    def test_balanced(self):
        self.assertEqual(ultimate.adaptive_resolution(8*1024**3,4*1024**3),128)
    def test_large(self):
        self.assertEqual(ultimate.adaptive_resolution(32*1024**3,16*1024**3),256)
    def test_repair(self):
        with patch('easy_setup.run') as run:
            ultimate.repair_runtime('python',Path('.'))
            self.assertIn('onnxruntime',run.call_args.args[0])
            self.assertIn('tokenizers==0.14.1',run.call_args.args[0])
