# GitHub integration

## Installed files

| Path | Purpose |
| --- | --- |
| `.github/workflows/code-review.yml` | Review each branch push; archive and persist its report |
| `.code-review/review.py` | Collect endpoint changes, request analysis and generate a PDF |
| `.code-review/persist.py` | Commit only this review's files; retry concurrent ordinary pushes |
| `.code-review/config.json` | Coverage and API call bounds |
| `.code-review/requirements.txt` | PDF dependency |
| `Code_Review/.gitkeep` | Preserve the report directory before its first review |

Preview the installer without `--apply`. It checks destination conflicts before writing and skips identical files on subsequent runs. It refuses symlink destinations and path components. If configuration differs, read it and merge intentionally instead of forcing an overwrite.

## Activation

In GitHub repository **Settings > Secrets and variables > Actions**, add the secret `OPENAI_API_KEY` and variable `OPENAI_REVIEW_MODEL`. Use an accessible model supporting the Responses API and strict JSON schema. The key needs model access and quota. Selected code is sent to OpenAI with `store: false`; this setting is not a promise of zero provider retention.

Default bounds: at most 6 requests per push, 24,000 input characters per batch plus bounded project context, and 12,000 output tokens per request. These are usage bounds, not a monetary spending cap. Set account/project budgets separately. Failed API calls are not automatically retried. A multi-batch review still produces one PDF.

Enable Actions and allow `contents: write` for persistence where project policy permits it. The analysis job has read-only GitHub permissions, no persisted checkout credential and no explicitly supplied GitHub token. The reviewer does not run target project source, dependencies, tests or build scripts. ReportLab is installed separately.

The workflow uses official checkout/setup-python/upload-artifact/download-artifact actions. Verify runner compatibility and pin full action SHAs according to project policy at installation.

Publish the setup to the branches that need it: a branch without the workflow cannot run it. Check one real push, its PDF and report-only commit. Existing projects do not backfill history. A new branch's first event uses the empty tree and is labeled an initial snapshot.

## PDF storage

Reports use `Code_Review/review_<head-sha>_<run-id-and-identity-hash>.pdf`, plus a companion JSON in `.metadata`. Reruns of an already saved event reuse the report. Separate events sharing a head get different names.

The analysis job checks out the original push snapshot. After artifact upload, a separate persistence job checks out the current branch and adds only this PDF and JSON. Concurrent report commits use bounded fetch/rebase/push retries, never force pushes. A deleted/rewritten branch or branch protection can refuse persistence: the artifact remains downloadable and the step fails visibly. No protection is bypassed. Use the project's approved pull request process when direct commits are prohibited.

The downloadable archive contains the PDF and `.metadata` folder. Extract it into the project's `Code_Review` directory if persistence is refused. Artifacts expire according to GitHub retention settings; they do not replace permanent storage. A Git pull retrieves reports committed on the same branch.

GitHub suppresses push-triggered workflow runs made using `GITHUB_TOKEN`, preventing report-only commit recursion. Do not replace it with a personal token without reviewing recursion behavior. Deliberately skipped CI, absent workflows, unavailable secrets, API outages and quota exhaustion prevent automatic review; failed runs must remain visible.

## Coverage and data

Common credential paths, binaries, generated directories, vendor dependencies and previous reports are excluded. Filtering/redaction are conservative safeguards, not proof arbitrary source contains no sensitive information. Adapt `exclude_globs` before activation. Do not put secrets in source or report examples.

The baseline reads bounded diffs/source excerpts plus selected root manifests and documentation. It cannot navigate an entire repository interactively. All excluded/truncated material is listed; use agent-led review for missing context or large changes. Missing nonzero base commits cause failure, not a smaller invented range. Preserve/fetch force-push bases as needed.

## On-demand review

From the project root, install `.code-review/requirements.txt` into the selected environment, set API credentials and model in environment variables, then run:

```sh
python3 .code-review/review.py --base <full-base-sha> --head <full-head-sha> --review-id manual-001
```

Use a new identity for a new review. To render an agent-authored/saved report without an API call:

```sh
python3 .code-review/review.py --render-json <report.json> --output <new-output.pdf>
```

The JSON has `metadata`, `coverage`, and `analyses` (an array conforming to `report_schema()` in the script). Rendering refuses an existing output PDF. Rendering does not verify the supplied analysis.

## Primary references

- [GitHub push events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#push)
- [Workflow recursion and GITHUB_TOKEN](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow)
- [Workflow artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data)
- [OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
