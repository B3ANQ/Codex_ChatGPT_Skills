# Engine, local operation and limits

Use Grammalecte 2.3.0, an open-source GPL-3.0 French grammar/spelling engine. The builder obtains the compiled browser code/data from its official Mozilla package and verifies SHA-256 before use. This archive is a build input, not a Firefox installation requirement for Safari. The generated source retains module comments and notes the bundling changes.

The builder embeds conjugation, morphology, phonetic data and the dictionary as local strings. It replaces the resource loader with an embedded-data lookup, isolates environment probes and calls the engine directly. No HTTP service, native messaging host, remote script dependency, cloud model, auto-update URL or runtime download is required. Rule/dictionary initialization is lazy at the first analysis.

Grammar and spelling checks have false positives/negatives. Semantic errors, uncertain context and rules not covered by the engine can remain undetected. Some missing-character errors cannot be represented as an underline on an existing word. Do not claim compliance with all French grammar rules, equivalence to the proprietary Voltaire engine or a guaranteed exercise result. The builder disables only the `apos` and `typo` glyph preferences after loading: straight apostrophes (for example `s'il`), quotes and three-dot ellipses are not exercise errors on their own. Keep the remaining defaults, including grammar and spelling. Test this configuration against clean controls and real errors containing apostrophes; engine updates require verifying the compatible pin again.

Keep upstream notices, actual version/hash and a record of modifications. For redistribution, satisfy the GPL notice/source obligations for the upstream engine and your modifications; a SPDX label alone is not the complete handoff. No proprietary Voltaire question bank or answer key is bundled.

Primary sources, inspected 2026-12-10:

- [Official Grammalecte site and FAQ](https://www.grammalecte.net/).
- [Official source repository](https://github.com/algoo/grammalecte).
- [Official Mozilla distribution](https://addons.mozilla.org/firefox/addon/grammalecte-fr/), [release history](https://addons.mozilla.org/firefox/addon/grammalecte-fr/versions/).

Pinned package SHA-256: `443030004dbf62ecd5fc42f7b96872b96c9e3765f1cba4704a2a4170bb945256`.
