"""Tiny SM83 assembler built by inverting gbdis. asm(text, org, syms) -> (bytes, labels)."""
import re
from gbdis import one
FIX, N, W, REL = {}, {}, {}, {}
for b in range(256):
    if b == 0xcb: continue
    l, t = one(bytes([b, 0x5a, 0xc3, 0, 0]), 0, 0x1000)
    if t.startswith('db') or t == 'stop': continue
    if l == 1: FIX[t] = bytes([b])
    elif l == 3: W[t.replace('$c35a', '@')] = b
    elif t.startswith('jr'): REL[re.sub(r'\$[0-9a-f]+', '@', t)] = b
    else: N[t.replace('$ff5a', '@').replace('$5a', '@')] = b
for b in range(256): FIX[one(bytes([0xcb, b, 0, 0]), 0, 0)[1]] = bytes([0xcb, b])
KEEP = {'a','b','c','d','e','h','l','af','bc','de','hl','sp','nz','z','nc','[hl]','[hl+]','[hl-]','[bc]','[de]'}
def asm(src, org, syms=None):
    syms = dict(syms or {})
    def ev(e, final):
        e2 = re.sub(r'\$([0-9a-fA-F]+)', r'0x\1', e)
        try: return eval(e2, {'low': lambda v: v & 255, 'high': lambda v: v >> 8}, syms)
        except NameError:
            if final: raise
            return 0x4000
    for final in (0, 1):
        out = bytearray(); scope = ''
        for ln, raw in enumerate(src.split('\n'), 1):
            s = raw.split(';')[0].strip()
            if not s: continue
            m = re.match(r'^(\.?\w+):\s*(.*)$', s)
            if m:
                n = m[1]
                if n[0] == '.': n = scope + n.replace('.', '__')
                else: scope = n
                syms[n] = org + len(out); s = m[2].strip()
                if not s: continue
            s = re.sub(r'(?<![\w\]])\.(\w+)', lambda m: scope + '__' + m[1], s)
            if s.startswith('db '): out += bytes(ev(x, final) & 255 for x in s[3:].split(',')); continue
            if s in FIX: out += FIX[s]; continue
            mn, _, ops = s.partition(' '); ops = [o.strip() for o in ops.split(',')] if ops else []
            done = False
            for i in range(len(ops) - 1, -1, -1):
                o = ops[i]
                if o in KEEP or (o == 'c' and i == 0): continue
                br = o.startswith('['); e = o[1:-1] if br else o
                t = mn + ' ' + ','.join(ops[:i] + ['[@]' if br else '@'] + ops[i+1:])
                v = ev(e, final)
                if t in REL:
                    d = v - (org + len(out) + 2)
                    if final and not -128 <= d < 128: raise ValueError(f'{ln}: jr range {s}')
                    out += bytes([REL[t], d & 255]); done = True
                elif t in N and (mn != 'ldh' or True) and t not in W:
                    out += bytes([N[t], v & 255]); done = True
                elif t in W: out += bytes([W[t], v & 255, v >> 8 & 255]); done = True
                break
            if not done: raise ValueError(f'line {ln}: {raw}')
    return bytes(out), syms
if __name__ == '__main__':
    b, _ = asm("ld a,[$d008]\nld [$d0f0],a\nld b,8\nx: dec b\njr nz,x\nld hl,x\ncall x\njp z,x\nldh a,[$ff40]\nbit 0,[hl]\ncp 3\nadd $30\nld [hl+],a\nrr c\nrst $08\nret nc", 0x6000)
    from gbdis import dis
    for a, h, t in dis(b'\0' * 0x4000 * 1 + b.ljust(0x4000, b'\0'), 1, 0x4000, len(b)): print(h.hex(), t)
