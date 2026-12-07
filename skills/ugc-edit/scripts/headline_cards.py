#!/usr/bin/env python3
"""Render TikTok-native headline / hook-text / title cards (ugc-standards UO1-UO4).

Usage:
  python3 headline_cards.py cards.json out_dir --font /path/TikTokSans-600.ttf

cards.json:
{
  "style": {"size": 54, "y_top": 300, "max_w": 900, "pad_x": 28, "pad_y": 16,
            "radius": 22, "box": [255,255,255], "text": [0,0,0], "line_gap": 0,
            "mode": "lines"},
  "cards": {
    "h1_title": {"lines": ["POV: you finally found a whisk", "that doesn't need batteries"]},
    "list":     {"lines": ["1 ingredient", "13g grass-fed collagen a scoop"], "build": true}
  }
}

mode "lines" (default): one rounded white box per line, joined into one shape, the way
TikTok's own text background looks. mode "block": a single rounded box around all lines.
"build": true (UO3) also writes <name>_step1.png, <name>_step2.png ... with lines added
one at a time, so each line can appear on the word it matches in the VO (UO2).
Lines are never re-wrapped: break long copy into short lines in cards.json (UO4).
A line wider than max_w is shrunk to fit and reported.
Every PNG is a transparent 1080x1920 frame, centred horizontally, top edge at y_top
(keep y_top >= 270 to stay clear of the TikTok/Reels top UI).
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920


def render(lines, st, font_path, out):
    size = st["size"]
    font = ImageFont.truetype(font_path, size)
    sized = []
    for ln in lines:
        f, s = font, size
        while f.getlength(ln) + 2 * st["pad_x"] > st["max_w"] and s > 24:
            s -= 2
            f = ImageFont.truetype(font_path, s)
        if s != size:
            print(f"WARN: '{ln}' shrunk to {s}px to fit {st['max_w']}px; consider a shorter line", file=sys.stderr)
        sized.append((ln, f))

    asc, desc = font.getmetrics()
    line_h = asc + desc + 2 * st["pad_y"]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = st["y_top"]
    box = tuple(st["box"]) + (255,)
    rects = []
    for ln, f in sized:
        tw = f.getlength(ln)
        bw = tw + 2 * st["pad_x"]
        rects.append(((W - bw) / 2, y, (W + bw) / 2, y + line_h, ln, f))
        y += line_h + st["line_gap"]

    if st.get("mode", "lines") == "block":
        x0 = min(r[0] for r in rects)
        x1 = max(r[2] for r in rects)
        d.rounded_rectangle([x0, rects[0][1], x1, rects[-1][3]], st["radius"], fill=box)
    else:
        for x0, y0, x1, y1, _, _ in rects:
            d.rounded_rectangle([x0, y0, x1, y1], st["radius"], fill=box)
        # Join neighbouring line boxes so the stack reads as one TikTok-style shape.
        for a, b in zip(rects, rects[1:]):
            jx0, jx1 = max(a[0], b[0]) + st["radius"], min(a[2], b[2]) - st["radius"]
            if jx1 > jx0:
                d.rectangle([jx0, a[3] - st["radius"], jx1, b[1] + st["radius"]], fill=box)

    for x0, y0, x1, y1, ln, f in rects:
        d.text((W / 2, (y0 + y1) / 2), ln, font=f, fill=tuple(st["text"]) + (255,), anchor="mm")
    img.save(out)
    bottom = rects[-1][3]
    if bottom > H * 0.65:
        print(f"WARN: {os.path.basename(out)} reaches y={int(bottom)}, inside the bottom UI zone", file=sys.stderr)
    return int(bottom)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("out_dir")
    ap.add_argument("--font", required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    st = {"size": 54, "y_top": 300, "max_w": 900, "pad_x": 28, "pad_y": 16, "radius": 22,
          "box": [255, 255, 255], "text": [0, 0, 0], "line_gap": 0, "mode": "lines"}
    st.update(spec.get("style", {}))
    if st["y_top"] < 270:
        print("WARN: y_top < 270 sits under the top platform UI", file=sys.stderr)
    os.makedirs(a.out_dir, exist_ok=True)
    for name, card in spec["cards"].items():
        cst = dict(st, **card.get("style", {}))
        lines = card["lines"]
        b = render(lines, cst, a.font, os.path.join(a.out_dir, f"{name}.png"))
        print(f"{name}.png  lines={len(lines)}  bottom={b}px")
        if card.get("build"):
            for k in range(1, len(lines) + 1):
                render(lines[:k], cst, a.font, os.path.join(a.out_dir, f"{name}_step{k}.png"))
            print(f"  + {len(lines)} build steps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
