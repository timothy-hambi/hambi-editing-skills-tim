---
name: find-footage
description: "Locate footage for a Hambi client in Frame.io and Google Drive, on its own, without starting an edit job. Finds a job's raws, the shoot's non-talking clips, previous shoots, the HP library, approved UGC and Drive B-roll, then returns one candidate table (Exact / Close / Not found) with links, in-out points and sizes. Read-only: it never uploads, moves, renames or comments, and downloads nothing until the table is approved. Use whenever Tim or an editor says find-footage, 'find footage / B-roll / raws for a client', 'do we have a shot of ...', 'where are the raws for CM# C#', 'what's in the Frame or Drive folder for ...', or needs candidate shots for a script beat, even if no edit is planned."
---

# Find footage

Standalone footage search across the client's **Frame.io** and **Google Drive**. It answers "where is it, and is it right?" and stops there. Cutting, rendering and uploading belong to the editing skills.

**Read-only.** Never upload, comment, resolve, move, rename or delete in Frame or Drive. If the owner has turned off downloads, say so and stop; never work around it.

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
- Without Frame, stop and say which connector to connect.

## 3. Search order

Stop at the first good match per beat, but keep up to 2 candidates where the first is only Close.

1. **Links in the ticket:** Shot Links and B-roll links, plus their Frame comments (`read_comments`). A comment on a shot link means "use this take".
2. **The job's own footage folder** (a job's folder is `CM#` › `INT` › `HP` › `C#`, and a UGC job's raws sit beside its Edit folder): non-talking clips from the shoot, and for "locate the raws", the raw files themselves.
3. **The client's Frame.io library:** previous shoots and the HP library.
   - `search_assets` with `project_id`, lexical on beat keywords first, then `engine: nlp` for descriptive queries ("hands pouring powder into a glass").
   - Browse with `read_assets` › `list_folder_children`; match keywords against file, folder and label names.
   - Look at a frame of each candidate before proposing it.
4. **The client's Google Drive:**
   - `search_files` with `title contains '<client>'` and keywords, `mimeType contains 'video/' or mimeType contains 'image/'`, covering shared drives and Shared with me. Start from any Drive links in the Brand Hub or ticket.
   - Get size and duration with `get_file_metadata`.
   - A creator's personal folder lists as empty through the connector. Say so and ask for a local download.
5. **Approved UGC:** clips in Frame or Drive folders marked approved or delivered.

Stock and AI are out of scope here. If nothing is found, report **Not found**; the editing skill decides what to do.

## 4. Check before proposing

Reject old packaging, the wrong variant, glossy commercial-looking footage and anything that looks AI. Compare packaging against the Brand Hub's current pack shots.

## 5. Report in one table

| # | Beat | Pick | Source | Link / path | In–out | Label | Size |
|---|---|---|---|---|---|---|---|

- **Exact:** shows what the beat says, with the right product and variant.
- **Close:** right product or subject, not the exact action or setting. Say what's different.
- **Not found:** nothing suitable. Say where was searched.

End with the total download size, the Not found count, and where you couldn't search (no Drive connector, personal folder, downloads off). For a "locate" request, give the folder path and link plus a short listing instead of the table.

## 6. Downloads

Approving the table is permission for those files and no others.

- **Frame:** `read_assets` › `get_file` for the `download_url`, then `curl -sSL`, in parallel.
- **Drive:** `download_file_content` for files up to about 20 MB (decode the base64 to disk).
- **Larger Drive files or personal folders:** list them with sizes and ask the editor to download them into the job's footage folder on their computer, then stage them with `device_stage_files`.

Make proxies the same way the editing skills do, and only if the editor is about to cut with them.

## 7. Hand-off

Give the approved picks back as a list (source link, in-out, label, local path if downloaded) in a form the editing skill can take straight into its cut sheet. This skill makes no job files and no Drive saves.
