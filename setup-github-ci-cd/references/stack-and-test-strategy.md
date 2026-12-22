# Stack-aware test selection

Use this reference after reading actual manifests, versions, lockfiles, scripts and CI. The examples below are candidates, not commands to run blindly. Use the repository's own verified package manager and toolchain. Pin supported setup-action versions by verified upstream commits.

| Stack / signals | Reproducible install / checks (adapt to actual config) |
| --- | --- |
| Node/TypeScript (package.json, manager lockfile) | Use the declared manager: npm ci for package-lock, pnpm frozen-lockfile, or the appropriate immutable/frozen Yarn/Bun command for its installed version. Run real non-watch test, lint, typecheck and build scripts as defined. Set up exact supported Node version, manager and relevant lockfile/cache paths. |
| Python (pyproject, requirements, uv/Poetry/other lock) | Use the actual environment and lock-aware dependency installation including test extras; run configured pytest or unittest discovery, lint/type checks and package/build commands when present. Ensure discovery collected tests. Do not silently substitute pip install for a project-specific locked resolver. |
| Rust (Cargo.toml, toolchain file, lockfile) | Install the project's toolchain, targets and components. Run cargo fmt --all -- --check, appropriate cargo clippy targets/features and cargo test workspace/target/features consistent with supported configuration. Use --locked where appropriate and lockfile exists. Check release/package build if delivered. Mutually exclusive features must not be blindly enabled together. |
| Go (go.mod/go.sum) | Setup declared compatible Go version, resolve modules reproducibly, go test ./... and appropriate vet/build/race checks; verify module changes and toolchain behavior. |
| JVM/.NET | Use repository Gradle/Maven wrappers, package locks and supported JDK, or actual dotnet SDK/version and declared restore/test/build configuration. Validate test reports and artifact outputs. |
| Mobile/desktop | Build/test the actual supported platform and architecture, using appropriate runners/emulators; separate unprivileged unsigned verification from signing/publishing. Preserve signing keys and distribution controls. |
| Static/website | Test generated HTML/routes/link contracts and actual responsive/interactive behavior; for frameworks, verify production build and serve it for relevant browser journeys. Avoid inventing npm commands for plain HTML. |
| Containers/services | Build the real images, use disposable databases/services and readiness health checks, test actual API/service contracts; clean up isolated resources. Never bind tests to production resources. |

Use monorepo workspace tooling where configured, respecting shared packages and dependency graph. Run from correct directory, retain affected cross-component integration checks; do not skip required jobs merely because a path filter says a package was untouched.

## Coverage by behavior

Identify concrete acceptance and highest failure cost before selecting tests. For example:
- Authentication and tenant boundaries: unauthenticated, authorized, unauthorized and cross-tenant access; session/revocation cases as applicable.
- API and data: successful inputs, invalid payloads, errors, retries/idempotency and concurrent invariants; integration tests against compatible disposable services.
- Payments and webhooks: signature verification, duplicates, failed/canceled flows and test-mode reconciliation; no real charge.
- UI: critical navigation, forms, validation, loading/error/empty states, accessibility and representative viewports. Run configured browser tests with deterministic test data and readiness polling, not fixed sleeps.
- Database: run migrations from clean and representative previous schema; preserve data contracts, forward compatibility and rollback/recovery strategy; no production writes.
- Release: build the actual artifact, inspect expected files, smoke-test installation/startup when applicable; test artifact integrity before promotion.

When tests are absent, implement real checks against existing or newly authorized behavior before declaring coverage. Do not replace missing tests with a dummy true assertion or use waived failures for required status. An explicit temporary baseline/gap record is acceptable but not a claim of full validation. Do not introduce a blanket arbitrary coverage number; measure baseline and add meaningful assertions for important paths. Use configured thresholds only when appropriate.

Choose fast stable mandatory tests for each push; add broader matrix/integration/end-to-end/security checks where risk demands. If additional expensive checks run separately, document which are required before merge/release and verify the release gate actually waits for them. Do not schedule extra recurring workflows without authorization. Local verification differs from runner verification; isolate flaky tests and fix causality, preserve failures and diagnostics rather than extending retries indefinitely.
