#!/usr/bin/env python3
"""Fill descriptions and transcripts into inventory rows, and check nothing is missing.

  python3 fill_rows.py --rows rows.csv --keymap keymap.json --desc desc.tsv [--transcripts transcripts.json] --out filled.csv

desc.tsv: one line per clip, tab-separated:
  key  sku  shot_description  keywords  actions  [talking]
(key from the contact-sheet label; leave a field empty to keep what the row has; talking only to override.)
"""
import argparse, json, os, sys
from common import *

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True); ap.add_argument("--keymap", required=True)
    ap.add_argument("--desc", required=True); ap.add_argument("--transcripts")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = read_csv(a.rows)
    by_id = {r["frame_asset_id"]: r for r in rows}
    keymap = json.load(open(a.keymap))
    tx = json.load(open(a.transcripts)) if a.transcripts and os.path.exists(a.transcripts) else {}
    bad = []
    for n, line in enumerate(open(a.desc, encoding="utf-8"), 1):
        if not line.strip():
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) < 5:
            bad.append(f"line {n}: needs 5+ tab-separated fields"); continue
        key, sku, sd, kw, act = [x.strip() for x in f[:5]]
        aid = keymap.get(key)
        if aid not in by_id:
            bad.append(f"line {n}: unknown key {key}"); continue
        r = by_id[aid]
        for col, val in (("sku", sku), ("shot_description", sd), ("actions", act)):
            if val:
                r[col] = val
        if kw:
            words = [w.strip() for w in (kw + "," + act).split(",") if w.strip()]
            r["keywords"] = ", ".join(dict.fromkeys(words))
        if len(f) > 5 and f[5].strip() in ("Yes", "No"):
            r["talking"] = f[5].strip()
    for aid, t in tx.items():
        if aid in by_id:
            by_id[aid]["transcript"] = t
            if not t.strip():
                by_id[aid]["talking"] = "No"
    undescribed = [r["file_name"] for r in rows if r["status"] == "active" and not r["shot_description"]]
    write_csv(a.out, rows, COLUMNS)
    print(f"{len(rows)} rows -> {a.out}; {len(rows) - len(undescribed)} described")
    for b in bad:
        print("  !", b)
    if undescribed:
        print(f"  {len(undescribed)} rows have no description here. Fine for a sync if the library already has them; "
              "merge_library.py apply refuses to save any active row left without one.")

if __name__ == "__main__":
    main()
