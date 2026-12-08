#!/usr/bin/env python3
"""Check whether two hook files share the same body take (ugc-edit category 1, step 2).

Creators often deliver "Hook 1.mp4", "Hook 2.mp4" … where each file is a different hook
glued onto ONE recording of the body. If so, every hook should use the same body take
(cut from its own file, at its own offset), and the cut sheet should say so. RC C4: the two
files matched with r = 0.998 at an offset of 2.62 s.

Usage:
  python3 shared_take.py a.wav b.wav [--probe 13 25] [--search 0 10]

Takes a probe window from a.wav (seconds, inside the body) and slides it across b.wav
looking for the best normalised correlation. Prints the offset (b = a + offset), the
correlation, and a second check near the end of the file. r >= 0.95 at both checks means
same take. Offsets are rarely whole frames; cut each hook from its own file rather than
reusing one file's frame numbers on the other.
"""
import argparse
import sys

import numpy as np
import soundfile as sf


def load(p):
    x, sr = sf.read(p, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    return x, sr


def corr(a, b):
    d = np.sqrt(np.dot(a, a) * np.dot(b, b))
    return float(np.dot(a, b) / d) if d else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--probe", nargs=2, type=float, default=[13, 25])
    ap.add_argument("--search", nargs=2, type=float, default=[-10, 10])
    a = ap.parse_args()
    x, sr = load(a.a)
    y, sr2 = load(a.b)
    assert sr == sr2, "resample both to the same rate first"
    p0, p1 = a.probe
    seg = x[int(p0 * sr):int(p1 * sr)]
    # coarse search on a 200 Hz envelope, then fine on samples
    step = sr // 200
    def envl(z):
        m = len(z) // step
        return np.abs(z[: m * step]).reshape(m, step).mean(1)
    es, ey = envl(seg), envl(y)
    best = (-1, 0)
    for o in range(int(a.search[0] * 200), int(a.search[1] * 200)):
        k = int(p0 * 200) + o
        if k < 0 or k + len(es) > len(ey):
            continue
        c = corr(es - es.mean(), ey[k:k + len(es)] - ey[k:k + len(es)].mean())
        if c > best[0]:
            best = (c, o / 200)
    off = best[1]
    fine = (-1, off)
    for d in np.arange(-0.01, 0.01, 1 / sr * 4):
        k = int((p0 + off + d) * sr)
        if 0 <= k and k + len(seg) <= len(y):
            c = corr(seg, y[k:k + len(seg)])
            if c > fine[0]:
                fine = (c, off + d)
    off = fine[1]
    # second check near the end
    q1 = len(x) / sr - 1.5
    q0 = max(p1, q1 - 9)
    s2 = x[int(q0 * sr):int(q1 * sr)]
    k = int((q0 + off) * sr)
    c2 = corr(s2, y[k:k + len(s2)]) if 0 <= k and k + len(s2) <= len(y) else 0.0
    same = fine[0] >= 0.95 and c2 >= 0.95
    print(f"offset: b = a + {off:.3f} s ({off * 30:.2f} frames at 30 fps)")
    print(f"correlation: probe {fine[0]:.3f}, end check {c2:.3f}")
    print("SAME TAKE: cut every hook's body from its own file at its own offset" if same
          else "DIFFERENT TAKES: pick the body take per line as usual")
    return 0


if __name__ == "__main__":
    sys.exit(main())
