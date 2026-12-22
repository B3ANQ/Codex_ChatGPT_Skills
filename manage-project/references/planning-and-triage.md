# Planning and project triage

## Recover evidence before estimating

Use the brief and authoritative decisions to establish the intended outcome. Inspect current artifacts, existing task IDs, actual validation and the user's in-progress work to establish reality. Prefer a scoped inventory over a long speculative audit.

Classify an item as:

- Accepted/completed: the defined result and acceptance evidence exist.
- In progress: work exists but exit conditions are not yet met.
- Blocked: a concrete prerequisite prevents execution.
- Unverified: reported progress cannot be confirmed with available access.
- Remaining: required and not started.
- Cancelled/superseded: explicitly removed or replaced; retain the reason and relation.

Do not infer that a feature is usable solely because a file or screen exists. Do not infer that every undocumented task must be recreated. Identify conflicts between board state and reality before changing either.

## Scale the approach

| Situation | Useful default |
| --- | --- |
| Solo project, small scope | One control document, short ordered backlog, one active task |
| Iterative product with changing requirements | Prioritized backlog, small usable deliveries, feedback checkpoints |
| Fixed external event/date | Work backward from acceptance and delivery lead times; protect critical dependencies |
| Team with handoffs | Explicit owners and decision authority, dependency coordination and a shared source of truth |
| Project in difficulty | Validate actual progress, protect essential scope, resolve critical blockers and produce a revised forecast |
| Maintenance | Triage by user impact/urgency, preserve service continuity and record verification |

Use the team's existing method when it serves the objective. Recommend a specific process adjustment when needed; avoid changing platforms merely to apply this skill.

## Build the smallest useful delivery

Define the user's observable benefit and the acceptance method first. Identify the minimum complete flow or deliverable that provides it, then separate essential requirements from enhancements. Do not call an incomplete journey a viable first delivery just because its components are small.

Break work into units with a concrete output that can be checked. Split a task when it hides several independent outcomes, has conflicting owners, cannot be estimated meaningfully or cannot be verified without a large later phase. Do not split work into tiny items merely to inflate completion counts.

For technical work, include discovery, integration, data migration, error handling, validation, release preparation and operational handover only where required by the actual scope. For nontechnical work, include content/input collection, production, review, logistics and delivery as relevant. Reuse existing domain skills and standards rather than embedding a universal technical checklist here.

## Prioritize with a stated reason

Use project-native priorities. If none exist, distinguish:

- Critical: blocks the essential outcome, resolves a severe current issue or protects a fixed external commitment.
- High: delivers important value or removes a dependency/risk for the next milestone.
- Normal: required work with no immediate critical constraint.
- Optional: valuable improvement outside the current commitment.

Dependencies can make a lower-value enabling task the next action. Use evidence to explain that choice. Numeric scoring is optional; do not manufacture values for RICE, ROI or expected impact when inputs are unknown.

## Estimate effort and forecast time honestly

Separate effort, duration and cost. Write an effort range with its unit and basis. Write calendar forecasts only with an explicit reference date, timezone where relevant, working days, real capacity and external lead times. Do not equate five working days with five calendar days.

A conditional example: 12–20 hours of effort at 6 available hours/week implies approximately 2–4 working weeks before reviews or external waiting time. It is an estimate, not a deadline or commitment. If capacity is unknown, keep an ordered sequence and request the missing availability instead of inventing an allocation.

Use analogous work, observed throughput or a short discovery task when appropriate. Keep confidence qualitative when there is too little data for probabilities. Reserve uncertainty explicitly for novel work, unconfirmed inputs and external dependencies; do not apply an arbitrary buffer as a guarantee.

Validate the dependency graph: every dependency must resolve to an existing task or named external condition, and there must be no circular dependency. Separate start prerequisites from optional sequencing preferences. Identify the longest dependency chain using estimated durations when known; otherwise identify a provisional critical sequence and state the uncertainty. Respect shared-resource capacity before claiming that tasks can run in parallel.

Keep an agreed baseline date unchanged. Update the current forecast with the reason and impact. If a fixed date cannot accommodate the scope/capacity, present concrete options: reduce scope, change sequence, obtain confirmed resources or move the date through the actual decision owner. Do not quietly compress estimates or lower required quality.

## Assign responsibility without inventing authority

Assign existing people/roles only when their involvement and the assignment authority are established. Otherwise write `unassigned`, propose an owner and identify who can confirm it. The current agent may own actions it can actually perform in the session. Do not invent stakeholder approval or imply that another person accepted a deadline.

For a solo project, one delivery/decision owner can be enough. In a team, distinguish who performs the task, who can accept it and who needs to be consulted. Use RACI only when responsibility ambiguity justifies the extra detail.

## Make uncertainty actionable

Distinguish a risk (a possible future event), an issue (already occurring), an assumption (unverified planning input) and a dependency (required condition). Give each material record an ID and a next action. Do not label every uncertainty a high risk.

Capture probability/impact qualitatively unless measurable data exists. Record the trigger, affected milestone, mitigation, contingency and actual owner or missing owner. A risk is not closed because a mitigation is planned; record what happened and whether exposure remains.
