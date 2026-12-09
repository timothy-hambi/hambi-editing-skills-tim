#!/usr/bin/env python3
"""Set a music bed's gain so it sits a fixed number of dB under the dialogue.

Measures both sides the same way (EBU R128 integrated loudness, pre-master),
so the gap holds after the final loudness pass. The sidechain's gain reduction
depends only on the dialogue key, so the bed's loudness moves 1:1 with the
track gain: one measurement solves it, a second verifies it.

  python3 scripts/music_level.py --dialogue work/dlg_H1.wav --music music/track.mp3 \
      [--gap 20] [--duration 71.3] [--fade-out 1.0] [--json work/music_level.json]

--dialogue  the hook's dialogue only, before any music or master loudness
            (concat the rendered pieces' audio, or render once without music)
--gap       dB the bed sits under the VO (house default 20)
Prints the track gain for spec.json music.track_db and the measured result.
"""
import argparse, json, re, subprocess, sys

DUCK = "sidechaincompress=threshold=0.05:ratio=3:attack=30:release=500"


def lufs(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + args + ["-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    v = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    if not v:
        sys.exit("could not measure loudness:\n" + r.stderr[-800:])
    return float(v[-1])


def bed(dlg, music, gain, dur, fade_out, out):
    fc = (f"[0:a]aresample=48000[key];"
          f"[1:a]aresample=48000,atrim=0:{dur:.3f},volume={gain:.2f}dB,afade=t=in:d=0.3,"
          f"afade=t=out:st={max(0, dur - fade_out):.3f}:d={fade_out}[b];[b][key]{DUCK}[o]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dlg, "-i", music, "-filter_complex", fc,
                    "-map", "[o]", out], check=True)
    return lufs(["-i", out])


ap = argparse.ArgumentParser()
ap.add_argument("--dialogue", required=True); ap.add_argument("--music", required=True)
ap.add_argument("--gap", type=float, default=20.0); ap.add_argument("--duration", type=float)
ap.add_argument("--fade-out", type=float, default=1.0); ap.add_argument("--json")
a = ap.parse_args()
dur = a.duration or float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", a.dialogue], capture_output=True, text=True).stdout)
d = lufs(["-i", a.dialogue])
b0 = bed(a.dialogue, a.music, 0.0, dur, a.fade_out, "/tmp/_bed0.wav")
gain = round(d - a.gap - b0, 1)
b1 = bed(a.dialogue, a.music, gain, dur, a.fade_out, "/tmp/_bed1.wav")
res = {"track_db": gain, "dialogue_lufs": d, "bed_lufs": b1, "gap_db": round(d - b1, 1),
       "target_gap_db": a.gap, "duck": DUCK, "pass": abs((d - b1) - a.gap) <= 1.0}
print(json.dumps(res, indent=1))
if a.json:
    json.dump(res, open(a.json, "w"), indent=1)
sys.exit(0 if res["pass"] else 1)
