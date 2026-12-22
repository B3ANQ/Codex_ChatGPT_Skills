# Export evidence and ATS-oriented PDF checks

Export actual CV page frames in order, excluding notes/components. Prefer the official available export mechanism. Missing export permission/capability is distinct from a successful design edit. A screenshot or specification is not a PDF export.

Figma's official help currently says its PDF export uses glyphs and permits selection/copying in compatible viewers. That does not prove every font, Unicode mapping or reading order works. Do not claim all Figma PDFs are unreadable, or that unchecking the SVG Outline text option is a PDF setting. Test the actual file.

Render the PDF pages and inspect typography, spacing, crop, photo, page order, split entries and links at real reading size. Check copied/extracted names, accents, ligatures and technology names (C++, C#, .NET). Do not use extraction as evidence of good visual layout, or a screenshot as evidence of extraction.

## Local helper

Python 3.9+, with `assets/requirements-pdf.txt` installed in a suitable virtual environment. No third-party scoring API is used.

```sh
python3 <skill>/scripts/cv_pdf.py audit cv-application.pdf --content resume.json --report ats-check.json
```

Compare every nonempty canonical segment with default and layout pypdf extraction, checking presence and sequential order. Record page size, annotation count, actual bytes and PDF/reference hashes. Unresolved working fields, encrypted files, missing text or existing report paths cause failure. `--max-bytes` applies a known portal limit only. Inspect mismatches: they may signal a layout/parser issue or outdated canonical text.

Results are `text_checks_passed_review_pending` or `text_checks_failed`, never ATS certified. Both modes use one library, not independent recruiting systems. The helper cannot prove relevance, detect all invisible-text tricks, validate clickable destinations or certify tagging/accessibility. Review those separately. Report diagnostics use field labels rather than extracted full CV text.

## Explicit fallback

If Figma export is not reliably readable, keep its editable source and Design export. Generate a clean text application PDF from the same approved content:

```sh
python3 <skill>/scripts/cv_pdf.py render resume.json --output cv-application-text.pdf --font /local/Regular.ttf --bold-font /local/Bold.ttf
python3 <skill>/scripts/cv_pdf.py audit cv-application-text.pdf --content resume.json --report ats-check-text.json
```

This is a single-column A4 ReportLab PDF, not a pixel-identical Figma export. It omits photos, preserves content order and embeds TrueType fonts. Common local fonts are discovered if paths are omitted. Missing fonts/glyphs fail explicitly. Use `render --paper letter` for Letter. Inspect actual rendered pages before delivery. If the portal requires DOCX, produce a genuine text-based DOCX through available document tooling or report the missing capability; do not rename a PDF.

Preserve approved exports; choose a new revision/filename for changed final content. Store reports locally. Do not upload sensitive CV/photo data to an unspecified scoring website, change Figma sharing to public or submit a job application as part of checking.

Primary source: [Figma: export formats and settings](https://help.figma.com/hc/en-us/articles/13402894554519-Export-formats-and-settings-for-static-designs), checked 2026-12-08. Recheck when behavior changes.
