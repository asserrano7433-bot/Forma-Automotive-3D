import os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import storage

class StorageTests(unittest.TestCase):
    def test_audit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'model').write_bytes(b'123')
            self.assertEqual(storage.audit(p)['bytes'],3)
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(storage.audit(Path(d)/'missing')['bytes'],0)
    def test_custom_cache(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,{'FORMA_CACHE':d},clear=True):
            self.assertEqual(storage.configure_cache(),Path(d))
            self.assertEqual(os.environ['HF_HUB_CACHE'],str(Path(d)/'hub'))
    def test_preflight(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,{'FORMA_CACHE':d},clear=True):
            with self.assertRaises(ValueError): storage.preflight(10**30)
