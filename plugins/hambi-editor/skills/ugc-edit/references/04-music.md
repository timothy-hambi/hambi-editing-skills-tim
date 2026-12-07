# Category 4: Music (optional)

Many UGC tickets want no music. This category only adds a track when the raws don't already have one **and** the user wants one.

## 1. Check the raws

After transcription, run:

```
python3 scripts/music_check.py work/asr.json work/wav/*.wav
```

It measures the audio between spoken words and prints a verdict per clip plus an overall one: `music`, `no_music` or `unsure`.

| Raws | Ticket / prompt | Do this |
|---|---|---|
| `music` | anything | Keep the creator's audio as is. Don't add a second track. `music.status = "in_raws"`. If cuts make the bed jump, flag it under ⚠️. |
| `no_music` | says no music, or a native talking-head with no mention | `music.status = "none_needed"`. Don't ask. |
| `no_music` | asks for music, or text-led (mode C) | Ask for the track (below). |
| `no_music` | says nothing either way | Ask the music question once (below). |
| `unsure` | anything | Say what you found in one line and ask whether there's music in the raws. |

## 2. The music question (one message)

> The raws don't have any music. Do you want a track on this one? Send the file (or a path under D:\Hambi), or reply "no music". If you want a suggestion, I'll add an Artlist search brief to the cut sheet.

Carry on with the cut sheet while waiting; music status shows as `waiting`.

## 3. Artlist brief (only if asked for a suggestion)

Add to the cut sheet:

- Mood from the brief and the Brand Guide (e.g. upbeat, lo-fi, trending-sound feel; never sad, cheesy or orchestral unless briefed, A1).
- 2–3 sets of Artlist search terms (genre, mood, instruments, vocals or not).
- Tempo range and energy that fit the cut, the length needed, and where it should lift (hook, product reveal, CTA).
- Any client-approved track that would suit, as a reference.

Never name a specific Artlist track or link: Claude can't search or play the library. The editor downloads the track (the licence is theirs) and supplies the file.

## 4. Mixing a supplied track

- Probe it and trim it to the sequence length. If it's too short, loop it with FFmpeg `aloop` at a musical phrase end and say so in the cut sheet.
- Duck under speech (A2): `volume=-14dB` on the track (for a track around −12 LUFS; adjust for louder or quieter tracks), then `sidechaincompress=threshold=0.05:ratio=3:attack=30:release=500` keyed from the dialogue, so the bed lands about 15 dB under the VO. Don't go lower: the old default (bed −20 dB, `threshold=0.02:ratio=8`) stacked to about 30 dB under the voice and the reviewer couldn't hear the music (Voy C10). With no dialogue (mode C), set the bed to land the mix at −14 LUFS.
- 0.3 s fade-in, 1 s fade-out on the end card.
- Mix, then `loudnorm=I=-14:TP=-1:LRA=11`. Verify with `ebur128`.
- Check the Brand Guide for music rules (some brands want soft music or none at all).

Record the file, its source path and the level in `spec.json` `music`, and in the XML on A2.

## QC

- VO always clearly above the music, and the music still audible under it (about 15 dB below the VO, not 30).
- No music added when the raws already have a bed.
- −14 ±0.5 LUFS, true peak below −1 dBTP.
