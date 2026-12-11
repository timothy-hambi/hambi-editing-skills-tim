# Render (shared FFmpeg settings)

Every sub-skill renders with these settings. A sub-skill lists only what it adds or does differently; iterations differ in the ways listed in §6.

## 1. Picture

- **Frame rate.** Output rate `R` is `spec.json` `fps` (30 unless the ticket says otherwise). Make each input constant `R` **once, before** splitting it: `[i:v]fps=R,split=N`. This evens out iPhone variable frame rate and mixed-rate sources (25, 23.976).
- **Segments.** Per segment **`trim=start_frame=A:end_frame=B`** with `A=round(in×R)`, `B=round(out×R)`, then `setpts=<1/speed>*(PTS-STARTPTS)`. Never trim picture by seconds and never add `fps` after the trim: time-based trims gain or lose a frame at some boundaries and the picture drifts out of sync (Voy C10 v1 drifted ~0.4 s by 41 s).
- Optional punch-in per segment: `crop=…,scale=1080:1920`.
- Join with `concat`, then `tpad=stop_mode=clone:stop_duration=0.2` so the picture is never shorter than the audio.
- **No freeze-frame holds** (they don't survive XML import). Get length with `speed` or `fill` (slow the clip) or more of the source.
- **HLG sources** (`color_transfer=arib-std-b67`) are tone-mapped to SDR:
  `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
- **Layer order:** cut picture → `tpad` → card / headline PNGs (`overlay=0:0:enable='between(t,a,b)'`, Pillow PNGs at 1080×1920) → captions or burned-in review subtitles last (`ass=<seq>.ass:fontsdir=<fonts>`). Because `tpad` comes before the overlays, a last CTA card can run to the final frame (UO6).

## 2. Audio

- **Trims** use the same frame boundaries in seconds: `atrim=start=A/R:end=B/R,asetpts=PTS-STARTPTS`, with 10 ms fades at each join. Never `start_sample`/`end_sample` (it lost 1 s of audio in testing).
- **Word-tail L-cuts (P10):** a segment with `a_tail: n` trims its audio to `B+n` and the next segment's audio from `A+n`, so total length and sync don't change.
- **Music bed:** 20 dB under the VO by default (A2), ducked with `sidechaincompress`. Set the gain by measurement with `../ugc-edit/scripts/music_level.py` (`../ugc-edit/references/04-music.md` §4), never by a fixed dB value.
- **Loudness:** two-pass `loudnorm=I=-14:TP=-1.5:LRA=11` with `linear=true` on the final mix (pass 1 measures, pass 2 applies the measured values), then `aresample=48000`. Verify with `ebur128`: −14 LUFS ±0.5 LU, true peak below −1 dBTP (QC T4).

## 3. Encode

`libx264 -crf 18 -preset medium -pix_fmt yuv420p`, bt709 tags (`-colorspace bt709 -color_primaries bt709 -color_trc bt709`), AAC 192k, `-movflags +faststart`, 1080×1920 or the spec's size.

## 4. Workspace limits

- Render **one sequence at a time** (hook or variation). The workspace has 2 CPUs and 7 GB RAM; parallel renders get killed.
- Long jobs (4K HEVC iPhone proxies, transcription, stem separation) run in the background (`nohup bash script &`) and are polled; a foreground call times out at about 10 minutes. Write to `*.tmp.mp4` and rename when done.

## 5. Fonts and glyphs

- TikTok Sans and DM Sans come from jsDelivr `@fontsource` (GitHub raw is blocked); `../ugc-edit/scripts/fetch_fonts.py` fetches TikTok Sans and converts woff2 to TTF (fontTools + brotli). Use the brand font if it's supplied; otherwise the closest free stand-in (e.g. Montserrat Bold for Gotham), named in the sheet and in the Premiere README.
- Draw ★ as polygons in Pillow: TikTok Sans and many brand fonts have no star glyph.
- Emojis are Apple's only (S7, UO7), placed as PNGs from the `emoji-datasource-apple` image set. Never a font's emoji or Noto.

## 6. Iterations (what differs)

- `R` and the frame size are the original export's. Tone-map only new HLG sources; the original is already SDR.
- **Locked audio is never re-processed:** no `loudnorm` over the whole ad and no re-EQ. The original passes through at unity (`amix` with `normalize=0`, or `concat`); new VO and music are levelled to match the original's.
- Encode at `-crf 16` with AAC 256k, to limit generation loss on the locked original.
