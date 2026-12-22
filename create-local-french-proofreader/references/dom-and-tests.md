# DOM targeting and verification

## Target selection

A universe/list URL is not the sentence screen. The observed exercise host is `apprentissage.appli3.projet-voltaire.fr`; the portal is `compte.groupe-voltaire.fr`. Include both exact hosts, never all websites.

Prefer an explicitly configured, actually inspected selector for exactly one visible sentence. Otherwise locate the visible button with the normalized label **Il n'y a pas de faute**, then examine only its nearby ancestors/siblings for one sentence. Exclude controls, instructions, navigation, hidden/offscreen content and multiple competing exercises. Fail with a console diagnostic if no unique target exists. A sentence selection is a fallback; never silently scan arbitrary page paragraphs. Observed UI labels do not establish native DOM compatibility for every layout.

Map analyzed UTF-16 characters back to original text nodes. Collapse ordinary CSS whitespace with a position map; preserve nonbreaking spaces, accents and surrogate pairs. Some exercise layouts render one node per word without literal spaces: infer a boundary from rendered character rectangles while preserving the original DOM. Never insert spaces inside contiguous inline word fragments. Synthetic spaces need safe node-boundary mappings. Pseudo-element text, complex preformatted layouts, canvas and inaccessible shadow DOM may need another inspected adapter.

## Voltaire 10.3 React Native Web word blocks

The public Expo web bundle inspected on 2026-12-13 renders a wrapping horizontal sentence flow, grammatical blocks inside it, and independently focusable Pressable words (`tabindex="0"`). One grammatical block can contain several words; do not treat it as an unrelated paragraph or narrow the sentence to that block. On the observed exercise host, stop structural narrowing at a wrapping horizontal flex flow when every non-whitespace text node belongs to a descendant word Pressable, at least two such words exist, and no separate controls/headings/navigation or nested word flows appear inside it. Keep the whole flow's text/UTF-16 map.

This exception is constrained to the observed host and word-flow structure. A flex wrapper alone is not sufficient. Keep the independent history/ambiguous-prose rejection for other wrappers. The RN regression groups `Ces assurés`, `attendes`, and `l’avis de l’expert.` into separate nested blocks; version 1.1.0 refuses that fixture, whereas the fixed version must underline `attendes` without altering its DOM and clear after 0.8 seconds.

The inspected primary layout implementation is the public [Voltaire Expo web bundle](https://apprentissage.appli3.projet-voltaire.fr/_expo/static/js/web/index-99ba4addab4b1270483dd514d9262ce1.js), render modules 2747, 2810, 2813 and Pressable 927. Do not fetch account/session data, question banks, internal answer flags or correction APIs for grammar checking. Source inspection and a representative DOM fixture do not replace a live Userscripts injection test.

## 800-ms display lifecycle

Each trusted, unmodified H outside editable content cancels the previous request, captures the current phrase and invokes the real local engine. Draw pointer-transparent lines in a separate closed shadow-root overlay and start an **800-ms timer at drawing**. Repositioning on scroll/resize must not restart that timer. Another H starts a fresh request and lifetime; holding H never extends it. A correct sentence leaves no marks, including straight-apostrophe controls such as `Il viendra s'il fait beau.`. Assert that no overlay or hide timer is ever created, even immediately after H or after repeated H presses. Keep real agreement errors detected when the same sentence also contains straight apostrophes.

Observe mutations only during an in-flight request/flash. Cancel on phrase changes/replacement, ancestor visibility changes, navigation, pagehide and backgrounding. Invalidate delayed replies using a generation token. Expiration disconnects observation, cancels the render frame and removes the overlay; it must never leave a continuous auto-reveal mode. Ignore unrelated/own-overlay mutations. Never alter source text/HTML, steal pointer clicks, persist sentence history or invoke exercise answers.

## Developer checks versus native checks

`test_local_helper.py` uses the pinned official engine, checks actual agreement/conjugation/participle errors, correct controls, UTF-16 substring bounds, no engine network calls, metadata/syntax and safe build preservation. Supply `GRAMMALECTE_XPI` with the local source package.

`test_dom.cjs` uses jsdom with mocked layout, trusted events and a deterministic timer. Run it against a generated default automatic-target script (empty selector). It checks no-selection targeting, a 799/800-ms lifetime, retriggering/held H, stale replies, changed/replaced sentences, correct-empty results, editable/modifier guards, separately positioned words, ambiguity/hidden/offscreen layouts, explicit-selector/manual fallbacks and zero runtime network calls. These mocks are not evidence of Safari layout/injection.

Native Safari checklist: error underlined at the correct word; marks disappear after approximately 0.8 seconds (event-loop scheduling can delay a timer slightly); H repeats a fresh flash; clean sentence leaves no marks; changed sentence clears stale marks and requires another H; typing, clicks and source HTML remain intact. Test a local HTML fixture for Safari engine/layout behavior, then actual extension injection separately. Confirm the new version is listed in the Userscripts popup on the exercise host after reload. Do not count file generation or a local test page as proof of a working live extension.
