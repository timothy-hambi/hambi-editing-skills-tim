#!/usr/bin/env python3
"""Place each transcript word on the final timeline, in the take it is actually spoken in
(ugc-edit category 2, step 3).

Why: whisper's word spans often run across the pauses you cut out. A word whose span
starts in one kept piece but whose sound is in the next (RC C4: "has" before "10,000",
"have" in "no idea how much") gets timed in the wrong piece, so captions change early or
words swap order ("no have idea"). Rules, in order:

  1. The word's midpoint is inside a kept piece -> that piece; start at the voice onset.
  2. Its start is inside a kept piece -> that piece; start at the voice onset after it.
  3. Otherwise (its span sits over a removed gap) -> the start of the NEXT kept piece.
  4. --force WORD@SRC_TIME: put that word at the start of the next kept piece regardless
     (for cases the rules miss; list them in the cut sheet).
  5. Order is kept: a word never starts before the previous word (+50 ms).
  6. Product names (--product "Revive Enhanced Plus") become ONE token, so the caption
     builder never splits them across cues (ugc-standards UC4).

Usage:
  python3 caption_words.py spec.json asr.json H1 --wav-dir wav --out H1_words.json
         [--product "Revive Enhanced Plus"] [--force has@22.20]

spec.json: hooks.<H>.segments[*] with src, A, B (source frames) and tl (timeline frame).
asr.json:  {clip: {"words": [[start, end, word], ...]}} or {clip: [{start,end,word}, ...]}.
Output: [[tl_start, tl_end, word, section], ...] in timeline seconds.
"""
import argparse
import json
import sys

import numpy as np
import soundfile as sf

FPS = 30
_env = {}


def env(path):
    if path not in _env:
        x, sr = sf.read(path, dtype="float32")
        if x.ndim > 1:
            x = x.mean(1)
        n = sr // 100
        m = len(x) // n
        _env[path] = 20 * np.log10(np.sqrt((x[: m * n].reshape(m, n) ** 2).mean(1)) + 1e-9)
    return _env[path]


def onset(path, ws, we, floor):
    e = env(path)
    i = int(max(0, ws - 0.15) * 100)
    while i < len(e) and e[i] <= floor:
        i += 1
    t = i / 100
    return ws if t > we else t


def load_words(asr, clip):
    w = asr[clip]
    w = w["words"] if isinstance(w, dict) else w
    return [[x["start"], x["end"], x["word"]] if isinstance(x, dict) else list(x) for x in w]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("asr")
    ap.add_argument("hook")
    ap.add_argument("--wav-dir", default="wav")
    ap.add_argument("--floor", type=float, default=-28.0, help="onset level, dBFS")
    ap.add_argument("--product", action="append", default=[])
    ap.add_argument("--force", action="append", default=[], help="word@src_time")
    ap.add_argument("--out")
    a = ap.parse_args()

    spec = json.load(open(a.spec))
    asr = json.load(open(a.asr))
    segs = spec["hooks"][a.hook]["segments"]
    forced = {(f.split("@")[0].lower(), round(float(f.split("@")[1]), 1)) for f in a.force}
    out = []
    for src in dict.fromkeys(s["src"] for s in segs):
        ss = [s for s in segs if s["src"] == src]
        wav = f"{a.wav_dir}/{src}.wav"
        last = max(s["B"] for s in ss) / FPS
        for w0, w1, word in load_words(asr, src):
            mid = (w0 + w1) / 2
            key = (word.lower().strip(".,?!"), round(w0, 1))
            seg = None if key in forced else next((s for s in ss if s["A"] / FPS <= mid < s["B"] / FPS), None)
            if seg is not None:
                a0, b0 = seg["A"] / FPS, seg["B"] / FPS
                t = onset(wav, max(w0, a0), w1, a.floor)
            else:
                seg = None if key in forced else next((s for s in ss if s["A"] / FPS <= w0 < s["B"] / FPS), None)
                if seg is not None:
                    a0, b0 = seg["A"] / FPS, seg["B"] / FPS
                    t = onset(wav, w0, w1, a.floor)
                else:
                    seg = next((s for s in ss if s["A"] / FPS > w0), None)
                    if seg is None or w0 > last:
                        continue
                    a0, b0 = seg["A"] / FPS, seg["B"] / FPS
                    t = a0 + 0.05
            ts = seg["tl"] / FPS + (t - a0)
            te = seg["tl"] / FPS + (min(max(w1, t + 0.1), b0) - a0)
            out.append([round(ts, 3), round(te, 3), word, seg.get("sec", "")])
    for i in range(1, len(out)):
        if out[i][0] < out[i - 1][0] + 0.05:
            out[i][0] = round(out[i - 1][0] + 0.05, 3)
            out[i][1] = max(out[i][1], out[i][0] + 0.05)
    # product names as one token (UC4)
    for p in a.product:
        pw = p.lower().split()
        i, merged = 0, []
        while i < len(out):
            if [x[2].lower().strip(".,?!") for x in out[i:i + len(pw)]] == pw:
                merged.append([out[i][0], out[i + len(pw) - 1][1], " ".join(x[2] for x in out[i:i + len(pw)]), out[i][3]])
                i += len(pw)
            else:
                merged.append(out[i])
                i += 1
        out = merged
    if a.out:
        json.dump(out, open(a.out, "w"), indent=1)
    for w in out:
        print(f"{w[0]:7.2f}-{w[1]:7.2f} {w[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
