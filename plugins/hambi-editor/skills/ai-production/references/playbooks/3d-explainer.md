# Playbook: 3D explainer ads (technical-grid and studio styles)

Read this when the scene plan's **Format** is `3d-explainer`: a narrated, fast-cut ad that explains a problem and a product with 3D subjects, cross-sections and "inside the body" visuals on a clean technical background. It adds format-specific planning to the general rules in `SKILL.md` and `references/models.md`; the gates there still apply, including the frame-pair lock list, the 5–7 sentence frame prompts and the base negative prompt.

**Never name a creator, channel, studio or franchise in a prompt** ("in the style of …", a channel name, a film or character name). Describe the look in plain words, as below. Names pull in someone else's characters and design.

## 1. The look: set per project
The hard part of this format is deciding what each shot shows; the animation follows from good start and end frames. Plan the pictures first.

**The scene plan sets two choices for the whole project, and records both in the project's `PROJECT.md`** (under "Format and pace": `Render style:` and `Background:`):

| Choice | Option A | Option B |
|---|---|---|
| **Render style** | **Photoreal clinical 3D:** realistic materials and anatomy, precise and instructional | **Soft semi-3D:** rounded, simplified geometry; matte-to-satin surfaces; friendly but still clinical |
| **Background** | **Blue technical grid**: a bright blue field (#00BFFF range) with a thin, low-opacity light cyan/grey square grid as an **abstract overlay behind the subject, not a floor**. The subject floats in front of it; the grid doesn't recede in perspective and nothing stands on it | **Natural studio gradient:** a soft, clean gradient backdrop with **gentle contact shadows** under the subject |

Any combination works. Propose one per project, with a one-line reason, and keep it for every shot so the look doesn't change mid-ad.

**Style block** (start of every image prompt in this format; use the sentences for the chosen options):
- Render style A: "Photorealistic clinical 3D render, realistic materials, precise instructional-manual perspective."
- Render style B: "Soft semi-3D render with rounded, simplified geometry and matte-to-satin surfaces."
- Background A: "Isolated in front of a bright blue (#00BFFF range) background with a thin, evenly spaced square grid as a flat abstract overlay behind the subject: perfectly horizontal and vertical low-opacity light cyan lines, not a floor, no perspective, no numbers or labels."
- Background B: "Isolated on a natural, softly lit studio gradient backdrop, with a gentle contact shadow directly under the subject."
- Always: "One centred subject, uncluttered frame, straight-on, macro to medium close-up. Even, soft, clinical lighting with clear subject separation."

Then the shot's own 5–7 sentences (materials, surfaces, spatial relationships, light direction and softness, camera distance), per `SKILL.md`.

- **People** in this format show the problem by posture and situation, not faces: **no emotional expressions** (see the shot rules). They come from approved foundations like any other project (`SKILL.md`).
- **Inside the body:** semi-transparent glass or X-ray bodies with one glowing organ or system (spine, brain, gut, skin layers) in warm orange/gold against the cool background.
- **Text:** none in frames. Labels, prices and offer cards are added in the edit, following the project's text-on-screen rules.
- **Video model:** Kling 4.0 by default (stylised and scientific). Realistic product or lifestyle inserts follow `models.md`.

## 2. Shot rules (this format only)
Every shot in this format:
- has **one centred subject**;
- is **uncluttered**, with nothing in frame that isn't part of the idea;
- has **no emotional expressions** on people or characters (neutral faces; posture and situation carry the problem);
- is **readable on a phone in under a second**. Every frame gets the one-second check from `SKILL.md`, not only hooks.

**Explainer negatives**, added to the base negative prompt from `SKILL.md` ("No text, no labels, no UI, no stray hands, no extra props") in every image and video prompt:
- always: **"no cinematic lighting"** (no dramatic rim light, lens flare, haze or moody contrast);
- with render style B (soft semi-3D): also **"no photorealism"**.

## 3. Concept options for key explanation beats
On top of the 2–3 options per hook that `SKILL.md` asks for, this format also offers **2–3 visual concept options for each key explanation beat**: the problem, how it works, why the alternatives fail, and the result. Give each option:
- a name;
- what you see;
- which shot-library archetype it uses;
- why it reads instantly.

Wait for the user's pick. Other body beats get one proposal each.

## 4. Shot library
Pick from these when writing the storyboard; each is a proven way to show an idea in one shot. Combine with the style block and the shot rules.

| Shot | Best for | Start → end |
|---|---|---|
| **Demonstration object** | Showing how the product or a simple model works, step by step | The object at rest → the one action it performs (opens, presses, dissolves) |
| **Medical close-up** | Anatomy or a body detail the problem lives in (skin pores, a joint, a tooth) | The area at rest → the condition shown (inflamed, thinning, clearing) |
| **Highlighted problem** | Pointing at exactly what's wrong | The subject plain → the problem area isolated or lit while the rest dims |
| **Action moment** | The instant something happens (a capsule breaks, a drop lands, a fibre snaps) | Just before → just after the moment |
| **Cross-section** | How something works inside (fruit, skin, fat cells, a capsule) | Whole object → cleanly cut open in a precise cross-section, interior visible |
| **Glass/X-ray body** | Where in the body the problem or effect is | Body with the area dull → the area glowing or changing |
| **Scale comparison** | "Millions of people have this" / "this is how much…" / tiny vs huge | One figure or item → many figures or a growing pile; or the subject beside a familiar object for size |
| **Technical grid environment** | Abstract "lab" moments: data, process steps, a system at work, without a literal setting | Subject alone against the grid overlay → the process step shown (parts separate, a flow lights up) |
| **Isolated specimen** | Presenting one ingredient, cell, organ or product like a museum or lab specimen | Specimen centred and still → a slow turn or a single detail revealed |
| **Problem posture on the background** | The problem, felt (tiredness, pain), with a neutral face | Person slumped on a bed or chair in front of the background → a small change of posture |
| **Shelf of rivals** | What doesn't work | A shelf of generic products → the rivals marked as wrong in the edit (crossed out per the project's text-on-screen rules), the hero product left clean |
| **Ingredient or label macro** | Proof, a hidden ingredient, a "read the label" moment | Macro on the label → focus pull to the key line (text added in post if the frame's text isn't reliable) |
| **Before/after on the same subject** | The result | Same framing and subject; only the condition changes |
| **Product hero** | The answer | Product centred in front of the background → a slow turn or a glow; the real pack from genuine product references |
| **Offer end card** | CTA | Product pair or bundle → bold offer added in the edit |

