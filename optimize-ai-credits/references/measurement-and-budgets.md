# Measure resource efficiency without false precision

Read when the user requests actual consumption, an enforceable limit, resource comparisons, or cost optimization over recurring workload. Normal tasks do not need a usage ledger.

## Understand the meter before estimating

- Distinguish included ChatGPT/Codex usage, additional credits, API-key billing, other providers' usage/fees, and local compute/time. These are not interchangeable units. See current [Codex pricing and usage](https://developers.openai.com/codex/pricing/) and [API pricing](https://openai.com/api/pricing/) only when relevant.
- Use actual authorized usage reports, provider responses, documented counters or user-provided exports/screenshots. Record source, account scope, task/time window, unit, model/tier if known, and whether values are observed, estimated or unknown. Do not seek billing credentials or inspect unrelated account secrets/logs.
- If task-level telemetry is not exposed, report qualitative resource choices. Account-level balance deltas may contain other concurrent activity, delayed charges, resets or replenishments. Attribute a delta to the task only when scope, window, other activity and counter semantics make that defensible.
- Use documented accounting fields for API estimates; include relevant input, cached input, output and reasoning as defined by that provider, avoiding double counting. Keep distinct fees and currencies separate. Never convert API prices, tokens or elapsed time into subscription credits without a verified mapping.

## Bound work without sacrificing verification

For a known budget, record the actual unit, available/authorized amount, source/time, and scope. Reserve a credible portion for required checks and recovery, based on the task rather than a universal percentage. Prioritize essential deliverables. Forecast uncertain stages with ranges or explicit unknowns. Use provider enforcement only if a real cap exists and the user authorized that setting; an internal work limit or alert is not a hard billing cap. Do not start a materially costly stage that cannot fit a verified hard limit. Reconcile actual usage when available before another costly stage. When usage is unknown, avoid optional extra paid operations and explain that exact budget enforcement is unavailable; ask only for a blocking decision.

For expensive operations (large generation batches, repeated renders/builds, parallel work, external requests), establish a useful output/checkpoint and a stopping condition. Use inexpensive previews or representative checks where valid; still produce and verify the required final output. On failure, distinguish transient, deterministic, permission and unknown-outcome errors. Stop unchanged retries. Reconcile external effects before retrying.

## Compare actual efficiency, not superficial activity counts

Use an existing project record or [a compact measurement template](../assets/efficiency-record.template.md) if repeated measurement is worthwhile. Compare equivalent accepted work, same quality/acceptance rules and comparable scope, inputs, meter and environment. Include retries, failed/abandoned attempts, agent coordination, verification, and attributable fees. Keep uncertainty visible. Do not exclude the cost of the new optimization workflow from the comparison.

If both baseline and optimized consumptions are attributable in the same unit and baseline > 0, compute absolute saving = baseline - optimized; relative saving = 100 × (baseline - optimized) / baseline. For repeated comparable tasks, total resource usage / accepted outcomes is useful when the denominator is nonzero; report failure rate and rework too. Do not interpret fewer tool calls, shorter answers or faster wall time alone as fewer credits. Do not change the user's task or omit failures to improve the metric.

If credible comparison data is missing, label improvement as a hypothesis. The user can later supply usage records; do not execute duplicate real project tasks just to obtain a baseline. No monitoring, automatic billing or scheduled reports without a separately authorized and working mechanism.
