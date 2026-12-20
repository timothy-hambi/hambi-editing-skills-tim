#!/usr/bin/env python3
"""Read a saved Google Drive search_files result for the footage library.

  python3 drive_io.py find   --listing listing.json --title "Biomel CM5.csv" [--props-out props.json]
  python3 drive_io.py status --listing listing.json [--client Biomel]

find: prints the live file's id, etag, created time and size, and writes its registry properties
({name: value}) to --props-out. A title with more than one non-trashed file (an interrupted save) is
resolved to the newest by createdTime; the others are listed so they can be trashed once the live file is
confirmed. Exit 1 if the title isn't in the listing.
status: one line per month CSV with its registry properties, flagging claims older than 48 hours.

The listing is the JSON file search_files saves with _save_result_to_file. Standard library only.
"""
import argparse, json, re, sys
from datetime import datetime, timedelta, timezone

def files_of(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("files", [])
    return [x for x in data if not x.get("trashed")]

def props_of(f):
    return {p["name"]: p.get("value", "") for p in f.get("appProperties") or []}

def live(files, title):
    hits = sorted((f for f in files if f.get("title") == title), key=lambda f: f.get("createdTime", ""), reverse=True)
    return (hits[0] if hits else None), hits[1:]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["find", "status"])
    ap.add_argument("--listing", required=True); ap.add_argument("--title"); ap.add_argument("--props-out")
    ap.add_argument("--client", default="")
    a = ap.parse_args()
    files = files_of(a.listing)
    if a.mode == "find":
        if not a.title:
            sys.exit("find needs --title")
        f, extra = live(files, a.title)
        if not f:
            print(f"NOT FOUND: {a.title}")
            sys.exit(1)
        print(f"id={f['id']} etag={f.get('etag', '')} created={f.get('createdTime', '')} size={f.get('fileSize', '')}")
        if extra:
            print("DUPLICATES (older, trash after the live file is confirmed): " + " ".join(x["id"] for x in extra))
        if a.props_out:
            with open(a.props_out, "w", encoding="utf-8") as fh:
                json.dump(props_of(f), fh, indent=1)
        return
    rows = []
    for title in sorted({f.get("title", "") for f in files}):
        f, _ = live(files, title)
        m = re.match(r"^(.+) (CM\d+)\.csv$", title)
        if not m or (a.client and m.group(1).lower() != a.client.lower()):
            continue
        p = props_of(f)
        status = p.get("fl_status") or "-"
        if status == "logging" and p.get("fl_claimed_at"):
            t = datetime.strptime(p["fl_claimed_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) - t >= timedelta(hours=48):
                status = "logging (STALE claim)"
        rows.append((m.group(1), int(m.group(2)[2:]), status, p.get("fl_owner", ""), p.get("fl_claimed_at", ""),
                     p.get("fl_last_synced", ""), p.get("fl_rows", "")))
    for r in sorted(rows):
        print(f"{r[0]} CM{r[1]}: {r[2]} | owner {r[3] or '-'} | claimed {r[4] or '-'} | last synced {r[5] or 'never'} | {r[6] or 0} rows")
    if not rows:
        print("No month CSVs in the listing.")

if __name__ == "__main__":
    main()
