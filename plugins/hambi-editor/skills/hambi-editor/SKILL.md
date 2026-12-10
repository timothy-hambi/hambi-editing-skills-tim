---
name: hambi-editor
description: "Entry point for every Hambi edit. Reads the brief (Notion ticket, Frame links, raws, prompt), picks the right sub-skill (ai-production, ugc-edit, ugc-revision, iteration-editor, or hp-editor-agent as the fallback), runs it, and after every Render vN round uploads the MP4s to Frame.io stacked on the previous version through the plugin's frame-delivery step. Use whenever Tim or an editor says hambi-editor, shares an editor ticket or iteration ticket with footage, raws or a Frame link and asks to edit, cut, stitch, caption, revise, action comments, iterate or rough-cut an ad, shares an AI production ticket to generate and cut, or says Render vN / Approved vN on a job in progress."
---

# hambi-editor

The router for Hambi's editing sub-skills. It decides which sub-skill does the edit, lets that sub-skill run its own workflow, and owns the one shared step none of them do themselves: uploading each round to Frame.io.

```
brief ──► route ──► sub-skill (intake → sheet → Render vN → render → QC → deliver locally)
                                                             │
                                                             ▼
                                              frame-delivery (upload + stack)
                                                             │
                                          notes ◄────────────┘  … until Approved vN → handoff
```

## 1. Route the job

Read the brief before asking anything: the ticket's name, Ad Type and properties, the links given, and the user's words. Pick the first row that matches.

| # | Signal | Sub-skill |
|---|---|---|
| 1 | The user names a sub-skill ("ugc-edit", "iteration-editor", …) | That one |
| 1b | An **AI production** ticket or job: the ticket's Ad Type or name says AI, or it asks for generated footage (scene plan, AI scene breakdown, Kling, Seedance, Higgsfield, frames to generate), or the user says new AI project / continue an AI job | `ai-production` (it hands over to `hp-editor-agent` for the cut once every clip is approved) |
| 2 | Ticket named `Iteration_…`, Ad Type **Iterations**, a "Link to original", or a few changes to a finished or live ad (re-hook, re-VO, re-CTA, offer/BFCM angle, reorder) | `iteration-editor` |
| 3 | Frame.io comments to action on an existing **UGC / creator** edit ("action the comments", "do the amends", a Frame link to a commented version, no raw-footage brief) | `ugc-revision` |
| 4 | A **UGC / creator** ad cut from the creator's raw files plus a script or prompt, or one UGC part on its own ("just caption this", "add hook titles") | `ugc-edit` |
| 5 | Anything else: an HP ticket with a script table and footage, or an edit that fits none of the rows above | `hp-editor-agent` (fallback) |

- Comments to action on an **HP** edit go to `hp-editor-agent` (its feedback rounds), not `ugc-revision`.
- Comments on the rough cut of an **AI** job also go to `hp-editor-agent`; it sends notes that need a new generation back to `ai-production`.
- If two rows fit equally (e.g. creator footage but an HP-style script table), ask one question with the two options and say which you'd pick.
- Say the choice in one line ("Using ugc-edit: creator raws + script."), then load the sub-skill with the Skill tool (`hambi-editor:<name>`; otherwise read `../<name>/SKILL.md`) and follow it from its own first step.
- If a sub-skill hands over to another (e.g. `ugc-edit` → `ugc-revision`), carry across what's been collected and keep the same Frame step.

## 2. Let the sub-skill run

