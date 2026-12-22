# Buffer distribution after local rendering

Use the [Buffer plugin](plugin://buffer@openai-curated-remote) directly for requested distribution. Generation stays local; Buffer is an online publishing service. This guide follows the connected tool contracts inspected on 2026-12-09; discover current arguments/capabilities before use. Do not invent a direct TikTok API integration or add a Buffer token to the video JSON.

## Intent and ready content

A request to add Buffer support is not a request to upload or post a real video. For an actual distribution request, identify the selected finished MP4/revision, caption/hashtags, target account and operation: draft, next available queue slot, specific schedule or immediate publication. Reuse decisions already supplied rather than asking again. Resolve only missing or conflicting choices.

Prepare the concrete post/series plan before a missing approval is requested. If the user already requested the known content/channel/time, proceed within that scope. A draft also writes externally, so do not silently create it for a generation-only request.

Verify actual file bytes, hash, duration, dimensions, codecs and quality/rights checks. Do not publish a missing file, prototype, failed export or unresolved material quality/rights issue. Share only the selected final media and intended public post text. Never upload the source PDF, private citations, model weights, voice training/reference material or unrelated takes.

## Resolve real accounts and channel settings

Use the Buffer tools exposed by the runtime (typically `mcp__codex_apps__buffer_*`):

| Tool | Purpose |
| --- | --- |
| `get_account` | Resolve unknown organization IDs, account timezone/current time and plan limits. Reuse the selected organization. |
| `list_channels` | Discover unknown channel IDs in that organization; identify the intended TikTok account. Tell the user the organization being queried. |
| `get_channel` | Inspect connection, timezone, queue/schedule and service settings. |
| `upload_asset`, `list_assets` | Transfer selected final media, then verify processing is ready. |
| `create_post` | Save the requested draft, queue, scheduled or immediate post. |
| `get_post`, `list_posts` | Verify state, recover an uncertain operation and prevent duplicates. |

If the organization/channel is ambiguous, ask for that choice; never choose an unrelated account. If disconnected, report the missing connection. Respect current plan/queue/media constraints, without claiming every feature is free or changing billing/channel settings. Do not create tags, ideas or templates merely to post a video.

## Upload an actual local MP4

The current disk-upload contract accepts `upload_asset` with `organizationId` and `file: {name, size}`. `size` is the exact byte count; current advertised limit is 100 MB. Inspect the active contract before transfer. A local path is not a public URL and must not be sent in `url`.

The tool returns an asset ID and a temporary upload URL. PUT the complete file bytes to that URL as instructed by the tool, without an extra credential. Treat the signed URL as temporary/private; do not log it or store it in the publication record. Complete the transfer before its expiry (currently 30 minutes). Use a supported local byte-upload mechanism; do not claim that requesting the URL transferred the file.

If the upload returns `processing`, check `list_assets` with the actual asset ID/organization. Attach only an asset confirmed `ready`. Stop on a failed upload; preserve its error and the original local file. Reuse ready asset IDs from an existing post rather than uploading again. If media exceeds the supported size, retain the master and create a smaller delivery copy only when compatible with the request; record and recheck its new hash/quality. Do not create an arbitrary public hosting link as a workaround.

The local rendering process should have finished before network transfer. Keep all offline controls in its Python runtime unchanged; the agent's Buffer distribution tools perform the separate online operation.

## Create the requested post

Call `create_post` with the actual `channelId`, caption in `text`, and `assets: [{video: {id: ASSET_ID}}]`. `schedulingType` is required: choose `automatic` only for a supported automatic route, or `notification` for a requested/supported reminder workflow. If only reminders are possible, explain that manual completion is required rather than claiming automatic publishing.

Use the actual operation explicitly:

| Request | Settings |
| --- | --- |
| Save a draft | `saveToDraft: true`; no immediate publication or assumed release time |
| Add to existing queue | `saveToDraft: false`, `mode: "addToQueue"`; inspect actual channel slots |
| Schedule at a specific time | `saveToDraft: false`, `mode: "customScheduled"`, `dueAt` as an explicit ISO 8601 timestamp |
| Publish now | `saveToDraft: false`, `mode: "shareNow"`; only for an immediate-publication request |
| Share next | `mode: "shareNext"` only when explicitly intended; it changes queue priority |

Resolve the requested timezone against the channel/account settings. For explicit dates, use a real future timestamp with UTC offset; preserve the user's IANA timezone as well. Resolve ambiguous daylight-saving times when necessary. Do not invent optimal posting times or promise reach based on an untested generic schedule.

For AI-generated TikTok media, use the actual supported setting `metadata.tiktok.isAiGenerated` when applicable, plus an appropriate supported title. A local `publication.ai_generated_label` declaration does not itself toggle the platform setting. Check the service settings and current policy; a caption alone must not be claimed to set a platform disclosure. Use [production-and-platform.md](production-and-platform.md) for rights and delivery checks. Do not invent unsupported privacy, audio, thumbnail or collaboration arguments; inspect available controls and report an unfulfilled request accurately.

## PDF series, receipts and retries

Create one post per selected episode, preserving the intended episode sequence and spacing. Use a simple local publication plan listing the actual episode/revision/hash, account, caption, operation and time before submitting. Do not automatically publish every extracted episode or queue the entire series at one timestamp.

Store `buffer-publication.json` next to each episode/export, outside the canonical schema. Include actual organization/channel IDs, media SHA-256, post text or its hash, operation, timezone, requested timestamp, scheduling type, disclosure setting, returned asset/post IDs and the provider's actual status/time. Record intent before a create call and fill in confirmed IDs/results afterwards; do not label a local intent as a provider receipt. Do not store access tokens or signed upload URLs.

Before a rerun, compare the video revision/hash and posting settings with that record. If a post ID is known, read it with `get_post` before recreating anything. For an interrupted/timeout response without an ID, query `list_posts` using the relevant channel/date/status filters and inspect returned text/media/settings, following pagination as needed. Do not blindly retry `create_post`: the first request may have succeeded. Resume missing episodes only; ask about an unresolved ambiguous duplicate rather than posting again. Editing/deleting an existing post or changing its release requires the corresponding user request; never remove a publication automatically to reconcile local state.

Verify the saved content, channel, media, scheduling/disclosure settings and returned state. Report draft, queued/scheduled, reminder, sending, sent or error according to actual Buffer evidence. A successful scheduled creation is not a live-post confirmation. Provide actual Buffer/post links only when returned or verified. Keep publication states separate from local render/quality states.

Use `get_post`/`list_posts` with `includeMetrics: true` only if performance analysis was requested, respecting available permissions, plan/date range and freshness. Do not claim watch-time, retention, sales or monetization data that the connected channel did not return.
