<!-- brain:checkpoint:v1 {"recorded_at":"2026-12-22T11:09:29+00:00","git":{"state":"repository","head":"632d728fc6a167b65e113432dcfa3b429f94e187","branch":"main","dirty":true}} -->
# Project Brain — Codex_ChatGPT_Skills

## Current scope and sources

Maintain reusable Codex skills for new and existing projects. The current collection root is this repository. Read [README.md](README.md) for the catalog, integration commands and prerequisites; [AGENTS.md](AGENTS.md) for the effective project conventions and automatic routing. Each skill's SKILL.md and bundled resources are authoritative for its implementation. Use the actual Git state before modifying or publishing anything.

## Durable decisions

- 2026-12-22, explicitly confirmed by the user: place Brain in Codex_ChatGPT_Skills and enable its automatic project routing there. The user reorganized the collection during this task; respect the new structure. The two local skills create-local-french-proofreader and create-printable-3d-model remain in the parent directory and were not relocated.
- Every reusable skill must support new and existing projects, preserve existing work, support reruns, state real prerequisites and verify completion. See AGENTS.md.
- Use Notion as the shared memory when the configured guide/destination is accessible and writes are authorized. Do not duplicate its live records. Keep technical source and repository evidence here. No secrets, full transcripts, unrequested pushes or deployments.

## Current progress and evidence

- Brain source and optional offline helpers are complete in brain/. README documents its adoption and the actual local folder split; the copy-all loops contain the 14 skill folders currently in this repository. Two parent-local skills remain separately documented.
- 2026-12-22: the final location passed 10 checkpoint tests, 8 activation tests, skill metadata validation and resource/copy-loop checks. The checkpoint tests cover stale writes, existing-document preservation, concurrent lock refusal, interrupted saves, fresh-process readback and Git branch/HEAD/dirty hints.
- An isolated fresh-session scenario recovered a stale checkpoint, preserved a contributor's uncommitted source, added only the two missing regression tests (3 tests passed), retained accepted decisions and left unrequested work untouched. Saved checkpoint was read back successfully. This was a local fixture, not a live Notion synchronization test.
- Brain automatic routing is present exactly once in AGENTS.md; activation check returned already_active. Source-level routing was verified; actual future host invocation and global skill availability are not independently verified.
- User-reorganized repository has working changes. No commit, push or live deployment was requested or performed in this task. Review actual git status and relevant diffs before further work.

## Pending access and resume

The configured Notion memory guide could not be fetched (not found/access unavailable), and no relevant existing Creator_Skills memory destination was identified. This is a local technical checkpoint, not a claim of Notion synchronization. Reconcile with the authorized existing shared record if access becomes available; do not create a duplicate shared tracker.

Next: await the user's next requested task. For ordinary skill creation, inspect the relevant instructions, existing resource and catalog only; use the existing Brain record for meaningful updates rather than re-reading the full collection. Do not infer authorization to push or execute unrelated work.
