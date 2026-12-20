"""Shared helpers for the footage-library scripts. Standard library only."""
import csv, json, os, re

COLUMNS = ["brand", "sku", "project", "month_folder", "cm", "section", "concept", "folder_path", "file_name",
           "item_type", "duration_s", "resolution", "fps", "size_bytes", "script_block", "take", "score",
           "frame_notes", "has_transcript", "frame_asset_id", "head_version_file_id", "frame_link", "drive_link",
           "talking", "shot_description", "keywords", "actions", "frame_updated_at", "status", "transcript"]
DESCRIPTIVE = ["sku", "talking", "shot_description", "keywords", "actions", "transcript"]
INDEX_COLUMNS = ["client", "cm", "frame_month_folder", "frame_folder_id", "status", "owner", "claimed_at",
                 "last_synced", "rows"]

def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path, rows, columns):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in columns})
    os.replace(tmp, path)

def load_tool_json(path):
    """Return the asset dicts in a saved Frame read_assets result (list_folder_children or get_file)."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list) and data and isinstance(data[0], dict) and "text" in data[0]:
        data = json.loads(data[0]["text"])
    res = data.get("result", data)
    if isinstance(res, dict) and "items" in res:
        return res["items"]
    if isinstance(res, dict) and res.get("id"):
        return [res]
    return []

def meta(item):
    return {m["name"]: m["value"] for m in item.get("metadata") or []}

def first(v):
    if isinstance(v, list):
        return v[0] if v else ""
    return "" if v is None else v

def cm_from(month_folder):
    m = re.search(r"\bCM\s*(\d+)", month_folder, re.I) or re.search(r"\bMONTH\s*(\d+)", month_folder, re.I)
    return f"CM{m.group(1)}" if m else ""

def concept_from(path):
    # C<n> not inside a word or longer number: matches "[C5]", "C1_THE WIPE TEST", "C4 Mads"; not "UGC", "CM5", "C0021"
    m = re.search(r"(?<![A-Za-z0-9])C(\d{1,2})(?!\d)", path)
    return f"C{m.group(1)}" if m else ""

def library_file(lib_dir, client, cm):
    return os.path.join(lib_dir, f"{client} {cm}.csv")
