---
name: ugc-edit
description: "Edit a UGC (creator) ad from scratch to Hambi's UGC standards, without Premiere: stitch the creator's raw files to the script and the prompt's instructions, add TikTok-native captions (TikTok Sans, 4 px stroke) and TikTok-native headlines/hook text/titles (black TikTok Sans on a white rounded box), add music only if the raws have none and the user wants it, apply the client's Brand Guide when asked, render (the hambi-editor plugin uploads every round to Frame.io), save each round to the CLAUDE EDIT drive, and on final sign-off save the Premiere package there. Each part can also run on its own ('just caption this', 'add the hook titles'). Use whenever Tim or an editor says ugc-edit, or asks to edit, stitch, cut, caption or title a UGC / creator ad from raw files and a script. If the job is only actioning Frame.io comments on an existing UGC edit, hand over to ugc-revision."
---

# UGC Edit (from scratch)

Builds a TikTok-native UGC ad from a creator's raw files. The cut is made in the cloud workspace with faster-whisper, FFmpeg and Pillow. Premiere is only needed if the user asks for an XML at the end.

The skill is split into **categories**. A full edit runs them in order, but each one can be run on its own when that's all the user asks for:

| # | Category | Reference | Runs |
|---|---|---|---|
| 1 | Stitch raws to the script + prompt instructions | `references/01-stitch.md` | Always on a new edit |
| 2 | TikTok-native captions | `references/02-captions.md` | Always, unless the ticket says no captions |
| 3 | TikTok-native headlines / hook text / titles | `references/03-headlines.md` | Whenever the ticket or prompt has on-screen text |
| 4 | Music | `references/04-music.md` | Optional: only if the raws have no music and the user wants a track |
| 5 | Brand Guide | `references/05-brand-guide.md` | Optional: only when the user says the brand needs it |
| 6 | Revision from Frame comments | hands over to `ugc-revision` | Only when the job is actioning Frame comments |
| 7 | Upload to Frame.io (MP4s only, stacked per version) | done by the plugin: `../frame-delivery/SKILL.md` | On every rendered round, after QC: hand the round over, don't upload here |
| 8 | Premiere handoff (project files to the job's `Premiere/` folder on Drive) | `references/07-premiere-handoff.md` | Only on `Approved vN` (concept signed off) |

Read only the reference files for the categories this run needs. Scripts are in `scripts/`.

## Step 0: Route the request

0. **Resume check.** Run `../hambi-editor/references/job-files.md` §4 for the job's folder, `CLIENT / CLIENT CM# / CLIENT CM# UGC C#` on the CLAUDE EDIT drive. If a saved job is found, carry on from its `next_action` instead of starting a new edit.
1. **Revision check (category 6).** If the user wants comments on an existing UGC edit actioned ("action the Frame comments", "do the amends", "revise H2 from the client notes", a Frame link to a version with comments and no raw-footage brief), this isn't a new edit. Say in one line that you're using ugc-revision, then load it with the Skill tool (`hambi-editor:ugc-revision`; otherwise read `../ugc-revision/SKILL.md`) and follow it. Carry across anything already collected here: the Brand Guide answer, the Frame folder link and any fonts. Its rounds go to Frame through the plugin's Frame step like every other round.
2. **Single category.** If the user asks for one part only (e.g. "just add captions to this export", "add hook titles to these three hooks"), run that category's reference on the file given and skip the rest. Still ask the Brand Guide question if text styling is involved.
3. **Full edit.** Otherwise run the full workflow below.

## Step 1: Intake (one message, ask only for what's missing)

Pull what you can from the prompt and the Notion ticket first (`notion-fetch`, `include_file_urls: true`). Then ask, in **one** short message, only for the items still missing:

1. **Script.** The Notion ticket, or a pasted script with the hooks and body.
2. **Raw files.** A Frame.io folder, Google Drive folder or a folder on the editor's computer (connected to this chat).
3. **Brand Guide and approved references (category 5).** Ask both in one line: "Does this brand need its Brand Guide applied (name the brand, or say no)? And is there a folder of previously approved UGCs for this brand I should match the caption and title style to (Frame link, or say none)?" Not every brand needs a Brand Guide, so never assume either way. If the ticket links a Brand Hub, treat that as a yes. If `brand-hubs/<client>.md` already names an approved-UGC folder, use it and say so instead of asking. Approved references set the caption and title style; read them before the style frames (05-brand-guide step 2b).
4. **Frame.io upload folder (category 7).** Rounds go into an `Edit` folder next to the raws folder on Frame (plugin Frame step), so a Frame link to the raws is enough and you don't ask. If the raws aren't on Frame at all, ask which Frame folder to use now so the upload doesn't stall.
5. **Caption line breaks (category 2).** Offer: mark subtitle breaks with "/" in the script, or reply "default" for the house rule.

Don't ask about music here. That's decided after the raws are analysed (category 4).

Additional instructions in the prompt ("open on the unboxing", "drop line 4", "use take 2 for the hook", "make H3 15 s") are live direction for this job. Record each one in the cut sheet and show how it was applied.

While waiting for answers, start anything that doesn't depend on them: preflight, downloads, proxies, transcription.

## Scripts

| Script | Use |
|---|---|
| `scripts/tighten.py` | Speech regions, pause gaps, word-tail extension and tap detection on the voice band (category 1, step 4) |
| `scripts/shared_take.py` | Whether hook files share one body take, and the offset (category 1, step 2) |
| `scripts/caption_words.py` | Words placed in the take they're spoken in, product names as one token (category 2, step 3) |
| `scripts/captions_ass.py` | ASS caption track: TikTok-native or a brand box style (`--box`, `--upper`) |
| `scripts/headline_cards.py` | Headline / title / overlay PNG cards (box and text colours, radius, font) |
| `scripts/music_check.py`, `scripts/fetch_fonts.py` | Music in the raws; TikTok Sans |
| `scripts/music_level.py` | Track gain that puts the ducked bed 20 dB under the VO, measured and verified (category 4) |

## Order of authority

When sources conflict, follow the highest one and list the conflict under open questions in the cut sheet:

1. The prompt's additional instructions for this job.
2. The ticket (the Editor Ticket section beats the planned script).
3. The client's Brand Guide / Brand Hub and `brand-hubs/<client>.md`, **only if category 5 is on**.
4. `standards/ugc-standards.md`.
5. `standards/editing-standards.md`, for anything the UGC file doesn't cover.

Standards live in the hambi-editing-skills-tim repo (synced into the Project, or the local clone). Outside the Project, find the repo with the order in `../hambi-editor/SKILL.md` → Shared sources (Project copy, local clone, public GitHub, else stop). Read `ugc-standards.md` at the start of every run, it changes often.

## Non-negotiables

1. **Sign-off words** (`../frame-delivery/SKILL.md`). `Render vN` signs off the cut sheet: render, QC, deliver, then hand the round to the plugin's Frame step. `Approved vN` signs off the concept: Premiere handoff and usage log only. Never render without `Render vN`; never build the handoff without `Approved vN`. A bare "approved" or "render" with no version gets a one-line question, not a guess.
2. **One source of truth.** Every decision (segments, captions, headlines, music, brand settings) lives in `spec.json`. The renderer, the SRT writer, the XML builder and the plugin's Frame step read only `spec.json`.
3. **Never invent copy.** Headline and overlay text comes from the ticket or prompt, word for word. Prices, offers and claims are never made up. Missing copy becomes a visible placeholder (`[HOOK TEXT] H2`) plus a suggestion in the cut sheet.
4. **Version everything.** `vN` in every filename, never overwrite a delivered version. Each round's MP4s live on Frame (stacked per hook) and in chat; they are not copied to the user's computer.
5. **Render one sequence at a time.** The workspace has 2 CPUs and 7 GB RAM; parallel renders get killed.
6. **Read-only on sources.** Never move, rename, comment on or delete anything in Frame.io or Drive. This skill makes no Frame writes; the plugin's Frame step creates the `Edit` folder and uploads and stacks each round (category 7). Project files (XML, SRT, cards, music) go to the job's `Premiere/` folder on Drive, never to Frame.

## Tools this skill needs

The Notion, Frame.io and Google Drive connectors, plus `SendUserFile`. Drive holds the job files and the Premiere package (`../hambi-editor/references/job-files.md`); without it, say so in one line: every round still goes to chat and Frame, but the job can't be resumed in a new chat and the handoff is sent in chat instead. The computer tools (`device_list_dir`, `device_stage_files`) are only needed when raws are on the editor's computer.

## Full workflow

1. **Preflight** (one short table, read-only): Notion ticket, Frame.io `mandatory_init` (Hambi account `eb4ebb8d-7328-4a67-b3ac-aa654a019fd1`), the CLAUDE EDIT drive and the job's folder path (nothing created yet), raws reachable, `df -h`, `ffmpeg -version`, `pip install faster-whisper fonttools brotli soundfile scipy --break-system-packages`, fonts via `scripts/fetch_fonts.py`. A ❌ that blocks the job stops the run.
2. **Brand Guide** (category 5, if yes): load it before planning, because it can change fonts, colours, CTA and banned shots.
3. **Stitch plan** (category 1): footage, proxies, transcripts, take picks, structure.
4. **Music check** (category 4): run `scripts/music_check.py` on the raws. If they have no music, ask the one music question. Don't wait for the answer to send the cut sheet.
5. **Cut sheet + style frames (approval gate):** one cut sheet covering stitch, captions, headlines, music status and brand settings, plus 4–5 style frames showing captions and headlines on real frames. Ask for `Render vN` or tweaks.
6. **Build `spec.json`** and **render** (categories 1–4 together, one sequence at a time).
7. **QC** (below), then **deliver** the round in chat, then hand the round to the plugin's Frame step: load `hambi-editor:frame-delivery` with the Skill tool (otherwise read `../frame-delivery/SKILL.md`) and pass it the round handoff it asks for (category 7).
8. **Feedback rounds** until the user sends `Approved vN`. Notes come in chat or as Frame comments on the uploaded round; each becomes a `spec.json` change in a new cut sheet (`Render vN+1`). Re-render only what changed; the new round goes to the plugin's Frame step and stacks on top of the last. If the job is purely actioning Frame comments, hand over to `ugc-revision` (category 6).
   - **Frame comment timecodes** are `HH:MM:SS:FF` at 30 fps (`00:00:29:06` = 29.2 s), and a comment's `duration` is in frames (a "remove" note with `duration: 20` covers a 20-frame range). Map each note onto the version it was left on, using that version's `spec_v<N>.json`, not the current one.
   - **Versioning:** a round delivered only in chat still counts as delivered, so the next round is a new `vN` even if that round never went to Frame. Gaps in the Frame stack (e.g. v1 → v3 → v4) are fine; say so in the round summary.
9. **`Approved vN`:** build the Premiere handoff (category 8): XML, SRTs, caption ASS, headline PNGs, music, font and a README, saved to the job's `Premiere/` folder on Drive, with all six folders (`cards`, `fonts`, `music`, `vo`, `footage`, `subtitles`). The approved MP4s are already on Frame from that round; don't upload again. Project files are never uploaded to Frame.
10. **Usage row:** log the run the same way as `hp-editor-agent` step 10 (`../hp-editor-agent/references/approval-and-usage.md` §2: the HP Editor Usage Log in Notion via the Notion connector, never the Notion token / `notionApi` tools), with Ad Type `UGC`, Category `UGC`, Mode A/B/C. Logging never blocks a delivery.

## spec.json

Same base format as `ugc-revision` (sources, hooks, segments with `speed` or `fill`, no freeze-frame holds), plus these blocks:

```json
{
  "client": "HG", "concept": "C2_WhiskIsOnUs", "version": 1, "fps": 30, "width": 1080, "height": 1920,
  "device_root": "D:\\Hambi\\04. Post Production Lead\\HG_C2_raw",
  "frame": {"folder_id": "…", "folder_url": "…", "uploaded": {}},
  "brand": {"applied": true, "hub_url": "…", "client_guide": "brand-hubs/hunter-and-gather.md",
            "caption_font": "TikTok Sans 600", "overlay_font": "TikTok Sans 600", "notes": []},
  "caption_style": {"font": "fonts/TikTokSans-600.ttf", "size": 58, "stroke": 4, "y": 0.62},
  "headline_style": {"font": "fonts/TikTokSans-600.ttf", "size": 54, "y_top": 300, "mode": "lines"},
  "music": {"status": "none_needed | waiting | supplied | in_raws", "file": null, "gap_db": 20, "track_db": null},
  "hooks": {
    "H1": {
      "segments": [{"src": "h1", "in": 0.4, "out": 3.9}, {"src": "body", "in": 1.2, "out": 21.0}],
      "captions": [{"start": 0.0, "end": 1.6, "text": "I tried every whisk on Amazon,", "row": "H1"}],
      "headlines": [{"card": "h1_title", "start": 0.0, "end": 3.5, "status": "final"}],
      "hide_captions": [[24.2, 27.0]],
      "notes": []
    }
  }
}
```

## Render (shared by categories 1–4)

Per sequence, one FFmpeg `filter_complex`:

- **Picture:** `split` before trimming one input more than once → per segment **`trim=start_frame=A:end_frame=B`** with `A=round(in×30)`, `B=round(out×30)` on the 30 fps CFR proxies, then `setpts=<1/speed>*(PTS-STARTPTS)` → optional punch-in `crop=…,scale=1080:1920` → `concat` → `tpad=stop_mode=clone:stop_duration=0.2`. Never trim picture by seconds (`trim=in:out`) and never add `fps=30` after the trim: time-based trims gain or lose a frame at some boundaries and the picture drifts out of sync with the audio (C10 v1 drifted ~0.4 s by 41 s).
- **Audio trims** use the same frame boundaries in seconds: `atrim=start=A/30:end=B/30`, with 10 ms fades at each join. Not `start_sample`/`end_sample` (it lost 1 s of audio in testing). A segment with `a_tail: n` (an L-cut for a word tail, P10) trims its audio to `B+n` and the next segment's audio from `A+n`, so total length and sync don't change.
- **HLG sources** (`color_transfer=arib-std-b67`): `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`.
- **Headlines:** `overlay=0:0:enable='between(t,a,b)'` per card PNG (category 3). The `tpad` tail is applied before the overlays, and the last CTA card's `b` runs to the end of the padded video, so it holds through the final frame (UO6).
- **Captions:** `ass=<seq>.ass:fontsdir=<fonts dir>` last, on top of everything (category 2). Captions stay on under headlines, except where they'd repeat the headline on screen; then only the headline shows.
- **Audio:** music (if any) at `music.track_db` from `scripts/music_level.py`, ducked and mixed per category 4; then a two-pass `loudnorm=I=-14:TP=-1.5:LRA=11` (`linear=true`) on the mix. Verify with `ebur128`.
- **Encode:** `libx264 -crf 18 -preset medium -pix_fmt yuv420p`, bt709 tags, AAC 192k, `-movflags +faststart`, 1080×1920.

## QC (every render)

Run the shared QC step first: read `../hambi-editor/references/qc-checklist.md` and run `python3 ../hambi-editor/scripts/qc_check.py` on every rendered file, then look at its strips and 100% close-ups (emojis, fonts, boxes, spelling) before anything is delivered. Report the QC table in the round summary. A FAIL is fixed and re-rendered, never delivered. Then the extras below.

- No kept word lost; captions match the audio (C1–C8); one caption cue on screen at a time (UC1–UC6).
- Captions hidden under a headline are only full repeats (UC5).
- Spot-check one mid-video join against its source frame (T3 in the checklist).
- Pass `--cards-dir` (headline PNGs) so every card gets a close-up; for a round with no audio by design, pass `--silent`.

## Deliver each round

- Outputs in `/mnt/user-data/outputs/<CLIENT>_<CONCEPT>/`: one MP4 per hook, one SRT per hook, the cut sheet.
- `SendUserFile` the MP4s (`display: render`) and the SRTs (`display: attach`). **Don't copy round MP4s to the user's computer:** the latest version is on Frame, stacked per hook, and in chat. (Committing ~50 MB MP4s through the bridge timed out on most rounds of RC C4.)
- **Save the handoff to Drive** (`../hambi-editor/references/job-files.md` §3) into the job's `work/` folder: `spec_v<N>.json`, the cut sheet, `asr.json` (first round only) and `checkpoint_<NNN>.json` with `next_action`. A later chat resumes from these, and Frame notes are mapped onto the version they were left on.
- **New chat:** after v1, and after every 3 rounds in the same chat, suggest one (job-files §5; recommended: Sonnet, medium for the edit, Sonnet, low to medium for revisions).
- In chat: 3–5 lines covering runtime per hook, music status, Brand Guide on/off, ⚠️ items and open questions. One line per hook with its Frame link. Ask for timestamped notes (chat or Frame comments) or `Approved vN`.
- **Notes on one hook that touch the shared body** go into every hook that uses that body; say so in the round summary. Hook-only notes stay on that hook, and only the hooks that changed get a new version (gaps in a stack are fine).

## Naming

- MP4: `<CLIENT>_<CONCEPT>_H<n>_v<N>.mp4`
- SRT: `<CLIENT>_<CONCEPT>_H<n>_Subtitles_v<N>.srt`
- Cut sheet: `<CLIENT>_<CONCEPT>_CutSheet_v<N>.md`
- XML: `<CLIENT>_<CONCEPT>_ALL_HOOKS_v<N>.xml`

Multi-word brands use initials (Hunter & Gather → HG). Follow the ticket's naming if it gives one.

## Standards feedback loop

After each round, sort the notes and offer (never write without an OK):

- **All UGC edits:** a new numbered rule in `ugc-standards.md` with a changelog line.
- **Every edit type:** `editing-standards.md`.
- **One client:** `brand-hubs/<client>.md`.
- **This ad only:** stays on the ticket.

Whenever a repo file changes, give the GitHub step: the updated file ready in the local clone, plus a suggested commit message, so the user can commit and push in GitHub Desktop and then Sync now in the Project.

## Pitfalls

- A creator's personal Drive folder lists as empty through the connector. Ask for a local download into a connected folder (e.g. `<raws_root>\<CLIENT>_<CONCEPT>_raw`, with `raws_root` from the editor's setup file) and stage it.
- Creator "Raw" files are sometimes their finished cut with text removed. Compare durations with any Edited files and say which you used.
- faster-whisper: load WAVs into a float32 numpy array (passing the path throws an `av` TypeError). A clip whose only text is "Thank you." is a silent-clip hallucination.
- TikTok Sans from jsDelivr has no ★ glyph. Draw stars as polygons in Pillow.
- The TikTok Sans TTF reports its family as "TikTok Sans Light SemiBold"; `captions_ass.py` reads the real name from the file, so never hard-code it.
- Frame.io folder listings can be huge; let the tool save them to disk and parse with `jq`.
- The script table is often not on the ticket. On Hambi UGC briefs it lives on the brief's **Script** page → *Deliverables Breakdown* database → the concept's row page (script table plus an inline Hooks database). If the brief looks like an empty template, open that row before cutting to the audio alone.
- Frame comment attachments (reference images) can't be downloaded through the Frame connector. Ask the user to paste the image in chat.
- **Hook files that share one body take.** Creators often deliver one file per hook, each a different hook glued onto the same recording of the body. Run `scripts/shared_take.py` on the hook WAVs before picking takes: if it reports SAME TAKE, every hook uses that body, each cut from its own file at its own offset (offsets are rarely whole frames). Say so in the cut sheet.
- **Brand fonts that aren't installable here** (Gotham, Trajan Pro, Adobe Fonts): render with the closest free stand-in (Montserrat Bold for Gotham), say so in the cut sheet, and name the real font in the Premiere handoff.
- Notion `query-data-sources` (rows/SQL) has a shared workspace allowance. If it's used up, read the database with the Notion token tools (`notionApi__API-query-data-source`) instead.
