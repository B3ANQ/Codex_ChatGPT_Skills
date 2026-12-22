---
name: manage-project
description: "Automatically organize and drive project work whenever the user asks to execute a task: build, implement, fix, modify, create a deliverable or resume work, without requiring an explicit skill mention. Set up missing planning and tracking, execute the requested scope, verify results and update progress. Use at project kickoff or any stage of an existing project, also for project management, priorities, roadmaps, dependencies, risks, recovery and delivery. Keep simple tasks lightweight and respect questions, reviews and plan-only requests without starting unrequested implementation."
---

# Project Management

Turn the user's objective into an executable plan, advance the authorized work, and keep project decisions and progress grounded in evidence. Match the user's language for plans and reports; respect an established project language.

Use this skill **at the start of a new project or at any stage of an existing project**, including discovery, implementation, recovery, delivery and maintenance. Integrate with the current architecture, methods and records. Never require a restart, a new technology stack or a new management platform to introduce project management.

## Automatic activation and setup

Treat an ordinary request to execute project work as the trigger: for example, "fix this bug", "add this feature", "produce the document" or "continue the project". The user does not need to name this skill, request a roadmap or separately authorize routine management setup. Preserve their requested scope; one task does not authorize execution of the whole backlog. Informational questions do not start implementation; a review or plan-only request remains limited to that deliverable.

On the first use in a project that has adopted this automatic workflow:

1. Read the effective project instructions and identify the existing plan/tracker, relevant work and missing management elements.
2. Ensure future tasks have a persistent routing rule. For standard Codex instructions, run `python3 <skill>/scripts/activate.py --project <actual-project-root>` yourself; this appends the bundled activation section to the active root `AGENTS.md` or nonempty `AGENTS.override.md` and preserves existing text. Do not ask the user to run it or confirm this already requested setup. Python 3.9+ is needed only for this helper; file-edit tools can integrate [the activation section](assets/auto-execution.instructions.md) when Python is unavailable.
3. If custom instruction filenames, nested overrides or settings change the effective routing, integrate the section in the appropriate authorized instruction file rather than creating a competing rule. Inspect and merge divergent existing sections; never overwrite user customizations or duplicate the block. The helper deliberately refuses conflicting sections and symlinks.
4. Prepare only the planning/tracking needed for the task, then execute it in the same session. Do not finish after activation, document scaffolding or a proposed plan when the user requested execution.

On later tasks, reuse the rule and existing records. `activate.py --project <root> --check` checks the standard routing file without writing. Activation configures **this project** to reference an accessible skill; it does not install a global skill, copy the skill into unrelated projects or verify the host's runtime discovery. A source folder outside a discovered skills location needs this routing rule or a real installation. Never claim universal automatic activation from metadata alone. Preserve applicable instruction precedence, permissions and explicit user choices.

Scale automatic preparation:

| Work requested | Management preparation |
| --- | --- |
| Small, clear, low-impact task | Inspect the relevant context, define the expected result, execute and check it; use a brief sequence and update an existing record if useful. No mandatory new plan file or project-wide intake. |
| Several steps or meaningful dependencies | Reuse the current tracker/plan; add a small task sequence and acceptance checks. Create one persistent record only if continuity requires it and none exists. |
| Large, uncertain or cross-cutting work | Diagnose the project state, establish/update deliverables, milestones, dependencies and material risks, then advance the ready work within the requested scope. |

Unknown project-wide staffing, budget or dates must not block a self-contained task. Ask only when the missing information changes the next action materially. Do not duplicate domain work: use the appropriate domain skills for implementation, design, research or validation while this skill coordinates the task lifecycle. Do not add a per-task approval gate for planning, tracking or ordinary reversible execution.

## Operating contract

- Inspect before acting. Reuse existing plans, backlogs, decisions, deliverables and tools; preserve user changes.
- Distinguish facts, assumptions, estimates, proposals, commitments and verified outcomes. Attach a source/date to material status claims.
- Scale the process to the work. A solo project can use one concise control document and a short task list; introduce formal roles, iterations or registers only when useful.
- Respect the requested mode: review, planning or execution. A planning-only request ends with the plan. A request to lead execution includes advancing authorized tasks and verifying results; do not repeatedly stop at advice.
- Keep one authoritative record per type of information. Use the existing issue tracker for tasks when present; link to it from the plan rather than maintaining a conflicting copy.
- Ask only for a material missing decision that cannot be found in available context. Continue independent work while waiting. Do not invent dates, budgets, owners, research, approvals or completed work.
- Preserve the user's authority over business commitments, spending and scope. Use existing authorization for routine reversible work. Do not send messages to people, buy resources, publish or deploy without the relevant authorization.

