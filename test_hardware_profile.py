import unittest
from unittest.mock import patch
from hardware_profile import profile
class HardwareTests(unittest.TestCase):
    def test_cpu_fallback(self):
        with patch.dict('sys.modules',{'torch':None}):
            p=profile()
        self.assertEqual(p['torch_devices'],['cpu'])
        self.assertEqual(p['recommended_backend'],'cpu')
        self.assertGreaterEqual(p['logical_cpus'],1)
