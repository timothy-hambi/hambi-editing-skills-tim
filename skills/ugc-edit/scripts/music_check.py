#!/usr/bin/env python3
"""Check whether raw creator files already carry a music bed.

Usage: python3 music_check.py asr.json clip1.wav [clip2.wav ...]

asr.json: {"<wav basename without .wav>": [{"start": s, "end": e, "word": w}, ...], ...}
(the faster-whisper word list per clip; a clip missing from asr.json is treated as no speech).
WAVs: the mono 16 kHz proxies made for transcription.

For each clip it measures the audio in the gaps between words (pauses >= 0.35 s, plus
any no-speech stretch). Room tone is quiet and noise-like; a music bed is louder,
steadier and tonal (low spectral flatness). Prints one JSON line per clip and an
overall verdict: "music", "no_music" or "unsure". It is a heuristic: on "unsure",
or when the ticket and the verdict disagree, ask the user rather than guessing.
"""
import json
import os
import sys
import wave

import numpy as np

SR = 16000


def load(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() > 1:
            x = x.reshape(-1, w.getnchannels()).mean(axis=1)
        return x, w.getframerate()


def gaps(words, dur, min_gap=0.35):
    out, t = [], 0.0
    for w in sorted(words, key=lambda w: w["start"]):
        if w["start"] - t >= min_gap:
            out.append((t + 0.05, w["start"] - 0.05))
        t = max(t, w["end"])
    if dur - t >= min_gap:
        out.append((t + 0.05, dur))
    return out


def analyse(x, sr, spans):
    frames = []
    n = 1024
    for s, e in spans:
        seg = x[int(s * sr):int(e * sr)]
        for i in range(0, len(seg) - n, n // 2):
            frames.append(seg[i:i + n])
    if len(frames) < 8:
        return None
    F = np.stack(frames) * np.hanning(n)
    rms = np.sqrt((F ** 2).mean(axis=1)) + 1e-9
    db = 20 * np.log10(rms)
    mag = np.abs(np.fft.rfft(F, axis=1)) + 1e-9
    flat = np.exp(np.log(mag).mean(axis=1)) / mag.mean(axis=1)
    loud = db > -55
    return {
        "gap_sec": round(len(frames) * n / 2 / sr, 1),
        "gap_level_db": round(float(np.median(db)), 1),
        "gap_level_spread_db": round(float(np.percentile(db, 90) - np.percentile(db, 10)), 1),
        "flatness": round(float(np.median(flat[loud])) if loud.any() else 1.0, 3),
    }


def verdict(m):
    if m is None:
        return "unsure"
    if m["gap_level_db"] < -50:
        return "no_music"
    if m["gap_level_db"] > -42 and m["flatness"] < 0.25 and m["gap_level_spread_db"] < 15:
        return "music"
    if m["gap_level_db"] < -46 or m["flatness"] > 0.4:
        return "no_music"
    return "unsure"


def main():
    asr = json.load(open(sys.argv[1]))
    votes = []
    for path in sys.argv[2:]:
        key = os.path.splitext(os.path.basename(path))[0]
        x, sr = load(path)
        dur = len(x) / sr
        words = asr.get(key, [])
        m = analyse(x, sr, gaps(words, dur))
        v = verdict(m)
        votes.append(v)
        print(json.dumps({"clip": key, "dur": round(dur, 1), "words": len(words), **(m or {}), "verdict": v}))
    if "music" in votes and "no_music" not in votes:
        overall = "music"
    elif votes and all(v == "no_music" for v in votes):
        overall = "no_music"
    else:
        overall = "unsure" if "music" in votes or "unsure" in votes else "no_music"
    print(json.dumps({"overall": overall}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
