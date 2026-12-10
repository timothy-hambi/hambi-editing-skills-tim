#!/usr/bin/env python3
"""Build the hand-off package for hp-editor-agent once every planned shot has an approved clip.

  python build_handoff.py --project "<workspace project folder>" --plan "Agent/Zima_C13_Scene_Plan_v002.json" \
                          --device "<computer project folder>" [--version 1]

Reads the approved scene plan JSON and Agent/approvals.json, probes every approved clip with ffprobe and writes:
  Agent/handoff/AI_Shot_Map_v###.json   machine-readable: one row per shot, in script order
  Agent/handoff/AI_Shot_Map_v###.md     the same as a table, plus the instructions block for hp-editor-agent
Stops (exit 2) if any planned shot has no approved clip, or an approved clip file is missing.

Scene plan JSON (written by the skill with every plan version):
{"format": "general", "pace": "standard", "platform": "Higgsfield",
 "audio": [{"id": "VO", "file": "Source Audio/Zima_C13_VO.wav", "role": "vo|song", "covers": "all|H1|Body"}],
 "clip_sound": "sfx|mute",
 "shots": [{"id": "H1-01", "section": "Hook 1", "beat": "hook", "time_in": 0.0, "time_out": 2.8,
            "line": "...", "you_see": "...", "who": "F01", "product": "genuine", "frames": "first",
            "chains_into": "", "platform": "Higgsfield", "model": "seedance_2_5"}]}
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path, PureWindowsPath


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", str(p)],
                       capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    a = any(s.get("codec_type") == "audio" for s in j.get("streams", []))
    num, _, den = (v.get("r_frame_rate") or "0/1").partition("/")
    fps = round(float(num) / float(den or 1), 3) if float(den or 1) else 0
    return {"width": v.get("width"), "height": v.get("height"), "fps": fps,
            "duration_s": round(float(j.get("format", {}).get("duration", 0)), 3), "has_audio": a}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--device", required=True)
    ap.add_argument("--version", type=int, default=1)
    a = ap.parse_args()
    proj = Path(a.project)
    plan = json.loads((proj / a.plan).read_text(encoding="utf-8"))
    appr = json.loads((proj / "Agent" / "approvals.json").read_text(encoding="utf-8"))
    dev = PureWindowsPath(a.device)

    rows, problems = [], []
    for s in plan["shots"]:
        rec = appr.get("shots", {}).get(s["id"], {})
        clip = rec.get("clip")
        if not clip:
            problems.append(f"{s['id']}: no approved clip")
            continue
        f = proj / clip["file"]
        if not f.exists():
            problems.append(f"{s['id']}: clip file missing in the workspace ({clip['file']})")
            continue
        info = probe(f)
        rows.append({
            "shot": s["id"], "section": s.get("section"), "beat": s.get("beat"),
            "time_in": s.get("time_in"), "time_out": s.get("time_out"),
            "planned_s": round((s.get("time_out") or 0) - (s.get("time_in") or 0), 3) if s.get("time_out") else None,
            "line": s.get("line"), "you_see": s.get("you_see"), "chains_into": s.get("chains_into") or "",
            "model": rec.get("model"), "clip_workspace": str(f),
            "clip_device": str(dev / PureWindowsPath(*Path(clip["file"]).parts)),
            "approved_by": clip.get("by"), "approved_at": clip.get("approved_at"), **info,
            "needs_conform": (info["width"], info["height"]) != (1080, 1920),
            "too_short": bool(s.get("time_out") and info["duration_s"] + 0.05 < (s["time_out"] - s["time_in"])),
        })
    if problems:
        print("NOT READY:\n  " + "\n  ".join(problems))
        sys.exit(2)

    audio = [{**x, "workspace": str(proj / x["file"]),
              "device": str(dev / PureWindowsPath(*Path(x["file"]).parts))} for x in plan.get("audio", [])]
    pkg = {"project": appr.get("project"), "format": plan.get("format"), "pace": plan.get("pace"),
           "clip_sound": plan.get("clip_sound", "sfx"), "audio": audio, "shots": rows,
           "device_folder": str(dev)}
    out = proj / "Agent" / "handoff" / f"AI_Shot_Map_v{a.version:03d}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(pkg, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [f"# AI shot map: {pkg['project']} (v{a.version:03d})", "",
          f"Format: {pkg['format']} · pace: {pkg['pace']} · generated clip sound: "
          + ("mute (song is the soundtrack)" if pkg["clip_sound"] == "mute" else "keep as an SFX bed at about -26 dB"), "",
          "## Soundtrack"]
    md += [f"- {x['id']} ({x['role']}, covers {x.get('covers', 'all')}): `{x['device']}`" for x in audio] or ["- none supplied"]
    md += ["", "## Shots (script order)", "",
           "| Shot | Section | Plan in–out (s) | Line | You see | Clip | Dur | Size / fps | Flags |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        flags = ", ".join(x for x, on in (("conform to 1080x1920", r["needs_conform"]),
                                          ("shorter than planned: slow, don't freeze", r["too_short"]),
                                          (f"chains into {r['chains_into']}: keep the join frame", r["chains_into"]))
                          if on) or "-"
        md.append(f"| {r['shot']} | {r['section']} | {r['time_in']}–{r['time_out']} | {r['line'] or ''} | "
                  f"{r['you_see'] or ''} | `{PureWindowsPath(r["clip_device"]).name}` | {r['duration_s']} | "
                  f"{r['width']}x{r['height']} @ {r['fps']} | {flags} |")
    (out.with_suffix(".md")).write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Saved {out} and {out.with_suffix('.md').name}: {len(rows)} shots, "
          f"{sum(r['needs_conform'] for r in rows)} to conform, {sum(r['too_short'] for r in rows)} shorter than planned.")


if __name__ == "__main__":
    main()
