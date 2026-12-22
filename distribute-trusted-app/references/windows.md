# Windows web-download distribution

## Format and target

Inspect the framework and deployment requirements before choosing `.exe`, `.msi`, `.msix` or a bundle. Define supported Windows versions, architectures, per-user/per-machine scope and required privileges. Prefer ordinary-user installation when it meets the product's needs; machine-wide changes need a real reason and clear consent.

An EXE may be an app or an installer; an archive may be portable software. State what the user actually downloads and how it installs/uninstalls. Do not rename a ZIP as an EXE or claim that a particular extension suppresses warnings.

For MSIX, align the manifest publisher with the signing identity and follow current package/bundle signing rules. Respect the format's capabilities and installation policies rather than assuming it supports every desktop behavior. Keep identity/version continuity for upgrades.

## Signing

Use the framework's supported signing integration and current Microsoft/CA/provider instructions. Discover installed SDK/tool versions instead of guessing CLI flags. Suitable public-distribution options may include a recognized CA-issued signing certificate or Microsoft's signing service where eligible. Verify current service name, supported platforms, identity validation and account eligibility before recommending it. Do not quote prices from memory or buy access automatically.

Self-signed certificates are for appropriately configured testing/internal trust, not general public publisher recognition. Installing a private test root on every customer's machine is not a consumer distribution solution. Protect private keys using the provider's recommended hardware/cloud/OS facilities; keep signing access away from untrusted contributions and logs.

Use supported digest/timestamp settings and validate the delivered file's chain, timestamp, publisher and expected hash. For packaged installers, verify the relevant embedded binaries and the outer package/container according to the framework and package rules. Do not assume signing one intermediate file signs every deliverable.

Useful verification tools, when available on an authorized Windows environment, include SignTool verification and PowerShell `Get-AuthenticodeSignature`. Check command help and the relevant format before running them. A report that a signature is valid is not a malware-scan result.

## Reputation versus detection

SmartScreen evaluates downloaded-file/publisher reputation, which is not identical to Authenticode validation or Defender malware detection. A correctly signed new release can still show an unknown-reputation warning. EV signing does not guarantee immediate positive SmartScreen reputation. Do not manufacture downloads or recommend premium certificates solely as a promised warning bypass.

Windows policies, including managed enterprise restrictions and Smart App Control where applicable, can change behavior. Verify the real supported environment with protections enabled rather than promising every machine will accept the app.

The Microsoft Store can be discussed as an alternative channel if useful, but the user's requested route is direct download from the web. Store distribution is not an implicit authorization to register, accept agreements or publish there, and does not mean all antivirus engines certify the app.

## When flagged

Capture the exact downloaded artifact, SHA-256, signer, warning/detection name, affected product/version and reproduction. Inspect build provenance, dependencies and installer behavior. If the file is genuinely unsafe, repair it and issue a clean release under the incident process. If evidence supports a false positive, use the appropriate Microsoft/vendor submission path; confirm the relevant binary disclosure is authorized.

Do not classify every SmartScreen warning as a false malware detection or promise a consumer reputation-review shortcut. Keep uncertainty explicit and test the resulting vendor verdict against the exact artifact.

## Primary references

- [SmartScreen reputation for app developers](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation)
- [Sign an MSIX package with SignTool](https://learn.microsoft.com/en-us/windows/msix/package/sign-app-package-using-signtool)
- [SignTool documentation](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool)
- [Microsoft software developer submission portal](https://www.microsoft.com/en-us/wdsi/filesubmission)

Consult current official framework and signing-provider documentation for the chosen implementation. General advice does not establish that the user's account or target meets those requirements.
