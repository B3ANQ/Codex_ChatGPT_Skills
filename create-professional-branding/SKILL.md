---
name: create-professional-branding
description: Create or refine professional brand identities for businesses, products and software, from positioning and naming when needed to original logos, typography, color systems, voice, guidelines and practical applications. Use for branding, rebranding, visual identity, brand kits, app identities and logo-led systems; use Figma for editable design when useful or requested. Preserve existing brand equity and deliver actual checked assets, not only prompts.
---

# Professional branding

Build a coherent, distinctive identity grounded in the brand's actual offer and audience. Connect positioning, language and visual choices; a palette and a logo alone are not a complete brand. Deliver real visual assets and usable guidelines, proportionate to the request. Respond in the user's language; use French by default here.

Use **at the beginning of a new project or at any stage of an existing project**. Support a business, service, physical brand, product, website or software application. Creating this reusable skill is not a request to invent a brand or create a live Figma file immediately.

## Inspect, scope and establish the brief

Read project instructions, existing identity/assets, product/screens, audience, name, competitors, market, desired positioning, references and constraints. Determine whether this is a new brand, a refresh, a full rebrand, a logo task or a specific application. Preserve approved names, recognizable assets and user edits. Do not silently rename a product, redesign an entire application or expand a logo request into a marketing campaign.

Use [brand-brief.template.md](assets/brand-brief.template.md) as a working brief, not mandatory homework for the user. Reuse supplied context and ask only for consequential missing information, such as exact brand spelling or a blocked audience/offer decision. Label assumptions. Read [strategy-and-content.md](references/strategy-and-content.md) for positioning, naming and verbal identity. Do not invent market research, testimonials, product features or legal clearance.

