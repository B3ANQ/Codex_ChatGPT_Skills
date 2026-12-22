# Technical SEO

## Evidence and scope

Use the actual public URL, environment and current engine documentation. Start with [Google Search Essentials](https://developers.google.com/search/docs/essentials). Meeting technical requirements does not guarantee crawling, indexing or visibility. Report inaccessible source/live/account layers explicitly.

Read the site's route/template/content/deployment conventions and preserve private/staging boundaries. For an existing site, retain URL history, organic landing pages and intentional canonical rules before changes. A private page should not become public to resolve an SEO warning.

## Crawl, render and index

Check status codes, redirect chains/loops, robots.txt, meta/X-Robots-Tag directives, canonical signals, sitemaps and crawlable internal links against their intended purpose. Distinguish source HTML, rendered DOM, HTTP headers and actual indexed state. JavaScript navigation/content needs actual discovery/render evidence where relevant; a screenshot or local build is insufficient.

[Google's noindex guidance](https://developers.google.com/search/docs/crawling-indexing/block-indexing) requires the crawler to access the directive. Do not block a URL in robots and assume that a newly added noindex is observed. Robots controls are not authentication. Preserve sensitive content behind appropriate access controls.

Inspect [canonicalization guidance](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls) when handling variants. Align redirects, canonical signals, internal links and sitemap URLs, avoiding conflicting targets or accidentally canonicalizing important pages elsewhere. Treat a declared canonical as a signal to verify, not proof of the selected index URL.

Use Search Console/Bing Webmaster evidence when authorized. A sitemap submission or inspection request is not proof of indexation. Large-site crawl/log analysis is useful when scale and actual symptoms justify it; do not prescribe crawl-budget projects to every small site.

## Page experience and content presentation

Inspect meaningful titles/descriptions, page headings, content order, links, images/video, mobile layout and primary actions. Use unique, useful metadata for real page intent. Do not apply universal character/word-count limits, keyword-density targets or mechanical heading counts as ranking requirements. Search engines may rewrite presentation.

Use field user-experience evidence alongside lab diagnostics. [Core Web Vitals guidance](https://developers.google.com/search/docs/appearance/core-web-vitals) and [the measurement overview](https://web.dev/articles/vitals) cover loading, responsiveness and visual stability. Verify current metric definitions/thresholds when using numeric targets; segment device/page groups and preserve the time window. A lab score is not field evidence or a guarantee of rank. Fix relevant asset, rendering, interaction and layout costs in the existing stack.

## Structured, international, local and ecommerce cases

Use the [supported structured-data feature documentation](https://developers.google.com/search/docs/appearance/structured-data/search-gallery) for the actual page type. Markup must match truthful visible content and current eligibility; syntax validation does not promise a rich result. Do not add fake reviews, FAQ blocks, products or addresses just to obtain a feature.

For multiple languages/markets, inspect real equivalent URLs, language/region intent, hreflang relationships, canonical consistency and localization quality. Do not automatically redirect by IP or create near-duplicate location pages without genuine local value. Local business work needs actual entity/location/service evidence and appropriate property access; never invent premises or reviews.

For ecommerce, assess categories, product variants, stock/availability, facet/sort parameters, pagination, feeds and product/offer consistency. Preserve usable filters and truthful pricing. Merchant/account/feed operations need their actual provider access and authorization. Use product-specific documentation instead of assuming all schema/feed fields behave identically across engines.

## Migrations and verification

For domain, route, CMS or rendering changes, prepare an explicit old-to-new mapping, redirect/canonical/internal-link/sitemap updates and a rollback plan. Protect paid destinations and tracking parameters as well as organic URLs. Test representative routes, headers, rendering and primary actions, then monitor actual discovery/index/account data when available. Retain the prior baseline; a deployment does not instantly prove recovered rankings or traffic.
