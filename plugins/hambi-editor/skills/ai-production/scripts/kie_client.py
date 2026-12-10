#!/usr/bin/env python3
"""Kie.ai client for the ai-production skill (official API only). Every paid call is checked against
Agent/approvals.json first, and every job is recorded there the moment Kie returns it.

  python kie_client.py balance
  python kie_client.py upload --file "Source Images/Body/Zima_C13_B03_first_v002.png"     # prints a public URL (deleted after 24 h)
  python kie_client.py video  --shot B03 --request "Agent/kie/B03_v001.json"            # model in request = approved kie:<model>
  python kie_client.py image  --shot B03 --role first --request "Agent/kie/B03_first_v001.json"
  python kie_client.py poll   --task <taskId> [--shot B03] [--wait 900]
  python kie_client.py download --task <taskId> --out "Source Assets/Body/Zima_C13_B03_v001.mp4" [--shot B03] [--index 0]

Request files: {"model": "<Kie model id>", "input": {...}} as in Kie's docs, no callBackUrl.
Key: KIE_API_KEY, or a file named by KIE_KEY_FILE (default /home/claude/.kie_key, staged from the
user's computer for the session). The key is only sent in the Authorization header; never printed.
No automatic retries: any error stops.
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
API = "https://api.kie.ai"
UPLOAD_URL = "https://kieai.redpandaai.co/api/file-stream-upload"
USD_PER_CREDIT = 1250 / 275000  # rate Hambi paid (2026-11-03), from Raygen's kie.py


def die(msg, code=1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def key():
    k = os.environ.get("KIE_API_KEY")
    if not k:
        f = Path(os.environ.get("KIE_KEY_FILE", "/home/claude/.kie_key"))
        if f.exists():
            k = f.read_text(encoding="utf-8").strip()
    if not k:
        die("No Kie key in this session. Stage the key file from the computer (see references/setup.md).")
    return k


def http(method, url, body=None, data=None, headers=None, raw=False, timeout=120):
    h = {"Authorization": "Bearer " + key()}
    h.update(headers or {})
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            payload = r.read()
    except urllib.error.HTTPError as e:
        payload = e.read() or b"{}"
    except Exception as e:
        die(f"No reply from Kie ({type(e).__name__}). The job may or may not exist: check the Kie dashboard "
            f"before doing anything else.", 3)
    return payload if raw else json.loads(payload.decode() or "{}")


def call(method, path, body=None):
    r = http(method, API + path, body)
    if r.get("code") != 200:
        die(f"Kie error {r.get('code')}: {r.get('msg')}")
    return r.get("data")


def approvals(*args, check=True):
    p = subprocess.run([sys.executable, str(HERE / "approvals.py"), *args], capture_output=True, text=True)
    sys.stdout.write(p.stdout)
    if check and p.returncode != 0:
        sys.stderr.write(p.stderr)
        sys.exit(p.returncode)
    return p


def load_req(path):
    r = json.loads(Path(path).read_text(encoding="utf-8"))
    if "model" not in r or "input" not in r:
        die("Request file needs 'model' and 'input'.")
    if "callBackUrl" in r or "callBackUrl" in r.get("input", {}):
        die("Remove callBackUrl from the request.")
    return r


def submit(req):
    bal = call("GET", "/api/v1/chat/credit")
    out = call("POST", "/api/v1/jobs/createTask", req)
    task = (out or {}).get("taskId")
    if not task:
        die("createTask returned no taskId. Check the Kie dashboard before resubmitting.", 3)
    print(f"Submitted {req['model']}: task {task} (balance before: {bal:,.0f} credits)")
    return task


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["balance", "upload", "video", "image", "poll", "download"])
    ap.add_argument("--file")
    ap.add_argument("--shot")
    ap.add_argument("--role", default="first")
    ap.add_argument("--request")
    ap.add_argument("--task")
    ap.add_argument("--wait", type=int, default=0)
    ap.add_argument("--out")
    ap.add_argument("--index", type=int, default=0)
    a = ap.parse_args()

    if a.cmd == "balance":
        c = call("GET", "/api/v1/chat/credit")
        print(f"Kie credits remaining: {c:,.2f} (about ${c * USD_PER_CREDIT:,.2f} at the rate paid)")

    elif a.cmd == "upload":
        f = Path(a.file)
        if not f.exists():
            die(f"File not found: {f}")
        b = uuid.uuid4().hex
        parts = [f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
                 for n, v in (("uploadPath", "hambi"), ("fileName", f"{uuid.uuid4().hex[:8]}_{f.name}"))]
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{f.name}"\r\n'
                     f'Content-Type: application/octet-stream\r\n\r\n'.encode() + f.read_bytes() + b"\r\n")
        parts.append(f"--{b}--\r\n".encode())
        r = http("POST", UPLOAD_URL, data=b"".join(parts),
                 headers={"Content-Type": f"multipart/form-data; boundary={b}"}, timeout=300)
        url = (r.get("data") or {}).get("downloadUrl")
        if r.get("code") != 200 or not url:
            die(f"Upload failed: {r.get('code')} {r.get('msg')}")
        print(url)
        print("Kie deletes uploads after 24 hours: submit within that window.", file=sys.stderr)

    elif a.cmd == "video":
        req = load_req(a.request)
        approvals("check", "--shot", a.shot, "--model", f"kie:{req['model']}")
        task = submit(req)
        approvals("job", "--shot", a.shot, "--id", task, "--platform", "kie", "--model", f"kie:{req['model']}")

    elif a.cmd == "image":
        req = load_req(a.request)
        print(f"Still for {a.shot} ({a.role}); stills are covered by the scene plan approval.")
        submit(req)

    elif a.cmd == "poll":
        deadline = time.time() + a.wait
        while True:
            info = call("GET", f"/api/v1/jobs/recordInfo?taskId={a.task}") or {}
            state = info.get("state")
            if state in ("success", "fail") or time.time() >= deadline:
                break
            time.sleep(20)
        credits = info.get("creditsConsumed")
        print(f"Task {a.task}: {state}. Credits charged: {credits}"
              + (f" (about ${credits * USD_PER_CREDIT:.2f})" if isinstance(credits, (int, float)) else ""))
        if state == "fail":
            print(f"Reason: {info.get('failMsg') or info.get('failCode')}")
            if a.shot:
                approvals("fail", "--shot", a.shot, "--id", a.task, "--reason",
                          str(info.get("failMsg") or "kie fail"), check=False)

    elif a.cmd == "download":
        info = call("GET", f"/api/v1/jobs/recordInfo?taskId={a.task}") or {}
        if info.get("state") != "success":
            die(f"Task {a.task} is {info.get('state')}, not success.")
        res = json.loads(info.get("resultJson") or "{}")
        urls = list(res.get("resultUrls") or [])
        if a.index >= len(urls):
            die(f"Task has {len(urls)} result(s).")
        link = call("POST", "/api/v1/common/download-url", {"url": urls[a.index]}) or urls[a.index]
        out = Path(a.out)
        if out.exists():
            die(f"{out} exists. Never overwrite: bump the version.")
        out.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(link, timeout=600) as r:
            out.write_bytes(r.read())
        print(f"Saved {out}")
        if a.shot:
            approvals("complete", "--shot", a.shot, "--id", a.task, "--file", str(out), check=False)


if __name__ == "__main__":
    main()
