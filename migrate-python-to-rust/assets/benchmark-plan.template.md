# Benchmark plan and results — {{scope}}

Treat every target below as proposed until agreed, and every result as pending until measured. Keep raw samples or links to the existing benchmark artifacts.

## Comparison contract

- Objective and acceptance targets: {{metric_threshold_and_correctness_requirement}}
- Python reference / Rust candidate revisions: {{source_ids}}
- Boundary under test: {{kernel_only | in_process_extension | command | worker | service_end_to_end}}
- Equivalent behavior and output check: {{parity_method}}
- Inputs, size/distribution, seed/checksum and expected failures: {{representative_workload}}
- Hardware/OS/architecture/resource limits: {{actual_environment}}
- Python/interpreter/build/packages and Rust/compiler/features/profile: {{versions}}
- FFI/IPC/serialization/host/runtime costs included or excluded: {{explicit_scope}}
- Cold/warm state, repetitions, order and concurrent load: {{method}}
- Commands/tools and units: {{exact_reproducible_method}}

## Measurements

| Metric / method | Python samples / summary | Rust samples / summary | Variance / observed change | Acceptance and limitations |
| --- | --- | --- | --- | --- |

Separate wall/CPU time, throughput/latency, startup, idle/peak total-process/container memory, artifact/runtime dependency footprint and build/install costs where relevant. Do not use Python-only allocation data as total memory or a few timings as a reliable p99.

## Conclusion

- Parity: {{passed_failed_pending_with_evidence}}
- Benefit established for this boundary/workload: {{measured_result_or_not_established}}
- End-to-end impact: {{measured_or_unmeasured; do_not_extrapolate_kernel_result}}
- Regressions/tradeoffs: {{actual_findings}}
- Decision and next experiment: {{retain_iterate_expand_or_defer_with_reason}}
