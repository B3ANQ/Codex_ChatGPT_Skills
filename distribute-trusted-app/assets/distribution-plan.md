# Desktop Distribution Plan and Release Evidence

> Working template. Replace bracketed fields with project-specific decisions and real evidence. Empty evidence is not a passed release check. Update an existing release document instead when appropriate.

## Product and scope

| Field | Verified information / decision |
| --- | --- |
| Product / publisher | [Actual intended identity] |
| Current architecture/framework | [Version and source references] |
| Source revision / local changes | [Commit/snapshot and working-tree state] |
| App IDs and release version | [Stable identities and chosen version] |
| Distribution channel | [Official website/direct download; any additional channel explicitly selected] |
| Backend and network dependencies | [What remains online; credentials stay server-side] |
| Update policy | [Existing/requested automatic updates or manual route] |
| Authorized delivery scope | [Prepare / build / sign / notarize / verify / publish] |

## Platform matrix

| Platform and minimum OS | Architecture | App and installer/container format | Build/test environment | Signing / notarization route | Current blockers |
| --- | --- | --- | --- | --- | --- |
| Windows [version] | [Targets] | [EXE/MSI/MSIX/etc.] | [Actual runner/device or unavailable] | [Production provider/identity reference, never secret values] | [Specific prerequisite] |
| macOS [version] | [Targets] | [.app plus DMG/ZIP/PKG] | [Actual runner/device or unavailable] | [Developer ID / notarization route] | [Specific prerequisite] |

## Packaging and runtime decisions

[Why the selected approach fits the current stack, how server/client code is separated, requested privileges, wrapper/IPC boundaries and data migration concerns. Do not assume offline capability.]

## Signing and release credential handling

[Protected storage/profile references, eligible authorized accounts, CI boundary and renewal/rotation considerations. No passwords, private keys or certificate blobs.]

## Verification ledger

| Target / check | Status | Tool/version and environment | Final artifact SHA-256 | Observed evidence | Next step |
| --- | --- | --- | --- | --- | --- |
| [Actual check] | [passed_in_scope/failed/blocked/not_tested/planned/not_applicable_with_reason] | [Actual method, not a planned claim] | [Digest or explicitly not built] | [Result/log/reference] | [Specific action] |

[Include packaging, appropriate signatures, macOS notarization/tickets, downloaded first launch, update route, uninstall, permissions and final download integrity.]

## Warnings and detections

[Exact warning/detection name, product/OS/version/date, affected digest, classification, investigation and any authorized vendor-review status. Distinguish reputation warnings from malicious-code detections. No claim of guaranteed antivirus clearance.]

## Public download artifacts

| Platform / architecture | Filename and release version | Size | Final SHA-256 | Authorized verified URL | Publication state |
| --- | --- | --- | --- | --- | --- |
| [Target] | [Actual artifact] | [Measured] | [Measured after finalization] | [Actual URL or not published] | [Prepared/published/etc.] |

## Installation and maintenance

[Normal user steps, supported OS versions, permissions, online requirements, update/uninstall behavior and support contact. Do not require disabling endpoint protections.]

## Delivery state and remaining actions

[Per-platform distinction between prepared, built, signed, notarized, verified, install-tested and published. List unresolved prerequisites and exact next steps.]
