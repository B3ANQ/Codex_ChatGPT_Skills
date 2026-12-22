---
name: setup-github-ci-cd
description: "Set up, repair and verify GitHub Actions CI/CD pipelines for new and existing projects. Use for automatic tests on branch pushes and pull requests, test suites and regression gates, lint/type/build checks, integration and end-to-end testing, safe continuous delivery/deployment, branch protection preparation, failing CI diagnosis and pre-push verification in projects that adopt this workflow. Preserve existing pipelines, stack, deployment policy and permissions; do not publish or deploy merely because CI is requested."
---

# GitHub CI/CD and reliable project testing

Make each relevant GitHub revision produce evidence of functional correctness. Build a repeatable, fail-closed verification pipeline, not just a YAML file or a green lint job. Distinguish testing (CI), producing a tested releasable artifact (continuous delivery), and changing an environment (deployment).

## 1. Inspect before changing

Read effective project instructions, relevant working changes and Git status, remote/default branch where accessible, manifests and lockfiles, runtime versions, actual test/build/lint commands, existing test fixtures and critical journeys. Inspect all relevant `.github/workflows/*.{yml,yaml}`, local/reusable actions, scripts, existing CI checks, providers, deployment hooks, branch protections/rulesets and merge queue when accessible. Account for multiple packages and services. Do not assume a GitHub remote, production access, clean tree, or successful existing tests. Never expose secret values.

Respect the requested mode: audit/plan, integration, or failing-run repair. Creating this reusable skill is not permission to change every repository. Reuse project management and cost optimization guidance without duplicate trackers or mandatory extra agents.

## 2. Integrate at any stage

- **New project:** establish runnable test commands and meaningful initial acceptance tests using the chosen stack. Set up a small CI pipeline as soon as the project has executable behavior; use the repository's runtime/version and lockfile conventions. If no remote exists, prepare the local workflow for future publication. Do not invent a successful test for a project with no implemented functionality.
- **Existing project:** map actual CI jobs, check identities, deployment triggers and current failures. Reuse working workflows and test infrastructure. Extend missing coverage, add or correct necessary jobs/triggers, and preserve unrelated workflows, branch rules, user changes, provider configuration and history. Reproduce relevant existing failures before changing them. Do not force a rewrite or replace the test framework without evidence and scope.
- **Repeat runs:** identify previously installed checks and current changes, reconcile failed/missing validations, update only what is needed. Avoid duplicate workflows/check names, dependency reinstall loops and unrelated refactoring. Preserve valid evidence for unchanged scope.

On adoption, add a narrowly scoped routing section in the effective project instructions using [the project instruction template](assets/project-instructions.template.md); merge custom wording and existing rules instead of overwriting them. This routes future CI/push requests to the skill. GitHub Actions itself, not the skill or agent session, runs the committed workflow on GitHub events.

## 3. Establish meaningful verification

Use [stack-and-test-strategy.md](references/stack-and-test-strategy.md) to select actual commands and coverage. Prioritize a smallest useful end-to-end user journey and its important failure modes.

| Layer | Acceptance |
| --- | --- |
| Reproducible environment | Declared runtime/toolchain and locked dependencies where supported; clean-runner install succeeds |
| Static quality | Applicable format/lint/type checks succeed, with real configured rules |
| Unit/regression | Meaningful assertions for expected, invalid and boundary inputs; failing assertions fail CI |
| Integration | Real relevant component contracts, database/service behavior, migrations and access isolation in disposable test resources |
| Build/package | Actual production-compatible build/package; required outputs exist and can be used |
| End-to-end | Representative critical user journeys, including failure states, with appropriate browser/API/device environment |
| Security/operability | Applicable dependency/secret/security checks, safe configuration, and critical smoke/health checks |

Choose the layers needed for the real project. Do not mandate a browser, database, framework, arbitrary coverage threshold or multi-OS matrix where irrelevant. Add missing necessary regression tests within authorized scope. Do not use empty test suites, placeholder assertions, `--passWithNoTests`, unconditional success, ignored exit codes, or `--if-present` as substitutes for required checks. A build alone is not functional verification. Missing required tooling/fixtures/tests must remain visible.

Keep test data synthetic or appropriately authorized and isolated. Do not use live customer records, production database credentials, real payments or destructive migration tests against production. Use test-mode external integrations and mocks where appropriate; distinguish mocked contracts from verified live integrations.

## 4. Implement CI for pushes and pull requests

Default to branch pushes (all branches) and ordinary `pull_request` events, with optional manual dispatch. Include `merge_group` if a merge queue needs these required checks. Preserve explicitly approved trigger restrictions and release events; explain any gap in push coverage. Avoid workflow/path/branch filters that strand required checks or silently omit mandatory tests. Do not change commit messages to skip CI.

For a simple or multi-component Bash-based GitHub-hosted CI, use the [reviewed-plan scaffold](references/workflow-scaffold.md). It generates a read-only, secret-free baseline with actual chosen commands and stable `CI gate` results. It does not choose the commands or validate action provenance. For existing/divergent, service-container, matrix or more specialized pipelines, edit the actual workflow using the same acceptance and security principles. Do not copy the scaffold blindly.

