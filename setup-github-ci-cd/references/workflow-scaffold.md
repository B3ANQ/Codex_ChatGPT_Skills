# Reviewed-plan CI scaffold

For standard Ubuntu-hosted Bash CI when a new workflow is appropriate, use `scripts/scaffold_ci.py` (Python 3.9+, no dependencies). It reads an **explicit, agent-reviewed** JSON plan, renders YAML and optionally creates `.github/workflows/ci.yml`. It never executes plan commands, autodetects test validity, verifies action commits, changes Git settings or contacts GitHub. Preview is default. It refuses to overwrite a divergent workflow and refuses adding alongside other workflows until they have been inspected. For existing CI, complex matrices/services, other runner platforms and deployment, adapt the real workflow manually.

## Plan contract

Example below is illustrative and **not runnable** until action references are replaced with actual verified upstream full commit SHAs, commands are reconciled with the project, and runtime path/cache settings checked. No credentials or Actions expressions in the plan. Do not store tokens in literal shell commands or setup values. Preserve the plan only if useful in an existing project configuration location; do not require a separate persistent file in every project.

```json
{
  "checkout": "actions/checkout@VERIFIED_COMMIT_SHA",
  "merge_queue": false,
  "jobs": [
    {
      "id": "web",
      "runner": "ubuntu-latest",
      "directory": ".",
      "timeout_minutes": 20,
      "setup": [
        {
          "uses": "actions/setup-node@VERIFIED_COMMIT_SHA",
          "with": {
            "node-version-file": ".nvmrc",
            "cache": "npm",
            "cache-dependency-path": "package-lock.json"
          }
        }
      ],
      "steps": [
        {"name": "Install", "kind": "command", "run": "npm ci"},
        {"name": "Lint", "kind": "command", "run": "npm run lint"},
        {"name": "Unit tests", "kind": "test", "run": "npm test"},
        {"name": "Build", "kind": "command", "run": "npm run build"}
      ]
    }
  ]
}
```

All fields are required; set merge_queue from actual queue use. Each job has a unique lowercase identifier (letters, digits, underscores; ci_gate reserved), supported Ubuntu hosted label, existing repository-relative directory, timeout 1–120 minutes, setup array (possibly empty), and ordered nonempty steps. Setup supports the listed official actions/setup-node, setup-python, setup-go, setup-java and setup-dotnet; supply string literal inputs and real upstream 40-hex commit SHAs for setup/checkout. Setup file paths are interpreted by their action (usually repository-root relative), not defaults.run. Run steps execute under Bash in the job's directory, case-sensitive runner assumptions permitting. Use kind=test only for a genuine test suite. At least one such step must exist across all jobs; the helper cannot prove it executes tests, detects all unsafe shell patterns, or verify its assertions. No secrets, production endpoints, publish/deploy or arbitrary privileged actions. Inspect the complete authored plan/commands before installation.

```sh
python3 <skill>/scripts/scaffold_ci.py --project <root> --plan <reviewed-plan.json>
python3 <skill>/scripts/scaffold_ci.py --project <root> --plan <reviewed-plan.json> --apply
```

The first command prints a JSON preview including rendered workflow and any other workflows; the second creates only a missing file. An identical file is reused. If other workflows exist, prefer integrating directly rather than adding a second CI; only pass --allow-existing-workflows after confirming there is no duplication, check-name collision or unexpected deployment interaction (e.g. an independent code review workflow). Divergent ci.yml and symlinks are refused rather than overwritten.

The workflow uses branch pushes, ordinary pull_request, manual dispatch, conditional merge_group, contents: read, non-persisted checkout credentials, actual commands and timeouts. One job is named CI gate; for multiple separate jobs, an always-evaluated CI gate tests each required needs result and fails unless all succeeded. No path filters, skip switches, secrets, deployment or write permissions. Verify actual check identities on GitHub before requiring them. This is a conservative scaffold, not an assurance of runtime success or a general security scanner.

Unit tests: `python3 <skill>/scripts/test_scaffold_ci.py`. YAML/actionlint validation and real selected project tests must still be performed. Use an actual authorized GitHub run to verify triggers, actions, runner, job results and branch/deployment gates.
