# Entirely local professional production

## Scope and first-run readiness

The bundled orchestrator automates **configured local programs**. It does not contain video/TTS model weights, a CAD-like generative engine, an aligner or a universal ComfyUI workflow. No external video/voice API, media upload or model download is implemented. An unconfigured template intentionally reports missing stages rather than producing a misleading prototype.

Inspect existing engines, model paths, architecture, compatible GPU backend, memory/disk and local editing tools. Use official documentation for the installed versions. A workflow supporting a CUDA checkpoint does not automatically support Apple Silicon; validate an actual shot and voice excerpt on the machine before scheduling all scenes. Do not assume a speed, GPU capacity or 1080p generation ability from a model name. Upscaled lower-resolution media must remain described as upscaled.

Possible local components include a real local ComfyUI video workflow compatible with the machine, a neural TTS engine such as an already installed Kokoro-compatible runtime, local forced alignment/ASR, and FFmpeg or an existing local editor pipeline. These are examples, not mandatory installs or guaranteed French voice quality. Check model/voice licenses and actually audition the selected language and performance. A supplied human recording can replace TTS, but cannot be manufactured automatically as a real human performance.

Reuse an existing working installation. For missing components, report exactly what is absent and prepare the independent creative work. If setup is requested, propose compatible components, source/license, download/storage needs and a short local trial. Do not silently download multi-gigabyte weights, use a remote inference fallback, upload references or lower the target quality.

## Configure the five real stages once

Adapt `assets/local-pipeline.example.json` in the project. Each stage has `stage_id`, prior `depends_on`, an argv list (never a shell command string), `required_files` and relative expected `outputs`. Keep `external_network_allowed: false`. List adapter scripts, workflow JSON, model weights and other behavior-defining files in `required_files`; their hashes invalidate stale checkpoints.

| Stage | Required real behavior and outputs |
| --- | --- |
| `voice` | Generate/reuse one coherent natural narration from `narration.txt`, with actual duration, sample format, model/voice/source and pronunciation notes. Output `narration.wav`, `voice-report.json`. Do not use the system voice as a silent fallback. |
| `alignment` | Align the known script to actual speech locally, produce `captions.srt` and a validated `aligned-video.json`, recording real cue/scene timings. Do not label estimated cue times aligned. |
| `visuals` | Read scene jobs and the aligned plan; generate locally or reuse actual clips. Record each scene's existing file, measured duration/fps/dimensions, source and selected take in `media-manifest.json`. Fit measured narration, preserve product/character continuity and keep prompts/checkpoints reproducible. |
| `assembly` | Read actual media, voice and aligned plan; trim, frame, conform, add legible captions/overlays, music and ambience locally. Output actual `video.mp4` and measured `render-receipt.json`. Honor source duration and explicit loops; reject missing media or cut-off speech. |
| `verification` | Probe/decode the final MP4, inspect sampled frames/full transitions, speech intelligibility/sync, caption readability and creative gates. Write truthful `quality-report.json` with passed/failed/pending checks and evidence. A file's existence is not proof of quality. |

The first run's bundle contains source `video.json`, continuous `narration.txt`, `visual-jobs.json` and pending `quality-review.json`. The bundle is immutable input, not a generated-media registry. New timing goes into stage outputs. Revalidate `aligned-video.json`, keeping total 1800–2700 frames and no gaps. Generate/trim actual footage to cover its durations; never change measured speech to hide an overrun.

Allowed argv placeholders are `{bundle}`, `{output}`, `{project}` and `{stage_voice}` / `{stage_visuals}` / `{stage_alignment}` / `{stage_assembly}` for declared dependencies. Paths resolve to actual directories and are passed as single arguments, without shell interpolation. Relative required-file paths resolve from the config directory.

For example, **only after the project has a real compatible adapter**, a voice argv could be `["python3", "{project}/local_video/voice_adapter.py", "--text", "{bundle}/narration.txt", "--output-dir", "{output}"]`. This adapter is not bundled or assumed to exist. The agent should create/adapt it against the installed engine's actual CLI/API during integration, test it and record its files/model versions. Do not ask the user to hand-edit a workflow for every video.

## Run and resume

