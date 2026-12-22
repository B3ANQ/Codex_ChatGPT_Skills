# Content and ATS decisions

Work from the supplied source and target role, not an imagined ideal candidate. Preserve contract type, actual responsibilities and education status. Use a specific professional title and a short profile when it adds information. For each relevant experience, show role, organization, dates and useful context, followed by concise evidence. Use an action/context/result pattern; results can be delivered work rather than unsupported percentages.

Keep skills in meaningful text groups, with demonstrable tools/methods and honest language levels. Avoid percentage bars, stars or logos as the only names. Include certifications, links, interests or availability only when relevant and real. Avoid a full street address, birth date, marital status or other personal details unless specifically wanted or concretely required. Do not make universal legal claims about photos or CV fields.

For a job advertisement, map important requirements to actual evidence. Rephrase genuine experience using recognizable terminology; retain exact names such as C++, C#, React or SQL. Report qualifications not evidenced rather than silently adding them. Keep this analysis outside the printable CV.

## Canonical item contract

`identity` requires `name`, `headline`, and `contacts` (objects with nonempty `label` and `value`). `sections` is an ordered array of objects with unique stable `id`, visible `heading`, and nonempty `items`. Each item supports optional string `title`, `subtitle`, `dates`, `location`, plus string arrays `paragraphs` and `bullets`. Each item needs some actual content. Both exports retain this text sequence. Empty optional fields use empty strings, not null. A photo path can be null.

Example of an entry's shape (structure only, not applicant facts):

```json
{"id":"experience","heading":"Experience","items":[{"title":"Confirmed role","subtitle":"Confirmed organization","dates":"Confirmed dates","location":"","paragraphs":[],"bullets":["A supported responsibility or result."]}]}
```

`review.unverified_fields` contains unresolved questions; it must be empty for final checks/rendering. The empty template intentionally cannot export until actual facts are supplied. Do not interpret passing structural validation as verification of candidate claims.

## Parsing and relevance differ

Good extraction is not evidence of ranking or shortlist probability. No global ATS score, cutoff, universal keyword density or fixed bullet/page count is implemented.

For applications, prefer a single main column, conventional headings and contact details in the normal content flow. Figma's visual top block is not automatically a PDF document header, but extraction order still needs checking. Avoid relying on sidebars, tables, icons, letter spacing inside words or information embedded in images. These are conservative choices, not claims that every parser rejects every graphic.

The Design variant retains a photo area as requested. The application variant omits the photo by default because it carries no career evidence and some parsers have issues with graphics. This does not imply automatic rejection of every CV containing a photo.

## Primary sources

Checked 2026-12-08; recheck current platform limits when relevant.

- [Greenhouse: unsuccessful resume parse](https://support.greenhouse.io/hc/en-us/articles/200989175-Unsuccessful-resume-parse): describes failures involving graphics, columns, tables, headers/footers and other layout issues. Its 2.5 MB parsing limit is vendor-specific, not a universal attachment limit.
- [Greenhouse candidate FAQ](https://support.greenhouse.io/hc/en-us/articles/43418495049499-MyGreenhouse-FAQ-for-Candidates): parsing may make mistakes; review actual candidate details before submission. Employer instructions take priority over generic advice.
