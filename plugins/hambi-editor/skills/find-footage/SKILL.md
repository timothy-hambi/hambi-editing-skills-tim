---
name: find-footage
description: "Locate footage for a Hambi client, on its own, without starting an edit job. Searches the footage library first (logged Frame footage with descriptions, actions, SKUs and transcripts), then Frame.io and Google Drive for anything it doesn't cover. Finds raws, non-talking shoot clips, previous shoots, the HP library, approved UGC and Drive B-roll, then returns one candidate table (Exact / Close / Not found) with links, in-out points and sizes. Read-only in Frame and Drive: it never uploads, moves, renames or comments there, and downloads nothing until the table is approved. With a Notion ticket it also writes the curated list to the ticket's Shot Link and B-Roll Links columns. Use whenever Tim or an editor says find-footage, 'find footage / B-roll / raws for a client', 'do we have a shot of ...', 'where are the raws for CM# C#', 'what's in the Frame or Drive folder for ...', or needs candidate shots for a script beat, even if no edit is planned."
---

# Find footage

Standalone footage search across the **footage library**, the client's **Frame.io** and **Google Drive**. It answers "where is it, and is it right?" and stops there. Cutting, rendering and uploading belong to the editing skills.

**Read-only in Frame and Drive.** Never upload, comment, resolve, move, rename or delete there. If the owner has turned off downloads, say so and stop; never work around it.

## 1. Take the request

Get these from the message, the Notion ticket or the Brand Hub link. Ask one short question only if the **client** is missing; guess nothing else.

