# Cut and subtitle rules (shared)

Plugin-level rules for picking takes, tightening, structuring hooks and body, and writing subtitles, plus the helper code. Moved here from `premiere-script-prompt` (retired) so the editing sub-skills don't depend on it. Read it when a sub-skill points here; it isn't needed for routing or Frame delivery.

Used by: `hp-editor-agent` (steps 1b, 4 and 6). `ugc-edit` has its own UGC tightening and caption rules (`ugc-edit/references/01-stitch.md`, `02-captions.md`) which win on UGC edits; `iteration-editor` can use the timecode helper.

## 1. Pick takes and cut points

For each script row:

- **Find the take.** Start from the Frame.io comment range. If there's no comment, or the comment is only a start point, find the take whose words best match the scripted line, preferring the last complete clean take. Where several takes exist, list the others under "Alternates" with their timecodes.
- **In point:** 3 frames before the first word of the line, but never inside the previous word. Trim slate and pre-roll talk ("three, two, one, action", "okay, so") unless it serves the edit (e.g. "Final question." before the last Q). If the slate ends ≤2 frames before the first word, cut on the first word and flag it ⚠️ to check by ear.
- **Out point:** ~5 frames after the last word ends, never into the next word or crew chatter.
- **Q&A formats:** if the founder speaks the question, keep it unless the user says the text card replaces it, and flag that cutting spoken questions is an easy runtime saving.
- **Ad-libs:** when what was said differs from the ticket's script, use what was said, and note material differences (new claims, dropped lines).
- **Frames:** snap source in/outs to whole source frames. When source and output frame rates differ, each segment's length is floor(out ÷ T) − floor(in ÷ T) frames (T = output frame duration); lay out timeline positions in whole frames from those.
- Frame.io comment ranges are hand-dragged and often start on the slate or end mid-chatter: use them to choose the take, never as final cut points.

## 2. Tighten (default for ads unless the user says otherwise)

Remove, inside each chosen take: **answer intros** ("Okay, I love this question. So", "Well,", "Yeah.", "That's a great question"), **fillers** (um, uh, er), **stutters/repeated words**, and **pauses** over ~0.3 s (closed to ~0.14 s). Keep spoken questions in Q&A formats unless told otherwise. Each removal becomes a jump cut, so a row turns into lettered segments (3a, 3b …).

Word timings alone can't find pauses: transcript engines (whisper, Frame.io) stretch each word's duration over the pause after it, and their start times run 0.1–0.5 s early. So measure the audio on mono 16 kHz WAVs:

1. Build a 10 ms dB envelope (30 ms smoothing). Per take: silence threshold = 5th percentile + 12 dB; speech level = median − 15 dB.
2. **Heads:** first sustained frame above speech level after the previous word, minus 0.06 s, rounded *down* to a source frame. If the previous (dropped) word runs straight into the first kept word with no silence ("Okay how…"), cut on the biggest level jump instead. Never reach back into the previous word.
3. **Pauses:** silences ≥ 0.30 s inside the take → remove [start + 0.07, end − 0.07], but never past a kept word's transcript start time (the guard that stops quiet words like "so", "if", "how", "here" from being cut).
4. **Intros/fillers:** remove from the silence before the dropped words to the silence before the next kept word (± 0.07 s).
5. **Check:** every kept word must overlap a kept segment. Print any lost word and fix it before showing the sheet. Spot-check a few heads against the envelope (speech onset should sit 0–3 frames after the in point).

Untranscribed fillers can't be found this way. Say so in the sheet's checks.

**Two-camera podcasts / interviews:** take each speaker's lines from **their own** camera and audio. Measure the A/B offset once from words both mics picked up (the same word's onset on each camera's audio), record it in the sheet, and use it to map times between cameras.

## 3. Structure: hooks and body