- Use real supported runner images, tool versions, lockfiles, frozen installs, per-component working directories and timeouts. Pin action/reusable workflow dependencies to verified full-length commit SHAs where applicable; verify provenance against the upstream repository and supported versions rather than inventing pins. Follow policy for enterprise-approved dependencies.
- Use minimal permissions and no production credentials in CI; set checkout credentials not to persist when unnecessary. Keep fork/untrusted code separate from privileged events, secrets, write tokens, deployment and self-hosted runners. Avoid direct interpolation of untrusted data into shells; treat PR artifacts and caches as untrusted across trust boundaries.
- Keep required job/check names stable and unambiguous. Required jobs must not report green when essential checks failed or were skipped. For independent jobs, use a required aggregate check that executes after dependencies and verifies every required result is success, including failure/cancellation/skip. Do not mask failures with `continue-on-error`, `|| true` or empty suites.
- Scale runtime cost using lockfile-keyed dependency caching when it fits the trust model, independent jobs only when useful, bounded timeouts, appropriate runner size and risk-based matrices. Preserve every-push validation by default; cancel superseded CI only if the user accepts testing latest revisions instead of completing every push. Never auto-cancel an in-flight production deployment. Do not add a per-push AI/API fee merely to run tests.

Read [github-gates-and-delivery.md](references/github-gates-and-delivery.md) for security, gating, branch rules, deployment and troubleshooting.

## 5. Integrate delivery/deployment only within authorization

Use the project's existing provider and release strategy. Build and validate the deliverable in CI. Where actual delivery or deployment is requested/authorized, promote a verified artifact or exact tested revision from a trusted protected branch or verified release event after required checks succeed. Use isolated environments, least-privilege credentials/OIDC where supported, explicit environment restrictions and approvals as applicable. Verify that branch rules/environments and third-party Git integrations really enforce gating; a green GitHub workflow does not necessarily block a separate automatic provider deployment.

Preserve a rollback path, compatibility of database changes and post-deploy health/smoke checks. Do not add fake deploy commands, provision cloud services, expose secrets, change sharing/rulesets, enable billing, publish or deploy without the necessary authorization. If provider/access is missing, deliver functional CI and state CD is pending. A code test failure must block dependent deployment; do not deploy because an unrelated review/report succeeded.

## 6. Validate and troubleshoot

1. Run the exact relevant commands in a compatible local/controlled environment if available. Confirm that real tests execute and fail on an intentional failing fixture in a disposable copy when safe and warranted. Never deliberately break or push production to demonstrate failure.
2. Parse workflow YAML, check event/runner/action syntax and permissions, working directories, dependency locking, secrets/trust boundaries, job dependencies and fail propagation. Use a real installed workflow linter (e.g. actionlint) if available; distinguish YAML parsing/static checks from GitHub execution. Test generator scripts with their supplied unit tests.
3. Before any authorized push, inspect target branch/remote and other automatic effects (deploy, reviews, paid jobs). Run appropriate preflight checks when feasible. Do not automatically publish source, or proceed with an unexpected mandatory failure without surfacing it. Preserve Git history and permissions.
4. After the user pushes or authorizes publication, find actual workflow/check runs for the intended revision and event using available GitHub tools or authenticated CLI. Confirm repository, branch, head/merge SHA, job conclusions and relevant logs/artifacts; distinguish pending, skipped, canceled, failed, unavailable and passed. PR merge/merge-queue revisions may differ from the branch head. Do not infer success from a different SHA, a combined-status response with missing checks, or an absent run.
5. On failure, identify the first actionable failed step, classify project/test, dependency, runner, configuration or external outage, reproduce and fix the root cause within scope. Reuse relevant diagnostics; retry only with changed evidence/preconditions. Do not disable tests or reduce protections to turn a run green. Verify corrected tests and dependent jobs.

Use existing check names and repositories' actual permissions. Recommend required checks/PR review and protection against bypass where appropriate; make live ruleset/protection/environment changes only with the user's authorization after verifying observed check names, access, merge queue and team impact. Avoid locking out contributors with nonexistent checks.

## 7. Completion and limits

Report the pipeline paths, covered push/PR events, checks and critical journeys, missing tests/services, local verification and actual GitHub run evidence (if available). Separate **configured locally**, **published**, **observed CI passed for a specific revision**, **merge/deploy gate enforced**, and **deployment verified**. A configured file does not establish an active remote pipeline, and a passing test suite does not guarantee absence of all bugs.

No paid AI dependency or plugin is needed for conventional CI. The optional generator needs Python 3.9+ standard library; test verification requires the project's actual toolchains, dependency access, service fixtures and GitHub Actions access/runners. Runner quotas, fork approvals, branch conflicts, skip directives and platform policy can prevent runs. Diagnose missing prerequisites without pretending they are fulfilled. Do not schedule background monitoring merely by creating a skill.
