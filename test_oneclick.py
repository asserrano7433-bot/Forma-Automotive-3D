import unittest, subprocess
from unittest.mock import patch
from pathlib import Path
import oneclick
class OneClickTests(unittest.TestCase):
    def test_hardware(self):
        with patch('oneclick.platform.system',return_value='Darwin'), patch('oneclick.platform.machine',return_value='arm64'), patch('oneclick.easy_setup.memory_bytes',return_value=8*1024**3), patch('ultimate.available_memory',return_value=4*1024**3):
            h=oneclick.hardware()
            self.assertTrue(h['apple_silicon'])
            self.assertEqual(h['resolution'],128)
            self.assertEqual(h['device'],'cpu')
    def test_retry(self):
        with patch('oneclick.easy_setup.ensure_ready',side_effect=[subprocess.CalledProcessError(1,'pip'),None]) as run, patch('oneclick.time.sleep'):
            oneclick.prepare(Path('backend'))
            self.assertEqual(run.call_count,2)
    def test_no_retry_on_preflight(self):
        with patch('oneclick.easy_setup.ensure_ready',side_effect=ValueError('disk full')) as run:
            with self.assertRaises(ValueError): oneclick.prepare(Path('backend'))
            self.assertEqual(run.call_count,1)
    def test_bounded_failure(self):
        with patch('oneclick.easy_setup.ensure_ready',side_effect=subprocess.CalledProcessError(1,'pip')) as run, patch('oneclick.time.sleep'):
            with self.assertRaises(subprocess.CalledProcessError): oneclick.prepare(Path('backend'))
            self.assertEqual(run.call_count,2)
