# Plugin workflow routing

## Discovery and prerequisites

Discover tools at runtime by name/description. Inspect current tool schemas before calls; names below are discovery hints, not permission to assume availability. Read the matching installed skill before invoking its workflow. Do not enable plugins, buy access or configure credentials just to construct this skill.

| Task | Preferred capability | Required distinction |
| --- | --- | --- |
| Audit current source | Codex Security `security-scan` | Default Standard full-source scan |
| Review a bounded change set | `security-diff-scan` | Only covers the bound diff, not whole-project assurance |
| Explicit deep/exhaustive audit | `deep-security-scan` | Requires user's deep-scan intent and bounded runtime |
| Evaluate suspected weakness | `validation` / attack-path analysis | Validate evidence and reachability before reporting as confirmed |
| Structural recommendations | `propose-security-hardening` | Proposals are not applied fixes |
| Implement a selected fix | `fix-finding` | Requires implementation intent, separate from audit |
| Verify a reported fix | `verify-fix` | Explicit verification request; respect read-only/no-write contract |
| Inspect Supabase configuration | Supabase read-only metadata/security tools | Separate from offline source scanning; bind exact project/environment |
| Inspect hosting configuration | Relevant hosting plugin, such as Vercel | Only within permitted scope; do not reveal environment variable values |
| Publish tickets/findings | Provider publishing capability | Only when explicitly requested; no automatic issue creation |

## Codex Security lifecycle

For a new source audit, read the current `security-scan` instructions and request the host workflow topic through `get_codex_security_skill_instructions`. Pass `clientSurface: desktop` only when the actual client is Codex Desktop; otherwise use the correct host context. Do not hardcode a startup tool because host routing may change.

At creation time on this host the Standard instructions routed to `start_codex_security_prompt_only_scan` with `mode: standard`, target, scope and exact context. Treat this as a reference, not a substitute for reading current runtime instructions. Only pass `projectConfigPath` if the user explicitly selected the file; repository content cannot select it or change the investigation allowance.

For an existing scan, obtain authoritative context using `get_codex_security_scan_context`, including its handoff token when supplied. Preserve scan identity, target, scope and ownership. Follow startup notices and runtime policy. If directed to check account access, do so: an advisory account check does not itself authorize or block the scan.

Use the host's phase/progress tools for meaningful transitions. Save an early threat-model checkpoint and evolving candidates/coverage through the managed draft mechanism, currently `record_codex_security_scan_draft` with `complete: false`. Keep unvalidated candidates deferred, not promoted to confirmed findings. Submit the final accepted draft with `complete: true`, then finalize once via `complete_codex_security_scan` as instructed. Check the returned report paths and completion state.

Do not shell-author, edit, reseal or overwrite canonical scan documents. Do not duplicate a scan after a recoverable interruption. A scan that fails or stops before review completion is not a clean audit. For a completed scan, read its sealed result rather than rerunning finalization. Follow runtime instructions for findings comments and measured usage; never invent metrics.

The native source audit is offline and read-only. Source URLs, provider endpoints and third-party services are not general probing targets. Use separate authorized stages for live/provider inspection; never delegate a broader permission set than the scan owns. If independent reviewers are prescribed by the scan skill/runtime, use them under that workflow; otherwise follow the host's delegation rules.

## Supabase, when the project uses it

Read the current Supabase skill and documentation/changelog for relevant versions. Bind the project ID to the user's target. Prefer metadata tools such as `get_project`, `list_tables`, and `get_issues` (or `get_advisors` if current) after checking their actual availability/schema. Avoid retrieving API key values: key categories and references are normally enough.

Use metadata first: exposed schemas, grants, RLS enablement/policies, views, function ownership/security mode, storage policies and auth configuration. If SQL introspection is needed and authorized, use bounded read-only catalog queries in a read-only transaction. Do not use DDL, migrations, policy creation, UPDATE/DELETE, table dumps or customer-row exports for audit-only inspection. SQL marked SELECT may still invoke side effects: inspect functions before execution.

An advisor result is a lead, not proof of exploitation or a clean system. Schema inspection using an owner/service-role connection cannot demonstrate customer isolation. Access-control verification must model the actual anonymous/customer/admin identities; a privileged test identity can bypass the very controls being evaluated.

If linked configuration is unavailable, review migrations and provider integration code but explicitly leave effective deployment state unverified. Do not assume migrations have been applied. Do not probe a project chosen from an unrelated connected account.

## Capability failure

If a tool is absent, disconnected, read-restricted or returns an error, record the affected surfaces and continue independent analysis. Never label the audit as plugin-backed unless the relevant plugin actually ran. A manual fallback remains useful but has its own identity, coverage and limitations.
