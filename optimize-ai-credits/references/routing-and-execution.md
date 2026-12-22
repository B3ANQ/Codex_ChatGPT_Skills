# Adaptive reasoning and execution

Read only for nontrivial routing, configuration or delegation. The core rule is enough for simple edits.

## Separate work method from actual runtime controls

Choose the work profile first, then the suitable available runtime configuration for each independently executable stage. These are preferences, not guaranteed provider settings:

| Stage | Preferred approach | If a permitted model/effort control exists |
| --- | --- | --- |
| Extract/format/rename/transform/test execution | Script or existing tool, with input/output checks | Least expensive sufficient option; low effort if supported |
| Local diagnosis and ordinary implementation | Current agent, targeted reading and execution | Low/medium effort as appropriate to uncertainty |
| Architecture, difficult bug, ambiguous contracts | Evidence gathering, compare alternatives, targeted prototype | Stronger reasoning or high effort where justified |
| High-consequence decisions and verification | Specialist workflow, explicit constraints, strong evidence | Sufficiently capable model and reasoning; independent verification if needed |
| Consolidation and handoff | Merge validated evidence, concise result | Avoid another expensive redesign/research pass |

Check the current host's exposed controls, supported models/efforts, real cost and permissions. Do not hardcode a model ranking or assume low effort always yields a cheaper accepted result. A workflow choice does not modify the active request's model. Global/project config edits, CLI sessions, API calls or model overrides can have distinct scope and billing; do not invoke them merely to emulate a role or change your own model in this turn. If the user specifically asks for configuration, inspect relevant current settings and documentation; change only the authorized settings and verify the effect in the actual runtime.

Current official references (verify when needed, not on every task): [Codex configuration](https://developers.openai.com/codex/config-reference/), [Codex subagents](https://developers.openai.com/codex/subagents/), [API reasoning](https://developers.openai.com/api/docs/guides/reasoning). API controls are not evidence of equivalent ChatGPT chat controls.

## Mixed workloads and escalation

- A spelling fix in an ordinary README: locate exact text, modify once, inspect the diff. No full repo scan, roadmap, duplicate review or agent.
- A bug with an unknown cause: reproduce first; read the smallest relevant execution path and failing test; expand based on evidence. Do not repeatedly guess at unrelated patches.
- A new broad feature: settle contracts and dependencies, deliver a tested vertical slice, then independent slices within requested scope. Use existing conventions rather than a new framework by default.
- A seemingly tiny permission change: verify the authorization contract and test allowed/denied paths. Keep the high-consequence validation even if the implementation is one line.
- A large batch transformation: use a tested deterministic script; validate representative inputs and check the whole output with suitable automated invariants. Use manual review where warranted.
- Design/media generation: establish the approved direction, use inexpensive valid previews when available, refine the selected option, then produce and inspect final quality. Avoid generating many full-resolution alternatives speculatively; never substitute a preview for the requested final deliverable.

Escalate based on failed reproduction, unresolved contradictory evidence, incomplete contracts, irreversible effects, cross-system dependencies, security/privacy, or an acceptance check that cannot be met with the current approach. Return to a lighter method after the uncertain piece is resolved.

## Delegate only real work with a net benefit

Parallelism can reduce elapsed time but adds model/context/tool consumption and integration cost. Check dependency graph, actual authorization, file ownership, expected benefit and merge/test overhead. Do not assume extra agents save credits.

When delegation is authorized and beneficial, assign each worker a distinct task, brief context/artifact paths, scope/exclusions, owned files, expected output/evidence, and stopping condition. Keep serial dependencies with the coordinator. Prefer read-only work when write ownership overlaps. Workers return a compact deliverable, changed paths, checks and blockers, not copied transcripts or entire repositories. Use a stronger worker only when a specific hard subproblem requires one and the runtime permits that choice. Stop unused workers. The coordinator remains accountable for integration, regression verification and accurate final status.

Combine this policy with project management and relevant specialist skills. Let the existing tracker hold task state; do not create an efficiency tracker for the same work. An explicit requirement for independent specialist review is not an optional cost-saving candidate.
