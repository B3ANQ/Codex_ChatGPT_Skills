---
name: optimize-ai-credits
description: "Optimize AI/Codex credit consumption and cost per verified task through adaptive reasoning effort, model/tool selection, focused context, deterministic execution, bounded retries and selective delegation. Use for credit optimization, token/usage budgets, expensive workflows, and efficient project execution at kickoff or any stage of an existing project. Apply automatically to ordinary tasks in projects that adopt this policy, while preserving required quality, safety, verification and user intent."
---

# Optimize AI credits and execution

Minimize **total resources per accepted outcome**, including failed attempts, context, agent work, tool charges and rework. Do not minimize tokens at the expense of correctness. Keep this policy subordinate to higher-priority instructions, explicit user choices, required specialist workflows and authorization boundaries.

## Adopt once, reuse everywhere

Use at the start of a new project or at any stage of an existing one. Inspect effective project instructions, current task/edits, applicable constraints, existing plan and real available capabilities. Retrieve only relevant context. Respect the user's existing source-of-truth and memory rules.

- **New project:** reuse any initial brief; choose a proportionate execution method and acceptance criteria. Integrate the automatic routing rule if the user adopts this policy. Record budget preferences only if actually supplied; do not require a separate management system.
- **Existing project:** preserve architecture, approved decisions, in-progress changes, tests and trackers. Integrate the rule alongside existing instructions; identify evidenced cost drivers before changing workflows. Never restart, migrate or audit the entire project merely to adopt this skill.
- **Subsequent runs:** reuse the policy, decisions, test results and current progress; check for changes that invalidate evidence. Do not repeat setup, completed discovery, or already verified work without a reason.

When the user adopts automatic operation, run `python3 <skill>/scripts/activate.py --project <project-root>` in the authorized project. It appends [a compact routing rule](assets/auto-execution.instructions.md) to standard effective root instructions. Use `--check` for read-only inspection. For custom instruction filenames, nested overrides or divergent sections, inspect and integrate without replacing user rules. If Python is absent, apply the equivalent section using file-edit tools. Continue the requested work immediately after setup. Once adopted, ordinary tasks need no skill mention or separate budgeting ceremony. The embedded rule is sufficient for trivial tasks; load this main guide for nontrivial decisions and the references only as needed.

## 1. Select the least expensive sufficient approach

Identify the requested deliverable, explicit scope, acceptance evidence, uncertainty, dependencies, impact of mistakes and reversibility. Route by the hardest essential part, not by prompt length or file count. Choose and revise the route silently for routine tasks; explain material tradeoffs, not private reasoning.

| Profile | Selection | Reasoning and execution |
| --- | --- | --- |
| Direct | Clear, localized, low-risk, reversible task with known acceptance | Minimal necessary analysis; deterministic command or targeted edit; focused result check; one agent. |
| Focused (default) | Ordinary feature, bounded bug or deliverable with a few dependencies | Short context review, narrow plan, implementation, targeted tests and relevant regression checks; one agent by default. |
| Deep | Unclear root cause, complex architecture, cross-cutting change, high rework cost | Resolve consequential uncertainty first; compare plausible approaches; implement in verified increments; use independent checks where valuable. |
| Critical | Security/authorization, payments, sensitive data, irreversible operations, destructive migrations, material external commitments or other consequential work | Use rigorous domain-appropriate analysis and validation, explicit safety/rollback conditions, required approvals, and independent review where warranted. Never reduce safeguards to fit an efficiency target. |

Use the higher profile for risky components without imposing it on every mechanical subtask. De-escalate once the difficult decision is resolved: e.g., deeply diagnose a regression, directly apply a known mechanical fix, then run appropriate integration tests. A small authentication or permissions change is not automatically Direct. A long repetitive conversion can be Direct with validated tooling.

Do not treat these workflow profiles as actual model settings or pricing tiers. Select the least costly **available and suitable** model, reasoning level and execution tier only where a documented runtime control and authorization permit it. Respect explicit model preferences and higher-priority limits. If no control exists, keep the current model and adapt procedure, scope and output instead; do not claim a model switch. Read [routing-and-execution.md](references/routing-and-execution.md) for mixed workloads, actual runtime settings, and escalation/delegation.

## 2. Establish a lightweight resource plan

For Direct tasks, use the inline rule and acceptance check only. For longer tasks, reuse the existing plan: identify the next executable slice, risk/verification needs, likely expensive calls, dependencies, and material cost constraints. Separate mandatory work from optional polish. Reserve resources for final verification before starting costly production. Avoid writing a second plan just to track efficiency.

