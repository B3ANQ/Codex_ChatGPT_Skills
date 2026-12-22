# Standards and accessibility baseline

## Scope and evidence

For websites/web apps, default to WCAG 2.2 Level AA and all applicable Level A criteria. The checklist below highlights recurring design issues; it is **not the full standard**. Assess every applicable success criterion for the stated pages and complete processes before a conformance claim. Use the normative criteria for decisions; W3C Understanding/APG documents explain implementation but are not substitutes for the requirements.

For native desktop/mobile software, use the actual platform accessibility APIs, semantics, keyboard conventions and current platform design guidance, with WCAG2ICT as supporting non-web guidance. WCAG2ICT is an informative note, not an independent certification. Do not label every native application “WCAG compliant” by copying CSS measurements.

If the project names a legal/regulatory target or procurement standard, bind the product, jurisdiction, scope and current official version before mapping requirements. Do not treat a general UX review as a legal accessibility certification or add unsupported regulatory claims. Record conflicts and the actual requirement rather than claiming every worldwide standard applies.

## Common criteria to verify

| Area | Practical check | Requirement/reference |
| --- | --- | --- |
| Text contrast | Normally at least 4.5:1; large-scale text at least 3:1. Assess actual foreground/background in relevant states. Exceptions must meet the criterion, not stylistic preference. | WCAG 1.4.3 AA |
| Non-text contrast | Meaningful visual information needed to identify controls/states and graphical objects meets 3:1 against adjacent colors where required; assess exceptions. | 1.4.11 AA |
| Color meaning | Do not communicate an error, series or selection through color alone. | 1.4.1 A |
| Text alternatives | Meaningful non-text content has an equivalent; decorative images are treated as decorative. | 1.1.1 A |
| Structure | Heading/label/relationship semantics reflect the content hierarchy. | 1.3.1 A |
| Keyboard | All applicable functionality is keyboard-operable; users can leave components. | 2.1.1, 2.1.2 A |
| Focus | Visible, meaningful focus order; author content does not entirely hide the focused component. Prefer fully visible focus as a quality goal. | 2.4.3 A, 2.4.7 AA, 2.4.11 AA |
| Names and roles | Interactive controls expose name/role/state/value correctly; use native semantics where suitable. | 4.1.2 A |
| Status updates | Expose relevant status messages to assistive technology without unnecessary focus moves. | 4.1.3 AA |
| Input alternatives | Provide alternatives for dragging interactions where required; do not make gestures the sole path to a core task. | 2.5.7 AA and applicable input criteria |
| Consistency | Recurring navigation and equivalent controls remain identifiable and predictable. | 3.2.3, 3.2.4 AA |

Large-scale text is at least 18 pt regular or 14 pt bold, roughly 24 or 18.67 CSS px at the usual CSS conversion. Use actual rendered size/weight and language/font context. Do not round a 4.499:1 result into a passing 4.5:1 ratio. Placeholder text is not automatically exempt; logo, incidental or inactive-content exceptions need the actual criterion to apply. A token pair passing does not prove its use on a photographic/transparent background passes.

A universal 2 px focus-outline specification is not WCAG AA: WCAG 2.4.13 Focus Appearance is AAA. A project may voluntarily use a stronger focus treatment; identify it as an additional design requirement rather than inventing the AA rule.

## Targets and responsive adaptation

WCAG 2.5.8 AA uses a 24 by 24 CSS-pixel minimum target with defined spacing, equivalent-target, inline, user-agent and essential exceptions. Evaluate the actual target geometry and neighboring targets; a fixed gap or visual icon size alone is not proof. Larger comfortable targets are a useful design choice, particularly on touch devices. The 44 by 44 CSS-pixel target criterion is 2.5.5 AAA, not a universal AA minimum.

For native platforms, verify current platform-specific hit-target guidance and units. Do not equate points, dp, CSS pixels and physical device pixels.

Check reflow at the equivalent of 320 CSS px width for horizontally written content, subject to the criterion's essential two-dimensional-content exceptions. A wide data table may need its own scrolling region while surrounding controls still reflow. Do not apply a blanket “all horizontal scroll forbidden” rule. Check text resizing to 200% without loss where required; browser zoom and native text scaling require appropriate platform checks.

Support user text-spacing overrides without clipping/loss: WCAG 1.4.12 evaluates line height 1.5 times font size, paragraph spacing 2 times font size, letter spacing .12 times font size and word spacing .16 times font size, for applicable content. These are resilience test settings, not mandated default typography values.

## Forms, identity and recovery

Use visible meaningful labels, actionable inline error descriptions, preserved input and understandable recovery. Associate error/help text with fields. Allow review/correction for consequential submissions as required by the relevant criteria.

Check accessible authentication under 3.3.8 AA: support mechanisms such as password managers and paste rather than forcing unaided memorization/transcription. Inspect the complete flow, including verification and recovery; evaluate the criterion's alternatives and exceptions. Reuse information already supplied in the same process under 3.3.7 A unless its exceptions apply. Do not weaken security to make authentication convenient; coordinate the intended flow with the security requirements.

## Motion, media and unusual interfaces

Design restrained or reduced-motion alternatives and respect applicable system preferences. Evaluate flashing, autoplay, moving content, timing, audio/video alternatives and user controls against the applicable criteria, not a generic “animation forbidden” policy. A motion preference check alone is not a complete WCAG assessment.

For canvas, 3D, spatial navigation or custom widgets, preserve meaningful content structure and operable task alternatives. Provide a conventional navigation route when necessary to reach the same essential information/actions. A button labeled “accessible version” does not establish equivalence: check content, tasks, freshness and actual operability. Follow APG interaction patterns for relevant custom web widgets and test their implementation.

## Primary sources

- [WCAG 2.2 normative standard](https://www.w3.org/TR/WCAG22/)
- [WCAG quick reference](https://www.w3.org/WAI/WCAG22/quickref/)
- [Contrast minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
- [Non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)
- [Target size minimum](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- [Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)
- [Text spacing](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html)
- [Accessible authentication](https://www.w3.org/WAI/WCAG22/Understanding/accessible-authentication-minimum.html)
- [ARIA Authoring Practices Guide](https://www.w3.org/WAI/ARIA/apg/)
- [WCAG2ICT guidance](https://www.w3.org/TR/wcag2ict-22/)
- [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/)
- [Material Design](https://m3.material.io/)
