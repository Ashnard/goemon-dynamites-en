"""The game's graphics compression (decompressor at 0:11EF-1270) and job lists.
Block: word = total length including itself, then tokens:
  00-7F nn : copy 33-(t>>2) bytes from dest + signed(FC|t&3 : nn)   (window 1..1024)
  80-9F    : 31-(t&1F) literal bytes
  A0-BF    : 33-(t&1F) pairs of (00, next byte)
  C0-DF nn : fill 33-(t&1F) bytes with nn
  E0 nn    : 257-nn zero bytes (nn <= E0)
  E1-FF    : 257-t zero bytes
Job record: bank, src lo, src hi, WRAM bank, dst lo, dst hi; or F0|w + DMA record; FF ends the list."""


def unpack(d, o, limit=0x2000):
    n = d[o] | d[o + 1] << 8
    end = o + n; p = o + 2; out = bytearray()
    if n < 3 or end > len(d): raise ValueError('length')
    while p < end:
        t = d[p]; p += 1
        if t < 0x80:
            off = ((0xfc | t & 3) << 8 | d[p]) - 0x10000; p += 1
            if -off > len(out): raise ValueError('offset')
            for _ in range(33 - (t >> 2)): out.append(out[off])
        elif t < 0xa0:
            k = 31 - (t & 31); out += d[p:p + k]; p += k
        elif t < 0xc0:
            for _ in range(33 - (t & 31)): out += bytes((0, d[p])); p += 1
        elif t < 0xe0:
            out += bytes([d[p]]) * (33 - (t & 31)); p += 1
        elif t == 0xe0:
            if d[p] > 0xe0: raise ValueError('zero run')
            out += bytes(257 - d[p]); p += 1
        else: out += bytes(257 - t)
        if len(out) > limit: raise ValueError('too long')
    if p != end: raise ValueError('end')
    return bytes(out)


def pack(b):
    """Optimal parse (dynamic programming)."""
    n = len(b); INF = 1 << 30
    cost = [INF] * (n + 1); step = [None] * (n + 1); cost[n] = 0
    # longest match at each position
    from collections import defaultdict
    idx = defaultdict(list); M = [(0, 0)] * n
    for i in range(n - 1):
        k = b[i:i + 2]; best = (0, 0)
        for j in reversed(idx[k]):
            if i - j > 1024: break
            l = 2
            while l < 33 and i + l < n and b[j + l] == b[i + l]: l += 1
            if l > best[0]: best = (l, i - j)
            if l == 33: break
        M[i] = best; idx[k].append(i)
    for i in range(n - 1, -1, -1):
        def go(c, l, s):
            if i + l <= n and cost[i + l] + c < cost[i]: cost[i] = cost[i + l] + c; step[i] = s + (l,)
        for l in range(1, min(31, n - i) + 1): go(1 + l, l, ('lit',))
        for l in range(2, M[i][0] + 1): go(2, l, ('lz', M[i][1]))
        r = 1
        while i + r < n and r < 257 and b[i + r] == b[i]: r += 1
        for l in range(2, min(r, 33) + 1): go(2, l, ('fill',))
        if b[i] == 0:
            for l in range(2, min(r, 32) + 1): go(1, l, ('zero',))
            for l in range(33, r + 1): go(2, l, ('zlong',))
            k = 0
            while k < 33 and i + 2 * k + 1 < n and b[i + 2 * k] == 0: k += 1
            for l in range(2, k + 1): go(1 + l, 2 * l, ('pair',))
    out = bytearray(2); i = 0
    while i < n:
        s = step[i]; l = s[-1]
        if s[0] == 'lit': out.append(0x80 | 31 - l); out += b[i:i + l]
        elif s[0] == 'lz':
            o = 0x10000 - s[1]; out += bytes(((33 - l) << 2 | o >> 8 & 3, o & 255))
        elif s[0] == 'fill': out += bytes((0xc0 | 33 - l, b[i]))
        elif s[0] == 'zero': out.append(257 - l)
        elif s[0] == 'zlong': out += bytes((0xe0, 257 - l))
        else: out.append(0xa0 | 33 - l // 2); out += b[i + 1:i + l:2]
        i += l
    out[0] = len(out) & 255; out[1] = len(out) >> 8
    return bytes(out)


def jobs(d):
    """Every plausible job record: (record offset, block offset, wram bank, dest)."""
    ok = {}; res = []
    for o in range(0x200, len(d) - 6):
        b, lo, hi, w, dl, dh = d[o:o + 6]
        if not (0 < b < 0x40 and 0x40 <= hi < 0x80 and 0 <= w < 8 and 0xc0 <= dh < 0xe0): continue
        src = b * 0x4000 + (hi - 0x40) * 256 + lo
        if src not in ok:
            try: ok[src] = unpack(d, src)
            except (ValueError, IndexError): ok[src] = None
        if ok[src] and len(ok[src]) >= 16: res.append((o, src, w, dl | dh << 8))
    return res, {k: v for k, v in ok.items() if v and len(v) >= 16}
