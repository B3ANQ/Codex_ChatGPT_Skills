# Figma layout and photo area

Use the required [Figma plugin](plugin://figma@openai-curated-remote) directly, following its current instructions. Discover creation/edit/export capabilities before promising a native file. For existing files, inspect pages, styles, fonts and approved frames. Reuse compatible components and preserve unrelated nodes/pages.

## Direct plugin workflow

1. Reuse a supplied Figma Design URL/file key when available. For a new file, load the available new-file guidance, use `whoami` to resolve the account/plan when needed, then call `create_new_file` with `editorType: "design"`. Follow any required plan-selection step; never guess an organization.
2. Once the file key is known, call `create_session` before reading/editing and retain its exact session ID for eligible calls. Reuse the session for follow-up revisions of the same requested CV.
3. Before editing, load the plugin's `figma-use` guidance as required by `use_figma`. Create or update both CV variants with `use_figma`, using native editable text, layouts and components. Inspect existing nodes before retries so that a partial failure does not create duplicates.
4. Read back the actual frame IDs, text content, fonts and bounds; use `get_screenshot` for visual checks. Use current available export tools/capabilities for the final PDF and check its real text extraction separately.
5. Deliver the actual Figma file/frame URLs and record the file key/node IDs for later revisions. Do not claim that a prompt, an unimported local template or a screenshot is the requested editable Figma CV.

These are official Figma plugin tool names; discover their current exposed names/arguments in the runtime instead of inventing an API. A dependency declaration does not prove account connection or file permissions. If access is blocked, retain prepared content and ask for the missing connection/access. Do not replace the required plugin with browser automation or another design service by default.

## Composition

Suggested organization: Content and notes, CV - Design, CV - Application, Components. Adapt to existing conventions. Name page frames by candidate/role/language/revision/page and record actual file/node IDs for updates. Native editable text, Auto Layout and reusable entry/heading components are the deliverable. A screenshot cannot prove editability. Follow the tool's current construction API instead of relying on stale plugin examples.

Use the A4 print preset. Confirm the final PDF is approximately 595.28 by 841.89 points (210 by 297 mm); do not infer physical size just from a canvas label. Use US Letter when requested/appropriate. Recommended print starting points, not ATS standards:

| Element | Starting point |
| --- | --- |
| Margins | 12–18 mm |
| Name | 24–30 pt |
| Target title | 12–15 pt |
| Section heading | 11–13 pt |
| Body | 10.5–11.5 pt with comfortable line spacing |
| Photo area | About 30 by 40 mm; adapt to portrait/composition |

Use a legible font family with an available regular/bold pair, a restrained accent, strong contrast on white and consistent spacing. Build personality through hierarchy, proportion, alignment and whitespace. Avoid giant mastheads, ink-heavy decoration, skill graphs and letter spacing inside words.

Keep the photo in a named replaceable image frame near the identity block, with respectful crop. No career/contact text belongs in that image. With no photo, keep the source slot editable but hide instruction labels and placeholder artwork in exports. Do not insert stock/generated faces as if they were the applicant.

The application variant uses a single vertical text flow without photo by default; facts remain unchanged. Keep roles, organizations and dates adjacent to their entry. Do not interleave unrelated sidebar text.

For long CVs, shorten repetition and adjust spacing sensibly before reducing type. Add pages when needed. Keep headings with useful following text and avoid split contact blocks/orphaned headings. Auto Layout does not provide automatic print pagination: arrange actual page frames and check overflow. For an existing design, patch actual nodes and preserve approved aesthetics when compatible; do not rebuild the whole document for a paragraph change.

Validate actual fonts, text layers and bounds, then inspect full-page screenshots. Check the exported PDF visually as well; the Figma canvas is not final export evidence.
