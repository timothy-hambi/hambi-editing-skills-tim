#!/usr/bin/env python3
"""Plan or apply a merge of new rows into a client-month library file.

Plan (what needs describing):
  python3 merge_library.py plan --library <staged "Client CMn.csv" or missing path> --rows rows.csv
Apply:
  python3 merge_library.py apply --library <staged file> --rows filled.csv --out <outputs/Client CMn.csv> [--complete]

Rows are matched on frame_asset_id. Unchanged assets keep their existing descriptions. A blank
descriptive field in the new rows never overwrites a filled one. --complete means rows.csv lists every
asset in the month, so existing assets missing from it are marked status = removed.
"""
import argparse, sys
from common import *

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["plan", "apply"])
    ap.add_argument("--library", required=True); ap.add_argument("--rows", required=True)
    ap.add_argument("--out"); ap.add_argument("--complete", action="store_true")
    ap.add_argument("--confirm-removals", action="store_true",
                    help="allow --complete to mark more than 20%% of the month as removed")
    a = ap.parse_args()
    old = {r["frame_asset_id"]: r for r in read_csv(a.library)}
    new = read_csv(a.rows)
    ids = [r["frame_asset_id"] for r in new]
    if len(ids) != len(set(ids)):
        sys.exit("rows.csv lists an asset more than once; fix it before merging")
    added = [r for r in new if r["frame_asset_id"] not in old]
    changed = [r for r in new if r["frame_asset_id"] in old
               and r["frame_updated_at"] != old[r["frame_asset_id"]]["frame_updated_at"]]
    gone = [i for i in old if i not in set(ids) and old[i].get("status") != "removed"]
    if a.mode == "plan":
        print(f"Library has {len(old)} rows. New: {len(added)}. Changed in Frame since logged: {len(changed)}. "
              f"Missing from this listing: {len(gone)}.")
        need = added + changed
        if need:
            print("Describe these (pass to contact_sheets/transcribe with --ids):")
            print(" ".join(r["frame_asset_id"] for r in need))
        return
    if not a.out:
        sys.exit("apply needs --out")
    merged = dict(old)
    for r in new:
        o = old.get(r["frame_asset_id"])
        if o:
            for c in DESCRIPTIVE:
                if not r.get(c) and o.get(c):
                    r[c] = o[c]
        merged[r["frame_asset_id"]] = r
    if a.complete and old and len(gone) > 0.2 * len(old) and not a.confirm_removals:
        sys.exit(f"--complete would mark {len(gone)} of {len(old)} rows removed. Is the listing really complete? "
                 "Check every in-scope folder was listed, then re-run with --confirm-removals if it's right.")
    if a.complete:
        for i in gone:
            merged[i]["status"] = "removed"
    rows = sorted(merged.values(), key=lambda r: (r["section"], r["folder_path"], r["file_name"]))
    empty = [r["file_name"] for r in rows if r.get("status") == "active" and not r.get("shot_description")]
    if empty:
        sys.exit(f"{len(empty)} active rows have no description (e.g. {empty[:3]}); fill them first")
    write_csv(a.out, rows, COLUMNS)
    print(f"{a.out}: {len(rows)} rows ({len(added)} added, {len(changed)} updated, "
          f"{len(gone) if a.complete else 0} marked removed)")

if __name__ == "__main__":
    main()
