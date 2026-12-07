#!/usr/bin/env python3
"""Turn an SRT of one-line cues into a TikTok-native ASS caption track (ugc-standards UC1-UC3).

Usage:
  python3 captions_ass.py cues.srt out.ass --font /path/TikTokSans-600.ttf
         [--size 58] [--stroke 4] [--y 0.62] [--max-w 900] [--hide a-b ...]

Style (UC1): TikTok Sans Semibold, white, 4 px black stroke, no shadow.
Placement (UC3): cue centre at --y of frame height (default 62%), clear of the bottom 35%.
One cue at a time (UC2): each cue is cut to end exactly where the next begins.
--hide a-b: seconds ranges where captions must not show (end card, E4). A cue that
overlaps a hidden range is trimmed; a cue left under 6 frames is dropped and reported.
--headlines h.json: [[start, end, "headline text"], ...] for every headline / hook text /
title on screen. No repeats on screen: a cue whose words all appear (in order) in a headline
that is on screen at the same time is removed for that stretch, so only the headline shows.
Captions that say something different from the headline stay on.

Burn in with:  ffmpeg ... -vf "ass=out.ass:fontsdir=<dir of the ttf>" ...
Prints warnings for cues wider than --max-w px (they are NOT re-broken: the
"/" marks or ticket wording win; flag them in the cut sheet instead).
"""
import argparse
import json
import re
import sys

from fontTools.ttLib import TTFont
from PIL import ImageFont

FPS = 30


def parse_srt(path):
    txt = open(path, encoding="utf-8-sig").read().replace("\r", "")
    cues = []
    for block in re.split(r"\n\s*\n", txt.strip()):
        lines = block.split("\n")
        m = next((re.match(r"(\S+) --> (\S+)", l) for l in lines if "-->" in l), None)
        if not m:
            continue
        i = [k for k, l in enumerate(lines) if "-->" in l][0]
        text = " ".join(l.strip() for l in lines[i + 1:] if l.strip())
        cues.append([ts(m.group(1)), ts(m.group(2)), text])
    return cues


def ts(s):
    h, m, rest = s.replace(".", ",").split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def words(t):
    return re.findall(r"[a-z0-9£$%]+", t.lower().replace("’", "'").replace("'", ""))


def repeats(cue, headline):
    """True if every word of the cue appears, in order, in the headline."""
    cw, hw = words(cue), words(headline)
    if not cw:
        return False
    it = iter(hw)
    return all(w in it for w in cw)


def ass_t(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("srt")
    ap.add_argument("out")
    ap.add_argument("--font", required=True)
    ap.add_argument("--size", type=int, default=58)
    ap.add_argument("--stroke", type=int, default=4)
    ap.add_argument("--y", type=float, default=0.62)
    ap.add_argument("--max-w", type=int, default=900)
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--hide", nargs="*", default=[])
    ap.add_argument("--headlines")
    a = ap.parse_args()

    family = TTFont(a.font)["name"].getDebugName(1)
    pil = ImageFont.truetype(a.font, a.size)
    cues = sorted(parse_srt(a.srt), key=lambda c: c[0])

    # UC2: one cue on screen at a time, no overlaps.
    for k in range(len(cues) - 1):
        if cues[k][1] > cues[k + 1][0]:
            cues[k][1] = cues[k + 1][0]

    hides = [tuple(float(x) for x in h.split("-")) for h in a.hide]
    heads = json.load(open(a.headlines, encoding="utf-8")) if a.headlines else []
    kept, dropped = [], []
    for s, e, t in cues:
        cue_hides = list(hides)
        for hs, he, ht in heads:
            if s < he and e > hs and repeats(t, ht):
                cue_hides.append((hs, he))
                print(f"REPEAT: '{t}' is already on screen in headline '{ht}'; caption removed there", file=sys.stderr)
        for hs, he in cue_hides:
            if s < he and e > hs:
                if s >= hs:
                    s = max(s, he)
                else:
                    e = min(e, hs)
        if e - s < 6 / FPS:
            dropped.append(t)
            continue
        kept.append((s, e, t))

    y = int(a.height * a.y)
    if y > a.height * 0.65:
        print(f"WARN: y={y}px sits inside the bottom 35% UI zone", file=sys.stderr)

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {a.width}
PlayResY: {a.height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: UGC,{family},{a.size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,{a.stroke},0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows = []
    for s, e, t in kept:
        w = pil.getlength(t) + 2 * a.stroke
        if w > a.max_w:
            print(f"WARN: cue wider than {a.max_w}px ({int(w)}px): {t}", file=sys.stderr)
        safe = t.replace("{", "(").replace("}", ")")
        rows.append(f"Dialogue: 0,{ass_t(s)},{ass_t(e)},UGC,,0,0,0,,{{\\an5\\pos({a.width // 2},{y})}}{safe}")
    open(a.out, "w", encoding="utf-8").write(head + "\n".join(rows) + "\n")
    print(f"{a.out}: {len(kept)} cues, family='{family}', y={y}px, stroke={a.stroke}px")
    for t in dropped:
        print(f"DROPPED (hidden range or repeat): {t}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
