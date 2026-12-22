# JSON production contract

## Files and timebase

`assets/video.schema.json` defines version 1.0 of the canonical provider-independent contract. `assets/example-75s.json` is a complete fictional 75-second plan, not generated media. Copy its structure and replace all creative content for a new brief.

Use strict UTF-8 JSON, one object, unique object keys, no comments/trailing commas/non-finite numbers. Fields listed in each object’s `required` array are mandatory and unknown fields are rejected. The local-render extensions below are optional, so older plans remain valid. Use null for intentionally unavailable optional values, not invented URLs. Empty lists are valid only where the schema permits them.

At 30 fps, 60/75/90 seconds are 1800/2250/2700 frames. All timings and source durations use this output timebase. Caption/overlay intervals are `[start_frame, end_frame)` in absolute timeline coordinates. Scene intervals must cover the entire video exactly once. Transition time is already inside each scene; no added tail or crossfade overlap is implied.

## Top-level fields

| Field | Role |
| --- | --- |
| `schema_version`, `video_id`, `revision` | Contract version, stable video identity and distinct revision |
| `title`, `language`, `brief` | Intent, audience, tone, content language and fiction status |
| `format` | Vertical size, 30 fps, complete timeline length and target encoders/container |
| `creative` | Style/character bible, continuity, voice direction, music, caption style and preview-dependent safe margins |
| `provider` | Selected provider/model or null; declared adapter state and remaining mapping notes |
| `assets` | Registry of visual/audio sources with unique IDs, prompts, planned/ready state, durations and rights |
| `scenes` | Ordered montage, visuals, narration, captions, overlays and in-scene transitions |
| `publication` | Proposed post caption/hashtags, disclosure state, rights notes and factual sources |
| `professional_production` (optional) | Professional creative brief, local-only automation, natural voice, hook variants, retention, CTA and evaluation hypothesis |
| `local_render` (optional) | Local engine, speech choice and music mode |
| `production` | Actual current stage, rendered media reference, measured duration and evidence checks |

## Assets and dependencies

Use `generated`, `user_supplied`, or `licensed` to identify provenance. `generation_prompt` describes generation for AI assets and identifies the supplied/licensed material for other assets. A prompt/description is not proof of rights or existing media.

For video/audio, `duration_frames` is the requested duration while planned and measured conformed duration while ready. Images have null duration. Normalize source metadata to the output timebase; do not treat source frame counts at a different fps as if they were already 30 fps. Actual conforming should preserve intended playback speed unless a deliberate retime is part of the edit.

`reference_ids` must resolve to registry entries and must not form cycles. They represent generation/continuity references, not private file credentials. For visual continuity, an initial approved shot or separate reference image can anchor later generation. No reference is available for use until it actually exists in the generation environment.

`ready` requires an actual `location` known to the production tool; the local validator does not open it. Never place API keys or secrets in a URI. A planned location is null. A generated asset's rights remain `needs_clearance` until the applicable tool/license and intended use have been checked.

## Scenes, speech and captions

Each scene references an image/video asset. `normal` playback must fit the source after `trim_start_frame`. Still images use `still_motion` and zero trim. Looping must be explicit and visually appropriate, not a way to conceal insufficient content. Use `camera_and_motion` and `continuity_notes` to describe the actual edit/generation intent.

Narration text can be empty for an intentional silent scene, with zero estimated duration and no audio reference. Spoken text needs a positive time estimate fitting its scene and timed captions. `audio_asset_id` stays null until real narration exists. Once audio is measured/aligned, register the audio asset and associate it with the scene.

Captions transcribe the narration accurately; overlays add separate emphasis. Do not write long paragraphs into tiny caption intervals. Use short readable chunks, suitable contrast/backing and enough reading time. The validator checks cue ordering/range, not transcription accuracy, pronunciation, line wrapping or speech alignment.

A cut/match cut has zero transition duration. A fade to black must fit inside the scene and consumes its final frames. Other transitions require an explicit contract/adapter change rather than undocumented extra keys.

## Provider and production state

`not_configured` is correct when no generator/editor has been chosen. `configured` means an actual name/model and mapping exist. `verified` also needs a passed `provider_adapter` production check with evidence. A valid canonical JSON plan is not automatically a payload accepted by any vendor API.

| Stage | Required meaning |
| --- | --- |
| `planned` | Creative/timing plan; assets may be missing; no actual render claims |
| `assets_ready` | Every registered asset exists and spoken narration has actual audio; render not yet claimed |
| `rendered` | Actual output reference and measured output duration are recorded; content checks may still be pending |
| `verified` | Render checked for duration, visuals, audio synchronization, caption legibility and rights, with evidence |

Always include the check names `duration`, `visual_quality`, `audio_sync`, `caption_legibility` and `rights`, initially pending. A passed check needs nonempty evidence. Keep `actual_duration_frames` null before rendering; once measured, it must match the intended timeline and be 1800–2700. If measurement disagrees, fix the montage or revise the plan within the permitted range. Do not rewrite the measurement to hide the discrepancy.

