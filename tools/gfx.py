"""Redraw helper: edit a BG screen as a picture, re-tile it inside the original tile budget, repack its blocks.
Colours are palette indices 0-3; every cell keeps its palette unless changed with pal()."""
import os, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import lz, scenes, lang_es
from mkfont import LANG
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = 0xe * 0x4000 - 0x4000            # job lists live in bank 0E: file offset = E + address
REV = bytes(int(f'{i:08b}'[::-1], 2) for i in range(256))
_f = {}


def font(name, size=16):
    if (name, size) not in _f: _f[name, size] = ImageFont.truetype(os.path.join(ROOT, 'fonts', name + '.ttf'), size)
    return _f[name, size]


def _game(s, bold=0):
    """Text in the dialogue font."""
    import mkfont
    T = {c: (w, b) for c, w, b in mkfont.table()}; im = Image.new('1', (sum(T[c][0] + bold for c in s), 8)); x = 0; q = im.load()
    for c in s:
        w, b = T[c]
        for y in range(8):
            for i in range(8):
                if b[y] >> 7 - i & 1:
                    for k in range(bold + 1):
                        if x + i + k < im.width: q[x + i + k, y] = 1
        x += w + bold
    return im.crop(im.getbbox())


def mask(s, name='RetroSans', size=16, bold=0, gap=0, lead=0):
    """1-bit mask of a string, cropped to its ink; '\\n' makes centred lines."""
    if LANG == 'es': s, name, bold = lang_es.look(s, name, bold)
    if name == 'game': return _game(s, bold)
    lines = []
    for ln in s.split('\n'):
        x = 0; im = Image.new('1', (400, 60)); d = ImageDraw.Draw(im); d.fontmode = '1'; f = font(name, size)
        for ch in ln: d.text((x, 10), ch, fill=1, font=f); x += round(f.getlength(ch)) + bold + gap
        if bold:
            o = im.copy()
            for b in range(1, bold + 1):
                m = Image.new('1', im.size); m.paste(o, (b, 0)); im.paste(1, (0, 0), m)
        bb = im.getbbox(); lines.append(im.crop((bb[0], 0, bb[2], 60)))
    if len(lines) == 1: im = lines[0]
    else:
        W = max(l.width for l in lines); im = Image.new('1', (W, 60 + lead * len(lines)))
        for i, l in enumerate(lines): im.paste(1, ((W - l.width) // 2, i * lead), l)
    return im.crop((0,) + im.getbbox()[1:2] + (im.width, im.getbbox()[3]))


class VM(scenes.VM):
    """Also remembers which job record and block offset every VRAM byte came from."""
    def __init__(s): super().__init__(); s.prov = {}; s.vp = {}
    def run(s, d, L, B):
        for o in L:
            r = d[o:o + 6]
            if r[0] < 0xf0:
                k = r[0] * 0x4000 + r[2] * 256 + r[1] - 0x4000; b = B[k]; a = (r[4] | r[5] << 8) - 0xc000; w = r[3] or 1
                s.w[w][a:a + len(b)] = b; del s.w[w][0x2000:]
                for i in range(len(b)): s.prov[w, a + i] = (o, i)
            else:
                w = r[0] & 15 or 1; n = r[3] * 16; a = (r[1] | r[2] << 8) - 0xc000; vb = 1 - (r[5] >> 7); t = (r[5] & 0x1f) * 256 + r[4]
                s.v[vb][t:t + n] = s.w[w][a:a + n]
                for i in range(n): s.vp[vb, t + i] = s.prov.get((w, a + i))


class Rom:
    """Base ROM job lists plus the edited blocks, keyed by job record."""
    def __init__(s, d):
        s.d = bytes(d); s.ls, s.B = scenes.lists(s.d); s.L = {a - E: l for a, l, e in s.ls if a >= E + 0x4000}
        s.new = {}
    def block(s, o):
        if o not in s.new:
            r = s.d[o:o + 6]; s.new[o] = bytearray(s.B[r[0] * 0x4000 + r[2] * 256 + r[1] - 0x4000])
        return s.new[o]
    def store(s, alloc, patch):
        done = {}
        for o, b in sorted(s.new.items()):
            b = bytes(b)
            if b not in done: done[b] = alloc(lz.pack(b))
            bank, addr = done[b]; patch(o, bytes((bank, addr & 255, addr >> 8)))


class Screen:
    """tiles: job lists that load tiles; maps: job lists that load maps (each is a page)."""
    def __init__(s, rom, tiles, maps=None, pre=(), staged=False):
        s.rom = rom; s.pages = []; s.edits = {}
        for m in maps or [None]:
            vm = VM()
            for a in pre: vm.run(rom.d, rom.L[a], rom.B)
            for a in tiles: vm.run(rom.d, rom.L[a], rom.B)
            if m:
                vm.run(rom.d, rom.L[m], rom.B)
                if staged:   # map kept in WRAM bank 7 (tiles D000, attributes D400) and copied by code row by row
                    for vb, a in ((0, 0x1000), (1, 0x1400)):
                        vm.v[vb][0x1800:0x1c00] = vm.w[staged][a:a + 0x400]
                        for i in range(0x400): vm.vp[vb, 0x1800 + i] = vm.prov.get((int(staged), a + i))
            s.pages.append(vm)
        s.img = {}; s.at = {}
        for p, vm in enumerate(s.pages):
            for base in (0x1800, 0x1c00):
                if vm.vp.get((0, base)) is None and vm.vp.get((0, base + 0x100)) is None and vm.vp.get((0, base + 0x200)) is None: continue
                im = Image.new('P', (256, 256)); im.putpalette([255] * 3 + [170] * 3 + [85] * 3 + [0] * 3); q = im.load()
                for c in range(1024):
                    for y, row in enumerate(s.tile(vm, vm.v[0][base + c], vm.v[1][base + c])):
                        for x in range(8): q[c % 32 * 8 + x, c // 32 * 8 + y] = row[x]
                s.img[p, base] = im; s.at[p, base] = bytearray(vm.v[1][base:base + 1024])
        s.orig = {k: v.copy() for k, v in s.img.items()}; s.p = 0; s.base = 0x1800 if (0, 0x1800) in s.img else 0x1c00
        s.reserve = set()

    @staticmethod
    def addr(t): return 0x1000 + t * 16 if t < 128 else 0x800 + (t - 128) * 16

    def tile(s, vm, t, a):
        o = s.addr(t); b = vm.v[a >> 3 & 1][o:o + 16]; r = []
        for y in range(8):
            l, h = b[2 * y], b[2 * y + 1]; r.append([(l >> 7 - x & 1) | (h >> 7 - x & 1) << 1 for x in range(8)])
        if a & 32: r = [q[::-1] for q in r]
        if a & 64: r = r[::-1]
        return r

    @property
    def im(s): return s.img[s.p, s.base]

    def fill(s, x, y, w, h, c): ImageDraw.Draw(s.im).rectangle((x, y, x + w - 1, y + h - 1), fill=c)
    def swap(s, x, y, w, h, a, b):
        q = s.im.load()
        for j in range(y, y + h):
            for i in range(x, x + w):
                if q[i, j] == a: q[i, j] = b
    def copy(s, x, y, w, h, X, Y): s.im.paste(s.im.crop((x, y, x + w, y + h)), (X, Y))
    def pal(s, x, y, w, h, n):
        for j in range(y // 8, (y + h + 7) // 8):
            for i in range(x // 8, (x + w + 7) // 8): a = s.at[s.p, s.base]; a[j * 32 + i] = a[j * 32 + i] & 0xf8 | n

    def text(s, x, y, t, ink, line=None, shadow=None, align='l', width=0, name='RetroSans', size=16, bold=0, gap=0, thick=1, lead=0, vs=None):
        """vs = {row: colour} gives per-row ink colours. Returns the ink box."""
        m = mask(t, name, size, bold, gap, lead); W, H = m.size
        if align == 'c': x += (width - W) // 2
        if align == 'r': x += width - W
        if line is not None:
            for dx in range(-thick, thick + 1):
                for dy in range(-thick, thick + 1):
                    if thick > 1 and abs(dx) + abs(dy) == 2 * thick: continue
                    s.im.paste(line, (x + dx, y + dy), m)
        if shadow is not None:
            s.im.paste(shadow, (x + 1, y + 1), m)
        s.im.paste(ink, (x, y), m)
        if vs:
            q = s.im.load(); k = m.load()
            for j in range(H):
                for i in range(W):
                    if k[i, j] and j in vs: q[x + i, y + j] = vs[j]
        return x, y, W, H

    def show(s, path, crop=(0, 0, 160, 144), zoom=3):
        ks = list(s.img); w, h = (crop[2] - crop[0]) * zoom, (crop[3] - crop[1]) * zoom
        S = Image.new('RGB', (w * min(len(ks), 4) , h * ((len(ks) + 3) // 4)), (80, 0, 80))
        for i, k in enumerate(ks): S.paste(s.img[k].crop(crop).resize((w, h), 0).convert('RGB'), (i % 4 * w, i // 4 * h))
        S.save(path)

    def commit(s, name=''):
        used = {}; todo = []
        for (p, base), im in s.img.items():
            vm = s.pages[p]; q = im.load(); o = s.orig[p, base].load()
            for c in range(1024):
                X, Y = c % 32 * 8, c // 32 * 8; at = s.at[p, base][c]; old = vm.v[1][base + c]
                new = [[q[X + x, Y + y] for x in range(8)] for y in range(8)]
                key = (old >> 3 & 1, vm.v[0][base + c])
                if any(new[y][x] != o[X + x, Y + y] for y in range(8) for x in range(8)): todo.append((p, base, c, new, at))
                else:
                    used.setdefault(key, 0); used[key] += 1
                    if at != old:
                        r = vm.vp[1, base + c]; s.rom.block(r[0])[r[1]] = at
        freed = []; have = {}; vm0 = s.pages[0]
        for (p, base, c, new, at) in todo:
            vm = s.pages[p]; k = (vm.v[1][base + c] >> 3 & 1, vm.v[0][base + c])
            if k not in used and k not in freed and k not in s.reserve and vm.vp.get((k[0], s.addr(k[1]))): freed.append(k)
        for k in used: have.setdefault(tuple(map(tuple, s.tile(vm0, k[1], k[0] << 3))), (k[0], k[1]))
        freed.sort(); total = len(freed); extra = getattr(s, 'extra', [])
        freed += [k for k in extra if k not in used and k not in freed]
        def canon(n): return min(tuple(map(tuple, v)) for v in (n, [r[::-1] for r in n], n[::-1], [r[::-1] for r in n[::-1]]))
        known = {canon(k) for k in have}; need = len({canon(x[3]) for x in todo} - known)
        if need > len(freed) and not getattr(s, 'stable', False):
            blank = []
            for (vb, a), r in sorted(s.pages[0].vp.items()):
                if a % 16 or a >= 0x1800 or not r: continue
                t = a // 16; t = t if t >= 256 else t; k = (vb, t - 256 if t >= 256 else t)
                if t < 128 or k in used or k in freed: continue
                if len(set(s.pages[0].v[vb][a:a + 16])) == 1: blank.append('%d:%02x' % k)
            raise SystemExit(f'gfx {name}: needs {need} tiles, has {len(freed)}; blank loaded tiles: {" ".join(blank)[:200]}')
        for (p, base, c, new, at) in todo:
            hit = None; own = (s.pages[p].v[1][base + c] >> 3 & 1, s.pages[p].v[0][base + c])
            if getattr(s, 'stable', False):   # code rewrites these cells with fixed tile numbers: draw in place
                if own not in freed: raise SystemExit(f'gfx {name}: cell {c % 32},{c // 32} has no tile of its own')
                freed.remove(own); freed.insert(0, own)
            else:
              for fl in (0, 32, 64, 96):
                n = [r[::-1] for r in new] if fl & 32 else new
                n = n[::-1] if fl & 64 else n
                n = tuple(map(tuple, n))
                if n in have: hit = have[n], fl; break
            if not hit:
                if not freed: raise SystemExit(f'gfx {name}: out of tiles ({total} freed, {len(todo)} cells)')
                k = freed.pop(0); n = tuple(map(tuple, new)); have[n] = k; hit = k, 0
                b = bytearray()
                for r in new: b += bytes((sum((v & 1) << 7 - i for i, v in enumerate(r)), sum((v >> 1) << 7 - i for i, v in enumerate(r))))
                a = s.addr(k[1])
                for i in range(16):
                    for vm in s.pages:
                        r = vm.vp.get((k[0], a + i))
                        if r: s.rom.block(r[0])[r[1]] = b[i]
            (vb, t), fl = hit; vm = s.pages[p]
            r = vm.vp[0, base + c]; s.rom.block(r[0])[r[1]] = t
            r = vm.vp[1, base + c]; s.rom.block(r[0])[r[1]] = at & 0x97 | vb << 3 | fl
        s.left = len(freed)
        return total, len(freed)


def sprite_sheet(b, tall=True):
    """Block -> P image, 16 tiles wide (8x16 pairs when tall)."""
    n = len(b) // 16; im = Image.new('P', (128, (n + 31) // 32 * 16 if tall else (n + 15) // 16 * 8)); im.putpalette([255] * 3 + [170] * 3 + [85] * 3 + [0] * 3); q = im.load()
    for i in range(n):
        X, Y = (i // 2 % 16 * 8, i // 32 * 16 + i % 2 * 8) if tall else (i % 16 * 8, i // 16 * 8)
        for y in range(8):
            l, h = b[i * 16 + 2 * y], b[i * 16 + 2 * y + 1]
            for x in range(8): q[X + x, Y + y] = (l >> 7 - x & 1) | (h >> 7 - x & 1) << 1
    return im


def sheet_bytes(im, n, tall=True):
    q = im.load(); b = bytearray()
    for i in range(n):
        X, Y = (i // 2 % 16 * 8, i // 32 * 16 + i % 2 * 8) if tall else (i % 16 * 8, i // 16 * 8)
        for y in range(8):
            r = [q[X + x, Y + y] for x in range(8)]
            b += bytes((sum((v & 1) << 7 - i for i, v in enumerate(r)), sum((v >> 1) << 7 - i for i, v in enumerate(r))))
    return b
