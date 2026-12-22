# TikTok production with Blender MCP

## Scope and preflight

This is an optional generation route for explicitly requested Blender animation/3D. The standard local model route remains available. Discover the actual MCP tools, inspect their schemas and obtain a successful read-only Blender scene/status response before authoring. Inspect a real viewport/preview, the active file, engine and versions. Do not equate server registration with a live connection or invent tool names.

One community provider is [MCP for Blender](https://github.com/ahujasid/mcp-for-blender), previously called `blender-mcp`. Its documented capabilities include scene inspection, executing Blender Python and observing previews. Follow the actual installed provider's current instructions; other compatible implementations are acceptable. Its optional image/video/model generation tools can call paid external services and are not the same as rendering the local Blender scene. Do not select those services implicitly.

Use a local authoring bridge by default. `external_network_allowed: false` still forbids external generation services; it is not permission to weaken Python's offline socket controls. The authoring session controls Blender separately. If an authorized Blender host is separate from the editing workspace, transfer the real files through an available authorized mechanism and verify their local availability. Do not expose the MCP socket to viewers or start a public file server to bypass transfer limits.

If tools, addon connection, render capabilities or file transfer are missing, report that exact blocker and retain the plan/prepared narration. No `.blend`, clip or finished video may be claimed from a planned job file. Creating/updating this skill does not install Blender or alter host MCP settings.

## JSON contract

Start from `assets/example-blender-75s.json`, a planned structural example, not existing media. Set `professional_production.generation_route` to `blender_mcp` and add `blender_production`:

- `mcp_server`: actual observed server identity, or null until known.
- `source_blend`: actual accessible editable source path, or null until saved/transferred.
- `render_engine`: `eevee` or `cycles`, selected against the installed version and measured render budget.
- `shots`: each contains a valid `scene_id`, intended `blender_scene` and `camera`, plus integer `frame_start` and inclusive `frame_end`.

The frame count `frame_end - frame_start + 1` must match the shot's video asset duration. Use one distinct visual asset per Blender shot. Existing ready footage can remain outside this list; all visuals must be ready before final offline assembly. Do not use still-motion/vector layers as replacements for declared Blender animation. Global delivery stays 1080×1920, 30 fps and 60–90 seconds.

Keep `blender_connection` and `blender_render` quality checks pending until actual observed execution/review supports passing them. Metadata and local file hashes cannot independently prove MCP provenance. `verified` also needs the actual server/source path and all existing voice, rights, PDF-fidelity and video-quality checks.

## 1. Prepare measured speech before authoring shots

Run in the existing core/voice runtime, using already supplied audio or the established local Kokoro setup:

```sh
<skill>/.runtime/venv/bin/python <skill>/scripts/blender_video.py prepare video.json --output-dir TikTok_Videos/my-video/v002/blender-prepared
```

This offline command reuses/synthesizes paragraph narration, measures sample counts, aligns the scene timeline and captions, then writes:

- `alignment/aligned-video.json`: the plan to use for Blender production and registration.
- `voice/`: actual narration files/report, with naturalness still pending review.
- `blender-shots.json`: frame-accurate authoring requests and suggested export paths, not completed renders.
- `blender-adapter-receipt.json`: input/output identities for safe reuse.

If actual speech expands a scene, the pending clip duration and Blender end frame expand together. Overlong narration is rejected instead of cutting speech. Existing ready visual clips are never relabeled as longer than their actual declared source; if they cannot cover the aligned timeline, revise/re-render within a new revision. Captions remain measured paragraph timing, not word alignment.

## 2. Create and render through the actual MCP

Save a recoverable `.blend` revision before modifying valuable work. Use project-owned scene/collection/object names, preserve unrelated content and reuse owned items on rerun. Do not clear the scene or reset Blender to factory defaults.

Build the story's subject/environment, geometry, materials and lighting. Animate objects/characters and cameras only to the actual skill/asset capacity. Keep coherent states across cuts and expose the payoff clearly. For PDF adaptations, render illustrations of supported claims; do not make a synthetic scene look like documentary evidence of a source event.

Use low-cost previews to inspect the vertical camera crop, safe areas, object/character readability, key animation frames and transitions. Review preview images rather than relying on a successful script message. Apply the aligned shot ranges and 30 fps to the actual Blender scene; Blender's end frame is inclusive. Use the installed engine's actual supported names/settings, not a hardcoded API assumption.

Render the final shot natively at 1080×1920. A recoverable image sequence is suitable for long renders; encode it locally to a clip at 30 fps before registration. If encoding a sequence, preserve its real frame order/start index, reject missing frames and inspect the resulting video. Do not pass an image sequence or low-resolution preview off as the final MP4 shot. Rendered footage can be silent; the established narration/music mix is added later. Save the editable source and verify the actual camera/frame/export result through available tools.

Record observed server identity and real render evidence in the aligned plan only after they exist. Keep source and media rights/perceptual checks separate from technical rendering success.

## 3. Register actual local Blender clips

Create a strict JSON mapping of Blender scene IDs to actual clip paths. Paths resolve relative to the mapping file, not the current shell. Example structure (replace with real produced files):

```json
{"scene_01": "shots/scene_01.mp4", "scene_02": "shots/scene_02.mp4"}
```

The map must cover exactly the plan's Blender shot list. Then run:

```sh
<skill>/.runtime/venv/bin/python <skill>/scripts/blender_video.py register TikTok_Videos/my-video/v002/blender-prepared/alignment/aligned-video.json --clips clips.json --source-blend /actual/source.blend --output-dir TikTok_Videos/my-video/v002/blender-ready
```

Registration requires the measured narration plan, existing nonempty source `.blend` file, and actual local clips. It fully decodes clips and verifies vertical size, fps and exact frame count. Only then does it write a revised `video.json` with those assets ready, absolute media paths and a clip report. It leaves canonical production at `planned`, final media unset and quality checks unchanged. It hashes the source `.blend` but does not open/certify its contents or prove how a clip was created.

## 4. Assemble and review locally

```sh
<skill>/.runtime/venv/bin/python <skill>/scripts/render_local.py TikTok_Videos/my-video/v002/blender-ready/video.json --footage-only --output-dir TikTok_Videos/my-video/v002/production --run
```

Blender mode enforces ready footage even if `--footage-only` is omitted: a missing shot blocks assembly and never triggers Wan/SD1.5. Ready narration is reused, captions/overlays and licensed music are handled as before, and the final MP4 is encoded/decoded locally. No authoring socket is opened by this process.

Review actual 3D motion, lighting, clipping/flicker, framing, continuity, caption safe areas, pronunciation, sound mix and source fidelity. Missing rigs, animation quality or lip-sync are not solved merely by choosing Blender. Keep judgments pending until performed. Deliver source/aligned JSON, `.blend`, actual clips, MP4, SRT and receipts/review records appropriate to the request. Buffer drafts/scheduling/publication remain separate requested operations.

## PDF series, reruns and limits

The PDF planner accepts `--visual-mode blender_mcp`, preserving exact source citations and generating the optional shot contract per episode. Generate plans without `--render`; the offline planner cannot invoke the session's MCP tools. The agent then executes this workflow per episode, preserving series order and continuity. `--render` with Blender is rejected explicitly instead of pretending an offline CLI rendered it.

Both bridge commands recognize matching intact outputs and reuse them. Changed inputs/code/schema/media/model identities or edited completed outputs need a new output revision. Failed partial directories remain preserved; inspect them rather than clearing them automatically. Existing local-model, illustrated, vector-prototype and Buffer routes are not replaced.

The bridge requires the existing Python/core/voice dependencies; it does not need Wan for Blender shots. These checks cover files, timing and adapter behavior, not a live Blender installation. Validate live MCP rendering separately when a connection is actually available.
