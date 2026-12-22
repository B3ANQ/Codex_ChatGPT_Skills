---
name: design-blender-web
description: "Design and implement premium websites with Blender-created 3D renders, product scenes, interactive GLB assets and immersive web experiences through a real Blender MCP connection. Use for 3D hero sections, cinematic landing pages, product showcases, spatial portfolios, scroll-driven scenes or upgrading an existing website with purposeful 3D. Activate for relevant design requests without requiring an explicit skill mention. Preserve the existing stack, content and user work; support new and existing projects, responsive layouts, accessibility, performance and static fallbacks."
---

# Premium Web Design with Blender MCP

Create a distinctive web experience whose composition, materials, lighting and motion serve the site's message and user journey. Use **the actual Blender MCP** to create, inspect and export Blender scenes; then integrate the resulting media or models into the website. A design plan, CSS imitation, generated image or viewport screenshot is not evidence that a production Blender asset was delivered.

Apply this skill **at the start of a new project or at any stage of an existing project**. Preserve the current stack, design system, routes, content, business behavior, working assets and user edits. Integrate one coherent section first; do not rebuild a site merely to add 3D.

## Activation and boundaries

Use this workflow automatically when the requested website work calls for Blender-powered 3D or immersive visual design. Combine it with available general UI/branding skills where relevant; do not require a separate manual launch of each workflow. A routine form correction or ordinary UI task does not require Blender. Let project-management instructions coordinate scope and tracking when present.

When adopting this workflow for automatic use in a project, integrate [the scoped instruction section](assets/project-instructions.template.md) into the effective project instructions, substituting the actual accessible skill path. Inspect existing instructions first and preserve their precedence and text; reuse an equivalent existing rule instead of duplicating it. This scopes automatic routing to relevant web-design tasks in that project, not to all websites or unrelated tasks. Metadata alone does not prove installation or runtime discovery.

Respect the requested deliverable: design-only work can end at an explicitly labeled specification; an implementation request includes producing real assets and integrating/verifying them where prerequisites permit. Do not stop at a moodboard when execution is possible. Do not publish, deploy, purchase assets or use paid/cloud generators merely because the user requested a premium look. Reuse authorization already given for the actual task.

Read [Blender MCP workflow](references/blender-mcp-workflow.md) before calling Blender tools. Read [web integration](references/web-integration.md) before choosing exports or implementing a renderer. Read [art direction and validation](references/art-direction-and-validation.md) when composing scenes and assessing the result.

## 1. Inspect the project and the real tool connection

Inspect applicable instructions, current edits, routes, components, CSS/tokens, package versions, renderer dependencies, asset locations, build commands, deployment paths and relevant design references. Identify the audience, primary message/action, brand, intended page sections, target devices and existing performance/accessibility constraints. Use available context first; ask only for a material missing choice that changes the work.

Discover the actual Blender-related MCP tools and inspect their descriptions/schemas. The implementation may differ from the community provider linked in the reference. Never invent tool calls, transport URLs, provider IDs or capabilities. Probe with a read-only scene/status query and, when supported, inspect the viewport. Record actual Blender/addon/server versions and the current file/scene before writes. An enabled configuration entry alone does not prove a working connection.

If Blender MCP is unavailable, disconnected or lacks required capabilities:

- State the exact missing prerequisite and which deliverables depend on it. Do not claim a scene, render, export or live test succeeded.
- Continue independent work: inspect the site, establish the direction and asset contract, or implement an explicitly labeled integration shell/fallback when useful and authorized.
- Keep Blender-dependent work pending. Do not silently substitute hosted image generation, a procedural browser object or a fake model as the requested Blender output.
- Provide the verified setup path from the reference, adapted to the user's host. A skill does not install Blender, an addon or an MCP server by itself. Change host-level configuration only within actual authorization and filesystem permissions.

## 2. Establish a coherent visual direction and delivery mode

