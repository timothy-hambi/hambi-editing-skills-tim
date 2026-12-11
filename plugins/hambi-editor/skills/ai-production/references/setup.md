# Setup (once per person, in Cowork)

Run when the user says "run the ai-production setup", or when `<ai_production_root>\_environment.md` is missing. Inspect before changing anything, generate nothing, and spend no credits.

## 1. Cowork and the computer
- The skill needs Cowork with the linked computer: `device_list_dir`, `device_stage_files`, `device_commit_files` and `SendUserFile` must all be in the tool list (the same check hp-editor-agent makes). Without them, stop and ask the user to open a Cowork session in the Claude desktop app with access to `D:\Hambi`.
- Find `ai_production_root` in the editor's setup file (`../../hambi-editor/references/job-files.md` §8; Tim's is `D:\Hambi\03. Claude\AI Production\`) and check it exists (`device_list_dir`). If there's no setup value or the folder doesn't exist, ask the user to create it or name another folder, and save the choice to their setup file.

## 2. Connectors
| Connector | Needed for | Check |
|---|---|---|
| **Higgsfield** (claude.ai connector) | Stills (Nano Banana Pro, Soul) and video (Kling 4.0, Seedance 2.5, Sync Lipsync 3) | One read-only call (list models or account status) |
| **Notion** | The ticket and the client's Brand Hub | Fetch one ticket page |
| **Frame.io** | References, comments, and uploads through frame-delivery | `mandatory_init` (account `eb4ebb8d-7328-4a67-b3ac-aa654a019fd1`) |

If Higgsfield isn't connected, use SearchMcpRegistry → SuggestConnectors so the user can connect it, and stop the setup there; nothing else in the pipeline works without a generation route.

## 3. Optional keys (only if the user wants these routes)
Keys never go in chat. Each one sits in a one-line text file on the computer, in a folder that isn't synced or shared, e.g. `D:\Hambi\03. Claude\.keys\`:
- `kie.txt`: the Kie route (`scripts/kie_client.py`).
- `gemini.txt`: the fallback still generator (`scripts/generate_frame.py`, when Higgsfield image generation is down).

Each session that needs one stages it with `device_stage_files` and copies it to `/home/claude/.kie_key` (or exports `GEMINI_API_KEY` from `gemini.txt` for that command only). Never print a key, never commit a key file, never name the key in a command line. Check Kie once with `python scripts/kie_client.py balance` (read-only).

## 4. Tools in the workspace
`ffmpeg -version`, `python3 -c "import PIL"`, and `pip install faster-whisper librosa --break-system-packages` (word timings for VO and songs, beat maps for songs). The workspace can reach Higgsfield's API through the connector, and `api.kie.ai` and `generativelanguage.googleapis.com` directly.

## 5. Record the environment
From the Higgsfield read-only call, write `<ai_production_root>\_environment.md` (create it in the workspace, then commit it):
- the exact model IDs for Kling 4.0, Seedance 2.5, Nano Banana Pro, Soul and Sync Lipsync 3, and every video and image model offered (the skill only proposes models on this list);
- whether Nano Banana Pro takes reference images and 9:16; how many references;
- whether Seedance 2.5 takes a last frame and audio references on Higgsfield;
- the tool names (generate image, generate video, batch, reference upload, job status, result retrieval) and what the upload and image tools return (IDs or URLs);
- cost per still and per clip for each model where Higgsfield shows it ("not recorded" otherwise);
- Kie: whether a key is set up, and the model IDs from `references/models.md` you could confirm in Kie's docs (`https://docs.kie.ai/llms.txt`);
- the project root folder, if not the default.

Every session reads this file first. If a tool name or model in it stops working, re-run step 5 and update the file.

## 6. Report
For each connector: connected · tools available · responding. List only the manual steps still needed.
