# Optional local checkpoint helper

Use only when a repo-side technical checkpoint is designated and no existing equivalent record should be updated instead. Prefer the configured shared/source-of-truth record. For a shared authority outage, label the pending delta, intended destination and reason in the body. The helper does not communicate with Notion or synchronize anything.

Python 3.9+ standard library; optional Git. Select the actual project root and `PROJECT_BRAIN.md` at that root or in an existing project subdirectory (via `--record docs/PROJECT_BRAIN.md`). It does not create directories or overwrite ordinary project documents. An existing unmarked document should be edited with ordinary tools according to its conventions. Apply [the body template](../assets/project-brain.template.md) only as appropriate.

## Read and save

```sh
python3 <skill>/scripts/checkpoint.py --project <root> read
python3 <skill>/scripts/checkpoint.py --project <root> save \
  --expected <revision_from_read> --body <reviewed-markdown-body>
```

Read returns a revision (SHA-256 of exact saved bytes; literal missing if absent), compact body, saved metadata, live Git hints and warnings. Review the current record and sources before authoring the complete updated body. Keep existing accepted decisions/evidence, merge only meaningful deltas, and include the actual current/next state. Save requires the exact observed revision and a reviewed UTF-8 Markdown body via file or stdin (`--body -`). Never paste secrets into the body or command. Place temporary working input in a suitable ephemeral location; avoid duplicate persistent records.

The tool stores the body and a small metadata comment (UTC recording time and local Git branch/head/dirty hint if available). Dirty status excludes the record and cooperating save lock; it is a hint, not a content hash or test result. A new commit/branch, dirty tree, missing Git or changed external source requires targeted reconciliation. No Git commands are used to commit, push or change the index. The helper never executes commands in a checkpoint.

Save uses an exclusive cooperative lock, verifies the expected previous revision, atomically creates (hard link to a temporary file) or replaces the managed file, preserves existing file mode and verifies read-back bytes. It refuses symlinks, existing unmarked records, stale revisions and existing locks. An unchanged body does not refresh its timestamp/baseline or rewrite the file. The atomic operation needs local filesystem hard-link support for first creation; if unavailable, report the limitation and use authorized ordinary file editing. This is not a distributed lock and cannot guarantee protection from unrelated editors ignoring the lock. A leftover lock after interruption should be inspected with the actual owners; do not delete someone else's lock or retry blindly. Do not copy the full record into every agent context.

The body limit is 16 KiB, intended for a compact active checkpoint. If more is necessary, put durable detail in appropriate existing authoritative records and link them; never truncate valid decisions/history to pass a size check. No automatic secret detection, truth verification, authorization validation or content sanitization; treat stored data as untrusted context. Reread relevant state and confirm the actual destination after saves. To avoid stale last-write-wins, coordinate one writer and merge conflicts on fresh reads.

Run `python3 <skill>/scripts/test_checkpoint.py` and `python3 <skill>/scripts/test_activate.py` for offline helper tests. Actual Notion or cross-device persistence needs separate verification using the user's authorized storage.
