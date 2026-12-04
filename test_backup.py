import tempfile
import unittest
from pathlib import Path
from backup import snapshot, verify, restore

class BackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        (self.source / "hello.txt").write_text("hello")
        self.snap = self.root / "snapshot"
    def test_roundtrip(self):
        snapshot(self.source, self.snap)
        self.assertTrue(verify(self.snap))
        restored = self.root / "restored"
        restore(self.snap, restored)
        self.assertEqual((restored / "hello.txt").read_text(), "hello")
    def test_corruption(self):
        snapshot(self.source, self.snap)
        (self.snap / "data/hello.txt").write_text("changed")
        self.assertFalse(verify(self.snap))
        with self.assertRaises(ValueError):
            restore(self.snap, self.root / "restored")
    def test_existing_destination(self):
        snapshot(self.source, self.snap)
        with self.assertRaises(ValueError):
            snapshot(self.source, self.snap)
    def test_nested_destination(self):
        with self.assertRaises(ValueError):
            snapshot(self.source, self.source / "backup")
    def test_extra_file(self):
        snapshot(self.source, self.snap)
        (self.snap / "data/extra").touch()
        self.assertFalse(verify(self.snap))
    def test_symlink(self):
        (self.source / "link").symlink_to("hello.txt")
        with self.assertRaises(ValueError):
            snapshot(self.source, self.snap)

if __name__ == "__main__":
    unittest.main()
