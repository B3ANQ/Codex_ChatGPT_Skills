---
name: create-local-french-proofreader
description: Build, repair or adapt a fully local French proofreading userscript for Safari and Projet Voltaire. Press H alone to identify the visible sentence and underline detected errors for 0.8 seconds, without rewriting text or submitting answers. Use bundled open-source Grammalecte rules/dictionaries, automatic exercise targeting, precise DOM offsets and safe updates in new or existing projects.
---

# Local French proofreading for Safari

Use **at the beginning of a new project or at any stage of an existing project**. Inspect project instructions, existing scripts, generated-file receipts, installed versions, user edits and Safari/Userscripts availability before changing anything. Reuse Victor's preferences: Safari on macOS, French, local analysis and H alone.

## Required behavior

- Start with no analysis and no marks. Each **H** reads the current visible sentence, runs the local engine and underlines detected errors for **800 ms from drawing**, then removes all marks and stops observation. Another H requests a fresh flash and resets the lifetime. H is no longer an on/off toggle.
- Identify the sentence without selection on the supported Voltaire exercise layout. Prefer an explicitly configured verified selector; otherwise use the visible `Il n'y a pas de faute` control as the local DOM anchor. A deliberate sentence selection is a fallback for other layouts. Never guess the first paragraph or analyze the whole page.
- Show nothing if no errors are detected. Keep diagnostics in the script console, without sentence/session data. An engine/injection/targeting failure is not evidence that the sentence is correct.
- Disable the engine's `apos` and `typo` glyph preferences: straight apostrophes (including `s'il`), quotes and three-dot ellipses alone must never trigger marks. Keep actual spelling and grammar checks enabled; test clean and erroneous sentences containing apostrophes.
- Cancel pending results and marks if the sentence changes, its root is replaced, navigation occurs or the page becomes hidden. Never automatically reveal a new sentence without another H.
- Ignore repeated keys, IME composition, modifiers and H typed in editable fields. Keep source text/HTML and exercise click handlers intact. Never rewrite text, click/submit an answer or fetch corrections from a Voltaire backend.

Read [dom-and-tests.md](references/dom-and-tests.md) when adapting targeting, mapping or timing. Preserve accents, nonbreaking spaces and UTF-16 offsets; support nested inline nodes and separately positioned words. On Voltaire’s React Native Web layout, retain the complete wrapping word flow; a grammatical block containing several words is not a separate prose paragraph. Use the constrained word-flow adapter described in the DOM reference. Use pointer-transparent underlines in a separate shadow-root overlay. Keep timers, observers and asynchronous results bounded to the requested flash.

## Inspect the site and loading mechanism

The supplied portal is not the actual exercise host. Match only these observed origins:

- `https://compte.groupe-voltaire.fr/*`
- `https://apprentissage.appli3.projet-voltaire.fr/*`

Inspect an actual exercise through an authorized browser when available. The visible no-error button is an observed UI anchor, not proof that every Voltaire layout is supported. Require one unambiguous visible target; reject menus, instructions, answer controls, history, hidden/offscreen exercises and multiple competing sentences. Do not invent CSS selectors or broaden matches to every website. Canvas, cross-origin frames and inaccessible shadow DOM may require another explicitly inspected adapter.

Read [safari-installation.md](references/safari-installation.md). Use **Userscripts**, the open-source Safari extension, to load the generated file. Creating/building the skill does not install an extension or grant website permissions. The `.user.js` embeds Grammalecte, its rules and dictionaries; no API, MCP, server, CDN, remote `@require` or runtime download is used. Initial extension/source downloads need Internet; the ordinary Voltaire site still uses its connection. Python is only needed to build, not to run the helper.

## Build and update the actual script

Use the Python 3.9+ builder (standard library only). Download the official pinned package once or use an existing local archive. It is a JS/data source, **not an extension to install into Safari**.

```sh
python3 <skill>/scripts/build.py --download-engine --output-dir Local_French_Helper/v002 --hotkey h
# Fully offline build with an already downloaded source archive
python3 <skill>/scripts/build.py --engine-xpi /local/grammalecte_fr-2.3.0.xpi --output-dir Local_French_Helper/v002 --hotkey h
# Optional inspected adapter for another DOM layout
python3 <skill>/scripts/build.py --engine-xpi /local/grammalecte_fr-2.3.0.xpi --output-dir Local_French_Helper/v003 --selector '<verified sentence selector>'
```

Deliver the generated `voltaire-local.user.js`, usage instructions and receipt in the chosen project directory. Only the `.user.js` goes into Userscripts; `engine.js` supports tests/reproducibility. Never leave a placeholder selector in a supposedly ready build. Keep only one version enabled; reopen the extension popup after adding/editing files, then reload the target page. Retain the previous revision and preserve user edits.

## Verify behavior and explain limits

Use the real pinned engine. Run the grammar/build suite and the DOM suite against an automatic-target build with an empty selector:

```sh
GRAMMALECTE_XPI=/local/grammalecte_fr-2.3.0.xpi python3 <skill>/scripts/test_local_helper.py
JSDOM_MODULE=/local/node_modules/jsdom node <skill>/scripts/test_dom.cjs /project/Local_French_Helper/v002/voltaire-local.user.js
```

Node.js and jsdom are developer-test prerequisites only. The DOM suite mocks layout, trusted events and time; it does not prove injection, layout or timing in native Safari. Test Safari separately, including the actual Userscripts injection on the exercise host when possible. A standalone local HTML fixture validates Safari execution separately from extension injection. State exactly which checks passed and which remain unobserved.

**No available engine guarantees every French error.** Grammalecte can miss context/semantic cases or produce false positives. Missing-character/insertion-only errors may lack an existing character to underline. No marks means no detected error, not proof of correctness. Read [engine-and-sources.md](references/engine-and-sources.md) before updating the engine or redistributing it. Never silently substitute hosted checking or toy grammar regexes.

## Integration, reruns and completion

**New project:** check Safari/Userscripts and the supported sentence layout, build one self-contained script, guide installation, verify H, 800-ms disappearance, a clean sentence, typing and changed exercises.

**Existing project:** inspect versions/selectors/hotkeys and the active scripts folder, preserve customizations and add only missing behavior. Do not recreate the project, enable duplicate copies or change broad website permissions.

**Rerun:** reuse identical intact builds; changes to templates/options or edited outputs require a new revision. Compare existing files with their receipt before proposing a replacement. Reload the page after updating so the old listener is gone. If the editor recognizes the new script but the popup still reports no match, follow the manager-index diagnosis in the Safari reference; do not equate file replacement or popup refresh with successful injection.

**Prerequisites/limits:** macOS, current Safari/Userscripts, locally available script, compatible visible DOM and correct site access; Python 3.9+ and the pinned archive/setup download for building. Safari extension permissions/CSP can block injection. Do not disable browser protection to force compatibility. This is an independent helper, not an official Voltaire integration.

**Completion:** distinguish source updated, file built, local tests passed, Safari execution checked and live Userscripts injection verified. Deliver the actual build with short replacement/run instructions. Never claim installed or fully working on the live site without observing those steps. No credentials, sentence history, clipboard reading, score manipulation or automated exercise answering belongs in this script.
