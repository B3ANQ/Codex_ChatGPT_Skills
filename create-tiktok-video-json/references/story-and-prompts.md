# Story, prompts and editing

Read [attention-and-conversion.md](attention-and-conversion.md) for style-specific hooks, retention, proof and conversion. Default final production uses realistic moving footage and natural local neural narration, not the legacy vector/system-TTS prototype.

## Brief to short narrative

Establish one clear promise, question or conflict. Make the first moment meaningful without logos, greetings or a long preamble unless the brief specifically calls for them. An early hook is a creative guideline, not a guarantee of retention.

Choose a structure appropriate to the content: mystery/reveal, practical explanation, before/after, miniature fiction or demonstration. Each scene should contribute a new action, information or emotional beat. Deliver the promised payoff; a CTA should follow naturally rather than replace the ending. Preserve room for visual storytelling and breathing pauses.

Use the requested language and voice. Approximate speech rate from the actual text and intended performance, allowing pauses; avoid forcing a universal word count across languages. Generate coherent spoken paragraphs with a stable natural local voice, then align captions; do not generate one isolated utterance per subtitle. Measure actual narration instead of claiming a reading-rate estimate is synchronization. Shorten/rewrite rushed narration before speeding it up unnaturally.

For factual topics, verify consequential facts and cite primary sources in `publication.sources`, with real lookup dates. Do not fabricate studies, quotes, testimony, product claims or statistics. If the story is invented, mark fiction explicitly. Do not promise virality, earnings or TikTok reward eligibility from duration alone.

## Scene prompt ingredients

For each shot, specify a clear subject and action, setting, composition, camera, lighting/materials, style and necessary continuity constraints. Keep simultaneous actions achievable within the clip. Refer to the shared character/style bible rather than drifting identities between scenes.

Describe what must remain constant (costume, age, object shape, palette, location/time) and what should change. Use reference assets only when they genuinely exist in the chosen tool. Negative prompts can discourage known artifacts but do not prove their absence.

Avoid asking image/video generators to render precise captions, product UI, factual charts or readable logos as part of the moving image when an editor can create them accurately. Plan typography as separate captions/overlays. Do not imply that a static generated image is a finished moving clip; declare `still_motion` when the editor creates movement from an image.

## Readability and sound

Use short subtitle chunks, readable line length and a stable caption anchor inside the chosen preview-safe area. Keep critical information accessible without sound when possible, while avoiding duplicate long blocks competing for attention.

Match narration performance to the tone. Use music that supports speech, with a starting gain and fades decided in the actual mix. Watch for clipping, sudden volume jumps, hard scene cuts in narration and pronunciations. A gain value is not a measured loudness result.

Keep visual changes purposeful. Do not use repetitive cuts, excessive flashing or unrelated spectacle to pad duration. Preserve content continuity across clip boundaries and check the whole film once assembled; individually good shots can still produce an incoherent edit.
