"""Subtitle helpers for the hambi-editor plugin (moved out of references/cut-and-subtitles.md).

subtitles(segs, transcripts, fps, seq_end, fixes) -> [(start_s, end_s, text)] for one sequence,
using the house "default" cue rule (cut-and-subtitles.md section 4). srt(cues) writes SRT text;
check(cues) returns rule violations (must be empty). When the editor marked "/" breaks, use
timeline_words / timed / srt for timing and writing only, with cue boundaries from the markers.

Inputs: segs = [{seg, clip, in_s, out_s, start_frame, row}]; transcripts = {clip: [[text, offset_ms, dur_ms], ...]}.

Example:
    fixes = {("H1", "room"): "Rome", ("17", "100"): "£100", ("16", "are"): ""}   # corrections table
    body = subtitles(body_segs, transcripts, fps, body_len, fixes)
    assert not check(body)
    open("Body_Subtitles.srt", "w", encoding="utf-8").write(srt(body))
"""
import re

LONG = 6          # letters; a word with >= LONG letters is "long"
MAX_SHORT = 4     # max words per cue when every word is short (<= 5 letters)
MAX_LONG = 2      # max words per cue when any word is long (>= 6 letters)
GAP_HOLD = 0.5    # s; hold a cue until the next one if the gap is shorter than this
TAIL = 0.10       # s; after the last word when the next cue is far away
MIN_DUR = 0.24    # s; shortest cue

def letters(w):
    return sum(ch.isalpha() for ch in w)

def is_long(w):
    return letters(w) >= LONG

def clean(tok):
    """Bare word for matching (numbers, units, weak words): no punctuation.
    Caption text itself keeps its punctuation (C8); never use clean() for display."""
    return re.sub(r'^[^\w£$€]+|[^\w%]+$', '', tok)

def trail(tok):
    """Trailing punctuation of a token ('pounds.' -> '.'), carried onto merged words."""
    m = re.search(r'[^\w%]+$', tok)
    return m.group(0) if m else ''

def currency(words, symbol='£', unit=r'pounds?'):
    """Merge 'N pounds' -> '£N' and 'N to/or M pounds' -> '£N to/or £M'.
    words: list of dicts with 'text','start','end'. Returns a new list."""
    out, i = [], 0
    num = re.compile(r'^\d+([.,]\d+)?$')
    while i < len(words):
        w = words[i]; t = clean(w['text'])
        nxt = lambda k: clean(words[i+k]['text']).lower() if i+k < len(words) else ''
        if num.match(t) and re.fullmatch(unit, nxt(1)):
            out.append({**w, 'text': symbol + t + trail(words[i+1]['text']), 'end': words[i+1]['end'], 'eos': words[i+1].get('eos')}); i += 2; continue
        if num.match(t) and nxt(1) in ('to', 'or', '-') and num.match(nxt(2)) and re.fullmatch(unit, nxt(3)):
            out.append({**w, 'text': symbol + t})
            out.append({**words[i+1], 'text': nxt(1)})
            out.append({**words[i+2], 'text': symbol + nxt(2) + trail(words[i+3]['text']), 'end': words[i+3]['end'], 'eos': words[i+3].get('eos')})
            i += 4; continue
        out.append(w); i += 1
    return out

def timeline_words(segs, transcripts, fps, fixes=None):
    """segs: ordered segments of ONE sequence, each {'clip','in_s','out_s','start_frame','row'}.
    transcripts: {clip: [[text, offset_ms, dur_ms], ...]} word-level (punctuation tokens allowed).
    fixes: {(row, heard_text): correct_text}. The value may be several words ('wearing it'),
    which share the heard word's time, so dropped words can be put back; '' drops the word.
    Returns kept words with timeline seconds, in order."""
    T = 1.0 / fps; fixes = fixes or {}; out = []
    words = {}
    for clip, toks in transcripts.items():
        ws = []
        for txt, off, dur in toks:
            if txt.strip() in ('.', ',', '?', '!', ';', ':'):
                if ws:
                    if txt in '?!': ws[-1]['p'] = txt
                    if txt in '.?!': ws[-1]['eos'] = True
                continue
            ws.append({'text': txt, 'a': off / 1000, 'b': (off + dur) / 1000})
        words[clip] = ws
    for s in segs:
        t0 = s['start_frame'] * T
        for w in words[s['clip']]:
            if not (s['in_s'] - 0.05 <= w['a'] < s['out_s']): continue
            a = max(w['a'], s['in_s']); b = min(w['b'], s['out_s'])
            parts = fixes.get((s['row'], w['text']), w['text']).split()
            if not parts:                      # an empty fix drops the word
                if w.get('eos') and out and out[-1]['row'] == s['row']: out[-1]['eos'] = True
                continue
            step = (b - a) / len(parts)
            for k, p in enumerate(parts):
                last = k == len(parts) - 1
                out.append({'text': p + (w.get('p', '') if last else ''),
                            'start': t0 + a + k * step - s['in_s'], 'end': t0 + a + (k + 1) * step - s['in_s'],
                            'row': s['row'], 'eos': w.get('eos') and last})
    # capitalise the first word of each row and of each sentence
    for i, w in enumerate(out):
        if i == 0 or out[i-1]['row'] != w['row'] or out[i-1].get('eos'):
            w['text'] = w['text'][:1].upper() + w['text'][1:]
    return out

