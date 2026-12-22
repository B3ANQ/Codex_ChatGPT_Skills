# Direct runtime: setup, production, evidence

## Files and prerequisites

The skill contains actual Qwen PDF planning, Kokoro voice, Wan video, SD1.5 image generation, paragraph-caption and FFmpeg editing implementations. It does not contain model weights, a hidden cloud service, ComfyUI or editor automation. Require Python 3.10–3.13 for neural libraries (3.12 recommended); plan validation uses Python 3.9+. A first authorized setup downloads free dependencies/weights. Thereafter inference and editing use local files only.

Default cache: `<skill>/.runtime/`. Select another reusable local cache with `--runtime /absolute/local/cache` on setup and production. Keep caches/large outputs outside source control. Copying/updating the skill does not copy installed weights or ensure platform-compatible wheels. Installations are specific to the machine and interpreter; copied code alone is not a tested installation.

```sh
python3 <skill>/scripts/setup_local_models.py
python3 <skill>/scripts/setup_local_models.py --install --download voice
# PDF planning plus illustrated-video dependencies
python3 <skill>/scripts/setup_local_models.py --install --with-pdf --with-image
python3 <skill>/scripts/setup_local_models.py --download planner
python3 <skill>/scripts/setup_local_models.py --download image
# Optional moving-video stack and large Wan snapshot (hardware preflight first)
python3 <skill>/scripts/setup_local_models.py --install --with-video --download video
```

The installer preserves existing files, saves dependency versions, download receipts and observed SHA-256 values, and pins the resolved Wan commit. Weights, code and training-data obligations are separate; retain downloaded model cards and attribution references. A checksum records exact bytes, not an independent publisher signature.

For disconnected setup, prepare compatible Python wheels and model files beforehand. Use `--install --wheelhouse /path/to/wheels` to prevent PyPI access; place reviewed Kokoro files in `models/kokoro/` and a complete Wan Diffusers snapshot in `models/wan/` under the runtime. Do not mix ONNX voice-file formats from unrelated exporters or assume that a single transformer file constitutes a whole Wan pipeline.

## Audition and choose a real voice

```sh
<skill>/.runtime/venv/bin/python <skill>/scripts/speak.py --list-voices
<skill>/.runtime/venv/bin/python <skill>/scripts/speak.py --language fr-fr --text "Bonjour, voici une voix générée entièrement en local." --output-dir <new-audition-directory>
```

Use `--voice` for an actual listed voice, `--text-file` for an existing UTF-8 script, and `--runtime` for a separate cache. Auditions preserve prior output directories and write actual WAV measurements. They do not prove a human actor performed the text or automatically certify naturalness.

## Production commands

Run with the runtime's interpreter, so installed libraries are visible:

```sh
<skill>/.runtime/venv/bin/python <skill>/scripts/render_local.py <video.json>
<skill>/.runtime/venv/bin/python <skill>/scripts/render_local.py <video.json> --output-dir <new-output> --run
```

Without `--run`, report missing dependencies and do not render. `--footage-only` requires ready local visuals and bypasses Wan. Set `--device auto|cuda|mps|cpu`; CPU Wan also requires `--allow-cpu-video`. `image_motion` is explicitly declared by planned image assets with `still_motion`; SD1.5 generates PNGs, then FFmpeg applies a real camera zoom. Mac Wan preflight requires at least 32 GiB unified memory. The first GPU/MPS shot needs a real compatibility test; backend availability is not proof every operation works. `--speed` accepts only 0.9–1.1 and never replaces rewriting an overlong script.

Ready asset paths resolve relative to the source JSON, not the current shell or generated bundle. URLs are rejected. Ready narration is decoded/resampled locally to 24 kHz mono PCM; otherwise Kokoro synthesizes meaningful scene paragraphs in the chosen language/voice. `human_recording` requires actual supplied audio and never triggers neural substitution.

The production process disables Python IP sockets, DNS and common model downloads/telemetry before importing neural libraries. It passes `local_files_only=True` and safetensors settings to Wan and SD1.5. SD1.5 retains its safety checker and rejects overlong CLIP prompts instead of silently truncating them. FFmpeg reads local files/pipe protocols; no application/server connection is used. This is not a universal OS firewall for arbitrary native dependencies. For strict air-gapped operation, use appropriate machine/network isolation as well.

## Stages and timing

1. `voice`: actual audio per scene plus a master WAV and sample-count report.
2. `alignment`: copy the source plan, preserve or expand scene allocation to fit speech plus a small breathing gap, and reject totals outside 60–90 seconds. Update dependent frames/overlays and add actual ready narration assets.
3. `visuals`: reuse and measure local media, or generate Wan shots directly. Validate source coverage; loops require explicit plan playback. Record source dimensions/fps, seeds and hashes.
4. `assembly`: conform shots, create readable local text overlays, honor cuts/fades, concatenate and mix narration with any ready local music. Final delivery is 1080×1920/30 fps, H.264/AAC MP4.
5. `verification`: decode the complete video and audio, check actual frame count/size/rate and save previews at the beginning/middle/end. Keep perceptual and rights judgments pending until genuinely reviewed.

Paragraph caption start/end comes from actual synthesized/recorded segment sample counts. The whole paragraph is visible while spoken. This is not word-level forced alignment or karaoke timing. Long paragraphs may fail the text-fit check; rewrite or use a genuine local fine-alignment implementation before subdividing captions. No estimated word timestamps are relabeled as measured.

If no ready local music is supplied, output narration alone and record that omission explicitly. The skill does not generate music or fetch a soundtrack. Existing local music uses the declared gain/loop setting and ducking; processing targets do not establish measured final loudness or musical rights.

## Output, caching and failures

Use a new revision directory. Preserve the source JSON. Each stage writes to its own attempt directory. `pipeline-state.json` records actual completion, input/code/package/model/media identities and hashes of every stage file, including audio/clips used downstream. Unchanged intact stages are reused; failed attempts remain available and a new attempt is created on resume. A missing/modified completed artifact or changed input requires a new revision rather than overwriting prior work.

An exclusive run lock prevents two commands against the same output. After interruption, inspect the lock PID, stage state and logs before removing a stale lock. Do not start a second GPU run while the old one remains active.

Deliver the actual `assembly/attempt_NNN/video.mp4`, its receipt, the aligned JSON/SRT and the verification report/previews. `rendered_review_pending` means technical export/decode succeeded; it is not a guarantee of realistic acting, human expressiveness, factual claims, rights, brand continuity or marketing performance. Never change pending checks to passed without evidence.



## Optional Blender footage

For an explicit Blender request, use [blender-production.md](blender-production.md). `blender_video.py prepare` uses this same local voice/alignment implementation before the separate MCP authoring stage. `register` checks actual local Blender clips and saves a ready-footage plan; `render_local.py` then assembles it offline. Blender mode never falls back to missing Wan/SD1.5 generation. Ordinary direct-local calls and their offline safeguards remain unchanged.