Use [the brief template](assets/web-3d-brief.template.md) only if a persistent brief helps; update an existing design record instead of duplicating it. State the visual thesis in a few lines: what the scene communicates, focal subject, composition, material palette, lighting, camera, typography relationship and interaction purpose. Choose and explain a direction when the brief is open; do not impose a new approval ceremony for routine iterations.

Build premium character through a considered silhouette, material response, controlled reflections, depth, typography, spacing and restrained motion. Do not equate quality with maximum effects, a generic glowing orb or a large model count. Match the user's actual style, including expressive or playful work where appropriate.

| Required experience | Suitable Blender-to-web route |
| --- | --- |
| Art-directed hero or editorial visual | Blender render exported as responsive stills; optional alpha when needed |
| Cinematic camera/material animation without user-controlled viewpoint | Rendered animation, web-encoded video and a matching poster |
| Inspectable product, live viewpoint or reactive scene | Optimized glTF/GLB with supported materials/animation, rendered by the site's compatible runtime |
| Immersive narrative or spatial navigation | A restrained real-time scene or mixed-media sequence with semantic HTML navigation and a usable linear route |

Select the least costly route that satisfies the requested interaction and fidelity. When live 3D is explicitly required, a static fallback is resilience, not completion of that requirement. Do not add a real-time engine to display a still. Do not assume full Blender shading, simulation or lighting will survive a GLB export.

Before asset production, define desktop/mobile framing, safe space for HTML copy, expected interaction, fallback behavior, asset names/locations and a provisional performance budget. Keep budgets as project choices supported by measurements, not universal standards.

## 3. Build and iterate inside Blender through MCP

1. Inspect the current scene and save a recoverable checkpoint/copy before modifying valuable work. Use a project-owned scene/collection and stable names. Preserve unrelated objects, materials, cameras and source files.
2. Block out the subject, camera and composition at low cost. Establish desktop and narrow-screen framing before detailed geometry.
3. Refine the geometry, material palette, light hierarchy, environment and contact shadows. Use licensed existing assets where suitable; record provenance. Treat optional cloud generators and asset services as separate capabilities with their own cost/data implications, not as the default Blender render path.
4. Capture a real viewport or low-resolution render through available MCP capabilities. Inspect the returned image; do not iterate blindly from a success message. Check the scene against the intended page crop and text region.
5. Improve silhouette, reflections, hierarchy, depth and motion in bounded steps. Use preview quality until composition works; avoid long, uncontrolled render calls.
6. Produce the final still, animation or export from the validated scene. Save the editable `.blend` and relevant settings. Verify the resulting files and make them accessible to the web project's filesystem.

Use supported Blender operations through the tool actually exposed. Do not clear the whole scene, reset factory settings, run arbitrary downloads or overwrite unrelated output to obtain a clean start. Reuse project-owned objects on rerun rather than creating duplicate lights, cameras and collections. Detect user changes and preserve them when a scene has evolved.

## 4. Prepare production web assets

For stills, export clean renders at the required aspect ratios with correct alpha/color treatment where relevant, then encode responsive web variants using available image tooling. Keep source renders separate from optimized delivery assets. Preserve appropriate alt text or mark purely decorative media accordingly.

For video, retain the source animation, encode browser-supported delivery formats with a poster, and handle autoplay refusal. Decorative autoplay must be muted and nonessential. Provide a motion-reduced/static alternative and pause nonessential playback when hidden/offscreen. Do not ship a giant frame sequence without measuring its bandwidth/memory cost.

For real-time 3D, export the intended collection/objects with a verified glTF/GLB exporter compatible with the installed Blender version. Inspect mesh counts, textures, materials, pivots, transforms, bounds, animation clips and required extensions. Bake/convert unsupported procedural features as needed; retain the editable source. Reopen or load the actual export in a compatible viewer/runtime before claiming parity. Validate lighting/material appearance there, not only in Blender.

Use geometry/texture compression only when the project's runtime has compatible decoders/transcoders and their deployed paths are verified. Match asset complexity, texture dimensions, lighting and shader cost to target devices. Verify asset bytes and measured runtime behavior; a small compressed download can still expand into costly GPU resources.

