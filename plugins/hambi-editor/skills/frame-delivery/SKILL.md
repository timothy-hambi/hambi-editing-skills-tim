---
name: frame-delivery
description: "The hambi-editor plugin's shared Frame.io upload step. Uploads each rendered edit round (MP4s only) to the right Frame.io folder for the job type and stacks it on the previous version: UGC from scratch → Edit folder next to the raws; UGC revision → stacked on the commented video; HP → CM# › INT › HP › C#; AI production → generated clips to CM# › INT › AI › C# › Generated (one stack per shot) and AI rough-cut rounds to CM# › INT › AI › C#; iterations → Claude asks for the Frame folder link and uploads v1 there, later rounds stacked on it; any job whose folder can't be worked out → ask for a Frame folder link. Also holds the sign-off words (Render vN, Approved vN). Runs after every Render vN round from ugc-edit, ugc-revision, hp-editor-agent or iteration-editor, after every clip review round from ai-production, and on its own when Tim or an editor says 'upload v3 to Frame', 'stack this on v2', 'push this round to Frame' or 'frame-delivery'."
---

# Frame.io delivery

Every rendered round goes to Frame.io, stacked on the version before it, so reviewers can compare v<N> against the comments left on v<N-1>. This is the only place in the hambi-editor plugin that writes to Frame. The sub-skills (`ugc-edit`, `ugc-revision`, `iteration-editor`, `hp-editor-agent`, `ai-production`) render or generate, check and deliver in chat, then hand the round here.

**Helper agent.** Steps 1–3 are mechanical, so when the Agent tool is available, run them in a helper agent on `haiku` with a self-contained brief (see `../hambi-editor/references/job-files.md` §6): the round handoff below, the recorded `frame` block and this file's rules. Ask it to return one line per file and the `{v, file_id, stack_id}` records, then write those into `spec.json` yourself. If the Agent tool isn't available, run the steps inline.

## 0. The round handoff

A sub-skill hands over a round after `Render vN`, once QC has passed and the files are delivered in chat. `ai-production` hands over each batch of generated clips once they're downloaded and checked, before asking for clip approval, so the review can happen on Frame too. Collect these from it (most are already in `spec.json`):

| Field | What it is |
|---|---|
| `job_type` | `ugc-edit`, `ugc-revision`, `hp`, `iteration`, `ai-clips` (generated clips from `ai-production`) or `ai` (rough-cut rounds of an AI job from `hp-editor-agent`) |
| `client` | Client name, as on the ticket |
| `version` | `N` for this round. For `ai-clips`, each file's own version (`_v###` in its name) |
| `files` | One entry per hook or variation: `{key: "H1" / "V1" / "Body", export_name, local_path}`. For `ai-clips`, one entry per shot: `{key: "<shot ID>", export_name, local_path}`. `local_path` is the workspace render (e.g. `out/<name>.mp4`), never the copy in `/mnt/user-data/outputs/` |
| `spec_path` | Path to the workspace `spec.json` (saved to the job's Drive `work/` folder with the round's handoff). For `ai-clips`: the project's `Agent/approvals.json`, which holds the `frame` record instead |
| `destination hints` | `ugc-edit`: the Frame link to the raws folder. `ugc-revision`: the Frame link of the commented video per hook. `hp`: the ticket's Campaign (CM#) and Concept # (C#). `iteration`: the Frame folder link the editor gives for v1, or the recorded files from v2 on. `ai-clips` and `ai`: the ticket's Campaign (CM#) and Concept # (C#) |

Only files that changed this round are listed. If a field is missing and isn't in `spec.json`, ask for it in one line; don't guess a folder.

When the user asks for the upload on its own ("upload v3 to Frame", "stack this on v2"), build the handoff from their message and the job's `spec.json`, then carry on from step 1.

When the step finishes, give the sub-skill back one line per file (name, version, Frame link, "stacked on v<N-1>" when it was) so it can put them in its round summary.

## Sign-off words

The same two words in every editing skill:

| Word | When | What happens |
|---|---|---|
| `Render vN` | The cut sheet / change sheet is signed off | Render the round, QC, deliver, then upload to Frame and stack it (this file) |
| `Approved vN` | The concept is signed off, no more notes | Final handoff: Premiere XML and project files, usage log, close-out. No new render and no new upload |

- Plain "approved" or "render" with no version: ask which version. Never guess.
- Notes or tweaks in place of either word: revise the sheet (or the edit) and ask again.
- `Approved vN` never re-uploads. The version on Frame is already the approved one.

## 1. Where the files land

Pick the destination by job type. Record it in `spec.json` `frame` on the first upload and reuse it for every later round.

| Job | Destination |
|---|---|
| **UGC from scratch** (`ugc-edit`) | A folder called **`Edit`** inside the folder that holds the raws folder, i.e. a sibling of `RAWS`. Create it if it doesn't exist. |
| **UGC revision** (`ugc-revision`) | Stacked on the video that carries the comments being actioned, in its own folder. One stack per hook. |
| **HP** (`hp-editor-agent`) | The client's project: `CM#` › `INT` › `HP` › `C#`. Create any folder in that path that doesn't exist yet. |
| **AI generated clips** (`ai-production`, `ai-clips`) | `CM#` › `INT` › `AI` › `C#` › `Generated`. One stack per shot ID: a regenerated shot (`_v002`) stacks on its earlier take. Create any missing folder. |
| **AI rough cut** (`hp-editor-agent` on an AI job, `ai`) | `CM#` › `INT` › `AI` › `C#`, next to `Generated`, stacked per hook like HP. |
| **Iteration** (`iteration-editor`) | Iterations live in a folder that varies, so once v1 passes the lock check, **Claude asks for the Frame folder link** and uploads v1 there. From v2 on, Claude stacks each round on its v1 file. |

How to resolve each one:

- **UGC from scratch:** take the raws folder from the job (the Frame link given for the raws), `get_folder` it, and use its `parent_id`. List that parent's child folders; use an existing `Edit` folder or create one with `change_structure` `create_folder`.
- **UGC revision:** the commented video comes from the Frame link on the ticket or in the prompt (`/view/<file_id>`, or the Frame Link property). `get_file` it. If it's already in a version stack (`parent_id` is a stack), stack onto that stack; otherwise create a stack with it (step 3). If the hooks are separate files, match each hook to its own file by the hook designation in the name.
- **Iteration:** after v1 is delivered in chat, ask in one line: "Paste the Frame folder link for these variations and I'll upload them." `get_folder` the link (a `/view/<file_id>` link to a file in the folder works too: use its `parent_id`), record it as the destination in `spec.json` `frame`, and upload v1 there as new files (step 3). From v2 on, stack onto each variation's file like any other round. Until the link arrives, upload nothing anywhere.
- **AI clips and AI rough cut:** same walk as HP below, with `AI` in place of `HP`; for clips, go one level further into `Generated`. Record the destination in `approvals.json` `frame` (clips) or `spec.json` `frame` (rough cut).
- **HP:** find the client's Frame project (`read_context` `include=["projects"]`, match the client name; ask if more than one fits). Walk the root folder by name: `CM<n>` (from the ticket's Campaign), then `INT`, then `HP`, then `C<n>` (Concept #). Create each missing folder in turn. Never rename or move an existing folder that is close but not exact (e.g. `CM 10`); ask instead.

- **Fallback for every job type:** if the destination can't be worked out (no Campaign or Concept # on the ticket, no Frame project for the client, a raws link that isn't on Frame, a near-miss folder name), don't guess and don't create a folder: ask "Paste the Frame folder link for this round and I'll upload there", then record it in `spec.json` `frame` so later rounds stack in the same place.

