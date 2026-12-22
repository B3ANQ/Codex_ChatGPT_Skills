# Local prototype JSON → MP4 rendering

Use this legacy route only for an explicitly requested vector or still-image prototype. The professional realistic/natural-voice default uses [local-professional-production.md](local-professional-production.md). The prototype launcher rejects a professional profile to prevent an accidental downgrade.

## Scope and requirements

Use this path to produce an actual 60–90 second vertical video without an online generator, API key, account or manual editing application. The agent writes the story and declarative visuals in JSON; the bundled scripts draw and animate those visuals, add captions/overlays, mix audio and export MP4. This is procedural animation or a montage of supplied local images, not a local photorealistic diffusion model. Do not promise arbitrary cinematic prompts will become realistic moving footage.

Require macOS, Python 3.9+ and Swift command-line tools (`swiftc`). Drawing uses AppKit/CoreGraphics. Encoding supports two local backends:

| Backend | Requirements and limits |
| --- | --- |
| `native` | Accessible macOS AVFoundation H.264/AAC encoding and export services. Sandboxed environments can block these services; a detected API is not proof of working encoding. |
| `software` | Already installed FFmpeg 8 shared libraries: libavutil major 60, libavcodec major 62, libswscale, with `libx264` and AAC encoders. Compatible dependent libraries must also be present. Versions are guarded; other ABI versions are unsupported. |
| `auto` | Select the detected software runtime first, otherwise try native. A failed runtime produces an explicit error, never a fake completed receipt. |

The software route needs no `ffmpeg` executable. It uses local shared libraries through Python; those libraries are not bundled, downloaded or redistributed by this skill. Discovery checks `--codec-library-dir`, `CREATOR_LIBAV_DIR`, `<skill>/.runtime/lib`, `/opt/homebrew/lib`, then an existing `/Applications/OBS.app/Contents/Frameworks`. The latter is only a possible source of already installed compatible libraries; no OBS UI is opened. Do not install an application just to obtain them. Runtime availability, architecture and licensing are the responsibility of the local installation. Missing tools must be identified precisely; do not claim a fully standalone package with zero dependencies.

Use installed macOS voices for optional local speech, or ready local PCM WAV narration. Do not automatically download voices, models, packages or codecs. Windows/Linux support JSON planning and validation only; this renderer is macOS-specific.

## Commands and inputs

```sh
python3 <skill>/scripts/render_video.py --doctor
python3 <skill>/scripts/validate_video.py <video.json> --json
python3 <skill>/scripts/render_video.py <video.json> --output-dir <new-directory>
```

The doctor reports discovery, not a successful codec or speech trial. The actual render checks executable capabilities. For a first local example, use `assets/example-local-75s.json`; it is ready to draw but speech still depends on the system voice service. Use `--no-voice` only for an explicitly requested caption-led video. Use `--voice-name <installed-name>`, `--music synthesized|existing|none`, `--backend auto|software|native` and `--codec-library-dir <directory>` as needed. These options override the JSON's local settings for that run and are recorded in the input digest.

Declare scene visuals using `local_visual` (see [json-contract.md](json-contract.md)). Alternatively use a ready image asset with an existing local path; relative paths resolve from the input JSON directory. Ready video clips and free-text visual prompts alone are unsupported by this renderer. It refuses missing inputs rather than using blank placeholders. It never fetches remote media.

Keep text within the safe margins and preview it. Use concise text layers and caption chunks; the renderer wraps and shrinks text, which does not guarantee readability. Layer motion is local to each scene; continuity must be authored across scenes.

## Narration and music

Speech is enabled by default unless the JSON explicitly sets `voice_enabled: false` or an authorized run uses `--no-voice`. With no local narration asset, macOS synthesizes each caption cue and places it at its absolute timeline start. Caption text must transcribe narration exactly (case/punctuation normalized). The synthesizer retries at a faster rate if a cue is too short, then fails explicitly if it still cannot fit. Review pronunciation and pacing; this is cue-based timing, not word-level forced alignment or voice cloning.

For supplied narration, reference an actual ready audio asset in `voiceover.audio_asset_id` and provide its local path. Audio must be 16-bit mono/stereo PCM WAV and fit inside its scene. It begins at that scene's start; subtitles retain their declared times and require a synchronization review. Do not substitute arbitrary audio for narration or declare it aligned without checking.

If system speech is blocked, retain the incomplete diagnostics, explain the missing capability, and use a local narration file or obtain the user's choice of a caption-led render. Do not silently drop requested speech. No network TTS fallback is performed.

`synthesized` creates a simple original instrumental chord bed locally; it does not imitate an artist or generate a studio soundtrack. `existing` requires a local 16-bit PCM WAV music asset and respects the explicit looping setting; `none` creates no musical bed. The software mix is mono at 44.1 kHz, uses the declared music gain and limits peaks before AAC encoding. It does not measure broadcast loudness, implement sidechain ducking or guarantee listening quality. Review voice/music balance and edit the gain if necessary.

## Output, reruns and evidence

Keep output outside application source. Default: `TikTok_Videos/<video_id>/vNNN/render/`. The directory must be new unless it holds a completed matching export. A failure leaves diagnostics in place and requires a new output directory; do not delete the user's work to rerun.

| File | Meaning |
| --- | --- |
| `input.json` | Unchanged canonical input, retaining its original production declarations |
| `job.json` | Prepared local job with resolved local paths and audio cue entries; not a public provider payload |
| `video.mp4` | Actual H.264 export, with AAC audio when enabled/produced |
| `soundtrack.wav`, speech cue files | Local audio intermediates when produced |
| `receipt.json` | Engine measurements |
| `render-receipt.json` | Successful run evidence, source/input/media hashes, voice selection, measured duration and pending reviews |
| `preview_1.png`–`preview_3.png` | Export-derived samples; software backend decodes the final MP4 to obtain them |

The software verification decodes every exported H.264 frame and AAC packet, checks the frame count and reports dimensions, frame rate, duration and nonzero audio peaks. Native output measurements come from AVFoundation; content inspection is still required. Require exact planned video duration and 1080×1920 output. Never treat a JSON validator or receipt alone as evidence of acceptable content.

A successful receipt uses `production_stage: rendered` and leaves visual quality, audio synchronization, caption legibility and rights pending. Inspect previews and listen/watch before recording those checks as passed. Do not set the canonical plan to `verified` while its registry and narration evidence remain incomplete. The source JSON remains a reusable plan, separate from the render receipt.

A rerun reuses a completed export only when the input, options, renderer source files and local media content hashes match and the MP4 hash is intact. Changed or partial work is preserved and rejected for that output path. Create a new revision to make changes. No publication occurs.
