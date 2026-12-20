# Footage library: where it lives and how it's kept

## Location

- **Shared drive:** `FOOTAGE LIBRARY - CLAUDE`, ID `0AOyn4Ge9wUtsUk9PVA`. Every library file sits at the top level of the drive.
- It is reached only through the Google Drive connector (load it with ToolSearch, "google drive"). No computer, connected folder or Drive for desktop is needed, so it works from any device.
- **Access:** an editor must be a member of the drive: Viewer to search it (find-footage), Contributor or above to log (footage-library). Drive reports `canAddChildren: false` for it; ignore that, writes work. If the drive isn't visible, the person isn't a member: find-footage skips the library and says so in one line; footage-library stops and says so.
- `Footage Library Project List.csv` in the drive lists the Frame projects in scope (project, project ID, root folder ID, Notion client, POD, service tier).

## Files

- **One CSV per client-month:** `<Client> CM<n>.csv`, e.g. `Biomel CM1.csv`. Client is the Project List's *Notion client* name. Months are always `CM<n>`, even where the Frame folder says `MONTH 1 - JULY 2026`. At rest there is exactly one live (non-trashed) file per title.
- **The registry lives on each month's CSV** as public Drive properties, so there is no index file:

| Property | Meaning |
|---|---|
| `fl_client`, `fl_cm` | Client and `CM<n>` |
| `fl_status` | `logging` or `done` |
| `fl_owner`, `fl_claimed_at` | Who is logging it, and since when (UTC) |
| `fl_last_synced`, `fl_rows` | When it last finished, and its row count |
| `fl_month_folder`, `fl_folder_id` | The Frame month folder name and ID |

- No other copies. Never save a library CSV anywhere else, and never edit one by hand while a run is in progress. Only create, change properties on and trash library files this skill made.

## Reading

- **List:** `search_files` with `parentId = '0AOyn4Ge9wUtsUk9PVA' and trashed = false`, `excludeContentSnippets: true`, `_save_result_to_file: true`. Each file comes back with its `etag` and its properties. Search can lag by a few seconds, so use it to find files and use `get_file_metadata` (by ID) for the live status and etag right before a claim.
- **Pick the live file:** `python3 scripts/drive_io.py find --listing <saved listing> --title "Biomel CM5.csv" --props-out props.json`. If the title has more than one live file (an interrupted save), the newest by `createdTime` wins. `python3 scripts/drive_io.py status --listing <saved listing>` shows every month at once.
- **Download:** `download_file_content` with `_save_result_to_file: true` saves the CSV itself and prints its path. Copy it into the working folder under its real title and work on the copy.

## Writing

Drive can't replace a file's contents, and the connector can only change files it made. So:

- **Claim and release** change the file's properties: `update_file` with the `etag` from a fresh `get_file_metadata` and `upsertAppProperties` from `registry.py`'s output. If Drive answers that the etag doesn't match, someone changed the file in between: read it again and rerun `registry.py claim`. Never force.
- **Save** is create, check, then trash. `create_file` with the same title in the drive, `contentMimeType: text/csv`, `disableConversionToGoogleType: true`, `base64Content` set to `sha256:<hash>:<absolute path>` of the CSV (keep it in the working folder, not /tmp; `sha256sum` gives the hash) and `addAppProperties` from `registry.py done`. Confirm the new file's `fileSize` matches the local file, then `trash_file` the version you started from, and any duplicates. Never trash first.
- **New month:** there is no file to claim yet. Create a header-only CSV (the columns below) with the claim properties, wait about 5 seconds, then list again. If another live file with that title was created earlier than yours, trash yours and stop: they have it.
- **After claiming, check you hold the newest file:** list again. If a newer live file with the same title exists than the one you claimed, someone saved in between: start again from the top.

## Rules

- **One writer.** Only this skill adds or changes rows. find-footage only reads.
- **One row per Frame asset.** The key is `frame_asset_id` (the version stack ID for stacks). Re-running a month updates rows in place.
- **Removed, not deleted.** An asset that has gone from Frame keeps its row with `status = removed`.
- **Claim before logging, syncing or fixing.** A month marked `logging` by someone else within the last 48 hours is theirs: stop and tell the user who has it. After 48 hours the claim has expired and anyone can take it over.
- **Safe save.** Create the new file, confirm it, then trash the old one. Before saving, check no newer live file exists than the one you read; if one does, re-read, re-merge and save again.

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
