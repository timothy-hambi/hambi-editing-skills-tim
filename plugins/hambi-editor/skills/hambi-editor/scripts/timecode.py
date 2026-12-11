"""Timecode helpers for the hambi-editor plugin (moved out of references/cut-and-subtitles.md).

tc_to_sec / sec_to_tc: timecodes incl. 29.97/59.94 drop-frame and 23.976.
parse_transcript: SRT, VTT, timestamped TXT or Whisper JSON -> segments.
parse_md_table, split_range, validate: check a cut-sheet table against clip lengths.

Use: sys.path.insert(0, "<plugin>/skills/hambi-editor/scripts"); from timecode import *
"""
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
