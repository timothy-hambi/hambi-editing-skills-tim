#!/usr/bin/env python3
"""Shared QC evidence builder for the hambi-editor plugin (see references/qc-checklist.md).

Builds, for one rendered MP4:
  report.json          measurements + PASS/FAIL for T1, T2, T4, T5, T6 and the text-gap check
  strip_events*.jpg    2 frames either side of every cut / text change (label per row)
  closeups/*.png       100% crops of every card/text box (from card PNG alpha) + --crops
  gaps.txt             frame ranges with no text card on screen between cards

Usage:
  qc_check.py --video out/X_H1_v3.mp4 --spec work/spec.json --hook H1 --out work/qc/v3/H1
              [--cards-dir work/cards] [--events 3.0,4.33] [--crops "x,y,w,h;x,y,w,h"]
              [--lufs -14] [--silent] [--duration 13.0]

spec.json shapes understood (all optional, mix freely):
  hooks[H].segments [{in,out,speed?}]            -> cut points (timeline)
  sides.{left,right} [{in,out}]                  -> cut points per split-screen side
  hooks[H].cards / headlines [{name|card,start,end}]  -> text events + close-ups
  hooks[H].captions [{start,end,text}]           -> caption change events (not gap-checked)
  hooks[H].duration, fps, width, height
"""
import argparse, json, os, re, subprocess, sys
from PIL import Image, ImageDraw

THUMB_W = 180


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(video):
    r = run(["ffprobe", "-v", "error", "-show_entries",
             "stream=codec_type,width,height,r_frame_rate,pix_fmt,color_primaries,duration:format=duration",
             "-of", "json", video])
    return json.loads(r.stdout)


def loudness(video):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"])
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)


def black_ends(video, dur):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vf", "blackdetect=d=0.03:pix_th=0.05", "-an", "-f", "null", "-"])
    spans = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]
    return [s for s in spans if s[0] < 0.05 or s[1] > dur - 0.05]


def segment_cuts(segs):
    t, cuts = 0.0, []
    for s in segs:
        if "in" not in s or "out" not in s:
            continue
        t += (s["out"] - s["in"]) / float(s.get("speed", 1.0) or 1.0)
        cuts.append(round(t, 3))
    return cuts[:-1]


def text_items(hk):
    items = []
    for key in ("cards", "headlines"):
        for c in hk.get(key, []) or []:
            name = c.get("name") or c.get("card")
            if name is None or "start" not in c:
                continue
            items.append({"name": name, "start": float(c["start"]), "end": float(c["end"]), "kind": key})
    # de-duplicate (headlines often mirror cards)
    seen, out = set(), []
    for it in items:
        k = (it["name"], it["start"], it["end"])
        if k not in seen:
            seen.add(k); out.append(it)
    return out