## 5. Start and end frames
Every shot in this format has a first and a last frame. The pair follows the last-frame rule and the **frame-pair lock list** in `SKILL.md`:
- Generate the **first frame** with the style block, the shot's 5–7 sentences and the negatives.
- Generate the **last frame from the approved first frame**, passed as the main reference. The prompt opens: "Same exact scene, camera angle and distance, framing and scale, lighting and shadows, colour palette, background colour and grid placement as the reference. Only [the one change] is different: …". End with: "Everything else remains identical; no new elements, no text."
- One change per pair (cut open, glows, shrinks, fills). If two things change, it's two shots.

## 6. Chained transitions
This format's signature is a run of seamless transitions rather than hard cuts. Plan them in the scene plan's **Chains into** column (`SKILL.md`):
- Shot N's **last frame** is reused as shot N+1's **first frame** (the same approved file, not a new generation). That shot then needs only its own last frame.
- Each later state is made as an edit of the previous image ("the same woman, now finishing the glass"; "the same woman, close-up of her thigh skin, visible texture").
- Video for each shot uses both frames: Kling 4.0 `start_image` + `end_image` (Higgsfield) or `first_frame_url` + `last_frame_url` (Kie). For a realistic shot on Seedance 2.5, check last-frame support for the platform first (`references/models.md`).

**Transition prompt pattern** (video prompt, motion only):
> Smooth, seamless continuous transition from the first frame to the last frame: [what physically moves, e.g. "the juice drains from the open cantaloupe and flows down to fill her glass"]. One continuous camera move: [e.g. "slow downward tilt"], ending exactly on the last frame's framing. Same lighting and background throughout. No cuts, no new objects, no text, no music, no cinematic lighting.

- Name the moving element and where it ends up. Keep one continuous action and one camera move.
- If a transition morphs or jumps instead of flowing, offer one retry (approved by the user, as every retry is) or a hard cut on that boundary. If the retry also fails, propose the hard cut rather than more retries.
- In the edit, chained clips sit back to back; trim only the handles and keep the join frame.

## 7. Narration and sound
- This format is narrated: the VO is supplied by the CS (usually ElevenLabs) before the scene plan is timed (`references/audio.md`). The narrator's delivery is fast, slightly conspiratorial and documentary-like. Choose or design a voice with that delivery; **never clone a real person's voice** (`references/audio.md`).
- Music: a tense, "sneaky" pizzicato or plucked-strings bed, quiet under the VO. Music is chosen by the editor or the user; leave A3 for it.
- Generated sound effects (whooshes, liquid, squelches) are useful in this format; keep them on A2 and check they don't sit on speech.

## 8. Planning checklist
- Render style and background chosen and recorded in `PROJECT.md`.
- Hooks and key explanation beats each have 2–3 concept options, and the user has picked.
- Every script line has a picture in the Line / shot columns; ideas come from the shot library before inventing new ones.
- Every shot follows the shot rules (one centred subject, uncluttered, neutral faces, readable in under a second).
- Every shot has first + last frames that meet the lock list; chains are marked.
- Base and explainer negatives are in every prompt.
- Pace preset chosen (`SKILL.md`); this format usually runs Fast.
- Product shots use genuine product references; anything that hides the product (a mystery jar) is made from the real photo.
