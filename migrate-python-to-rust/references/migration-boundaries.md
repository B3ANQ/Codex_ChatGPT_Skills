# Migration boundaries and semantic parity

## Select an appropriate boundary

Move a stable unit with a concrete input/output contract. A native extension can retain Python orchestration and dependencies; a CLI/worker can isolate a streaming/batch protocol; a service replacement can remove a runtime process but adds operational requirements. None is automatically the right architecture.

[PyO3](https://pyo3.rs/main/) supports Rust/Python bindings; its supported versions and APIs evolve. Inspect the project's installed versions and supported interpreter/ABI matrix. Use an existing extension/build workflow when present; introduce maturin or another backend only when appropriate. Benchmark the built optimized extension from the actual host Python environment. A Rust binary embedding Python is not a Python-free deployment.

Batch meaningful work across the boundary where suitable. Measure Python object conversion, copying, ownership/lifetime and serialization costs. Do not call a tiny Rust function thousands of times and assume the call overhead is irrelevant. Zero-copy designs require explicit memory layout, validity, ownership and mutation guarantees; they are not a free default.

Check [PyO3's threading guidance](https://pyo3.rs/main/free-threading) and [performance guidance](https://pyo3.rs/main/performance.html) for the actual versions. GIL-enabled and free-threaded Python builds have different implications. Only detach Rust work when it does not require attached Python access and satisfies the current API's safety constraints. Do not transfer borrowed interpreter state across arbitrary threads or claim that all Python always serializes on one GIL.

## Preserve semantics deliberately

| Contract area | Migration checks |
| --- | --- |
| Integers | Python's arbitrary precision versus chosen Rust range; checked overflow, boundary values, division/remainder and conversion errors |
| Numeric data | Floating tolerances, rounding, NaN/infinity, decimal requirements and aggregation order |
| Inputs | Missing versus null, booleans versus integers, defaults, coercion and validation order |
| Text | Unicode normalization/case folding, code points versus bytes, encodings, invalid UTF-8 and regex semantics |
| Collections | Ordering where contractual, duplicates, empty values, mutability, hashing and stable serialization |
| Time | Timezone awareness, formats, units, DST, monotonic deadlines versus wall-clock time |
| Failures | Python exception types/messages when public, Rust error mapping, HTTP status/body/headers, CLI exit codes/stdout/stderr |
| Side effects | Transaction boundaries, retries, idempotency, cache invalidation, ordering and queue acknowledgment |
| Runtime | Cancellation, backpressure, concurrency limits, cleanup, permissions and shutdown |

Do not change arbitrary-precision behavior to i64/i128 silently. Choose a compatible representation/library or establish an intentional range contract with the actual decision owner. Full Unicode case folding is not equivalent to lowercasing. Do not replace precise decimal behavior with f64 merely for convenience.

Use differential fixtures for representative, edge and malformed inputs, plus invariants/property tests where valuable. Retain the Python implementation as a reference during staged adoption. Approximate computations need explicit tolerances and error criteria. When authoritative behavior and existing behavior disagree, document and resolve the intended change rather than hiding it inside optimization.

## Operational migration

Preserve protocols, database schemas and operational configuration unless a change is part of the task. Avoid a new RPC layer when an in-process boundary suffices. For a worker replacement, retain payload format, retry/ack rules, idempotency and failure visibility. For an API replacement, preserve authentication/authorization, validation and response contracts, not only happy-path JSON.

Plan dual/shadow operation only where side effects are controlled. Compare read-only results or isolated replay data; do not duplicate real writes/messages/payments. Keep data migration and code rollout reversible according to the actual system's capabilities. Feature flags or traffic switches must use the established deployment mechanism, not a hidden automatic fallback.

Do not mark migration complete while required Python/runtime dependencies, wheel/ABI support, packaging or target-platform checks remain unresolved. Keep the requested end state and the actual intermediate state distinct.
