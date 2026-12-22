---
name: distribute-trusted-app
description: Prepare legitimate Windows and macOS desktop applications for public download from a website. Select suitable installers, configure publisher identity and release builds, sign Windows artifacts, sign and notarize macOS distributions, verify downloaded packages and secure updates, and investigate genuine false-positive detections through official channels. Use at project creation or any later stage. Do not equate packaging or signing with guaranteed antivirus clearance.
---

# Trusted Desktop App Distribution

## Objective and scope

Prepare a legitimate application that people can download from the project's website and install on **Windows and macOS**. Use official packaging, signing and platform verification. Preserve functionality, secure implementation and a clear installation/uninstallation experience.

This skill applies **from the beginning of a new project or at any later stage of an existing project**. Inspect and adapt to the current stack, build pipeline and release identities. Never require rebuilding the entire project merely to add distribution support.

The requested deliverable is a desktop application download, not only a browser's “install website as app” feature. A PWA is an alternative only if the user later chooses it. Do not silently substitute a browser shortcut for a Windows/macOS installer.

Packaging does not make unsafe code safe. Signing proves publisher/integrity under the relevant trust model; notarization and malware checks are separate signals. SmartScreen/reputation, Gatekeeper, antivirus verdicts and enterprise policies are distinct. Never promise zero warnings or guaranteed antivirus clearance.

## 1. Inventory and select the distribution approach

Before edits, read applicable instructions, source/build config, dependency locks, current release workflows, versioning, app identifiers, entitlements, updater and existing signing config. Preserve working-tree changes and production identities. Determine whether the project is already native, Electron, Tauri, another desktop framework, a CLI or a web application.

Bind target OS versions, CPU architectures, artifact formats, publisher identity, official download origin and update policy. Use project evidence first. Ask only for a material missing choice that cannot safely be inferred; continue local preparation while credentials or an OS runner are unavailable.

For an existing web project, assess desktop feasibility before wrapping it. Identify server-only routes, remote backend requirements, secrets, authentication redirects, filesystem/device needs and licensing. A desktop bundle is client software and must not contain database admin credentials, signing keys or private backend secrets. Do not pretend that static packaging makes server code work locally or that packaging grants offline operation.

Reuse an existing framework where suitable. If a wrapper is needed, compare a proportionate option such as Tauri/Electron against the required APIs, team stack, size and security maintenance; do not install both by default. Check current official framework instructions before changing build/signing config. Read [release-safety.md](references/release-safety.md).

## 2. Establish release identity and prerequisites

Keep stable app IDs, publisher/company display names, icons, versions and update channels. For an existing product, preserve identity continuity and upgrade compatibility rather than generating replacement identities on each run.

Identify existing developer accounts, signing provider/certificate access, notarization credentials and OS build/test runners without exposing secret values. Never ask the user to paste private keys or certificate passwords into chat or put them in committed config. Use the OS keychain, trusted signing service or protected CI secret store.

Create the concrete local configuration, unsigned development builds or release plan the authorized task permits before requesting a missing external prerequisite. Use existing authorized credentials when the task covers signing. Do not purchase certificates, enroll accounts, change billing, accept contracts, publish releases or upload binaries to third-party services without corresponding authorization. Do not ask again for actions the user already authorized.

Unsigned/self-signed development artifacts may be useful for testing but are not a completed trusted public release. Name blockers precisely, without inventing account access or successful signatures.

## 3. Implement Windows distribution

Read [windows.md](references/windows.md). Select the framework-appropriate `.exe`, `.msi`, `.msix` or bundle route for the installation scope. Keep publisher metadata consistent and minimize privileges. Use a valid production signing route accepted for the target policy; a self-signed test certificate is not public publisher trust.

Sign the appropriate executable/package artifacts using current provider/SDK instructions and secure timestamping where applicable. Validate signatures and publisher identity on the actual deliverables, not just an intermediate executable. Do not modify executable contents after signing. Distinguish successful signature verification from a reputation warning and from a malware detection.

## 4. Implement macOS distribution

Read [macos.md](references/macos.md). Produce an appropriate `.app` with a `.dmg`, `.zip` or `.pkg` distribution as the framework/product needs. A DMG or renamed application alone does not establish trust.

