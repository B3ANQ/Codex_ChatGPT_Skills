"""Offline behavior checks for continuity, preservation and stale saves."""
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from checkpoint import inspect, save, MAX_BODY_BYTES, MISSING

BODY = "# Sample\n\n- DEC-01: Keep existing API.\n- Next: verify current tests.\n"
RECORD = "PROJECT_BRAIN.md"
HELPER = Path(__file__).with_name("checkpoint.py")


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.path = self.root / RECORD

    def tearDown(self):
        self.temp.cleanup()

    def create(self):
        result = save(self.root, RECORD, MISSING, BODY)
        self.assertEqual(result["status"], "created")
        self.assertTrue(result["verified"])
        return result

    def test_read_missing_then_save_and_resume_in_fresh_process(self):
        self.assertEqual(inspect(self.root)["revision"], MISSING)
        self.assertEqual(list(self.root.iterdir()), [])
        result = self.create()
        fresh = subprocess.run([sys.executable, str(HELPER), "--project", str(self.root), "read"],
                               check=True, capture_output=True, text=True)
        recovered = json.loads(fresh.stdout)
        self.assertEqual(recovered["revision"], result["revision"])
        self.assertEqual(recovered["checkpoint"]["body"], BODY)
        self.assertEqual(recovered["status"], "present")
        self.assertEqual([p.name for p in self.root.iterdir()], [RECORD])

    def test_cli_save_reread_and_unchanged(self):
        command = [sys.executable, str(HELPER), "--project", str(self.root), "save",
                   "--expected", MISSING, "--body", "-"]
        result = json.loads(subprocess.run(command, input=BODY, text=True,
                                            check=True, capture_output=True).stdout)
        raw = self.path.read_bytes()
        before = self.path.stat().st_mtime_ns
        same = save(self.root, RECORD, result["revision"], BODY)
        self.assertEqual(same["status"], "unchanged")
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(self.path.stat().st_mtime_ns, before)

    def test_update_preserves_user_record_and_mode(self):
        first = self.create()
        self.path.chmod(0o640)
        body = BODY + "- Verified: local tests pass.\n"
        updated = save(self.root, RECORD, first["revision"], body)
        self.assertNotEqual(first["revision"], updated["revision"])
        self.assertEqual(inspect(self.root)["checkpoint"]["body"], body)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o640)
        self.assertEqual([p.name for p in self.root.iterdir()], [RECORD])

    def test_stale_writer_cannot_overwrite_newer_progress(self):
        first = self.create()
        updated = save(self.root, RECORD, first["revision"], BODY + "- New decision.\n")
        raw = self.path.read_bytes()
        for revision in (first["revision"], MISSING):
            with self.assertRaisesRegex(ValueError, "changed"):
                save(self.root, RECORD, revision, "Stale body")
            self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(inspect(self.root)["revision"], updated["revision"])
        self.assertEqual([p.name for p in self.root.iterdir()], [RECORD])

    def test_unmanaged_and_corrupt_documents_preserved(self):
        for text in ("# Existing project notes\nKeep this.", "<!-- brain:checkpoint:v1 {bad} -->\nnotes"):
            self.path.write_text(text)
            raw = self.path.read_bytes()
            with self.assertRaises(ValueError):
                inspect(self.root)
            with self.assertRaises(ValueError):
                save(self.root, RECORD, MISSING, BODY)
            self.assertEqual(self.path.read_bytes(), raw)

    def test_lock_is_respected_and_not_removed(self):
        first = self.create()
        lock = self.root / ("." + RECORD + ".brain.lock")
        lock.write_text("Another owner")
        raw = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "lock"):
            save(self.root, RECORD, first["revision"], "Another update")
        self.assertEqual(lock.read_text(), "Another owner")
        self.assertEqual(self.path.read_bytes(), raw)

    def test_failed_replace_preserves_previous_verified_checkpoint(self):
        first = self.create()
        raw = self.path.read_bytes()
        with patch("checkpoint.os.replace", side_effect=OSError("simulated write failure")):
            with self.assertRaises(OSError):
                save(self.root, RECORD, first["revision"], "Incomplete save")
        self.assertEqual(self.path.read_bytes(), raw)
        self.assertEqual(inspect(self.root)["revision"], first["revision"])
        self.assertEqual([p.name for p in self.root.iterdir()], [RECORD])

    def test_path_escape_symlinks_and_oversize_blocked(self):
        for name in ("../PROJECT_BRAIN.md", "missing/PROJECT_BRAIN.md", "AGENTS.md", "/PROJECT_BRAIN.md"):
            with self.assertRaises(ValueError):
                save(self.root, name, MISSING, BODY)
        for body in ("", "é" * MAX_BODY_BYTES):
            with self.assertRaises(ValueError):
                save(self.root, RECORD, MISSING, body)
        self.assertEqual(list(self.root.iterdir()), [])
        other = self.root / "other.md"
        other.write_text("do not change")
        self.path.symlink_to(other)
        with self.assertRaisesRegex(ValueError, "symlink"):
            save(self.root, RECORD, MISSING, BODY)
        self.assertEqual(other.read_text(), "do not change")

    def test_nested_existing_directory(self):
        (self.root / "docs").mkdir()
        name = "docs/PROJECT_BRAIN.md"
        result = save(self.root, name, MISSING, BODY)
        self.assertEqual(inspect(self.root, name)["revision"], result["revision"])
        self.assertFalse(self.path.exists())

    @unittest.skipUnless(shutil.which("git"), "Git not available")
    def test_git_branch_head_and_dirty_hints_across_sessions(self):
        def git(*args):
            return subprocess.run(["git", "-C", str(self.root), *args],
                                  check=True, capture_output=True, text=True).stdout.strip()

        git("-c", "init.defaultBranch=main", "init", "-q")
        tracked = self.root / "source.txt"
        tracked.write_text("first")
        git("add", "source.txt")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-q", "--no-gpg-sign", "-m", "baseline")
        first = self.create()
        state = inspect(self.root)
        self.assertEqual(state["live_git"]["branch"], "main")
        self.assertFalse(state["live_git"]["dirty"], "Do not count checkpoint alone as dirty source")
        self.assertEqual(state["checkpoint"]["metadata"]["git"]["head"], git("rev-parse", "HEAD"))
        tracked.write_text("changed")
        self.assertTrue(inspect(self.root)["live_git"]["dirty"])
        git("add", "source.txt")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "-q", "--no-gpg-sign", "-m", "new source")
        git("checkout", "-q", "-b", "next")
        current = inspect(self.root)
        self.assertTrue(any("HEAD changed" in msg for msg in current["warnings"]))
        self.assertTrue(any("Branch changed" in msg for msg in current["warnings"]))
        self.assertEqual(save(self.root, RECORD, first["revision"], BODY)["status"], "unchanged")
        self.assertEqual(inspect(self.root)["revision"], first["revision"])


if __name__ == "__main__":
    unittest.main()
