# Audio preparation

Read the project's `Source Audio` folder before generating any footage. The supplied audio decides what was actually recorded and how long the edit runs.

## What you can and can't claim
- You can't listen to audio. A transcript, waveform, beat grid or word-coverage check is not listening. Never write "listened", "sounds clean" or "the join is seamless". Leave a listening review for a person, and say so in every report that involves audio.
- Failed recognition doesn't prove a line is missing. Flag it as "not recognised", not "missing".
- A mixed song has no separate vocal and instrumental stems. Never claim it does, and never describe a mixed track as having editable stems.
- **Suno-separated stems** (Lead Vocal / Everything but Lead Vocal, extracted by Suno from a generated take; see `references/playbooks/singing.md`) are a named exception with limits:
  - Allowed as **lip-sync guides** and as **transcription sources** (lyric checks, captions), and to duck or extend the music under text cards when the editor chooses.
  - Always call them "Suno-separated stems" in file names (`…_SUNO-STEM_vocal`, `…_SUNO-STEM_inst`), reports and checkpoints. **Never describe them as original multitrack stems**, and never say the song "has stems".
  - The approved mixed take stays the soundtrack. Separation can leave artefacts, so anything built on the stems stays on the listening review.

## Voices
- **Never clone a real person's voice** (a creator, presenter, celebrity, or anyone else) without their documented consent, and never from audio downloaded from YouTube, TikTok or other platforms. This applies to ElevenLabs instant or professional voice clones and to any other tool.
- When a concept asks for "a voice like [someone]", choose or design a voice with that **delivery** instead (pace, energy, tone, e.g. "fast, slightly conspiratorial documentary narrator") from the ElevenLabs voice library or voice design, and suggest it to the CS, who supplies the VO. This skill doesn't generate VO.

## Voiceover (e.g. ElevenLabs)
1. Probe each file with ffprobe: duration, sample rate, channels.
2. Transcribe locally with word timestamps (Whisper or faster-whisper). Save the transcript to the agent folder and reuse it.
3. Identify the hooks, shared body and CTA. Map each passage to source in/out points.
4. Cross-check against the ticket. The recorded wording is authoritative. Flag missing lines, alternate wording and uncertain words together, in one list.
5. Trim dead air between passages, but keep whole words, final consonants and breaths that carry delivery. Pad cuts by a few frames rather than clipping.
6. Don't change speed, pitch or wording without an instruction.

## Songs
1. Transcribe for approximate lyric timing, then run beat and downbeat detection (librosa) and find phrase boundaries.
2. Reconstruct the intended lyric order from the ticket using phrase-boundary, beat-aligned edits. Keep note tails whole.
3. Preserve the original file untouched. Write the reconstruction as a documented edit list (in/out per section) in `Agent/`, never as a single bounced file that hides the joins. hp-editor-agent cuts from that list.
4. Ticket timestamps are planning guidance. When they conflict with the supplied audio, show the discrepancy in the scene plan.
5. Record provisional durations as provisional until a person has listened to the joins.

## Sound effects and soundtrack in the edit
- This skill doesn't generate sound effects or music beds. The generated clips' own sound is kept as an SFX bed at about −26 dB (or muted when a song is the soundtrack), and hp-editor-agent's music brief covers the rest.
- Note in the scene plan JSON whether the clips' sound is kept (`clip_sound: sfx`) or muted (`clip_sound: mute`).
