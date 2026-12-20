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
- Find the month folder (`MONTH <n> - …` or `CM<n> - …`) and walk it with `read_assets` › `list_folder_children`, saving each result to a file (`_save_result_to_file: true`). Note each saved file's folder path. Walk one level at a time and send every folder of a level in parallel; check each saved listing for `has_more` and for subfolders not yet walked before building rows.
- **Layouts vary by month**, so scope by what a folder holds, not its exact name. Seen so far: `Footage` + `INTERNAL REVIEW` (CM1), and `NOVEMBER - shoots` › `MCR <n>_<date>` › concept folders + `INT` (CM5).
- **In scope:**
  - B-roll folders (`Footage` › `B Roll` and subfolders), and non-talking pickup or insert folders inside a concept (e.g. `TOP DOWN PICKUPS`): section `B-roll`.
  - Shoot concept folders (`Footage` › concept, or the shoots folder › `MCR <n>` › concept) with their block, take, hook and `ACAM`/`BCAM` subfolders: section `Footage`.
  - UGC creator folders (`INTERNAL REVIEW` › `UGC` or `INT` › `UGC`): section `UGC`. For version stacks, log the stack and use the head version's media.
- **Out of scope:** Design/Static folders, HP edit folders (`INT` › `HP`), `AI HP`, and `EXT`. HP edits reuse the raw footage, so logging them would return the same shots twice. `build_rows.py` skips non-video files such as set-notes PDFs.
- Write `manifest.tsv` (saved file, folder path, section) and run `build_rows.py`. If it lists assets without media links (usually version-stack heads), run `get_file` on those, save them and re-run with `--extra`.
- **Sync:** run `merge_library.py plan` against the staged month file. Only the new and changed assets it prints go through steps 4–6.

Scrub-sheet and proxy links expire within hours of listing. Start `transcribe.py` in the background (nohup) straight after `build_rows.py` (it pulls all the audio first, then transcribes, roughly 20 minutes for 3 hours of speech), and build the contact sheets while it runs.

## 4. Visual pass

- `contact_sheets.py` per section: `--frames 6` for B-roll, `--frames 8` for talking takes, `--frames 10` for UGC. Read every grid.
- Write `desc.tsv` (key, sku, shot_description, keywords, actions, optional talking override), following `references/describing.md`. Work a folder at a time.
- **Shoots with many takes:** takes of a block repeat the same lines, so write one line per concept block (and who's on camera per file), then generate the `desc.tsv` rows for the takes with a short script, adding each take's score, Frame notes and any flags.
- **Flavours:** open the client's Brand Hub in Notion and match each pack against its Product Renders tab (fetch the render images with `notion-get-file-content`). Search the client name: the current hub may be titled just "<Client>"; never use a page marked (OLD) or archived. Client pack notes in `references/describing.md` save the lookup. Use the product name alone, and flag it in the report, when a render doesn't settle the flavour.

## 5. Talking pass

- `transcribe.py` for rows with talking = Yes. Read `tx_dump.txt`.
- Clips with no speech: check their frames, log the on-screen text, and set talking = No.
- Summarise each talking row in `desc.tsv` per `references/describing.md`, after checking the frames for who's on camera (host or expert on separate cameras, or A-cam/B-cam of one presenter).
- Transcripts start with the slate ("block two, take three… action") and include crew direction. Keep them in the transcript column, but skip them in the summary.

## 6. Fill, merge, save, release

1. `fill_rows.py` → `filled.csv`. Fix any unknown keys it reports, and check every row has a `concept` where its folder path names one.
2. `merge_library.py apply --library <staged month file, or its intended path if the month is new> --rows filled.csv --out <outputs/Client CMn.csv>`. Add `--complete` only when every in-scope folder of the month was listed (always true for *log*). If it warns about many removals, check the listing before using `--confirm-removals`.
3. Re-stage `_index.csv` (it may have changed), then `registry.py done --rows <count>`.
4. Commit the month CSV and `_index.csv` with their `expectedMtimeMs`. If a commit is refused, re-stage, redo steps 2–3 on the fresh copy, and commit again. Never force.
5. If the run is abandoned, `registry.py release` and commit `_index.csv`, so the month isn't left locked.

## 7. Fix mode

Stage the month file, change only the named rows or values (for example a flavour name across matching rows) with a short script on the copy, check the change count, and commit with `expectedMtimeMs`. No claim needed for a fix that takes minutes; claim first if it's a re-describe.

## 8. Report

Two or three lines: rows added, updated and marked removed; anything flagged (unsettled flavours, BTS clips, silent clips, links that expired); and that the registry shows the month as done.

## Capacity

Logging a month takes the visual pass of every clip (about 250 clips for one Biomel month), so log one client-month per chat. A weekly sync only describes new and changed clips and is small.

- At the start, say the mode and the recommended model in one line (`../hambi-editor/references/job-files.md` §5): log a month on Sonnet, medium; weekly sync on Sonnet, low; fix on Haiku. If this chat is on a costlier model, say a new chat on the recommended one would cost less, then carry on unless the user wants to switch.
- After a month is saved and released, suggest a new chat for the next client-month: "Biomel CM5 logged (262 rows). Next: <client> CM<n>. Recommended: a new chat on **Sonnet, medium**: say 'footage-library: log <client> CM<n>'." Use the real client, month and row count. If the user says to keep going here, keep going.
