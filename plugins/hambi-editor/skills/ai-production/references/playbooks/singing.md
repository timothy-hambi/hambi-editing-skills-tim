# Playbook: singing drama and singing animation ads

Read this when the scene plan's **Format** is `singing`: a song carries the story (a singing drama, a sung product story, a music video with or without on-screen singing). It adds format-specific planning to the general rules in `SKILL.md`, `references/music.md`, `references/audio.md` and `references/models.md`. Where they overlap, the gates and safety rules in those files still apply.

**Never name a creator, channel, film studio or franchise in a prompt or a Suno style** ("in the style of …", a studio name, a film or character name). Describe the look and sound in plain words instead. This is the same reason as the "no character names" rule in `SKILL.md`: names pull in someone else's characters and design.

## 1. Script pre-check: the 7 beats
Part of the script pre-check in `SKILL.md` (intake). Suggestions for the CS only; never rewrite their lyrics.

A singing drama usually runs on seven beats. Note which ones are clear, weak or missing, with the lyric line that carries each:

| Beat | What it does |
|---|---|
| 1. Shock line | The first sung line lands the betrayal or twist straight away |
| 2. Sacrifice | What the hero gave up or did for others |
| 3. Rock bottom | The low point, said plainly |
| 4. Messenger | Someone or something shows them the way out (often where the product is introduced) |
| 5. New ritual | The product in daily use |
| 6. Glow-up | The visible change |
| 7. Revenge payoff | The person who caused the pain sees the change; the offer follows |

Also flag, in the same list:
- **Singability:** lines with too many syllables for the phrase or awkward stress.
- **Product name:** whether it's easy to sing and likely to be pronounced correctly.
- **Real brand names in lyrics** (the client's or anyone else's): Suno may refuse to generate them. Suggest a fallback line for the CS to approve.

## 2. Song style template (Suno `style` field)
Write the song plan's `style` in this order, as one paragraph, and reuse the approved wording word for word across parts, hooks and revisions (`music.md`):

1. **Genre:** one or two genres (e.g. "narrative R&B and melodic rap", "country pop with soul").
2. **Lead vocal:** one voice, described: gender, age feel, tone ("one smooth, confident male lead vocal, clear diction").
3. **Delivery:** "conversational phrasing that follows the lyrics line by line, storytelling delivery".
4. **Arrangement by section:** what the beat does where ("moody late-night beat in the verses: deep 808s, soft keys, crisp hi-hats; tension building through verse two; hard beat drop and bigger energy from verse three through the outro").
5. **Tempo and energy:** a BPM or a plain description ("steady mid-tempo, punchy and catchy"; a faster version names a BPM such as "around 140 BPM").
6. **Standard negatives**, always included: "Starts singing immediately, no long intro, no instrumental solos, no ad-libs, no spoken words, no added verses, no repeated sections, no extra chorus, clean ending."

Put genre-level exclusions (e.g. "no EDM drops") in `negative_tags`, not in the style text.

## 3. Pace check (after each take)
Part of `music.md` step 5, alongside the lyrics check. From the transcript's word timestamps, report:
- **Time to first lyric.** Over about 2 s means a long intro: the edit starts at the first lyric, not the top of the file.
- **Time to the drama.** How long until the hook's shock line is sung. If the hook takes too long to get there, or the song feels slow overall, propose a faster style **with the same lyrics** ("This is too slow. Let's go for a faster R&B rap around 140 BPM"). Only the `style` changes, as a new plan version for approval.
- **Total length.** A faster song is a shorter song: fewer shots, fewer credits and a tighter edit.

You can measure these; you can't judge whether it's catchy. That stays on the listening review.

## 4. Suno-separated stems
After the user approves a take, offer to get **Suno-separated stems** for it: Suno's Extract Stems → **Split from mix** → **Lead Vocal** and **Everything but Lead Vocal**.
- Extracting may spend Suno credits, so **the user clicks Extract** (the `music.md` rule on credit-spending buttons applies). Claude may open the song's menu and stop there.
- Downloading the two stems needs the user's go-ahead for those downloads (it's part of asking for stems). Save them as `Source Audio/Generated/<Client>_<C#>_Song_v###_<a|b>_SUNO-STEM_vocal.mp3` and `…_SUNO-STEM_inst.mp3`, next to the take they came from. Repeat for each hook version that needs them.
- **What they're for:** the lip-sync guide for singing shots, cleaner transcription for lyric checks and captions, and room to duck or extend the music under text cards in the edit.
- **What they aren't:** they're separated by Suno from the mixed take. Always call them "Suno-separated stems", never original multitrack stems, and keep the mixed take as the soundtrack (`references/audio.md`).

## 5. Hook routes (one song, several hooks)
Generate the full song once with Hook 1. For each other hook:

- **Default: Song Editor, Replace section.** As described in `music.md` (Open in Editor → select the hook section → New Lyrics → the user clicks Replace).
- **Experimental, to be tested: Remix → Use as Inspiration.** Not yet verified on our projects. Use it only if the user asks for it, or if the Song Editor route fails for that song.
  1. Claude puts the new hook's lyrics in the create form (Advanced mode) with the approved `style`.
  2. On the parent take, `⋯` → Remix → **Use as Inspiration** (Suno Pro; not "Reuse Song").
  3. More Options → **Style Influence about 85%** (just below the point where the slider turns red). Training material disagrees on whether Style Influence or Audio Influence is the one to raise, so note both values you set.
  4. Stop. The user checks the form and clicks Create.
  5. Record the result in the project `PROJECT.md` (Project-specific notes): route, slider values, and whether the voice and sound matched the parent. Until a few projects confirm it, report it as experimental.
- **Joining hooks in the edit.** Each H sequence uses its own hook audio. Where a hook version joins the shared body, overlap the audio by a few frames and cut on a phrase boundary, so the swap isn't audible. The join stays on the listening review.

## 6. Planning the visuals
- **Song first, then storyboard.** Shot timings come from the approved song's word and beat map (`references/audio.md`). If the plan is made from the script only, mark every timing provisional (expect about 10% drift) and say so in the plan.
- **Shot length.** Use the pace preset from `SKILL.md` (Standard about 2.8 s, Fast about 1.7 s). Cut on the lyric, not on bars of instrumental.
- **Lyric per shot.** The plan's Line column carries the sung line for each shot, so the CS can read the story against the pictures.
- **Expressions carry the drama.** Plan a close-up for every shock, hurt or smug beat ("really close on her face: total shock, eyes wide, mouth open"), and check them in review (`SKILL.md`, review sheet).
- **Platform safety.** Keep intimate or betrayal beats suggestive, not explicit (e.g. "under silk sheets, she leans in and whispers"), and note in the plan where a shot was softened to stay ad-safe.

## 7. Pixar-style singing look (stylised family)
For the stylised version of this format. The style block goes in the image prompt; the video prompt covers motion only (`models.md`).

- **Look:** "Stylised 3D animated feature-film look: soft rounded shapes, slightly oversized expressive eyes, readable brows and mouths, smooth skin shading with subtle texture, warm saturated palette."
- **Light:** "warm key light with a soft rim light separating the character from the background; gentle depth of field."
- **Framing:** 9:16, faces large enough to read on a phone; mouth visible and unobstructed on any line that will be lip-synced.
- **Cast:** the same characters the whole way, from the approved foundations (`SKILL.md`, Visual foundation). Second looks (party outfit, glow-up) are edits of the approved base image.
- **Models:** Kling 4.0 by default for stylised shots; on-screen singing follows `models.md` (Kling 4.0 + `sync_so`, with the first-test comparison). Realistic singing uses Seedance 2.5.
