# Safari installation and everyday use

## One-time setup or replacement

Use [Userscripts](https://github.com/quoid/userscripts), available through its [App Store listing](https://apps.apple.com/app/userscripts/id1463298887).

1. Install/open Userscripts. Use its save-location controls to choose a stable local scripts folder, or keep its current folder. Do not guess its container path or silently change an existing directory setting.
2. In Safari's English interface, enable Userscripts under **Safari > Settings > Extensions**. Allow only the intended Voltaire sites. The portal uses `compte.groupe-voltaire.fr`, but the observed exercise uses **`apprentissage.appli3.projet-voltaire.fr`**; permission for the portal alone is insufficient.
3. Copy the new `voltaire-local.user.js` into the selected scripts folder. Keep the whole self-contained file (roughly 10 MB). Do not import `engine.js` separately. For updates, retain the old version outside the active scripts folder or disable it; keep only one version enabled. Preserve custom edits before replacing a file.
4. Open the Userscripts popup after adding/editing the file and let it load. Confirm **Correcteur français local — Voltaire** appears for the actual exercise URL, then reload the page. A file added to the skill folder alone does not update the installed copy.
5. Keep the file downloaded locally if a synced folder is used. Test an erroneous sentence and a correct control sentence.

## Metadata index still shows no matched script

If the editor lists the updated name/description but the popup still says **No matched userscripts** after reload, treat the manager's matching index as a separate unresolved loading problem, not a clean grammar result. Confirm the exact address and existing site permission before changing anything. Do not clear extension storage or edit its private manifest by hand.

For Userscripts 4.8.x, **Open Extension Page**, select the existing script, make a harmless whitespace edit (for example one blank line at the end) and **Save**, then reopen the popup on the exercise host and reload. The manager's save operation rebuilds matching metadata; refreshing the popup alone requests the existing matches. Saving can rename the installed file from its `@name`, so locate it by name in the editor and avoid adding a duplicate. Preserve the generated revision separately; an installed/edited directory is not an immutable build output. Verify the matched entry actually appears before reporting injection fixed.

Primary implementation reference: [Userscripts release/4.x.x native save and matching logic](https://github.com/quoid/userscripts/blob/release/4.x.x/xcode/Ext-Safari/Functions.swift). The observed failure may have another cause; do not claim a cache repair succeeded without observing the new match.

## Everyday use

Press **H alone** outside editable fields. The helper locates the phrase on the supported exercise layout and underlines errors for **0.8 seconds**, then clears them automatically. Another H requests a new 800-ms flash. No toggled active mode remains and sentence changes never trigger a reveal on their own. H inside an input types normally. No errors means no marks or popup.

The automatic adapter anchors to the visible **Il n'y a pas de faute** button and finds one adjacent sentence. It does not read answers from the site. An inspected `--selector` overrides this adapter; deliberate sentence selection remains a fallback on unsupported layouts. It is DOM text extraction, not OCR. Keep automatic-target support and actual live-site verification distinct.

## Diagnose instead of interpreting silence as correctness

If a known-error control produces no underline, check:

- Actual address and both metadata/site permission: does the script appear in the popup for the exercise host?
- Active script folder and version: is the new file enabled, with the old copy disabled, and was the popup opened and page reloaded?
- Keyboard focus: is H pressed outside a text field without modifiers?
- Targeting: is an exercise visible with one no-error button? Is the configured selector stale, or are two sentences/controls visible?
- Safari content-script console: engine or target errors are reported without sentence text. Test explicit selection only to isolate targeting failures.

Userscripts documents content-security-policy limitations. `@inject-into content` avoids page-scope assumptions but does not guarantee injection on every Safari/site version. Do not disable Safari protections. The engine is fully local; the Voltaire site itself can still require Internet.

Primary sources, checked 2026-12-13: [Userscripts documentation](https://github.com/quoid/userscripts), [App Store listing](https://apps.apple.com/app/userscripts/id1463298887).
