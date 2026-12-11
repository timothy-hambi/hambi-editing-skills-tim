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

> The raws don't have any music. Do you want a track on this one? Send the file (or its path in a connected folder), or reply "no music". If you want a suggestion, I'll add an Artlist search brief to the cut sheet.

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
- **Level: the bed sits 20 dB under the VO** (house default, set by Tim on FabU C5, Dec 2026; a client rule or the brief can ask for another gap). Never guess the gain from the track's loudness: measure it. Render (or concat) the hook's dialogue on its own first, then run:

  ```
  python3 scripts/music_level.py --dialogue work/dlg_H1.wav --music music/track.mp3 --gap 20
  ```

  It ducks the track under the dialogue with `sidechaincompress=threshold=0.05:ratio=3:attack=30:release=500`, measures dialogue and bed the same way (EBU R128, before the master loudness pass) and prints the `track_db` that puts the bed `--gap` dB under the VO, then verifies it. Put that value in `spec.json` `music.track_db`. One measurement per job is enough (the hooks share the body and the voice); re-run it if the music or the dialogue changes.
- Why measured: the old default (`volume=-14dB`, "about 15 dB under") was set by ear and never measured. On FabU C5 a −16.4 dB track gain left the bed about 1 dB under the voice in the final mix, and −24.4 dB about 7 dB under; both read as loud. Comparing a pre-master bed against the post-master mix is the mistake that hid it: always compare the two stems before the master pass, or the bed after it with the dialogue after it.
- With no dialogue (mode C), set the bed so the mix lands at −14 LUFS.
- 0.3 s fade-in, 1 s fade-out on the end card.
- Mix, then a two-pass `loudnorm=I=-14:TP=-1.5:LRA=11` (measure, then apply with `linear=true`). A single pass plus `volume=-1.5dB` landed at −16.9 LUFS on FabU C5 v1. Verify with `ebur128`.
- Check the Brand Guide for music rules (some brands want soft music or none at all).

Record the file, its source path, `track_db` and the measured gap (`music_level.py --json`) in `spec.json` `music`, and the same gain on A2 in the XML.

## QC

- The bed measures 20 dB under the VO (±1 dB) per `music_level.py`, or the gap the client/brief asks for. Report the measured gap in the round's QC table.
- No music added when the raws already have a bed.
- −14 ±0.5 LUFS, true peak below −1 dBTP.
