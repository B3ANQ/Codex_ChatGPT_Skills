# macOS web-download distribution

## Format and identity

Produce a real application bundle with stable bundle identifier, version, publisher metadata, icons and supported architecture declarations. Use `.dmg`, `.zip` or `.pkg` as appropriate to the product/framework and installation behavior. A ZIP containing a normal app is a valid distribution choice; a DMG alone is not a trust mechanism.

Preserve bundle ID, signing team/identity continuity, data locations and update expectations for an existing app. Validate arm64/x86_64 or universal-build support according to the actual product; do not imply cross-architecture support from a renamed artifact.

## Signing and notarization

For direct distribution outside the Mac App Store, use the appropriate Developer ID identity under the authorized developer account. Application signing and installer-package signing use their respective certificate types; do not interchange them or use ad hoc/local development signatures as production publisher trust.

Apply the framework's current nested-code signing order, required Hardened Runtime and narrowly justified entitlements. Avoid debug-only entitlements in production. Do not use blanket re-signing or broad entitlement relaxation to silence errors. Investigate which nested binary, plugin or entitlement fails and repair the actual configuration.

Use Apple's supported notarization workflow through the current Xcode tooling or `notarytool`. Deprecated `altool` notarization is not a valid new integration. Keep Apple credentials/API keys in the supported protected credential store and avoid command-line secret exposure.

Bind the submission ID to the source version and submitted artifact. Review the actual status and log; “uploaded” or “in progress” is not “accepted.” A rejection remains a release blocker until resolved. Notarization is an automated check, not App Review and not proof of no vulnerabilities.

Use supported ticket stapling/validation for the applicable deliverable. A ZIP itself is not a staple target; follow Apple's appropriate app/container workflow before producing the final download archive. Perform only documented packaging/notarization/stapling steps after signing; do not modify signed executable resources. Re-verify and compute the final download hash after the distribution is complete.

## Verification

Use the available official tools and current command help for separate checks:

- Code-signature validity, signing identity and expected entitlements.
- Installer/disk-image/container trust as applicable to the selected format.
- Notarization acceptance and supported ticket validation.
- Gatekeeper assessment and actual first launch of the downloaded app with normal protections.

`codesign`, `spctl`, `stapler` and package-signature tools may be relevant depending on the artifact. A single `codesign` success is not a Gatekeeper/notarization verdict. Do not claim tests were performed on macOS just because a CI package job produced a file.

Test the actual download/first-run path on a clean supported Mac, including target architecture, permissions, backend connectivity, updates and uninstallation. Distinguish a normal first-launch confirmation from a malware block. If offline first-launch support is intended, test it explicitly with the supported notarization/stapling workflow; do not infer it from an online success.

Do not remove quarantine attributes, disable Gatekeeper or instruct users to bypass security controls as the normal installation path. If the app is rejected, diagnose the official logs/assessment and release a corrected artifact.

## Primary references

- [Developer ID distribution](https://developer.apple.com/developer-id/)
- [Notarizing macOS software before distribution](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution)
- [Hardened Runtime](https://developer.apple.com/documentation/security/hardened-runtime)

Use the current documentation for the target OS, Xcode and framework. A prepared plan without credentials or a Mac runner is not a signed/notarized/tested release.
