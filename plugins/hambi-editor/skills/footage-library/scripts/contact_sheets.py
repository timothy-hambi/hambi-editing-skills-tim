#!/usr/bin/env python3
"""Download Frame scrub sheets and build labelled contact-sheet grids to read.

  python3 contact_sheets.py --rows rows.csv --media media.json --section B-roll --out sheets/ \
      [--frames 6] [--per-grid 8] [--ids id1 id2 ...] [--keymap keymap.json]

Each clip gets a key (B001, F001, U001 by section) printed on its strip; keys are saved to keymap.json
(existing keys are kept). Needs Pillow (pip install pillow --break-system-packages). Scrub-sheet links
expire within hours of the listing, so run this soon after build_rows.
"""
import argparse, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from common import read_csv

def strip(path, sm, label, n, font):
    im = Image.open(path).convert("RGB")
    tw, th, pad, tx, frames = sm["thumb_width"], sm["thumb_height"], sm["padding"], sm["tile_x"], sm["frames"]
    w, h = (110, 196) if th >= tw else (196, 110)
    out = Image.new("RGB", (w * n, h + 22), "white")
    ImageDraw.Draw(out).text((4, 2), label, fill="black", font=font)
    for k in range(n):
        i = round(k * (frames - 1) / max(n - 1, 1))
        x, y = (i % tx) * (tw + pad), (i // tx) * (th + pad)
        out.paste(im.crop((x, y, x + tw, y + th)).resize((w, h)), (k * w, 22))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True); ap.add_argument("--media", required=True)
    ap.add_argument("--section"); ap.add_argument("--ids", nargs="*")
    ap.add_argument("--out", required=True); ap.add_argument("--keymap", default="keymap.json")
    ap.add_argument("--frames", type=int, default=6); ap.add_argument("--per-grid", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    media = json.load(open(a.media))
    rows = [r for r in read_csv(a.rows) if (not a.section or r["section"] == a.section)
            and (not a.ids or r["frame_asset_id"] in a.ids)]
    rows.sort(key=lambda r: (r["folder_path"], r["file_name"]))
    keymap = json.load(open(a.keymap)) if os.path.exists(a.keymap) else {}
    inv = {v: k for k, v in keymap.items()}
    prefix = {"B-roll": "B", "Footage": "F", "UGC": "U"}
    for r in rows:
        if r["frame_asset_id"] not in inv:
            p = prefix.get(r["section"], "X")
            n = 1 + sum(1 for k in keymap if k.startswith(p))
            key = f"{p}{n:03d}"; keymap[key] = r["frame_asset_id"]; inv[r["frame_asset_id"]] = key
    json.dump(keymap, open(a.keymap, "w"), indent=0)

    def fetch(r):
        m = media.get(r["frame_asset_id"]) or {}
        p = os.path.join(a.out, r["frame_asset_id"] + ".img")
        if m.get("scrub_sheet_url") and not os.path.exists(p):
            subprocess.run(["curl", "-sSL", "-o", p, m["scrub_sheet_url"]])
        return r, p if os.path.exists(p) and os.path.getsize(p) > 5000 else None
    with ThreadPoolExecutor(10) as ex:
        got = list(ex.map(fetch, rows))
    missing = [inv[r["frame_asset_id"]] for r, p in got if not p]
    font = ImageFont.load_default(size=16)
    strips = [strip(p, media[r["frame_asset_id"]]["scrub_sheet_metadata"],
                    f"{inv[r['frame_asset_id']]}  {r['folder_path'].split(' > ')[-1]}  {r['file_name']}", a.frames, font)
              for r, p in got if p]
    cols = 2 if a.frames <= 8 else 1
    grids = []
    for g in range(0, len(strips), a.per_grid):
        ss = strips[g:g + a.per_grid]
        W = max(s.width for s in ss)
        lines = [ss[i:i + cols] for i in range(0, len(ss), cols)]
        img = Image.new("RGB", (W * cols + 8 * (cols - 1), sum(max(s.height for s in l) + 4 for l in lines)), "grey")
        y = 0
        for l in lines:
            for j, s in enumerate(l):
                img.paste(s, (j * (W + 8), y))
            y += max(s.height for s in l) + 4
        name = os.path.join(a.out, f"{(a.section or 'clips').replace(' ', '_')}_{g // a.per_grid + 1:02d}.jpg")
        img.save(name, quality=80); grids.append(name)
    print(f"{len(strips)} clips in {len(grids)} grids:"); print("\n".join(grids))
    if missing:
        print("No scrub sheet (re-run get_file for fresh links, or describe from the proxy):", " ".join(missing))

if __name__ == "__main__":
    main()
