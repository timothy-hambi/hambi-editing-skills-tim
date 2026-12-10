---
name: ugc-standards
description: Hambi Media house standards for UGC (creator) ad edits. Read by the UGC edit-from-scratch subskill and by ugc-revision before planning, building or reviewing a UGC cut.
version: 0.6
updated: 2026-12-10
source: Client and internal Frame.io feedback on UGC edits: HG C2 The Whisk Is On Us (Esme), RC C4 Tried Collagen, Got Nothing (Dan), RC C6 Last January vs This January (Claire), Dec 2026
owner: Tim Tamon (Post Production Lead, Systems)
---

# Hambi UGC Standards

These rules apply to every UGC edit unless the ticket or the client's Brand Hub says otherwise. UGC should look and sound native to TikTok and Instagram, not like a branded ad.

**Order of authority:**

1. The ticket.
2. The client's Brand Hub.
3. This file.
4. `editing-standards.md`, for anything this file doesn't cover.

Where this file and `editing-standards.md` conflict on a UGC edit, this file wins. Note the conflict in the handoff.

---

## 1. Captions

- **UC1.** Captions are TikTok-native: TikTok Sans Semibold, 65 px on a 1080×1920 frame, white, with a 4 px black stroke and no shadow. 65 px is the default size (changed from 58 px on 2026-12-09); go smaller only when a single cue won't fit the 900 px safe width. Proxima Nova Semibold with the same stroke is an accepted alternative, but only with a full licensed font file; web-kit subsets are missing glyphs.
- **UC2.** Only one caption cue is on screen at a time. A cue ends exactly as the next begins, and two lines of dialogue never stack.
- **UC3.** Keep each cue to one line, two at most, and sit captions at about 62% of frame height, clear of the bottom 35% UI zone.
- **UC4.** Never split a product name across caption cues. Keep the full name on one cue ("Revive Enhanced Plus", not "Revive Enhanced" / "Plus has"), and hold that cue until the next word is actually spoken. Where the name deserves emphasis, show it as a title card instead of a caption. (Added 2026-12-08)
- **UC5.** Only hide a caption under a headline when it repeats the whole headline. If the caption and the headline just share a few words (the caption "actually taking." under the title "HOW MUCH ARE YOU ACTUALLY TAKING?"), keep the caption on. (Added 2026-12-08)
- **UC6.** No single sentence-ending word on its own cue. Pull the previous word down to join it ("after all.", not "all." alone). (Added 2026-12-08)

## 2. Text overlays

- **UO1.** Overlays are TikTok-native: a white rounded box with black TikTok Sans Semibold text, centred at the top of frame inside the safe zone. They should look neither branded nor half-styled lo-fi.
- **UO2.** Each overlay line appears on the word it matches in the VO. Drop any overlay line that isn't said, because it reads as misaligned.
- **UO3.** Build lists line by line in sync with the VO rather than showing the whole block at once. If a stack would cover the creator's face, show one line at a time and make it bigger.
- **UO4.** Break long overlay copy into short, readable lines (e.g. "1 ingredient" / "13g grass-fed collagen a scoop"). Never use a single run-on line with stray punctuation.
- **UO5.** Overlay copy must match the VO, so a "£3 whisk" card can't sit over "cost me a tenner". Where the ticket copy contradicts the VO, flag it and follow the VO.
- **UO6.** The last CTA overlay ("LINK BELOW 👇") holds right through the final frame, including any tail padding. It never drops off before the video ends. (Added 2026-12-08)
- **UO7. Apple emojis only.** Every emoji on screen, in overlays, lists and captions alike (❌ ✅ 👇 ⭐ and so on), must be the Apple design, as it looks when typed on an iPhone. Never use Google Noto, Windows/Segoe, Twemoji or a font's built-in emoji: they read as non-native and reviewers spot them. In Premiere, use Apple emoji PNGs rather than typing the emoji into a text layer on Windows. Claude renders them from the `emoji-datasource-apple` image set. (Added 2026-12-09)
- **UO8. Split-screen ❌/✅ lists.** In a before/after split screen, each ✅ item sits directly across from the ❌ it answers. Every row gets the same gap, measured from the end of one row to the start of the next. Where one side wraps to two lines and the other doesn't, centre the shorter item against its partner so the gaps look even on both sides. (Added 2026-12-09)
- **UO9. UGC CTAs are not HP CTAs.** UGC doesn't use the HP end card or the Brand Hub's HP CTA video. The CTA is a simple on-screen prompt, usually a "Shop now" button or a "Link below 👇" overlay, shown for the last few seconds and held to the final frame (UO6). Follow the script for the wording and the moment it comes on (e.g. on "I've left a link below"). Use an offer line only if the script or VO has one ("15% OFF YOUR FIRST ORDER"). Add a branded end card only if the ticket asks for one. (Added 2026-12-10)

## 3. Picture and VO sync

