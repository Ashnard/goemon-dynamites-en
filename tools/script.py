"""Goemon Dynamites (GBC) script format: decoder shared by dump and build.
See docs/re.md for the bytecode."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = open(os.path.join(ROOT, 'rom.gbc'), 'rb').read()
P0 = ("あいうえおかきくこさしすせそたち" "つてとなにぬのはへほまみもやゆよ" "らりるれわをん、。っ！？アイウエ"
      "オカキクケコサシスセソタチツテト" "ナニヌネノハヒフヘホマミムメモヤ" "ユヨラリルレロワンャュョッーけね"
      "ひふむめろゃゅょぁぃぅぇぉァィゥ" "ェォヲ町村両丸〜『』・※♥♪")
P1 = ("◀☆☠【】（）がぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ" "ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポヴ"
      "ABCDEFGHIJKLMNOPQRSTUVWXYZ.’:星空士王大江戸宇宙人入旅日記丼本玉会早声々力手今回分引火来中店足時間全女月当茶口体面山花巨木＋下")
assert len(P0) == 0xae - 0x30, len(P0)
assert len(P1) == 0x87, len(P1)
off = lambda b, a: b * 0x4000 + a - 0x4000 if a >= 0x4000 else a
NMSG = 0x5d3 // 3
def msgs():
    t = off(0x25, 0x4000)
    return [(rom[t+i*3], rom[t+i*3+1] | rom[t+i*3+2] << 8) for i in range(NMSG)]
NOVAL = (0, 4)

def decode(b, a):
    """-> (length, op, args) ; op 'ch' text, 'ref' (n,ptr), etc."""
    o = off(b, a); d = rom; c = d[o]; w = lambda k: d[o+k] | d[o+k+1] << 8
    if c >= 0xf0: return 3, 'ref', (c - 0xec, w(1))
    if c >= 0xe0:
        if d[o+1] == 0xae: return 3, 'rep', (c - 0xdd, P1[d[o+2]])
        return 2, 'rep', (c - 0xdd, simple(d[o+1]))
    if c >= 0xd0: return 1, 'msg', (c - 0xd0,)
    if c >= 0xc0: return 1, 'sp', (c - 0xbe,)
    if c == 0xae: return 2, 'ch', (P1[d[o+1]],)
    if c >= 0xaf:
        if c in (0xaf, 0xb0): return 5, 'ifset', (w(1), w(3))
        if c in (0xb1, 0xb2): return 5, 'ifclr', (w(1), w(3))
        if c in (0xb3, 0xb4):
            op = d[o+1]
            if op & 7 in NOVAL: return 6, 'if', (op, w(2), None, w(4))
            if op & 0x80: return 8, 'if', (op, w(2), w(4), w(6))
            return 7, 'if', (op, w(2), d[o+4], w(5))
        if c in (0xb5, 0xb6): return 3, 'goto', (w(1),)
        if c in (0xb7, 0xb8, 0xb9): return 3, ('setf', 'clrf', 'xorf')[c-0xb7], (w(1),)
        if c == 0xba:
            op = d[o+1]
            if op & 7 in (4, 6, 7):
                return (6, 'var', (op, w(2), w(4))) if op & 0x80 else (5, 'var', (op, w(2), d[o+4]))
            return 4, 'var', (op, w(2), None)
        if c == 0xbb: return 2, 'bb', (d[o+1],)
        if c == 0xbc: return 3, 'bc', (d[o+1], d[o+2])
        if c == 0xbd:
            x = d[o+1]
            if x == 0xff: return 2, 'win', (x,)
            if x == 0: return 3, 'win', (x, d[o+2])
            if d[o+2] == 0xff: return 3, 'win', (x, 0xff)
            if d[o+3] == 0xff: return 4, 'win', (x, d[o+2], 0xff)
            return 5, 'win', (x, d[o+2], d[o+3], d[o+4])
        if c == 0xbe: return 2, 'choice', (d[o+1],)
        return 1, 'choose', ()
    if c >= 0x30: return 1, 'ch', (P0[c-0x30],)
    if c >= 0x20: return 1, 'ch', (simple(c),)
    if c >= 0x10: return 1, 'num', (c,)
    return 1, 'ctl', (c,)
def simple(c):
    if c >= 0x30: return P0[c-0x30]
    if c == 0x20: return '　'
    if 0x22 <= c <= 0x2b: return '0123456789'[c-0x22]
    return '<%02x>' % c

def expand(b, ptr, n):
    """decode a back reference of n raw bytes into tokens"""
    out = []; end = ptr + n
    while ptr < end:
        l, op, ar = decode(b, ptr); out.append((op, ar)); ptr += l
    if ptr != end: out.append(('SPLIT', (b, end)))
    return out

def walk():
    """all reachable instructions: {(bank,addr): (len,op,args)}, labels set"""
    ins, labels = {}, {}
    work = []
    for i, (b, a) in enumerate(msgs()):
        labels.setdefault((b, a), []).append(i); work.append((b, a, False))
    seen = set()
    while work:
        b, a, ch = work.pop()
        while (b, a, ch) not in seen:
            seen.add((b, a, ch))
            l, op, ar = decode(b, a); ins[b, a] = (l, op, ar)
            tgt = {'ifset': 1, 'ifclr': 1, 'if': 3, 'goto': 0}.get(op)
            if tgt is not None:
                labels.setdefault((b, ar[tgt]), []); work.append((b, ar[tgt], False))
                if op == 'goto' and not ch: break
            if op == 'choice': ch = True
            if op == 'choose': break
            if op == 'ctl' and ar[0] == 0: break
            a += l
    return ins, labels
