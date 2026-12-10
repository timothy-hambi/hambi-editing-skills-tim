#!/usr/bin/env python3
"""Generate one production still with Gemini, at 9:16, using reference images for continuity.

Why this exists: the org `gemini` skill's generate mode is text-only at a square size.
Production frames need a vertical aspect ratio and character/product/environment references.

  python generate_frame.py --prompt-file "Agent/prompts/C13_B03_first_v001.txt" \
      --ref "Source Images/Character References/Mabel_v002.png" \
      --ref "References/Product/Pod_front.jpg" \
      --output "Source Images/Body/C13_B03_first_v001.png"

Writes the image plus a sidecar <output>.json (prompt, references, model, time) for the checkpoint.
Never overwrites: bump the version number instead.

Exit codes: 0 saved | 1 error | 3 REFUSED by the model (do not retry; ask for revised direction).
API key: GEMINI_API_KEY environment variable (the same key the gemini skill uses).
"""
import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
DEFAULT_MODEL = "gemini-3-pro-image-preview"
MAX_REFS = 14
REFUSAL_REASONS = {"SAFETY", "PROHIBITED_CONTENT", "IMAGE_SAFETY", "BLOCKLIST", "SPII", "RECITATION", "OTHER"}


def fail(msg, code=1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt")
    g.add_argument("--prompt-file")
    ap.add_argument("--ref", action="append", default=[], help="Reference image (repeatable, max 14)")
    ap.add_argument("--output", required=True)
    ap.add_argument("--aspect", default="9:16")
    ap.add_argument("--size", default="2K", choices=["1K", "2K", "4K"])
    ap.add_argument("--model", default=DEFAULT_MODEL)
    a = ap.parse_args()

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        fail("GEMINI_API_KEY isn't set. Set it as a Windows user environment variable and restart Claude Code.")

    out = Path(a.output)
    if out.exists():
        fail(f"{out} already exists. Use the next version number rather than overwriting.")
    prompt = a.prompt if a.prompt else Path(a.prompt_file).read_text(encoding="utf-8")
    if len(a.ref) > MAX_REFS:
        fail(f"At most {MAX_REFS} reference images.")

    parts = []
    for r in a.ref:
        p = Path(r)
        if not p.exists():
            fail(f"Reference not found: {p}")
        mime = mimetypes.guess_type(p.name)[0] or "image/png"
        parts.append({"inline_data": {"mime_type": mime, "data": base64.b64encode(p.read_bytes()).decode()}})
    parts.append({"text": prompt})

    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"],
                                 "imageConfig": {"aspectRatio": a.aspect, "imageSize": a.size}}}
    req = urllib.request.Request(API.format(model=a.model), data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        fail(f"HTTP {e.code}: {e.read().decode(errors='replace')[:1500]}")
    except urllib.error.URLError as e:
        fail(f"Connection failed: {e.reason}")

    block = (data.get("promptFeedback") or {}).get("blockReason")
    cands = data.get("candidates") or []
    finish = cands[0].get("finishReason") if cands else None
    image, text = None, []
    for part in (cands[0].get("content", {}).get("parts", []) if cands else []):
        inline = part.get("inlineData") or part.get("inline_data")
        if inline and not image:
            image = inline.get("data")
        elif part.get("text"):
            text.append(part["text"])

    if not image:
        reason = block or finish or "no image returned"
        detail = " ".join(text)[:800]
        if block or finish in REFUSAL_REASONS or not cands:
            print(f"REFUSED: {reason}. {detail}".strip(), file=sys.stderr)
            print("Do not retry automatically. Report this and ask for revised direction.", file=sys.stderr)
            sys.exit(3)
        fail(f"No image returned ({reason}). {detail}")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(base64.b64decode(image))
    meta = {"output": str(out), "model": a.model, "aspect": a.aspect, "size": a.size,
            "references": a.ref, "prompt": prompt, "model_text": " ".join(text)[:2000],
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds")}
    Path(str(out) + ".json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(str(out))


if __name__ == "__main__":
    main()
