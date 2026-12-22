# Components and implementation

## Tokens and foundations

Inspect the existing system before adding tokens. Keep semantic meanings clear: text/surface, primary/secondary action, success/warning/error, border, selection and focus. A brand color is not automatically suitable as small text or a control outline. Check actual pairs and states before reuse.

Choose typography for language, hierarchy, reading distance and content density. Define readable body text, headings, labels, numeric data and long-form content when relevant. Let text grow; do not rely on fixed-height containers or image-based text. Numeric tables may benefit from tabular numerals and stable alignment.

Use a deliberate spacing rhythm and consistent alignment, with optical adjustments where warranted. Define radii, elevation, borders and motion appropriate to the concept; an 8 px grid, single font family, rounded cards or drop shadows are choices, not standards. Do not scatter nearly equivalent hardcoded values across the interface.

Only design additional themes or modes when requested or already part of the product. If multiple themes exist, evaluate their token pairs, state semantics and user preference behavior independently.

## Component behavior and states

| Component | Specify and verify |
| --- | --- |
| Button/link | Correct action/navigation semantics; understandable name; priority; focus/hover/pressed/disabled/loading; pending/duplicate-submit behavior |
| Field/form | Visible label, help, required information, format, validation timing, error association, preserved data and submission/recovery state |
| Navigation | Current location, predictable order, keyboard path, responsive behavior and accessible disclosure of subnavigation |
| Dialog/popover/menu | Appropriate interaction pattern; accessible name; opening/closing and focus management; no accidental keyboard trap |
| Table/list/dashboard | Units, headings, sorting/filter feedback, useful density, overflow, empty/error/loading and accessible comparison of data |
| Tabs/accordion | State, relationship, keyboard behavior and discoverable content; distinguish tab widgets from ordinary navigation |
| Toast/notification | Priority, accessible announcement where appropriate, persistence and recovery; essential instructions must remain available |
| File/media/chart | Meaningful alternatives, loading/failure, labels/units and equivalent access to important information |

Use native HTML elements or native platform controls where they fit. Add custom interaction only with a reason and the required semantics/keyboard behavior. ARIA labels do not implement behavior. Do not use disabled appearance to communicate a business restriction without understandable explanation.

## Responsive content

Choose layout changes at content-driven breakpoints. Adapt navigation, multi-column sections, side panels, dialogs, tables and action placement rather than shrinking the same fixed desktop canvas. Check long labels, internationalized text, large numbers, missing images, many/few records and validation messages.

Avoid removing essential data or actions just to fit a narrow screenshot. If a visualization/table needs two-dimensional navigation, provide a discoverable bounded region and meaningful alternatives where needed. Keep primary task controls reachable and clear without obscuring focus or content with sticky elements.

Support touch, pointer and keyboard interactions as applicable. Hover must not be the only way to discover essential actions; small icon artwork can have a larger interactive hit region. Use proper semantics for clickable areas rather than invisible overlapping targets.

## Motion and performance

Give motion a job: orient transitions, explain relationships, signal status or support the concept. Define interrupted/repeated behavior and reduced-motion alternatives. Avoid scroll hijacking, unskippable intros and excessive effects that delay access to essential tasks.

Evaluate loading behavior and layout stability when adding fonts, images, video, 3D or animation. Use proportionate asset sizes and reserve space for asynchronous content. A fast static mockup is not a measured performance result; report actual runtime evidence separately.

## Optional tools

When a Figma reference is supplied, use the relevant current Figma skills/tools for context, variables, components and screenshots. Preserve shared content and inspect the actual design before implementing. Do not infer measured values or runtime behavior from an image alone.

When implementing, use existing project tooling and meaningful checks. If browser/computer tools are used, follow their required workflow. If a live preview, assistive-technology inspector or device is unavailable, state what remains unverified and provide concrete next checks.