- With hook variations, build **one Body** (all body rows + CTA) and **one sequence per hook**: the hook segments, then the Body. One Body edit updates every hook.
- **Naming (Hambi):** `[Brand]_HM_CM[campaign #]_[Ad Type]_C[concept #]_Hook[#]`, e.g. `PF_HM_CM2_HP_C2_Hook1`; the Body is `…_C[#]_Body`. Single-word brands use the whole name; multi-word brands use the initials (Pore Favor → PF). Campaign, Ad Type and Concept # come from the ticket properties.
- **Format:** 1080×1920 (9:16) unless the ticket says otherwise.
- **Long bodies:** when the body runs far past the format norm, still deliver v1 as the ticket asks, and offer the cheapest tightening (cut spoken questions the text cards repeat, tighter pauses) as an open question for v2.

## 4. Subtitles (SRT, every cut with dialogue)

**Cue rules (Tim's house style, the "default" when the editor doesn't mark "/" breaks):**
- A word's length is its **letter count**: punctuation, apostrophes and digits don't count. **Short** = 1–5 letters; **long** = 6+ letters. Numbers and prices (`£23`, `100`) count as short.
- A cue holds **up to 4 words if every word is short**, and **up to 2 words if any word is long**.
- A cue always ends at a sentence end (`.` `?` `!`) and at a script-row change (new speaker or take). A cue never ends on a weak word (`to`, `of`, `a`, `on`, `the`, `and`, `like`…) when that word fits at the start of the next cue.
- **Text style (C8):** captions follow correct grammar from the script: keep full stops, commas, question and exclamation marks, apostrophes and capitals as the script writes them. Where a line is said word for word from the script, use the script's punctuation and capitals; where the speaker ad-libs, punctuate it the way the script would (sentence case, full stop at the end of a sentence). Don't strip end punctuation from a cue. Use UK spelling unless the client is US. `editing-standards.md` C7/C8 is the authority if anything here differs.
- Punctuation and capitals the transcript gets wrong against the script go in the corrections table like any other word change (`row · so → So,`).
- Apply client notes to the words, e.g. prices in currency format (`23 pounds` → `£23`, `50 to 100 pounds` → `£50 to £100`). A bare number that is a price in context gets the symbol via the corrections table.

**Timing:** each cue starts on its first word's timeline time (snapped down to a frame). It runs to the next cue when the gap is under 0.5 s (no flicker), otherwise to the last word's end + 0.1 s. Minimum 6 frames, no overlaps. Word times come from the transcript, mapped through the segment table: timeline = start_frame × T + (word − in_s), clamped inside the segment.

**Corrections table:** list every word the subtitles change from the transcript, as `row · heard → shown`: mishearings (`room` → `Rome`), dropped words (`working` → `wearing it`), fillers heard as words (`are` → removed), brand capitals (`noted` → `Noted`), punctuation from the script (`work` → `work.`), UK spellings (`favorite` → `favourite`) and price symbols (`100` → `£100`). These feed the helper's `fixes`; the cut sheet shows the table so the user can approve the wording.

**Which files:** `<Body>_Subtitles.srt` holds the Body's cues; `<HookN>_Subtitles.srt` holds **only that hook's own cues**, from 0 to the end of the hook. Body subtitles are never copied into a hook file, so a wording fix in the Body is made once.

**Checks:** run `check()` on every SRT; it must return no violations. Show the first ~12 Body cues and each hook's cues in the sheet as a preview, plus the cue count per sequence.

## 5. Timecode helper

Write this to the scratchpad and import it. It parses SRT/VTT/timestamped TXT/Whisper JSON, converts timecodes (including 29.97/59.94 drop-frame and 23.976), and validates a script table.

