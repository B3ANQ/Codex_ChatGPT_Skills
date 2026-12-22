# Audit report contract

## Identity and storage

Report in English. Record the canonical scan/audit identity, project, source revision, uncommitted changes or snapshot identity, scope, environment, review dates and assessment methods. Keep deployment evidence separate from repository intent. List the actual tools used, unavailable capabilities and failed/incomplete runs without inventing timestamps, usage or metrics.

For managed scans, use their canonical findings, threat model, report and receipts. Keep host severity and identity fields intact. Supplemental matrices/coverage may be stored through the plugin's artifact APIs under its current storage policy; never overwrite sealed findings or the generated canonical report to fit this template.

For a manual fallback, identify it explicitly as a manual audit and retain the same evidence distinctions. Do not pretend to have a managed scan ID. Default to the host's appropriate private artifact storage. A user-requested in-project export goes into a separate unique audit directory, not into application source or the public code-review workflow. Verify privacy before publishing anywhere.

## Coverage ledger

Track all six catalog surfaces: `ADMIN`, `SECRET`, `DB`, `ACCOUNT`, `APP`, `DELIVERY`. Split a surface into enough controls to make important gaps visible. One surface summary must not hide an untested critical control. Use columns:

`Control ID | Resource/action | Expected boundary | Disposition | Method | Evidence | Gaps/next step`

Allowed dispositions:

| Disposition | Meaning |
| --- | --- |
| `evidence_supports_control` | Evidence supports the stated control within this exact scope; not a universal safety claim |
| `confirmed_weakness` | Evidence demonstrates a violated security boundary; link a validated finding |
| `needs_validation` | A question/candidate lacks enough evidence for a conclusion |
| `not_implemented` | A required/intended control does not yet exist; document acceptance criteria and current exposure |
| `not_applicable` | A reasoned architecture/scope justification makes the control irrelevant |
| `blocked` | The necessary source/configuration/access/tool is unavailable |

A required component excluded from scope is a reported gap, not `not_applicable`. A planned control with no implementation is not protected. Do not use blanket successful rows for source, provider configuration and live behavior together.

Methods may include `source_trace`, `configuration_inspection`, `local_execution`, `staging_execution`, or `not_executed`. Multiple methods are allowed with individual evidence. Only executed checks may have observed runtime outcomes.

## Findings and uncertainty

For each confirmed finding include:

- Canonical or local identifier and concise title.
- Severity under the active rubric, confidence and reasoning; do not fabricate CVSS scores.
- File/function and verified line references, or precise provider configuration reference.
- Attacker capabilities, preconditions, trust boundary, input-to-operation path and actual impact.
- Evidence and the strongest relevant counterevidence considered; redact secrets and personal data.
- Static or executed validation method, observed result and remaining uncertainty.
- Concrete remediation with explanation of how it closes the boundary.
- Regression acceptance criteria covering both denied abuse and legitimate allowed behavior.

Keep deferred candidates and architectural hardening proposals separate from confirmed findings. Missing MFA, permissive-looking SQL, a public API key or a dependency name alone does not prove an exploitable vulnerability. Do not reclassify uncertainty as confirmed merely to populate a report.

Use the installed plugin's severity rubric for managed scans. For a manual audit, grade concrete impact and prerequisites; explain why the issue is Critical/High/Medium/Low. A static trace can validate an issue when evidence is conclusive, but must never be described as a successful runtime exploit.

## Summary and remediation

Lead with confirmed high-impact issues and explain affected customer/admin data boundaries. Include the role/resource matrix, coverage limitations, and prioritized remediation. Explain the mechanism behind each recommendation and preserve legitimate customer access in the acceptance criteria.

Track proposed, applied and verified separately. Applying a patch, closing a ticket or seeing no new scanner result does not prove remediation. Verify the original boundary only through a separately requested verification workflow where required.

Conclude with completed work, explicit unknowns and next useful checks. Do not state “no vulnerabilities,” “fully secure,” “100% protected” or ASVS compliance from an ordinary source audit. A zero-finding completed scan means no confirmed findings in that scan's reviewed scope; a failed/empty scan means no such conclusion is available.