def grab(video, frames, outdir, scale=None):
    """Extract the given frame numbers (sorted unique) as PNGs; returns {n: path}."""
    frames = sorted(set(f for f in frames if f >= 0))
    os.makedirs(outdir, exist_ok=True)
    res = {}
    for chunk in [frames[i:i + 40] for i in range(0, len(frames), 40)]:
        sel = "+".join(f"eq(n\\,{n})" for n in chunk)
        vf = f"select='{sel}'" + (f",scale={scale}:-2" if scale else "")
        pat = os.path.join(outdir, f"tmp_{chunk[0]}_%03d.png")
        run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", vf, "-vsync", "0", pat])
        for i, n in enumerate(chunk):
            p = pat.replace("%03d", f"{i + 1:03d}")
            if os.path.exists(p):
                q = os.path.join(outdir, f"f{n:06d}.png"); os.replace(p, q); res[n] = q
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True); ap.add_argument("--spec"); ap.add_argument("--hook")
    ap.add_argument("--out", required=True); ap.add_argument("--cards-dir")
    ap.add_argument("--events", default=""); ap.add_argument("--crops", default="")
    ap.add_argument("--lufs", type=float, default=-14.0); ap.add_argument("--silent", action="store_true")
    ap.add_argument("--duration", type=float)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    spec = json.load(open(a.spec)) if a.spec else {}
    hk = (spec.get("hooks", {}) or {}).get(a.hook, {}) if a.hook else {}
    pr = probe(a.video)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    au = [s for s in pr["streams"] if s["codec_type"] == "audio"]
    num, den = map(int, v["r_frame_rate"].split("/")); fps = num / den
    dur = float(pr["format"]["duration"])
    exp_dur = a.duration or hk.get("duration")
    report = {"video": a.video, "fps": fps, "duration": dur, "checks": {}}
    C = report["checks"]

    # T1 duration
    if exp_dur:
        C["T1_duration"] = {"expected": exp_dur, "got": round(dur, 3), "pass": abs(dur - exp_dur) <= 0.1}
    # T2 sync
    if au:
        vd, ad = float(v.get("duration", dur)), float(au[0].get("duration", dur))
        C["T2_sync"] = {"video": vd, "audio": ad, "pass": abs(vd - ad) <= 1.0 / fps + 0.02}
    else:
        C["T2_sync"] = {"pass": False, "note": "no audio stream"}
    # T4 loudness
    if a.silent:
        C["T4_loudness"] = {"pass": bool(au), "note": "silent by design; audio stream present" if au else "no audio stream"}
    else:
        I, P = loudness(a.video)
        C["T4_loudness"] = {"integrated": I, "true_peak": P, "target": a.lufs,
                            "pass": I is not None and abs(I - a.lufs) <= 0.5 and (P is None or P < -1.0)}
    # T5 format
    W, H = spec.get("width", 1080), spec.get("height", 1920)
    C["T5_format"] = {"size": f"{v['width']}x{v['height']}", "fps": round(fps, 3), "pix_fmt": v.get("pix_fmt"),
                      "primaries": v.get("color_primaries"),
                      "pass": v["width"] == W and v["height"] == H and v.get("pix_fmt") == "yuv420p"
                      and (not spec.get("fps") or abs(fps - spec["fps"]) < 0.01)}
    # T6 black ends
    be = black_ends(a.video, dur)
    C["T6_clean_ends"] = {"black_at_ends": be, "pass": not be}

    # events
    cuts = segment_cuts(hk.get("segments", []) or [])
    for side in (spec.get("sides") or {}).values():
        cuts += segment_cuts(side)
    texts = text_items(hk)
    events = []
    for t in sorted(set(cuts)):
        events.append((t, "cut"))
    for it in texts:
        events += [(it["start"], f"{it['name']} on"), (it["end"], f"{it['name']} off")]
    for c in (hk.get("captions") or []):
        events.append((float(c["start"]), "cap: " + str(c.get("text", ""))[:24]))
    for x in filter(None, a.events.split(",")):
        events.append((float(x), "extra"))
    nmax = int(round(dur * fps))
    byf = {}
    for t, lab in events:
        n = round(t * fps)
        if 0 < n < nmax:
            byf.setdefault(n, [])
            if lab not in byf[n]:
                byf[n].append(lab)
    events = [(n, " + ".join(byf[n])) for n in sorted(byf)]

    # strips
    need = []
    for n, _ in events:
        need += [n - 2, n - 1, n, n + 1]
    fr = grab(a.video, [x for x in need if x < nmax], os.path.join(a.out, "_frames"), THUMB_W)
    rows = []
    for n, lab in events:
        ims = [Image.open(fr[k]) for k in (n - 2, n - 1, n, n + 1) if k in fr]
        if not ims:
            continue
        th = ims[0].height
        row = Image.new("RGB", (100 + THUMB_W * 4, th + 4), (20, 20, 20))
        d = ImageDraw.Draw(row)
        d.text((4, 4), f"{n / fps:.2f}s  f{n}\n" + "\n".join(x[:14] for x in lab.split(" + "))[:120], fill=(255, 220, 0))
        for i, im in enumerate(ims):
            row.paste(im, (100 + i * THUMB_W, 2))
        d.line([(100 + 2 * THUMB_W, 0), (100 + 2 * THUMB_W, th + 4)], fill=(255, 0, 0), width=2)
        rows.append(row)
    strips = []
    for k in range(0, len(rows), 12):
        part = rows[k:k + 12]
        sheet = Image.new("RGB", (part[0].width, sum(r.height for r in part)))
        y = 0
        for r in part:
            sheet.paste(r, (0, y)); y += r.height
        p = os.path.join(a.out, f"strip_events{'' if k == 0 else '_' + str(k // 12 + 1)}.jpg")
        sheet.save(p, quality=88); strips.append(p)
    report["strips"] = strips
    report["events"] = [{"frame": n, "t": round(n / fps, 3), "label": lab} for n, lab in events]

    # close-ups: card PNG bbox at card start + 3 frames, full resolution
    crops = []
    if a.cards_dir:
        for it in texts:
            for cand in (f"{a.hook}_{it['name']}.png", f"{it['name']}.png"):
                p = os.path.join(a.cards_dir, cand)
                if os.path.exists(p):
                    bb = Image.open(p).convert("RGBA").getbbox()
                    if bb:
                        crops.append((it["name"], round(it["start"] * fps) + 3, bb))
                    break
    for j, c in enumerate(filter(None, a.crops.split(";"))):
        x, y, w, h = map(int, c.split(","))
        mid = int(nmax / 2)
        crops.append((f"crop{j + 1}", mid, (x, y, x + w, y + h)))
    full = grab(a.video, [min(f, nmax - 1) for _, f, _ in crops], os.path.join(a.out, "_full"))
    cdir = os.path.join(a.out, "closeups"); os.makedirs(cdir, exist_ok=True)
    report["closeups"] = []
    for name, f, (x0, y0, x1, y1) in crops:
        f = min(f, nmax - 1)
        if f not in full:
            continue
        im = Image.open(full[f]).crop((max(0, x0 - 20), max(0, y0 - 20), min(W, x1 + 20), min(H, y1 + 20)))
        p = os.path.join(cdir, f"{name}_f{f}.png"); im.save(p); report["closeups"].append(p)

    # text gaps (cards/headlines only): uncovered frames between the first start and last end
    gaps = []
    if texts:
        cover = [False] * (nmax + 1)
        for it in texts:
            for n in range(round(it["start"] * fps), min(nmax, round(it["end"] * fps))):
                cover[n] = True
        lo = min(round(it["start"] * fps) for it in texts); hi = max(round(it["end"] * fps) for it in texts)
        n = lo
        while n < hi:
            if not cover[n]:
                m = n
                while m < hi and not cover[m]:
                    m += 1
                gaps.append((n, m - 1)); n = m
            else:
                n += 1
    with open(os.path.join(a.out, "gaps.txt"), "w") as g:
        for s, e in gaps:
            g.write(f"frames {s}-{e} ({s / fps:.3f}-{(e + 1) / fps:.3f}s): no card on screen\n")
    C["P2_text_gaps"] = {"gaps": gaps, "pass": not gaps,
                         "note": "a gap can be intentional (a beat with no text); if so, say so in the sheet"}

    report["auto_pass"] = all(v.get("pass") for v in C.values())
    report["look_at"] = strips + report["closeups"]
    json.dump(report, open(os.path.join(a.out, "report.json"), "w"), indent=1)
    print(json.dumps({k: v.get("pass") for k, v in C.items()}), "| strips:", len(strips), "| closeups:", len(report["closeups"]))


if __name__ == "__main__":
    main()
