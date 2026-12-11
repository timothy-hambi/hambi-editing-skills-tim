# hp-editor-agent: approval handoff and usage log

Read §1 on `Approved vN`. Read §2 at the start and end of every stage (v1, each round, approval).

## 1. Approval → Premiere package (step 9)

Approval is `Approved v<N>` in chat (the shared sign-off word, `../../frame-delivery/SKILL.md`). A bare "approved", "signed off" or "no more notes" with no version gets a one-line question about which version.

The approved MP4s are already on Frame from their round; don't upload them again.

**Check first.** Read the comments on the approved version's Frame files (`read_comments` on each `spec.json` `frame.uploaded.<H>.file_id`). If any are still open and weren't actioned, list them and ask whether to ignore them.

**Folders.** Follow `../../hambi-editor/references/job-files.md` §7: find or create `Premiere/` in the job's project folder and its six folders (`cards`, `fonts`, `music`, `vo`, `footage`, `subtitles`), even if some stay empty. Read the editor's setup file (§8) for `drive_root` and `raws_root`.

**1. XML:** one file, `<project folder name>_v<N>.xml` (e.g. `BIOMEL CM5 HP C6_v3.xml`), in FCP7 xmeml v4, at the root of `Premiere/`.

- Structure: `<project><bin>` holding the Body sequence and one sequence per hook. Each hook places the Body sequence as a nested clipitem after its hook segments. If nesting fails to import, flatten the Body segments into each hook and note it.
- Declare each file in full once; reuse it after that as `<file id="…"/>`.
- `pathurl`s, as `file://localhost/<quoted path>` (Windows: `file://localhost/G%3a/…`):
  - **Original footage** (not the proxies): where the editor keeps it, from `raws_root` or the connected folder it came from. If the originals only exist on Frame.io or Drive and no local path is known, ask where they're kept locally; if there's no answer, point at the file name only and say in the README that it needs one relink.
  - **Everything in `Premiere/`** (cards, B-roll, VO, music): its Drive for desktop path, `<drive_root>/CLAUDE EDIT/<project path>/Premiere/<folder>/<file>`. Without `drive_root`, ask once (job-files §8).
- 4K portrait sources get Basic Motion scale 50% (3840→1920). Check this on the first import.
- A source that was rotated or cropped for the proxy gets the Basic Motion rotation, scale and position that reproduce what's recorded in `spec.json`. Add a marker naming those clips so the editor checks the framing.
- Tracks:
  - V1: the cut, with speed changes as a `timeremap` speed %;
  - V2: placeholders and B-roll;
  - V3: card PNGs, hook text overlays and the end card as `stillframe`;
  - A1: dialogue;
  - A2: music.
- Markers at frame 0 covering the grade, loudness, card editability and any approximations.

**2. Files into `Premiere/`:**

| Folder | What |
|---|---|
| `subtitles/` | Final SRTs for the Body and each hook, from the approved cues. Import in Premiere as caption tracks (File → Import, then drag to the sequence). The one-line rule and the "/" breaks are preserved |
| `cards/` | Card PNGs, hook text overlays and the end card |
| `footage/` | B-roll originals pulled from Frame.io, Drive or stock in step 3b. If they add up to more than about 2 GB, ask first whether the editor already has them locally |
| `music/` | The track the editor supplied, if any |
| `vo/` | A supplied VO file (mode B), if any |
| `fonts/` | The font files used, if they can be shared; otherwise a short note naming the font |

Upload each with `create_file` (`disableConversionToGoogleType: true`; binaries as a `base64Content` file reference, `sha256:<hex>:<path>`). Then write `README.md` at the root of `Premiere/` (job-files §7).

**Validate the XML:** it parses, ids are unique, each file is defined once, the sequence count is right, every `pathurl` points at a file that's in the package or at a known local path, and the SRTs pass the one-line check.

**Deliver:** give the Drive link to `Premiere/` in chat, with one line per folder that has files. Offer to test-import through the Premiere MCP if Premiere is open. Save the final checkpoint (`stage: "closed"`). Then write the approval usage row (§2).

## 2. Usage log (step 10)

The Team plan has no per-skill or per-member usage view, so this log is how Tim measures what a run costs. Claude can't see tokens, limits or spend, so the log records the workload Claude can count, plus the usage readings the user gives. **Logging never blocks, delays or replaces a delivery.**

**Stages.** Write one row per stage, holding only that stage's numbers, so a job's total is the sum of its rows:

- `v1`: preflight to v1 delivered (step 7);
- `round`: one feedback round, notes to v<N+1> (step 8);
- `approval`: the Premiere package (step 9);
- `stopped`: the run ended early after work had started (a blocking ❌ after downloads, the user abandons the job, an unrecoverable error). Say why in `notes`.

**Start of a stage**

1. Record `started` with `date -u +%FT%TZ`.
2. Ask for the before readings in one line, then carry on without waiting:
   > Before I start: what do your **current session** and **weekly** usage show on the Usage page in Settings? Reply like `12 / 40`, or `skip`.
