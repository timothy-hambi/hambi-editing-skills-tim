# {client} {cm} {concept}: {product} / {title}

Use the ai-production skill for all work on this project. Pre-production and generation happen here; the rough cut is made by hambi-editor's hp-editor-agent from the approved clips.

## Project
- Client / product: {client} / {product}
- Notion ticket: {ticket} (due {due})
- Hooks: {hooks}
- Computer folder: `{device}`
- Checkpoint: `Agent/{client}_{concept}_Checkpoint_v###.json` (latest version wins)
- Approvals: `Agent/approvals.json` (written only by `scripts/approvals.py`)
- Drive job folder: CLAUDE EDIT/<CLIENT>/<CLIENT> CM<n>/<CLIENT> CM<n> AI C<n> (edit job code from hp-editor-agent once handed off)

## Format and pace
- Format: <singing | 3d-explainer | general> (playbook in the skill's `references/playbooks/`; mixed formats: say which sections)
- Pace: <Standard ~2.8 s/shot | Fast ~1.7 s/shot>
- Render style (3d-explainer only): <photoreal clinical 3D | soft semi-3D>
- Background (3d-explainer only): <blue technical grid overlay | studio gradient>
- Hook concepts picked: <hook: concept name>

## Video models
- Platform: {platform} (shots may override in the scene plan; singing stays on Higgsfield unless a Kie test is approved)
- Style family: <stylised (Kling 4.0) | realistic/UGC (Seedance 2.5) | mixed: say which sections>
- Singing: <none | music video | on-screen singing: realistic / stylised>

## Approved style
<One paragraph. Note anything that must never be mixed in.>

## Continuity sheet
- <Character>: <hair, wardrobe, props, colours>
- <Product>: <genuine reference files in References/Product/; known drift to watch>
- Sets: <list>

## Audio
- Source: `Source Audio/<file>` (<VO | mixed song, no original stems>), <duration> s
- Generated clip sound: <keep as SFX bed at about -26 dB | mute (song is the soundtrack)>

## Project-specific notes
- <Refusals, product proportion warnings, client footage to cut to, anything the CS asked for repeatedly>
