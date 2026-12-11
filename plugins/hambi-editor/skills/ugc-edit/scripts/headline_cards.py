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
Emoji (e.g. 👇 ✅ ❌ ⭐) are always Apple's (S7, UO7): PNGs from the emoji-datasource-apple
image set, matched as whole emoji sequences (skin tones, ZWJ, FE0F), fetched from jsDelivr
and cached in ~/.cache/hambi-emoji. Text symbols (© ® ™ → and other characters below U+2300)
stay text unless followed by FE0F. If an emoji can't be fetched the script stops with an
error rather than render a non-Apple emoji; --emoji-dir points at a folder of PNGs named as
in emoji-datasource (e.g. 1f447.png) for offline use.
Every PNG is a transparent 1080x1920 frame, centred horizontally, top edge at y_top
(keep y_top >= 270 to stay clear of the TikTok/Reels top UI).

Sizes: a 49 px card matches the 65 px burned-in captions (the ASS size counts ascender +
descender; TikTok Sans 600 is 76 units tall per 58 em). Use 49 for anything that should
read "same size as the subtitles", e.g. a disclaimer.
Rendered at 4x and downsampled, so the curves are smooth.
"""
import argparse
import json
import os
import re
import sys
import urllib.request

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
EMOJI_VER = "16.0.0"
EMOJI_JSON = f"https://cdn.jsdelivr.net/npm/emoji-datasource@{EMOJI_VER}/emoji.json"
EMOJI_PNG = f"https://cdn.jsdelivr.net/npm/emoji-datasource-apple@{EMOJI_VER}/img/apple/64/{{}}"
CACHE = os.path.expanduser("~/.cache/hambi-emoji")
EMOJI_DIR = None   # set by --emoji-dir
_MAP, _MAXLEN, _IMGS = None, 1, {}


def _fetch(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        try:
            with urllib.request.urlopen(url, timeout=30) as r, open(path + ".tmp", "wb") as f:
                f.write(r.read())
        except Exception as e:
            sys.exit(f"ERROR: couldn't fetch {url} ({e}). Apple emojis only: supply them with --emoji-dir, "
                     "or remove the emoji from the card.")
        os.replace(path + ".tmp", path)
    return path


def _emoji_map():
    """Emoji sequence -> Apple image file name, from emoji-datasource."""
    global _MAP, _MAXLEN
    if _MAP is None:
        data = json.load(open(_fetch(EMOJI_JSON, os.path.join(CACHE, f"emoji-{EMOJI_VER}.json")), encoding="utf-8"))
        seq = lambda u: "".join(chr(int(c, 16)) for c in u.split("-"))
        _MAP = {}
        for e in data:
            if not e.get("has_img_apple", True):
                continue
            _MAP[seq(e["unified"])] = e["image"]
            nq = e.get("non_qualified")
            # Text-style symbols (© ® ™ ‼ arrows, keycap bases) only count as emoji with FE0F.
            if nq and (len(nq.split("-")) > 1 or int(nq, 16) >= 0x2300) and not nq.startswith(("0023", "002A", "003")):
                _MAP.setdefault(seq(nq), e["image"])
            for v in (e.get("skin_variations") or {}).values():
                if v.get("has_img_apple", True):
                    _MAP[seq(v["unified"])] = v["image"]
        _MAXLEN = max(len(k) for k in _MAP)
    return _MAP


def _runs(s):
    """Split a line into text runs and whole emoji sequences (longest match first)."""
    m = _emoji_map()
    out, buf, i = [], "", 0
    while i < len(s):
        hit = None
        if ord(s[i]) >= 0xA9:
            for n in range(min(_MAXLEN, len(s) - i), 0, -1):
                if s[i:i + n] in m:
                    hit = s[i:i + n]
                    break
        if hit:
            if buf:
                out.append(buf)
                buf = ""
            out.append(hit)
            i += len(hit)
        else:
            buf += s[i]
            i += 1
    if buf:
        out.append(buf)
    return out


def _is_emoji(p):
    return p in _emoji_map()


def _emoji_img(p):
    name = _emoji_map()[p]
    if name not in _IMGS:
        path = os.path.join(EMOJI_DIR, name) if EMOJI_DIR else None
        if not (path and os.path.exists(path)):
            path = _fetch(EMOJI_PNG.format(name), os.path.join(CACHE, "apple64", name))
        _IMGS[name] = Image.open(path).convert("RGBA")
    return _IMGS[name]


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


_CMAPS = {}


def _missing_glyphs(font_path, text):
    """Characters the font has no glyph for (they'd render as empty boxes)."""
    if font_path not in _CMAPS:
        try:
            from fontTools.ttLib import TTFont
            _CMAPS[font_path] = set(TTFont(font_path, lazy=True).getBestCmap())
        except Exception:
            _CMAPS[font_path] = None
    cmap = _CMAPS[font_path]
    if cmap is None:
        return []
    return sorted({c for c in text if not c.isspace() and ord(c) not in cmap})


def render(lines, st, font_path, out, ss=4):
    S = ss
    size = st["size"]
    def width(f, sz, s):
        return sum(sz * S * 1.1 if _is_emoji(p) else f.getlength(p) for p in _runs(s))

    sized = []
    for ln in lines:
        s = size
        f = ImageFont.truetype(font_path, s * S)
        while width(f, s, ln) + 2 * st["pad_x"] * S > st["max_w"] * S and s > 24:
            s -= 2
            f = ImageFont.truetype(font_path, s * S)
        if s != size:
            print(f"WARN: '{ln}' shrunk to {s}px to fit {st['max_w']}px; consider a shorter line", file=sys.stderr)
        miss = _missing_glyphs(font_path, "".join(p for p in _runs(ln) if not _is_emoji(p)))
        if miss:
            print(f"WARN: font has no glyph for {' '.join(miss)} in '{ln}' (renders as a box): "
                  "change the copy or use a font that has it", file=sys.stderr)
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
            if _is_emoji(p):
                em = _emoji_img(p).resize((int(s * S), int(s * S)), Image.LANCZOS)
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
    ap.add_argument("--emoji-dir", help="folder of Apple emoji PNGs named as in emoji-datasource (offline use)")
    a = ap.parse_args()
    global EMOJI_DIR
    EMOJI_DIR = a.emoji_dir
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
