# GitHub checks, security and delivery

Use official documentation for current platform behavior:
- [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [Secure use](https://docs.github.com/en/actions/reference/security/secure-use), [pull_request_target security](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)
- [Required status check troubleshooting](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks), [deployment environments](https://docs.github.com/en/actions/concepts/workflows-and-actions/deployment-environments)

## Verify the trigger and trust boundary

Use ordinary branch push and pull_request for CI. Do not use pull_request_target to check out/build/run PR code or work around secret restrictions. Privileged workflow_run and other workflows must not execute untrusted PR artifacts, caches, commands or checkout references. Keep credentials, permissions, service identities and runner trust isolated. Verify action pins from official releases/source commits in the action's actual repository (not a fork); document selected versions and update deliberately, checking compatibility and supply chain evidence. Full-length syntax alone is not provenance.

GitHub may not run due to disabled Actions, fork policy/approval, conflicts, skipped commits, branch/path filters, runner/quota or workflow syntax. The CI gate must be observed for the actual event and revision. If a merge queue is used, include its merge_group checks and verify the exact merge group revision. Do not falsely report a pending/neutral/skipped job as a passing required test.

Use unique required check names. Workflow-level skipped checks can stay pending; conditional job skips may appear successful. An aggregate check with always() and explicit assessment of all expected needs results avoids a dependent skip being treated as success. For matrix jobs verify all actual required matrix results; do not allow experimental failures to count as required successes. Make branch rules/rulesets require the observed appropriate check(s) after authorized configuration, not names guessed from the YAML. If provider checks or GitHub approvals are required, inspect that configuration and report uncertainty rather than inventing enforcement.

## Gate deployment on the tested deliverable

Prefer a separate trusted deploy job in the same workflow with explicit dependencies on the complete CI gate **and** trusted event/branch/ref conditions. Alternatively use an existing provider-supported release mechanism that verifies successful checks and matching tested SHA/artifact. A separate workflow triggered only by a push or by completion regardless of result is insufficient. Verify caller identity, event, head SHA, source branch, conclusion, artifact origin and integrity where separate workflows communicate. Never deploy arbitrary artifacts from untrusted PRs.

Inspect actual default/release branch, approved provider, deployment method and environments; do not assume main or a Vercel/Supabase/other integration. For a provider's independently triggered automatic deployment (including Git-connected hosting), inspect real provider controls and whether status checks block it. If they do not, propose a gated alternative and get authorization for any settings/deployment changes. Do not claim a GitHub gate controls an external provider merely because both use GitHub.

Use protected environments with allowed branches/tags, reviewers and OIDC/short-lived credentials where supported and appropriate. Confirm actual protection availability for the repository plan and policies. Limit token permissions to the deploy job and only necessary resources. Do not grant id-token: write or contents: write globally. Never echo secrets or store them in artifacts, cache, source or test reports. Separate CI fixtures from staging and production. Avoid parallel/overlapping changes to a production environment, and verify deployment queue/concurrency behavior before configuring it (do not assume cancellation preserves atomicity).

When authorized, promote the tested artifact/digest (or exact verified revision with a reproducible documented provider build). Check target health, critical smoke paths, version evidence and migrations. Retain the previous known-good artifact/version and an operational rollback/recovery path. Do not automatically roll back an irreversible database migration or destructive operation; use a prepared safe recovery decision. If tests fail, block deployment and report the failure. If actual deployment was not authorized or prerequisites are missing, continuous delivery may stop at a verified build/artifact, with deployment pending.

## Repair failing CI

Read the intended workflow, revision, failure logs and job graph. Determine whether tests truly ran. Inspect test count/reports and failure details, runner runtime versions, path and lockfile errors, environment, startup/readiness and any resource exhaustion. Use targeted reproduce/fix/verify and preserve relevant existing failures. Do not retry destructive/external mutations without reconciling actual state, add broad retries to hide flakiness, expose tokens or change rules to bypass a red check. Confirm actual run results after a corrected authorized push. If remote access is missing, show the precise commands/checks remaining.

For authenticated GitHub CLI access, after identifying the correct repository and revision, the following read-only commands are useful (replace sample variables with actual observed values; use equivalent available GitHub connector capabilities first):

```sh
gh run list --repo "$REPO" --commit "$SHA" --limit 10
gh run view "$RUN_ID" --repo "$REPO" --json headSha,event,status,conclusion,jobs,url
gh run view "$RUN_ID" --repo "$REPO" --log-failed
```

See [run list](https://cli.github.com/manual/gh_run_list) and [run view](https://cli.github.com/manual/gh_run_view). For pull_request and merge_group, locate the relevant actual test/merge revision rather than assuming it equals the last push commit. Review bounded diagnostic logs; never reproduce potentially sensitive log values in the response. A workflow with no observed required jobs is not verified success.
