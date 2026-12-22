"""Offline behavior tests; synthetic SHA-shaped pins are NOT real action commits."""
import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from scaffold_ci import gate_script, install, render, unique_fields


def plan():
    return {
        "checkout": "actions/checkout@" + "a" * 40,
        "merge_queue": False,
        "jobs": [{
            "id": "api", "runner": "ubuntu-latest", "directory": ".",
            "timeout_minutes": 15,
            "setup": [{"uses": "actions/setup-python@" + "b" * 40,
                       "with": {"python-version": "3.12"}}],
            "steps": [{"name": "Tests", "kind": "test", "run": "python3 -m unittest discover -s tests"}],
        }],
    }


class ScaffoldTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.target = self.root / ".github/workflows/ci.yml"

    def tearDown(self):
        self.temp.cleanup()

    def test_preview_then_create_and_idempotent(self):
        config = plan()
        preview = install(config, self.root)
        self.assertEqual(preview["status"], "preview")
        self.assertEqual(list(self.root.iterdir()), [])
        created = install(config, self.root, apply=True)
        self.assertEqual(created["status"], "created")
        before = self.target.read_bytes()
        self.assertEqual(before, preview["workflow"].encode())
        self.assertEqual(install(config, self.root, apply=True)["status"], "already_present")
        self.assertEqual(before, self.target.read_bytes())

    def test_conflict_preserves_workflow(self):
        self.target.parent.mkdir(parents=True)
        original = b"name: Existing\n"
        self.target.write_bytes(original)
        for kwargs in ({}, {"apply": True, "allow_existing": True}):
            with self.assertRaisesRegex(ValueError, "differs"):
                install(plan(), self.root, **kwargs)
        self.assertEqual(self.target.read_bytes(), original)

    def test_other_workflow_requires_review_and_is_preserved(self):
        self.target.parent.mkdir(parents=True)
        other = self.target.parent / "review.yml"
        other.write_bytes(b"name: Review\n")
        self.assertEqual(install(plan(), self.root)["existing_workflows"], ["review.yml"])
        with self.assertRaisesRegex(ValueError, "require review"):
            install(plan(), self.root, apply=True)
        self.assertFalse(self.target.exists())
        install(plan(), self.root, apply=True, allow_existing=True)
        self.assertEqual(other.read_bytes(), b"name: Review\n")

    def test_invalid_plans_fail_without_writes(self):
        cases = []
        p = plan(); p["checkout"] = "actions/checkout@v6"; cases.append(p)
        p = plan(); p["jobs"][0]["steps"][0]["kind"] = "command"; cases.append(p)
        p = plan(); p["jobs"][0]["steps"][0]["run"] = ""; cases.append(p)
        p = plan(); p["jobs"][0]["steps"][0]["run"] = 'echo "${{ github.event.pull_request.title }}"'; cases.append(p)
        p = plan(); p["jobs"][0]["setup"][0]["with"]["token"] = "placeholder"; cases.append(p)
        p = plan(); p["jobs"][0]["directory"] = "../"; cases.append(p)
        p = plan(); p["jobs"][0]["directory"] = "not-created"; cases.append(p)
        p = plan(); p["jobs"][0]["runner"] = "self-hosted"; cases.append(p)
        p = plan(); p["jobs"].append(copy.deepcopy(p["jobs"][0])); cases.append(p)
        p = plan(); p["jobs"][0]["id"] = "ci_gate"; cases.append(p)
        for case in cases:
            with self.subTest(case=case):
                with self.assertRaises(ValueError):
                    install(case, self.root, apply=True)
                self.assertEqual(list(self.root.iterdir()), [])

    def test_directory_and_workflow_symlinks_refused(self):
        path = self.root / "source"
        path.mkdir()
        (self.root / "linked").symlink_to(path, target_is_directory=True)
        cfg = plan(); cfg["jobs"][0]["directory"] = "linked"
        with self.assertRaisesRegex(ValueError, "symlink"):
            install(cfg, self.root, apply=True)
        (self.root / ".github").symlink_to(path, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
            install(plan(), self.root, apply=True)
        self.assertEqual(list(path.iterdir()), [])

    def test_duplicate_json_field(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            json.loads('{"jobs":[],"jobs":[]}', object_pairs_hook=unique_fields)

    def test_multi_job_gate_actual_shell_behavior(self):
        # Exercise the actual command, not just generated text.
        for first, second, expected in (
            ("success", "success", 0), ("failure", "success", 1),
            ("success", "skipped", 1), ("cancelled", "success", 1),
            ("", "success", 1),
        ):
            with self.subTest(results=(first, second)):
                proc = subprocess.run(["bash", "-c", gate_script(2)],
                                      env={"RESULT_1": first, "RESULT_2": second},
                                      capture_output=True)
                self.assertEqual(proc.returncode, expected)

    def test_generated_test_command_passes_and_fails_on_real_assertions(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML unavailable for optional YAML parsing")
        tests = self.root / "tests"
        tests.mkdir()
        case = tests / "test_math.py"
        cfg = plan()
        # Generated commands remain literal; this test executes only a known
        # disposable stdlib suite, not arbitrary supplied plan commands.
        command = yaml.safe_load(render(cfg, self.root))["jobs"]["api"]["steps"][-1]["run"]
        for expected, code in ((4, 0), (5, 1)):
            case.write_text("import unittest\nclass Math(unittest.TestCase):\n"
                            "    def test_sum(self):\n"
                            f"        self.assertEqual(2 + 2, {expected})\n")
            proc = subprocess.run(["bash", "-c", command], cwd=self.root, capture_output=True)
            self.assertEqual(proc.returncode, code, proc.stderr.decode())

    def test_merge_queue_and_multi_job_yaml(self):
        # Optional semantic parsing in developer environment; runtime uses stdlib only.
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML unavailable for optional YAML parsing")
        cfg = plan()
        cfg["merge_queue"] = True
        another = copy.deepcopy(cfg["jobs"][0])
        another["id"] = "web"
        another["directory"] = "web"
        (self.root / "web").mkdir()
        another["steps"] = [{"name": "Tests", "kind": "test", "run": "npm test\nnode --version"}]
        cfg["jobs"].append(another)
        parsed = yaml.safe_load(render(cfg, self.root))
        self.assertEqual(parsed["on"]["push"]["branches"], ["**"])
        self.assertIn("pull_request", parsed["on"])
        self.assertEqual(parsed["on"]["merge_group"], {"types": ["checks_requested"]})
        self.assertEqual(parsed["permissions"], {"contents": "read"})
        self.assertEqual(parsed["jobs"]["api"]["steps"][0]["with"]["persist-credentials"], False)
        self.assertEqual(parsed["jobs"]["web"]["defaults"]["run"]["working-directory"], "web")
        self.assertEqual(parsed["jobs"]["web"]["steps"][-1]["run"], "npm test\nnode --version")
        gate = parsed["jobs"]["ci_gate"]
        self.assertEqual(gate["needs"], ["api", "web"])
        self.assertEqual(gate["if"], "${{ always() }}")
        self.assertEqual(gate["steps"][0]["run"], gate_script(2))
        one = yaml.safe_load(render(plan(), self.root))
        self.assertNotIn("merge_group", one["on"])
        self.assertEqual(one["jobs"]["api"]["name"], gate["name"])
        self.assertEqual(len(one["jobs"]), 1)


if __name__ == "__main__":
    unittest.main()