```sh
python3 <skill>/scripts/validate_video.py <video.json> --require-professional --json
python3 <skill>/scripts/run_local_pipeline.py <video.json> --config <project-local-pipeline.json>
python3 <skill>/scripts/run_local_pipeline.py <video.json> --config <project-local-pipeline.json> --output-dir <new-revision>/production --run
```

Without `--run`, report readiness and do not write bundles or generate media. A template with null commands is not ready. With `--run`, run stages sequentially, log actual execution, and require nonempty expected files inside each attempt directory. Preserve every failed attempt. Reuse intact completed stages on an unchanged rerun; retry missing/failed stages in a new attempt. Edited source, config, required files or the orchestrator need a new revision. Edited completed/bundle files are rejected. Do not run two jobs against the same output directory; an exclusive lock prevents concurrent orchestration. After an interrupted process, inspect the PID/log and remove a stale lock only when no run remains active.

The orchestrator sets common model-cache offline and telemetry-disable environment hints and refuses direct external HTTP(S) URLs in command arguments. It allows numeric loopback endpoints for local services. This **is not a network sandbox**: review trusted local adapters and workflow nodes, disable cloud nodes/telemetry, use local weight paths and exercise offline-only settings. If strict air-gapped operation is required, use an appropriate OS/network isolation mechanism; environment variables alone cannot guarantee that arbitrary third-party code stays offline.

A successful process/checkpoint means expected files were emitted, not that creative quality passed. The returned status is `stages_completed_review_pending`. Inspect actual outputs and the report before advancing production to `verified`. No scheduled/background service is installed by copying the skill; long generation runs require a live local worker/session. Report an interrupted/unavailable worker honestly and resume from checkpoints.

## Natural voice and sound direction

Choose language/accent, vocal character and intended emotion from the brief. Write for spoken delivery with varied sentence lengths, purposeful emphasis and pauses. Generate coherent thoughts/paragraphs, not one disconnected TTS call per caption. Do not put unsupported performance instructions into text that the engine will pronounce verbatim. Keep performance cues separate unless the actual model supports them.

Measure the result. Rewrite overlong passages and redistribute scene time before using unnatural speed changes; preserve 60–90 seconds. Check the first phrase, names/numbers, joins, endings and every emotional turn. Neural TTS is not automatically expressive or free of artifacts. Naturalness requires an actual audition; ASR accuracy alone cannot establish it.

Use original/licensed local music and meaningful ambience; avoid the legacy sine-chord bed as an assumed professional soundtrack. Set a speech-first mix, fades and ducking where supported, measure actual peaks/loudness and listen for masking. Document any chosen loudness target as a house delivery choice, not a TikTok universal requirement. Use no music when it serves the brief better.

## Picture and creative review

Inspect first/middle/last frames plus moving transitions and important actions. Reject changing faces/products, deformed hands, drifting props, plastic textures, impossible object motion, flicker, incoherent before/after states, unreadable logos and irrelevant stock-like filler. Crop deliberately; do not silently cut off a product or important action to force 9:16.

Check a full export, not just individual clips. Listen for narrative pace, tonal consistency and words covered by music. Read captions at normal speed and verify they match actual speech. Confirm the hook's specific promise is delivered on screen and that the CTA matches the goal. Professional means intentional, credible and clear; it can retain a natural native-to-platform appearance.

For each quality check record `passed`, `failed` or `pending`, evidence location and corrective action. Do not invent a naturalness score, retention estimate or perfect quality from file metadata. Fix only failed assets and keep prior takes; stop at the profile's review-pass limit with explicit remaining issues. The runner does not itself implement a perceptual judge or automatically guarantee professional output.

## Primary implementation references

- [ComfyUI official API example](https://github.com/Comfy-Org/ComfyUI/blob/master/script_examples/websockets_api_example.py): local queue/history pattern; use the installed workflow's actual API export, node IDs and output types, not invented universal payload fields.
- [LTX-Video official repository](https://github.com/Lightricks/LTX-Video): model/runtime requirements; verify support for the exact checkpoint/backend installed.
- [Kokoro model card](https://huggingface.co/hexgrad/Kokoro-82M) and [voice/language inventory](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md): example local neural speech resources, not a guarantee of acting quality in every language.
