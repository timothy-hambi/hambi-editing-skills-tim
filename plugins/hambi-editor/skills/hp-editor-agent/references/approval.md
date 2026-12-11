# hp-editor-agent: approval handoff

Read on `Approved vN`.

## Approval → Premiere package (step 9)

Approval is `Approved v<N>` in chat (the shared sign-off word, `../../frame-delivery/SKILL.md`). A bare "approved", "signed off" or "no more notes" with no version gets a one-line question about which version.

The approved MP4s are already on Frame from their round; don't upload them again.

**Check first.** Read the comments on the approved version's Frame files (`read_comments` on each `spec.json` `frame.uploaded.<H>.file_id`). If any are still open and weren't actioned, list them and ask whether to ignore them.

**Folders.** Follow `../../hambi-editor/references/job-files.md` §7: find or create `Premiere/` in the job's project folder and its six folders (`cards`, `fonts`, `music`, `vo`, `footage`, `subtitles`), even if some stay empty. Read the editor's setup file (§8) for `drive_root` and `raws_root`.

**1. XML:** one file, `<project folder name>_v<N>.xml` (e.g. `BIOMEL CM5 HP C6_v3.xml`), in FCP7 xmeml v4, at the root of `Premiere/`.

- Structure: `<project><bin>` holding the Body sequence and one sequence per hook. Each hook places the Body sequence as a nested clipitem after its hook segments. If nesting fails to import, flatten the Body segments into each hook and note it.
- Declare each file in full once; reuse it after that as `<file id="…"/>`.
- `pathurl`s, as `file://localhost/<quoted path>` (Windows: `file://localhost/G%3a/…`):
  - **Original footage** (not the proxies): where the editor keeps it, from `raws_root` or the connected folder it came from. If the originals only exist on Frame.io or Drive and no local path is known, ask where they're kept locally; if there's no answer, point at the file name only and say in the README that it needs one relink.
  - **Everything in `Premiere/`** (cards, B-roll, VO, music): its Drive for desktop path, `<drive_root>/CLAUDE EDIT/<project path>/Premiere/<folder>/<file>`. Without `drive_root`, ask once (job-files §8).
- 4K portrait sources get Basic Motion scale 50% (3840→1920). Check this on the first import.
- A source that was rotated or cropped for the proxy gets the Basic Motion rotation, scale and position that reproduce what's recorded in `spec.json`. Add a marker naming those clips so the editor checks the framing.
- Tracks:
  - V1: the cut, with speed changes as a `timeremap` speed %;
  - V2: placeholders and B-roll;
  - V3: card PNGs, hook text overlays and the end card as `stillframe`;
  - A1: dialogue;
  - A2: music.
- Markers at frame 0 covering the grade, loudness, card editability and any approximations.

**2. Files into `Premiere/`:**

| Folder | What |
|---|---|
| `subtitles/` | Final SRTs for the Body and each hook, from the approved cues. Import in Premiere as caption tracks (File → Import, then drag to the sequence). The one-line rule and the "/" breaks are preserved |
| `cards/` | Card PNGs, hook text overlays and the end card |
| `footage/` | B-roll originals pulled from Frame.io, Drive or stock in step 3b. If they add up to more than about 2 GB, ask first whether the editor already has them locally |
| `music/` | The track the editor supplied, if any |
| `vo/` | A supplied VO file (mode B), if any |
| `fonts/` | The font files used, if they can be shared; otherwise a short note naming the font |

Upload each with `create_file` (`disableConversionToGoogleType: true`; binaries as a `base64Content` file reference, `sha256:<hex>:<path>`). Then write `README.md` at the root of `Premiere/` (job-files §7).

**Validate the XML:** it parses, ids are unique, each file is defined once, the sequence count is right, every `pathurl` points at a file that's in the package or at a known local path, and the SRTs pass the one-line check.

**Deliver:** give the Drive link to `Premiere/` in chat, with one line per folder that has files. Offer to test-import through the Premiere MCP if Premiere is open. Save the final checkpoint (`stage: "closed"`).
