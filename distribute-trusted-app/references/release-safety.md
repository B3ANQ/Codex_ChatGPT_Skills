# Application and release safety

## Choose a compatible package strategy

Inspect the current architecture and framework versions. Existing desktop apps generally need improved packaging/signing, not a second wrapper. For a web-to-desktop conversion, identify which code is client-deliverable and which requires an online backend or a deliberately designed local service.

Do not put a server-side database password, service-role key, private API secret, signing identity or updater private key in any shipped executable, resource file, source map or example config. A desktop bundle is inspectable client software. Publishable client keys remain distinct from secrets and still require server/database authorization.

Document remote dependencies, authentication redirects, custom URL/deep-link handlers, storage paths, data migrations and offline expectations. Public download access must not weaken authentication or customer/admin data isolation. An installation package does not make the entire product available offline.

For Electron, check current security guidance for isolated/sandboxed rendering, avoiding privileged Node access in untrusted content, controlled navigation and narrow validated IPC. For Tauri, inspect current capabilities, command scopes, origins and external resources. Avoid exposing a generic shell/filesystem bridge just to make a wrapper work. Inspect external links, deep links, downloaded resources and updater endpoints as input boundaries.

## Build and signing pipeline

Use a traceable source revision and existing lockfiles/tooling. Inspect build hooks and scripts before running them. Build in an appropriate workspace/runner with explicit architecture targets; do not make privileged production changes to prepare an installer.

Separate build, signing and publication permissions as far as the project permits. Signing credentials and release tokens must not be available to untrusted pull requests or arbitrary branch code. Prefer narrowly scoped, protected release workflows, protected environments and supported signing-key storage. Do not print certificate passwords or credential blobs in logs or command arguments.

Release identity must be intentional and stable. Keep signing keys private, expose only intended public verification material, and plan legitimate renewal/revocation. Do not copy someone else's identity or use a signature unrelated to the product publisher.

Check included dependencies, licenses, native modules, bundled helpers and runtime prerequisites. Record provenance and, when useful, an SBOM. A dependency inventory does not substitute for an assessment of actual vulnerabilities. Use an existing authorized security audit where available; do not launch a paid or unrelated scan merely because this skill is being created.

## Installer behavior

Use conventional, transparent install/uninstall behavior. Explain requested privileges and avoid unnecessary elevation, hidden persistent components, unexpected startup entries, bundled unrelated software and changes to browser/security settings. If a service, login item or background agent is actually required, declare its function and test consent/lifecycle.

Protect existing user data on upgrade. Make deletion of retained user data an intentional documented choice rather than a surprising side effect of uninstall. Validate paths and avoid creating exploitable writable locations for privileged components.

## Updates

Assess the current update mechanism before changing it. Keep manual updates when suitable; do not add an automatic updater by default. For automatic updates, use the framework's authenticated release mechanism and validate the expected signer/key, product, platform, architecture, version and channel before applying content.

HTTPS is necessary for the download origin but is not a substitute for authenticating update content. A hash file served from the same compromised origin does not independently authenticate its payload. Signing an initial installer alone does not establish trust in arbitrary later downloads.

Distinguish OS code-signing keys from updater-signing keys. Keep private update keys in protected release storage, include only public verification keys in clients, and plan supported rotation. Cover interrupted updates, incompatible versions, data migrations and recovery; prevent unintended downgrade to vulnerable versions where the chosen mechanism supports it. A recovery plan must not silently disable signature checks.

## Public download and evidence

Use an official HTTPS origin with clear product/publisher/version/platform information and support contact. Publish the exact finalized artifacts, checksums and suitable release notes. Do not replace bytes under an existing versioned URL without a deliberate new release identity and new verification.

Keep public release notes free of private credentials and sensitive audit details. Publish only what the task authorizes. Uploading to a store, notary, signing service or malware-submission service follows the authorized distribution workflow; unrelated public scanning uploads need their own disclosure decision. Never claim that a local check is a successful external submission.

## Primary framework references

- [Electron security](https://www.electronjs.org/docs/latest/tutorial/security)
- [Electron application distribution](https://www.electronjs.org/docs/latest/tutorial/application-distribution)
- [Tauri security](https://v2.tauri.app/security/)
- [Tauri distribution](https://v2.tauri.app/distribute/)
- [Tauri updater](https://v2.tauri.app/plugin/updater/)

Use the docs matching the actual framework/version. These links support routing; they are not a reason to migrate an existing project.
