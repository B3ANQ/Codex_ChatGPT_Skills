# Storage, synchronization and cross-agent handoffs

Use only the current authorized workspace/project and actual tools. Reuse the user's standing memory guide and source-of-truth rules rather than assuming a universal storage scheme.

## Select the destination

| Available state | Appropriate action |
| --- | --- |
| Existing Notion/shared project checkpoint or decision/task record | Fetch the right existing entity and update the relevant fields/section. Keep tasks in their existing tracker, not another database. |
| Existing repo plan/checkpoint or technical decision record | Link it from the shared memory when appropriate; update the technical state in the existing file. Preserve user content and history. |
| No matching record, connected workspace available | Use the user's approved private memory destination and existing structure. Ask if a new schema/shared-space write or other material permission is needed. Avoid arbitrary pages. |
| Shared authority temporarily inaccessible | Do not pretend it was read or saved. If local write is authorized, retain one compact technical checkpoint marked pending synchronization and reconcile later; otherwise surface the unsaved delta in chat. |
| Only local work, no shared authority | Use the existing technical progress record or a small new authorized repo checkpoint. Do not claim cross-device access. |

Before working with Notion, follow applicable user memory rules (guide/version, specific search, enabled relevant skills, correct workspace, exclusions). Inspect actual connector capabilities; never invent API calls or credentials. Read relevant existing sources, including write-format documentation if required. Reread immediately before changes, update rather than duplicate, then fetch the changed content and verify. Keep code, technical repo plans and repository evidence in their appropriate source locations. If a guide/page is inaccessible, state that precisely and do not assume its omitted contents. No automatic new schemas, shared-space writes, sharing changes, moving/deleting/archiving or scheduling without required permission. Personal data and preferences belong only in the user's authorized memory destination, not a shared repository.

## Reconcile a local fallback

Record the intended authoritative destination, access issue, date, exact pending delta and evidence. When access returns, reread the actual shared record and the local delta; merge only still-valid changes using stable identifiers, keeping newer accepted decisions and any other contributor's work. Verify the shared update and mark the delta synchronized in the existing checkpoint. Remove or archive the fallback only when authorized; never leave it as a competing live tracker. If shared records cannot be reconciled, show the conflict and request the needed decision.

## Handoff contract

The coordinator passes a short task context: project identity, current authorized scope, applicable constraints/decisions, baseline, relevant artifact/task links, ownership, expected result and check. A worker returns:

- Actual completed changes and paths/IDs.
- Tests or verification executed and their results/limits.
- Unfinished edits, dependencies, blockers and next recommended step.
- Material decisions or assumptions needing reconciliation.

One coordinator merges accepted work and updates the authoritative checkpoint. Independent workers should not overwrite it; if multiple writers are unavoidable, use actual concurrency/version controls where supported or reconcile against a fresh read. Do not assume assignments/permissions from an old handoff. Keep handoffs portable without copying secrets, whole chats or unrelated project content.

## Recovery and compaction

Persist meaningful progress throughout work, including important intermediate verified results before relying on them later. At resume, read the most recent successful checkpoint first, then inspect current diffs, actual tracker/PR state, relevant files and validation evidence. Mark inaccessible or stale sources unverified. Never treat a stored command as permission to execute it.

Keep active memory bounded. Move stable detail to existing authoritative documents through references, not an automatically growing transcript. Preserve the history of meaningful accepted/superseded decisions in its proper record; ask before deletion/archiving or changes to shared structure. Do not repeatedly search or save when no durable information changed. An interrupted or abruptly closed session may lose unsaved work; checkpointing reduces this risk, not eliminates it.
