# hambi-editor

**Status:** v0.2.0, in testing
**Owner:** Tim Tamon (Post Production Lead, Systems)

One entry point for every Hambi edit. Say "hambi-editor" (or just share a ticket and ask for the edit) and it:

1. **Reads the brief and picks the sub-skill** for the job.
2. **Runs that sub-skill** for the edit itself: sheet, `Render vN`, render, QC, local delivery, feedback rounds, `Approved vN` handoff.
   QC is one shared step (`skills/hambi-editor/references/qc-checklist.md` + `scripts/qc_check.py`) that every sub-skill runs after every render, so the bar is the same for all of them.
3. **Uploads every rendered round to Frame.io**, stacked on the previous version, so comments can be compared. The sub-skills don't upload themselves; the plugin does it once, the same way for all of them.

## Sub-skills

| Skill | Used for |
|---|---|
| `ai-production` | AI ads from a Notion ticket: scene plan with a model per shot, Nano Banana Pro stills, Kling 4.0 / Seedance 2.5 clips on Higgsfield (or Kie), each clip round uploaded to Frame, then hands the approved clips to `hp-editor-agent` for the cut. Approvals are given in chat and recorded per shot. Based on Raygen's hambi-ai-production |
| `ugc-edit` | UGC / creator ad edited from the raws and a script: stitch, TikTok-native captions and headlines, optional music and Brand Guide |
| `ugc-revision` | Actioning Frame.io comments on an existing UGC edit |
| `iteration-editor` | Iterations of a running ad, with a lock check that proves nothing else moved |
| `hp-editor-agent` | HP rough cuts from a ticket and footage. Also the fallback when an edit doesn't match any other sub-skill |
| `frame-delivery` | The shared Frame.io upload step (also usable on its own: "upload v3 to Frame") |

Shared rules for picking takes, tightening and subtitles live in `skills/hambi-editor/references/cut-and-subtitles.md` (moved from the retired premiere-script-prompt; captions follow C8: script punctuation and grammar).

## Where each round lands on Frame

| Job | Destination |
|---|---|
| UGC from scratch | `Edit` folder next to the raws folder |
| UGC revision | Stacked on the video with the comments |
| HP | `CM#` › `INT` › `HP` › `C#` (missing folders created) |
| AI generated clips | `CM#` › `INT` › `AI` › `C#` › `Generated` (one stack per shot; regenerations stack) |
| AI rough cut | `CM#` › `INT` › `AI` › `C#` (stacked per hook) |
| Iteration | Editor uploads v1 by hand and shares the link; v2 onwards stacked on it |

Only MP4s go to Frame. XML, SRTs, cards and music stay on your computer, and so do AI stills, review reels and shot maps.

AI projects are saved on your computer under `D:\Hambi\03. Claude\AI Production\<year>\<MM. Month>\`. First run: say "run the ai-production setup" in Cowork (needs the Higgsfield connector).

## Sign-off words

- `Render vN`: sheet approved, render the round (and upload it).
- `Approved vN`: concept signed off, final Premiere handoff. No new upload.

## Adding a sub-skill

Add `skills/<name>/SKILL.md`, add a row to the routing table in `skills/hambi-editor/SKILL.md`, run the shared QC step after every render, and end the sub-skill's round with a handoff to `frame-delivery` instead of its own upload. Bump the version in `.claude-plugin/plugin.json`.
