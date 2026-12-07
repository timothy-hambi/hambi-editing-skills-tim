#!/usr/bin/env python3
"""Render TikTok-native headline / hook-text / title / disclaimer cards (ugc-standards UO1-UO4).

Usage:
  python3 headline_cards.py cards.json out_dir --font /path/TikTokSans-600.ttf

cards.json:
{
  "style": {"size": 54, "y_top": 290, "max_w": 960, "pad_x": 20, "pad_y": 8,
            "radius": 18, "box": [255,255,255], "text": [0,0,0], "mode": "lines"},
  "cards": {
    "h1_title":   {"lines": ["It changes how you act,", "not just how you look"]},
    "quiz":       {"lines": ["take the 2-minute hair quiz 👇"]},
    "list":       {"lines": ["1 ingredient", "13g grass-fed collagen a scoop"], "build": true},
    "disclaimer": {"text": "Requires a free online consultation ...", "wrap": true,
                   "style": {"size": 44, "y_top": 1340, "pad_x": 16, "pad_y": 6, "radius": 14}}
  }
}

mode "lines" (default): TikTok's own text background. One white box per line, sized to that
line's text, lines touching, outer corners rounded, and the inside corners where a wider line
meets a narrower one joined with a concave curve, so the stack reads as one shape.
mode "block": a single rounded box around all lines (only if the ticket or Brand Guide shows it).
"build": true (UO3) also writes <name>_step1.png ... with lines added one at a time.
Lines are never re-wrapped unless the card sets "wrap": true with "text" (used for long legal
copy such as disclaimers, wrapped to max_w). A line wider than max_w is shrunk and reported.
Colour emoji (e.g. 👇) are drawn from Noto Color Emoji when the system has it.
Every PNG is a transparent 1080x1920 frame, centred horizontally, top edge at y_top
(keep y_top >= 270 to stay clear of the TikTok/Reels top UI).

Sizes: a 44 px card matches the 58 px burned-in captions (the ASS size counts ascender +
descender; TikTok Sans 600 is 76 units tall per 58 em). Use 44 for anything that should
read "same size as the subtitles", e.g. a disclaimer.
Rendered at 4x and downsampled, so the curves are smooth.
"""
import argparse
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
EMOJI_RE = r"[\U0001F300-\U0001FAFF☀-➿]"
EMOJI_FONTS = ["/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
               "/usr/share/fonts/noto/NotoColorEmoji.ttf"]


def _runs(s):
    return re.findall(EMOJI_RE + "|[^\U0001F300-\U0001FAFF☀-➿]+", s)


def _emoji_font():
    for p in EMOJI_FONTS:
        if os.path.exists(p):
            return ImageFont.truetype(p, 109)
    return None


