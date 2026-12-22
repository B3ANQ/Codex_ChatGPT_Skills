---
name: design-professional-ui
description: Design, implement or improve professional websites and software interfaces with a distinctive creative direction, usable journeys, coherent components and evidence-based accessibility checks. Use for new projects, redesigns, existing interfaces, UX/UI reviews, design systems and implementation handoff. Apply scoped standards such as WCAG 2.2 AA and platform guidance while treating UX laws as contextual heuristics rather than rigid visual templates.
---

# Creative UX/UI Design

## Design contract

Create interfaces that express the product's identity and support real user tasks. Preserve creative freedom in composition, typography, color, imagery, interaction and motion while making the result understandable, operable and adaptable.

This skill works **at the start of a new project or at any stage of an existing project**. Respect existing architecture, routes, behavior, brand assets and user changes. Integrate progressively; do not require a project rebuild.

Distinguish four types of decisions:

- **Applicable standard:** a measurable criterion with a version, scope and evidence. Default web target: WCAG 2.2 Level AA, including applicable A requirements.
- **Platform convention:** guidance for the actual web/native platform, device and interaction model; verify its current version when relying on specific behavior or measurements.
- **UX heuristic:** a context-dependent aid to reasoning, not a law that fixes colors, page structure or the number of items on a screen.
- **Creative/project choice:** the identity, visual language and product constraints chosen for this project.

Do not promise that “all standards are respected” from a mockup, a screenshot or a clean automated scan. Define the applicable baseline, assess it, correct failures within scope, and identify unverified requirements. Aesthetic preference is not a conformance criterion. Read [standards-and-accessibility.md](references/standards-and-accessibility.md).

## 1. Understand the project and user task

Read applicable project instructions, existing UI/routes, components, tokens, styles, assets, dependencies, product content and design references before editing. Locate the existing design system and implementation constraints. Identify the target users, primary tasks, platforms, input methods, content language, data density and critical journeys.

Use available project context before asking questions. Ask only for a material missing business decision or constraint; continue independent discovery while waiting. If the brief is open, choose and state a coherent direction rather than blocking on a large questionnaire. Do not invent user research, personas presented as research, real customer quotes or validated conversion gains.

Keep product language appropriate to its audience; English documentation does not require English interface copy. Default retained design rationale/handoff to English, consistent with this workflow, unless the user requests otherwise.

## 2. Establish the creative direction

Read [ux-and-creative-direction.md](references/ux-and-creative-direction.md). Write a short design intent: audience/task, desired character, composition principle, type direction, palette/surfaces, imagery and motion role. Use [design-brief.md](assets/design-brief.md) when a retained brief is useful; update an existing design document instead of duplicating it.

Commit to a recognizable idea grounded in the brief, not an arbitrary template. Experimental layouts, expressive type, unconventional palettes, 3D, editorial compositions and animation are allowed. Keep conventional task cues or equivalent discoverable controls where people need them. Provide a usable semantic/linear route to essential content when spatial or immersive navigation is used.

For an existing product, distinguish a targeted improvement from a requested redesign. Preserve its identity while resolving the actual problem; do not replace its visual language merely to match personal taste. Do not require several alternative mockups or a new approval ceremony if the user already supplied a direction.

## 3. Design journeys before polishing screens

Map the primary end-to-end task and important branches, including navigation, entry, success, failure, return and recovery. Identify information hierarchy, meaningful labels, action priority, progress and feedback. Include empty, loading, error, success, disabled, permission-denied and interrupted states where relevant.

Check recognition, predictability, cognitive load, grouping, reachable targets, error prevention and user control using the heuristic reference. Justify choices with the task and audience. Do not enforce an absolute three-click rule, seven-item cap, one-CTA-per-page rule, mandatory symmetry or a universal spacing/type scale.

For complex software, preserve appropriate information density, filtering, comparison, keyboard shortcuts and expert efficiency. Do not remove necessary controls simply to make the screen look minimal. Avoid deceptive defaults, hidden costs, obstructed cancellation or consent choices with misleading visual hierarchy.

## 4. Define a coherent component system

Read [components-and-delivery.md](references/components-and-delivery.md). Reuse appropriate existing components and semantic tokens. Define missing typography, spacing, surfaces, borders, radii, elevation, focus, motion and responsive rules at a size proportionate to the project. Avoid introducing a second framework or duplicate design system without a real need.

Cover real component variants and interaction states. Specify responsive transformations, content overflow, long translations, validation and assistive-technology semantics. Let creative expression live in the token values, composition and assets rather than inconsistent behavior across screens.

## 5. Produce the requested artifact or implementation

Match the user's requested deliverable: design advice, design specification, editable mockup, implementation or review. A request to review does not itself authorize a redesign. For implementation, make concrete changes within the existing stack and preserve functionality.

Use Figma tools when a Figma artifact/reference is relevant, reading the appropriate current Figma workflow instructions first. Reuse its components/variables and verify writes. Figma is optional, not a prerequisite. Do not create external files, publish a site or start paid asset generation merely to install this skill.

Use image generation only for imagery the task actually needs; use exact tools for charts, diagrams, text and measurable layouts. Generated screenshots do not prove keyboard behavior or accessibility. Build useful designs without requiring a plugin connection when the code and project assets are sufficient.

## 6. Verify interaction, layout and accessibility

Read [validation-and-handoff.md](references/validation-and-handoff.md). Assess all applicable criteria in the selected standard, not only the highlights bundled here. Record evidence by screen/flow, version and method. Correct known failures within the authorized scope before claiming completion; if blocked, state the remaining issue.

Check actual rendered small/large layouts, pointer/touch and keyboard operation, focus, zoom/reflow, text expansion, motion preferences, contrast, status/error feedback and representative assistive-technology behavior where tooling permits. Include essential flows and non-happy states. Use automated tools as supporting evidence, not as the whole assessment.

For opaque solid sRGB pairs, use `python3 <skill>/scripts/contrast.py '#24212f' '#f7f5fb' --kind text --json`, substituting the actual colors. The helper checks a color pair only; it does not inspect a page, determine font size or prove full accessibility. For gradients, image overlays, transparency and changing surfaces, measure the actual composited backgrounds and worst relevant regions.

If only a specification/mockup is available, mark behavioral checks planned/not tested. Do not claim testing on a device, browser, screen reader or real users that was not performed. When using computer/browser tools, follow that tool's activity and completion requirements.

## New project integration

Start with the product task and a creative intent, establish the applicable standards/platform baseline, then define only the tokens/components needed for the initial journeys. Build a coherent vertical slice with representative states before extending it. Identify planned controls explicitly; a specification does not equal a verified implementation.

## Existing project integration

Inventory current components and journey problems, establish a visual/behavioral baseline, and make the smallest cohesive set of changes that meets the task. Fix blockers before optional polish. Reuse current tokens when suitable and migrate deliberately when they are not. Preserve routes, data semantics and keyboard behavior. Do not replace all pages or dependencies to introduce this skill.

## Reruns, scope and completion

On rerun, inspect current work and previous decisions/evidence. Reuse valid tokens/components and update an existing brief/handoff where appropriate. Do not duplicate CSS variables, component variants, document sections or design files. Preserve prior evidence and mark it stale when changes affect it. Do not call an exception compliant merely because it was accepted by a stakeholder.

Finish with the design intent, concrete deliverables/changes, reasons for important choices, validation actually performed and unresolved limitations. A full conformance claim requires full assessment of the named version/level and complete scope; otherwise describe the result as a scoped implementation or review. User studies, legal certification and universal conformance must not be invented.
