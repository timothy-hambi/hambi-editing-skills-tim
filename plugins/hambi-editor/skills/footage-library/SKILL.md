---
name: footage-library
description: "Log a Hambi client's Frame.io footage into the footage library that find-footage searches: one CSV per client-month with each clip's Frame link, product/flavour, shot description, on-screen actions, keywords and, for talking clips, the transcript. Logs a new month, runs the weekly sync (only clips added or changed in Frame since the last sync), or corrects rows (e.g. flavour names). Claims a month in the library's registry first, so two people never log the same month, and never duplicates a clip. Use whenever Tim or an editor says footage-library, 'log a client's footage for a month', 'add CM5 to the library', 'update/sync the footage library', 'weekly library sync', or 'fix the flavours in the library'."
---

# Footage library

Turns a client-month of Frame footage into searchable rows so find-footage (`../find-footage/SKILL.md`) can answer "do we have a shot of…" without browsing Frame. This skill is the library's only writer.

- Where the library lives, file names, the registry, the rules and the columns: `references/library.md`. Read it first.
- How to write descriptions, keywords and actions: `references/describing.md`.
- Scripts are in `scripts/` (Python 3; contact sheets need Pillow, transcription needs faster-whisper, ffmpeg, numpy and scipy). Run them on the workspace copies, never on the shared files directly.

**Read-only in Frame.** Never upload, comment, move, rename or delete there.

## 1. Take the request

- **Client** and **month** (`CM<n>`), or "sync" (all logged months, or one client's).
- **Mode:** *log* (month not in the registry), *sync* (month is done), or *fix* (change named rows or values).
- **Owner:** the person running it, for the registry.
- Ask only if the client is missing.

## 2. Open the library and claim the month

1. Find the library folder (`references/library.md`). Stage `_index.csv`, the Project List, and the client-month CSV if it exists, keeping each file's `mtimeMs`.
2. `registry.py check`. If someone else is logging this month, stop and say who and since when.
3. For *log* or *sync*: `registry.py claim`, then commit `_index.csv` straight away (with `expectedMtimeMs`), so the claim is visible to others before the long work starts.

## 3. List the month in Frame

- `mandatory_init`, account `eb4ebb8d-7328-4a67-b3ac-aa654a019fd1`. The client's project ID and root folder ID are in the Project List.
- Find the month folder (`MONTH <n> - …` or `CM<n> - …`) and walk it with `read_assets` › `list_folder_children`, saving each result to a file (`_save_result_to_file: true`). Note each saved file's folder path.
- **In scope:**
  - `Footage` › `B Roll` and its subfolders: section `B-roll`.
  - `Footage` › each concept folder (and its block, take and hook subfolders): section `Footage`.
  - `INTERNAL REVIEW` › `UGC` and its creator folders: section `UGC`. For version stacks, log the stack and use the head version's media.
- **Out of scope:** Design/Static folders, and HP edit folders (`INT` › `HP`). HP edits reuse the raw footage, so logging them would return the same shots twice.
- Write `manifest.tsv` (saved file, folder path, section) and run `build_rows.py`. If it lists assets without media links (usually version-stack heads), run `get_file` on those, save them and re-run with `--extra`.
- **Sync:** run `merge_library.py plan` against the staged month file. Only the new and changed assets it prints go through steps 4–6.

Scrub-sheet and proxy links expire within hours of listing, so go straight on to steps 4 and 5.

## 4. Visual pass

- `contact_sheets.py` per section: `--frames 6` for B-roll, `--frames 8` for talking takes, `--frames 10` for UGC. Read every grid.
- Write `desc.tsv` (key, sku, shot_description, keywords, actions, optional talking override), following `references/describing.md`. Work a folder at a time.
- **Flavours:** open the client's Brand Hub (Notion, "<Client> Brand Hub"; never an archived copy) and match each pack against its product renders. Use the product name alone, and flag it in the report, when a render doesn't settle the flavour.

## 5. Talking pass

- `transcribe.py` for rows with talking = Yes. Read `tx_dump.txt`.
- Clips with no speech: check their frames, log the on-screen text, and set talking = No.
- Summarise each talking row in `desc.tsv` per `references/describing.md`, after checking the frames for who's on camera (host or expert, separate cameras).

## 6. Fill, merge, save, release

1. `fill_rows.py` → `filled.csv`. Fix any unknown keys it reports.
2. `merge_library.py apply --library <staged month file> --rows filled.csv --out <outputs/Client CMn.csv>`. Add `--complete` only when every in-scope folder of the month was listed (always true for *log*). If it warns about many removals, check the listing before using `--confirm-removals`.
3. Re-stage `_index.csv` (it may have changed), then `registry.py done --rows <count>`.
4. Commit the month CSV and `_index.csv` with their `expectedMtimeMs`. If a commit is refused, re-stage, redo steps 2–3 on the fresh copy, and commit again. Never force.
5. If the run is abandoned, `registry.py release` and commit `_index.csv`, so the month isn't left locked.

## 7. Fix mode

Stage the month file, change only the named rows or values (for example a flavour name across matching rows) with a short script on the copy, check the change count, and commit with `expectedMtimeMs`. No claim needed for a fix that takes minutes; claim first if it's a re-describe.

## 8. Report

Two or three lines: rows added, updated and marked removed; anything flagged (unsettled flavours, BTS clips, silent clips, links that expired); and that the registry shows the month as done.

## Capacity

Logging a month takes the visual pass of every clip (about 250 clips for one Biomel month), so log one client-month per chat. A weekly sync only describes new and changed clips and is small.
