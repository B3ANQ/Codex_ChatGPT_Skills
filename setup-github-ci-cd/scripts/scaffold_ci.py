#!/usr/bin/env python3
"""Render or install a reviewed CI plan; never run its commands or contact GitHub."""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import sys

SETUP_ACTIONS = {
    "actions/setup-node", "actions/setup-python", "actions/setup-go",
    "actions/setup-java", "actions/setup-dotnet",
}
ID = re.compile(r"[a-z][a-z0-9_]{0,47}")
PIN = re.compile(r"([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)@([0-9a-f]{40})")
RUNNER = re.compile(r"ubuntu-(latest|[0-9]{2}\.[0-9]{2})")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, keys, label):
    require(isinstance(obj, dict) and set(obj) == set(keys),
            label + ": unexpected or missing fields")


def literal(value, label):
    require(isinstance(value, str) and value.strip() and "${{" not in value
            and "\x00" not in value, label + ": expected nonempty literal string, no Actions expressions")
    return value


def pinned(value, allowed):
    match = PIN.fullmatch(literal(value, "uses"))
    require(match and match[1] in allowed and match[2] != "0" * 40,
            "Expected an allowed setup/checkout action with a full commit SHA (verify upstream separately)")


def project_directory(project, directory):
    literal(directory, "directory")
    posix = PurePosixPath(directory)
    require(not posix.is_absolute() and ".." not in posix.parts
            and "\\" not in directory and ":" not in directory,
            "Working directory must stay inside the project")
    current = project
    for part in posix.parts:
        current = current / part
        require(not current.is_symlink(), "Working-directory symlink refused")
    require(current.is_dir(), "Working directory does not exist: " + directory)


def validate(plan, project):
    fields(plan, ("checkout", "merge_queue", "jobs"), "plan")
    pinned(plan["checkout"], {"actions/checkout"})
    require(type(plan["merge_queue"]) is bool, "merge_queue must be boolean")
    jobs = plan["jobs"]
    require(isinstance(jobs, list) and 1 <= len(jobs) <= 12, "Expected 1–12 reviewed jobs")
    seen, tests = set(), 0
    for job in jobs:
        fields(job, ("id", "runner", "directory", "timeout_minutes", "setup", "steps"), "job")
        key = literal(job["id"], "job id")
        require(ID.fullmatch(key) and key != "ci_gate" and key not in seen,
                "Invalid, duplicate or reserved job id")
        seen.add(key)
        require(RUNNER.fullmatch(literal(job["runner"], "runner")),
                "Scaffold supports standard Ubuntu GitHub-hosted runner labels only")
        project_directory(project, job["directory"])
        timeout = job["timeout_minutes"]
        require(type(timeout) is int and 1 <= timeout <= 120, "timeout_minutes must be 1–120")
        require(isinstance(job["setup"], list), "setup must be an array")
        for action in job["setup"]:
            fields(action, ("uses", "with"), "setup action")
            pinned(action["uses"], SETUP_ACTIONS)
            require(isinstance(action["with"], dict), "with must be an object")
            for name, value in action["with"].items():
                require(isinstance(name, str) and re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]*", name),
                        "Invalid setup input name")
                require(not re.search(r"token|password|secret|credential|private[-_]?key|api[-_]?key", name, re.I),
                        "Credential-related setup inputs are not supported")
                literal(value, "setup input")
        require(isinstance(job["steps"], list) and job["steps"], "Job has no reviewed commands")
        names = set()
        for step in job["steps"]:
            fields(step, ("name", "kind", "run"), "step")
            name = literal(step["name"], "step name")
            require(name not in names, "Duplicate step name")
            names.add(name)
            require(step["kind"] in ("command", "test"), "kind must be command or test")
            literal(step["run"], "run")
            tests += step["kind"] == "test"
    require(tests > 0, "At least one real test command is required; build/lint alone is not CI coverage")


def quoted(value):
    return json.dumps(value, ensure_ascii=False)


