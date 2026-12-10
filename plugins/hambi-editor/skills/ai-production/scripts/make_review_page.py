#!/usr/bin/env python3
"""Build review pages in the Hambi storyboard format: a titled contact sheet of 9:16 frames,
each with a label (and timing), a one-line description, the VO line, and post-production notes.

Outputs from one spec:
  --output page.html   HTML page to open locally (videos play inline)
  --sheet  sheet.jpg   one JPG contact sheet to share with the CS (needs Pillow; stills only)

Spec (JSON). Media paths are relative to the spec file's folder:
{
  "title": "AI HP C30 Creaglow Claymation (Free Soul) - first frames / storyboard for approval (no videos yet)",
  "columns": 6,
  "items": [
    {"id": "H1-01", "label": "Hook A", "timing": "~5 s", "image": "../Source Images/Hook 1/HP_C30_H1-01_first_v001.png",
     "description": "Low angle: she pinches the loose skin on the back of her hand and pulls it up.",
     "vo": "What happens when...", "post": "headline WHAT HAPPENS AFTER 8 WEEKS?"},
    {"id": "B06", "label": "Scene 6 (last)", "image": "...", "description": "Fully dim gut."}
  ]
}
"image" may also be a video (.mp4/.mov/.webm): it plays in the HTML; the sheet shows its first
frame if FFmpeg is available, otherwise a placeholder.

Revision pages use the same spec with "comment", "action", "status", and "before"/"after" media per item.

  python make_review_page.py spec.json --output "Agent/Biomel_C7_Frame_Review_v001.html" --sheet "Agent/Biomel_C7_Frame_Review_v001.jpg"
"""
import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

VIDEO = {".mp4", ".mov", ".webm", ".m4v"}


def heading(it):
    label = it.get("label") or it.get("id", "")
    return f"{label} ({it['timing']})" if it.get("timing") else label


# ---------------------------------------------------------------- HTML

def media_html(path, alt):
    if not path:
        return '<div class="ph"></div>'
    src = html.escape(path.replace("\\", "/"), quote=True)
    if Path(path).suffix.lower() in VIDEO:
        return f'<video src="{src}" controls preload="metadata" playsinline></video>'
    return f'<a href="{src}" target="_blank"><img src="{src}" alt="{html.escape(alt)}" loading="lazy"></a>'


def build_html(spec, items, out):
    cols = int(spec.get("columns", 6))
    cards = []
    for it in items:
        if it.get("before") or it.get("after"):
            visual = (f'<div class="pair"><figure>{media_html(it.get("_before"), "before")}<figcaption>Before</figcaption></figure>'
                      f'<figure>{media_html(it.get("_after"), "after")}<figcaption>After</figcaption></figure></div>')
        else:
            visual = media_html(it.get("_image"), heading(it))
        lines = []
        if it.get("description"):
            lines.append(f'<p class="d">{html.escape(it["description"])}</p>')
        if it.get("vo"):
            lines.append(f'<p class="vo">VO: “{html.escape(it["vo"])}”</p>')
        if it.get("comment"):
            lines.append(f'<p class="vo">Comment: {html.escape(it["comment"])}</p>')
        if it.get("action"):
            lines.append(f'<p class="d">Done: {html.escape(it["action"])}</p>')
        if it.get("post"):
            lines.append(f'<p class="post">Post: {html.escape(it["post"])}</p>')
        if it.get("status"):
            lines.append(f'<p class="post">{html.escape(it["status"])}</p>')
        cards.append(f'<article>{visual}<h2>{html.escape(heading(it))}</h2>{"".join(lines)}</article>')

    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(spec["title"])}</title>
