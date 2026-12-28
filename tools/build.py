"""Build a translated ROM. python -X utf8 tools/build.py [en|es] [out.gbc]"""
import sys, os, re, glob, hashlib
ARGS = sys.argv[1:] if __name__ == '__main__' else []
if ARGS and ARGS[0] in ('en', 'es'): os.environ['GOEMON_LANG'] = ARGS.pop(0)      # read by mkfont
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from script import rom as ROM, off, msgs, walk, ROOT, NMSG
from gbasm import asm
import mkfont
CODE, WIDTH = mkfont.CODE, mkfont.WIDTH
SHA1 = 'fc44dd6ac4a91ab32dc7096a364406433b48b7d8'
BANKS = [0x3c, 0x3d, 0x3e]            # script banks (empty in the original); 3f = graphics/code
TOK = re.compile(r'\{[^}]*\}|<[0-9a-f]{2}\.[0-9a-f]{2}>|\||\^|\n|.', re.S)

LANG = mkfont.LANG
# output file: title (language) (version); plain ASCII so flash carts and emulators can show it
NAME = {'en': 'Ganbare Goemon - Galaxy Knight Dynamites Appears!! (Eng) (v1.0-rc5)',
        'es': 'Ganbare Goemon - El Caballero Galactico Dynamites Aparece! (Esp) (v1.0-rc5)'}[LANG]
def load():
    """Messages of the language; what it does not define (number layouts, proper names) comes from the English files."""
    out = load_lang('en')
    if LANG != 'en':
        new = load_lang(LANG); assert set(new) <= set(out)
        for i in range(39, 62):                     # same place names as 16-38, in another window
            new.setdefault(i, '{clr}' + new[i - 23].split('ff}', 1)[1].replace('{pause}', ''))
        same = [i for i in out if i not in new and re.search('[A-Za-z]{3}', re.sub(r'\{[^}]*\}', '', out[i])) and i not in (0, 1, 2, 5) and not 147 <= i <= 160]
        if same: print('WARN still English:', same)
        out.update(new)
    return out
def load_lang(lang):
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'text', lang + '_*.txt'))):
        cur = None
        for line in open(f, encoding='utf8').read().split('\n'):
            m = re.match(r'^@([\d,-]+)$', line)
            if m: cur = int(m[1]); assert cur not in out, cur; out[cur] = []
            elif line.startswith('//'): continue
            elif cur is not None: out[cur].append(line)
    return {k: '\n'.join(v).rstrip('\n') for k, v in out.items()}

class Err(Exception): pass
# text box geometry: (cells per line, lines, tiles per page)
BOX = {'talk': (17, 3, 47), 'title': (17, 1, 47), 'battle': (13, 2, 47), 'battlew': (17, 2, 47), 'shop': (17, 2, 47), 'gallery': (16, 32, 999), 'free': (32, 32, 999)}
def box_for(i, args=None):
    if args:
        if args[0] == 1: return 'title'
        if args[0] in (2, 4) and len(args) >= 3 and args[1] == 5: return 'battle' if args[2] in (1, 2, 3) else 'battlew'
        if args[0] == 2: return 'title'
    if 39 <= i <= 61: return 'title'
    if i == 132: return 'gallery'
    if 131 <= i <= 294: return 'free'
    if 76 <= i <= 93 or 295 <= i <= 473: return 'shop'
    return 'talk'

def tokens(s): return TOK.findall(s)
def expand(s):
    out = []
    for t in tokens(s):
        if t == '|': out += ['{wait}', '{clr}']
        elif t == '^': out += ['{T90}', '{clr}']
        elif t[0] == '<' and len(t) == 7: out.append('{bc %s %s}' % (t[1:3], t[4:6]))
        else: out.append(t)
    # inside a {choice}: one cell for the cursor after each option jump, a gap before the next one
    res = []; ch = 0
    for t in out:
        if t.startswith('{choice'): ch = 1
        elif ch and (t.startswith('{goto') or t == '{choose}'):
            if ch == 2 and res[-1] != '\n': res.append('{cell}')
            res.append(t); ch = 2
            if t == '{choose}': ch = 0
            else: res.append('{cell}')
            continue
        res.append(t)
    return res

