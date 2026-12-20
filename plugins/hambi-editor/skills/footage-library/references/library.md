# Footage library: where it lives and how it's kept

## Location

- **Library folder:** `D:\Hambi\04. Post Production Lead\Footage Library` on Tim's computer.
- When the library moves to a shared drive, change only this line. Each editor reaches a shared drive through Google Drive for desktop, so find the folder by its name (`Footage Library`) among the session's connected folders rather than by drive letter.
- `Footage Library Project List.csv` in the same folder lists the Frame projects in scope (project, project ID, root folder ID, Notion client, POD, service tier).

## Files

- **One CSV per client-month:** `<Client> CM<n>.csv`, e.g. `Biomel CM1.csv`. Client is the Project List's *Notion client* name. Months are always `CM<n>`, even where the Frame folder says `MONTH 1 - JULY 2026`.
- **`_index.csv`:** one row per client-month: `client, cm, frame_month_folder, frame_folder_id, status, owner, claimed_at, last_synced, rows`. Status is `logging` or `done`.
- No other copies. Never save a library CSV anywhere else, and never edit one by hand while a run is in progress.

## Rules

- **One writer.** Only this skill adds or changes rows. find-footage only reads.
- **One row per Frame asset.** The key is `frame_asset_id` (the version stack ID for stacks). Re-running a month updates rows in place.
- **Removed, not deleted.** An asset that has gone from Frame keeps its row with `status = removed`.
- **Claim before logging.** A month marked `logging` by someone else within the last 48 hours is theirs: stop and tell the user who has it.
- **Safe save.** Commit back with the `mtimeMs` from when the file was staged as `expectedMtimeMs`. If the save is refused, re-stage, re-merge and try again. Never force.

## Columns

| Column | Meaning |
|---|---|
| brand | Client (Project List *Notion client*) |
| sku | Product and flavour as named in the Brand Hub; blank if none shown or said |
| project | Frame project name |
| month_folder | Frame month folder name |
| cm | `CM<n>` |
| section | `B-roll`, `Footage` (talking takes from concept folders) or `UGC` |
| concept | `C<n>` from the folder path, if any |
| folder_path | Client > month > … > folder, as in Frame |
| file_name | Frame file name (names repeat: never use as a key) |
| item_type | `file` or `version_stack` |
| duration_s, resolution, fps, size_bytes | From Frame metadata |
| script_block, take, score, frame_notes | Frame custom fields (Script Block, Take, Score, Notes) |
| has_transcript | Frame's own transcript flag |
| frame_asset_id | Key |
| head_version_file_id | Head file of a version stack |
| frame_link | Viewer link; always give editors this |
| drive_link | Drive copy, if one exists |
| talking | `Yes` if anyone speaks on camera, else `No` |
| shot_description | One line: what's on screen; talking rows start with a `[concept / location]` tag and who's on camera |
| keywords | Comma-separated search words: subjects, products, setting, shot type, topics |
| actions | Comma-separated on-screen actions (UGC and talking rows) |
| frame_updated_at | Frame's last update time, used by sync |
| status | `active` or `removed` |
| transcript | Full speech, as transcribed |