WEAK = {'a', 'an', 'the', 'to', 'of', 'on', 'or', 'and', 'is', 'my', 'your', 'for', 'in', 'at', 'so', 'but', 'like'}

def _limit(ws):
    return MAX_LONG if any(is_long(x['text']) for x in ws) else MAX_SHORT

def chunk(words):
    """Greedy cues: up to 4 words, or up to 2 if any word in the cue has 6+ letters.
    A cue always ends at a sentence end or a script-row change, and never ends on a
    weak word (to, of, a, on...) when that word fits at the start of the next cue."""
    cues, cur = [], []
    for w in words:
        if cur:
            cand = cur + [w]
            if len(cand) > _limit(cand) or cur[-1]['row'] != w['row'] or cur[-1].get('eos'):
                cues.append(cur); cur = []
        cur.append(w)
    if cur: cues.append(cur)
    for i in range(len(cues) - 1):
        c, n = cues[i], cues[i+1]
        if len(c) > 1 and clean(c[-1]['text']).lower() in WEAK and c[-1]['row'] == n[0]['row'] \
                and not c[-1].get('eos') and len(n) + 1 <= _limit([c[-1]] + n):
            n.insert(0, c.pop())
    return cues

def timed(cues, fps, seq_end):
    T = 1.0 / fps
    snap_dn = lambda x: int(x / T + 1e-6) * T
    snap_up = lambda x: -int(-x / T + 1e-6) * T
    out = []
    for i, c in enumerate(cues):
        a = snap_dn(c[0]['start'])
        nxt = snap_dn(cues[i+1][0]['start']) if i + 1 < len(cues) else seq_end
        b = snap_up(c[-1]['end'])
        b = nxt if nxt - b < GAP_HOLD else min(snap_up(b + TAIL), nxt)
        if b - a < MIN_DUR: b = min(snap_up(a + MIN_DUR), nxt)
        if out and a < out[-1][1]: a = out[-1][1]
        out.append((a, max(b, a + T), ' '.join(w['text'] for w in c)))   # punctuation kept (C8)
    return out

def srt(cues):
    def ts(s):
        ms = round(s * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); sec, ms = divmod(ms, 1000)
        return f'{h:02d}:{m:02d}:{sec:02d},{ms:03d}'
    return '\n'.join(f'{i}\n{ts(a)} --> {ts(b)}\n{t}\n' for i, (a, b, t) in enumerate(cues, 1))

def check(cues):
    """Returns rule violations (should be empty)."""
    bad = []
    for a, b, t in cues:
        ws = t.split()
        lim = MAX_LONG if any(is_long(w) for w in ws) else MAX_SHORT
        if len(ws) > lim: bad.append(f'{a:.2f}: "{t}" has {len(ws)} words (max {lim})')
        if b <= a: bad.append(f'{a:.2f}: zero length')
    for (a1, b1, _), (a2, _, _) in zip(cues, cues[1:]):
        if a2 < b1 - 1e-6: bad.append(f'{a2:.2f}: overlaps previous cue')
    return bad

def subtitles(segs, transcripts, fps, seq_end, fixes=None, currency_symbol='£', offset_frames=0):
    """One sequence -> list of (start_s, end_s, text). offset_frames shifts segs (rarely needed)."""
    segs = [{**s, 'start_frame': s['start_frame'] + offset_frames} for s in segs]
    w = timeline_words(segs, transcripts, fps, fixes)
    if currency_symbol: w = currency(w, currency_symbol)
    return timed(chunk(w), fps, seq_end)

