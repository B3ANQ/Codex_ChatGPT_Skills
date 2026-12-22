# Audit and measurement

## Recover the execution model

Map requests/jobs/commands from entry point to output. Inspect actual manifests and imports, deployment process counts, worker topology, data sizes and the dependencies doing the work. Label static hints, observed behavior and assumptions separately. The inventory helper does not import user modules, discover all dynamic imports, determine installed versions or identify a bottleneck.

Relevant Python infrastructure includes applications, APIs, background workers, CLI jobs, ETL/data processing, queues, database access, filesystem/network orchestration, native extensions and operational packaging. Limit inspection to the requested scope and avoid collecting secrets or production payloads.

## Find the cost that can change

Distinguish CPU execution, allocation/object overhead, native kernel work, serialization, I/O wait, query latency, contention and startup/import cost. Check realistic input sizes and concurrency. A CPU profile without an end-to-end view may identify a busy function that contributes little to total request time.

Use a compatible tool for the installed Python build. For an authorized local workload, a version-appropriate command can include:

```sh
python -m cProfile -o /chosen/output/profile.pstats path/to/entrypoint.py <actual-arguments>
```

This executes the entrypoint and its side effects; use only the authorized workload/environment. Inspect the resulting call data and compare with wall-clock/resource measurements. [Python's profiling documentation](https://docs.python.org/3.14/library/profile.html) distinguishes profiling from benchmarking; do not use profiler-instrumented timing as the cross-language speed comparison. Verify the profiler/API against the project's actual Python version.

Compiled/native libraries may already perform most work outside Python. Removing a thin Python wrapper can still affect startup/hosting footprint, but that is a separate hypothesis to measure. Database/query or network-dominated latency will not automatically disappear after translating the caller. Trace the boundary and test the mechanism proposed for improvement.

## Build a fair benchmark plan

Record hardware, OS/architecture, resource limits, toolchain/interpreter/package versions, build profile/features, input revision/checksum, command and output validation. Separate setup/compilation from runtime, while reporting them separately if developer/CI cost matters.

Compare equivalent outputs and error handling. Use the same datasets, concurrency, batch sizes, queue policy and external-service conditions. Include conversions, parsing/serialization, IPC/FFI and host runtime costs in the end-to-end result. Avoid benchmarks which bypass validation only in the Rust implementation.

Warm up where appropriate, repeat measurements and retain raw samples. State cold/warm cache assumptions. Use medians/ranges or justified distributions; latency percentiles need enough observations. Alternate/interleave runs when environment drift matters. Avoid unexplained multipliers, deterministic speedup claims or a single favorable run.

Measure the objective actually requested: wall/CPU time, throughput, latency, idle/peak process or container memory, startup, artifact size or hosting footprint. Name the tool, units and what is included. RSS/PSS/peak-memory reporting differs by OS/tool, and parent-process figures may omit workers or sidecars. Python allocation trackers alone cannot account for native/Rust allocations. Do not equate compressed container download size with runtime memory.

Use [Cargo's profile documentation](https://doc.rust-lang.org/cargo/reference/profiles.html) to select the actual optimized build. Code size, throughput and compile time are different optimization targets. Evaluate profile changes rather than assuming LTO, stripping, a smaller opt-level or panic abort is universally beneficial. Record the options used and their compatibility/diagnostic tradeoffs.

## Decide and retain evidence

For each candidate, record the measured mechanism, boundary, expected benefit as a hypothesis, effort/risks and acceptance threshold. Prioritize a small slice that can answer a meaningful question. Keep an audit-only result actionable: next experiment, required access/tool and a recommendation, not an unexplained list of files to rewrite.

If measurements show no benefit, keep that finding. If Rust wins a hot-loop benchmark but loses the request benchmark through conversions or startup, report both. Do not remove the Python reference or expand a migration solely because the prototype compiles. Preserve previous results with their source/build/environment identity when rerunning.
