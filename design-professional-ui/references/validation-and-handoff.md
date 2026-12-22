# Validation and handoff

## Evidence scope

Identify the artifact/revision, screens, complete journeys, platform/browser and viewport/input conditions actually assessed. Record the chosen standard/version/level and product-specific requirements. Aesthetic polish, an automated score or a Figma component name is not evidence of full conformance.

The baseline reference is a starting point, not the entire WCAG checklist. For a full web assessment, enumerate every criterion at the selected level and all lower levels, using current official guidance and the defined complete scope. Do not mark missing criteria as implicitly passed.

Use an evidence ledger with these columns:

`Screen/flow | Requirement and type | Status | Method and conditions | Evidence | Issue / next step`

Statuses are `verified_in_scope`, `fails`, `planned`, `not_tested`, or `not_applicable_with_reason`. A static design can establish specified token values but cannot establish runtime focus, semantics or screen-reader behavior. Record planned and implemented separately. For any exceptions, cite the actual criterion and evidence supporting the exception; a stakeholder preference is not an accessibility exception.

## Proportionate verification

1. Walk the primary task end to end using representative realistic content. Check orientation, action priority, progress, success, failure and recovery. Confirm meaningful operation is possible without interpreting the designer's intent.
2. Inspect relevant small/large layouts, content expansion, zoom/reflow, keyboard/pointer/touch behavior and enabled themes. Exercise empty/loading/error/permission-denied states when applicable. Do not claim device testing from viewport emulation alone.
3. Check keyboard navigation, visible focus, focus movement/return and modal behavior. Inspect actual accessible names, roles, states, headings, field relationships and status announcements. Perform representative screen-reader checks when available; mark unavailable tests honestly.
4. Measure rendered text/control contrast, not only isolated brand swatches. For image/gradient/transparent surfaces, inspect relevant composited regions/states. Verify size/spacing exceptions rather than accepting a generic target-size score.
5. Check motion preferences, user text spacing/scaling, form error recovery, authentication entry support and interactions requiring dragging or timed actions. Inspect actual framework/component behavior; using a popular library does not automatically pass these checks.
6. Run appropriate existing project checks when implementation changes warrant them. Use automated accessibility tools where available and supplement their actual findings with manual interaction/content assessment. Do not install/run untrusted project scripts without inspecting the project workflow.

Use legitimate test accounts/fixtures for stateful workflows. Do not submit real payments, delete customer data, send notifications or publish an implementation as part of a routine design review without corresponding authorization. This does not block already authorized safe previews or edits.

## Issue priority

- **Blocker:** prevents an essential task, excludes an input/access mode, loses data or creates a dangerous misunderstanding.
- **Major:** materially impairs completion, clarity, readability or an applicable accessibility requirement.
- **Minor:** localized inconsistency/friction with a usable path remaining.
- **Polish:** optional visual refinement with no established defect.

Include the affected component/flow, evidence, user impact, requirement or heuristic, and concrete improvement. Keep objective failures distinct from subjective alternatives. Applicable conformance failures remain failures regardless of how their practical priority is ranked; small severity is not a pass.

## Handoff

Scale the documentation to the work. For a small fix, a concise rationale and validation note may suffice. For a new flow/system, retain a usable brief with:

- User/task, creative intent and meaningful project constraints.
- Screen/flow inventory, action hierarchy and key branches.
- Tokens/components, states, responsive transformations and implementation semantics.
- Important decisions classified as standard, platform convention, heuristic or creative choice.
- Actual validation evidence, unresolved failures, untested requirements and next checks.

Reuse/update the project's existing design documentation. Do not create a new report or duplicate design file on every invocation. Use the brief asset only when it adds practical value. Link the actual files/design nodes/screens produced and verify that links exist before delivery.

## Completion and claims

Correct known in-scope blockers and required failures before calling the implementation finished, or explicitly report the blocking constraint. Describe the actual delivered scope and tested behaviors. Only make a conformance claim when all required criteria and conformance conditions are supported by sufficient evidence for that scope; otherwise report a scoped review, planned accessibility or partially verified implementation.

An automated scan, attractive mockup, prototype, helper-script pass or stakeholder approval is not full accessibility certification, legal assurance or a user study. Do not invent test sessions, conversion rates, performance gains or universal compliance.