- **Client**, plus CM# and concept (C#) if given.
- **What's needed**, as one of:
  - **Locate a job's footage:** the raws, the shoot folder, an edit folder.
  - **Find shots:** a list of beats (a script's Visual/B-roll rows, or a plain description such as "hands applying serum, new packaging").
- For each beat: what the shot must show, and the product and variant it names.
- **Brand Hub:** the ticket's link first, otherwise search Notion for "<Client> Brand Hub". Never use an archived duplicate. It gives current pack shots (to reject old packaging) and often the Drive links to start from.

## 2. Connect (silently)

- **Frame.io:** run `mandatory_init`, account `eb4ebb8d-7328-4a67-b3ac-aa654a019fd1`. Find the client's project with `search_assets` (projects included) and keep its project ID.
- **Google Drive:** load the connector with ToolSearch ("google drive search files"). Without it, carry on with Frame only and say so in one line.
- **Footage library:** one CSV per client-month (`<Client> CM<n>.csv`) on the shared drive `FOOTAGE LIBRARY - CLAUDE` (ID and layout in `../footage-library/references/library.md`), read through the same Drive connector. `search_files` with `parentId = '0AOyn4Ge9wUtsUk9PVA' and title contains '<Client> CM' and trashed = false` (`excludeContentSnippets: true`, `_save_result_to_file: true`), then `download_file_content` for **every month the client has** (CM1, CM2, CM3 and so on, never only the ticket's CM; page through the results until none are left) with `_save_result_to_file: true`. Each download is the CSV itself: copy it to a `lib/` folder under its real title (`Biomel CM5.csv`) so the months show up in the search. If a title is listed twice, use the newest by `createdTime`. Read-only: never change the library's files or properties. If the drive isn't visible (the person isn't a member) or Drive isn't connected, skip the library and say so in one line.
- Without Frame, stop and say which connector to connect.

## 3. Search order

Stop at the first good match per beat, but keep up to 2 candidates where the first is only Close.

1. **Links in the ticket:** Shot Links and B-roll links, plus their Frame comments (`read_comments`). A comment on a shot link means "use this take".
2. **Footage library** (for "find shots"):
   - Write the beats to a text file, one per line as `ID | beat`, then run `python3 scripts/search_library.py --library lib/ --client <Client> --beats beats.txt --no-talking`. Drop `--no-talking` when a beat is a talking line, a host reaction or an expert shot.
   - The script ranks by shared words only. Read every shortlisted row's description and actions and decide yourself whether it shows the beat. A shared word is not a match: an office *background* is not someone working at a desk, and a flat stomach is not someone clutching theirs.
   - Rows with `TALK` are talking heads. Words found only in a transcript were said on camera, not shown.
   - A description that mentions crew, a rig or BTS means use only the clean part of the clip.
   - File names repeat across folders. Always use the row's Frame link.
   - Always search every month CSV for the client together, whatever CM the ticket is for. Footage from any month can be reused. Before searching, list the months you loaded and make sure none are missing.
   - Note the months the library covers (the script prints them). Search steps 3–5 only for beats with no Exact match, and only in months or folders the library doesn't cover.
3. **The job's own footage folder** (a job's folder is `CM#` › `INT` › `HP` › `C#`, and a UGC job's raws sit beside its Edit folder): non-talking clips from the shoot, and for "locate the raws", the raw files themselves.
4. **The client's Frame.io library:** previous shoots and the HP library.
   - Browse with `read_assets` › `list_folder_children`; match keywords against file, folder and label names.
   - Use `search_assets` lexical for names only. Frame's `nlp` search doesn't read what's in the video (it returns much the same list for unrelated queries), so don't rely on it to find a shot.
5. **The client's Google Drive:**
   - `search_files` with `title contains '<client>'` and keywords, `mimeType contains 'video/' or mimeType contains 'image/'`, covering shared drives and Shared with me. Start from any Drive links in the Brand Hub or ticket.
   - Get size and duration with `get_file_metadata`.
   - A creator's personal folder lists as empty through the connector. Say so and ask for a local download.
6. **Approved UGC:** clips in Frame or Drive folders marked approved or delivered.

Stock and AI are out of scope here. If nothing is found, report **Not found**; the editing skill decides what to do.

## 4. Check before proposing

Look at a frame of every candidate before proposing it, library picks included: `read_assets` › `get_file` gives the `scrub_sheet_url`. Reject old packaging, the wrong variant, glossy commercial-looking footage and anything that looks AI. Compare packaging against the Brand Hub's current pack shots.

## 5. Report in one table

| # | Beat | Pick | Source | Link / path | In–out | Label | Size |
|---|---|---|---|---|---|---|---|

- **Exact:** shows what the beat says, with the right product and variant.
- **Close:** right product or subject, not the exact action or setting. Say what's different.
- **Not found:** nothing suitable. Say where was searched.

Source is Library, Frame or Drive. End with the total download size, the Not found count, the months the library covered and what was browsed outside it, and where you couldn't search (no library, no Drive connector, personal folder, downloads off). For a "locate" request, give the folder path and link plus a short listing instead of the table.

## 6. Downloads

Approving the table is permission for those files and no others.

- **Frame:** `read_assets` › `get_file` for the `download_url`, then `curl -sSL`, in parallel.
- **Drive:** `download_file_content` for files up to about 20 MB (decode the base64 to disk).
- **Larger Drive files or personal folders:** list them with sizes and ask the editor to download them into the job's footage folder on their computer, then stage them with `device_stage_files`.

Make proxies the same way the editing skills do, and only if the editor is about to cut with them.

## 7. Hand-off

Give the approved picks back as a list (source link, in-out, label, local path if downloaded) in a form the editing skill can take straight into its cut sheet. This skill makes no job files and no Drive saves.

## 8. With a ticket: curate, then write it back

When the request comes with a Notion ticket (a script table and/or a Hook Variations database), curate the list first, then put it on the ticket.

1. **Curate the B-roll list.** Read every row of the script table's Visual Description column and every hook's Shot description in Hook Variations. List each shot needed as one beat, hooks and script together. Mark stock shots as stock (not searched). Run steps 3 to 5 on the beats and report the table as usual.
2. **Write it back to the same two columns:**
   - **Hooks:** the `Shot Link` column of each Hook Variations row.
   - **Script:** a `B-Roll Links` column in the script table, one cell per row. The Hook row's cell says "Per hook: see Shot Link in Hook Variations above." If the table has no `B-Roll Links` column, add one as the last column first.
3. **Format.** One entry per beat: `Beat (Exact): [C0026 0:00–0:05](Frame link)`. Several links for one beat are joined with ` · `. Entries are separated by a blank line (`<br /><br />`), never by dots. Close entries say what differs; `Beat: Not found`; `Stock (not searched): ...`; graphics such as review cards say "graphic, not footage".
4. **Only those two columns.** Leave every other cell unchanged. If a cell already has content, keep it and add below. Say in one line what was written.

The ticket is written through the Notion connector, so this does not break the read-only rule above.
