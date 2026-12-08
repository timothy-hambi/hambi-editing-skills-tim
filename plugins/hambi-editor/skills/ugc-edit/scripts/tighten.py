#!/usr/bin/env python3
"""Find the speech regions in a clip and where to cut its pauses, using the VOICE band
(ugc-edit category 1, step 4; ugc-standards UV4; editing-standards P10, A8).

Why the voice band: on a hot clip-on mic, marker squeaks, prop handling and room tone sit
above the old -38 dBFS full-band threshold and get kept as "speech". Filtering to 90-900 Hz
before measuring separates the voice from them. Word tails ("ch", "s", "sh", "th") are the
opposite: quiet in the voice band but loud above ~2.5 kHz, so out-points are extended on the
HIGH band until it drops away (P10).

Usage:
  python3 tighten.py clip.wav [--from 0] [--to 60] [--thr -24] [--gap 0.30] [--json out.json]

clip.wav: mono WAV (16 kHz is fine). Prints and optionally writes:
  regions: [[in, out], ...]  speech regions, padded, word tails extended
  gaps:    [[a, b], ...]      voiceless gaps >= --gap inside regions (candidate pause cuts)
  taps:    [[t, level], ...]  short transients in pauses (desk taps, knocks, marker clicks: A8)

Thresholds are RELATIVE to the clip: --thr is dB below the clip's loud speech level
(95th percentile of the voice band). -24 suited Dan's clip-on mic on RC C4; check a
region list against the transcript before trusting it on a new mic.

Cut placement (UV4): when you remove a gap, keep the previous line's tail (out = region
end, already tail-extended) and start the next piece 2-3 frames before the next voice
onset, not mid-gap. Never split a gap inside a continuous action shot; leave the pause or
cover the join with B-roll / a punch-in that starts on the cut.
"""
import argparse
import json
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HOP = 0.01


def env(x, sr):
    k = int(sr * HOP)
    m = len(x) // k
    return 20 * np.log10(np.sqrt((x[: m * k].reshape(m, k) ** 2).mean(1)) + 1e-9)


def bands(path):
    x, sr = sf.read(path, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    voice = sosfilt(butter(4, [90, 900], "bandpass", fs=sr, output="sos"), x)
    high = sosfilt(butter(4, 2500, "highpass", fs=sr, output="sos"), x)
    return env(voice, sr), env(high, sr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=1e9)
    ap.add_argument("--thr", type=float, default=-24.0, help="speech threshold, dB below loud speech")
    ap.add_argument("--merge", type=float, default=0.15, help="merge voice gaps shorter than this (s)")
    ap.add_argument("--gap", type=float, default=0.30, help="report inner gaps at least this long (s)")
    ap.add_argument("--json")
    a = ap.parse_args()

    v, h = bands(a.wav)
    n = len(v)
    i0, i1 = int(a.t0 / HOP), min(n, int(a.t1 / HOP))
    loud = np.percentile(v[i0:i1], 95)
    thr = loud + a.thr
    hthr = np.percentile(h[i0:i1], 95) - 20  # word-tail floor on the high band

    sp = v > thr
    regs, i = [], i0
    while i < i1:
        if sp[i]:
            j = i
            while j < i1 and sp[j]:
                j += 1
            regs.append([i, j])
            i = j
        else:
            i += 1
    merged = []
    for r in regs:
        if merged and r[0] - merged[-1][1] < a.merge / HOP:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    merged = [r for r in merged if r[1] - r[0] >= 3]  # keep blips >= 30 ms ("It")

    out = []
    for s, e in merged:
        # soft onsets: look back while the voice band is within 10 dB of the threshold
        k = 0
        while k < 25 and s > 0 and (v[max(0, s - 6):s] > thr - 10).any():
            s -= 1
            k += 1
        # word tails (P10): extend while the HIGH band is still up, max 0.3 s
        k = 0
        while k < 30 and e < n - 1 and ((v[e:e + 6] > thr - 10).any() or (h[e:e + 4] > hthr).any()):
            e += 1
            k += 1
        out.append([round(max(a.t0, s * HOP - 0.08), 2), round(min(n * HOP, e * HOP + 0.10), 2)])
    regions = []
    for r in out:
        if regions and r[0] <= regions[-1][1] + 0.14:
            regions[-1][1] = max(regions[-1][1], r[1])
        else:
            regions.append(r)

    # gaps inside regions; a spike under 0.2 s inside a pause is a tap (A8), not speech
    gaps, taps = [], []
    for s, e in regions:
        q0, q1 = int((s + 0.08) / HOP), int((e - 0.08) / HOP)
        quiet = [(v[q] < thr - 6 and h[q] < hthr) for q in range(q0, q1)]
        q = 0
        while q < len(quiet):  # fill short loud runs between quiet runs
            if not quiet[q]:
                r = q
                while r < len(quiet) and not quiet[r]:
                    r += 1
                if r - q <= 20 and q > 0 and r < len(quiet) and quiet[q - 1] and quiet[r]:
                    pk = q0 + q + int(np.argmax(np.maximum(v, h)[q0 + q:q0 + r]))
                    taps.append([round(pk * HOP, 2), round(float(max(v[pk], h[pk])), 1)])
                    for z in range(q, r):
                        quiet[z] = True
                q = r
            else:
                q += 1
        st = None
        for k, qq in enumerate(quiet + [False]):
            if qq and st is None:
                st = k
            if not qq and st is not None:
                if (k - st) * HOP >= a.gap:
                    gaps.append([round((q0 + st) * HOP, 2), round((q0 + k) * HOP, 2)])
                st = None
    # keep only taps that sit inside a reported gap
    taps = [t for t in taps if any(g[0] <= t[0] <= g[1] for g in gaps)]
    # taps (A8) between regions too
    full = np.maximum(v, h)
    inreg = np.zeros(n, bool)
    for s, e in regions:
        inreg[int(s / HOP):int(e / HOP)] = True
    for q in range(max(i0, 2), min(i1, n - 2)):
        if not inreg[q] and full[q] > thr - 4 and full[q] - min(full[q - 2], full[q + 2]) > 15:
            if not taps or abs(q * HOP - taps[-1][0]) > 0.15:
                taps.append([round(q * HOP, 2), round(float(full[q]), 1)])
    taps.sort()

    res = {"loud_db": round(float(loud), 1), "thr_db": round(float(thr), 1),
           "regions": regions, "gaps": gaps, "taps": taps}
    for r in regions:
        print(f"region {r[0]:7.2f}-{r[1]:7.2f}")
    for g in gaps:
        print(f"  gap  {g[0]:7.2f}-{g[1]:7.2f} ({g[1]-g[0]:.2f}s)")
    for t in taps:
        print(f"  TAP  {t[0]:7.2f} ({t[1]} dB) - check A8")
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
