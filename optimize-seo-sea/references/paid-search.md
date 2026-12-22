# Paid search strategy and controlled execution

## Read the actual account

Use only the intended provider/account and authorized access. Inspect campaigns/ad groups, goals/actions, query/keyword data, match behavior, negatives, geography/language/network/device/schedule, ads/assets, landing pages, budget/bid strategies and change history. Discover tool capabilities; do not assume a generic ads connector supports Google Ads or Microsoft Advertising.

For Google, use current [Google Ads help](https://support.google.com/google-ads/) and the specific setting's documentation. For Microsoft, use its [Advertising documentation](https://learn.microsoft.com/en-us/advertising/) and [UET guidance](https://learn.microsoft.com/en-us/advertising/guides/universal-event-tracking?view=bingads-13). Settings, measurement and API operations differ. Verify actual current constraints before emitting an upload or changing an account.

Segment demand meaningfully: brand/nonbrand, offer/category, geography or other operationally useful groups. Do not impose single-keyword ad groups, one campaign per keyword or a full restructure without evidence. Preserve useful history and isolate changes where possible.

## Connect intent, message and destination

Map real query intent to offer, keyword targeting, ad variants and landing page. Match types are not necessarily literal string filters; inspect current provider behavior and search-term reports. Build negative lists from supported relevance decisions, checking valuable edge cases and exclusion match behavior. Do not automatically exclude generic words such as free, jobs or comparison without examining the actual offer/audience.

Write truthful, distinct ad messages and useful assets within verified current provider limits. Do not invent price savings, urgency, proof, certification or stock. Check the actual product/category's advertising policies when relevant and preserve destination functionality, HTTPS and mobile usability. Competitor/trademark or sensitive-category tactics need current policy/context, not blanket assumptions.

Quality/strength diagnostics can help diagnose relevance/coverage but are not the business objective. An attractive score cannot substitute for qualified conversions and sustainable acquisition cost.

## Bid and budget from useful signals

Confirm the selected conversion goals and action roles. [Primary/secondary action documentation](https://support.google.com/google-ads/answer/11461796?hl=en) describes important reporting/bidding distinctions, including custom-goal behavior. Inspect actual campaign goal configuration rather than assuming an action label alone tells you what drives bidding.

Choose a strategy using the objective, signal quality/value, available history, budget, volume and reporting lag. Do not impose a universal minimum conversion count or a default automated campaign type on every account. Evaluate changes across relevant conversion cycles, preserving enough context to separate learning, lag and a genuine regression.

[Google's budget/bidding guidance](https://support.google.com/google-ads/faq/10286469?hl=en) distinguishes average daily budgets from spending limits. Verify current rules and campaign-specific exceptions before translating the user's cap into settings. Record currency, timezone, dates, period cap and whether each limit is an average, hard platform limit or operational target. Never promise a hard daily/total cap that the chosen setup cannot enforce.

## Authorization and change control

An audit/plan request does not authorize live edits or spending. Creating an explicitly requested paused draft and launching a live campaign are different actions. When launch is requested and the account, scope and enforceable budget are already clear, proceed within existing authorization; do not introduce a second approval ceremony. Ask only for missing or materially changed limits/decisions.

Before a material live change, retain a reviewable snapshot and precise payload/settings, assess affected campaigns and known side effects, and use the actual connector/provider workflow. Confirm account identity, current state and response IDs. Budget increases, new spend, changes to primary conversion optimization and broad targeting/negative changes must stay within the granted scope. Do not silently use missing budget data as unlimited authority.

After writes, re-read actual provider state and record the result. A submitted request, prepared CSV, scheduled campaign or notification reminder is not proof of live delivery or performance. On timeout, inspect existing state before retrying to avoid duplicate launches. Do not copy destructive/expensive requests into an unattended loop.

## Diagnose and iterate

Check search-term relevance, impression/auction limitations where reported, landing-page failures, conversion quality, lag and marginal spend effects. Separate brand capture from incremental demand. Platform-attributed value may include modeled or delayed outcomes; use actual CRM/order evidence and controlled experiments when judging incrementality or profit.

Do not repeatedly reset structure/targets based on sparse data. Record hypothesis, experiment scope, observation period, guardrails and stopping rules. If the chosen budget cannot support the requested inference, explain the uncertainty and propose a smaller coherent test rather than fabricating a forecast.
