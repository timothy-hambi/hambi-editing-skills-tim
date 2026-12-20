# hambi-editor

**Status:** v0.5.0, in testing
**Owner:** Tim Tamon (Post Production Lead, Systems)

One entry point for every Hambi edit. Say "hambi-editor" (or just share a ticket and ask for the edit) and it:

1. **Reads the brief and picks the sub-skill** for the job.
2. **Runs that sub-skill** for the edit itself: sheet, `Render vN`, render, QC, delivery in chat, feedback rounds (Frame comments or chat), `Approved vN` handoff.
   QC is one shared step (`skills/hambi-editor/references/qc-checklist.md` + `scripts/qc_check.py`) that every sub-skill runs after every render, so the bar is the same for all of them.
3. **Uploads every rendered round to Frame.io**, stacked on the previous version, so comments can be compared. The sub-skills don't upload themselves; the plugin does it once, the same way for all of them.
4. **Saves the job to the CLAUDE EDIT shared drive after every round**, so any chat, on any computer, can pick it up with "pick up where we left off". At natural breaks it suggests a new chat and the model to use for the next stage.

## Sub-skills

| Skill | Used for |
|---|---|
| `ai-production` | AI ads from a Notion ticket: scene plan with a model per shot, Nano Banana Pro stills, Kling 4.0 / Seedance 2.5 clips on Higgsfield (or Kie), each clip round uploaded to Frame, then hands the approved clips to `hp-editor-agent` for the cut. Approvals are given in chat and recorded per shot. Based on Raygen's hambi-ai-production |
| `ugc-edit` | UGC / creator ad edited from the raws and a script: stitch, TikTok-native captions and headlines, optional music and Brand Guide |
| `ugc-revision` | Actioning Frame.io comments on an existing UGC edit |
| `iteration-editor` | Iterations of a running ad, with a lock check that proves nothing else moved |
| `hp-editor-agent` | HP rough cuts from a ticket and footage. Also the fallback when an edit doesn't match any other sub-skill |
| `find-footage` | Read-only footage search: the footage library first (logged shots with descriptions, actions, SKUs and transcripts), then the client's Frame.io and Google Drive for raws, B-roll and approved UGC, returned as one Exact / Close / Not found table. Standalone, and used by `hp-editor-agent` (B-roll), `ugc-edit`, `ugc-revision` and `iteration-editor` when they need footage found |
| `footage-library` | Logs a client-month of Frame footage into the footage library (one CSV per client-month: Frame link, product/flavour, shot description, actions, keywords, transcripts) that `find-footage` searches first. Logs new months, runs the weekly sync, fixes rows; claims each month on the `FOOTAGE LIBRARY - CLAUDE` shared drive (status kept as properties on the month's CSV) so it's never logged twice, and needs no computer or connected folder |
| `frame-delivery` | The shared Frame.io upload step (also usable on its own: "upload v3 to Frame") |

Shared references live in `skills/hambi-editor/references/`: `shared-rules.md` (sign-off words, finding the standards, Frame read-only rules, feedback rounds, sorting notes into the standards), `render.md` (FFmpeg settings), `job-files.md` (Drive, handoff, resume), `qc-checklist.md` (QC after every render) and `cut-and-subtitles.md` (take picks, tightening, subtitles; the helper code is in `scripts/timecode.py` and `scripts/subtitles.py`).

## Where each round lands on Frame

| Job | Destination |
|---|---|
| UGC from scratch | `Edit` folder next to the raws folder |
| UGC revision | Stacked on the video with the comments |
| HP | `CM#` › `INT` › `HP` › `C#` (missing folders created) |
| AI generated clips | `CM#` › `INT` › `AI` › `C#` › `Generated` (one stack per shot; regenerations stack) |
| AI rough cut | `CM#` › `INT` › `AI` › `C#` (stacked per hook) |
| Iteration | Claude asks for the Frame folder link and uploads v1 there; v2 onwards stacked on it |
| Anything it can't place | Claude asks for a Frame folder link instead of guessing |

Only MP4s go to Frame. AI stills, review reels and shot maps stay on your computer.

## Where job files land on Drive (CLAUDE EDIT shared drive)

```
CLAUDE EDIT/
├── BIOMEL/
│   └── BIOMEL CM5/
│       └── BIOMEL CM5 HP C6/          (format HP, UGC or AI before the C#)
│           ├── work/                  spec_vN_<chat>.json, checkpoint_<time>_<chat>.json, asr.json, sheets, _superseded/
│           └── Premiere/              on Approved vN: XML, README, cards/ fonts/ music/ vo/ footage/ subtitles/
├── ITERATIONS/
│   └── <exact ticket title, with / \ : * ? " < > | replaced by ->/
└── _SETUP/                            one setup file per editor (Drive for desktop path, raws folder, Style Library)
```

Full rules: `skills/hambi-editor/references/job-files.md`. Every editor needs to be a **Content manager** on CLAUDE EDIT, and should sync it with Google Drive for desktop, with the project folder set to Available offline (or Mirror mode), so the XML opens linked.

AI projects are saved on your computer under the AI Production folder in your setup file (Tim's: `D:\Hambi\03. Claude\AI Production\<year>\<MM. Month>\`), with each checkpoint also saved to Drive. First run: say "run the ai-production setup" in Cowork (needs the Higgsfield connector).

## Sign-off words

- `Render vN`: sheet approved, render the round (and upload it).
- `Approved vN`: concept signed off, final Premiere handoff. No new upload.

## Adding a sub-skill

Add `skills/<name>/SKILL.md`, add a row to the routing table in `skills/hambi-editor/SKILL.md`, point it at `shared-rules.md` and `render.md` instead of restating them, run the shared QC step after every render, end the sub-skill's round with a handoff to `frame-delivery` instead of its own upload, and save and resume job files with `skills/hambi-editor/references/job-files.md`. Bump the version in `.claude-plugin/plugin.json`.
