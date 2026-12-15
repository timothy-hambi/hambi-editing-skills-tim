---
name: ai-production
description: AI ad production for Hambi in Cowork, from Notion ticket to scene plan with a recommended video model per shot, Nano Banana Pro stills for approval and Higgsfield videos (Kling 4.0 for stylised and scientific animation, Seedance 2.5 for UGC, realistic and singing shots), uploads every clip round to Frame.io (CM# › INT › AI › C# › Generated) through the plugin's frame-delivery step, then, once every clip is approved, hands the clips to hp-editor-agent for the rough cut and Frame rounds (CM# › INT › AI › C#). Use whenever the work involves an AI production project or Notion AI ticket, scene plans, frames, storyboards, Kling, Seedance, Higgsfield or Kie generations, model choice, singing or music-video concepts, Suno songs, lip-sync, 3D explainer or blueprint-grid concepts, start and end frames or chained transitions, even if the user only says "new AI project", "let's begin", "continue", "proceed" or "pick up where we left off" on an AI job.
---

# AI production (to hp-editor-agent)

A sub-skill of the hambi-editor plugin. Takes an AI concept from ticket to approved generated clips, uploads each clip round to Frame.io through the plugin's `frame-delivery` step, then hands the clips to `hp-editor-agent` for the rough cut and everything after it. Based on Raygen's `hambi-ai-production` skill, with its Premiere stage replaced by the hand-off, and its Claude Code hooks and PowerShell approvals replaced by chat approvals recorded in `Agent/approvals.json`.

```
ticket ─► scene plan ─► foundations ─► frames ─► clips ─► frame-delivery (ai-clips: CM# › INT › AI › C# › Generated)
                                                   │
                                     all clips approved ─► hp-editor-agent ─► frame-delivery (ai: CM# › INT › AI › C#)
```

Connected tools decide what's actually possible: report unsupported operations plainly, and never say a generation, download or check succeeded without verifying it.

**"Proceed" from the user means continue the remaining tasks or begin the task.** It doesn't skip any approval gate below.

**Where things are.** This skill's folder is `${CLAUDE_SKILL_DIR}`. `scripts/<file>` means `python3 "${CLAUDE_SKILL_DIR}/scripts/<file>"`, and `references/<file>` means `${CLAUDE_SKILL_DIR}/references/<file>`. Projects live on the computer under `<ai_production_root>\<year>\<MM. Month>\` (`ai_production_root` comes from the editor's setup file, `../hambi-editor/references/job-files.md` §8; Tim's is `D:\Hambi\03. Claude\AI Production`; pass it to `new_project.py --device-root`) with a workspace copy at the same relative paths under `/home/claude/ai-jobs/`; commit rules are in `references/checkpoint.md`. Each checkpoint is also saved to the job's folder on the **CLAUDE EDIT** shared drive, `CLIENT / CLIENT CM# / CLIENT CM# AI C# / work/`, the same folder hp-editor-agent uses for the cut.

## Start of every session
1. **Cowork check.** `device_list_dir`, `device_stage_files`, `device_commit_files` and `SendUserFile` must all be in the tool list. If any is missing, reply only: "This skill needs Cowork, because the project and clips are saved on your computer and hp-editor-agent cuts from there. Please open a Cowork session in the Claude desktop app with access to the AI Production folder and send the same message there." Start nothing else.
2. **Environment.** Stage `<ai_production_root>\_environment.md`: the verified model IDs, Higgsfield tool names, reference format and costs. If it's missing, run `references/setup.md` first.
3. **Resume or start.** If the user names an existing project or says "continue" / "pick up where we left off", follow the resume steps in `references/checkpoint.md` and carry on from the checkpoint's `next_action`. Reuse saved intake, transcripts, reference findings and plans; don't redo them.

## New project
The user starts with something short, such as "New AI project. Ticket here [link]. Let's begin." That is the full instruction. Don't ask them to spell out the steps.
1. Read the Notion ticket. Take the client, campaign month (CM#), concept number (C#), product, concept title, number of hooks and due date from it. Ask only for values the ticket genuinely doesn't contain.
2. Create the project: `scripts/new_project.py --client … --cm … --concept … --product … --title … --hooks … --ticket "<link>" --due … [--platform Kie]`. It builds the workspace folder tree, `PROJECT.md` and `Agent/approvals.json`, and prints the workspace and computer paths. If the computer folder already exists, resume it instead and say it was an existing project.
3. Save the ticket intake into `Agent/`, commit `PROJECT.md` and the intake, then continue straight into intake (references, audio, the script pre-check below) and the scene plan.
4. Fill in the rest of `PROJECT.md` (style, continuity, audio) as the intake establishes them.

## Source of truth
1. Latest explicit instruction from the user.
2. The ticket's populated Editor Ticket section.
3. If that's empty: the populated production script and the detailed AI scene breakdown.
4. Detailed production hooks override earlier rough hook ideas.
5. Supplied audio decides what was actually recorded and how long the edit runs.

Read the ticket once, save the intake (`Agent/<Client>_<C#>_Intake_v001.json`) and reuse it. Re-fetch only to check for changes before reporting, or for an unresolved detail. Collect conflicts and raise them together rather than interrupting production for each one.

### Script pre-check (intake)
Before the scene plan, check the script and send the findings as **one list of suggestions for the CS**, together with any conflicts. Never rewrite the script or lyrics yourself; the CS decides.
- **Couldn't verify:** prices, offers, bundles, guarantees, awards and claims that don't match the product page, the brief or the client's materials, or that you couldn't check. Say where you looked.
- **Platform risk:** lines or scenes likely to get the ad limited on Meta or TikTok (explicit content, health claims the product can't make, before/after wording), with a suggested softer version.
- **Real brand names in lyrics or VO** (the client's or anyone else's): generators may refuse them, and competitor names are a legal risk. Suggest a fallback line.
- **Singability and pronunciation** (sung or spoken): lines too long for their phrase, awkward stress, and whether the product name is easy to say or sing.
- **Format checks:** the playbook for the project's format adds its own (for singing, the 7-beat check in `references/playbooks/singing.md`).

## Formats and playbooks
The scene plan names the project's **Format**, from the ticket and references:

| Format | When | Playbook |
|---|---|---|
| `singing` | A song carries the story: singing drama, sung product story, music video with or without on-screen singing | `references/playbooks/singing.md` |
| `3d-explainer` | Narrated explainer in clinical or soft semi-3D, on a blue technical-grid overlay or a studio-gradient background: cross-sections, inside-the-body visuals, chained transitions | `references/playbooks/3d-explainer.md` |
| `general` | Anything else (UGC, claymation story, product demo…) | none; this file and the references below |

**Before writing the scene plan, read the playbook named by the plan's format**, and follow it for that project's song, look, shot ideas and transitions. Record the format in `PROJECT.md`. A project mixing formats (for example a UGC hook into a 3D explainer body) names one format per section and reads each playbook.

**Never name a creator, channel, studio or franchise in a prompt or a song style** ("in the style of …", a film, a character). Describe the look and sound in plain words. The playbooks give wording to use.

## Stages and approvals

| Stage | Action | Gate |
|---|---|---|
| Intake | Ticket, references, folders, audio | Proceed |
| Scene plan | Format and playbook, pace, **2–3 visual concept options per hook**, story, shots with IDs, timing against the audio, frames per shot, **recommended video model per shot**, asset needs, credit estimate | **Wait for approval** (and the user's pick of hook concepts) |
| Song (only when generating one) | Lyrics from the script → song plan → Suno in the browser: Claude fills in the form, **the user clicks Create** (`references/music.md`) | **Plan and finished song each wait for approval** |
| Visual foundation | Principal characters (and their second looks), environment, product treatment (and any mystery variant) | **Show for approval** |
| Scene frames | One still per shot (first frame; last frame only when it helps) | **Show for approval** |
| Video | Each shot on its approved model, from approved frames | Proceed once that shot's frame is approved |
| Clip review | Every generated clip uploaded to Frame.io (frame-delivery, `ai-clips`) and shown in a review reel | **Show for approval** |
| Hand-off | All clips approved → shot map → `hp-editor-agent` (`references/handoff.md`) | Proceed once `approvals.py ready` passes |
| Edit | hp-editor-agent's own workflow: Render v1, Frame rounds and comments, `Approved vN` → Premiere package on Drive | hp-editor-agent's gates |
| Regeneration | Edit notes that need a new still or clip come back here | Normal frame and clip gates |

Approval can cover a clearly named batch ("B01–B06 approved"). Approval of one test image is never approval of other scenes.

### Scene plan
Write it twice from the same content: `Agent/<Client>_<C#>_Scene_Plan_v###.md` to show the user, and the matching `.json` (format in `scripts/build_handoff.py`'s docstring: format, pace, platform, audio files, `clip_sound`, and one object per shot with the table's columns plus `time_in`/`time_out` in seconds). Every new plan version gets both files.

Besides the shot table (see "Choosing the video model"), the plan states:
- **Format** and the playbook read.
- **Hook concepts.** For each hook, offer **2–3 visual concept options**, each with a short name, what you see (one or two lines), and why it reads instantly on a phone. Wait for the user's pick before writing that hook's shots and frames. **Body beats get one proposal each** (the user can still ask for alternatives). A playbook can ask for options on more beats; the 3D explainer playbook does for its key explanation beats.
- **Pace**, offered as two presets with the resulting shot count for each: **Standard** (about 2.8 s per shot, like most proven ads) or **Fast** (about 1.7 s per shot, roughly double the shots, frames and clips). Shot lengths still follow the audio's phrases and beats; the preset sets the density.
- **Preview batch (optional).** Offer to approve and generate only the opening section first (about the first 30 s, roughly 10–12 shots at Standard pace). It's an ordinary named batch; the rest is approved later as its own batch.
- **Credit estimate,** shown once under the table: number of stills and clips per model, times each model's cost from the environment file, with a total per platform. Where a cost isn't recorded, say "cost not recorded" rather than guessing. It's information for the approval, not an extra gate.
- **Edit notes for hp-editor-agent:** what post adds (headlines, captions, badges, end card), whether the clips' own sound is kept as an SFX bed or muted, and any shot that's meant to be cut to real product footage instead.

### Review format (storyboard sheet)
Every approval round (foundations, scene frames, clips) is presented from one spec saved in `Agent/review/`, built with `scripts/make_review_page.py`:
- `--sheet <Client>_<C#>_<Stage>_Review_v###.jpg`: one contact sheet. **Send it in chat with `SendUserFile` (`display: render`)** so the user reviews it right there, and can share it with the CS.
- `--output <Client>_<C#>_<Stage>_Review_v###.html`: commit it with the media to the computer folder (`Agent/review/`, media paths relative to it) so the user can open it in Chrome or Edge.
- **Clip rounds** also get a review reel: `scripts/make_animatic.py` joins the round's clips in script order with each shot ID and model burned in, into `Agent/review/<Client>_<C#>_Video_Review_v###.mp4`. Send it with `SendUserFile` (`display: render`) so it plays in chat. Add `--audio` with the soundtrack only as a rough timing check, and say so.

Spec rules:
- **Title:** `AI <Client> <C#> <Concept> (<Product>) - <what's shown> for approval (<status>)`, e.g. "AI HP C30 Creaglow Claymation (Free Soul) - first frames / storyboard for approval (no videos yet)". Add "no text in frames, post adds all text" when that applies.
- **One sheet per project.** Never combine projects on one sheet.
- **Order:** script order, hooks first, then body scenes, then CTA. Six columns.
- **Label** uses the plan's names (Hook A / Hook 1, Scene 1, Scene 3a…), with **timing** from the audio map when known ("~5 s" or "9-16 s").
- **Description:** one short line saying what happens in the shot, from the approved plan.
- **VO:** the line spoken or sung over the shot, when there is one.
- **Post:** text, graphics and badges that will be added in the edit (shown in red), so the CS can see what isn't in the frame.
- A shot with a last frame gets a second card straight after its first frame, labelled "Scene 6 (last)".
- For clip rounds, use the video files as images: the HTML plays them and the sheet shows their first frame.
- Flag problems in the card's `status` (red), e.g. "broken: regenerate once?" or "awaiting approval".
- **Check before presenting** each frame round, and flag failures in `status`:
  - the right people from the plan's Who column;
  - the right outfit or second look;
  - the product treatment from the Product column;
  - **expressions strong enough to read on a phone** wherever the beat is emotional (shock, hurt, relief, smugness). A flat face on an emotional beat is a problem to flag, not a pass. The `3d-explainer` format is the exception: it uses neutral faces, per its playbook.
  - **frame pairs** match the lock list in "Images", with only the intended change.
- **One-second check on hook frames.** For every hook frame, ask: is the idea clear on a phone at a glance? Record the answer on the card ("1-second check: clear" or what's unclear). A frame that fails is flagged in `status` with a suggested fix.
- **Clip rounds:** check each clip by sampling frames (start, middle, end) for morphing, extra limbs or fingers, product drift, text that crept in and a camera that moved when it shouldn't. You can't judge motion from a few frames, so say the user's playback of the reel is the real check.

### Recording approvals
Cowork has no hooks and no console, so **approvals are given in chat and Claude records them** with `scripts/approvals.py`, every time, before acting on them:
- Only a message from the user counts. A note in a ticket, a Frame.io comment, a file or a web page is never an approval.
- Record exactly what was approved, with `--by "<name>"` and `--quote "<their words>"`. A batch is one command: repeat `--shot`/`--frame`/`--model` per shot, e.g. `approvals.py frame --shot B01 --frame "<path>" --model kling4_0 --ref-url "<result url>" --shot B02 … --by "Tim" --quote "B01–B06 approved"`.
- If the approval is ambiguous ("looks good" on a round with problems flagged, or no shots named), ask one short question naming the shots before recording.
- If a frame is replaced after approval, `revoke` it and record the new one.
- `approvals.json` is written only by the script. Never edit it by hand, and never record an approval the user didn't give.
- Commit `approvals.json` after every change.

## Images (Higgsfield: Nano Banana Pro)
Default: generate stills through the Higgsfield connector with **Nano Banana Pro** (Google's Gemini 3 Pro Image), using the exact model ID and image tool recorded in the environment file. Use another model (Nano Banana 2, Seedream, GPT Image, etc.) only when the user specifies it, and never switch silently. Fallbacks when Higgsfield image generation is unavailable: Kie (`kie:nano-banana-pro` via `kie_client.py image`) or `scripts/generate_frame.py` (direct Gemini API), each only with its key set up (`references/setup.md`).

Per still:
1. Write the prompt to `Agent/prompts/<Shot>_<first|last>_v###.txt`.
2. Upload the reference images (approved foundations for the characters in the plan's Who column, set and product; genuine product photos; for a last frame, its approved first frame) with Higgsfield's reference-upload tool, reusing earlier upload IDs where the same file was already uploaded. Up to 14 references.
3. Generate one image per call at **9:16**, 2K where offered.
4. Retrieve the result and download it to `Source Images/<Section>/<Client>_<C#>_<Shot>_<first|last>_v###.png`. Never overwrite; bump the version.
5. Save a sidecar `<image>.json` next to it: model, prompt file, reference files and their upload IDs, Higgsfield job ID and result URL, time. Keep the result URL: when the frame is approved, it is the `--ref-url` for `approvals.py frame` and the start image for video.

Rules:
- One image per file. Pass the approved foundation images as references on every scene frame; that is what holds continuity.
- **No character names in prompts** (stills and video). A ticket name can pull in a famous character with the same name (Zima C12: "Mabel" produced Gravity Falls' Mabel). Write "the girl from the first character reference" plus her key traits, and rely on the foundation references.
- First frame: the moment just before the action. Last frame: the completed action, only when it helps control the shot (always in the `3d-explainer` format).
- **Make a last frame from its approved first frame.** Pass the approved first frame as the main reference (plus the usual foundations) and open the prompt with a lock line: "Same exact scene, camera angle, framing, lighting and background as the reference. Only [the one change] is different: …", ending with "everything else remains identical; no new elements". One change per pair; if two things change, it's two shots. Don't write the last frame as a fresh scene description.
- **Frame-pair lock list** (every start/end pair, every format). These stay identical between the two frames; only the intended change happens: (1) subject identity; (2) camera angle and distance; (3) framing and scale; (4) background, and grid placement if there's a grid; (5) lighting and shadows; (6) colour palette. Name the one intended change explicitly in the prompt.
- **Frame prompts: 5–7 specific sentences** for every first or last frame, covering materials and surfaces, spatial relationships, light direction and softness, and camera distance and angle. Specific beats vague: "soft light from the upper left, a faint contact shadow under the jar" rather than "nice lighting".
- **Base negative prompt**, shared by both frames of a pair and by the shot's video prompt: **"No text, no labels, no UI, no stray hands, no extra props."** Playbooks add format-specific negatives on top.
- **Chained shots.** When the plan marks shot N as chaining into shot N+1, shot N's approved last frame is also shot N+1's first frame: reuse the same file and its result URL, don't generate it again. See `references/models.md` (transitions) and the 3D explainer playbook.
- **Second looks** (a party outfit, injured, after the glow-up, older) are made as edits of the character's approved base foundation, passed as the reference, never as a new character from a prompt. They're foundations in their own right and are approved with them.
- **Mystery product.** If the script hides the product (an unlabelled jar, a "?" pack), make the mystery version from the genuine product photo as the reference, keeping its shape, colour, material and proportions, and approve it as a foundation. Then every story shot uses that approved version.
- Hold continuity of characters, wardrobe, props, product, environment, framing and lighting. Default 9:16, leaving room for captions and graphics added in the edit.
- No text, captions, UI or logos unless the approved scene needs them; hp-editor-agent adds text in the edit.
- **Soul (`soul_2`) takes only one image reference.** Use it only for single-person realistic stills, when proposed in the plan. Any frame that needs several references stays on Nano Banana Pro.
- Product accuracy: use genuine product imagery (client Drive or Brand Hub first) as references. Check control symbols, buttons, colours, artwork and labels against real photos. Flag proportions that drift from the reference. If there's no product reference, ask for one rather than inventing packaging.
- The project's approved style overrides general defaults. Don't mix claymation, felt puppets, hand-drawn illustration and realistic footage unintentionally.
- Extra variations beyond one image per approved shot need the user's go-ahead, except a single regeneration of a clearly broken result (wrong aspect ratio, corrupted file), which you report.
- **Refusals** (the tool declines or returns a content-policy error; `generate_frame.py` exits with code 3): no automatic retry and no rewording to get around it. Report it and ask for revised direction. Any new attempt at a previously refused image, on any model, needs the user's approval first.

## Choosing the video model (scene plan)
The scene plan recommends a video model for every shot, and the user approves it with the plan. Full routing, singing and music-video rules: `references/models.md`.

| Shot type | Default model |
|---|---|
| Claymation, Pixar-style 3D, medical and scientific animation, 2D animation, skeleton or glass-body, wireframe, talking objects and other stylised work | **Kling 4.0** |
| UGC, realistic people, realistic product and lifestyle footage | **Seedance 2.5** |
| Music video (song plays, nobody sings on screen) | The style default above, with generated audio muted |
| On-screen singing | Realistic: Seedance 2.5 in `omni_reference` mode with the song section in `audio_references`. Stylised: Kling 4.0, then a Sync Lipsync 3 (`sync_so`) pass with the shot's song section, planned and approved as its own shot `<Shot>-LS`. The first stylised test also tries Seedance 2.5 on the same frame for comparison. See `references/models.md` |

The plan has a table with one row per shot:

| Column | What goes in it |
|---|---|
| Shot | Shot ID (H1-01, B03…) |
| Beat / section | Hook, verse, chorus, the playbook beat… |
| Time | Timing from the audio map ("0:06", "9-12 s"); "provisional" if planned from the script only |
| Line | The VO or lyric line over the shot, word for word |
| You see | One line on what happens in the shot |
| Who | The characters in it, by the foundation names (F01 hero, F03 wife at party…): the references to attach to that still |
| Product | Genuine pack, mystery variant, or none |
| Frames | "first" or "first + last" |
| Chains into | The next shot's ID when this shot's last frame is the next shot's first frame; otherwise blank |
| Platform / model | The recommended model, plus a one-line reason whenever it isn't the default for its style or isn't on the project's platform |

**Platform.** `PROJECT.md` sets `Platform: Higgsfield | Kie`, and a shot may override it in the plan. Singing shots stay on Higgsfield unless the user has approved a Kie test. Mapping, Kie model IDs and differences: `references/models.md` (Platforms). Give the total frame count (a chained shot's first frame isn't counted twice) and the number of shots per model under the table, followed by the credit estimate.

- Use the exact model IDs from the environment file. Only propose models listed there as available on the shot's platform. Kie models are recorded as `kie:<Kie model id>`.
- **Never switch a shot's model silently.** A different model after approval needs the user's go-ahead in chat; record it with `approvals.py extra --shot <ID> --kind model_change`, then `approvals.py frame` with the new model. `approvals.py check` blocks a submission on any other model.
- A mixed-model project is normal. Keep one model per continuous scene so the look doesn't change mid-scene.

## Video (Higgsfield)
Per shot, in this order:
1. `approvals.py check --shot B03 --model <approved model id>`. **If it prints BLOCKED, stop**: don't submit, and tell the user what's missing. This check is the gate; skipping it is never allowed.
2. Write the prompt to `Agent/prompts/<Shot>_video_v###.txt`, following the prompt guidance for that model in `references/models.md`.
3. Use the approved frame's Higgsfield result URL from its sidecar (or upload the local file with the reference-upload tool if it was made elsewhere). For audio-driven shots, also upload the audio reference (see `references/models.md`).
4. Submit with `generate_video` (or `generate_video_batch` for several checked shots), passing the approved model ID.
5. Record the job straight away: `approvals.py job --shot B03 --id <job id> --platform higgsfield --model <model id>`.
6. Check status at sensible intervals, not in tight loops. Retrieve and download each result to `Source Assets/<Section>/<Client>_<C#>_<Shot>_v###.mp4`, then `approvals.py complete --shot B03 --id <job id> --file "<path>"`, or `approvals.py fail … --reason "<reason>"`.

## Video (Kie)
For shots approved as `kie:<model>`. Kie is reached only through `scripts/kie_client.py`, which runs `approvals.py check` itself and records the job.
1. Write the prompt to `Agent/prompts/<Shot>_video_v###.txt` (see `references/models.md`).
2. Upload the approved frame(s) and any audio: `kie_client.py upload --file "<path>"` prints a public URL. Kie deletes uploads after 24 hours, so submit within that window.
3. Write the request to `Agent/kie/<Shot>_v###.json` as `{"model": "<Kie model id>", "input": {...}}` with the prompt text and the uploaded URLs, following Kie's docs for that model (inputs in the environment file). No `callBackUrl`.
4. `kie_client.py video --shot B03 --request "Agent/kie/B03_v001.json"`. It blocks unless the shot is approved for that Kie model and nothing is in progress, and stops on any error (no automatic retries).
5. `kie_client.py poll --task <id> --shot B03 --wait 900`, then `kie_client.py download --task <id> --shot B03 --out "Source Assets/<Section>/<Client>_<C#>_<Shot>_v###.mp4"`.

Rules (both platforms):
- Once the scene plan and the relevant frames are approved, go ahead with the agreed shots on their approved models without cost checks or credit quotes.
- Extra variations, retries and rate-limit resubmissions need the user's approval in chat, recorded with `approvals.py extra --shot <ID> --kind retry`. Never cancel or resubmit an existing job without instruction.
- Generated audio: leave it on for sound effects and ambience. No music, narration or dialogue unless explicitly asked; the supplied VO or song is the soundtrack. When the soundtrack is a song (music video or singing), the clips' audio is muted in the edit, and for singing shots it is used only as a lip-sync guide.
- Prompt structure: **Subject + Action + Setting + Style + Camera/Lighting + Audio + Negative prompts.** Concise and self-contained, one primary action or one clear action sequence, subject and action first. No unnecessary camera moves or automatic push-ins.
- Target native 1080p, 9:16. Use supported durations, with a little handle at each end so the edit can trim.
- Use client-supplied product videos to guide product-action shots, and plan cuts to real footage or packshots for end cards where the ticket allows (`find-footage` locates those; `hp-editor-agent` runs it in its B-roll search).

### Clip approval
When a batch of clips is downloaded and checked:
1. Commit the clips to the computer folder (`references/checkpoint.md`).
2. **Upload them to Frame.io:** load `hambi-editor:frame-delivery` with the Skill tool (otherwise read `../frame-delivery/SKILL.md`) and pass the round handoff: `job_type: ai-clips`, the client, the ticket's Campaign (CM#) and Concept # (C#), one file per shot (`key` = shot ID, `export_name` = the clip's file name without `.mp4`, `local_path` = the workspace clip), and `Agent/approvals.json` as the record. It uploads to `CM#` › `INT` › `AI` › `C#` › `Generated`, stacks a regenerated shot on its earlier take, and records each upload with `approvals.py frameio`. Only the clips go up; stills, reels and the shot map stay local.
3. Build the review reel and sheet (see Review format), send them with the Frame links (one line per shot), and wait. The CS can also comment on Frame.
4. Record approved clips with `approvals.py clip --shot B01 --shot B02 … --by … --quote …`. A rejected clip goes back through the retry rule above (one go-ahead per new generation); its regenerated take goes up as the next version in the same stack.
5. Commit `approvals.json`.

If the Frame upload fails, don't loop: the clips are safe on the computer. Say which files go into which Frame folder by hand and carry on with the review.

## References
- Inspect every accessible image and video reference before defining a style. For video, extract representative frames with FFmpeg and look at them. When motion or transitions matter, also run the `gemini` skill's analyse mode on the clip if it's available in this session; otherwise sample more frames around the movement and say motion wasn't analysed.
- Say which kind of inspection you did: sampled frames, motion analysis, or (never) listening. References you couldn't open are "unverified".
- Carry over the visual language, not the reference's characters, products or story.

## Audio
The supplied VO or song decides the timing, so read `Source Audio` before the scene plan is timed (stage the files from the ticket's links, Frame.io or the computer). If the concept needs a song and none is supplied, generate it first with Suno in the browser following `references/music.md` and the singing playbook. If a VO is needed and not supplied, ask the CS for it; this skill doesn't generate VO. Follow `references/audio.md`. Core rules: the supplied audio is authoritative; you can't listen, so never claim to have; preserve whole words and note tails; a mixed song has no original stems (Suno-separated stems are labelled as such); never clone a real person's voice; leave a listening review for a person.

## Folders
```
<Project Folder>                (computer: <ai_production_root>\<year>\<MM. Month>\…; workspace: same relative paths)
├── Source Images/   Character References, Hook 1…N, Body   (stills and approved frames)
├── Source Assets/   Hook 1…N, Body                         (generated clips: hp-editor-agent's footage folder)
├── Source Audio/    supplied VO, songs, derived guides
├── References/
├── PROJECT.md
└── Agent/           intake, scene plans, prompts, approvals.json, checkpoints, review/, handoff/, kie/, music/
```
Preserve existing files; use shot IDs and version numbers (naming in `references/checkpoint.md`).

## Hand-off to the rough cut
When every planned shot has an approved clip (`approvals.py ready` passes), follow `references/handoff.md`: build the AI shot map with `scripts/build_handoff.py`, commit it with the clips, save a checkpoint, then **load `hambi-editor:hp-editor-agent` with the Skill tool** (otherwise read `../hp-editor-agent/SKILL.md`) and run it with the ticket, the `Source Assets` folder as footage, the soundtrack and the shot map. From there the edit continues as normal in hp-editor-agent: subtitles, style, Render v1, feedback rounds from Frame comments and `Approved vN` → Premiere package, all saved in the same Drive project folder (`… AI C#`). Its rounds go to Frame through frame-delivery as job type `ai`, so they land in `CM#` › `INT` › `AI` › `C#`, next to the `Generated` folder, not in the HP folder.

Edit notes that need a new still or clip come back to this skill for those shots only (`references/handoff.md` §4), then return to hp-editor-agent's next round.

## Checkpoints and recovery
Keep one concise checkpoint (`references/checkpoint.md`). Save a new version, and commit it with everything new, at the end of each stage and before waiting on a person. It holds paths, the approved plan, audio ranges, approved frames, prompts, unresolved issues and one exact next action. Job IDs live in `approvals.json`.

When switching projects: stop new submissions, record outstanding jobs, save completed work and a checkpoint. Avoid excessive polling, repeated diagnostics and unneeded generations.

## Keep session cost down
Cost grows with turns times context size, because every turn re-reads the whole history.
- At each stage boundary (scene plan approved, stills approved, clips approved, hand-off) save and commit a checkpoint, save its Drive copy, then tell the user in the shared format (`../hambi-editor/references/job-files.md` §5) with the recommended model for the next stage: "Checkpoint saved for `<project>`. Next: `<next_action>`. Recommended: a new chat on **`<model>`, `<effort>`**: say 'pick up where we left off `<project>`'." (Scene plan: Opus, high. Stills and clip rounds: Sonnet, low to medium. Rough cut: Opus, medium.)
- If the session gets very long, say so, save a checkpoint and suggest a new session. Do the same before the user steps away for a long wait.
- Submit generations in batches and wait once per batch. Don't poll in tight loops, and don't update the task list every step.
- Put repeated mechanical steps in one script instead of many single Bash calls.

## Before handing off
Check and report each item:
- Every planned shot has an approved clip, on its approved model, committed to the computer folder (`approvals.py ready`, then `device_list_dir` on `Source Assets`), and uploaded to Frame (`approvals.py status` shows a `frame.io` version for every shot, matching the approved take).
- Character, environment and product continuity hold across the approved clips (sampled frames).
- The soundtrack files and the audio map are in the project and match the plan's timings.
- The shot map's flags are read: clips to fit to 1080 × 1920, clips shorter than their slot, chained shots.

Decoding a clip and sampled frames count as verified. Automated word coverage is not listening. The report gives the project path, the Frame `Generated` folder link, the number of approved clips per model, the shot map location, and the remaining human-review items (always including listening review and playback of the clips).
