---
name: hambi-editor
description: "Entry point for every Hambi edit. Reads the brief (Notion ticket, Frame links, raws, prompt), picks the right sub-skill (ai-production, ugc-edit, ugc-revision, iteration-editor, or hp-editor-agent as the fallback), runs it, after every Render vN round uploads the MP4s to Frame.io stacked on the previous version through the plugin's frame-delivery step, and saves each round to the CLAUDE EDIT shared drive so a new chat can pick the job up. Use whenever Tim or an editor says hambi-editor, shares an editor ticket or iteration ticket with footage, raws or a Frame link and asks to edit, cut, stitch, caption, revise, action comments, iterate or rough-cut an ad, shares an AI production ticket to generate and cut, or says Render vN / Approved vN on a job in progress."
---

# hambi-editor

The router for Hambi's editing sub-skills. It decides which sub-skill does the edit, lets that sub-skill run its own workflow, and owns the shared steps: uploading each round to Frame.io, and the job files on Google Drive (folders, handoff, resume) in `references/job-files.md`.

```
brief ──► route ──► sub-skill (intake → sheet → Render vN → render → QC → deliver in chat → save to Drive)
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
- Say the choice in one line with the recommended model for the first stage (`references/job-files.md` §5), e.g. "Using ugc-edit: creator raws + script. Recommended: Sonnet, medium." If this chat is on a costlier model than recommended, add that a new chat on the recommended one would cost less, then carry on unless the user wants to switch. Then load the sub-skill with the Skill tool (`hambi-editor:<name>`; otherwise read `../<name>/SKILL.md`) and follow it from its own first step.
- If a sub-skill hands over to another (e.g. `ugc-edit` → `ugc-revision`), carry across what's been collected and keep the same Frame step.

## 2. Let the sub-skill run

The sub-skill owns intake, preflight, the cut or change sheet, the render, QC, delivery in chat and the Premiere handoff. Every sub-skill saves its job files the same way, in `references/job-files.md`: the Drive folder path, the handoff saved after every round, the resume check, the new-chat suggestion and the `Premiere/` package on approval. There is no Edit Review app any more: renders are reviewed on Frame.io, and notes come from Frame comments or chat. Don't duplicate or shortcut any of it. Sub-skills make no Frame.io writes; they read from Frame (footage, comments, originals) only.

## 3. After every rendered round: upload to Frame

When the sub-skill has rendered a round on `Render vN`, passed QC and delivered it in chat, load `hambi-editor:frame-delivery` (otherwise read `../frame-delivery/SKILL.md`) and run it with the round handoff it lists. Then return the per-file Frame lines to the sub-skill's round summary.

- Upload only after QC passes (and, for iterations, after the lock check passes). A failed QC never reaches Frame.
- QC is the shared step in `references/qc-checklist.md` (with `scripts/qc_check.py`), run by every sub-skill after every render. Check its QC table is in the round summary before running the Frame step.
- Only the files that changed this round go up.
- `ai-production` also hands each batch of generated clips to `frame-delivery` (job type `ai-clips`, to `CM#` › `INT` › `AI` › `C#` › `Generated`) once they're checked, before clip approval. There's no render or QC step for those; its own frame checks apply.
- `Approved vN` never triggers an upload: the approved version is already on Frame from its round. It triggers the sub-skill's final handoff only.
- If the upload fails (proxy refuses the PUTs, connection reset), don't loop. The round is still delivered in chat; say which files go into which Frame folder by hand and carry on.
- After the Frame step, the sub-skill saves the round's handoff to Drive (`references/job-files.md` §3) and checks whether to suggest a new chat (§5).

## 4. Sign-off words

The same everywhere in the plugin (details in `frame-delivery`):

- `Render vN`: the sheet is signed off. Render, QC, deliver, upload.
- `Approved vN`: the concept is signed off. Final handoff, no new render, no upload.
- A bare "approved" or "render" with no version: ask which version.

## 5. Resuming a job

If the user comes back with "pick up where we left off", notes, `Render vN` or `Approved vN` and the workspace has no `spec.json`, route the same way as section 1 (the ticket, the job code or the checkpoint's `skill` tells you the sub-skill), then run the resume check in `references/job-files.md` §4. It finds the job's folder on the CLAUDE EDIT drive, loads the newest checkpoint and spec, and carries on from `next_action`. The Frame destination and earlier file/stack IDs are in `spec.json` `frame`, so later rounds stack onto the same place.

## Shared sources

All sub-skills read the house rules from the `hambi-editing-skills-tim` repo (synced into the Project; local clone `D:\Hambi\03. Claude\hambi-editing-skills-tim\hambi-editing-skills-tim\`): `standards/editing-standards.md`, `standards/ugc-standards.md` (UGC only) and `brand-hubs/<client>.md`. Order of authority: ticket → client rules → house standards.

**Finding the repo (every run, every sub-skill).** The plugin works in any chat, inside or outside the Project, so find the repo in this order and use the first that works. Say in one line which copy you used.

1. **The Project copy:** if this chat is in a Project with the repo synced, read the files with the Projects tool (`project_read`).
2. **The local clone:** if the chat is linked to the editor's computer and they have a clone (Tim's: `D:\Hambi\03. Claude\hambi-editing-skills-tim\hambi-editing-skills-tim\`), read it. It may hold changes not yet pushed, so it beats GitHub when both are reachable outside the Project.
3. **GitHub (public):** otherwise, clone the latest copy into the workspace: `git clone --depth 1 https://github.com/timothy-hambi/hambi-editing-skills-tim hambi-repo`, then read `hambi-repo/standards/` and `hambi-repo/brand-hubs/`. If the clone fails, fetch the raw files with WebFetch from `https://raw.githubusercontent.com/timothy-hambi/hambi-editing-skills-tim/main/<path>`.
4. **None reachable:** stop and say so. Never plan, render or QC an edit without the house standards.

The Style Library is local only, at the path in the editor's setup file (`references/job-files.md` §8): without the linked computer or the path, say so in one line and carry on without it. Standards changes are still written to the local clone (or offered as a GitHub step), never only to a workspace copy, which is thrown away.

Plugin-level rules shared by more than one sub-skill live in this skill's `references/`:

- `references/job-files.md`: the CLAUDE EDIT Drive folder rules, the handoff saved after every round, the resume check, when to suggest a new chat and on which model, helper agents, the `Premiere/` package and the editor setup file. Every sub-skill follows it.

- `references/cut-and-subtitles.md`: take picking, tightening, hook/body structure, subtitle cue rules, and the timecode and subtitle helpers (used by `hp-editor-agent`; UGC rules in `ugc-edit` win on UGC edits). Sub-skills read it when they reach those steps; routing doesn't need it.
- `references/qc-checklist.md` + `scripts/qc_check.py`: the shared QC step every sub-skill runs after every render (technical checks, frame strips at every cut and text change, 100% close-ups of every card and emoji, text-gap check, sheet-vs-render evidence).