def layout(i, s, warn):
    """word wrap + paginate; returns token list with '\\n' as real line breaks and centring resolved"""
    toks = expand(s); out = []; box = box_for(i); W, H, T = BOX[box]
    line = 0; x = 0; used = 0; k = 0; red = False; maxl = 0
    stats = {}
    def newline(auto=False):
        nonlocal line, x, used
        used += -(-x // 8); x = 0; line += 1
        if line >= H:
            if auto and box in ('talk', 'shop', 'battle', 'battlew'):
                out.extend(['{AUTO}']); line = 0; used = 0; return
            warn.append(f'#{i}: more than {H} lines ({box})')
        out.append('\n')
    def page():
        nonlocal line, x, used
        used += -(-x // 8)
        if used > T: warn.append(f'#{i}: page uses {used} tiles > {T}')
        line = x = used = 0
    while k < len(toks):
        t = toks[k]
        if t == '\n':
            # a newline directly before a page clear, tag-only tail or the end does nothing
            j = k + 1
            while j < len(toks) and re.match(r'\{(bc|bb|wait|setf|T|var|hold)', toks[j]): j += 1
            if j >= len(toks) or toks[j] in ('{clr}', '{end}') or re.match(r'\{(win|goto|choice)', toks[j]) and toks[k-1] == '{wait}':
                k += 1; continue
            newline(); k += 1; continue
        if t == '{c}':
            j = k + 1; w = 0
            while j < len(toks) and toks[j] not in ('\n', '{wait}', '{clr}', '{T90}', '{T60}', '{end}', '{hold}', '{pause}'):
                if len(toks[j]) == 1: w += WIDTH[toks[j]]
                j += 1
            pad = max(0, (W * 8 - (w - 1)) // 2)
            cells, px = divmod(pad, 8)
            if cells == 1: out.append('{cell}')
            elif cells: out.append('{cells %d}' % cells)
            out += ['\x01'] * (px % 3) + [' '] * (px // 3); used += -(-0 // 8); x = 0
            if x + px + w > W * 8: warn.append(f'#{i}: centred line too wide {w}')
            x = px; k += 1; out.append(None); continue
        if t == '{r}':
            j = k + 1; w = 0
            while j < len(toks) and toks[j] not in ('\n', '{end}'):
                if len(toks[j]) == 1: w += WIDTH[toks[j]]
                j += 1
            pad = W * 8 - w - x
            if pad < 4: warn.append(f'#{i}: right-aligned text collides ({pad}px)')
            else: out += ['\x01'] * (pad % 3) + [' '] * (pad // 3)
            x += pad; k += 1; continue
        if t[0] == '{':
            if t.startswith('{win'):
                a = [int(v, 16) for v in t[1:-1].split()[1:]]
                if a[0] not in (0, 0xff): page(); box = box_for(i, a); W, H, T = BOX[box]
            elif t == '{clr}': page()
            elif t in ('{cell}',) or t.startswith('{cells'):
                n = 1 if t == '{cell}' else int(t[1:-1].split()[1])
                used += -(-x // 8); x = (-(-x // 8) + n) * 8; used -= x // 8   # blank cells cost no tiles
                if x > W * 8: warn.append(f'#{i}: cell advance past box')
            out.append(t); k += 1; continue
        # a word: chars (and zero-width tags) up to a space
        if t == ' ':
            out.append(t); x += WIDTH[t]; k += 1; continue
        j = k; w = 0
        while j < len(toks) and toks[j] not in (' ', '\n', '{wait}', '{clr}') and not re.match(r'\{(T|win|end|goto|choice|choose|cell|c\}|r\})', toks[j]):
            if len(toks[j]) == 1:
                if toks[j] not in WIDTH: raise Err(f'#{i}: no glyph {toks[j]!r}')
                w += WIDTH[toks[j]]
            j += 1
        # the wait arrow sits on the last cell of the bottom line
        room = W * 8 - (8 if line == H - 1 and box in ('talk', 'shop', 'battle', 'battlew') else 0)
        if x + w > room and x and out[-1:] != ['\n']:
            while out and out[-1] == ' ': out.pop(); x -= 3
            newline(auto=True)
        if w > W * 8: warn.append(f'#{i}: word too wide')
        out += toks[k:j]; x += w; k = j
    page()
    out = [t for t in out if t is not None]
    # no single leftover word on a page of its own: take the last line of the page before along
    for q in [q for q, t in enumerate(out) if t == '{AUTO}'][::-1]:
        e = q + 1
        while e < len(out) and out[e] not in ('\n', '{wait}', '{clr}', '{end}', '{AUTO}', '{hold}') and not re.match(r'\{(T\d|goto|choice)', out[e]): e += 1
        w = sum(WIDTH[c] for c in out[q + 1:e] if len(c) == 1); b = q - 1
        while b >= 0 and out[b] != '\n' and out[b] not in ('{clr}', '{AUTO}'): b -= 1
        if w < 60 and out[e:e + 1] != ['\n'] and b >= 0 and out[b] == '\n': out[b:b + 1], out[q] = ['{AUTO}'], '\n'
    out = [u for t in out for u in (['{wait}', '{clr}'] if t == '{AUTO}' else [t])]; n = 0
    for q, t in enumerate(out):
        if len(t) == 1 and t != '\x01': n += 1
        elif t == '{clr}': n = 0
        elif t in ('{T90}', '{T60}'): out[q] = '{T%d}' % max(int(t[2:4]), min(200, 40 + 2 * n))
    return out

SIMPLE = {'end': 0, 'clr': 1, 'noskip': 2, 'wait': 3, 'hold': 4, 'blink<': 5, 'blink>': 6, 'skipok': 9, 'dA': 10, 'dB': 11, 'c0C': 12, 'c0D': 13, 'nl1': 14, 'pause': 15, 'cell': 0x20, 'choose': 0xbf}
def encode(toks):
    """-> bytes, [(pos, msg id)] fixups"""
    b = bytearray(); fx = []
    w = lambda v: (v & 255, v >> 8)
    def tgt(a): fx.append((len(b), int(a[1:]))); b.extend(b'\0\0')
    for t in toks:
        if t == '\n': b.append(7); continue
        if len(t) == 1: b.append(CODE[t]); continue
        p = t[1:-1].split(); n = p[0]
        if n == 'choose': b += b'\xbf\0'   # the end code after a choice is where B goes: without it B runs on into the next message
        if n in SIMPLE: b.append(SIMPLE[n])
        elif re.match(r'T\d+$', n): b += bytes.fromhex('ba8495d0') + bytes([int(n[1:]), 0, 0xbb, 1])
        elif n == 'cells':
            v = int(p[1])
            while v:
                m = min(v, 17); m -= (v - m == 1); b.append(0xbe + m); v -= m
        elif n == 'numcell': b += bytes([0x10, CODE['\x01'], CODE[' '], CODE[' '], CODE['\x01'], CODE['\x01'], 0x20])   # 3 digits padded to 3 whole cells; the 4th holds a ready-drawn colon
        elif n.startswith('num'): b.append(int(n[3:], 16))
        elif n.startswith('='): b.append(0xd0 + int(n[1:]))
        elif n in ('goto',): b.append(0xb5); tgt(p[1])
        elif n in ('ifset', 'ifclr'): b += bytes([0xaf if n == 'ifset' else 0xb1, *w(int(p[1], 16))]); tgt(p[2])
        elif n == 'if':
            op = int(p[1], 16); b += bytes([0xb3, op, *w(int(p[2], 16))])
            if p[3] != '-': v = int(p[3], 16); b += bytes(w(v)) if op & 0x80 else bytes([v])
            tgt(p[4])
        elif n == 'var':
            op = int(p[1], 16); b += bytes([0xba, op, *w(int(p[2], 16))])
            if p[3] != '-': v = int(p[3], 16); b += bytes(w(v)) if op & 0x80 else bytes([v])
        elif n in ('setf', 'clrf', 'xorf'): b += bytes([{'setf': 0xb7, 'clrf': 0xb8, 'xorf': 0xb9}[n], *w(int(p[1], 16))])
        elif n in ('win', 'bb', 'bc', 'choice'): b += bytes([{'win': 0xbd, 'bb': 0xbb, 'bc': 0xbc, 'choice': 0xbe}[n], *[int(x, 16) for x in p[1:]]])
        else: raise Err('tag ' + t)
    return bytes(b), fx

CTRL = re.compile(r'\{(?:end|noskip|hold|pause|choose|win[^}]*|bb[^}]*|bc[^}]*|choice[^}]*|goto[^}]*|if[^}]*|var[^}]*|[sc][el][tr]f[^}]*|xorf[^}]*|num[^}]*|T\d+)\}')
def controls(s):
    s = s.replace('{numcell}', '{num10}')
    s = ''.join(expand(s)).replace('{var 84 d095 5a}{bb 01}', '{T90}').replace('{var 84 d095 3c}{bb 01}', '{T60}')
    return [c for c in CTRL.findall(s)]

def main(out=f'build/{NAME}.gbc', strict=True):
    assert hashlib.sha1(ROM).hexdigest() == SHA1, 'wrong base ROM'
    rom = bytearray(ROM); warn = []
    # --- font + VWF code in bank 3's empty tail
    V = dict(V_SX=0xd0f0, V_SY=0xd0f1, V_SB=0xd0f2, V_PX=0xd0f4, V_TP=0xd0f5, V_W=0xd0f7, V_OV=0xd0f8)
    org = 0x6a80; assert set(rom[off(3, org):off(3, 0x7fff)]) == {0xff}
    T = mkfont.table()
    V['WIDTHS'] = org; V['FONT'] = org + len(T); V['G_ZERO'] = CODE['0'] - 0x30; V['G_BLANK'] = CODE['\x05'] - 0x30
    data = bytes(w for c, w, b in T) + b''.join(b for c, w, b in T)
    code, S = asm(open(os.path.join(ROOT, 'asm/vwf.asm')).read(), org + len(data), V)
    blob = data + code; rom[off(3, org):off(3, org) + len(blob)] = blob
    def patch(b, a, old, new):
        o = off(b, a); old = bytes.fromhex(old); assert rom[o:o+len(old)] == old, (hex(a), rom[o:o+len(old)].hex()); assert len(new) == len(old), hex(a)
        rom[o:o+len(old)] = new
    J = lambda op, l: bytes([op, S[l] & 255, S[l] >> 8])
    patch(3, 0x4327, 'cd9a43', J(0xc3, 'vwf_char'))
    patch(3, 0x4341, 'cdbe43', J(0xc3, 'vwf_num'))
    for a in (0x433b, 0x518b): patch(3, a, 'cd7744', J(0xcd, 'cell_adv1'))
    for a in (0x434a, 0x5194): patch(3, a, 'cd7944', J(0xcd, 'cell_advd'))
    patch(3, 0x563b, '46052130d0', J(0xcd, 'blink_end') + b'\0\0')
    patch(3, 0x52e8, '25cdab54', b'\0' + J(0xcd, 'opt_end'))
    patch(3, 0x531e, '25fa3ad0cdab54', b'\0\xfa\x3a\xd0' + J(0xcd, 'opt_end'))
    patch(3, 0x56ae, '9830d170910105', bytes.fromhex('9830d170910102'))   # cutscene typing speed: 5 -> 2 frames a letter
    # --- script
    en = load(); enc = {}
    from dump import render
    jp = render()
    for i, s in en.items():
        try: toks = layout(i, s, warn); enc[i] = encode(toks)
        except (Err, KeyError, ValueError) as e: warn.append(f'#{i}: {e!r}'); continue
        if i >= 474 and '{wait}' in toks: warn.append(f'#{i}: cutscene page too long')
        a, b = controls(jp[i]), controls(s)
        if a != b:
            import difflib
            warn.append(f'#{i}: control codes differ: ' + ' '.join(d for d in difflib.ndiff(a, b) if d[0] in '+-'))
    # clusters joined by jumps must share a bank
    par = {i: i for i in range(NMSG)}
    def find(x):
        while par[x] != x: x = par[x]
        return x
    for i, (b, fx) in enc.items():
        for _, t in fx:
            if t not in enc: warn.append(f'#{i}: jumps to untranslated #{t}')
            par[find(i)] = find(t)
    cl = {}
    for i in sorted(enc): cl.setdefault(find(i), []).append(i)
    pos = {b: 0x4000 for b in BANKS}; where = {}
    for root, ids in sorted(cl.items(), key=lambda kv: kv[1][0]):
        n = sum(len(enc[i][0]) for i in ids)
        for b in BANKS:
            if pos[b] + n <= 0x8000: break
        else: raise SystemExit('script banks full')
        for i in ids: where[i] = (b, pos[b]); pos[b] += len(enc[i][0])
    tb = off(0x25, 0x4000)
    for i in enc:
        bk, a = where[i]; d = bytearray(enc[i][0])
        for p, t in enc[i][1]:
            if t in where: d[p:p+2] = bytes([where[t][1] & 255, where[t][1] >> 8])
        rom[off(bk, a):off(bk, a) + len(d)] = d
        rom[tb + 3*i:tb + 3*i + 3] = bytes([bk, a & 255, a >> 8])
    import extra
    extra.apply(rom, S, warn)
    if LANG == 'es' and extra.lang_es.missing: warn.append(f'graphics still in English: {sorted(m for m in extra.lang_es.missing)}')
    # --- header checksums
    h = 0
    for x in rom[0x134:0x14d]: h = (h - x - 1) & 255
    rom[0x14d] = h; g = (sum(rom) - rom[0x14e] - rom[0x14f]) & 0xffff; rom[0x14e:0x150] = bytes([g >> 8, g & 255])
    os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
    open(os.path.join(ROOT, out), 'wb').write(rom)
    print(f'{out}: {len(enc)}/{NMSG} messages, script bytes', {hex(b): pos[b] - 0x4000 for b in BANKS}, 'code', len(blob))
    for w in warn: print('WARN', w)
    return len(warn)
if __name__ == '__main__': sys.exit(1 if main(*ARGS) else 0)
