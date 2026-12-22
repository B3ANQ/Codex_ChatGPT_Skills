---
name: migrate-python-to-rust
description: "Audit Python applications and infrastructure, identify measured CPU/memory/startup bottlenecks and progressively replace suitable components with professional Rust implementations. Use for Python-to-Rust migration, native extensions, Rust CLIs/workers/services, reduced runtime footprint, performance investigations and Rust engineering within new or existing projects. Preserve API/data/error contracts, use fair release-build benchmarks and differential tests, and stage reversible adoption. Trigger on relevant migration requests without requiring an explicit skill mention; respect audit-only and plan-only scope."
---

# Python-to-Rust Migration and Performance

Improve the actual system's efficiency through measured Rust engineering. Audit the Python infrastructure, choose a justified migration boundary, implement the authorized scope, preserve behavior and verify the resulting footprint and performance. Do not promise that Rust automatically makes every workload faster, smaller or cheaper.

Use this skill **at the beginning of a new project or at any stage of an existing project**, including mixed Python/Rust systems, prototypes, production services and maintenance work. Preserve architecture, deployment conventions, user edits, accepted behavior and operational continuity. Introduce Rust incrementally; never require a restart or wholesale rewrite merely to apply the skill.

Match the user's language for reports and established project conventions for code/docs. Combine with existing project-management instructions without requiring a separate manual launch. When adopting automatic routing, integrate [the scoped instruction section](assets/project-instructions.template.md) into the effective authorized project instructions, substituting the accessible skill path and preserving instruction precedence. Reuse an equivalent existing rule; do not duplicate it or claim global installation from a local edit.

## Operating contract

- Respect the requested mode. An audit/plan-only request produces evidence and recommendations; an execution request includes implementation and verification within its authorized scope. Do not convert an audit into a live migration.
- Establish facts before choosing Rust boundaries. A static import graph is not a CPU profile, and a hot loop is not proof of an end-to-end bottleneck.
- Treat API, data, error, resource and deployment semantics as contracts. Preserve existing tests and add missing characterization before replacing behavior.
- Keep one migration record per scope; reuse the current backlog/design record. Use [the audit/migration template](assets/migration-record.template.md) only to fill a real gap.
- Ask only for a material missing decision or required authorization. Continue independent discovery and safe implementation work while waiting. Do not require fresh permission for routine work already authorized.
- Keep Python and rollback paths until the relevant replacement is validated and the requested cutover is authorized. Do not delete the original service, change live traffic, mutate production data or publish packages merely to create a migration plan.
- Separate source written, compiled, parity-tested, benchmarked and deployed. Leave unsupported claims pending.

Read [audit and measurement](references/audit-and-measurement.md) before diagnosis/benchmarks, [migration boundaries and parity](references/migration-boundaries.md) before implementation, and [Rust engineering and delivery](references/rust-engineering.md) before choosing dependencies, concurrency or release configuration.

## 1. Inspect the real project

Read applicable instructions, current edits, entry points, services/jobs/CLIs, dependency manifests and lockfiles, packaging, database/queue/cache usage, native extensions, tests, CI, containers and deployment contracts relevant to the request. Identify Python implementation/version/build, existing Rust toolchain/workspaces/MSRV, supported OS/architectures, resource limits and available representative workloads.

Use `rg` for focused discovery. For a larger codebase, the optional standard-library helper inventories Python files without importing/executing project code:

```sh
python3 <skill>/scripts/inventory_python.py /actual/project
```

Its AST/import counts are navigation hints only. It reports skipped/unparsed files and limits; inspect manifests, dynamic behavior and the relevant code yourself. Use the project's compatible Python parser when newer syntax cannot be parsed. Do not infer bottlenecks or complete dependency coverage from the report.

Map components to inputs/outputs, owners, dependencies and operational roles. Include process topology, worker counts, cold start, serialization boundaries and memory amplification where relevant. Identify reusable Rust/native components already present. Do not scan unrelated repositories, execute setup/build scripts during inventory or expose secrets in the report.

## 2. Establish baseline and migration candidates

