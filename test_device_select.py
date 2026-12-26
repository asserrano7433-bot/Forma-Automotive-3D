import unittest
from unittest.mock import patch
from types import SimpleNamespace
from device_select import select_device
class DeviceTests(unittest.TestCase):
    def test_cuda(self):
        with patch('device_select.subprocess.run',return_value=SimpleNamespace(returncode=0)):
            self.assertEqual(select_device('auto','python','.'),'cuda')
    def test_fallback(self):
        with patch('device_select.subprocess.run',side_effect=OSError):
            self.assertEqual(select_device('auto','python','.'),'cpu')
    def test_explicit(self):
        self.assertEqual(select_device('cpu','python','.'),'cpu')
