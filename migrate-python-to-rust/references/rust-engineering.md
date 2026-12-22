# Professional Rust implementation and delivery

## Fit the existing toolchain

Inspect Cargo workspaces, rust-toolchain configuration, MSRV, edition, lockfile policy, target triples and native libraries before adding a crate. Reuse existing dependency versions/features when appropriate. Consult primary Rust/crate documentation for the selected versions; do not assume a latest API fits the deployed toolchain.

Check `rustc --version` and `cargo --version`, including an existing project-selected toolchain when it is not on PATH. If tools are genuinely absent, use the [official rustup installation guidance](https://rust-lang.github.io/rustup/installation/index.html) for the actual host when setup is authorized. Identify required linker/native-library prerequisites and compatible Python/build tooling separately. Do not silently install a global toolchain or overwrite an existing version choice merely to run the inventory.

Prefer stable Rust and safe, readable code. Use a small core library separated from bindings, networking and storage adapters. Represent domain invariants in types, keep conversions explicit and avoid needless cloning/boxing/Arc/Mutex layers. Prefer a simple measured design to speculative low-level optimization. Use unsafe only for a justified boundary with documented invariants and focused review/tests.

Return structured errors for normal invalid input and preserve the public mapping. Keep panic/unwrap out of expected external-input failures. Do not change panic strategy simply to reduce binary size when that changes failure, unwinding or FFI behavior. Check [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html) before release settings, particularly optimization, debug information and overflow handling. Test overflow behavior under the actual production build, not only debug tests.

## Bound work and concurrency

Use synchronous code when it fits. Add asynchronous I/O or a CPU executor when the actual workload warrants it. Bound queues, spawned tasks, retries, connection pools and memory growth. Avoid nested runtimes or blocking an async executor with expensive synchronous work.

[Tokio's spawn_blocking documentation](https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html) explains that a started blocking task cannot be aborted like an async future, and that CPU-heavy uses need appropriate concurrency limits. A timeout that stops waiting is not proof that computation or side effects stopped. Implement cooperative cancellation or appropriate process containment when required; do not invent cancellation guarantees.

Apply the same discipline to Python/Rust bindings: interpreter attachment rules, ownership, thread safety and callback lifetimes must match the installed API. Do not assume a thread-safe Rust core makes every Python interaction safe.

## Validate the actual build

Use the project's applicable commands. Typical starting checks include:

```sh
cargo fmt --check
cargo clippy --all-targets -- -D warnings
cargo test
cargo test --release
cargo build --release
```

Adapt package/feature/target flags to the existing workspace. Do not blindly use all features when combinations are incompatible. Use locked/offline builds when the project's lockfiles/cache and policy support them; do not treat a missing cache as successful validation. Review new dependencies and feature footprint and run the project's applicable security/license checks. Missing optional tools do not turn an audit into a failure, but their unperformed checks remain explicit.

Exercise the Python-facing package or service protocol as delivered, including failure paths. A Rust unit test alone does not prove a wheel imports on the supported Python build, native libraries exist in a container, or a CLI preserves shell/encoding behavior. Test representative target packaging and the installed artifact, not just the build directory.

## Deliver usable operations

Retain configuration names/defaults, logging/metrics, health/readiness behavior, signal handling and shutdown semantics. Keep secrets in the established configuration mechanism and avoid payloads/credentials in diagnostics. Confirm the final artifact's native dependencies, TLS/certificates, database access and target architecture where relevant; a small binary can still require runtime libraries/resources.

Record exact parity/benchmark evidence, source/build versions, rollout/rollback procedure and remaining Python/native dependencies. Do not publish wheels, deploy services, delete Python or change production traffic without the actual authorization for those steps. Make the final report clear about source written, checks passed, performance measured and rollout actually observed.