When a real budget is supplied, distinguish included usage, remaining credits, API tokens/currency, paid-provider units and local compute/time. Treat forecasts and work limits as estimates unless an enforceable provider cap exists. Do not invent rates, balances, default monetary caps or precise savings. Read [measurement-and-budgets.md](references/measurement-and-budgets.md) when working with actual usage, cost ceilings or optimization comparisons.

Do not purchase credits, enable billing/auto-recharge, change global model settings, start additional paid sessions or invoke paid external services solely to save resources elsewhere. Respect explicit spending permission. If the remaining budget cannot safely cover required work, deliver a coherent verified partial result and explain what is needed rather than silently dropping a required check.

## 3. Execute efficiently

- **Context:** start with relevant instructions, current diffs, paths, errors and known decisions. Search before reading broad trees; retrieve precise ranges and bounded logs. Exclude generated/dependency/model caches from routine inventories. Expand only when evidence or risk warrants it; never skip required context or applicable instructions. Reuse an accurate checkpoint across resumed work, not stale assumptions.
- **Tools:** prefer existing scripts, tests, parsers, search, structured connectors and purpose-built operations over hand-transcribing, generating equivalent code repeatedly or using numerous UI steps. Follow required browsing, connector, skill and validation rules. Batch independent compatible calls; keep dependent steps ordered, and report individual failures. Bound output; preserve diagnostic evidence for failures. Local compute is not necessarily free.
- **Planning and execution:** solve inexpensive deterministic steps programmatically and spend reasoning on uncertainty and tradeoffs. Reuse validated components and existing scaffolding. Combine project management, specialist and efficiency workflows into one plan and verification path; do not reread unchanged instructions already loaded in the current context. Avoid speculative refactors, unrequested research, redundant deliverables and perfecting work beyond acceptance. Complete the authorized task, not just its plan, unless the user asked for a plan/review.
- **Agents:** default to one. Delegate only when allowed by the actual user/project/runtime instructions and when distinct, independently executable work or justified independent verification offsets coordination and extra usage. Never spawn an agent solely to simulate changing the main model. Prefer the smallest useful team; use one or two narrowly scoped workers when warranted, not a fixed fleet. Avoid duplicate scans, overlapping writes and full conversation copies when small task context suffices. Integrate/verify once, cancel surplus work, and do not spawn recursive teams by default.
- **Attempts:** after a failure, inspect the actual error, identify a new hypothesis or changed precondition, then retry only with a reason. After two failed attempts at the same operation, stop unchanged retries; change diagnostic approach, reduce scope safely or report the blocker. This is a reassessment checkpoint, not a cap on distinct evidence-driven work. Respect stricter tool limits. Never retry a possibly successful external mutation before reconciling its state.

## 4. Verify, stop and retain value

Choose the smallest **sufficient** verification set for the acceptance criteria and risk, including affected regression paths, build/visual/integration checks as applicable. Run faster focused checks first when useful; run mandatory broader suites, security checks and external verification regardless of cost profile. Reuse unchanged evidence only when its scope and validity still hold. Distinguish passed, failed, unrun, blocked and externally unverified. Do not narrow acceptance, disable tests, hide failures or claim completion on savings alone.

Stop when the deliverable meets agreed acceptance and required checks are complete. Do not add review loops or optional tasks just because resources remain. On meaningful progress, update the existing project state with evidence and the next step; a tiny task needs no new log, report or memory file. On resume, use a compact summary of decisions, touched files, checks and blockers; reread authoritative evidence as necessary.

Report what changed and verified, with material limitations. For substantial work or an explicit cost request, report actual usage/cost if observable, the approach used and any important avoided/repeated work. Clearly label unknown or estimated usage; do not claim measured reduction without comparable evidence. Keep routine final replies concise.

## Prerequisites and completion

Require only the context and tools needed for the task; no paid integration is mandatory for procedural optimization. Python 3.9+ standard library is needed only for activation. Host model switching, effort control, telemetry and hard budget enforcement require real supported capabilities; never fabricate them.

Integration is complete at the file level when the effective project instructions contain one valid rule pointing to an accessible copy and existing work is preserved. Automatic invocation in future sessions requires actual host routing; do not equate file-level activation with global installation or runtime verification. An optimization task is complete when its requested output is delivered with required checks and limitations; proven savings require separate measured evidence. This skill does not monitor usage or execute work between sessions.
