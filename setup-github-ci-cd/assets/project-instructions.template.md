<!-- setup-github-ci-cd:auto:start -->
## GitHub CI/CD and push checks

- For CI/CD setup, failing test pipelines and GitHub push verification, read the accessible `setup-github-ci-cd/SKILL.md` (adapt the path to its real location). When this policy has been adopted, check existing CI coverage before an authorized GitHub push and integrate missing relevant tests/workflows within the requested scope.
- Prefer meaningful automated tests on branch pushes and pull requests, reproducible installs, real builds, and required gates that fail when essential checks fail or are skipped. Preserve current workflows, test architecture and check names; do not add redundant pipelines.
- Run appropriate local checks before publishing when feasible. Inspect the actual GitHub check results for the intended revision after authorized publication; do not claim remote success without evidence.
- Keep untrusted CI read-only and isolated from production credentials, paid services and deployment. Use the existing tested-release strategy; if deployment is authorized, gate it on the verified revision and required checks. Do not push, deploy, change branch protections or enable billing merely because the skill is adopted.
<!-- setup-github-ci-cd:auto:end -->
