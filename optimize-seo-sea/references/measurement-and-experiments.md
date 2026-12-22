# Measurement, attribution and experiments

## Establish a measurement contract

Define the primary business conversion, diagnostic events, value/currency basis, counting rules, transaction/lead deduplication, reporting timezone/date basis, attribution window/model and actual sources. Lead submissions, qualified leads, opportunities and collected revenue are different events. Choose bidding/reporting goals from the actual business objective and data readiness, not a page-view proxy by habit.

Audit analytics/ad imports and browser/server events for duplication, missing values, reloads, cross-domain/payment journeys, rejected consent and delayed/offline feedback where relevant. Test with safe representative data and the actual system. A tag firing is not proof that the platform received/deduplicated/attributed the correct event.

Use [Google's Consent Mode documentation](https://developers.google.com/tag-platform/security/concepts/consent-mode) when relevant and verify the actual implementation/version. This technical mechanism does not replace the project's consent/legal model. Hashing or server-side forwarding does not itself permit collecting/uploading personal data. Preserve user choices and do not transmit personal data in URLs/UTMs or use a real paid transaction for an audit without authorization.

## Keep sources comparable

Search Console clicks are not analytics sessions. Ads conversions can differ from analytics/CRM counts through attribution, time basis, modeling, counting, lag, thresholds or coverage. Identify differences rather than forcing equality. Never sum conversions/revenue from overlapping tools or attribution models as if they were incremental independent outcomes.

Record real keyword/rank/traffic data with market, device, date, method and scope. Missing data is unknown, not zero. Separate observed values from forecasts/scenarios; do not present a modeled lead value as net revenue or profit. Compare economics only with a consistent margin/revenue/cost basis and actual known inputs.

## Optional offline metrics helper

`scripts/analyze_search_metrics.py` reads a strict normalized JSON object with `schema_version: "1.0"`, a nonempty `records` list and optional `notes`. See `assets/example-search-metrics.json`, which contains synthetic values only.

Each record requires `record_id`, `source`, `account_id`, `channel` (`seo` or `sea`), `currency`, `timezone`, ISO `period_start`/`period_end`, `attribution_basis`, `segment` and `metrics`. Currency is a three-letter uppercase identifier when monetary data exists; it may be null when both cost and conversion value are null, so unmonetized search counts do not require an invented currency. The caller must describe the actual conversion/value basis and counting/time window in `attribution_basis`; the script cannot validate its truth.

Metrics require `impressions`, `clicks`, `cost`, `conversions` and `conversion_value`. Counts are nonnegative JSON integers or null. Money, conversion counts (including fractional attribution) and value accept finite nonnegative numbers/decimal strings or null. Empty strings, booleans, unknown fields, duplicates and invalid intervals are rejected. Use null for unmeasured organic acquisition costs or conversions; do not fill unknowns with zero to obtain ratios.

Before normalization, map the actual export's fields/units. Convert monetary micros into the declared currency unit explicitly, retain the original export and exclude summary rows when disjoint detail rows are used. Do not mix overlapping campaign/device/date totals. Segments within a compatible group must be disjoint; distinct IDs do not independently prove that. The helper is not a universal importer for raw Search Console/GA4/ads files.

It groups source/account/channel/currency/timezone/period/attribution basis separately and sums disjoint segments. A missing metric in any group row keeps that metric's total and dependent ratios unknown, with coverage counts. Ratios come from totals, never unweighted means of row ratios:

| Output | Definition and unit |
| --- | --- |
| ctr | clicks / impressions, fraction |
| click_conversion_rate | conversions / clicks, fraction; use only with a compatible click-based conversion basis |
| cpc | cost / clicks, currency unit |
| cpa | cost / conversions, currency unit |
| value_roas | conversion_value / cost, multiplier; not profit |

Zero/unknown denominators return null, not infinity or success. Calculations use 40 significant digits of decimal precision. Decimal results are serialized as strings; count totals remain integers. The output retains the input notes, including synthetic-data labels when supplied. No FX conversion, revenue identity, attribution causality, statistical significance, bid recommendation or account write is inferred. A value/cost ratio is only as meaningful as the caller's consistent inputs.

## Experiments and reporting

Choose a primary outcome, guardrails and an interpretable hypothesis before changes. Define affected population/page/query/campaign, expected lag, observation/sample assumptions and stop rules. Avoid declaring causal uplift from an uncontrolled before/after period, a few conversions or a favorable short window. Account for seasonality, brand mix, offer changes, conversion lag and concurrent work.

Use platform experiments or appropriate cohort/geographic/holdout designs when actually available and justified. Report limitations if reliable randomization or enough data is absent. SEO changes may take time to be recrawled/reassessed; campaign and conversion data may be incomplete. No fixed waiting period guarantees valid inference for every project.

Prioritize qualified outcomes and marginal returns over vanity gains. Retain raw data/source definitions and previous baselines, show missing coverage, and distinguish implemented changes, measured association and supported causal conclusions. No automatic background reporting exists unless a requested automation was actually configured and verified.