Measure a representative Python baseline before asserting a performance opportunity. Distinguish application CPU, Python object/allocation overhead, native-library work, I/O waits, database/query cost, contention, serialization and orchestration. Use the actual installed profiler and interpret its overhead separately from benchmark timings.

For each candidate, record:

| Item | Required evidence or explicit unknown |
| --- | --- |
| Component and purpose | Actual source/entry point and dependency boundary |
| Observed constraint | Profile/trace/resource evidence, workload and environment |
| Candidate Rust route | Extension, executable/worker, service or another justified boundary |
| Expected benefit | Hypothesis tied to measured cost, not a fabricated speedup |
| Compatibility/operational risk | Data/error contracts, dependencies, packaging and rollback |
| Acceptance | Required parity and measurable resource/performance targets |
| Decision | Implement now, investigate, defer or retain; reason and next action |

Prioritize a small, meaningful slice with a measurable outcome. CPU-heavy pure-Python processing or costly object orchestration may be candidates. Database/network waits and work already handled efficiently by native libraries need a different diagnosis before a language replacement can be justified. Consider whether a query/index/algorithm/caching correction meets the objective more directly; do not use that as an excuse to abandon an explicitly requested Rust deliverable.

If measurements are inaccessible, produce a provisional candidate list and an executable measurement plan. For an authorized implementation request, safe scaffolding/characterization can proceed, but report performance gains as unmeasured until tested. Do not block a self-contained Rust task on a full infrastructure audit.

## 3. Choose and document the migration boundary

| Route | Useful when | Costs to verify |
| --- | --- | --- |
| Rust extension behind the Python API | A bounded compute/data core can move while orchestration remains useful | Interpreter compatibility, object conversion/copies, thread attachment, wheel distribution |
| Rust CLI or worker | A batch/stream processing unit has a stable input/output protocol | Process startup, IPC, serialization, streaming, errors and operational packaging |
| Rust service behind an existing interface | A service boundary and runtime footprint justify replacement | Protocol parity, auth, database/queue behavior, cancellation, observability and rollout |
| Larger staged replacement | The requested target genuinely requires removing the Python runtime | Dependency gaps, multiple contracts, transition capacity and incremental cutover |

Use actual project constraints; do not impose microservices, an HTTP hop, Tokio, Axum or PyO3 when they add unnecessary cost. If the goal is removing Python entirely, an extension still requiring Python is only an intermediate step; state the remaining runtime dependency. Preserve ML/data libraries that cannot be replaced within scope, and name any constraint blocking a complete Rust target.

Choose compatible stable Rust/toolchain/crate versions using current primary documentation and the project's MSRV/lockfiles. Do not silently upgrade Python, Rust, the edition or the build system to use a remembered API. Prefer few purposeful dependencies and assess the complete runtime/build artifact, not only the number of source files.

## 4. Capture parity before replacing behavior

Create a characterization/differential harness for representative valid, boundary and invalid inputs. Define the expected behavior from the existing implementation and authoritative contract, including known bugs or intentional changes. Do not preserve an accidental bug without discussing its impact, and do not silently fix it inside a performance migration.

Check numeric ranges/precision, Python arbitrary-size integers, booleans versus integers, missing/null/default values, Unicode and case folding, ordering, encodings, timestamps/timezones, regex behavior, exceptions/exit codes, HTTP status/body/headers and stable serialization as applicable. A Rust type that compiles is not evidence that these semantics match Python.

For stateful infrastructure, cover transactions, retries, idempotency, queue ordering/acknowledgment, backpressure, cancellation, deadlines and shutdown. Use isolated local/test data and avoid duplicate side effects during comparison. Require explicit tolerances for approximate results; do not round away divergences merely to make tests pass.

## 5. Implement professional Rust within the existing system

Add the smallest cohesive crate/module/binary needed, reusing an existing Cargo workspace when present. Separate the core logic from Python bindings, protocol adapters and I/O so parity tests can exercise it independently. Preserve public interfaces or provide an explicit compatibility adapter.

Use clear ownership/borrowing, domain types, checked conversions, structured errors, bounded resource usage and safe Rust by default. Keep normal invalid input out of panic/unwrap paths. Do not add `unsafe`, global state, unconstrained concurrency or speculative zero-copy code as a performance shortcut. Justify and review any required unsafe boundary.