Call `mandatory_init` once per conversation (Hambi account `eb4ebb8d-7328-4a67-b3ac-aa654a019fd1`). Show the folder path in the chat line for the round.

## 2. Find the earlier version

Match by the export name without its `_v<N>` suffix (e.g. `Voy_C10_HowYouAct_H1`, or `Zima_C13_B03` for an AI clip). One stack per hook, variation or shot; never stack two different hooks or shots together.

- `spec.json` `frame.uploaded.<H>` (or `approvals.json` `frame.uploaded.<shot>` for AI clips) has a `stack_id`: stack onto it.
- It has only a `file_id` (v1 was a single file): create the stack with `[old_file_id, new_file_id]`.
- Nothing recorded: `list_folder_children` on the destination (save large results to disk) and match by name. Nothing found: upload as a new file.
- UGC revision: the commented video is the earlier version, whatever its name.

## 3. Upload and stack

For each MP4:

1. `upload_media` `action: "file"` with `folder_id`, `local_path` and `file_size` (`wc -c < FILE`). Use the workspace render (e.g. `out/<name>.mp4`), not the copy in `/mnt/user-data/outputs/`: the outputs copy can differ in size from the render, which fails the upload script's size check.
2. PUT the parts with the returned plan (`curl -fsS -L -X PUT` per part, parallel). A failed part is re-PUT to the same URL. Never call `upload_media` again for the same file: each call creates a duplicate.
3. `get_upload_status` until `upload_complete`.
4. Stack:
   - **Existing stack:** `manage_assets` `move_file` with `parent_id` = the stack id. The new file becomes the current version.
   - **Single earlier file:** `manage_versions` `create_version_stack` with `[old_file_id, new_file_id]`, oldest first. The earlier file has to be in the same folder as the stack; for UGC revision, upload into the commented video's folder for this reason.
5. Record `{"v": N, "file_id": "…", "stack_id": "…"}` in `spec.json` `frame.uploaded.<H>`. The sub-skill saves it to Drive with the round's handoff (`../hambi-editor/references/job-files.md` §3). For AI clips, record it with `python3 ../ai-production/scripts/approvals.py frameio --shot <ID> --v <N> --file-id … [--stack-id …] [--folder-id …]`; `ai-production` saves `approvals.json` with its checkpoint.

If the PUTs are refused (proxy 403, connection reset), don't loop: the round is already in chat, so tell the user which files go into which folder by hand.

## 4. Rules

- Only MP4s go to Frame. XML, SRTs, cards, music, fonts and READMEs go to the job's Drive `Premiere/` folder on approval (`../hambi-editor/references/job-files.md` §7). For AI jobs, stills, review reels and the shot map stay out of Frame too; only the generated clips go up.
- Never delete, rename, move, comment on, resolve or share anything already in Frame. The only writes are: creating the destination folders above, uploading the round's MP4s, and stacking them.
- Never overwrite a version on Frame. A re-render of the same round is uploaded as the next `vN`.
- In chat, one line per hook: name, version, Frame link, and "stacked on v<N-1>" when it was.
