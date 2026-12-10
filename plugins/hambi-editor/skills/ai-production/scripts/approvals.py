#!/usr/bin/env python3
"""Approval record for the ai-production skill (Cowork version of Raygen's production ledger).

Cowork has no hooks and no interactive console, so approvals are given in chat and recorded here
by Claude, each with the approver's name and their exact words. Every paid generation must pass
`check` first; the skill treats a failed check as a hard stop.

  python approvals.py init    --dir Agent --project "Zima CM5 C13"
  python approvals.py plan    --file "Agent/Zima_C13_Scene_Plan_v002.json" --by "Tim" --quote "plan approved, standard pace"
  python approvals.py frame   --shot B01 --frame "<png>" --model kling4_0 [--ref-url <url>] \
                              --shot B02 --frame "<png>" --model seedance_2_5 --by "Tim" --quote "B01-B02 approved"
  python approvals.py revoke  --shot B02 --reason "frame replaced"
  python approvals.py extra   --shot B03 --kind retry --by "Tim" --quote "yes, retry B03 once"
  python approvals.py check   --shot B03 --model kling4_0          # exit 0 = may submit, 2 = blocked
  python approvals.py job     --shot B03 --id <job id> --platform higgsfield --model kling4_0
  python approvals.py complete --shot B03 --id <job id> --file "Source Assets/Body/Zima_C13_B03_v001.mp4"
  python approvals.py fail    --shot B03 --id <job id> --reason "content policy"
  python approvals.py clip    --shot B01 --shot B02 --by "Tim" --quote "B01, B02 clips approved"
  python approvals.py status  [--shot B03]
  python approvals.py ready                                       # exit 0 when every planned shot has an approved clip
  python approvals.py frameio --shot B03 --v 1 --file-id <id> [--stack-id <id>] [--folder-id <Generated folder id>]
                                                                  # written by frame-delivery after each clip upload

The file is Agent/approvals.json. Only this script writes it. Never edit it by hand.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

NAME = "approvals.json"
IN_FLIGHT = {"submitted", "queued", "in_progress", "unknown"}


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def find_dir(given=None):
    if given:
        return Path(given)
    p = Path.cwd()
    for c in [p, *p.parents]:
        if (c / "Agent" / NAME).exists():
            return c / "Agent"
        if (c / NAME).exists():
            return c
    sys.exit("ERROR: no Agent/approvals.json found. Run from the project folder or pass --dir.")


def load(d):
    return json.loads((d / NAME).read_text(encoding="utf-8"))


def save(d, data):
    tmp = d / (NAME + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(d / NAME)


def log(data, **ev):
    data.setdefault("log", []).append({"at": now(), **ev})


def shot(data, sid):
    return data.setdefault("shots", {}).setdefault(sid, {"jobs": []})


def need_who(a):
    if not a.by or not a.quote:
        sys.exit("ERROR: --by and --quote are required: who approved, in their own words.")


def block(msg):
    print(f"BLOCKED: {msg}")
    sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["init", "plan", "frame", "revoke", "extra", "check", "job", "complete",
                                    "fail", "clip", "status", "ready", "frameio"])
    ap.add_argument("--dir")
    ap.add_argument("--project")
    ap.add_argument("--file")
    ap.add_argument("--shot", action="append", default=[])
    ap.add_argument("--frame", action="append", default=[])
    ap.add_argument("--model", action="append", default=[])
    ap.add_argument("--ref-url", action="append", default=[])
    ap.add_argument("--id")
    ap.add_argument("--platform", default="higgsfield")
    ap.add_argument("--kind", default="retry", choices=["retry", "variation", "model_change", "lipsync"])
    ap.add_argument("--reason", default="")
    ap.add_argument("--by")
    ap.add_argument("--v", type=int)
    ap.add_argument("--file-id")
    ap.add_argument("--stack-id")
    ap.add_argument("--folder-id")
    ap.add_argument("--quote")
    a = ap.parse_args()

    if a.cmd == "init":
        d = Path(a.dir or "Agent")
        d.mkdir(parents=True, exist_ok=True)
        if (d / NAME).exists():
            print(f"Kept existing {d / NAME}")
            return
        save(d, {"project": a.project or "", "created_at": now(), "plan": None, "planned_shots": [],
                 "shots": {}, "log": [{"at": now(), "event": "init"}]})
        print(f"Created {d / NAME}")
        return

    d = find_dir(a.dir)
    data = load(d)

    if a.cmd == "plan":
        need_who(a)
        plan = json.loads(Path(a.file).read_text(encoding="utf-8"))
        ids = [s["id"] for s in plan.get("shots", [])]
        if not ids:
            sys.exit("ERROR: the plan JSON has no shots.")
        data["plan"] = {"file": a.file, "approved_at": now(), "by": a.by, "quote": a.quote}
        data["planned_shots"] = ids
        for s in plan["shots"]:
            rec = shot(data, s["id"])
            rec["planned_model"] = s.get("model")
        log(data, event="plan_approved", file=a.file, by=a.by, quote=a.quote, shots=len(ids))
        save(d, data)
        print(f"Plan approved: {len(ids)} shots ({', '.join(ids)})")

    elif a.cmd == "frame":
        need_who(a)
        if not (len(a.shot) == len(a.frame) == len(a.model)):
            sys.exit("ERROR: give one --frame and one --model for every --shot.")
        refs = a.ref_url + [None] * (len(a.shot) - len(a.ref_url))
        for sid, fr, mo, ref in zip(a.shot, a.frame, a.model, refs):
            if not Path(fr).exists():
                sys.exit(f"ERROR: frame not found: {fr}")
            rec = shot(data, sid)
            if rec.get("planned_model") and rec["planned_model"] != mo and not any(
                    x for x in rec.get("extras", []) if x["kind"] == "model_change" and not x.get("used")):
                sys.exit(f"ERROR: {sid} is planned on {rec['planned_model']}, not {mo}. A model change needs "
                         f"`extra --kind model_change` first.")
            for x in rec.get("extras", []):
                if x["kind"] == "model_change" and not x.get("used") and rec.get("planned_model") != mo:
                    x["used"] = now()
            rec.update({"frame": fr, "frame_url": ref, "model": mo, "status": "approved",
                        "frame_approved_at": now(), "frame_by": a.by, "frame_quote": a.quote})
            log(data, event="frame_approved", shot=sid, frame=fr, model=mo, by=a.by, quote=a.quote)
        save(d, data)
        print(f"Frames approved: {', '.join(f'{s} ({m})' for s, m in zip(a.shot, a.model))}")

    elif a.cmd == "revoke":
        for sid in a.shot:
            rec = shot(data, sid)
            rec["status"] = "revoked"
            rec.pop("clip", None)
            log(data, event="revoked", shot=sid, reason=a.reason)
        save(d, data)
        print(f"Revoked: {', '.join(a.shot)}")

    elif a.cmd == "extra":
        need_who(a)
        for sid in a.shot:
            shot(data, sid).setdefault("extras", []).append(
                {"kind": a.kind, "by": a.by, "quote": a.quote, "at": now(), "used": None})
            log(data, event="extra_approved", shot=sid, kind=a.kind, by=a.by, quote=a.quote)
        save(d, data)
        print(f"One {a.kind} approved for: {', '.join(a.shot)}")

    elif a.cmd == "check":
        sid = a.shot[0] if a.shot else block("--shot is required")
        mo = a.model[0] if a.model else block("--model is required")
        if not data.get("plan"):
            block("the scene plan isn't approved yet.")
        rec = data.get("shots", {}).get(sid)
        if not rec or rec.get("status") != "approved":
            block(f"{sid} has no approved frame.")
        if rec.get("model") != mo:
            block(f"{sid} is approved on {rec.get('model')}, not {mo}. Never switch silently.")
        busy = [j for j in rec.get("jobs", []) if j.get("status") in IN_FLIGHT]
        if busy:
            block(f"{sid} already has a job in progress ({busy[0]['id']}). Poll it; don't resubmit.")
        if [j for j in rec.get("jobs", []) if j.get("status") in ("complete", "failed")]:
            spare = [x for x in rec.get("extras", []) if x["kind"] in ("retry", "variation") and not x.get("used")]
            if not spare:
                block(f"{sid} already has a generation. Another one needs the user's go-ahead (`extra`).")
        print(f"OK: {sid} may be submitted on {mo}.")

    elif a.cmd == "job":
        sid = a.shot[0]
        rec = shot(data, sid)
        if [j for j in rec.get("jobs", []) if j.get("status") in ("complete", "failed")]:
            for x in rec.get("extras", []):
                if x["kind"] in ("retry", "variation") and not x.get("used"):
                    x["used"] = now()
                    break
        rec["jobs"].append({"id": a.id, "platform": a.platform, "model": a.model[0] if a.model else rec.get("model"),
                            "status": "submitted", "submitted_at": now()})
        log(data, event="job_submitted", shot=sid, id=a.id, platform=a.platform)
        save(d, data)
        print(f"Recorded job {a.id} for {sid}.")

    elif a.cmd in ("complete", "fail"):
        sid = a.shot[0]
        rec = shot(data, sid)
        hit = [j for j in rec.get("jobs", []) if j["id"] == a.id]
        if not hit:
            sys.exit(f"ERROR: no job {a.id} on {sid}.")
        j = hit[0]
        if a.cmd == "complete":
            j.update({"status": "complete", "file": a.file, "completed_at": now()})
        else:
            j.update({"status": "failed", "reason": a.reason, "failed_at": now()})
        log(data, event=f"job_{a.cmd}", shot=sid, id=a.id, file=a.file, reason=a.reason)
        save(d, data)
        print(f"{sid} job {a.id}: {j['status']}")

    elif a.cmd == "clip":
        need_who(a)
        files = a.file.split("|") if a.file else []
        for i, sid in enumerate(a.shot):
            rec = shot(data, sid)
            done = [j for j in rec.get("jobs", []) if j.get("status") == "complete"]
            f = files[i] if i < len(files) and files[i] else (done[-1]["file"] if done else None)
            if not f:
                sys.exit(f"ERROR: {sid} has no completed clip to approve.")
            rec["clip"] = {"file": f, "approved_at": now(), "by": a.by, "quote": a.quote}
            log(data, event="clip_approved", shot=sid, file=f, by=a.by, quote=a.quote)
        save(d, data)
        print(f"Clips approved: {', '.join(a.shot)}")

    elif a.cmd == "status":
        shots = data.get("shots", {})
        ids = a.shot or data.get("planned_shots") or list(shots)
        print(f"Project: {data.get('project')} · plan: {'approved' if data.get('plan') else 'not approved'}")
        for sid in ids:
            r = shots.get(sid, {})
            jobs = r.get("jobs", [])
            last = jobs[-1] if jobs else {}
            up = data.get("frame", {}).get("uploaded", {}).get(sid)
            print(f"{sid:8} frame={r.get('status', '-'):9} model={r.get('model') or r.get('planned_model') or '-':14} "
                  f"job={last.get('status', '-'):11} clip={'approved' if r.get('clip') else '-':9} "
                  f"frame.io={('v' + str(up['v'])) if up else '-'}")

    elif a.cmd == "frameio":
        fr = data.setdefault("frame", {"uploaded": {}})
        if a.folder_id:
            fr["folder_id"] = a.folder_id
        for sid in a.shot:
            fr.setdefault("uploaded", {})[sid] = {"v": a.v, "file_id": a.file_id, "stack_id": a.stack_id, "at": now()}
            log(data, event="frameio_uploaded", shot=sid, v=a.v, file_id=a.file_id, stack_id=a.stack_id)
        save(d, data)
        print(f"Frame.io record saved: {', '.join(a.shot)} v{a.v}")

    elif a.cmd == "ready":
        missing = [s for s in data.get("planned_shots", []) if not data["shots"].get(s, {}).get("clip")]
        if missing:
            print(f"NOT READY: no approved clip for {', '.join(missing)}")
            sys.exit(2)
        print(f"READY: all {len(data['planned_shots'])} planned shots have approved clips.")


if __name__ == "__main__":
    main()
