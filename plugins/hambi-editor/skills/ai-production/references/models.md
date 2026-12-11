# Video models: routing, prompting, singing and music videos

Exact model IDs, and which models and lip-sync tools the Higgsfield connector currently offers, are in `<ai_production_root>\_environment.md` (Tim's: `D:\Hambi\03. Claude\AI Production\_environment.md`). Only propose models listed there. If a model below has been retired, say so in the plan and propose the closest listed alternative for approval.

## Defaults by shot type

| Shot type | Default | Why |
|---|---|---|
| Claymation, Pixar-style 3D, medical and scientific animation, 2D animation, skeleton or glass-body, wireframe, talking objects, other stylised work | **Kling 4.0** | Holds stylised looks and character design well; cheaper per clip |
| UGC, realistic people, realistic product and lifestyle footage | **Seedance 2.5** | Built for realistic human motion and expressions; native audio with lip sync; clips up to 30 s; up to 50 references (images, video, audio) |
| Music video (song plays, nobody sings on screen) | Style default | No lip sync needed |
| On-screen singing, realistic | **Seedance 2.5** (`omni_reference` mode) + song section in `audio_references` | Lip sync driven by the audio in one pass |
| On-screen singing, stylised | **Kling 4.0**, then a **Sync Lipsync 3** (`sync_so`) pass `<Shot>-LS` with the shot's song section | Kling 4.0 takes no audio reference on Higgsfield. Kling holds the stylised look; the lip-sync pass adds the mouth movement without regenerating the shot |

Anything else (for example Veo 3.1 for a premium talking-to-camera hook) is proposed in the plan with a reason, never chosen silently.

## Platforms: Higgsfield and Kie
The project's `PROJECT.md` sets `Platform: Higgsfield | Kie`. A shot can override it in the scene plan. The plan's shot table shows **platform and model** for every shot. A model with no `kie:` prefix means Higgsfield.

- **Higgsfield:** the claude.ai Higgsfield connector (`generate_video`, image tools). Before every submission run `approvals.py check` (SKILL.md, Video). Model IDs as in the environment file (e.g. `kling4_0`).
- **Kie:** only through `scripts/kie_client.py` (official API at api.kie.ai). Record the model as `kie:<Kie model id>` in `approvals.py frame`. Inputs are public URLs: upload frames and audio with `kie_client.py upload` (Kie deletes uploads after 24 hours). Never call Kie any other way, and never use a third-party Kie connector.
- **Recommend by shot type as above, then by platform.** If the default model isn't on the chosen platform, propose the closest one in the plan with a reason.
- **Singing shots default to Higgsfield**, whatever the project platform. The Kie singing alternatives below are used only after a test generation the user has approved.
- **Changing platform after approval** is a model change: the user approves it in chat, then record it with `approvals.py extra --kind model_change` and `approvals.py frame` with the new model.

| Need | Higgsfield | Kie | Notes on Kie |
|---|---|---|---|
| Kling 4.0, first (+ last) frame | `kling4_0` (image-to-video, `start_image`/`end_image`) | `kie:kling-4.0/keyframe-to-video` (`first_frame_url`, `last_frame_url`, `resolution: 1080p`; aspect follows the first frame) | Prompt refers to frames as `@first_frame` / `@last_frame`. Whether it generates sound isn't documented: check the first clip |
| Kling 4.0 with references or voices | – | `kie:kling-4.0/reference-to-video` | No start frame; up to 3 `voices` |
| Kling 3.0 | see environment file | `kie:kling-3.0/video` (`image_urls` [first, last], `mode: pro` for 1080p, `sound` true/false, `duration` "3"–"15") | |
| Seedance 2.5 | `seedance_2_5` | `kie:bytedance/seedance-2-5` (`first_frame_url`, `last_frame_url`, `resolution: 1080p`, `aspect_ratio: 9:16`, `generate_audio`) | `reference_audio_urls` can't be combined with first/last frames |
| Nano Banana Pro (stills) | `nano_banana_pro` | `kie:nano-banana-pro` (`image_input` up to 8, `aspect_ratio: 9:16`, `resolution: 2K`) via `kie_client.py image` | |
| Lip-sync pass `<Shot>-LS` | Sync Lipsync 3 (`sync_so`) | `kie:volcengine/video-to-video-lip-sync` (`video_url`, `audio_url`, `mode`) | Test first; untested on stylised faces. Output 25 fps |
| Realistic singing | Seedance 2.5 `omni_reference` + `audio_references` | Seedance 2.5 with the approved frame as `reference_image_urls` + `reference_audio_urls` (not the exact first frame) | Test first |
| Song (Suno) | – (browser route in `music.md`) | not used by this skill | Suno in the browser only |
| Soul stills | `soul_2` | not on Kie | |

Exact Kie inputs, limits and prices: the environment file (Kie section). Kie reports the credits each job cost (`creditsConsumed`); `kie_client.py poll` prints them.

## Prompting by model

**Kling 4.0 (stylised).** Put the look in the image prompt (characters' eyes, brows, mouth, gesture; scene; key light plus a rim light for separation on a phone screen; depth of field). The video prompt then covers only what moves:
- tie actions to lines or timings ("as the VO says 'burn stored fat', the yellow lumps start melting");
- add a lock line for what must not change ("looks at the camera throughout; the camera stays still; no music");
- camera moves only when planned, with speed and end framing ("slow, steady push-in; by the end, chest-up").

**Seedance 2.5 (realistic and UGC).** Realism comes from what looks unplanned:
- capture language: "handheld iPhone footage, slight natural sway, no colour grading, no added blur or grain, everything in focus";
- light that exists in the room: window light, a lamp at night, screen glow;
- real texture: visible skin texture and pores, natural hair movement, lived-in rooms with everyday objects;
- small human motion: thumbs tapping, posture shifts, breathing, a glance away;
- for the same person across shots, save them as a Higgsfield character Element (or pass the same reference images every time) and reference it in each prompt;
- when audio drives the shot, describe visible behaviour only and let the audio supply the words.

For realistic first frames, propose Higgsfield's Soul image model (`soul_2`) in the plan if Nano Banana Pro stills look too polished. It's the image model built for realistic people. Soul accepts **only one image reference**, so use it only for single-person realistic stills. Any frame that needs several references (character plus product, two characters, character plus set) stays on Nano Banana Pro.

## Start/end frames and chained transitions
Used whenever a shot has "first + last" frames, and throughout the `3d-explainer` format (`references/playbooks/3d-explainer.md`). Both frames come from the approved stills; the last frame is made from the first (`SKILL.md`, Images).

- **Inputs.** Kling 4.0 on Higgsfield: `start_image` + `end_image`. Kling 4.0 on Kie: `kie:kling-4.0/keyframe-to-video` with `first_frame_url` + `last_frame_url` (refer to them as `@first_frame` / `@last_frame` in the prompt). Seedance 2.5 (realistic shots): on Kie, `first_frame_url` + `last_frame_url` (not combinable with `reference_audio_urls`); on Higgsfield, use a last frame only if the environment file records that `seedance_2_5` accepts one, otherwise plan the shot as first frame only.
- **Chained shots** (the plan's "Chains into" column): shot N's last frame is the same file as shot N+1's first frame. Submit each shot as usual with its own pair; shot N+1's start reference is that shared frame's result URL or upload.
- **Prompt for motion only**, one continuous action and one camera move, ending on the last frame's framing:
  > Smooth, seamless continuous transition from the first frame to the last frame: [what physically moves and where it ends up]. One continuous camera move: [move], ending exactly on the last frame's framing. Same lighting and background throughout. No cuts, no new objects, no text, no music.
- Kling and Seedance can morph between frames that differ too much. Keep the pair to one change (the playbook's rule); if a transition morphs or jumps, offer one retry (approved by the user as usual) or a hard cut on that boundary; if the retry also fails, propose the hard cut rather than more retries.
- In the edit, chained clips sit back to back with the join frame kept; trim only the outer handles. The shot map tells hp-editor-agent which shots chain.

## Music videos (song plays over the visuals)
1. Map the song first (`references/audio.md`): phrase boundaries, beats, sections. Shot lengths follow phrases; cuts land on beats.
2. Generate with the style default. Don't request singing or dialogue in prompts.
3. The model's own audio is muted in the edit (`clip_sound: mute` in the scene plan JSON); the supplied song is the soundtrack.
4. Optionally, a Seedance shot can take its song section as an audio reference so motion follows the rhythm. Only do this when the plan says so, and still mute the generated audio.

## On-screen singing
**Test before production.** Before the first singing project goes into full production, generate one sung line of about 10 seconds through the planned route and show it for approval. Lip sync is the most failure-prone part of generation. If a project mixes realistic and stylised singers, test both routes.

For the first stylised singing test, also run a comparison: Seedance 2.5 (`omni_reference`, the same song section in `audio_references`) on the **same approved stylised first frame**. Show both results side by side on one review page, labelled by route: Kling 4.0 + `sync_so` and Seedance 2.5 + audio reference. Say what to compare: the stylised look held, mouth shapes, and timing. The user picks the route for the project. List both test generations in the scene plan, so they're approved with it.

**Per singing shot:**
1. **Cut the audio reference.** From the original song file, extract the exact section for the shot with FFmpeg, plus a few frames of pre-roll and post-roll so the mouth can open and close naturally. Save as `Source Audio/Derived/<Shot>_song_v001.wav`. For Seedance 2.5, keep the section within the clip length. For a `sync_so` pass, match the section to the Kling clip's length, so `sync_mode` doesn't have to bounce, loop or pad.
2. **Vocal guide (optional).** If lip sync follows the music instead of the voice, use the Suno-separated vocal stem for the shot's section (see `references/music.md`), or ask before running a local separation tool such as Demucs on it. Save it as `Source Audio/Derived/<Shot>_vocal-guide_DERIVED_v001.wav`. It's an approximation for lip-sync input only. Never use it in the edit and never describe it as a stem.
3. **Generate.**
   - **Realistic:** Seedance 2.5, `mode: omni_reference`, with the approved first frame (`start_image`) and the song section in `audio_references`.
   - **Stylised:** Kling 4.0 (`image-to-video`) with the approved first frame. There's no audio input, so prompt for a singing performance that can be lip-synced afterwards: mouth visible and unobstructed, face towards camera, little head turn.
   - Prompt for visible performance only: "sings the line, natural breathing between phrases, expressive face and hands, looks at camera".
4. **Lip-sync pass `<Shot>-LS` (every stylised singing shot).**
   - Run Sync Lipsync 3 (`sync_so`, through `generate_video`) on the completed Kling clip, with media roles `input_video` (the Kling job_id) and `input_audio` (the uploaded song section or vocal guide). Use `sync_mode` `cut_off` when the lengths match.
   - It's planned and approved in the scene plan as its own shot `<Shot>-LS`, with model `sync_so`.
   - Once the Kling clip is approved, record the pass: `approvals.py frame --shot <Shot>-LS --frame "<Kling clip path>" --model sync_so --by … --quote …`, then `approvals.py check --shot <Shot>-LS --model sync_so` before the call.
   - The `-LS` clip replaces the Kling clip in the edit. Keep the Kling clip as the original take.
   - A lip-sync pass that wasn't in the approved plan needs the user's go-ahead, like any extra generation.
5. **Measure the offset before hand-off.** Find where the clip's sung section sits against the original song by cross-correlating the clip's own audio with the source section (librosa); don't eyeball it. Record the offset in the scene plan JSON (`song_offset_s`) so hp-editor-agent places the clip on the song and mutes the clip's audio.
6. **Report honestly.** Offset alignment is measured, but whether the lip sync looks right is a visual check and whether it sounds right is a listening check. Both stay on the human-review list.

## Model output differences
Models deliver different frame rates and sizes (Kling sources arrive at 24 fps and often 1080 × 1916). `build_handoff.py` probes every clip and flags the ones hp-editor-agent must fit to 1080 × 1920 without stretching or changing playback speed.