def gate_script(count):
    refs = " ".join('"$RESULT_%d"' % (i + 1) for i in range(count))
    return (
        "set -euo pipefail\n"
        "for result in " + refs + "; do\n"
        '  if [ "$result" != success ]; then\n'
        '    echo "Required job did not succeed: $result" >&2\n'
        "    exit 1\n"
        "  fi\n"
        "done\n"
    )


def render(plan, project):
    validate(plan, project)
    jobs = plan["jobs"]
    lines = [
        "name: CI", '"on":', "  push:", '    branches: ["**"]',
        "  pull_request: {}", "  workflow_dispatch: {}",
    ]
    if plan["merge_queue"]:
        lines += ["  merge_group:", '    types: ["checks_requested"]']
    lines += ["permissions:", "  contents: read", "env:", '  CI: "true"', "jobs:"]
    for job in jobs:
        name = "CI gate" if len(jobs) == 1 else "CI " + job["id"]
        lines += [
            "  " + job["id"] + ":", "    name: " + quoted(name),
            "    runs-on: " + quoted(job["runner"]),
            "    timeout-minutes: " + str(job["timeout_minutes"]),
            "    defaults:", "      run:", "        shell: bash",
            "        working-directory: " + quoted(job["directory"]),
            "    steps:", "      - name: Checkout",
            "        uses: " + quoted(plan["checkout"]), "        with:",
            "          persist-credentials: false",
        ]
        for action in job["setup"]:
            lines.append("      - uses: " + quoted(action["uses"]))
            if action["with"]:
                lines.append("        with:")
                lines.extend("          " + key + ": " + quoted(value)
                             for key, value in action["with"].items())
        for step in job["steps"]:
            lines += ["      - name: " + quoted(step["name"]),
                      "        run: " + quoted(step["run"])]
    if len(jobs) > 1:
        lines += [
            "  ci_gate:", "    name: CI gate", "    if: ${{ always() }}",
            "    runs-on: ubuntu-latest", "    timeout-minutes: 5",
            "    needs: " + json.dumps([job["id"] for job in jobs]),
            "    steps:", "      - name: Check all required jobs", "        shell: bash",
            "        env:",
        ]
        lines.extend("          RESULT_%d: ${{ needs.%s.result }}" % (i + 1, job["id"])
                     for i, job in enumerate(jobs))
        lines.append("        run: |")
        lines.extend("          " + line for line in gate_script(len(jobs)).splitlines())
    return "\n".join(lines) + "\n"


def install(plan, project, apply=False, allow_existing=False):
    project = Path(project).expanduser().absolute()
    require(project.is_dir() and not project.is_symlink(), "Use an existing project directory, not a symlink")
    project = project.resolve()
    target = project / ".github/workflows/ci.yml"
    for path in (project / ".github", target.parent, target):
        require(not path.is_symlink(), "Preserving symlink: " + str(path))
    for directory in (target.parent.parent, target.parent):
        require(not directory.exists() or directory.is_dir(), "Not a directory: " + str(directory))
    require(not target.exists() or target.is_file(), "Not a workflow file: " + str(target))
    content = render(plan, project)
    if target.exists():
        require(target.read_bytes() == content.encode("utf-8"),
                "Existing ci.yml differs; preserve and merge it manually")
        return {"status": "already_present", "path": str(target), "workflow": content}
    existing = sorted(p.name for p in target.parent.iterdir()
                      if p.suffix.lower() in (".yml", ".yaml")) if target.parent.exists() else []
    if not apply:
        return {"status": "preview", "path": str(target), "existing_workflows": existing,
                "workflow": content}
    require(not existing or allow_existing,
            "Existing workflows require review before adding another CI: " + ", ".join(existing))
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(content)
    return {"status": "created", "path": str(target), "workflow": content}


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON field: " + key)
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--apply", action="store_true", help="Create only; never overwrite")
    parser.add_argument("--allow-existing-workflows", action="store_true",
                        help="Use only after checking other workflows for conflicts and duplication")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
        result = install(plan, args.project, args.apply, args.allow_existing_workflows)
        print(json.dumps({**result, "github_verified": False}, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, TypeError) as error:
        print(json.dumps({"status": "blocked", "reason": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