For direct web distribution, use appropriate Developer ID signing, required runtime protections/entitlements and Apple's notarization workflow. Review notarization results, perform supported ticket stapling on applicable deliverables, and validate the final distribution using current Apple tooling and clean-machine tests. Do not substitute ad hoc/local development signing for public distribution.

Preserve identity and data compatibility across architectures and upgrades. A build on one platform is not evidence that the other platform installs or passes trust checks.

## 5. Secure the application, installer and updates

Review runtime behavior, dependency provenance, permissions, embedded resources and installer actions. Apply least privilege, clear user consent, no unnecessary system changes and clean uninstallation. Use relevant security-audit capabilities when an audit is requested or already authorized; creating this skill does not start a scan.

For wrappers, review privileged IPC/bridges, navigation/origin restrictions, isolated rendering and narrowly scoped capabilities using the actual framework/version. A trusted signature cannot compensate for remote content reaching unrestricted native APIs.

For existing or requested automatic updates, treat the updater as a separate trust boundary. Authenticate metadata/payloads using the framework's supported signature/trust mechanism; keep private updater keys separate from client-delivered verification keys. Scope channels and compatibility, prevent unauthorized payload substitution and handle failure/recovery. Do not mistake a checksum downloaded beside an artifact for authenticated update security. If updates are manual, document and test that route rather than adding an automatic updater by default.

## 6. Verify and prepare the download

Read [release-verification.md](references/release-verification.md). Build from a traceable source revision with appropriate locked dependencies and platform tooling. Verify the app, installer/container, signing identity, notarization state and update path as separate checks. Inspect real outputs; do not manufacture build, malware-scan or notarization success.

Run actual install/first launch/update/uninstall checks on supported clean Windows and macOS environments where available. Include ordinary-user permissions, relevant architectures, app data preservation, online/backend dependencies and first-download behavior with default OS protections enabled. Missing machines, credentials or provider access leave checks blocked/not tested.

Prepare HTTPS download links with correct version, platform/architecture, publisher, file size and SHA-256 of the final downloadable bytes. Keep final artifacts immutable. Compute release hashes only after supported signing, packaging and notarization/stapling steps finish. A checksum supports integrity comparison but does not independently prove a trustworthy publisher or clean code.

Use [distribution-plan.md](assets/distribution-plan.md) only when a retained plan/handoff is useful; update existing release docs instead of duplicating them. Default technical release documentation to English while keeping installation UI/copy appropriate for the product's audience.

## Detection or warning handling

Identify the exact product, warning/detection name, artifact hash, OS/tool version, timestamp and reproduction conditions. Investigate the actual artifact and dependencies before calling a result a false positive. Repair unsafe behavior or genuine compromise; for a substantiated false positive, use the affected vendor's official review/submission channel with the required authorization.

Do not change code, packaging or signatures for the purpose of concealing malicious behavior or avoiding detection. Do not recommend disabling protection, removing quarantine/trust markings, antivirus exclusions, impersonated certificates, opaque downloaders or repeated obfuscation/packing as a distribution solution. Never upload proprietary binaries to public multi-scanner services without considering disclosure and obtaining the appropriate authorization.

## New project integration

Select targets and packaging strategy early, establish stable identities and a minimal release configuration, then add platform build/signing/verification stages as artifacts exist. Record absent accounts/certificates/runners as prerequisites. Do not provision paid infrastructure or claim production trust from scaffolding.

## Existing project integration

Inspect current packaging, releases, installed version identifiers, update channels and certificate continuity. Add missing steps incrementally. Preserve current install paths, data directories, app IDs and working update routes unless a deliberate migration is part of the task. Avoid duplicate updaters, manifests, installers or CI jobs.

## Reruns and completion

Reuse valid configuration/identities and retain evidence tied to the exact artifact hash. A new build requires fresh artifact verification; previous release results are not automatically transferable. Resume the same notarization submission where supported rather than repeatedly uploading after a transient polling failure.

Distinguish prepared, built, signed, notarized, verified, published and user-install-tested states per platform. The task is complete only to the authorized scope: report actual files/links, checked evidence, warnings and blockers. A release must not be described as ready for trusted public distribution while required signing/notarization or platform installation checks remain unresolved. Never infer universal availability from success on a single OS/browser/architecture.
