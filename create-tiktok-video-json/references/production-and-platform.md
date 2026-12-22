# Production adapters and TikTok delivery

## Default professional local production

Use [local-professional-production.md](local-professional-production.md) for realistic media, natural local speech, alignment, assembly and quality review. Generation must remain local: no cloud video, TTS, ASR or source-media uploads for inference. The pipeline needs actual configured local engines and model files. The older vector engine remains an explicit draft option only. Do not silently substitute it when prerequisites are missing. Requested distribution through [Buffer](buffer-publishing.md) is a separate online step that uploads only the selected final media and post content.

## Canonical plan versus a local engine workflow

The bundled JSON is an intermediate production specification. It is not a universal API accepted by video generators. Read the installed local engine/editor’s current official documentation and actual input schema before building the adapter. Do not invoke an online provider while the local-only preference applies. Record the chosen provider/model and mapping; preserve the canonical plan so switching tools does not destroy the story.

Map visual prompts, reference inputs, supported aspect ratios, clip duration choices, output fps/resolution, TTS parameters and editor tracks separately. Never invent API field names, generation limits, prices or available account access. Check capability/version limits before requesting production.

Generate clips within supported limits; split/re-time the plan when required while keeping the final 60–90 second duration. A 75-second film may use many shorter generated clips. Register actual outputs and conformed durations; do not merely rename a shorter clip as a longer one. Use intentional looping only when suitable for the scene.

Voice generation, transcription/alignment, music and montage can use different tools. Keep their credentials outside the JSON. Do not mark an adapter verified until an actual compatible path was exercised and evidence exists. For JSON-only work without a configured local engine, leave it unconfigured. For a requested local video, configure real installed adapters and continue through export; missing prerequisites block the dependent step.

## Requested production

Generating a plan requires no paid video/TTS account. Generating local assets consumes compute and storage; respect the configured local models and limits. Cloud generation and credits are outside the selected local-only route. Do not launch paid generations, regenerate approved clips or publish merely because the skill is being created.

When actual production is requested, inspect existing assets first, generate only missing approved components, measure speech, align subtitles and assemble at the declared timebase. Use a renderer/editor that actually understands the mapped contract. Inspect playback, crop, timing, visual continuity, speech/music balance and captions on the complete export.

Use media tools such as `ffprobe`, where available, to measure actual exported duration/frame rate/codec/size; inspect the content as well. A plausible filename or manually entered metadata is not media verification. Keep unexecuted checks pending when the generation/render environment is unavailable.

## TikTok checks

The skill defaults to a vertical 1080×1920, 30 fps MP4/H.264/AAC production target. Before an actual upload, verify the current requirements for the user's posting channel/account. Do not import an ad placement's duration or safe-zone rule as a universal organic-post requirement.

Preview essential text against the relevant UI: caption length, account name, right-side actions and other overlays affect usable space. The example's pixel margins and caption style are design starting points and must be checked in the actual preview; they are not an official fixed TikTok safe zone.

TikTok requires labeling certain realistic AI-generated media and encourages disclosure of AI-generated/significantly edited content. This contract conservatively plans an AI label for these videos. Check current policy and apply the actual posting setting when publishing; a field in a local JSON file does not set TikTok's label. Do not remove provenance or invent publication evidence.

Use original or appropriately licensed music and assets. Check permissions for any real person's likeness/voice and avoid presenting fabricated speech/events as genuine. A provider output is not automatically licensed for every commercial use. Record unresolved rights in the plan rather than declaring them cleared.

Publication is a separate authorized operation. Do not upload drafts, post, schedule or send videos to others without the appropriate request. A 60-second length alone does not establish program eligibility or likely earnings.

For requested TikTok drafts, queueing, scheduling or publication, use the connected [Buffer plugin](plugin://buffer@openai-curated-remote) following [buffer-publishing.md](buffer-publishing.md). Preserve local generation, verify actual upload/post status and retain real IDs to prevent duplicates. Buffer support in the skill alone does not authorize a live post or prove that a connected channel can publish automatically.

## Primary references

- [TikTok AI-generated content guidance](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content)
- [TikTok Content Posting API media transfer](https://developers.tiktok.com/doc/content-posting-api-media-transfer-guide)
- [TikTok creative guidance — advertising context](https://ads.tiktok.com/help/article/creative-best-practices)

Consult current official provider documentation when a production tool is selected; do not rely on a frozen list of model capabilities in this skill.