```python
import re, json, math, hashlib

def _nominal(fps): return round(fps)

def tc_to_sec(tc, fps):
    """'HH:MM:SS:FF' / 'HH:MM:SS;FF' (drop-frame) / 'HH:MM:SS.mmm' / 'HH:MM:SS,mmm' / 'MM:SS' -> seconds."""
    tc = tc.strip()
    m = re.fullmatch(r'(\d+):(\d{2}):(\d{2})([:;])(\d{2})', tc)
    if m:
        h, mi, s, sep, f = int(m[1]), int(m[2]), int(m[3]), m[4], int(m[5])
        n = _nominal(fps)
        if f >= n: raise ValueError(f'frame {f} >= {n} in {tc}')
        frames = (h*3600 + mi*60 + s)*n + f
        if sep == ';':  # drop-frame
            drop = 2 if n == 30 else 4
            total_min = h*60 + mi
            frames -= drop*(total_min - total_min//10)
        return frames / fps
    m = re.fullmatch(r'(?:(\d+):)?(\d{1,2}):(\d{2})(?:[.,](\d{1,3}))?', tc)
    if m:
        h = int(m[1] or 0); ms = int((m[4] or '0').ljust(3, '0'))
        return h*3600 + int(m[2])*60 + int(m[3]) + ms/1000
    raise ValueError(f'bad timecode: {tc}')

def sec_to_tc(sec, fps, drop=False):
    n = _nominal(fps); frames = int(round(sec*fps))
    if drop and n in (30, 60):
        d = 2 if n == 30 else 4; per10 = n*600 - d*9; per1 = n*60 - d
        tens, rem = divmod(frames, per10)
        frames += d*9*tens + (d*((rem - d)//per1) if rem > d else 0)
    f = frames % n; s = frames//n
    return f'{s//3600:02d}:{s//60%60:02d}:{s%60:02d}{";" if drop else ":"}{f:02d}'

def parse_transcript(path):
    """Returns [{'id','start','end','speaker','text'}] in seconds."""
    raw = open(path, encoding='utf-8-sig').read()
    if path.lower().endswith('.json'):  # Whisper / faster-whisper JSON
        d = json.load(open(path)); segs = d.get('segments', d)
        return [{'id': f'seg{i+1}', 'start': s['start'], 'end': s['end'],
                 'speaker': s.get('speaker'), 'text': s['text'].strip(),
                 'words': s.get('words')} for i, s in enumerate(segs)]
    out = []
    cue = re.compile(r'([\d:.,]+)\s*-->\s*([\d:.,]+)[^\n]*\n(.*?)(?:\n\s*\n|\Z)', re.S)
    for i, m in enumerate(cue.finditer(raw)):  # SRT / VTT
        text = re.sub(r'<[^>]+>', '', m[3]).strip().replace('\n', ' ')
        spk = None
        sm = re.match(r'^(?:\[([^\]]+)\]|([A-Z][\w .]{0,30}):)\s*(.*)$', text)
        if sm and (sm[1] or sm[2]): spk, text = (sm[1] or sm[2]).strip(), sm[3]
        out.append({'id': f'seg{i+1}', 'start': tc_to_sec(m[1], 30), 'end': tc_to_sec(m[2], 30),
                    'speaker': spk, 'text': text})
    if out: return out
    # Timestamped TXT: lines like "[00:01:02] Speaker 1: text" or "00:01:02.500 text"
    stamp = re.compile(r'^\[?(\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?)\]?\s*(?:-\s*)?(?:([^:\n]{1,40}):\s+)?(.*)$')
    for line in raw.splitlines():
        m = stamp.match(line.strip())
        if m and m[3]:
            out.append({'start': tc_to_sec(m[1], 30), 'speaker': m[2], 'text': m[3].strip()})
        elif out and line.strip():
            out[-1]['text'] += ' ' + line.strip()
    for i, s in enumerate(out):
        s['id'] = f'seg{i+1}'
        s['end'] = out[i+1]['start'] if i+1 < len(out) else s['start'] + max(1.0, len(s['text'].split())/2.6)
    return out

def transcript_revision(segments):
    blob = json.dumps([[s['start'], s['end'], s['text']] for s in segments], sort_keys=True)
    return 'sha256:' + hashlib.sha256(blob.encode()).hexdigest()

def parse_md_table(md, header_startswith='| #'):
    lines = [l for l in md.splitlines() if l.strip().startswith('|')]
    start = next(i for i, l in enumerate(lines) if l.strip().startswith(header_startswith))
    hdr = [h.strip() for h in lines[start].strip('|').split('|')]
    rows = []
    for l in lines[start+2:]:
        cells = [c.strip() for c in l.strip().strip('|').split('|')]
        if len(cells) != len(hdr) or not cells[0][:1].isdigit(): break
        rows.append(dict(zip(hdr, cells)))
    return rows

def split_range(r):
    a, b = re.split(r'\s+[–-]\s+', r.strip()); return a, b

def validate(rows, fps, clip_durations, target=None, mode='A'):
    """clip_durations: {source_id_or_name: seconds}. Returns (errors, warnings, runtime)."""
    errs, warns, prev_out = [], [], 0.0
    for r in rows:
        n = r['#']
        if 'Source in – out' in r:  # A-roll template: one source column, picture = audio
            if r.get('Src') in ('—', '-', ''): continue  # nested-sequence rows
            r.setdefault('Audio in – out', r['Source in – out']); r.setdefault('Picture in – out', r['Source in – out'])
            r.setdefault('Audio src', r.get('Src')); r.setdefault('Picture src', r.get('Src'))
        for col, src in (('Audio in – out', r.get('Audio src')), ('Picture in – out', r.get('Picture src'))):
            v = r.get(col, '')
            if '⟨' in v or '⟨' in (src or ''): errs.append(f'Row {n}: {col} not filled'); continue
            try: a, b = map(lambda t: tc_to_sec(t, fps), split_range(v))
            except Exception as e: errs.append(f'Row {n}: {col} {e}'); continue
            if a >= b: errs.append(f'Row {n}: {col} in >= out')
            dur = clip_durations.get(src)
            if dur is None and src not in ('VO',): warns.append(f'Row {n}: source {src} not found in project')
            elif dur is not None and b > dur + 1/fps: errs.append(f'Row {n}: {col} out {v} exceeds clip length')
        try:
            ti, to = map(lambda t: tc_to_sec(t, fps), split_range(r['Timeline in – out']))
            if r.get('Trk', 'V1').startswith('V1'):
                if abs(ti - prev_out) > 0.5/fps:
                    warns.append(f'Row {n}: {"gap" if ti > prev_out else "overlap"} of {abs(ti-prev_out):.2f}s on V1')
                prev_out = to
            ai, ao = map(lambda t: tc_to_sec(t, fps), split_range(r['Audio in – out']))
            pi, po = map(lambda t: tc_to_sec(t, fps), split_range(r['Picture in – out']))
            if mode == 'B' and abs((po-pi) - (ao-ai)) > 0.5/fps:
                warns.append(f'Row {n}: picture {(po-pi):.2f}s vs VO line {(ao-ai):.2f}s')
        except Exception:
            pass
    if target and abs(prev_out - target) > 1:
        warns.append(f'Runtime {prev_out:.1f}s vs target {target:.1f}s')
    return errs, warns, prev_out
```

SRT/VTT timestamps are real milliseconds, so the fps passed while parsing them doesn't matter. Snap every in/out to whole frames before validation and rendering.

## 6. Subtitle helper

Write this to the scratchpad as `subtitles.py` next to the timecode helper. Inputs: the segments for one sequence (`seg`, `clip`, `in_s`, `out_s`, `start_frame`, `row`) and the word-level transcripts per clip (`[[text, offset_ms, dur_ms], …]`; convert whisper output to this shape). When the editor marked "/" breaks, use the helper for word timing and SRT writing only and take cue boundaries from the markers; its 4/2-word chunking applies only to "default".

```python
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

```

Usage:

```python
fixes = {('H1', 'room'): 'Rome', ('24', 'working'): 'wearing it', ('17', '100'): '£100', ('16', 'are'): ''}   # from the corrections table
body = subtitles(body_segs, transcripts, fps, body_len, fixes)   # -> <Body>_Subtitles.srt
hook = subtitles(hook_segs, transcripts, fps, hook_len, fixes)   # -> <HookN>_Subtitles.srt (hook cues only)
assert not check(body) and not check(hook)
open('<Seq>_Subtitles.srt', 'w', encoding='utf-8').write(srt(hook))
```