Choose a design route supported by available tools and deliverables. [Figma](plugin://figma@openai-curated-remote) is optional for general branding and required when the user explicitly requests a Figma source. Its dependency is declared in `agents/openai.yaml`; this does not authenticate an account. Without Figma, real local vector/design files and rendered previews can fulfill a general identity request. If Figma was requested but is unavailable, state that specific blocker rather than claiming a local file is a Figma deliverable.

## Positioning and visual directions

Summarize audience/problem, offer, differentiation, promise, supporting evidence and personality. Use these to guide design decisions. For naming work, explore pronounceability, memorability, intended languages and product/parent-brand relationships; distinguish creative candidates from verified availability. An available domain or a quick search is not trademark clearance. Do not purchase domains, file marks or change live names without a request.

Develop a small set of genuinely different directions when the direction is open, typically three. Vary the underlying idea, not only colors on one symbol. Explain concept, relevant mark type, typography, palette mood and why it fits the audience. Show actual comparable visuals, including the logo in one color and a relevant use, before claiming the direction is resolved. Recommend one with a concise rationale and material tradeoffs. Respect an existing selection; obtain a needed creative choice before elaborating a different full kit. If the user delegates selection/autonomous delivery, use that authorization and continue without repeated confirmation.

## Craft the logo and identity

Read [visual-identity-and-figma.md](references/visual-identity-and-figma.md). Choose wordmark, monogram, abstract/pictorial mark, emblem, mascot or a combination according to the brand, not a universal geometric-tech aesthetic. Avoid unmodified stock icons, generic initials and copying references/competitors. Check exact spelling, readable letterforms, spacing, optical balance, construction and unintended shapes.

Test the idea as a one-color silhouette before relying on gradients, lighting or a mockup. Gradients or expressive illustrations can be intentional brand devices; they cannot rescue an unreadable core mark. Preserve editable text/geometry in the working source; produce portable vector exports with letterforms outlined when appropriate and retain the editable master. A raster image wrapped in SVG is not a vector logo. Generated concepts need real refinement and testing; do not claim a generative tool guarantees originality or final quality.

Use actual image-generation capabilities for requested generated imagery where available, and inspect outputs. For editable Figma work, follow current plugin guidance and use native vector/text/components. Suitable Figma vector generation can help exploration, but inspect/refine the resulting shapes. Do not call an exported screenshot an editable design. Use approved references to learn visual conventions, never trace an existing protected mark.

Build a purposeful visual system: primary and secondary color roles, usable foreground/background pairs, typography with licenses and fallbacks, spacing/layout rhythm, illustration/photography/icon direction and relevant graphic devices. Add light/dark adaptations when the product needs them. Preserve flexibility and creative expression; a fixed aesthetic, color count or type choice is not a quality standard.

## Apply the brand in its actual context

Read [applications-and-delivery.md](references/applications-and-delivery.md). Select relevant touchpoints instead of filling the presentation with unrelated mockups. A software brand needs the identity in a real navigation/title context, application icon/favicon and an actual product/landing use. A physical brand may need packaging, signage or print stationery. Label fictional mockups as illustrations, not existing installations or customer proof.

For software, map brand choices to the existing stack's semantic color/type/spacing tokens and reusable components. Show important UI states and avoid using color alone for meaning. Do not overwrite semantic success/error colors, existing dark mode or approved components without inspecting their use. Prepare compatible assets/tokens without changing deployment, package IDs, accounts or live product names unless requested. Branding an interface does not authorize replacing its UX or business behavior.

## Check quality and package the handoff

Render and actually inspect logo assets at large and small sizes, on intended light/dark backgrounds, one-color and reversed. Test the symbol or simplified small-size cut at favicon scale (16/32 px) and relevant larger applications. Do not require a long wordmark to remain readable at 16 px. Check crops, optical spacing, transparent edges and tiny gaps. Verify screenshots of Figma work and exported files separately. Record unresolved defects rather than calling every export professional automatically.

Read [quality-checks.md](references/quality-checks.md). Use the bundled manifest and local helper for declared solid-color pairs and vector-file integrity:

```sh
python3 <skill>/scripts/check_brand.py brand-system.json
python3 <skill>/scripts/check_brand.py brand-system.json --release
```

[brand-system.template.json](assets/brand-system.template.json) is a draft structure, not an approved identity. Add the actual tokens, licensed font references, asset paths and pending decisions. The checker uses Python 3.9+ only; its JSON output is a technical report, not a visual, legal or accessibility certification. It does not render files, verify licenses, prove uniqueness or validate an entire UI. Keep source manifests and generated reports truthful.

Deliver actual primary logo, useful lockups/symbol, one-color and reversed variants, transparent PNGs at intended sizes, vector masters, the palette/type system, usage guidelines and representative applications according to scope. Include a small-size cut/favicon/app icon when relevant. Only promise PDF/EPS/AI/native files when actually produced with compatible tools; renaming an SVG is invalid. Explain actual clear space, measured minimum sizes, approved backgrounds, misuse and example applications. Record licenses/sources and open decisions. Present a full editable Figma link when used, plus actual export links; a screenshot alone is insufficient.

## Integration, reruns and limits

**New project:** establish the brief and positioning, select an authorized direction, build/refine the core assets, apply them to relevant contexts and package checked deliverables. Use existing conventions, otherwise `Branding/<brand>/v001/` with working source, exports, guidelines and check records.

**Existing project:** audit recognizable equity, exact names, source files, Figma styles/components, existing tokens and applications. Distinguish refresh from replacement; preserve approved work and make targeted additions. Provide a migration mapping for renamed assets/tokens and retain previous masters. Do not force a restart or automatically deploy/rebrand every screen.

**Rerun:** inspect the saved brief, direction, asset/node IDs and prior outputs. Reuse approved concepts/styles; revise only affected material. Preserve user edits and approved exports, using a new revision for substantive identity changes. Reuse the Figma file rather than creating duplicate files each time.

**Prerequisites/limits:** enough brand/product context, available editing/rendering tools, usable fonts/assets and their licenses; connected Figma/edit permission if using it; Python 3.9+ for the checker. A request to use Figma permits that design route, not a new account/subscription or unrequested credit spend. Respect current tool/credit rules. Check actual print profiles, color conversion and platform icon requirements when they are part of delivery. Do not invent Pantone/CMYK equivalences or promise print/device fidelity from a screen preview. Creative work and preliminary searches do not establish trademark clearance.

**Completion:** actual editable sources and usable exports exist, the visual applications match the chosen positioning, technical and visual checks have real evidence, and limitations are stated. Distinguish draft concepts, a working direction and final handoff. Do not publish, replace live assets, register a name or send deliverables to third parties without the corresponding request.
