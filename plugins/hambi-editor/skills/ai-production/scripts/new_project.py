#!/usr/bin/env python3
"""Create a new AI production project in the Cowork workspace, mirroring its folder on the user's computer.

  python new_project.py --client Zima --cm CM5 --concept C13 --product "Dental Pod" \
      --title "Black Friday Knight" --hooks 4 --ticket "<notion url>" --due 2026-11-20

The workspace copy lives under --workspace-root (default /home/claude/ai-jobs); the computer copy under
--device-root (default "D:\\Hambi\\03. Claude\\AI Production"), both as <year>/<MM. Month>/<Client> <CM> <C#> AI Production/.
Relative paths are identical in both, so every file is committed to <device folder>\\<same relative path>.

Creates (never overwrites):
  Source Images/  Character References, Hook 1..N, Body
  Source Assets/  Hook 1..N, Body
  Source Audio/  References/  Agent/ (prompts, review, handoff, approvals.json)
  PROJECT.md      pre-filled from assets/PROJECT.template.md

Last two lines printed: WORKSPACE=<path> and DEVICE=<path>.
"""
import argparse
import subprocess
import sys
from datetime import date
from pathlib import Path, PureWindowsPath

HERE = Path(__file__).resolve().parent
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--client", required=True)
    ap.add_argument("--cm", required=True)
    ap.add_argument("--concept", required=True)
    ap.add_argument("--product", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--hooks", type=int, default=3)
    ap.add_argument("--ticket", default="")
    ap.add_argument("--due", default="")
    ap.add_argument("--platform", choices=["Higgsfield", "Kie"], default="Higgsfield")
    ap.add_argument("--month", help="YYYY-MM month folder (default: this month)")
    ap.add_argument("--workspace-root", default="/home/claude/ai-jobs")
    ap.add_argument("--device-root", default=r"D:\Hambi\03. Claude\AI Production")
    a = ap.parse_args()

    if a.month:
        year, month = (int(x) for x in a.month.split("-"))
    else:
        t = date.today()
        year, month = t.year, t.month
    name = f"{a.client} {a.cm} {a.concept} AI Production"
    rel = Path(str(year)) / f"{month:02d}. {MONTHS[month - 1]}" / name
    ws = Path(a.workspace_root) / rel
    dev = PureWindowsPath(a.device_root) / str(year) / f"{month:02d}. {MONTHS[month - 1]}" / name

    dirs = ["Source Images/Character References", "Source Images/Body", "Source Assets/Body", "Source Audio",
            "References", "Agent/prompts", "Agent/review", "Agent/handoff", "Agent/kie", "Agent/music"]
    for h in range(1, a.hooks + 1):
        dirs += [f"Source Images/Hook {h}", f"Source Assets/Hook {h}"]
    for x in dirs:
        (ws / x).mkdir(parents=True, exist_ok=True)

    pm = ws / "PROJECT.md"
    if not pm.exists():
        t = (HERE.parent / "assets" / "PROJECT.template.md").read_text(encoding="utf-8")
        for k, v in {"{client}": a.client, "{cm}": a.cm, "{concept}": a.concept, "{product}": a.product,
                     "{title}": a.title, "{ticket}": a.ticket or "<link>", "{due}": a.due or "<date>",
                     "{hooks}": str(a.hooks), "{platform}": a.platform, "{device}": str(dev)}.items():
            t = t.replace(k, v)
        pm.write_text(t, encoding="utf-8")
        print("Created PROJECT.md")
    else:
        print("Kept existing PROJECT.md")

    subprocess.run([sys.executable, str(HERE / "approvals.py"), "init", "--dir", str(ws / "Agent"),
                    "--project", f"{a.client} {a.cm} {a.concept}"], check=True)
    print(f"WORKSPACE={ws.as_posix()}")
    print(f"DEVICE={dev}")


if __name__ == "__main__":
    main()