def wrap(text, font_path, size, max_w, pad_x):
    f = ImageFont.truetype(font_path, size)
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and f.getlength(t) + 2 * pad_x > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def render(lines, st, font_path, out, ss=4):
    S = ss
    size = st["size"]
    emo = _emoji_font()

    def width(f, sz, s):
        return sum(sz * S * 1.1 if re.match(EMOJI_RE, p) else f.getlength(p) for p in _runs(s))

    sized = []
    for ln in lines:
        s = size
        f = ImageFont.truetype(font_path, s * S)
        while width(f, s, ln) + 2 * st["pad_x"] * S > st["max_w"] * S and s > 24:
            s -= 2
            f = ImageFont.truetype(font_path, s * S)
        if s != size:
            print(f"WARN: '{ln}' shrunk to {s}px to fit {st['max_w']}px; consider a shorter line", file=sys.stderr)
        if emo is None and re.search(EMOJI_RE, ln):
            print(f"WARN: no colour emoji font; emoji in '{ln}' will not render", file=sys.stderr)
        sized.append((ln, f, s))

    base = ImageFont.truetype(font_path, size * S)
    asc, desc = base.getmetrics()
    lh = asc + desc + 2 * st["pad_y"] * S
    y = st["y_top"] * S
    rects = []
    for ln, f, s in sized:
        bw = width(f, s, ln) + 2 * st["pad_x"] * S
        rects.append([(W * S - bw) / 2, y, (W * S + bw) / 2, y + lh, ln, f, s])
        y += lh

    R = st["radius"] * S
    mask = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(mask)

    if st.get("mode", "lines") == "block":
        x0 = min(r[0] for r in rects)
        x1 = max(r[2] for r in rects)
        d.rounded_rectangle([x0, rects[0][1], x1, rects[-1][3]], R, fill=255)
    else:
        for r in rects:
            d.rectangle(r[:4], fill=255)

        def convex(cx, cy, sx, sy, r):
            if r < 1:
                return
            d.rectangle([min(cx, cx + sx * r), min(cy, cy + sy * r), max(cx, cx + sx * r), max(cy, cy + sy * r)], fill=0)
            ox, oy = cx + sx * r, cy + sy * r
            d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=255)

        def concave(cx, cy, sx, sy, r):
            if r < 1:
                return
            d.rectangle([min(cx, cx + sx * r), min(cy, cy + sy * r), max(cx, cx + sx * r), max(cy, cy + sy * r)], fill=255)
            ox, oy = cx + sx * r, cy + sy * r
            d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=0)

        a, b = rects[0], rects[-1]
        convex(a[0], a[1], 1, 1, R)
        convex(a[2], a[1], -1, 1, R)
        convex(b[0], b[3], 1, -1, R)
        convex(b[2], b[3], -1, -1, R)
        for up, dn in zip(rects, rects[1:]):
            seam = up[3]
            for side in ("L", "R"):
                eu = up[0] if side == "L" else up[2]
                ed = dn[0] if side == "L" else dn[2]
                gap = abs(eu - ed)
                if gap < 1:
                    continue
                r = min(R, gap / 2)
                sx = 1 if side == "L" else -1
                upper_wider = (eu < ed) if side == "L" else (eu > ed)
                if upper_wider:
                    convex(eu, seam, sx, -1, r)
                    concave(ed, seam, -sx, 1, r)
                else:
                    convex(ed, seam, sx, 1, r)
                    concave(eu, seam, -sx, -1, r)

    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    img.paste(Image.new("RGBA", (W * S, H * S), tuple(st["box"]) + (255,)), (0, 0), mask)
    dr = ImageDraw.Draw(img)
    ink = tuple(st["text"]) + (255,)
    for x0, y0, x1, y1, ln, f, s in rects:
        x = x0 + st["pad_x"] * S
        cy = (y0 + y1) / 2
        for p in _runs(ln):
            if re.match(EMOJI_RE, p):
                if emo is not None:
                    em = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
                    ImageDraw.Draw(em).text((0, 0), p, font=emo, embedded_color=True)
                    em = em.crop(em.getbbox()).resize((int(s * S), int(s * S)), Image.LANCZOS)
                    img.alpha_composite(em, (int(x + s * S * 0.05), int(cy - s * S * 0.5)))
                x += s * S * 1.1
            else:
                dr.text((x, cy), p, font=f, fill=ink, anchor="lm")
                x += f.getlength(p)
    img.resize((W, H), Image.LANCZOS).save(out)
    bottom = rects[-1][3] / S
    if bottom > H * 0.95:
        print(f"WARN: {os.path.basename(out)} reaches y={int(bottom)}, off the bottom of the frame", file=sys.stderr)
    return int(bottom)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("out_dir")
    ap.add_argument("--font", required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    st = {"size": 54, "y_top": 290, "max_w": 960, "pad_x": 20, "pad_y": 8, "radius": 18,
          "box": [255, 255, 255], "text": [0, 0, 0], "mode": "lines"}
    st.update(spec.get("style", {}))
    os.makedirs(a.out_dir, exist_ok=True)
    for name, card in spec["cards"].items():
        cst = dict(st, **card.get("style", {}))
        if cst["y_top"] < 270:
            print(f"WARN: {name}: y_top < 270 sits under the top platform UI", file=sys.stderr)
        lines = card.get("lines") or wrap(card["text"], a.font, cst["size"], cst["max_w"], cst["pad_x"])
        b = render(lines, cst, a.font, os.path.join(a.out_dir, f"{name}.png"))
        print(f"{name}.png  lines={len(lines)}  bottom={b}px  {lines if card.get('wrap') else ''}")
        if card.get("build"):
            for k in range(1, len(lines) + 1):
                render(lines[:k], cst, a.font, os.path.join(a.out_dir, f"{name}_step{k}.png"))
            print(f"  + {len(lines)} build steps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
