# Shared rules (every sub-skill)

Rules that are the same in every hambi-editor sub-skill. Read this once per chat, at the start of a job or a resume. A sub-skill only adds what's specific to it.

## 1. Sign-off words

| Word | When | What happens |
|---|---|---|
| `Render vN` | The cut sheet / change sheet is signed off | Render, QC, deliver in chat, then hand the round to `frame-delivery` (upload and stack) |
| `Approved vN` | The concept is signed off, no more notes | Final handoff only: Premiere package, close-out. No new render and no new upload (the approved version is already on Frame) |

- Never render without `Render vN`; never build the handoff without `Approved vN`.
- A bare "approved" or "render" with no version gets a one-line question, never a guess.
- Notes or tweaks in place of either word: revise the sheet (or the edit) and ask again.

## 2. House standards and where to find them

Every sub-skill reads `standards/editing-standards.md`, plus `standards/ugc-standards.md` on UGC edits, plus `brand-hubs/<client>.md` (lowercase, hyphenated) when it exists. They live in the `hambi-editing-skills-tim` repo. Find it in this order, use the first that works and say in one line which copy you used:

1. **The Project copy:** in a Project with the repo synced, read the files with the Projects tool (`project_read`).
2. **The local clone:** if the chat is linked to the editor's computer and they have a clone (Tim's: `D:\Hambi\03. Claude\hambi-editing-skills-tim\hambi-editing-skills-tim\`). It may hold unpushed changes, so it beats GitHub outside the Project.
3. **GitHub (public):** `git clone --depth 1 https://github.com/timothy-hambi/hambi-editing-skills-tim hambi-repo`; if that fails, WebFetch `https://raw.githubusercontent.com/timothy-hambi/hambi-editing-skills-tim/main/<path>`.
4. **None reachable:** stop and say so. Never plan, render or QC an edit without the house standards.

**Read them once per chat** (at the start of the job or on resume), not every round. Re-read only if the user says a standard or Brand Hub changed.

The Style Library is local only, at the path in the editor's setup file (`job-files.md` §8). Without the linked computer or the path, say so in one line and carry on without it.

## 3. Frame.io and Drive are read-only for sub-skills

- Call `mandatory_init` once per conversation (Hambi account `eb4ebb8d-7328-4a67-b3ac-aa654a019fd1`).
- Sub-skills only read from Frame and Drive sources (footage, comments, originals). Never upload, comment on, reply to, resolve, move, rename or delete anything there. The only Frame writes are `frame-delivery`'s; the only Drive writes are the job files in `job-files.md`.
- Folder listings can run past 70k characters: let the tool save them to disk and parse with `jq`.
- A creator's personal Drive folder lists as empty through the connector: ask for a local download into a connected folder and stage it.
- Frame comment attachments (reference images) can't be downloaded through the connector: ask the user to paste the image in chat.

## 4. Feedback rounds

**Read the notes fresh every round.** Frame can't wake the chat, and reviewers add notes after the first read.

- **Frame comments:** `read_comments` on each hook's or variation's latest file in `spec.json` `frame.uploaded`. Skip comments already marked complete. Also act on any earlier-version comment not actioned yet, and say so.
- **Timecodes** are `HH:MM:SS:FF` at the cut's fps (`00:00:29:06` = 29.2 s at 30 fps); a comment's `duration` is in frames. Map each note onto the version it was left on, using that version's `spec_v<N>.json`, not the current one.
- **Chat notes:** take the hook (or variation) and timecode from the note; ask once if either is missing.
- **Shared body:** a note that lands in a body every hook shares applies to every hook. Say so.
- If `spec.json` isn't in the workspace (a new chat), run the resume check (`job-files.md` §4) first.

**Reply in chat** with a numbered list in the same reply as the new round: one line per note, who left it and where (hook, timecode), then **done** with what changed, or **dismissed** with the reason (e.g. it conflicts with the ticket or client rules). Never reply on Frame.

**Versioning.**

- `vN` in every filename; never overwrite a delivered version. Each note becomes a `spec.json` change and the version goes up.
- Re-render only the sequences that changed. A body change changes every hook that uses it.
- A round delivered only in chat still counts, so the next round is a new `vN`. Gaps in a Frame stack (v1 → v3) are fine; say so.

## 5. Sorting the notes into the standards

After each round, sort the notes and **offer** the change. Never write without an OK.

| Applies to | Goes in |
|---|---|
| Every edit type | `standards/editing-standards.md`: a new numbered rule, `version`/`updated` bumped, a dated line in `standards/CHANGELOG.md` |
| All UGC edits | `standards/ugc-standards.md`, same |
| One client | `brand-hubs/<client>.md` (create it if needed), with a dated line in `brand-hubs/CHANGELOG.md` |
| Tim's style for a category (HP) | That category's `_style_profile.md` in the Style Library |
| This ad only | Stays on the ticket |

Never put dates or "(Added …)" notes inside a rule. Write repo changes to the local clone (never only to a workspace copy, which is thrown away) and give the GitHub step: the file ready in the clone plus a suggested commit message, so the user can commit and push in GitHub Desktop and then Sync now in the Project.
