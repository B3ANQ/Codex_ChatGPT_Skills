"""Verify instruction preservation, safe failures and repeatable activation."""
from pathlib import Path
import tempfile
import shutil
import subprocess
import sys
import unittest
from activate import activate, START, SKILL_ROOT


class ActivationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_check_does_not_create_files_then_activation_is_reusable(self):
        self.assertEqual(activate(self.root, check=True)['status'], 'activation_required')
        self.assertEqual(list(self.root.iterdir()), [])
        result = activate(self.root)
        self.assertEqual(result['status'], 'activated')
        self.assertTrue(Path(result['skill']).is_file())
        before = (self.root / 'AGENTS.md').read_bytes()
        self.assertEqual(activate(self.root)['status'], 'already_active')
        self.assertEqual((self.root / 'AGENTS.md').read_bytes(), before)
        self.assertEqual(before.count(START.encode()), 1)
        self.assertEqual([p.name for p in self.root.iterdir()], ['AGENTS.md'])

    def test_existing_bytes_and_line_endings_preserved(self):
        for original in (b'# Rules\nKeep this.\n', b'# Rules\r\nKeep this.\r\n', b'# Rules\nNo trailing newline'):
            with self.subTest(original=original):
                path = self.root / 'AGENTS.md'
                path.write_bytes(original)
                activate(self.root)
                self.assertTrue(path.read_bytes().startswith(original))
                before = path.read_bytes()
                self.assertEqual(activate(self.root, check=True)['status'], 'already_active')
                self.assertEqual(path.read_bytes(), before)

    def test_nonempty_override_receives_rule_and_base_is_untouched(self):
        base, override = self.root / 'AGENTS.md', self.root / 'AGENTS.override.md'
        base.write_text('Base rules')
        override.write_text('Override rules')
        result = activate(self.root)
        self.assertEqual(Path(result['instructions']), override.resolve())
        self.assertEqual(base.read_text(), 'Base rules')
        self.assertTrue(override.read_text().startswith('Override rules'))

    def test_empty_override_does_not_hide_base_activation(self):
        (self.root / 'AGENTS.override.md').write_bytes(b'')
        self.assertEqual(Path(activate(self.root)['instructions']).name, 'AGENTS.md')
        self.assertEqual((self.root / 'AGENTS.override.md').read_bytes(), b'')

    def test_user_edited_and_malformed_sections_are_preserved(self):
        path = self.root / 'AGENTS.md'
        activate(self.root)
        original = path.read_bytes().replace(b'Default to one agent', b'Custom user wording')
        path.write_bytes(original)
        with self.assertRaisesRegex(ValueError, 'custom edits'):
            activate(self.root)
        self.assertEqual(path.read_bytes(), original)
        path.write_text('My rules\n' + START)
        original = path.read_bytes()
        with self.assertRaisesRegex(ValueError, 'markers'):
            activate(self.root)
        self.assertEqual(path.read_bytes(), original)

    def test_symlink_and_nonfile_instructions_are_preserved(self):
        target = self.root / 'keep.md'
        target.write_text('Do not modify')
        dest = self.root / 'AGENTS.md'
        dest.symlink_to(target)
        with self.assertRaisesRegex(ValueError, 'symlink'):
            activate(self.root)
        self.assertEqual(target.read_text(), 'Do not modify')
        dest.unlink()
        dest.mkdir()
        with self.assertRaisesRegex(ValueError, 'not a file'):
            activate(self.root)
        self.assertEqual(target.read_text(), 'Do not modify')

    def test_portable_copy_uses_relative_path_and_preserves_other_skill(self):
        skill = self.root / '.agents/skills/optimize-ai-credits'
        shutil.copytree(SKILL_ROOT, skill, ignore=shutil.ignore_patterns('__pycache__'))
        rules = self.root / 'AGENTS.md'
        previous = b"<!-- manage-project:auto:start -->\nExisting management\n<!-- manage-project:auto:end -->\n"
        rules.write_bytes(previous)
        command = [sys.executable, str(skill / 'scripts/activate.py'), '--project', str(self.root)]
        subprocess.run(command, check=True, capture_output=True)
        before = rules.read_bytes()
        self.assertTrue(before.startswith(previous))
        self.assertIn(b'`.agents/skills/optimize-ai-credits/SKILL.md`', before)
        subprocess.run(command + ['--check'], check=True, capture_output=True)
        subprocess.run(command, check=True, capture_output=True)
        self.assertEqual(rules.read_bytes(), before)

    def test_missing_project_is_not_created(self):
        path = self.root / 'missing'
        with self.assertRaisesRegex(ValueError, 'existing directory'):
            activate(path)
        self.assertFalse(path.exists())


if __name__ == '__main__':
    unittest.main()