<style>
:root{{--bg:#f1f1f1;--text:#111;--muted:#555;--post:#a8322d;--line:#cfcfcf}}
@media (prefers-color-scheme:dark){{:root{{--bg:#161616;--text:#eee;--muted:#aaa;--post:#ef7d76;--line:#3a3a3a}}}}
body{{margin:0;padding:20px 24px 40px;background:var(--bg);color:var(--text);font:14px/1.35 Arial,Helvetica,sans-serif}}
h1{{font-size:18px;margin:0 0 20px}}
main{{display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:22px 18px}}
@media (max-width:1100px){{main{{grid-template-columns:repeat(4,minmax(0,1fr))}}}}
@media (max-width:700px){{main{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
img,video,.ph{{width:100%;aspect-ratio:9/16;object-fit:cover;display:block;border:1px solid var(--line);background:#000}}
.ph{{background:var(--line)}}
h2{{font-size:16px;margin:8px 0 2px}}
p{{margin:0 0 2px;font-size:12.5px}} .d{{color:var(--text)}} .vo{{color:var(--muted)}} .post{{color:var(--post)}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:4px}} figure{{margin:0}}
figcaption{{font-size:11px;color:var(--muted);text-align:center}}
</style></head><body>
<h1>{html.escape(spec["title"])}</h1>
<main>{''.join(cards)}</main></body></html>"""
    out.write_text(page, encoding="utf-8")


# ---------------------------------------------------------------- JPG sheet

def load_font(bold, size):
    from PIL import ImageFont
    names = (["arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"] if bold
             else ["arial.ttf", "Arial.ttf", "DejaVuSans.ttf"])
    dirs = ["C:/Windows/Fonts", "/usr/share/fonts/truetype/dejavu", "/Library/Fonts", ""]
    for d in dirs:
        for n in names:
            try:
                return ImageFont.truetype(os.path.join(d, n) if d else n, size)
            except OSError:
                continue
    return ImageFont.load_default()


def first_frame(video):
    if not shutil.which("ffmpeg"):
        return None
    tmp = Path(tempfile.mkdtemp()) / "f.png"
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-frames:v", "1", str(tmp)],
                       capture_output=True)
    return tmp if r.returncode == 0 and tmp.exists() else None


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build_sheet(spec, items, out):
    try:
        from PIL import Image, ImageDraw, ImageOps
    except ImportError:
        sys.exit("The JPG sheet needs Pillow: run `pip install pillow`, then rerun with --sheet.")
    cols = int(spec.get("columns", 6))
    cw, ch, gap_x, gap_y, margin = 480, 853, 36, 44, 40
    f_title, f_head, f_body = load_font(True, 34), load_font(True, 30), load_font(False, 22)
    colours = {"d": (25, 25, 25), "vo": (95, 95, 95), "post": (168, 50, 45)}
    scratch = ImageDraw.Draw(Image.new("RGB", (10, 10)))

    blocks = []  # per item: list of (text, font, colour) lines
    for it in items:
        lines = [(l, f_head, (10, 10, 10)) for l in wrap(scratch, heading(it), f_head, cw)]
        for key, prefix, col in (("description", "", "d"), ("vo", "VO: ", "vo"), ("comment", "Comment: ", "vo"),
                                 ("action", "Done: ", "d"), ("post", "Post: ", "post"), ("status", "", "post")):
            if it.get(key):
                text = f'{prefix}“{it[key]}”' if key == "vo" else prefix + it[key]
                lines += [(l, f_body, colours[col]) for l in wrap(scratch, text, f_body, cw)]
        blocks.append(lines)

    def text_h(lines):
        return 12 + sum((40 if f is f_head else 29) for _, f, _ in lines)

    rows = [list(range(i, min(i + cols, len(items)))) for i in range(0, len(items), cols)]
    row_h = [ch + max(text_h(blocks[i]) for i in r) for r in rows]
    title_lines = wrap(scratch, spec["title"], f_title, cols * (cw + gap_x) - gap_x)
    top = margin + 48 * len(title_lines) + 24
    W = margin * 2 + cols * cw + (cols - 1) * gap_x
    H = top + sum(row_h) + gap_y * (len(rows) - 1) + margin
    sheet = Image.new("RGB", (W, H), (241, 241, 241))
    d = ImageDraw.Draw(sheet)
    for n, l in enumerate(title_lines):
        d.text((margin, margin + 48 * n), l, font=f_title, fill=(10, 10, 10))

    y = top
    for r, rh in zip(rows, row_h):
        for c, i in enumerate(r):
            it, x = items[i], margin + c * (cw + gap_x)
            src = it.get("_after_abs") or it.get("_image_abs")
            if src and Path(src).suffix.lower() in VIDEO:
                src = first_frame(src)
            if src and Path(src).exists():
                im = ImageOps.fit(Image.open(src).convert("RGB"), (cw, ch))
                sheet.paste(im, (x, y))
            else:
                d.rectangle([x, y, x + cw, y + ch], fill=(205, 205, 205))
                d.text((x + 20, y + 20), "missing", font=f_body, fill=(90, 90, 90))
            d.rectangle([x, y, x + cw - 1, y + ch - 1], outline=(190, 190, 190), width=2)
            ty = y + ch + 12
            for text, font, colour in blocks[i]:
                d.text((x, ty), text, font=font, fill=colour)
                ty += 40 if font is f_head else 29
        y += rh + gap_y
    sheet.save(out, "JPEG", quality=88, optimize=True)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--output", help="HTML page path")
    ap.add_argument("--sheet", help="JPG contact sheet path")
    a = ap.parse_args()
    if not a.output and not a.sheet:
        sys.exit("Give --output, --sheet, or both.")
    for p in (a.output, a.sheet):
        if p and Path(p).exists():
            sys.exit(f"{p} exists; use the next version number.")
    spec_path = Path(a.spec).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    base = spec_path.parent
    items = spec["items"]

    html_dir = Path(a.output).resolve().parent if a.output else base
    missing = []
    for it in items:
        for key in ("image", "before", "after"):
            if it.get(key):
                absolute = (base / it[key]).resolve()
                if not absolute.exists():
                    missing.append(it[key])
                it[f"_{key}_abs"] = str(absolute)
                it[f"_{key}"] = os.path.relpath(absolute, html_dir)

    if a.output:
        out = Path(a.output); out.parent.mkdir(parents=True, exist_ok=True)
        build_html(spec, items, out)
        print(out)
    if a.sheet:
        out = Path(a.sheet); out.parent.mkdir(parents=True, exist_ok=True)
        build_sheet(spec, items, out)
        print(out)
    if missing:
        print("WARNING: missing media: " + "; ".join(missing), file=sys.stderr)


if __name__ == "__main__":
    main()