The sub-skill owns intake, preflight, the cut or change sheet, the render, QC, delivery (in chat, plus `Exports vN`, `work\spec.json` and Edit Review where the sub-skill keeps local copies; `ugc-edit` keeps only `work\` files locally, since every round is on Frame) and the Premiere handoff. Don't duplicate or shortcut any of it. Sub-skills make no Frame.io writes; they read from Frame (footage, comments, originals) only.

## 3. After every rendered round: upload to Frame

When the sub-skill has rendered a round on `Render vN`, passed QC and delivered it locally, load `hambi-editor:frame-delivery` (otherwise read `../frame-delivery/SKILL.md`) and run it with the round handoff it lists. Then return the per-file Frame lines to the sub-skill's round summary.

- Upload only after QC passes (and, for iterations, after the lock check passes). A failed QC never reaches Frame.
- QC is the shared step in `references/qc-checklist.md` (with `scripts/qc_check.py`), run by every sub-skill after every render. Check its QC table is in the round summary before running the Frame step.
- Only the files that changed this round go up.
- `ai-production` also hands each batch of generated clips to `frame-delivery` (job type `ai-clips`, to `CM#` › `INT` › `AI` › `C#` › `Generated`) once they're checked, before clip approval. There's no render or QC step for those; its own frame checks apply.
- `Approved vN` never triggers an upload: the approved version is already on Frame from its round. It triggers the sub-skill's final handoff only.
- If the upload fails (proxy refuses the PUTs, connection reset), don't loop. The round is still delivered locally; say which files go into which Frame folder by hand and carry on.

## 4. Sign-off words

The same everywhere in the plugin (details in `frame-delivery`):

- `Render vN`: the sheet is signed off. Render, QC, deliver, upload.
- `Approved vN`: the concept is signed off. Final handoff, no new render, no upload.
- A bare "approved" or "render" with no version: ask which version.

## 5. Resuming a job

If the user comes back with notes, `Render vN` or `Approved vN` and the workspace has no `spec.json`, route the same way as section 1 (the ticket and links tell you the sub-skill), then follow that sub-skill's resume check. The Frame destination and earlier file/stack IDs are in `spec.json` `frame`, so later rounds stack onto the same place.

## Shared sources

All sub-skills read the house rules from the `hambi-editing-skills-tim` repo (synced into the Project; local clone `D:\Hambi\03. Claude\hambi-editing-skills-tim\hambi-editing-skills-tim\`): `standards/editing-standards.md`, `standards/ugc-standards.md` (UGC only) and `brand-hubs/<client>.md`. Order of authority: ticket → client rules → house standards.

**Finding the repo (every run, every sub-skill).** The plugin works in any chat, inside or outside the Project, so find the repo in this order and use the first that works. Say in one line which copy you used.

1. **The Project copy:** if this chat is in a Project with the repo synced, read the files with the Projects tool (`project_read`).
2. **The local clone:** if the chat is linked to the editor's computer, read `D:\Hambi\03. Claude\hambi-editing-skills-tim\hambi-editing-skills-tim\`. It may hold changes not yet pushed, so it beats GitHub when both are reachable outside the Project.
3. **GitHub (public):** otherwise, clone the latest copy into the workspace: `git clone --depth 1 https://github.com/timothy-hambi/hambi-editing-skills-tim hambi-repo`, then read `hambi-repo/standards/` and `hambi-repo/brand-hubs/`. If the clone fails, fetch the raw files with WebFetch from `https://raw.githubusercontent.com/timothy-hambi/hambi-editing-skills-tim/main/<path>`.
4. **None reachable:** stop and say so. Never plan, render or QC an edit without the house standards.

The Style Library (`D:\Hambi\03. Claude\Style Library\`) and the Edit Review app are local only: without the linked computer, say so in one line and carry on without them. Standards changes are still written to the local clone (or offered as a GitHub step), never only to a workspace copy, which is thrown away.

Plugin-level rules shared by more than one sub-skill live in this skill's `references/`:

- `references/cut-and-subtitles.md`: take picking, tightening, hook/body structure, subtitle cue rules, and the timecode and subtitle helpers (used by `hp-editor-agent`; UGC rules in `ugc-edit` win on UGC edits). Sub-skills read it when they reach those steps; routing doesn't need it.
- `references/qc-checklist.md` + `scripts/qc_check.py`: the shared QC step every sub-skill runs after every render (technical checks, frame strips at every cut and text change, 100% close-ups of every card and emoji, text-gap check, sheet-vs-render evidence).
