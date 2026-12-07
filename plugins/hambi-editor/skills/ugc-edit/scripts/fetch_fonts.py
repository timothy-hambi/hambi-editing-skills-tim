#!/usr/bin/env python3
"""Download TikTok Sans from jsDelivr (@fontsource/tiktok-sans) and convert to TTF.

Usage: python3 fetch_fonts.py <out_dir> [--weights 600 900]

Writes <out_dir>/TikTokSans-<weight>.ttf and prints the font family name that
libass/FFmpeg should use. GitHub raw URLs are blocked in the workspace, so
jsDelivr is the source. Needs fontTools + brotli
(pip install fonttools brotli --break-system-packages).
"""
import argparse
import io
import os
import sys
import urllib.request

from fontTools.ttLib import TTFont

URL = "https://cdn.jsdelivr.net/npm/@fontsource/tiktok-sans/files/tiktok-sans-{subset}-{w}-normal.woff2"
SUBSETS = ["latin", "latin-ext"]


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out_dir")
    ap.add_argument("--weights", nargs="+", default=["600"])
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    for w in a.weights:
        # The latin subset covers A-Z, digits, punctuation and Latin-1 (incl. £, é).
        data = fetch(URL.format(subset="latin", w=w))
        f = TTFont(io.BytesIO(data))
        f.flavor = None
        out = os.path.join(a.out_dir, f"TikTokSans-{w}.ttf")
        f.save(out)
        fam = f["name"].getDebugName(1)
        missing = [c for c in "£€%&?!'’“”—–★" if ord(c) not in f.getBestCmap()]
        print(f"{out}\tfamily={fam}\tmissing_glyphs={''.join(missing) or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