Read [planning-and-triage.md](references/planning-and-triage.md) when diagnosing, estimating, prioritizing or rebuilding a schedule. Read [execution-and-reporting.md](references/execution-and-reporting.md) when coordinating execution, resolving blockers, handling changes or preparing delivery.

## 1. Diagnose the actual starting point

Inspect applicable instructions, the brief, repository or workspace structure, project documents, active work, task boards, configurations, deliverables, validation results and relevant available connected sources. Read only what concerns this project. Check current edits and task ownership before changing files or taking over work. Do not require a repository for a nontechnical project.

For small tasks, inspect only the relevant context and answer the task-level questions needed to proceed; do not perform a full-project inventory. For broader work, establish:

| Question | Required result |
| --- | --- |
| Why does the project exist? | Intended user/business outcome and measurable success criteria |
| Where is it now? | New, ongoing, recovery, delivery or maintenance; completed and remaining work with evidence |
| What governs it? | Agreed scope, exclusions, constraints, decisions and relevant project instructions |
| Who can do and decide what? | Available roles, capacity, decision owner and unresolved ownership |
| What can be used? | Actual tools, environments, accessible sources and existing records |
| What is uncertain? | Missing information, assumptions, blockers and next validation steps |

When documents disagree, retain both references, identify the conflict and use the latest authoritative decision. A recent claim without evidence does not automatically outweigh a validated artifact. Mark inaccessible or unverified work as such; do not treat it as absent or done.

## 2. Choose the integration path

### New project

Clarify the outcome, users, smallest useful deliverable, scope boundaries and acceptance criteria. State assumptions when the brief is incomplete. Plan discovery for unresolved high-impact questions before committing dependent implementation. Establish a proportionate delivery approach and the minimum persistent project record. Preserve any existing material even if the project is described as new.

### Existing project

Recover the agreed objective and current baseline. Reconcile plan/board status against actual deliverables and checks. Separate completed, in-progress, blocked, obsolete and unverified work. Identify gaps and critical delivery risks; retain valid architecture, identifiers, decisions and accepted deliverables. Propose a recovery plan only where evidence warrants it. Integrate missing management information incrementally; do not recreate every task or reopen accepted work without a reason.

### Subsequent runs

Read the current record and recent changes first. Reconcile only the differences since the previous checkpoint. Reuse stable task/risk/decision IDs and existing file locations. Preserve the approved baseline and history when updating forecasts. Do not append duplicate templates, create a second backlog or overwrite edits made by the user or another contributor. Revalidate evidence affected by changes; do not rerun unrelated completed work.

## 3. Establish an executable plan

Choose the existing project document/tracker as the authority. If none exists, use [project-control.template.md](assets/project-control.template.md) as a starting point for one document in the project's normal documentation location. Adapt it, omit unused sections and resolve or explicitly label placeholders. Do not overwrite an existing file or introduce a fixed directory scheme unnecessarily. For chat-only planning, provide the same essential information without requiring files.

For a small self-contained task, retain its expected result, short action sequence and result check; a full plan is unnecessary. For work that needs a persistent plan, define:

1. **Outcome and scope:** value to deliver, success measures, in/out of scope and constraints.
2. **Deliverables and acceptance:** observable completion conditions and how each will be checked.
3. **Milestones:** dependencies, exit criteria, baseline dates if agreed, forecast ranges and confidence.
4. **Actionable tasks:** stable ID, concrete output, priority/reason, owner or unassigned, dependencies, estimate with unit/uncertainty, status and acceptance evidence.
5. **Resources:** actual availability, capacity and known costs; distinguish confirmed limits from planning assumptions.
6. **Risks and issues:** probability/impact where justified, owner or unassigned, trigger, mitigation, contingency and next action.
7. **Coordination, when needed:** who needs which decisions or updates, the agreed checkpoint cadence and existing channel; do not imply that reports will be sent automatically.
8. **Immediate execution:** the next ready task, responsible actor, expected result and validation step.

Do not treat effort as elapsed time or schedule dependent tasks in parallel. Plan around actual availability, approvals, external lead times and the longest dependency chain. When capacity is unknown, provide a conditional sequence and ask for the capacity needed to turn it into a credible calendar. Label provisional dates; preserve hard constraints and surface infeasibility.

