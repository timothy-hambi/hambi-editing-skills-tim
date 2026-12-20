#!/usr/bin/env python3
"""Build inventory rows for one client-month from saved Frame listings.

  python3 build_rows.py --manifest manifest.tsv --client Biomel --project "P1 - Biomel" \
      --month-folder "MONTH 1 - JULY 2026" --out rows.csv --media media.json [--extra getfile1.txt ...]

manifest.tsv: one line per saved list_folder_children result:
  <json path> <TAB> <folder path, e.g. Biomel > CM5 > Footage > B Roll > Milk> <TAB> <B-roll | Footage | UGC>
--extra: saved get_file results (e.g. version-stack head files) to fill in media links and metadata.
Descriptive columns are left blank (talking gets a default from the section).
"""
import argparse, json, sys
from common import *

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--client", required=True)
    ap.add_argument("--project", required=True)
    ap.add_argument("--month-folder", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--media", required=True)
    ap.add_argument("--extra", nargs="*", default=[])
    a = ap.parse_args()

    files = {}
    for p in a.extra:
        for it in load_tool_json(p):
            files[it["id"]] = it
    rows, media, need, skipped = [], {}, [], []
    cm = cm_from(a.month_folder)
    for line in open(a.manifest, encoding="utf-8"):
        if not line.strip():
            continue
        jpath, fpath, section = [x.strip() for x in line.rstrip("\n").split("\t")]
        for it in load_tool_json(jpath):
            if it["type"] == "folder":
                continue
            head = it.get("head_version_file_id") if it["type"] == "version_stack" else None
            src = files.get(head or it["id"], it)
            mt = src.get("media_type") or it.get("media_type") or ""
            if mt and not mt.startswith("video/"):
                skipped.append(it["name"]); continue
            m = meta(src)
            w, h = m.get("Resolution - Width"), m.get("Resolution - Height")
            row = {
                "brand": a.client, "project": a.project, "month_folder": a.month_folder, "cm": cm,
                "section": section, "concept": concept_from(fpath), "folder_path": fpath,
                "file_name": it["name"], "item_type": it["type"],
                "duration_s": m.get("Duration", ""), "resolution": f"{int(w)}x{int(h)}" if w and h else "",
                "fps": m.get("Frame Rate", ""), "size_bytes": src.get("file_size") or m.get("File Size", ""),
                "script_block": str(first(m.get("Script Block", ""))).strip(), "take": first(m.get("Take", "")),
                "score": first(m.get("Score", "")), "frame_notes": first(m.get("Notes", "")),
                "has_transcript": m.get("Transcript", ""), "frame_asset_id": it["id"],
                "head_version_file_id": head or "", "frame_link": it.get("view_url", ""),
                "talking": "No" if section == "B-roll" else "Yes",
                "frame_updated_at": it.get("updated_at", ""), "status": "active",
            }
            rows.append(row)
            if src.get("scrub_sheet_url") or src.get("proxy_url"):
                media[it["id"]] = {k: src.get(k) for k in ("scrub_sheet_url", "scrub_sheet_metadata", "proxy_url", "download_url")}
            else:
                need.append(head or it["id"])
    write_csv(a.out, rows, COLUMNS)
    json.dump(media, open(a.media, "w"), indent=0)
    print(f"{len(rows)} rows ({sum(r['section']=='B-roll' for r in rows)} B-roll, "
          f"{sum(r['section']=='Footage' for r in rows)} Footage, {sum(r['section']=='UGC' for r in rows)} UGC) -> {a.out}")
    if skipped:
        print(f"Skipped {len(skipped)} non-video files: " + ", ".join(skipped))
    if need:
        print(f"{len(need)} assets have no media links: run read_assets get_file on these and pass them with --extra:")
        print(" ".join(need))

if __name__ == "__main__":
    main()
