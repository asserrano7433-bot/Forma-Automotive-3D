import unittest
import trimesh
from reference_lock import silhouette_audit
class AuditTests(unittest.TestCase):
    def test_missing_reference(self):
        self.assertIsNone(silhouette_audit(trimesh.Scene(trimesh.creation.box()),None))
