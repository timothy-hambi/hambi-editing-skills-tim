#!/usr/bin/env python3
"""Check, claim or close a client-month. The registry is a set of public properties on the month's CSV in Drive.

The CSV's properties are read from Drive (search_files / get_file_metadata, saved to props.json as {name: value}).
This script decides what the new properties should be and writes them, in the format the Drive tools take
(a list of {name, value, isPublic}), to --out. Pass that list as `upsertAppProperties` to update_file (with the
file's etag) or as `addAppProperties` to create_file.

  python3 registry.py check   --props props.json --client Biomel --cm CM5
  python3 registry.py claim   --props props.json --client Biomel --cm CM5 --owner "Tim" \
      [--month-folder "CM5 - November 2026"] [--folder-id <id>] --out claim.json
  python3 registry.py done    --props props.json --owner "Tim" --rows 252 --out done.json
  python3 registry.py release --props props.json --owner "Tim" --out release.json   (give up a claim)

--props may be missing or empty for a month that has no CSV yet.
A month marked logging by someone else within 48 hours is theirs: claim exits with code 2.
"""
import argparse, json, os, sys
from datetime import datetime, timedelta, timezone

P = "fl_"
FIELDS = ["client", "cm", "month_folder", "folder_id", "status", "owner", "claimed_at", "last_synced", "rows"]

def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def load(path):
    if not path or not os.path.exists(path) or not os.path.getsize(path):
        return {}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):  # raw appProperties list from a Drive result
        data = {p["name"]: p.get("value", "") for p in data}
    return {k[len(P):]: str(v) for k, v in data.items() if k.startswith(P)}

def dump(path, props):
    # Drive limits a property's name plus value to 124 bytes; keep values short
    items = [{"name": P + k, "value": str(props.get(k, ""))[:90], "isPublic": True} for k in FIELDS if k in props]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=1)

def fresh_claim(props):
    """True if someone holds an unexpired claim."""
    if props.get("status") != "logging" or not props.get("claimed_at"):
        return False
    t = datetime.strptime(props["claimed_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) - t < timedelta(hours=48)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["check", "claim", "done", "release"])
    ap.add_argument("--props"); ap.add_argument("--client", default=""); ap.add_argument("--cm", default="")
    ap.add_argument("--owner", default=""); ap.add_argument("--month-folder", default="")
    ap.add_argument("--folder-id", default=""); ap.add_argument("--rows", default=""); ap.add_argument("--out")
    a = ap.parse_args()
    p = load(a.props)
    label = f"{a.client or p.get('client', '?')} {(a.cm or p.get('cm', '?')).upper()}"
    if a.action == "check":
        if not p.get("status"):
            print(f"{label}: no registry status on the file (not logged yet)")
        else:
            held = " (claim expired: free to take over)" if p["status"] == "logging" and not fresh_claim(p) else ""
            print(f"{label}: {p['status']}{held} (owner {p.get('owner', '')}, claimed {p.get('claimed_at') or '-'}, "
                  f"last synced {p.get('last_synced') or 'never'}, {p.get('rows') or 0} rows)")
        return
    if not a.out or not a.owner:
        sys.exit("needs --owner and --out")
    if a.action == "claim":
        if not (a.client and a.cm):
            sys.exit("claim needs --client and --cm")
        if fresh_claim(p) and p.get("owner") != a.owner:
            print(f"{label} is being logged by {p['owner']} since {p['claimed_at']}. Stop.")
            sys.exit(2)
        p.update(client=a.client, cm=a.cm.upper(), status="logging", owner=a.owner, claimed_at=now())
        if a.month_folder: p["month_folder"] = a.month_folder
        if a.folder_id: p["folder_id"] = a.folder_id
    else:
        if not p.get("status"):
            sys.exit("no registry status on the file to update")
        if p["status"] == "logging" and p.get("owner") != a.owner:
            sys.exit(f"claimed by {p.get('owner')}, not {a.owner}")
        if a.action == "done":
            p.update(status="done", last_synced=now(), rows=a.rows or p.get("rows", ""), claimed_at="")
        else:
            if p.get("last_synced"):
                p.update(status="done", claimed_at="")
            else:
                print(f"{label} was never synced: trash its header-only CSV instead of keeping it.")
                p.update(status="", claimed_at="")
    dump(a.out, p)
    print(f"{label}: {a.action} -> {a.out}")

if __name__ == "__main__":
    main()
