# Python → Rust — {{project_or_scope}}

Updated: {{date}}. Mode: {{audit_only | planning | implementation | rollout}}.
Reuse the current project record. Replace placeholders with evidence, an explicit assumption or unknown; omit unnecessary sections. Do not manufacture measurements.

## Objective and current state

- Requested outcome: {{latency_throughput_memory_startup_footprint_or_other}}
- Scope and preserved behavior: {{actual_boundaries_and_exclusions}}
- Current Python/Rust/runtime/deployment versions: {{observed_versions_or_unknown}}
- Existing work/edits and authoritative records: {{paths_and_constraints}}
- Representative workload and baseline: {{source_inputs_environment_and_measurements_or_pending}}

## Inventory and candidates

| Component / source | Role and boundary | Observed constraint / evidence | Proposed Rust route | Expected benefit hypothesis | Risks / remaining dependencies | Acceptance / next action |
| --- | --- | --- | --- | --- | --- | --- |

Static inventory coverage/limits: {{scanned_skipped_unparsed_dynamic_or_inaccessible_parts}}

## Contract and parity

| Contract / case | Python behavior or specification | Rust behavior / intended mapping | Test evidence | Status / unresolved decision |
| --- | --- | --- | --- | --- |

Include relevant numeric, Unicode, error, serialization and side-effect boundaries. Keep intentional behavior changes separate from parity.

## Incremental plan and implementation

| Stable task / slice | Deliverable | Dependencies / actor | Acceptance | Current state / evidence |
| --- | --- | --- | --- | --- |

Selected architecture and rationale: {{extension_cli_worker_service_or_other}}

Dependencies/toolchain/packaging required: {{actual_requirements_and_missing_prerequisites}}

## Results and adoption

- Functional/parity checks actually passed: {{commands_and_results}}
- Performance results: {{comparable_before_after_with_units_variance_and_environment_or_unmeasured}}
- Metrics/regressions still unresolved: {{actual_findings}}
- Selection/cutover mechanism and authorization: {{actual_project_workflow}}
- Rollback triggers and procedure: {{specific_recoverable_steps}}
- Python/native dependencies still required: {{explicit_remaining_runtime}}
- Completion level: {{inventory | measured_audit | source_written | compiled_parity_tested | benchmarked | deployed}}
- Next action: {{ready_work_or_exact_blocking_input}}
