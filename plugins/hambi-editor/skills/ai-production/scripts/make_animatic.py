#!/usr/bin/env python3
"""Join generated clips into one small review reel that plays in the chat, with each shot's ID burned in.

  python make_animatic.py --clip "Source Assets/Body/Zima_C13_B01_v001.mp4" --label "B01 · kling4_0 · v001" \
                          --clip "..." --label "..." --out "Agent/review/Zima_C13_Video_Review_v001.mp4" \
                          [--audio "Source Audio/VO.wav"] [--keep-clip-audio]

Every clip is fitted to 720x1280 without stretching (letterboxed if its shape differs), set to 30 fps,
labelled top-left and joined in the order given. By default the reel carries the clips' own sound;
--audio lays the supplied VO or song under the whole reel instead (a rough timing check, not the edit).
This is a review aid only. The edit itself is made by hp-editor-agent from the original clips.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")


def has_audio(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    return bool(r.stdout.strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clip", action="append", required=True)
    ap.add_argument("--label", action="append", default=[])
    ap.add_argument("--out", required=True)
    ap.add_argument("--audio")
    a = ap.parse_args()
    labels = a.label + [Path(c).stem for c in a.clip[len(a.label):]]
    font = f":fontfile={FONT}" if Path(FONT).exists() else ""
    tmp = Path(tempfile.mkdtemp())
    parts = []
    for i, (c, lab) in enumerate(zip(a.clip, labels)):
        o = tmp / f"p{i:03d}.mp4"
        vf = (f"scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,fps=30,"
              f"drawtext=text='{esc(lab)}'{font}:x=24:y=24:fontsize=30:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=10")
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", c]
        if not has_audio(c):
            cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest"]
        cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k", str(o)]
        subprocess.run(cmd, check=True)
        parts.append(o)
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    joined = tmp / "joined.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(joined)], check=True)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if a.audio:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(joined), "-i", a.audio, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
                        str(out)], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(joined), "-c", "copy", "-movflags", "+faststart",
                        str(out)], check=True)
    print(f"Saved {out} ({len(parts)} clips)")


if __name__ == "__main__":
    sys.exit(main())