- **UV1.** In a comparison, show each product on the words that describe it. The cheap one goes on "batteries", "cheap plastic" and "one cost me a tenner"; the hero product goes on "USB-C", "stainless steel" and "mixes it smooth". Re-cut B-roll to match, and cut any shot that isn't on-story.
- **UV2.** Creator raws often reuse the same clips across hooks. Pool shots across the hook files to fill gaps, but don't repeat a shot within one hook.
- **UV3.** Static shots can be slowed to fill time without it showing. Avoid slowing talking heads or anything with lip sync.
- **UV4. Seamless pause cuts.** When you take a pause out of a continuous shot, make the cut **right before the next line of dialogue starts**, not in the middle of the pause or of a movement. A cut mid-movement leaves one or two frames where the creator's hands, head or props jump to a different position, and reviewers read that as a glitch (flagged twice on RC C4). (Added 2026-12-08)
  - Out-point: just after the previous line's last sound (see `editing-standards.md` P10 for word tails). In-point: 2–3 frames before the voice onset of the next line.
  - Before export, step through the frames either side of every pause cut. If the movement doesn't line up, move the cut a few frames, keep the pause, or cover the join with B-roll or a punch-in that starts exactly on the cut.
  - Don't split a pause inside an action the viewer is following (writing on a board, pouring, opening a box). Either keep the action continuous or cover it.

## 4. Audio

- **UA1.** Where a creator jump cut clips the end of a line into the next one, add a short pause of about 0.3 s. Fill it with the creator's own room tone or bed from a natural pause, not digital silence, and slow a static shot to cover the gap.

## 5. Reviews and social proof

- **UR1.** Make review screenshots readable on a phone by enlarging them to about 960 px wide, centred, with a soft shadow. Remove any summary text overlay (e.g. "4.9★ · 1,800 reviews") that competes with them.
- **UR2.** Ask the creator or AM for a clean plate of the review shot so the enlarged cards sit inside the safe zone without the original card showing underneath. Align the clean plate to each hook by its audio.

---

## Pre-export checklist (UGC additions)

Run this together with the `editing-standards.md` checklist.

1. [ ] Captions are TikTok-native at 65 px with a 4 px stroke (or the brand's approved UGC style), and only one cue is ever on screen (UC1–UC2).
2. [ ] Product names sit on one cue, partial headline overlaps keep their captions, and no sentence-ending word stands alone (UC4–UC6).
3. [ ] Overlays are native white boxes (or the brand's approved UGC style), timed to the VO, with no unsaid lines (UO1–UO2).
4. [ ] Overlay copy agrees with the VO, and the last CTA overlay reaches the final frame (UO5–UO6). No HP end card unless the ticket asks for one (UO9).
5. [ ] Every emoji on screen is an Apple emoji (UO7).
6. [ ] Split-screen ❌/✅ rows line up across the split, with even gaps (UO8).
7. [ ] In comparisons, the picture shows the right product on the right words (UV1).
8. [ ] Every pause cut lands right before the next line, with no 1–2 frame movement jump either side (UV4).
9. [ ] No clipped dialogue at jump cuts (UA1).
10. [ ] Review cards are readable and inside the safe zone (UR1–UR2).

---

## Feedback loop

- Add UGC-specific feedback here as a new numbered rule in the right section, with the date.
- Feedback that applies to every edit type (UGC and HP) goes in `editing-standards.md` instead.
- Client-specific feedback goes in that client's Brand Hub.

### Changelog

- 2026-12-07: v0.1 created from HG C2 The Whisk Is On Us (Esme): client Frame.io notes on H1/H3, plus Tim's v1 notes (TikTok-native captions with a stroke, the dialogue gap, the review clean plate).
- 2026-12-08: v0.2 added UC4 (product names on one cue, or a title card), UC5 (only hide captions that repeat the whole headline), UC6 (no lone sentence-ending word), UO6 (last CTA overlay to the final frame) and UV4 (cut pauses right before the next line; no mid-movement jump cuts). Source: Tim's and the AM's Frame notes on RC_C4_TriedCollagenGotNothing v1–v4.
- 2026-12-09: v0.3 added UO7 (Apple emojis only, everywhere on screen) and checklist item 5. Source: AM Frame note on RC_C6_LastJanVsThisJan H2 v3 ("are these definitely apple emojis?") and Tim's follow-up.
- 2026-12-09: v0.4 added UO8 (split-screen ❌/✅ rows aligned across the split with even gaps) and checklist item 6. Source: AM Frame note on RC_C6_LastJanVsThisJan H2 v3 (06:03).
- 2026-12-09: v0.5 set the UC1 caption default to 65 px (was 58 px) and updated checklist item 1. Source: Tim's Frame note on CS_C5_HairdresserWinterGrey H1 v1 ("The subtitle font is small, can we set a new default to 65px").
- 2026-12-10: v0.6 added UO9 (UGC CTAs are a "Shop now" button or "Link below 👇" overlay to the final frame, per the script, not the HP end card) and extended checklist item 4. Source: Tim, on Naydaya_CM4_UGC_C2_ConfidentCate v1.
