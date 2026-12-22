# Project Security Audit

> Template only. Replace bracketed fields with verified evidence and remove instructions before delivery. An empty findings section is not a clean-audit result.

## Scope and identity

| Field | Verified value |
| --- | --- |
| Audit / canonical scan reference | [Reference, or manual audit identity] |
| Project and authorized paths | [Target and scope] |
| Source revision and local changes | [Commit/snapshot and working-tree state] |
| Environment assessed | [Source only / local / staging / authorized deployment] |
| Assessment dates | [UTC timestamps] |
| Tools actually used | [Tools, modes and results] |
| Missing capabilities | [Unavailable tools/configuration/accounts] |

## Executive assessment

[Confirmed risks, affected users and data. Separate static conclusions, executed checks and unresolved exposure. Never assert complete protection.]

## Architecture and access boundaries

[Identity provider, frontend/backend, database, storage, integrations and trust boundaries. Distinguish application admins from DB operators and backend services.]

## Resource and action matrix

| Resource/action | Anonymous | Customer A | Customer B | Authorized admin | Wrong-scope admin | Revoked identity | Policy evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [Actual sensitive operation] | [Decision] | [Decision] | [Decision] | [Decision] | [Decision] | [Decision] | [Reference] |

## Coverage ledger

[Complete all applicable controls in ADMIN, SECRET, DB, ACCOUNT, APP and DELIVERY. Expand rows; do not infer success from absent findings.]

| Control ID | Resource/action | Expected boundary | Disposition | Method | Evidence | Gaps / next step |
| --- | --- | --- | --- | --- | --- | --- |
| [Catalog surface and control] | [Operation] | [Policy] | [Allowed disposition] | [Actual method] | [Reference] | [Gap/check] |

## Confirmed findings

### [Finding ID and title]

- **Severity / confidence:** [Grade, confidence and justification]
- **Location:** [Verified path and lines or configuration reference]
- **Attacker / preconditions:** [Required access and conditions]
- **Failed boundary and impact:** [Input, control, sensitive operation, affected data/users]
- **Evidence / counterevidence:** [Redacted proof and strongest controls considered]
- **Validation:** [Method, checks actually executed, observed result and uncertainty]
- **Recommended remediation:** [Concrete change and why it closes the path]
- **Regression acceptance:** [Abuse denied AND legitimate behavior preserved]

[If no confirmed findings exist, state that explicitly within the reviewed scope and retain all limitations. Remove this sample finding.]

## Deferred candidates and missing controls

[Candidate, evidence gap, exposure uncertainty, next validation step. For new projects, list unimplemented controls and acceptance criteria.]

## Remediation priorities

| Priority | Finding/control | Proposed change and mechanism | Acceptance criterion | State / owner |
| --- | --- | --- | --- | --- |
| [Order] | [Reference] | [Action and why] | [Denied and allowed behavior] | [Proposed/applied/verified; owner if known] |

## Executed verification and remaining checks

[List actual checks and redacted results separately from recommended checks not executed. Include unavailable customer/admin identities and provider/deployment access.]

## Limits and next assessment

[Coverage boundaries, stale/missing evidence, unfinished tool runs and a concrete next step. A missing deployment or DB check is not a successful check.]
