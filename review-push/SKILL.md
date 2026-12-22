---
name: review-push
description: Set up or perform educational code reviews after GitHub branch pushes. Explain what changed, how code works, and why technical choices were made, with evidence and actionable findings. Produce one English PDF per review in Code_Review. Use when adding push review automation to a new or existing project, reviewing a pushed range, or updating an existing review setup.
---

# Push Code Review

## Contract

Support installation at project creation and at any later stage. Adapt to the existing stack, conventions, CI and documentation. Never require rebuilding the project.

All report text must be **English**, regardless of conversation language. `Code_Review` is a directory at the project root. Every review produces exactly one PDF; supporting JSON lives in `Code_Review/.metadata`. Never replace an earlier push's report with a later one.

A skill alone cannot subscribe to GitHub pushes. Install the supplied GitHub Actions workflow for continuous operation, or review a specific range on demand. Do not claim automation is active until its prerequisites and an actual workflow run are verified.

## Before changing a project

Read applicable instructions, Git status, remote, branch, CI workflows, dependency manifests, architecture documentation and existing review/report configuration. Determine whether `Code_Review` already exists as a file, directory or symlink. Preserve unrelated work and existing hooks. Resolve conflicts without deleting user content.

Identify whether the request is to install, upgrade, or review a range. Read [integration.md](references/integration.md) for automation and [review-standard.md](references/review-standard.md) for review content.

## New project

1. Follow the project's own initialization choices. Git and a GitHub remote are prerequisites for push automation, not for writing an initial review manually.
2. Preview: `python3 <skill>/scripts/install.py --project <project-root>`.
3. Apply when the preview fits the authorized task: `python3 <skill>/scripts/install.py --project <project-root> --apply`.
4. Configure the GitHub Actions secret `OPENAI_API_KEY` and repository variable `OPENAI_REVIEW_MODEL` with an accessible Responses API model supporting structured outputs. Never put the key in files or ask the user to paste it into chat.
5. Explain that selected source is sent to OpenAI and API usage is billed separately. The user provisions credentials and chooses their account's budget; never create paid credentials or change billing automatically.
6. Publish the setup when authorized, then check an actual push run and its PDF. Do not invent a successful activation if the project, credentials or remote are unavailable.

## Existing project, at any stage

Run the same inventory and preview. Add only missing components. The installer skips identical files and refuses divergent files; manually merge relevant updates after reading them. Reuse an existing review workflow where possible, preserving other jobs, triggers, secrets and branch rules.

Start future reviews from installation onward. Do not automatically review all history. An optional initial snapshot or historical review must be explicit and labeled. Normal pushes use the full `before..after` endpoint diff, covering all commits in the push. First pushes with no base use an explicitly labeled snapshot.

## Perform a review

1. Identify immutable base/head SHAs and push identity. For automation, read the event payload. Handle force pushes by comparing endpoint trees. If an expected base is unavailable, fail clearly instead of substituting `HEAD~1`.
2. Inspect changed files and sufficient surrounding context, call sites, types, configuration, dependency definitions and relevant existing tests. The automated baseline reads bounded diffs, source excerpts and root manifests; explicitly describe gaps and use a manual review when deeper cross-file investigation is needed.
3. Explain each meaningful change using the standard. Identify confusing code, defects, tradeoffs and precise improvements without making unrequested code changes. Separate documented rationale from inferred rationale and unknown intent. Never invent motives or assert tests passed without evidence.
4. Produce a single readable PDF with metadata, summary, coverage, walkthroughs, decisions, prioritized findings, verification suggestions, glossary and limitations. A clean or documentation-only push still receives a report. A failed API call is a failed review, not a clean result.
5. For automated/local API reviews, run `python3 <project>/.code-review/review.py --base <sha> --head <sha> --review-id <unique-id>` from the project root. It needs Python 3.9+, Git, ReportLab, an API key and a model.
6. For an agent-led review, author report JSON with `metadata`, `coverage`, and `analyses` (an array conforming to `report_schema()` in `assets/project/review.py`), then render using that script's `--render-json <file> --output <new.pdf>`. This path needs no API credential and follows the same evidence standard.
7. Reopen/extract the PDF and inspect rendered pages with available PDF tooling. Confirm English text, legibility, page numbers, escaped code, long paths and metadata before marking the review complete.

## Repeat runs and persistence

Use push/run identity plus head SHA in report names, not the timestamp alone. Rerunning an existing completed review reuses the saved report; a new push to the same SHA still gets a distinct identity. Never quietly overwrite an unrelated PDF.

The workflow archives reports before attempting a report-only commit on the pushed branch. `GITHUB_TOKEN` prevents recursive push workflow runs. Protected branches may refuse that commit: retain the artifact, fail persistence visibly and propose the project's normal pull request route. Do not bypass protections. Do not claim the report is in the project until it is committed or downloaded into `Code_Review`.

## Limits and completion

The supplied workflow targets GitHub branch pushes, including newly created branches; deleted branches are skipped. Tag-only pushes and other providers require an adapted trigger. GitHub-skipped workflows, unavailable Actions, absent credentials and branch protections remain operational limits.

Exclude likely credentials, binaries, dependencies, generated output and previous reports. Include every exclusion or truncation in coverage. Large pushes are bounded and must be labeled partial. No source or report content is executed. Suggested checks are not reported as executed tests.

Installation is prepared when files and configuration instructions exist. It is active only after a real push run succeeds with the configured model. A review is complete only when its range is identified, analysis and coverage are honest, and its PDF is available. If validation or persistence fails, state which part remains incomplete.
