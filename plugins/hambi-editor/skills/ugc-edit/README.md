# ugc-edit

**Status:** In progress

Edits a UGC (creator) ad from scratch to `standards/ugc-standards.md`, without Premiere. It works in separate categories that run together for a full edit or one at a time:

1. **Stitch** the creator's raw files to the script and any extra instructions in the prompt.
2. **Captions:** TikTok-native (TikTok Sans Semibold, white, 4 px black stroke), or the brand's approved UGC style (e.g. Revive: white caps on a square mauve box).
3. **Headlines / hook text / titles:** TikTok-native (black TikTok Sans on a white rounded box), or the brand's approved style.
4. **Music (optional):** only asked for when the raws have no music.
5. **Brand Guide (optional):** asked at the start, together with a link to previously approved UGCs to match; pulled from the Brand Guide Checklist in Notion and `brand-hubs/<client>.md` when needed.
6. **Revision:** if the job is just actioning Frame.io comments, it hands over to `ugc-revision`.
7. **Frame.io upload:** every rendered round goes into an `Edit` folder next to the raws on Frame, stacked on the previous version so comments can be compared (done by the hambi-editor plugin's Frame step, not this skill).
8. **Premiere handoff:** on `Approved vN`, the project files (XML with the shared body nested, SRTs, caption style file, headline PNGs, music, font and a README) are saved to the job's `Premiere\v<N>\` folder on your computer. They stay local and are never uploaded to Frame.

Round MP4s aren't copied to your computer: each round is in chat and on Frame (stacked per hook). Only `work\spec.json` and the transcript are kept locally, so a later session can resume.

Sign-off words: `Render vN` approves the cut sheet and renders the round; `Approved vN` signs off the concept and builds the handoff.

Use it by saying "ugc-edit" with a ticket or script and the raw files, or ask for one part only, e.g. "ugc-edit: just caption this export".

The instructions Claude follows are in `SKILL.md`, with one reference file per category in `references/` and helper scripts in `scripts/`.
