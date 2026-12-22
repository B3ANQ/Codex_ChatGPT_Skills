# Quality checks and release evidence

## Visual review

Render actual artwork and inspect it. Check exact name spelling and recognizable letterforms, silhouette, negative space, optical spacing, alignment and unwanted shapes. Review one-color, reversed and intended light/dark applications. Inspect a symbol or simplified cut at 16/32 px and appropriate larger scales; the full wordmark does not need to fit a favicon. Look for closed gaps, weak hairlines, jagged/cropped edges and unintended opaque backgrounds. Check actual file transparency/canvas sizes when those exports are promised.

A relevant-context comparison tests distinctiveness and fit, not trademark clearance. A beautiful mockup does not prove a good underlying logo. Record what you actually rendered and looked at; do not equate generating a file with reviewing its design.

## Colors and accessibility

For ordinary text aim at WCAG AA contrast of at least 4.5:1; large text at least 3:1. Large text means at least 18 pt regular or 14 pt bold, not every heading. Important UI graphical/state boundaries commonly need 3:1 against adjacent colors under the relevant criterion. Check actual usage, not all mathematical palette combinations. The logo/logotype itself has a contrast exception; do not invent a universal logo ratio, but provide visually legible variants and test interactive applications separately. Do not use color alone as the only indicator of meaning.

The helper handles only opaque #RGB/#RRGGBB solid colors. Images, transparency, gradients, states, typography and color-vision behavior need visual/contextual review. Its result does not certify WCAG conformance for a website/application.

Primary references, checked 2026-12-09:

- [W3C: contrast minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).
- [W3C: non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast).

## Local manifest checker

```sh
python3 <skill>/scripts/check_brand.py brand-system.json
python3 <skill>/scripts/check_brand.py brand-system.json --release
```

Use `brand-system.template.json` as a draft. Paths in `exports` resolve relative to the manifest; entries use unique `id`, `kind` (`svg` or `file`) and local `path`. Use actual color-token keys in contrast pairs, with `usage` of `body_text`, `large_text` or `ui`. Font entries record actual family/source/license information. Keep unresolved items in `review.pending`.

The checker measures declared pairs and inspects referenced files. SVG checks cover XML/viewBox, self-contained vector artwork, embedded rasters and live text. It does not render paths or prove a monochrome/reversed design looks correct. Draft checks expose unfinished items as warnings; `--release` additionally blocks missing brand/font/license records, unresolved review items, absent vector exports, live-text logo exports and embedded raster logos. This is a technical release gate, not a legal/license/visual audit. A license string is documentation, not proof the right was obtained.

Deliver the manifest, actual measured results and evidence of visual review. Never invent test outcomes or silently clear pending judgments just to obtain a passing report.
