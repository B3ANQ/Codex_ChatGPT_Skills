# Free local models and licensing boundaries

| Component | Included integration | License and important limits |
| --- | --- | --- |
| Kokoro v1.0 / kokoro-onnx 0.6.1 | Direct Python CPU speech synthesis with explicit local ONNX/voice paths | Model card: Apache-2.0; wrapper: MIT. Approximately 326 MB model + 28 MB voice bundle. Keep the model card, license and voice provenance/attributions. Naturalness requires an actual audition. |
| Wan 2.1 T2V 1.3B Diffusers | Direct Python text-to-video inference from a local safetensors snapshot | Apache-2.0 model card; not the same license as every newer Wan/LTX checkpoint. Whole snapshot includes large text encoders/VAEs, not only the 1.3B transformer. Inspect actual repository size and hardware before setup. |
| Qwen3-4B-GGUF Q4_K_M | Direct local JSON planning via llama-cpp-python; no model server | Apache-2.0 weights; roughly 2.5 GB quantized file. Context, KV cache and working memory are additional. |
| Stable Diffusion 1.5 | Direct Diffusers text-to-image, 512×768 stills with explicit camera zoom | CreativeML OpenRAIL-M weights, free with use restrictions; this is an open-weight model, not an unrestricted OSI open-source license. FP16 pipeline including safety checker is about 2.74 GB. Review faces and prompt capacity. |
| FFmpeg / imageio-ffmpeg | Direct local child process for conforming, caption composition, mixing, H.264/AAC and decode | FFmpeg is LGPL/GPL depending on build/options, especially libx264. Preserve applicable notices if redistributing binaries; do not label the complete dependency stack MIT. No GUI/editor connection or media API is used. |
| Pillow, NumPy, ONNX Runtime, phonemizer/eSpeak dependencies | Local image/text/audio processing and neural execution | Each dependency keeps its own license. A free engine does not make every asset/voice universally cleared. |

Default voices: French `ff_siwis`, American English `af_heart`, British English `bf_isabella`, Spanish `ef_dora`, Italian `if_sara`, Brazilian Portuguese `pf_dora`. Set `professional_production.voice.voice_id` to another actual voice in the downloaded bundle. English male voices such as `am_michael` exist; do not invent a French male Kokoro voice. Voice/language inventory and quality vary. The French voice has SIWIS attribution/provenance in the upstream inventory; retain it and review use-specific rights rather than treating every voice as public domain.

Kokoro is neural speech, not a real actor or a clone of a requested person. This adapter does not implement voice cloning. Another installed voice/model needs its own real adapter, language compatibility, consent/provenance where applicable and inference test.

Wan runs short shots, then the local editor assembles 60–90 seconds. This adapter requests 480×832 at 16 fps, a `4k+1` frame count, at most 161 frames per shot. It trims/conforms/upscales to the delivery format. These are adapter choices, not a claim that the source was generated natively at 1080p or that all hardware can meet them. Automatic character/product identity locking is not implemented; prompts and actual output review remain necessary.

CUDA and MPS are selected from actual availability; MPS uses a conservative float32 path that can need substantial memory. CPU video requires explicit opt-in and may be impractically slow. Do not repeat vendor GPU timing as a promise for the user's Mac. Supplied local footage can bypass generation entirely.

Do not add a model merely because downloading it is free. Piper's engine and individual voice provenance have separate obligations; a permissive-looking voice card alone can miss restrictive fine-tuning ancestry. MusicGen weights include noncommercial restrictions and are not this skill's default for selling/commercial output. Newer LTX variants can have community licenses distinct from Apache-licensed code. Qwen voice models are possible alternatives, but are not integrated or claimed tested here. Qwen3 GGUF in this version performs text planning, not voice synthesis.

Setup stores observed SHA-256 values and the actual pinned Wan repository commit. An observed checksum after HTTPS download is reproducibility evidence, not an independently authenticated publisher signature. Existing local files are preserved. Model weights and virtual environments are ignored by Git, not redistributed inside the skill.

Primary sources:

- [Kokoro model card](https://huggingface.co/hexgrad/Kokoro-82M), [voice inventory](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md), [ONNX wrapper](https://github.com/thewh1teagle/kokoro-onnx).
- [Wan 1.3B model card](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers), [Diffusers Wan documentation](https://huggingface.co/docs/diffusers/en/api/pipelines/wan).
- [Piper licensing](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md), [LTX model/code distinction](https://github.com/Lightricks/LTX-2).

- [Qwen3 GGUF model card](https://huggingface.co/Qwen/Qwen3-4B-GGUF), [llama-cpp-python](https://github.com/abetlen/llama-cpp-python).
- [SD1.5 model card and weight license](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5), [original model repository](https://github.com/CompVis/stable-diffusion).
