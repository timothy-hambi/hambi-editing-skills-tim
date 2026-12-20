#!/usr/bin/env python3
"""Shortlist footage-library rows for script beats.

Usage:
  python3 search_library.py --library <folder or .csv> [...] --client Biomel --beats beats.txt [--top 8]
  python3 search_library.py --library <folder> --client Biomel --beat "powder stirred into yoghurt"

beats.txt: one beat per line, optionally "ID | beat text".
Prints a shortlist per beat. It ranks words only: read every candidate and judge it before proposing.
Standard library only.
"""
import argparse, csv, glob, os, re, sys

SYN = [
    {"yogurt", "yoghurt"}, {"overhead", "topdown", "top"}, {"toilet", "loo", "bathroom"},
    {"stomach", "belly", "tummy"}, {"pouch", "pack", "bag"}, {"stir", "mix", "whisk", "froth", "frother"},
    {"scoop", "spoon", "powder", "serving"}, {"drink", "sip"}, {"eat", "bite"},
    {"walk", "street", "commute"}, {"outside", "outdoor", "garden"}, {"laptop", "desk", "work"}, {"chop", "slice", "cut"},
    {"oat", "porridge", "oats"}, {"smoothie", "blender", "blend"}, {"fridge", "refrigerator"},
    {"closeup", "macro", "tight"}, {"wide", "full"}, {"smile", "happy", "laugh"},
    {"chocolate", "cocoa"}, {"glass", "cup"},
]
STOP = set("a an the of to and in on into with or for her his their its is be at by one each who from as this that it some any".split())

def stem(w):
    for suf in ("ings", "ing", "ies", "es", "ed", "s"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w

def tokens(text):
    text = text.lower().replace("-", " ").replace("/", " ")
    return [stem(w) for w in re.findall(r"[a-z0-9]+", text) if w not in STOP]

SYNMAP = {}
for group in SYN:
    g = {stem(w) for w in group}
    for w in g:
        SYNMAP.setdefault(w, set()).update(g)

def expand(tok):
    return SYNMAP.get(tok, {tok})

def load(paths, client):
    files = []
    for p in paths:
        found = sorted(glob.glob(os.path.join(p, "*.csv"))) if os.path.isdir(p) else [p]
        files += [f for f in found if not os.path.basename(f).startswith("_") and "Project List" not in f]
    rows = []
    for f in files:
        with open(f, encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                if client and client.lower() not in (r.get("brand", "") + r.get("project", "")).lower():
                    continue
                r["_file"] = os.path.basename(f)
                main = " ".join(r.get(k, "") for k in ("shot_description", "actions", "keywords", "sku"))
                r["_tok"] = set(tokens(main))
                r["_tx"] = set(tokens(r.get("transcript", "")))
                rows.append(r)
    return files, rows

def score(beat_toks, r):
    s = 0.0
    for t in beat_toks:
        alts = expand(t)
        if alts & r["_tok"]:
            s += 1.0
        elif alts & r["_tx"]:
            s += 0.3   # said on camera, not shown
    return s

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", nargs="+", required=True)
    ap.add_argument("--client", default="")
    ap.add_argument("--beats")
    ap.add_argument("--beat", action="append", default=[])
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--no-talking", action="store_true", help="skip talking-head rows")
    a = ap.parse_args()
    beats = list(a.beat)
    if a.beats:
        beats += [l.strip() for l in open(a.beats, encoding="utf-8") if l.strip()]
    files, rows = load(a.library, a.client)
    if not rows:
        sys.exit(f"No library rows for client '{a.client}' in {a.library}")
    months = sorted({f"{r.get('project','')} {r.get('month_folder','')}".strip() for r in rows})
    print(f"Library: {len(rows)} rows from {len(files)} file(s). Covers: {', '.join(months)}")
    for i, b in enumerate(beats, 1):
        bid, text = (b.split("|", 1) if "|" in b else (str(i), b))
        bt = [t for t in tokens(text)]
        cand = [r for r in rows if not (a.no_talking and r.get("talking") == "Yes")]
        scored = sorted(((score(bt, r), r) for r in cand), key=lambda x: -x[0])
        scored = [(s, r) for s, r in scored if s >= max(1.0, 0.2 * len(set(bt)))][: a.top]
        print(f"\n## {bid.strip()} {text.strip()}  ({len(scored)} shown)")
        if not scored:
            print("   (no library match)")
        for s, r in scored:
            talk = "TALK" if r.get("talking") == "Yes" else "    "
            dur = r.get("duration_s", "")
            print(f"   {s:4.1f} {talk} {r.get('section',''):7} {r.get('folder_path','').split(' > ')[-1][:20]:20} "
                  f"{r.get('file_name','')[:30]:30} {dur:>6}s {r.get('score','')[:10]:10} {r.get('frame_link','')}")
            print(f"        {r.get('shot_description','')[:170]}")
            if r.get("actions"):
                print(f"        actions: {r['actions'][:140]}")

if __name__ == "__main__":
    main()