Use priority to balance value, urgency, risk reduction and dependencies. Separate committed scope from optional improvements. Name the smallest useful first delivery. Select a method suited to the project; do not impose Scrum, sprints, story points, RACI or a large document set by default.

## 4. Direct and advance execution

For every execution request, start this loop automatically after the minimum necessary setup and stay within the authorized scope:

1. Reconcile the current task state and authorization with live evidence.
2. Select the highest-priority ready task needed for the user's current request whose prerequisites are satisfied. Do not switch to unrelated backlog items. If ownership belongs to someone else, coordinate through authorized channels rather than overwriting their work.
3. State the next concrete result briefly, then perform the work using the appropriate tools and relevant domain skills. Delegate only when delegation is authorized and useful; do not manufacture a team or parallel capacity.
4. Verify the resulting deliverable against its acceptance criteria using proportionate checks.
5. Update the authoritative task status, evidence, remaining work, risks and schedule impact.
6. Continue to the next ready action until the requested scope is delivered or a real blocker/required decision prevents further progress. Continue independent tasks when feasible.

Use the project's existing task states. If none exist, use `todo`, `in_progress`, `blocked`, `in_review`, `done` and `cancelled`. Move to `done` only when the required acceptance is evidenced. Artifact creation, a submitted request, passing one narrow test or a forecast is not necessarily delivery. Use `in_review` when a required human acceptance is still pending.

When blocked, record the exact obstacle, affected tasks/milestones, evidence, unblock action, owner/decision needed and any workable alternative. Do not silently skip a mandatory dependency. Prepare a concrete recommendation for decisions, with impact on scope, time, cost and quality. Reuse prior approvals; do not introduce approval ceremonies for ordinary work.

## 5. Control changes and communicate progress

Record meaningful scope, deadline, budget or architecture changes with the reason, alternatives, impact and actual decision. Do not turn a proposal into an approved commitment. Reassess dependent tasks and risks after a change. Retain the original baseline alongside the current forecast so delays remain visible.

Report results, next actions and material exceptions in the user's language. Use [status-update.template.md](assets/status-update.template.md) when a structured update helps; keep routine updates short. Show verified completions, current work, blockers, forecast confidence and the next decision or action. Explain the basis of any overall health assessment. Do not invent progress percentages or report a blocked milestone as on track merely because many small tasks are done.

Apply the workflow automatically when an execution request is routed here; it does not monitor a project between sessions, send recurring updates or schedule reminders by itself. Use an available scheduling tool only when the user requests or authorizes that behavior, and verify creation separately. A missing optional integration must not block local planning or available execution.

## 6. Verify delivery and hand over

Compare actual deliverables with the requested scope, success measures and acceptance criteria. Record verification methods/results, required acceptance, unresolved defects and operational handover when relevant. Recheck the critical user/business journey, not just individual task output. Present unfinished work as unfinished; specify the next action and responsible actor or missing owner. At a meaningful closeout, retain useful lessons and maintenance/follow-up ownership without requiring a formal retrospective for every small task.

Distinguish these outcomes:

- **Management integrated:** the current state is reconciled, records are usable, responsibilities/unknowns and dependencies are explicit, and the next action is executable or precisely blocked.
- **Automatic routing configured:** the applicable project instruction file contains one valid activation section pointing to the accessible skill. Distinguish this file-level check from observing the host invoke it on a later task.
- **Planning delivered:** the requested plan is coherent and usable, with estimates/assumptions separated from commitments; implementation may remain unstarted.
- **Execution delivered:** the requested deliverables meet their verified acceptance criteria; any required external acceptance or remaining limitations are stated.

## Prerequisites and limits

Require an identifiable objective or enough context to formulate a provisional one. Need access only to the material and tools required for the requested work; diagnose missing access precisely and proceed with the accessible scope. A text plan needs no paid platform or plugin. Project-level automatic routing needs an accessible skill and an effective instruction section or discovery mechanism; report missing write access without claiming activation completed, and still perform the accessible requested task. The activation helper needs Python 3.9+ (standard library only); test it with `python3 <skill>/scripts/test_activate.py`. Execution needs the appropriate project permissions, tools, inputs and skills. Scheduling, purchasing and external communication need their actual tool/access and authorization.

Do not guarantee a deadline, cost saving or business outcome. Do not invent legal, security, financial or technical validation. Identify specialist input needed for a real deliverable without turning hypothetical concerns into a blocking checklist. Conclude with what changed, what was verified, where the authoritative record lives and what remains.
