#!/usr/bin/env python3
"""Check, claim or close a client-month in the library's _index.csv.

  python3 registry.py check --index _index.csv --client Biomel --cm CM5
  python3 registry.py claim --index _index.csv --client Biomel --cm CM5 --owner "Tim" \
      --month-folder "CM5 - November 2026" --folder-id <id> --out <outputs/_index.csv>
  python3 registry.py done  --index _index.csv --client Biomel --cm CM5 --owner "Tim" --rows 252 --out <...>
  python3 registry.py release --index ... --client ... --cm ... --owner ... --out ...   (give up a claim)

A month marked logging by someone else within 48 hours is theirs: claim exits with an error.
"""
import argparse, sys
from datetime import datetime, timedelta, timezone
from common import *

def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["check", "claim", "done", "release"])
    ap.add_argument("--index", required=True); ap.add_argument("--client", required=True)
    ap.add_argument("--cm", required=True); ap.add_argument("--owner", default="")
    ap.add_argument("--month-folder", default=""); ap.add_argument("--folder-id", default="")
    ap.add_argument("--rows", default=""); ap.add_argument("--out")
    a = ap.parse_args()
    idx = read_csv(a.index)
    row = next((r for r in idx if r["client"].lower() == a.client.lower() and r["cm"].upper() == a.cm.upper()), None)
    if a.action == "check":
        if not row:
            print(f"{a.client} {a.cm}: not logged yet")
        else:
            print(f"{a.client} {a.cm}: {row['status']} (owner {row['owner']}, claimed {row['claimed_at']}, "
                  f"last synced {row['last_synced'] or 'never'}, {row['rows'] or 0} rows)")
        return
    if not a.out or not a.owner:
        sys.exit("needs --owner and --out")
    if a.action == "claim":
        if row and row["status"] == "logging" and row["owner"] != a.owner and row["claimed_at"]:
            t = datetime.strptime(row["claimed_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) - t < timedelta(hours=48):
                sys.exit(f"{a.client} {a.cm} is being logged by {row['owner']} since {row['claimed_at']}. Stop.")
        if not row:
            row = {"client": a.client, "cm": a.cm.upper(), "rows": "", "last_synced": ""}
            idx.append(row)
        row.update(status="logging", owner=a.owner, claimed_at=now())
        if a.month_folder: row["frame_month_folder"] = a.month_folder
        if a.folder_id: row["frame_folder_id"] = a.folder_id
    else:
        if not row:
            sys.exit("no registry row to update")
        if row["owner"] != a.owner and row["status"] == "logging":
            sys.exit(f"claimed by {row['owner']}, not {a.owner}")
        if a.action == "done":
            row.update(status="done", last_synced=now(), rows=a.rows or row.get("rows", ""))
        else:
            row.update(status="done" if row.get("last_synced") else "", claimed_at="")
            if not row["status"]:
                idx.remove(row)
    idx.sort(key=lambda r: (r["client"].lower(), int(r["cm"][2:] or 0)))
    write_csv(a.out, idx, INDEX_COLUMNS)
    print(f"{a.client} {a.cm}: {a.action} -> {a.out}")

if __name__ == "__main__":
    main()
