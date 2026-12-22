"""Replay graphics job lists into simulated WRAM/VRAM and render the BG maps."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import lz
f = lambda o: '%02x:%04x' % (o // 0x4000, o % 0x4000 + (0x4000 if o >= 0x4000 else 0))


def lists(d):
    J, B = lz.jobs(d)
    recs = {j[0] for j in J}; seen = set(); out = []
    def dma(o): return 0xf0 <= d[o] < 0xff and 0xc0 <= d[o + 2] < 0xe0 and d[o + 3] <= 0x80 and d[o + 4] & 15 == 0 and d[o + 5] & 0x7f < 0x20
    for o in sorted(recs):
        if o in seen: continue
        while dma(o - 6) or o - 6 in recs: o -= 6
        L = []; s = o
        while o in recs or dma(o): L.append(o); seen.add(o); o += 6
        out.append((s, L, d[o]))
    return out, B


class VM:
    def __init__(s): s.w = [bytearray(0x2000) for _ in range(8)]; s.v = [bytearray(0x2000), bytearray(0x2000)]; s.src = {}; s.maps = []
    def run(s, d, L, B):
        for o in L:
            r = d[o:o + 6]
            if r[0] < 0xf0:
                k = r[0] * 0x4000 + r[2] * 256 + r[1] - 0x4000; b = B[k]; a = (r[4] | r[5] << 8) - 0xc000
                w = s.w[r[3] or 1]; w[a:a + len(b)] = b; del w[0x2000:]
                for i in range(len(b)): s.src[r[3] or 1, a + i] = (k, i)
            else:
                n = r[3] * 16; a = (r[1] | r[2] << 8) - 0xc000; vb = 1 - (r[5] >> 7); t = (r[5] & 0x1f) * 256 + r[4]
                s.v[vb][t:t + n] = s.w[r[0] & 15 or 1][a:a + n]; del s.v[vb][0x2000:]
                if t >= 0x1800: s.maps.append((vb, t))


def render(v, base=0x1800, signed=True, cols=32, rows=32, pal=None):
    from PIL import Image
    im = Image.new('RGB', (cols * 8, rows * 8)); p = im.load()
    g = [(255,) * 3, (170,) * 3, (85,) * 3, (0,) * 3]
    for ty in range(rows):
        for tx in range(cols):
            m = base + ty * 32 + tx; t = v[0][m]; at = v[1][m]
            o = (t * 16 if t > 127 or not signed else 0x1000 + t * 16)
            if signed and t > 127: o = 0x800 + (t - 128) * 16
            b = v[at >> 3 & 1][o:o + 16]
            for y in range(8):
                yy = 7 - y if at & 64 else y
                l, h = b[2 * yy], b[2 * yy + 1]
                for x in range(8):
                    xx = x if at & 32 else 7 - x
                    c = (l >> xx & 1) | (h >> xx & 1) << 1
                    p[tx * 8 + x, ty * 8 + y] = (pal[at & 7] if pal else g)[c]
    return im


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    d = open(sys.argv[1] if len(sys.argv) > 1 else 'rom.gbc', 'rb').read()
    LS, B = lists(d); ims = []
    for s, L, e in LS:
        m = VM(); m.run(d, L, B)
        for base in (0x1800, 0x1c00):
            if any(0 <= t - base < 0x400 for vb, t in m.maps):
                n = max(sum(1 for x in m.v[0][base:base + 0x400] if x), 1)
                ims.append((f(s) + (' 9c' if base > 0x1800 else ''), render(m.v, base)))
    print(len(LS), 'lists', len(ims), 'maps')
    for k in range(0, len(ims), 35):
        S = Image.new('RGB', (7 * 260, 5 * 270), (40, 0, 60)); dr = ImageDraw.Draw(S)
        for i, (n, im) in enumerate(ims[k:k + 35]):
            S.paste(im, (i % 7 * 260, i // 7 * 270 + 11)); dr.text((i % 7 * 260, i // 7 * 270), n, fill=(255, 255, 0))
        S.save(f'work/scene{k // 35}.png')
