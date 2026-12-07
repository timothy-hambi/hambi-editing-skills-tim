# Category 7: Upload the export to Frame.io

Runs when the user approves a render ("approved", "send it to Frame", "upload v2"). It also runs on its own for any finished export the user names, including a version delivered by ugc-revision.

## 1. Pick the folder

- **Default:** the Frame.io folder provided for this job, stored in `spec.json` `frame`.
- If the link given points at a **file** or **version stack** (`/view/<id>`), upload into its parent folder: `read_assets` `get_file` / `get_version_stack`, then use its `parent_id`.
- If the link is a **project**, use its root folder only if the user said so; otherwise ask which folder.
- **No Frame link anywhere:** ask for one. Don't guess a folder.

Call `mandatory_init` once per conversation (Hambi account `eb4ebb8d-7328-4a67-b3ac-aa654a019fd1`), then `read_assets` `get_folder` to confirm the folder exists and show its name in the confirmation line.

## 2. Check for earlier versions

`read_assets` `list_folder_children` on the folder (save large results to disk). For each export, look for an earlier version of the same hook: the same name without the `_v<N>` suffix, either as a file or as a version stack.

- **Found as a version stack:** upload the new file to the folder, then move it into that stack with `manage_assets` so it becomes the newest version.
- **Found as a single file:** upload, then `manage_versions` `create_version_stack` with `[old_file_id, new_file_id]` (oldest first).
- **Not found:** upload as a new file.

Never delete, rename or move anything that was already in the folder.

## 3. Upload

For each MP4 (one per hook):

1. `upload_media` with `action: "file"`, `folder_id`, `local_path` (the workspace path in `/mnt/user-data/outputs/...`) and `file_size` (`wc -c < FILE`). It returns a `file_id` and a part plan of presigned URLs.
2. PUT each part's bytes from the workspace with `curl -sS -X PUT --upload-file <part> "<url>"`, splitting the file to the plan's part sizes (`split -b` or `dd`). Retry a failed PUT against the same URL; never call `upload_media` again for the same file, as that creates a duplicate.
3. `get_upload_status` until `upload_complete`.
4. Do the version stacking from step 2.

**If the PUTs are refused** (proxy 403, connection reset), the workspace can't reach Frame's storage. Don't loop. Instead, confirm the exports are committed in `<device_root>\Exports vN\` on the user's computer and use `show_upload` (if available) so the user can drop them into the folder, or tell them the files and the folder to upload by hand.

## 4. Report

Record each upload in `spec.json` `frame.uploaded` (`{"H1": {"v": 2, "file_id": "…", "stack_id": "…"}}`) and commit `spec.json`. In chat, one line per hook: name, version, and the Frame link. Then build the Premiere handoff (`references/07-premiere-handoff.md`).

Only the MP4s go to Frame. Never upload the XML, SRTs, cards, music or any other project file. Uploading MP4s is the only write this skill makes in Frame.io: it never comments, resolves comments, changes statuses or shares.
