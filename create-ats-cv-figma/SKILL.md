---
name: create-ats-cv-figma
description: Create, redesign or tailor professional CVs directly through the connected Figma plugin, with native editable layouts, a photo area and an ATS-oriented application export. Use for a new CV, an existing PDF/DOCX/Figma CV, role-specific content, visual polish and PDF text/reading-order checks. Require an actual Figma Design source, preserve truthful experience and distinguish technical checks from actual ATS results.
---

# Professional CVs in Figma

Create an editable Figma CV, professionally written and composed, with a reserved photo area. Supply a sober application variant with the same approved facts and a checked text-based PDF. Match the requested language and target market; use French when unspecified. Do not promise universal ATS compatibility, a made-up compatibility score, recruitment success or formal accessibility certification.

The [Figma plugin](plugin://figma@openai-curated-remote) is a **required dependency**, declared in `agents/openai.yaml`. Perform design creation, layout and revisions directly through its connected tools. Do not stop at a prompt/instructions for the user to paste into Figma. Local content preparation, PDF extraction checks and the explicit application-export fallback remain supporting operations; they never replace the native Figma source. Declaring this dependency does not install the plugin or authenticate a disconnected account.

Use **at the beginning of a new project or at any stage of an existing project**. A CV is its own document project; it does not need an application codebase. Creating this reusable skill is not a request to create a personal CV or a Figma file immediately.

## Inspect and establish truthful content

Read project instructions, existing CVs, supplied job description, portfolio, visual preferences, photo and relevant revisions. Identify the actual Figma destination/access. Use supplied material first; do not retrieve unrelated personal documents. For an actual CV, gather identity/contact details, target role, experience, education, relevant skills/projects, languages and job-specific constraints. Ask only for essential missing facts. A job advertisement is optional for a general CV.

Do not invent qualifications, dates, titles, skills, metrics, achievements or contact information. Keep missing facts in working notes; resolve or omit them before final export. Confirm ambiguous dates without assuming overlapping jobs/studies are errors. Keep projects, volunteer work and education in progress labelled accurately.

Keep a canonical `resume.json` using [cv-content.template.json](assets/cv-content.template.json). Keep section IDs stable; both variants use the same approved facts. Read [content-and-ats.md](references/content-and-ats.md) for the item contract and writing guidance. Adapt section selection/order: projects/education can lead for a student, relevant experience for a senior professional. A complete CV covers relevant evidence, not every possible section. `review.unverified_fields` holds unresolved questions and never appears in printable text.

Tailor real evidence to the job's vocabulary naturally. Show supported actions/results and clear skill/tool names. No invisible text, keyword stuffing, fabricated skills or universal ATS score. Respect the application portal's required file format and limits.

## Create or edit the actual Figma source

Read [figma-layout.md](references/figma-layout.md). Use the required connected Figma plugin and its current tool-specific guidance. For a new file, follow the available new-file guidance and resolve the destination plan as required. For an existing file, inspect structure, node IDs, styles and approved frames first. Create a session when supported and reuse its ID. Create/edit the CV with `use_figma`; return the actual editable file and relevant frame links. If the plugin is disconnected or edit access is missing, report that precise blocker and request the missing connection/access; do not silently substitute another design tool or claim that a local PDF completes the Figma work.

Use native editable text, Auto Layout, text/color styles and reusable section/entry components. Do not substitute a raster CV, a FigJam board, a Figma Make/code prototype, outlined SVG text or an HTML screenshot for the Figma Design source. Verify text remains editable.

Create two named variants from the same content:

- **Design / with-photo:** polished print layout with a replaceable photo frame near the identity block. Use a supplied authorized portrait; otherwise leave a named editable slot in the source, hiding placeholder labels/artwork from final export. Never fetch/generate a likeness or alter identity without a request. No unique career/contact information belongs inside the image.
- **Application / ATS:** one main column, conventional headings, visible contact text, no skill bars, decorative icons replacing text, tables, infographic timeline or photo. Keep professional typography and spacing. Honor an explicit request to retain the photo in this export by explaining the tradeoff and checking that actual file; the photo-enabled Design variant remains available in all cases.

Use the A4 print preset by default and adapt to the target market/request. Aim for one page for a concise junior profile; use additional pages when relevant content warrants it. Do not force one page through illegible type, tiny margins or omission of essential evidence. Typography/spacing recommendations are design starting points, not universal ATS rules. Preserve creativity through typography, restrained color, alignment and whitespace.

Check native text/node counts, actual fonts, clipping and layout. Inspect full-page screenshots at useful scale; correct real defects selectively. Do not mark the Figma step complete without a real editable file/node link. If Figma is unavailable, prepare content/layout specifications and state the blocker; an optional PDF does not satisfy the requested Figma source.

## Export and verify actual files

Read [export-and-checks.md](references/export-and-checks.md). Export selected page frames in order. Test the actual PDF, not only the canvas: meaningful text extraction, expected content, reading order, contact details, accents, links, page size and file size. Select/copy text and inspect rendered pages. An OCR pass or invisible text overlay cannot by itself certify an image-based CV as ATS friendly.

The local helper compares canonical content with pypdf extraction. It can also create a clean text PDF from approved content if the Figma export fails extraction. That fallback is identified explicitly and does not replace the editable Figma source. No third-party scoring service is used.

```sh
# Install only missing libraries in a suitable project virtual environment
python3 -m pip install -r <skill>/assets/requirements-pdf.txt
python3 <skill>/scripts/cv_pdf.py audit CV_Application.pdf --content resume.json --report ats-check.json
# Fallback for an unreadable application export: same approved text
python3 <skill>/scripts/cv_pdf.py render resume.json --output CV_Application_Text.pdf
python3 <skill>/scripts/cv_pdf.py audit CV_Application_Text.pdf --content resume.json --report ats-check-text.json
```

Set `--font` and `--bold-font` to suitable licensed local TrueType fonts for the fallback; non-Latin text requires glyph coverage. Use `audit --max-bytes N` for a known portal limit only. Missing libraries/invalid content are blockers. Passing extraction does not mean an employer's ATS was tested. Keep unperformed visual/semantic checks pending.

## Integration, revisions and completion

**New project:** establish content, create/select Figma Design, build both variants, export and inspect. Use existing conventions, otherwise `CV/<candidate>/<role>/<language>/v001/`. Save canonical content, actual exports, Figma links/node IDs and the check report. Do not commit personal CVs/photos to a shared public project unless requested.

**Existing project:** preserve original CVs, factual record, Figma file, styles and approved sections. Identify actual content/layout/export problems and patch relevant nodes. Add the ATS variant/photo slot only when missing; do not require restarting or changing design tools.

**Rerun:** inspect saved node IDs and role/language/revision first. Reuse unchanged content/components. Update working revisions incrementally; preserve approved exports and user edits. Create a new revision for changed final content, a different job target or incompatible layout changes. The helper refuses existing output paths. Do not create duplicate Figma files on every invocation.

**Prerequisites and limits:** factual candidate material; Figma connection/edit access for the actual design; available fonts and permission to use a supplied photo; Python 3.9+ with pypdf/reportlab for optional checks/fallback. Figma is a connected service, not an entirely local design tool. ATS capabilities vary; no checker here accesses the recruiter's configuration. Missing facts may still allow a clearly labelled draft.

**Completion:** deliver the actual editable Figma link, photo-enabled design export and checked application export, plus concise changes and unresolved points. Both versions use the same approved facts, contain no placeholders/clipping and preserve meaningful text extraction. State whether a text-PDF fallback was used, what was really checked and whether the target ATS was tested. Do not publish, submit applications, send the CV or change sharing permissions without a request.