The local validator is a dependency-free implementation of only the schema keywords used by this bundled schema, plus project-specific semantic checks. It fails on new unsupported schema keywords. It does not retrieve assets, call providers, inspect licenses or probe MP4 files. External full JSON Schema tools can validate structure but do not replace the timeline/production semantic checks.

## Local-render extensions

Use `assets/example-local-75s.json` as the executable structure. Optional `local_render` must contain `engine: "macos_native"`, `voice_enabled` (boolean), `voice_name` (string or null), and `music_mode` (`synthesized`, `existing`, `none`). The engine identifies the macOS drawing pipeline; encoding may use the software backend.

Optional `scene.local_visual` contains `background` (`#RRGGBB`) and a `layers` array. Every layer requires `type` (`rect`, `ellipse`, `line`, `triangle`, `text`), `x`, `y`, `width`, `height`, `fill`. Coordinates are pixels from the top left of the 1080×1920 canvas; layers paint in list order. Optional properties: `text`, `font_size`, `radius`, `stroke_width`, `rotation` in degrees, `opacity`, and `motion`. Motion contains any of `dx`, `dy`, `scale`, `rotation`, `opacity`; interpolation is smoothstep from initial state to endpoint over the scene. Motion opacity multiplies initial opacity. Line layers run from their top-left to bottom-right corner; their stroke width defaults to four pixels and can be set with `stroke_width`. Text needs a nonempty string. Prefer a small number of clear shapes to hundreds of tiny details.

These layers take precedence over the scene's planned visual asset during local rendering. Keep the asset registry as the original creative plan; do not invent standalone generated clip locations. Without layers, only a ready local image is currently supported, with a slow center zoom. Planned clips and ready video assets require another implemented adapter.

The renderer writes `input.json` unchanged, a prepared `job.json`, actual `video.mp4`, previews and `render-receipt.json`. Generated cue audio and the mixed soundtrack are intermediates. The receipt records measured output, hashes, voice choice and pending checks separately from the canonical plan. It does not mark ungenerated registry assets ready or claim manual caption alignment. To advance the canonical plan to `verified`, reconcile actual assets and timing and supply all required review evidence.

## Professional production profile

New professional plans must include `professional_production`; older v1 plans can omit it. Run `validate_video.py --require-professional` to enforce its presence. `assets/example-professional-75s.json` demonstrates the complete structure, with no generated media or aligned speech claims.

Choose `content_style` from playful, commercial, humorous, educational, storytelling or mixed and `visual_mode` from photorealistic, real_footage or stylized. The selected production route is `local` by default, or `blender_mcp` for the optional explicit Blender authoring workflow; `external_network_allowed` is false, `auto_render` true and `allow_quality_downgrade` false. Voice source is natural_neural_tts or human_recording, with actual local provider/model/voice references when configured. Null references mean unconfigured, not a fictional working model.

Provide at least three unique `hook_variants`, the `selected_hook_id`, a promise and a `payoff_scene_id`. Opening narration must start with the selected spoken hook; payoff must reference a payoff scene. `retention_beats` must reference distinct scenes in timeline order. The declared CTA must occur in the referenced narration/overlay, or all CTA text/scene values must be null for action none. Commercial profiles require one relevant CTA. A measurement hypothesis is prospective, never an analytics result. `max_quality_passes` limits review iterations; it does not prove that the runner implements perceptual judgment.

Realistic profiles reject vector `local_visual` layers and disabled voice; the prototype launcher rejects professional profiles entirely. Add pending production checks `voice_naturalness`, `visual_realism`, `hook_payoff` and `brand_and_claims`. They need passed statuses and evidence before a professional plan may be declared verified. Existing checks for duration, visuals, synchronization, caption readability and rights remain required.

The validator checks these references/declarations, not content quality, local tool readiness, factual credibility, human performance or social engagement. The local orchestrator checkpoints files and leaves perceptual review pending. Neither one can turn an ungenerated plan into a finished professional video by changing status fields.


## Optional Blender MCP production

`professional_production.generation_route: "blender_mcp"` requires the optional `blender_production` object; the object is rejected under another route. It specifies nullable actual `mcp_server` / `source_blend`, `render_engine` (`cycles` or `eevee`) and a nonempty `shots` list. Each shot requires a unique existing `scene_id`, intended scene/camera names, and inclusive positive frame bounds matching its video asset duration. Blender shots need distinct video assets; vector/still substitutes are rejected.

Add pending `blender_connection` and `blender_render` checks. A verified plan requires both passed with evidence and actual source/server references; JSON validation does not certify their truth. The optional fields do not invalidate old plans. `source_document.visual_mode` also accepts `blender_mcp` for grounded PDF series.

Read [blender-production.md](blender-production.md) for measured speech preparation, actual session MCP authoring, clip registration and offline assembly. The adapter does not weaken offline controls or independently prove that media originated in Blender. Production remains planned after clip registration until final assembly and required review are actually completed.
