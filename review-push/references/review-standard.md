# Educational review standard

Write every report in English for the people maintaining the project. Give enough context for a new contributor without repeating every line.

## Required sections

1. **Metadata:** project, branch, event/review identity, full base and head SHAs, UTC generation time, model/reviewer, and initial-snapshot status.
2. **Summary:** what changed and its effect on the application or developer workflow.
3. **Coverage:** files inspected, exclusions with reasons, partial source excerpts, missing context, truncated diffs and verification not performed. Keep coverage independent of the model's claims.
4. **Walkthrough:** explain each meaningful change, component responsibility and execution/data flow with file paths and evidence references.
5. **Decisions:** what construct, dependency or pattern is used; how it works here; why it fits the observed requirements; benefits, costs and relevant alternatives. Cite code, dependency declarations, ADRs or documentation. Mark rationale as documented, inferred or unknown. Code existence proves what was used, not why the author chose it.
6. **Findings:** severity, precise file and line/function reference, issue, concrete trigger/example, impact and proposed improvement. Prioritize correctness and understanding. Separate bugs, readability improvements and preferences. Avoid unsupported generic best practices or arbitrary scores.
7. **Verification:** checks actually observed, their evidence, suggested checks and explicit unverified behavior. Source/test inspection is not test execution.
8. **Glossary:** briefly define unfamiliar terms introduced by this push, when useful.
9. **Limits:** uncertainties and missing context that affect conclusions.

## Severity

- **Critical:** evidenced severe exposure, data loss or system failure on an identified path.
- **High:** a substantial functional or security defect with a plausible concrete trigger.
- **Medium:** a localized functional problem or meaningful maintainability risk.
- **Low:** a specific readability or minor maintenance improvement.

No findings means no supported issues were found in the inspected scope; it is not a guarantee of correctness. A partial review must never conclude that the complete push is safe.

## Example explanation

> `src/search.ts`, `loadResults`: the debounce timer waits until typing pauses before starting a search. Inferred rationale: reducing repeated requests while the user types. Cleanup clears the previous timer so only the latest scheduled request runs. This does not cancel requests that have already started; inspect response ordering separately. A short debounce delays feedback slightly in exchange for fewer requests.

Use actual locations from the reviewed code in real reports. Do not insert this example into unrelated reviews.
