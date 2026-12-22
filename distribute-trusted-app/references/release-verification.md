# Release verification and evidence

## Distinguish the stages

| Stage | Required evidence |
| --- | --- |
| Prepared | Reviewed project-specific configuration, chosen targets and known prerequisites |
| Built | Actual artifact paths, source revision, build tool versions, build result and intended architecture |
| Signed | Verified signature, expected publisher, applicable certificate chain/timestamp and exact signed artifact |
| Notarized (macOS) | Accepted Apple submission and matching artifact, log review and applicable ticket validation |
| Verified | Appropriate platform/package checks on final deliverables and recorded results |
| Install-tested | Clean supported environment, actual download/first launch and install/update/uninstall outcomes |
| Published | Authorized public URL exists and serves the expected final bytes/version |

Do not collapse these into one “ready” checkbox. A signed executable is not necessarily a signed installer; a successful upload is not accepted notarization; a notarized app is not necessarily install-tested; and a published file is not necessarily safe.

## Evidence ledger

For each target/architecture/artifact, record:

`Check | Status | Method/tool version | Artifact SHA-256 | Environment | Observed result/reference | Next step`

Statuses are `passed_in_scope`, `failed`, `blocked`, `not_tested`, `planned`, and `not_applicable_with_reason`. Mandatory signing/notarization cannot be marked not applicable merely because the account is missing. A planned CI workflow is not an executed build.

Keep prerequisites and observed outcomes separate. Record the final artifact hash after signing and supported packaging/stapling steps. If an earlier verification used different bytes, identify it as intermediate and perform the relevant final check. Never fill observed fields with expectations.

## Target checks

### Windows

- Artifact format, actual architecture, version, publisher metadata and OS compatibility match the plan.
- The relevant binaries and deliverables have valid production signatures/timestamps under the target trust policy.
- The downloaded installer runs with ordinary/default protections; record SmartScreen/Smart App Control observations separately from malware detections.
- Fresh installation, first launch, authentication/backend connectivity and manual/automatic update route work for the intended user scope.
- Uninstall behavior and data retention match the documented policy; no unexplained services/startup changes remain.

### macOS

- Bundle identity/version, nested binaries, entitlements, architecture and runtime settings match the plan.
- Appropriate Developer ID signatures verify; notarization is actually accepted and any applicable stapling/ticket verification is completed.
- The actual download/container and first-launch path are assessed on a clean supported Mac with normal Gatekeeper behavior.
- Backend/authentication, update compatibility, installation permissions and uninstall/data behavior work as documented.
- Offline first launch is tested if promised; an online-only backend remains clearly documented.

### Download and update channel

- Official HTTPS URL serves the final intended filename, content type, size/version and matching hash.
- The release offers clear Windows/macOS/architecture choices and avoids pretending unsupported systems can install it.
- Automatic updates, if present, authenticate the intended release and handle invalid/tampered metadata/payloads appropriately in a safe test environment.
- Private release credentials and application backend secrets are absent from shipped artifacts and logs to the assessed extent; document coverage limitations.

Tests may use clean VMs or suitable CI/device environments where licensing/access permits. Do not provision paid runners or change endpoint security policies without authorization. Building on macOS is not Windows install verification, and cross-compilation is not runtime compatibility evidence.

## Detection classification

Record the exact protection product and detection/warning text, app hash, OS/engine/signature-database version, timestamp and reproduction. A publisher/reputation prompt, invalid signature, notarization rejection, policy block and antivirus detection require different diagnoses.

Investigate before calling an alert a false positive. Preserve the affected artifact/evidence safely, check provenance/dependencies and compare against expected behavior. Genuine problems require remediation and a new verified release. Substantiated false positives use the vendor's official review route with authorized disclosure; never mutate samples repeatedly to seek an undetected variant.

A clean scan only describes that artifact under that engine at that time. A vendor accepting a submission does not prove a false-positive ruling, and a ruling by one engine does not guarantee every protection system will agree. Keep the final report limited to actual observed results.

## Handoff and completion

Return concrete files/configuration changes, supported target matrix, build/install instructions, actual evidence, warning classifications and remaining prerequisites. Reuse an existing release document when possible. Use the template only when it adds practical value.

When credentials/runners are unavailable, finish the local configuration/plan and identify the specific remaining action. Do not claim the installer is signed/notarized or ready for public trust. A request to prepare a release does not automatically authorize public publication; present the concrete prepared result before seeking any final missing authorization.