For Python extensions, inspect the installed Python/PyO3 build and supported ABI/interpreters, use the actual version's APIs, and measure conversion/call overhead. Keep Python objects within valid runtime attachment/threading rules; do not assume every interpreter has a GIL or that releasing it alone guarantees a speedup. Test the built extension from the actual supported Python environment.

For workers/services, preserve configuration, permissions, timeouts, error contracts, health behavior, logs/metrics and graceful shutdown. Separate blocking/CPU work from asynchronous execution where relevant, and bound queues, tasks, memory and parallelism. A timeout does not necessarily cancel a blocking job; design actual cancellation/containment if required.

## 6. Verify parity and measure the result

Run relevant project checks, Rust formatting/lints, unit/integration/differential tests and applicable feature/target combinations. Use the established commands; adapt examples in the Rust reference rather than running unsupported targets/features indiscriminately.

Benchmark an optimized release build against the agreed Python baseline on equivalent hardware, workloads, concurrency, outputs and resource limits. Include FFI/IPC/network/serialization and Python host overhead when the chosen route retains them. Separate cold and warm runs, compilation/install time, runtime footprint, binary/wheel/container size, idle/peak memory, latency percentiles and sustained throughput as relevant.

Use [the benchmark template](assets/benchmark-plan.template.md) to record actual methods, repeated samples, units, variance, acceptance targets and raw evidence. Do not compare a debug Rust build to production Python, omit expensive boundary work, or report a tiny microbenchmark as an infrastructure-wide gain. Avoid percentile claims from too few observations. Python-only memory trackers do not measure total native/Rust process memory.

If correctness fails, fix the implementation before claiming an optimization. If gains are absent or a metric regresses, state that result and investigate. Do not suppress failures, remove tests, silently change workloads or claim the requested efficiency from the language choice alone.

## 7. Adopt reversibly and hand over

Prepare an explicit selection/switch mechanism appropriate to the existing system. Keep reference Python behavior and migration evidence available until the replacement meets agreed criteria. For read-only deterministic work, shadow comparison may be useful; do not double-run writes, payments, messages or other side effects. Keep changes to persisted data separately recoverable.

For an authorized release/cutover, verify packaging and target environment, observe the relevant runtime metrics and use predefined rollback triggers. A request to create this skill does not authorize any application deployment. Do not call a local build a successful production migration.

Deliver actual source/config changes when requested, parity results, measured before/after metrics, remaining runtime dependencies, packaging/rollout/rollback instructions and precise limitations. Use the existing project record and the user's language.

## Integration, reruns and completion

**New project:** identify intended contracts and workload, choose suitable Rust components and minimal compatible tooling, and establish functional tests and a measurement baseline. If no Python reference exists, say so and validate against the specification; do not invent before/after gains.

**Existing project:** inspect live code/records and user edits, establish the Python baseline and a limited boundary, add Rust incrementally, preserve current interfaces and test the relevant host/deployment integration. Do not recreate the project, discard working dependencies or delete Python merely to introduce the skill.

**Rerun:** inspect the latest migration state, source/contract changes, evidence and rollout status first. Reuse valid crates, bindings, fixtures, stable IDs and measurements. Do not initialize a second Cargo workspace, overwrite lockfiles or repeat already integrated modules. Revalidate affected behavior and stale benchmarks; retain previous results with their versions/environment rather than replacing them with new claims.

**Prerequisites/limits:** source/contract access for the requested audit, representative workloads for defensible performance claims, and appropriate Python/Rust/build/test tools for implementation. The bundled inventory needs Python 3.9+ only; a compatible parser is needed for newer project syntax. Missing Rust/Cargo does not block the audit, but compilation/tests remain pending until the actual toolchain is available. Do not install global toolchains or alter host configuration merely to create/apply this skill without the relevant authorization. Report unavailable native dependencies, cross-compilation or target packaging precisely.

**Completion:** distinguish static inventory, measured audit, source implementation, compiled/parity-tested replacement, benchmarked improvement and actual rollout. A retained Python dependency, unresolved semantic mismatch, untested target or missed efficiency target remains explicit. Do not promise universal compatibility or performance.
