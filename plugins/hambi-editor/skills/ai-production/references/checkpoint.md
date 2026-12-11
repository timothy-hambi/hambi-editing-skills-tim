# Checkpoint, approvals and file naming

## Where things live
The cloud workspace is thrown away between sessions, so **the project folder on the user's computer is the saved state.**
- Workspace copy: `/home/claude/ai-jobs/<year>/<MM. Month>/<Client> <CM> <C#> AI Production/`
- Computer copy: `<ai_production_root>\<year>\<MM. Month>\<Client> <CM> <C#> AI Production\` (`ai_production_root` from the editor's setup file; Tim's is `D:\Hambi\03. Claude\AI Production`)
- Drive copy of the saved state: `CLAUDE EDIT / <CLIENT> / <CLIENT> CM<n> / <CLIENT> CM<n> AI C<n> / work/` (`../../hambi-editor/references/job-files.md` §2–3). This is what lets another chat, or another editor's computer, see where the project stands.
- Relative paths are identical in both. A file at `Source Images/Body/x.png` in the workspace is committed to `<computer folder>\Source Images\Body\x.png`.

**Commit after every stage and before every wait on a person:** `SendUserFile` (`display: attach`) each new or changed file to get its fileUuid, then `device_commit_files` with that fileUuid and the matching computer path. Script-made files can't be committed by `stagedPath` (HTTP 400), so always go through the fileUuid. Up to 50 files per commit call.

What to commit each time: `PROJECT.md`, `Agent/approvals.json`, the latest checkpoint, the latest scene plan (`.md` and `.json`), new prompts and sidecars, new stills, new clips, review sheets, and anything in `Agent/handoff/`. Never commit API key files.

**Then save the Drive copy** into the job's `work/` folder, as new files named with the job-files `<stamp>` (§3; Drive can't overwrite, and running numbers clash between chats): `checkpoint_<stamp>.json`, `approvals_<stamp>.json`, `PROJECT_<stamp>.md`, and the scene plan `.md`/`.json` when it changed. Stills and clips don't go to Drive; they're on the computer, and the clips are also on Frame (`Generated`) and at their Higgsfield result URLs. Read Drive copies back with `download_file_content`, never `read_file_content`.

## Two records, two jobs
- **Approvals** (`Agent/approvals.json`): the approved plan, each shot's approved frame and model, extra-generation allowances, job IDs and status, and approved clips. Written only by `scripts/approvals.py`, never by hand. Every entry holds who approved and their exact words.
- **Checkpoint** (`Agent/<Client>_<C#>_Checkpoint_v###.json`): everything needed to resume. Save a new version at the end of each stage and before any long wait. Never overwrite an earlier version.

## Checkpoint contents
```json
{
  "project": "Zima CM5 C13",
  "updated_at": "...",
  "stage": "intake | scene_plan | song | foundations | scene_frames | video | handoff | edit | regeneration",
  "paths": { "workspace": "/home/claude/ai-jobs/...", "device": "<ai_production_root>\\...", "drive": "CLAUDE EDIT/<CLIENT>/<CLIENT> CM5/<CLIENT> CM5 AI C13",
             "approvals": "Agent/approvals.json" },
  "sources": { "ticket": "notion url", "ticket_intake": "Agent/..._Intake_v001.json" },
  "script_and_plan": { "approved_plan": "Agent/..._Scene_Plan_v002.md", "plan_json": "Agent/..._Scene_Plan_v002.json",
                       "approved_at": "...", "approved_by": "Tim" },
  "audio": { "source": "Source Audio/...", "transcript": "Agent/...", "ranges": [ { "id": "H1", "in_s": 0.0, "out_s": 4.8 } ],
             "listening_review": "pending" },
  "shots": [ { "id": "B03", "section": "Body", "frames": ["Source Images/Body/..._first_v002.png"],
               "frame_url": "higgsfield result url", "model": "kling4_0", "prompt_file": "Agent/prompts/B03_v001.txt",
               "video": "Source Assets/Body/..._v001.mp4" } ],
  "handoff": { "shot_map": "Agent/handoff/AI_Shot_Map_v001.json", "edit_job": "<Seq base>", "handed_off_at": "..." },
  "unresolved": [ "B07 frame refused; needs revised direction" ],
  "next_action": "One exact sentence: what to do next and what it's waiting on.",
  "next_chat": {"model": "Sonnet", "effort": "medium", "why": "clip rounds are mostly submitting and recording approvals"}
}
```
Job IDs and status live in `approvals.json`; the checkpoint points to it instead of copying them.

## Resuming in a new session
1. Find the project folder on the computer (`device_list_dir` on `<ai_production_root>\` by year and month, or the path the user gives). If it isn't there (another computer, or the folder was moved), find the job's Drive `work/` folder instead, download the newest checkpoint (by `modifiedTime`, `parentId` = work), the newest `approvals_*.json`, `PROJECT_*.md` and scene plan, rebuild the project folder from them, and re-download the approved clips from Frame (`Generated`) or their Higgsfield result URLs as the next step needs them.
2. Stage `PROJECT.md`, `Agent/approvals.json`, the latest checkpoint and the latest scene plan (`.md` and `.json`), plus the approved stills the next step needs as references. Stage clips only when the next step uses them (review reel, hand-off).
3. Rebuild the workspace copy at the same relative paths (`device_stage_files` puts files under `/mnt/user-data/uploads/<folder>/`; copy them into the workspace project folder).
4. Say in one line which stage you're resuming and carry on from `next_action`.
5. If the checkpoint says `handoff` or `edit`, the edit belongs to hp-editor-agent: load `hambi-editor:hp-editor-agent` and follow its resume check. Its edit state is in the same Drive `work/` folder (its own `checkpoint_<stamp>.json` and `spec_v<N>_<chat>.json`).

## Naming
- Shot IDs: `H1-01`… for hooks, `B01`… for body, `C01`… for CTA. Lip-sync passes `<Shot>-LS`. Same ID everywhere: approvals, prompt files, image and video filenames, review sheets, the shot map.
- Stills: `<Client>_<C#>_<Shot>_<first|last>_v###.png` in `Source Images/<Section>/`.
- Videos: `<Client>_<C#>_<Shot>_v###.mp4` in `Source Assets/<Section>/`.
- Prompts: `Agent/prompts/<Shot>_<first|last|video>_v###.txt`, one per generation.
- Scene plans: `Agent/<Client>_<C#>_Scene_Plan_v###.md` plus the matching `.json`.
- Review sheets: `Agent/review/<Client>_<C#>_<Stage>_Review_v###.(html|jpg|mp4)`.
- Never overwrite. A change is a new version number.