## 5. Integrate into the actual website

Reuse the current component system and renderer. For a new renderer, choose a compatible, proportionate approach after inspecting the stack; Three.js, React Three Fiber or a simpler model viewer are options, not mandatory dependencies. Do not convert a working static site to React or replace the project's build system to apply this skill.

Keep essential headings, body copy, navigation, links, forms and CTAs in semantic HTML. The 3D layer supports the message and must not obstruct reading, focus, clicks, touch scrolling or conversion. Provide keyboard/touch equivalents for essential interactions; do not require hover, dragging or spatial exploration to reach required content.

Handle client-only rendering where the framework requires it. Reserve layout space, show a useful poster/fallback immediately, and load noncritical scene code/assets progressively. Cover loading, load failure, no graphics capability, context loss, navigation/unmount and reduced-motion states. Record pending Blender assets explicitly in the development/handoff record; do not ship a development placeholder as the completed visual. Keep Blender/MCP setup details out of visitor-facing copy and make the useful fallback feel intentional.

Limit device pixel ratio and expensive effects based on observed performance. Stop unnecessary rendering when offscreen/hidden, avoid scroll hijacking, and release owned GPU/event resources without destroying shared caches. Keep decoder, texture and model URLs compatible with the actual base path and deployment. Do not expose a Blender MCP endpoint to website visitors; the browser consumes exported assets, not the authoring bridge.

## 6. Verify and deliver

Use [the delivery checklist](assets/delivery-checklist.template.md) proportionately. Verify:

- Real Blender connection/scene work and actual source/export files, when those deliverables are claimed.
- Visual hierarchy, crop, materials, contrast and HTML copy on desktop and a narrow/mobile layout.
- The actual exported model/video/still in the page, including lighting, animation, decoder paths and asset failures.
- Keyboard, touch, scroll, reduced motion, fallback/no-graphics behavior and the primary user journey.
- Representative load/runtime performance, asset transfer size, layout stability and cleanup on navigation, with the tested device/environment stated.
- Existing routes, business behavior and required project checks after integration.

A viewport screenshot proves only the observed view; a build proves only its checked scope. Do not claim mobile-device testing, browser parity, accessibility conformance, frame rate or conversion gains without evidence. If access prevents a check, mark it untested and give the next action.

Deliver the changed page/components, actual optimized assets, editable `.blend` when created, a concise account of the visual direction and verification, and any remaining blockers. Follow the host's artifact-saving rules; reuse the project's established asset location and records.

## Integration, reruns and completion

**New project:** establish the message and style, choose the rendering route, verify MCP, build one usable section with semantic content and fallback, then extend the experience. Use the user's stack/hosting choices where given; do not invent brand assets, testimonials or production-ready models.

**Existing project:** record the current page/journey baseline, identify the requested insertion or improvement, reuse components/tokens and renderer infrastructure, then add or replace only the required assets/sections. Preserve identity, contracts, routing and user edits. Do not require a restart.

**Rerun:** inspect the latest site, scene, asset provenance and previous checks. Reuse valid assets, stable scene/object names and existing components; update only what changed. Keep recoverable source revisions before material edits and revalidate the affected exports/runtime. Do not enable duplicate animation loops, canvases, loaders or instructions.

**Prerequisites/limits:** accessible website/project or a design brief; Blender and a working MCP provider/addon connection for real scene work; the appropriate export/render capabilities and accessible output paths; web build/preview tools for integration checks. An authoring host may differ from the web workspace. No paid generator, asset marketplace or specific JavaScript framework is required. A missing MCP connection blocks genuine Blender production, not independent planning or clearly scoped frontend preparation.

**Completion:** distinguish specification prepared, MCP connection observed, Blender source created, exports verified, website integrated and browser/device checks performed. Mark partial completion explicitly. An image/video render alone is not interactive 3D, and an integration shell alone is not a finished Blender-powered page.
