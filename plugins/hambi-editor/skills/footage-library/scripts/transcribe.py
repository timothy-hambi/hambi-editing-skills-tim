#!/usr/bin/env python3
"""Transcribe talking clips from their Frame proxies.

  python3 transcribe.py --rows rows.csv --media media.json --out transcripts.json [--ids ...] [--dump tx_dump.txt]

Pulls mono 16 kHz audio with ffmpeg (proxy link, else download link), transcribes with faster-whisper
small.en (int8, CPU), and saves {asset_id: text}. Re-running skips clips already done. Proxy links
expire within hours of the listing. Install once: pip install faster-whisper --break-system-packages
"""
import argparse, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile
from common import read_csv

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True); ap.add_argument("--media", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--ids", nargs="*")
    ap.add_argument("--dump", default="tx_dump.txt"); ap.add_argument("--audio-dir", default="audio")
    a = ap.parse_args()
    os.makedirs(a.audio_dir, exist_ok=True)
    media = json.load(open(a.media))
    rows = read_csv(a.rows)
    rows = [r for r in rows if r["frame_asset_id"] in a.ids] if a.ids else [r for r in rows if r["talking"] == "Yes"]
    done = json.load(open(a.out)) if os.path.exists(a.out) else {}
    todo = [r for r in rows if r["frame_asset_id"] not in done]

    def pull(r):
        m = media.get(r["frame_asset_id"]) or {}
        url = m.get("proxy_url") or m.get("download_url")
        wav = os.path.join(a.audio_dir, r["frame_asset_id"] + ".wav")
        if url and not os.path.exists(wav):
            subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", url, "-vn", "-ac", "1",
                            "-ar", "16000", wav])
        return r, wav if os.path.exists(wav) else None
    with ThreadPoolExecutor(6) as ex:
        pulled = list(ex.map(pull, todo))
    from faster_whisper import WhisperModel
    model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 2)
    for r, wav in pulled:
        if not wav:
            print("no audio:", r["frame_asset_id"], r["file_name"]); continue
        _, audio = wavfile.read(wav)
        segs, _ = model.transcribe(audio.astype(np.float32) / 32768.0, vad_filter=True, beam_size=1)
        done[r["frame_asset_id"]] = " ".join(s.text.strip() for s in segs)
        json.dump(done, open(a.out, "w"))
    with open(a.dump, "w", encoding="utf-8") as f:
        for r in rows:
            t = done.get(r["frame_asset_id"], "")
            f.write(f"{r['frame_asset_id']} | {r['folder_path'].split(' > ', 3)[-1]} | {r['file_name']} | "
                    f"{r['score']} | {r['frame_notes']}\n{t or '(NO SPEECH)'}\n\n")
    silent = [r["file_name"] for r in rows if not done.get(r["frame_asset_id"], "").strip()]
    print(f"{len(done)} transcripts in {a.out}; readable dump in {a.dump}")
    if silent:
        print(f"No speech in {len(silent)}: check the frames (music + on-screen text?) and set talking = No:",
              ", ".join(silent))

if __name__ == "__main__":
    main()