3. Start a fresh `usage` block in the checkpoint with every counter at 0. On a resumed job, keep the job's earlier rows untouched.
4. If the checkpoint has rows in `usage_pending` (a Notion write that failed earlier), write them to Notion now (point 3 under End of a stage).

**Counters (kept in the checkpoint's `usage` block as you go)**

- `footage_clips`, `footage_min`: clips downloaded for the cut and their total minutes;
- `download_gb`: everything downloaded, footage and B-roll;
- `transcribed_min`: minutes run through faster-whisper;
- `broll_beats`, `broll_exact`, `broll_close`, `broll_placeholder`, `broll_candidates_checked`;
- `sequences_rendered`: sequences delivered this stage;
- `render_passes`: every FFmpeg render, including QC re-renders;
- `output_min`: total minutes of the delivered MP4s;
- `notes_actioned`: notes marked done or dismissed;
- `tool_calls_approx`: Claude's own count of tool calls this stage (label it approximate);
- `sessions`: 1, plus 1 each time the resume check picks the job up in a new chat.

**End of a stage**

1. Record `ended` and work out `wall_min`.
2. Ask for the after readings in the closing chat summary, in one line: "For the usage log: what do session and weekly show now?"
3. **Write the row to Notion** through the Notion connector (not the Notion token / `notionApi` tools): create a page in the **HP Editor Usage Log** database with `notion-create-pages`, parent `data_source_id` `42211884-e3c9-8199-90c2-000b878f1bf8` (database: https://app.notion.com/p/42211884e3c9814990ffcc9c7f80f1c0, on the HP Editor Skill Usage page). Fill the properties using the mapping below, with `allow_async: false` so the page URL comes back straight away. Record the URL in the checkpoint's `usage_rows`.
4. **If the Notion write fails,** don't retry in a loop and don't hold up the delivery. Put the row in the checkpoint's `usage_pending` (it's saved to Drive with the handoff), say in one line that it will sync next stage, and carry on. Before syncing a pending row, search the database for a page with the same Run title and Started time, so a row that reached Notion isn't added twice.
5. **When the after readings arrive** (a reply, or in the same message as the next stage's notes or approval): update the same Notion page with `notion-update-page`: the four readings, both deltas, and Notes if a reset was flagged. If the readings never arrive, leave them blank. Never estimate a reading.

**Row fields**

```
job,client,ticket,editor,ad_type,mode,category,stage,version,started,ended,wall_min,sessions,footage_clips,footage_min,download_gb,transcribed_min,broll_beats,broll_exact,broll_close,broll_placeholder,broll_candidates_checked,sequences_rendered,render_passes,output_min,notes_actioned,tool_calls_approx,session_before,session_after,session_delta,weekly_before,weekly_after,weekly_delta,notes
```

**Notion property mapping.** Number properties take numbers; leave a property out when its value is blank.

| Field | Notion property |
|---|---|
| (job + stage) | **Run** (title): `<job> · <stage>`, or `<job> · round v<N>` for a round |
| job, client, editor, ad_type, notes | Job, Client, Editor, Ad Type, Notes |
| ticket | Ticket |
| mode | Mode: `A Dialogue`, `B VO` or `C Text-led` |
| category | Category (select; a new Style Library category is added as a new option) |
| stage, version | Stage, Version |
| started, ended | `date:Started:start`, `date:Ended:start`, each with `is_datetime` 1 |
| wall_min, sessions | Wall min, Sessions |
| footage_clips, footage_min, download_gb, transcribed_min | Footage clips, Footage min, Download GB, Transcribed min |
| broll_beats, broll_exact, broll_close, broll_placeholder, broll_candidates_checked | B-roll beats, B-roll exact, B-roll close, B-roll placeholder, B-roll candidates checked |
| sequences_rendered, render_passes, output_min, notes_actioned, tool_calls_approx | Sequences rendered, Render passes, Output min, Notes actioned, Tool calls (approx) |
| session_before, session_after, session_delta | Session before %, Session after %, Session delta % |
| weekly_before, weekly_after, weekly_delta | Weekly before %, Weekly after %, Weekly delta % |

Notion sets **Logged** and **Run ID** itself.

- `editor`: the editor named on the ticket; otherwise the person running the job if they've said who they are; otherwise blank.
- `mode`: A, B or C (step 1). `category`: the Style Library category (step 2).
- **Deltas:** after minus before. If an after reading is lower than its before, the limit reset during the stage: leave that delta blank and put `session reset` or `weekly reset` in `notes`.
- `notes`: anything that skews the numbers, e.g. a style profile rebuild, a resumed chat that re-made proxies, a long wait for the line breaks, or other Claude work done during the stage.

**Usage summary.** When Tim asks for a usage summary or report, sync any pending rows first, then read the Notion database, which holds every editor's runs. Report in a few lines or a small table:

- the average session and weekly delta per stage, and per finished job (v1 + rounds + approval);
- the same split by mode, category and client, once there are at least 3 jobs in a group;
- which counters move with the deltas (e.g. transcribed minutes or render passes), as the likely cost drivers;
- how many rows have no readings, since those can't be counted.

With fewer than about 10 rows that have readings, say the numbers are early and may move.
