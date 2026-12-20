# Job files: Drive folders, handoff, resume

Every sub-skill follows this file for where a job's files live, how a round is saved so a new chat can pick it up, and when to suggest that new chat. It replaces the old Edit Review job folders and the fixed `D:\Hambi\…` save paths.

## 1. Where things live

| What | Where |
|---|---|
| Rendered rounds (MP4s) | Frame.io only, through `frame-delivery` |
| Job state (spec, checkpoint, word timings) | Google Drive shared drive **CLAUDE EDIT**, in the job's `work/` folder |
| Approved Premiere package | Same Drive project folder, in `Premiere/` |
| Raws and shoot footage | Where they already are (Frame, Drive, a creator folder, the editor's computer). Never copied into CLAUDE EDIT |
| Working copies | The cloud workspace. Thrown away between chats, so nothing lives only there |

**Finding the drive.** `list_shared_drives` with `name = 'CLAUDE EDIT'` (id `0ADYhwNN16RylUk9PVA`). The drive reports `canAddChildren: false` to the connector; ignore that, writes work. If the drive isn't visible, the editor isn't a member: say so in one line, deliver the round in chat and on Frame, and carry on without saving job files (resume won't be possible).

## 2. Folder rules

**Edits (HP, UGC, AI):**

```
CLAUDE EDIT/
└── <CLIENT>/                      ← client name in capitals, plain A–Z/0–9 only (see below)
    └── <CLIENT> CM<n>/            ← the ticket's Campaign
        └── <CLIENT> CM<n> <FORMAT> C<n>/   ← one per concept and format
            ├── work/
            └── Premiere/          ← on Approved vN only
```

`<CLIENT>` is the ticket's client field (else the client prefix in the ticket name) in capitals with accents removed and only letters, digits and spaces kept: fabÜ → `FABU`. Use the same spelling in the campaign and project folder names.

`<FORMAT>` comes from the ticket first (Ad Type, or the format code in the ticket name), then from the routed sub-skill:

| Sub-skill | Format |
|---|---|
| `hp-editor-agent` | `HP` |
| `ugc-edit`, `ugc-revision` | `UGC` (a revision uses the same folder as the original edit) |
| `ai-production`, and `hp-editor-agent` cutting an AI job | `AI` |

If the ticket and the routing disagree (a UGC ticket routed to `hp-editor-agent`), ask once which format the folder should use. Don't guess: it decides where everything lands.

**Iterations:**

```
CLAUDE EDIT/
└── ITERATIONS/
    └── <ticket title, cleaned>/
        ├── work/
        └── Premiere/
```

Clean the ticket title by replacing each of `/ \ : * ? " < > |` with `-`. Change nothing else: keep case, spaces, brackets and underscores exactly as the ticket has them. Example: `ITERATION: Iteration 1_[01/11]_[PRWP]_[BFCM motion design]` → `ITERATION- Iteration 1_[01-11]_[PRWP]_[BFCM motion design]`. Record the original title in the checkpoint (`ticket_title`).

**Find before create, at every level.** Run this immediately before each create, never from a search done earlier in the chat: another chat may have made the folder in the meantime.

1. List the parent's folders: `search_files` with `parentId = '<parent id>' and mimeType = 'application/vnd.google-apps.folder'` (no title clause), paging to the end.
2. Compare names in code. Exact match (same case): use it; if several, use the oldest and tell the user there's a duplicate to tidy. No exact match: compare again with case, accents, punctuation and spaces ignored (`FABÜ` = `FABU` = `Fab U`, `BIOMEL CM 5` = `BIOMEL CM5`). A match there is a near miss: use the existing folder if it follows the naming rule above, otherwise ask before creating alongside it.
3. Nothing matches: `create_file` with `contentMimeType: application/vnd.google-apps.folder`.
4. Never rename, move or trash a folder you didn't create.

Record the IDs in `spec.json` `drive`: `{"project": "<id>", "work": "<id>", "premiere": "<id or null>", "path": "CLAUDE EDIT/BIOMEL/BIOMEL CM5/BIOMEL CM5 HP C6"}`. Later rounds use the IDs and skip the searches.

Create `work/` on the first save. Create `Premiere/` only on `Approved vN`.

## 3. Saving a round (the handoff)

**When:** after every delivered round, at every stage boundary, and before any wait on a person (cut or change sheet, line breaks, B-roll approval, notes). A turn that waits on a person never ends without it: save just before the question, set `stage` to what it's waiting on, and end the message with `Handoff saved: checkpoint_<stamp>`. On a new job the first save creates the folders (§2).

**Drive can't overwrite a file's content.** Every save is a new file; the newest by Drive's `modifiedTime` wins. Never try to update content in place.

**Stamp every save** with `<stamp>` = `<UTC YYYYMMDDTHHMMZ>_<chat>`, e.g. `20261211T1255Z_k7q2`. `<chat>` is a 4-character id this chat makes up on its first save and keeps in `spec.json` `drive.chat`. Never use a running count: two chats counting on their own both write `checkpoint_003` (FABU C7, Dec 2026). Older jobs may still hold `checkpoint_<NNN>.json`; read them, but write the new form.

| File | Saved | Content |
|---|---|---|
| `spec_v<N>_<chat>.json` | Each version, from its sheet onwards | The full `spec.json` for that version, including `frame` and `drive` |
| `checkpoint_<stamp>.json` | Every save | The handoff, below |
| `asr.json` | Once, after transcription | Word timings for every transcribed source. If sources are added later, save `asr_<stamp>.json` holding the full set |
| Sheet | Each version | `<Seq>_CutSheet_v<N>_<chat>.md` or `<Seq>_ChangeSheet_v<N>_<chat>.md` |
| `cards/` | Each rendered version, and before a style-frame wait | Every image the edit uses that isn't in the raws: headline/CTA card PNGs, overlays, cropped or made-up stills, plus the source crop of any still. A subfolder of `work/`; a changed image is saved under a new name (`cta_v2.png`) and the spec points at it |
| Skill extras | As each skill says | e.g. `original_map.json` (iterations), `approvals_<stamp>.json` and scene plans (AI) |

**How to save:** `create_file` with `parentId` = the `work` id, `contentMimeType` (`application/json`, `text/markdown`, or `image/png` for cards) and `disableConversionToGoogleType: true`. Small files: `textContent`. Anything over about 50 KB (word timings, every PNG): `base64Content` as a file reference, `sha256:<64 hex>:<absolute workspace path>` (get the hash with `sha256sum`).

**How to read back:** always `download_file_content`, which saves the exact bytes to a local path. Never use `read_file_content` for job files: it escapes characters (`_` → `\_`) and corrupts JSON.

**Checkpoint contents** (based on ai-production's checkpoint, kept short):

```json
{
  "job": "<Seq base or cleaned iteration title>",
  "ticket_title": "<exact ticket title>",
  "ticket": "<Notion URL>",
  "skill": "hp-editor-agent",
  "chain": "<short id, new on every restart (§3c)>",
  "chat": "<this chat's id>",
  "based_on": "<Drive id of the checkpoint this chat last read or wrote, or null on the first save>",
  "format": "HP",
  "drive": {"path": "CLAUDE EDIT/…", "project": "<id>", "work": "<id>"},
  "version": 2,
  "stage": "intake | line_breaks | broll_approval | sheet | v_delivered | notes | approved | closed",
  "files": {"spec": "spec_v2_k7q2.json", "asr": "asr.json", "sheet": "…_CutSheet_v2.md", "cards": ["cta.png", "product_pic.png"]},
  "frame": {"folder_id": "<destination>", "current": {"H1": {"v": 2, "file_id": "…", "stack_id": "…"}}},
  "sources": "how to re-fetch footage: Frame/Drive links or the connected folder path",
  "unresolved": ["H2 hook text still unconfirmed"],
  "next_action": "One exact sentence: what to do next and what it's waiting on.",
  "next_chat": {"model": "Sonnet", "effort": "medium", "why": "feedback rounds are mostly carrying out notes"},
  "updated_at": "<ISO>"
}
```

## 3b. Freshness check (before every render, upload and save)

The resume check only runs when a chat starts without a `spec.json`. A chat that already holds the job doesn't re-read Drive, so it can't see that another chat has moved the job on. So, immediately before each render, each Frame upload and each Drive save:

1. `search_files` with `parentId = '<work id>' and title contains 'checkpoint_'`, `orderBy: modifiedTime desc`, `pageSize: 1`.
2. If its id is the one this chat last read or wrote (`based_on` / its own last save), carry on.
3. Otherwise another chat has written since. **Stop.** Download it and say in two lines what it holds against what this chat holds (chain, version, stage, Frame file ids). Ask which to follow. Never render, upload or save past it on your own.

On a new job, or a `work/` folder with no checkpoint yet, there's nothing to check.

## 3c. Restarting a job

When the footage, script, concept or format of a saved job changes, or the user asks for a fresh start:

1. Create `work/_superseded/` (find before create, §2). Move every file in `work/` into it with `update_file` `parentId`. Files another tool made may be refused: list those for the user and carry on.
2. Save `work/_superseded/SUPERSEDED.md`: what the old chain was, why it stopped, who confirmed it and when.
3. Start a new `chain` id. The first checkpoint of the new chain has `based_on: null` and a line in `unresolved` naming the superseded chain.
4. Frame: old rounds stay where they are. The new chain's v1 uploads as new files and never stacks onto the old chain's stacks.

The resume check and the freshness check only look at `work/` itself (`parentId`), so nothing in `_superseded/` is ever resumed.

## 4. Resume check (every sub-skill, before its preflight)

Run it when the user says "pick up where we left off", "continue", gives notes, `Render vN` or `Approved vN`, or shares a ticket for a job that may already exist, and the workspace has no `spec.json`.

1. Work out the job from the message or ticket: client, CM#, format and C#, or the iteration's ticket title.
2. Walk the folder path from section 2 **without creating anything**. No project folder or no `work/` folder: it's a new job, carry on to the preflight.
3. `search_files` with `parentId = '<work id>' and title contains 'checkpoint_'`, `orderBy: modifiedTime desc`, `pageSize: 3`. Take the first. If the top results come from different chats (`chat`) or chains (`chain`) within a few hours of each other, say so and ask which to resume before loading anything. Download it, then download the files it names (`spec_v<N>.json`, `asr.json`, the sheet, everything in `work/cards/`, skill extras).
4. Copy them into the workspace (`spec_v<N>.json` → `work/spec.json`, cards → `work/cards/`). Re-fetch footage and originals from the sources recorded in `spec.json`; rebuild proxies only for what the next render needs. Don't transcribe again.
5. **Frame check.** `get_file` each id in the checkpoint's `frame.current` and confirm it's still in the recorded folder. Then `list_folder_children` on that folder (`sort: updated_at_desc`). A recorded file that's gone or moved, or MP4s newer than the recorded ones that the checkpoint doesn't list: stop and show what's there before reading comments or rendering.
6. Say in one line what you're resuming ("Resuming BIOMEL CM5 HP C6 at v2: actioning notes") and carry on from `next_action`.
7. Never start a fresh v1 over a saved job unless the user asks for a fresh start; then follow §3c.

## 5. Suggesting a new chat

A long chat re-reads its whole history every turn, so cost grows with length on any model. Suggest a new chat:

- after v1 is delivered (HP, UGC, iteration);
- after every 3 feedback rounds in the same chat;
- at each `ai-production` stage boundary (it already does);
- before a long wait on a person;
- whenever the chat has grown long (several renders, a lot of history above). On Opus, suggest it sooner than on Sonnet.

Never stop mid-render, mid-upload or mid-save. Finish the round, save the handoff, then say:

> Handoff saved for `<job>` v`<N>`. Next: `<next_action>`. Recommended: a new chat on **`<model>`, `<effort>`**: say "hambi-editor: pick up where we left off `<job>`".

If the user says to keep going here, keep going. Don't ask again until the next trigger.

**Recommended model per stage** (goes in `next_chat`):

| Stage | Model, effort |
|---|---|
| HP rough cut to v1 (take picks, structure, hooks) | Opus, medium |
| AI scene plan | Opus, high |
| HP and AI rough-cut feedback rounds | Sonnet, medium |
| UGC edit from scratch | Sonnet, medium |
| UGC revision, iteration, AI stills and clip rounds | Sonnet, low to medium |
| Approved vN handoff (Premiere package) | Sonnet, low |
| Footage library: log a new client-month | Sonnet, medium |
| Footage library: weekly sync | Sonnet, low |
| Footage library: fix rows | Haiku |

## 6. Helper agents

Two steps are self-contained and mechanical, so hand them to a helper agent on a cheaper model when the Agent tool is available, with a brief that holds everything it needs. If it isn't available, do the step inline.

- **Frame upload** (`frame-delivery` steps 1–3): model `haiku`. Brief: job type, client, CM#/C#, the files with workspace paths and sizes, the recorded `frame` block, the destination hint, and the rules in `frame-delivery`. It returns one line per file plus the `{v, file_id, stack_id}` records.
- **B-roll search** (`find-footage`, run from `hp-editor-agent` step 3b item 2): model `sonnet`. Brief: client, beat list, ticket links, Brand Hub pack shots. It returns the candidate table only. It downloads nothing; approval and downloads stay in the main chat.

## 7. Approved vN: the Premiere package

On `Approved vN`, find or create `Premiere/` in the project folder, then always create these six folders inside it, even if some stay empty:

| Folder | Holds |
|---|---|
| `cards/` | Hook text, headline, end card and title PNGs |
| `fonts/` | Font files used (or a note naming any that can't be shared) |
| `music/` | The licensed track the editor supplied, if any |
| `vo/` | New or replacement VO files |
| `footage/` | B-roll and clips the edit pulls in: downloaded stock, AI clips. Not the raws or shoot footage |
| `subtitles/` | All SRTs (and caption `.ass` files for UGC) |

At the root of `Premiere/`: the XML, named `<project folder name>_v<N>.xml`, and `README.md`. If the concept is approved again later, add the new XML next to the old one (`_v5.xml`). Never overwrite.

**XML paths.** Point every asset at its Drive for desktop path on the editor's computer: `<drive_root>/CLAUDE EDIT/<project path>/Premiere/<folder>/<file>` (Windows uses `\`). Point raws and shoot footage at where the editor keeps them (`raws_root` in the setup file, or the connected folder they came from). If either is unknown, still build the XML and say in the README that one relink is needed.

**README.md** (short): what's in each folder; open the XML in place from Drive for desktop with the project folder set to **Available offline** (or Drive in Mirror mode); if the folder was downloaded instead, keep the folder structure and relink one file so Premiere finds the rest; install the fonts in `fonts/`; where the raws are.

## 8. Editor setup file

Some paths differ per editor, so each editor has a setup file in `CLAUDE EDIT/_SETUP/`, named `<editor email>_<NNN>.json` (newest wins):

```json
{"name": "Tim Tamon", "email": "timothy@hambimedia.co.uk", "os": "windows",
 "drive_root": "G:\\Shared drives", "raws_root": "D:\\Hambi\\04. Post Production Lead",
 "style_library": "D:\\Hambi\\03. Claude\\Style Library",
 "ai_production_root": "D:\\Hambi\\03. Claude\\AI Production"}
```

- Get the editor's email from Notion `notion-get-self`, or ask.
- Read it the first time a step needs a local path (Premiere package, Style Library, AI project cache). If there's no file yet, ask once for the missing values in one message (Mac or Windows; where Drive for desktop shows Shared drives; where they keep raws), then save it. Fields they skip stay out; the step that needed them says so and carries on.
- A change is a new numbered file, never an edit.
