"""Translated graphics: every redrawn screen, one function each. build.py calls apply()."""
import os, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import gfx
from gfx import Screen, Rom, mask, Image, ImageDraw, LANG, lang_es
ES = LANG == 'es'


def strokes(shape, w, h, pen, z=8):
    """Rounded brush letter from polylines, drawn large and reduced to 1 bit."""
    im = Image.new('L', (w * z, h * z)); d = ImageDraw.Draw(im); r = pen * z / 2
    for ln in shape:
        p = [(x * z, y * z) for x, y in ln]
        d.line(p, fill=255, width=int(pen * z), joint='curve')
        for x, y in p: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return im.resize((w, h), Image.BOX).point(lambda v: 255 if v > 118 else 0).convert('1')


BIG = {
    'C': (17, [[(13.6, 5.2), (10.5, 3.2), (6, 3.6), (3.2, 7.5), (3.2, 14.5), (6, 18.4), (10.5, 18.8), (13.6, 16.8)]]),
    'R': (17, [[(3.2, 19), (3.2, 3.2), (10.5, 3.4), (13.4, 6.6), (11, 10.8), (4, 11.4)], [(8, 12), (13.6, 19)]]),
    'A': (18, [[(3.2, 19), (8.8, 3.2), (14.8, 19)], [(6.4, 14.2), (12, 14.2)]]),
    'T': (17, [[(3, 3.2), (14, 3.2)], [(8.5, 4), (8.5, 19)]]),
    'S': (16, [[(12.8, 5), (9, 3.2), (4.6, 4), (3.4, 7.6), (6.5, 10.6), (11, 12), (12.8, 15), (10.5, 18.4), (6, 18.9), (3, 16.8)]]),
    'B': (17, [[(3.4, 3.4), (3.2, 18.8), (10.5, 18.8), (13.6, 15.2), (10.5, 11.2), (4, 11)], [(3.4, 3.4), (10, 3.4), (12.6, 7), (10, 10.8)]]),
    'V': (18, [[(3.2, 3.2), (9, 18.8), (14.8, 3.2)]]),
    '!': (9, [[(4.6, 3.2), (4.4, 12.4)], [(4.3, 18.8), (4.4, 18.8)]]),  # 17 x 22 boxes, pen 5.4
    'G': (17, [[(14, 5), (11, 3.2), (6.5, 3.4), (3.4, 7), (3.2, 14), (6, 18.4), (11, 18.8), (14, 16.5), (14, 12), (10, 12)]]),
    'O': (18, [[(9, 3.2), (4.2, 5), (3.2, 11), (4.2, 17), (9, 18.8), (13.8, 17), (14.8, 11), (13.8, 5), (9, 3.2)]]),
    'E': (16, [[(13, 3.4), (3.4, 3.2), (3.2, 18.8), (13, 18.6)], [(4, 11), (11.4, 10.8)]]),
    'M': (21, [[(3.2, 19), (4, 3.4), (10.5, 12.5), (17, 3.4), (17.8, 19)]]),
    'F': (15, [[(3.2, 19), (3.4, 3.2), (12.6, 3.4)], [(4, 11), (11, 10.8)]]),
    'L': (15, [[(3.4, 3.2), (3.2, 18.8), (12.6, 18.6)]]),
    'D': (17, [[(3.4, 3.4), (3.4, 18.6), (8.5, 18.6), (13.4, 15), (13.8, 11), (13.4, 7), (8.5, 3.4), (3.4, 3.4)]]),
    'I': (8, [[(4, 3.2), (4, 19)]]),
    '¡': (9, [[(4.4, 9.4), (4.6, 18.8)], [(4.3, 3.4), (4.4, 3.4)]]),
    'N': (18, [[(3.2, 19), (3.4, 3.2), (14.6, 18.6), (14.8, 3.2)]]),
}


# --- title logo ---------------------------------------------------------------
# Colour 0 of palettes 4-7 is the sky (recoloured per line by the game); 0-3 are free for the lettering.
SKY = '2020ff'
TITLE_PAL_AT = 0x3ce31
TITLE_PAL = ['ffde10 000000 ff8400 ffffff', 'ff8400 000000 ee1000 ffffff', 'ee1000 000000 94002a ffffff', 'ff63bd 18004a 42ceff ffffff',
             '2020ff 000000 ee0000 ffbd00', '2020ff 000000 008300 ffffff', '2020ff 00397b 8bdeee ffffff', '2020ff ff5a00 ffbd00 ffffff']
OLD_PAL = ['ffbd00 000000 ee0000 ffffff', '2994de 00397b 8bdeee ffffff', 'ffbd00 00397b 8bdeee ffffff', '525252 000000 008300 ffffff'] + TITLE_PAL[4:]
OBJ_PAL = ['ee3141 000000 525252 008300', 'ffde29 ff5a00 8bdeee ffffff', '3108ee 00397b 8bdeee 2994de', 'e62929 ff5a00 ffbd00 ee0000',
           '830829 525252 8bdeee ee0000', '0083d5 ff5a00 ffbd00 525252', 'de6ae6 ffffff 525252 008300', 'ded5a4 ff5a00 525252 8bdeee']
# the logo's sprites: x, y, tile, palette
LOGO_OBJ = [(32,80,0x3a,1),(32,48,0x98,5),(32,64,0x2a,2),(120,32,0x1a,6),(80,64,0x20,5),(96,88,0x4c,2),(88,88,0x4a,2),(80,80,0x48,0),(72,72,0x46,0),
            (56,80,0x44,2),(48,80,0x42,2),(40,80,0x40,2),(136,64,0x3e,5),(136,48,0x3c,0),(24,72,0x38,1),(80,48,0x36,3),(72,48,0x34,3),(64,48,0x32,3),
            (56,48,0x30,3),(48,48,0x2e,3),(40,64,0x2c,3),(24,56,0x28,1),(16,56,0x26,1),(16,40,0x24,7),(13,40,0x22,0),(128,48,0x1e,0),(128,32,0x1c,4),
            (112,32,0x18,0),(40,32,0x16,4),(32,32,0x14,7),(24,32,0x12,4),(96,16,0x10,0),(88,16,0x0e,0),(80,16,0x0c,4),(72,16,0x0a,4),(56,24,0x08,4),
            (48,16,0x06,4),(24,16,0x04,4)]
MID = dict(BIG, D=(17, [[(3.4, 3.4), (3.4, 18.6), (8.5, 18.6), (13.4, 15), (13.8, 11), (13.4, 7), (8.5, 3.4), (3.4, 3.4)]]),
           Y=(17, [[(3, 3.2), (8.5, 11.5), (14, 3.2)], [(8.5, 11.5), (8.5, 19)]]), I=(8, [[(4, 3.2), (4, 19)]]))


def rgb(h): return tuple(bytes.fromhex(h))
def pals(p): return [[rgb(c) for c in l.split()] for l in p]


def grow(px, n=1, corners=True):
    """Pixels within n steps of a pixel set."""
    for _ in range(n):
        px = px | {(x + i, y + j) for x, y in px for i in (-1, 0, 1) for j in (-1, 0, 1) if corners or not i * j}
    return px


def word(text, x, y, font, sx, sy, pen, bounce=(0,), gap=0):
    """Set of pixels for a word in the brush letters."""
    out = set()
    for n, c in enumerate(text):
        w, sh = font[c]; W = round(w * sx); m = strokes([[(px * sx, py * sy) for px, py in l] for l in sh], W, round(22 * sy) + 1, pen); k = m.load()
        out |= {(x + i, y + bounce[n % len(bounce)] + j) for i in range(m.width) for j in range(m.height) if k[i, j]}; x += W + gap
    return out


def ink(text, x, y, **kw):
    m = mask(text, **kw); k = m.load(); return {(x + i, y + j) for i in range(m.width) for j in range(m.height) if k[i, j]}, m.width


def paint_logo(T):
    """Draw the English lettering on T {(x, y): rgb}; returns the set of painted pixels."""
    A, B, C, G = pals(TITLE_PAL)[:4]; done = set()
    def put(px, c):
        for p in px:
            if 0 <= p[0] < 160: T[p] = c(*p) if callable(c) else c; done.add(p)
    def box(x, y, X, Y): return {(i, j) for i in range(x, X) for j in range(y, Y)}
    white, black = A[3], A[1]
    # GANBARE on the green board
    put(box(32, 17, 68, 27), rgb('008300')); m, w = ink('GANBARE', 0, 0, name='game')
    m = {(x + 32 + (36 - w) // 2, y + 19) for x, y in m}; put({(x + 1, y + 1) for x, y in m}, black); put(m, white)
    # GOEMON: yellow > orange > red > crimson, black edge and drop shadow, on white
    L = word('GOEMON', 31, 32, BIG, .97, 1, 5.1, (0, 1, 0, 1, 0, 1))
    put(box(30, 31, 136, 56) | grow(L, 2) - box(0, 56, 160, 60), white)
    edge = grow(L, 1, False); put(edge | {(x + 1, y + 1) for x, y in edge}, black)
    ramp = [A[0], A[2], B[2], C[2]]; stops = [(36, 38), (43, 45), (50, 52)]
    def fire(x, y):
        n = sum(y >= b for a, b in stops)
        for a, b in stops:
            if a <= y < b: n += (x + y) & 1
        if (x, y - 1) not in L and n: n -= 1            # lit upper edge
        return ramp[n]
    put(L, fire)
    # GALAXY KNIGHT / DYNAMITES on a ribbon of night sky
    pink, night, cyan, _ = G
    R1 = {(x, y) for x, y in box(40, 56, 136, 80)}
    put(R1, night)
    put({(42, 60), (133, 58), (131, 64), (44, 65)}, white)
    m, w = ink('CABALLERO GALÁCTICO', 0, 0, name='game') if ES else ink('GALAXY KNIGHT', 0, 0, name='RetroSans'); h = max(y for x, y in m) + 1; m = {(x + 88 - w // 2, y + 57) for x, y in m}
    put(m, lambda x, y: white if y < 57 + h // 2 else cyan)
    D = word('DYNAMITES', 0, 0, MID, .64, .62, 3.0); w = max(x for x, y in D) + min(x for x, y in D) + 1; D = {(x + 88 - w // 2, y + 65) for x, y in D}
    put(grow(D, 1), night)
    put(D, lambda x, y: white if y < 70 or (x, y - 1) not in D and y < 74 else cyan if y < 74 or (y == 74 and x & 1) else pink)
    # Slanted gold pennant with a stepped lower shadow.
    sky4, _, red, gold = pals(TITLE_PAL)[4]
    m, w = ink('¡APARECE!' if ES else 'APPEARS!!', 0, 0, name='game', bold=1); X = 80 + (56 - w) // 2; m = {(x + X, y + 83) for x, y in m}
    put(box(80, 80, 136, 96), sky4)
    face = {(x, y) for y in range(81, 93)
            for x in range(84 - (y-81)//4, 135 - (y-81)//4)}
    put(grow(face, 1) | {(x, y+2) for x, y in face}, black)
    put(face, gold)
    put({(x, y) for x, y in face if y == 92 or (x-1,y) not in face}, red)
    put(m, black)
    return done


def title(R):
    s = Screen(R, [0x5218]); q = s.im.load(); at = s.at[0, 0x1800]; vm = s.pages[0]
    old, obj, new = pals(OLD_PAL), pals(OBJ_PAL), pals(TITLE_PAL); sky = rgb(SKY)
    T = {(x, y): old[at[y // 8 * 32 + x // 8] & 7][q[x, y]] for y in range(8, 104) for x in range(160)}
    T = {p: rgb('000000') if c == rgb('525252') else c for p, c in T.items()}; over = {}
    for x, y, t, p in reversed(LOGO_OBJ):
        for r in range(16):
            l, h = vm.v[0][t * 16 + r * 2], vm.v[0][t * 16 + r * 2 + 1]
            for c in range(8):
                v = (l >> 7 - c & 1) | (h >> 7 - c & 1) << 1
                if v: over[x + c, y + r] = obj[p][v]
    # leftovers of the Japanese lettering around the new one
    blue = {rgb('2994de'), rgb('00397b'), rgb('3108ee')}; pale = rgb('8bdeee'); wipe = {}
    for p in T:
        x, y = p; c = over.get(p, T[p])
        if 40 <= x < 90 and 80 <= y < 96 and (c in blue or c == pale):
            wipe[p] = rgb('ee0000') if any(over.get((x, j), T[x, j]) == rgb('ffbd00') for j in range(y, 100)) else sky
        elif 32 <= x < 40 and 56 <= y < 80 and (c in blue or c == pale) and x > 33.5 + (y - 68) * .6: wipe[p] = rgb('000000')
        elif 136 <= x < 144 and 56 <= y < 80 and c in blue: wipe[p] = rgb('ffffff')
        elif 44 <= x < 62 and 27 <= y < 31 and c[0] > 200 and c[1] < 80: wipe[p] = rgb('ffffff')
    T.update(wipe); done = paint_logo(T) | set(wipe)
    # sprites stay only where the original art still shows
    for x, y, t, p in LOGO_OBJ:
        for r in range(16):
            for c in range(8):
                if (x + c, y + r) in done:
                    for k in (0, 1):
                        o, i = vm.vp[0, t * 16 + r * 2 + k]; R.block(o)[i] &= ~(0x80 >> c)
    # every cell takes the palette that fits it best
    def dist(a, b): return 1 << 20 if (a == sky) != (b == sky) else sum((u - v) ** 2 for u, v in zip(a, b))
    for cy in range(1, 12):
        for cx in range(20):
            cell = [(x, y) for y in range(cy * 8, cy * 8 + 8) for x in range(cx * 8, cx * 8 + 8)]
            see = [p for p in cell if p in done or p not in over]; c0 = at[cy * 32 + cx] & 7
            if not any(p in done for p in cell) and c0 > 3: continue
            err = [sum(min(dist(T[p], c) for c in P) for p in see) for P in new]; b = min(range(8), key=lambda n: (err[n], n != c0))
            at[cy * 32 + cx] = at[cy * 32 + cx] & 0xf8 | b
            for p in cell: q[p] = min(range(4), key=lambda n: dist(T[p], new[b][n]))
    # --- the PUSH START plate: 10x2 tiles, 14..0B over 0A..01, copied into the map by the game
    vm = s.pages[0]; im = Image.new('P', (80, 16)); q2 = im.load(); cell = [(i, r, (0x14 if r == 0 else 0x0a) - i) for r in (0, 1) for i in range(10)]
    for i, r, t in cell:
        for y, row in enumerate(s.tile(vm, t, 0)):
            for x in range(8): q2[i * 8 + x, r * 8 + y] = row[x]
    ink = max((c for c in range(4) if c != q2[40, 2]), key=lambda c: sum(q2[x, y] == c for x in range(6, 74) for y in range(4, 12)))
    ImageDraw.Draw(im).rectangle((3, 2, 76, 13), fill=q2[40, 2])
    m = mask('PUSH START', 'RetroSans'); im.paste(ink, ((80 - m.width) // 2, 5), m)
    for i, r, t in cell:
        for y in range(8):
            row = [q2[i * 8 + x, r * 8 + y] for x in range(8)]
            for k in (0, 1):
                o, j = vm.vp[0, 0x1000 + t * 16 + y * 2 + k]; R.block(o)[j] = sum((v >> k & 1) << 7 - n for n, v in enumerate(row))
    return s


def title_palette(rom):
    """Raw patch: background palettes 0-3 of the title screen."""
    w = lambda c: sum((v * 31 + 127) // 255 << 5 * i for i, v in enumerate(c)).to_bytes(2, 'little')
    old, new = (b''.join(w(c) for p in pals(P[:4]) for c in p) for P in (OLD_PAL, TITLE_PAL))
    assert rom[TITLE_PAL_AT:TITLE_PAL_AT + 32] == old, 'title palette moved'
    rom[TITLE_PAL_AT:TITLE_PAL_AT + 32] = new


def continue_(R):
    s = Screen(R, [0x529d])
    s.fill(24, 20, 112, 24, 0)
    s.text(24, 24 + 3 * ES, 'CONTINUE?', 1, shadow=2, align='c', width=112, name='CannedPixels')
    s.fill(40, 69, 84, 46, 0)
    s.text(57, 74, 'Yeah!', 1, shadow=2, name='NanoPlus', bold=1)
    s.text(57, 98, 'Nope!', 1, shadow=2, name='NanoPlus', bold=1)
    return s


def gameover(R):
    s = Screen(R, [0x52d4])
    s.fill(23, 38, 114, 10, 2); s.fill(23, 48, 114, 8, 3)
    s.text(0, 39, 'GAME OVER', 1, line=0, align='c', width=160, name='CannedPixels', gap=1)
    return s


def filemenu(R):
    s = Screen(R, [0x52ff]); s.base = 0x1c00
    def row(y, t, x=16, w=99):
        s.fill(x - 2, y + 4, w, 15, 3); s.text(x, y + 8, t, 0, name='game', bold=0)
    s.fill(30, 99, 36, 16, 3); s.fill(98, 99, 30 + 16 * ES, 16, 3)
    o = 5 if ES else 0      # ¿Copiar? shares the tiles of Copiar
    s.text(40 + o, 104, 'Copy', 0, name='game'); s.text(104 + o, 104, 'Erase', 0, name='game')
    row(120, 'Copy it?', w=92); row(144, 'Erase it?', w=92)
    row(168, 'No save data.', w=128); row(192, 'Save broken.', w=128); row(216, 'Save failed.', w=128)
    return s


def player(R):
    s = Screen(R, [0x53ab])
    s.fill(16, 6, 128, 20, 0)
    s.text(0, 10, 'PLAYER SELECT', 3, shadow=1, align='c', width=160, name='NanoPlus', bold=1, vs={r: 2 for r in range(6, 12)})
    s.fill(33, 41, 76, 31, 1); s.fill(73, 97, 72, 31, 1)
    s.text(38, 42, 'GOEMON', 3, name='NanoPlus', bold=1); s.text(56, 58, 'START', 3, name='RetroSans')
    s.text(80, 104, 'EBISUMARU', 3, name='RetroSans'); s.text(104, 113, 'START', 3, name='RetroSans')
    return s


def boards(R):
    """Minigame scoreboards."""
    a = Screen(R, [0x4bc9]); y = 127
    for x, w, t in ((7, 29, 'TPO.' if ES else 'TIME'), (54, 27, 'sec'), (88, 24, 'PTOS.' if ES else 'SCORE'), (133, 20, '')):
        a.fill(x, y, w, 9, 0); t and a.text((x + 7) // 8 * 8, y + 2, t, 1, name='game')
    b = Screen(R, [0x4c01]); b.fill(16, 16, 32, 16, 1); b.fill(112, 16, 32, 16, 1)
    b.text(17, 20, 'TIME', 3, name='RetroSans', bold=1); b.text(120, 24, 'sec', 3, name='game', bold=1)
    c = Screen(R, [0x4c57]); c.fill(121, 90, 31, 12, 3); c.text(121, 93, 'LEFT', 0, align='c', width=31, name='game', bold=1)
    c.fill(24, 121, 24, 15, 0); c.fill(24, 121, 24, 1, 2); c.fill(40, 121, 8, 1, 1)
    for x in range(24, 48):
        for yy in range(121, 136): c.im.putpixel((x, yy), 2)
    c.text(24, 125, 'TRY', 3, line=0, align='c', width=24, name='game', bold=1)
    d = Screen(R, [0x4d81]); d.fill(16, 120, 41, 16, 1); d.fill(110, 120, 34, 16, 1); d.fill(16, 119, 41, 1, 3); d.fill(110, 119, 34, 1, 3); d.fill(16, 136, 41, 1, 3); d.fill(110, 136, 34, 1, 3)
    d.text(18, 124, 'TIME', 0, name='NanoPlus'); d.text(121, 128, 'sec', 0, name='game', bold=1)
    for t in (a, b, c, d): t.stable = True
    return [a, b, c, d]


def link(R):
    s = Screen(R, [0x4ed6])
    s.fill(4, 119, 150, 20, 0); s.text(0, 122, 'PLEASE WAIT...', 3, align='c', width=152, name='NanoPlus', bold=1)
    for b, y in ((0x1800, 150), (0x1c00, 6)):
        s.base = b; s.fill(25, y, 112, 20, 0); s.text(24, y + 4, 'LINK ERROR!', 3, align='c', width=112, name='NanoPlus', bold=1)
    m = Screen(R, [0x4f37])
    for i, t in enumerate(('Fireworks Kaboom', 'Wanko Soba Rush', 'Lucky Cat Twirl', 'Speedy Raft King', 'Odd Dancer Out')):
        m.fill(16, 7 + 24 * i, 134, 18, 0); m.text(16, 9 + 24 * i, t, 2, shadow=1, name='NanoPlus')
    m.fill(8, 128, 144, 14, 0); m.text(0, 131, 'Choose a game!', 3, align='c', width=160, name='RetroSans')
    m.base = 0x1c00
    m.fill(4, 0, 152, 12, 0); m.text(0, 2, 'Choose the same game!', 1, align='c', width=160, name='RetroSans')
    m.fill(12, 31, 136, 15, 0); m.text(0, 32, 'PLEASE WAIT...', 3, align='c', width=160, name='NanoPlus')
    return [s, m]


def hud(R):
    s = Screen(R, [0x505e])
    # The game replaces the tile at x=80 with a digit, keeping its flip bits.
    for base, x, t in ((0x1800, 65, 'FOE'), (0x1c00, 16, 'RYO'), (0x1c00, 120, 'OIL')):
        s.base = base; s.fill(x, 9, 15, 14, 1); s.text(x, 16, t, 3, align='c', width=14, name='game')
    return s


# clear N, W and X for the boss names: the fonts' own ones close up and read as H
CARD = {
    'N': '##....## ###...## ####..## ####..## ##.##.## ##.##.## ##..#### ##..#### ##...### ##....## ##....##',
    'W': '##....## ##....## ##....## ##....## ##.##.## ##.##.## ##.##.## ##.##.## ######## ###..### ##....##',
    'x': '##..## ##..## .####. ..##.. .####. ##..## ##..##',
    'n': '##..## ###.## ###.## ###### ##.### ##.### ##..##',
}


def card(s, x, y, t, ink):
    """Boss name, letter by letter, with the CARD shapes where there is one."""
    big = len(t) < 12; q = s.im.load()
    for c in t:
        if c == ' ': x += 6; continue
        g = CARD.get(c if big else c.lower())
        if g: px = [(i, j) for j, r in enumerate(g.split()) for i, v in enumerate(r) if v == '#']
        else:
            m = gfx.mask(c, 'NanoPlus' if big else 'RetroSans', bold=int(big)); k = m.load(); px = [(i, j) for j in range(m.height) for i in range(m.width) if k[i, j]]
        for i, j in px: q[x + i, y + j] = ink
        x += max(i for i, j in px) + 2


def bosses(R):
    out = []
    for a, ys, xs, small, col, xb, big in (
            (0x488d, 109, 8, 'Bonito-Flake Robo', (1, 1), 10, 'JUMBO NYARMOR X'),
            (0x49c3, 101, 16, 'Chilly-Toes Robo', (3, 1), 40, 'BRRNYAGO G'),
            (0x4aed, 109, 24, 'Valley Girl Robo', (3, 1), 40, 'NYAGAL W'),
            (0x50fd, 109, 16, 'Science Escape Robo', (3, 1), 38, 'ROCKAT V3'),
            (0x519d, 109, 8, 'Conquest Kitty King Robo', (3, 1), 8, 'DADAN DYNAMITES ZX')):
        if ES:
            small = 'Robot ' + {'JUMBO NYARMOR X': 'Sabor Atún', 'BRRNYAGO G': 'Friolento', 'NYAGAL W': 'Chica Fashion', 'ROCKAT V3': 'Escape Científico'}.get(big, 'Nya-Rey de la Conquista')
            col = col[::-1]; big = {'NYAGAL W': 'NYAGYARU W', 'ROCKAT V3': 'COHEGATO V3'}.get(big, big); xb = {'NYAGYARU W': 42, 'COHEGATO V3': 40}.get(big, xb)
        s = Screen(R, [a]); q = s.im.load()
        s.small = small
        rows = [y for y in range(96, 150) if any(q[x, y] for x in range(160))]
        s.box = rows[0], rows[-1]; s.rows = rows; out.append((s, xs, small, col, xb, big))
    res = []
    for s, xs, small, col, xb, big in out:
        y0, y1 = s.box; y0 = max(y0, y1 - 27)
        s.fill(0, y0, 160, y1 - y0 + 1, 0)
        n, r = small.split(' ', 1) if ES else small.rsplit(' ', 1)
        Y = (y1 - 11) // 8 * 8; _, _, w, _ = s.text(xs, Y - 8, n, col[0], name='game'); s.text(xs + w + 5, Y - 8, r, col[1], name='game')
        if ES: card(s, xb, Y + 2, big, 2)
        else: s.text(xb, Y + 2, big, 2, name='NanoPlus' if len(big) < 12 else 'RetroSans', bold=1 if len(big) < 12 else 0)
        # Only palette 6 stays hidden during the silhouette. RC5 extends
        # this palette over every cell containing the new name.
        for y in range(Y - 8, Y + 16, 8):
            for x in range(0, 160, 8):
                if s.im.crop((x, y, x + 8, y + 8)).getbbox():
                    s.pal(x, y, 8, 8, 6)
        res.append(s)
    return res


def rules(R):
    P = [0x4fe1, 0x4ffa, 0x5013, 0x502c, 0x5045]; s = Screen(R, [0x4fb0], P); T = dict(name='game', bold=1)
    def ln(p, y, x, t, w=153, ink=1):
        s.p = p; s.fill(x, y, w - x, 16, 0); s.pal(x, y, min(w, 152) - x, 16, 5); s.text(x + 2, y + 6, t, ink, **T)
    s.p = 0
    ln(0, 88, 24, 'Pad:', 80); ln(0, 104, 24, 'Button:', 64); ln(0, 120, 24, 'Button:', 64)
    for y, x in ((88, 96), (104, 80), (120, 80)): ln(0, y, x, 'fireworks')
    ln(1, 96, 24, 'Pad: move raft'); ln(1, 112, 24, 'Button: row!')
    ln(2, 88, 24, 'Left: pick left'); ln(2, 104, 24, 'Up/Dn: pick middle'); ln(2, 120, 24, 'Right: pick right')
    for y, a, b in ((88, 'Pad: mash it!!', 'Pad: pick left'), (104, 'Button: mash it!!', 'Button: middle'), (120, 'Button: mash it!!', 'Button: right')):
        ln(3, y, 32, a); ln(4, y, 32, b)
    return s


def results(R):
    out = []
    for tiles, a, b in ((0x54ae, 0x5503, 0x551c), (0x5535, 0x5578, 0x5591)):
        s = Screen(R, [tiles], [a, b]); K = (0, 0x1800), (1, 0x1800); src = s.orig[K[0]].load()
        paper = 0 if a == 0x5503 else 1
        grad = {y: (src[92, y], src[93, y], src[92, y + 1], src[93, y + 1]) for y in range(8, 40, 2)}
        s.p = 0; ImageDraw.Draw(s.im).polygon([(13, 8), (60, 5), (146, 5), (152, 42), (6, 42)], fill=paper)
        clean = s.im.copy()
        s.p = 1; cells = [(x, y) for y in range(9) for x in range(20) if y < 4 or (a == 0x5503 and y < 7 and x < 13) or (a != 0x5503 and (y < 6 or (y < 9 and (x < 6 or x > 13))))]
        for x, y in cells:
            s.im.paste(clean.crop((x * 8, y * 8, x * 8 + 8, y * 8 + 8)), (x * 8, y * 8)); s.at[K[1]][y * 32 + x] = s.at[K[0]][y * 32 + x]
        if a == 0x5503: s.fill(104, 32, 46, 6, paper)
        for p, word in ((0, '¡FELICIDADES!' if ES else 'CONGRATS!'), (1, '¡BRAVO!' if ES else 'BRAVO!')):
            s.p = p; h = 32; sx = (0.8 if p == 0 else 1.2) if ES else 0.94 if p == 0 else 1.3
            W = sum(int(BIG[c][0] * sx) for c in word); x = (160 - W) // 2; q = s.im.load()
            for c in word:
                w, sh = BIG[c]; w2 = int(w * sx); m = strokes([[(u * sx, v * h / 22) for u, v in l] for l in sh], w2, h, 4.4 if ES and p == 0 else 5.4).load()
                for j in range(h):
                    for i in range(w2):
                        if m[i, j] and x + i < 160:
                            g = grad[min(38, 8 + j // 2 * 2)]; q[x + i, 7 + j] = g[(j & 1) * 2 + (x + i & 1)]
                x += w2
        out.append(s)
    return out


CREDITS = {
    0x5a4d: [(0x5ac8, None, ['STAFF']), (0x5af3, 'Director', ['Keita Kawaminami']), (0x5b0c, 'Program', ['Hideki Yanagihara', 'Takanori Mori', 'Kouki Maekawa']),
             (0x5b25, 'Program', ['Masanori Nagata', 'Shingo Murakami']), (0x5b3e, 'Graphics', ['Keita Kawaminami', 'Atsushi Sasakura']), (0x5b57, 'Graphics', ['Shogo Hayashi', 'Miwa Matsuoka'])],
    0x5a7e: [(0x5b70, 'Product Design', ['Rieko Taya', 'Hideki Koide', 'Hideaki Shinkawa']), (0x5b89, 'Sound Producer', ['Tomoya Tomita']),
             (0x5ba2, 'Producers', ['Etsunobu Ebisu', 'Keita Kawaminami']), (0x5bbb, 'Executive Producer', ['Shigeharu Umezaki'])],
    0x5aa3: [(0x5be6, 'Produced by', ['Konami Computer', 'Entertainment Kobe']), (0x5bff, None, ['KONAMI CO., LTD.']), (0x5c18, None, ['THE END'])],
}


def credits(R):
    out = []
    for tiles, pages in CREDITS.items():
        s = Screen(R, [tiles], [p for p, r, n in pages])
        for i, (p, role, names) in enumerate(pages):
            s.p = i; s.fill(0, 16, 160, 112, 3); at = s.at[i, 0x1800]
            y = 24
            if role: s.text(8, y, role, 1, name='game', bold=1)
            y = 48 if role else 64
            for n in names:
                s.text(0, y, n, 0, align='c' if not role else 'r', width=160 if not role else 152, name='NanoPlus' if len(n) < 18 else 'RetroSans', bold=0 if role else 1); y += 24 if tiles != 0x5aa3 else 16
        out.append(s)
    return out


class Sheet:
    """A sprite block, edited as a sheet of 8x16 tiles."""
    def __init__(s, R, lst, key):
        s.o = [o for o in R.L[lst] if R.d[o:o + 3] == bytes((key[0], key[1] & 255, key[1] >> 8))]
        s.R = R; s.im = gfx.sprite_sheet(R.block(s.o[0]))
    fill = Screen.fill; text = Screen.text
    def commit(s, name):
        for o in s.o: b = s.R.block(o); b[:] = gfx.sheet_bytes(s.im, len(b) // 16)
        return 0, 0
    def show(s, path): s.im.resize((s.im.width * 4, s.im.height * 4), 0).convert('RGB').save(path)


def signs(R):
    """Area banners on the map: 16x64, text turned a quarter; built from four 16x16 pieces, the last two shared."""
    s = Sheet(R, 0x4114, (0x15, 0x4147))
    def at(t): return t // 2 % 16 * 8, t // 32 * 16
    def write(pieces, name, ink, bg, area):
        im = Image.new('P', (64, 16), bg)
        if ES:      # the shared half says LANDIA: SURLANDIA, NIEVELANDIA...
            m = mask(name, 'game'); im.paste(ink, (31 - m.width, 4), m)
            m = mask('LAND', 'game'); im.paste(ink, (32, 4), m); x = 33 + m.width; im.paste(ink, (x, 4, x + 1, 11)); im.paste(ink, (x + 2, 4), mask('A', 'game'))
        else:
            m = mask(name, 'game', bold=len(name) < 5); im.paste(ink, (6 + (24 - m.width) // 2, 4), m)
            m = mask('AREA', 'game'); im.paste(ink, (36, 4), m)
        im = im.rotate(-90, expand=True)            # reads downwards
        for k, t in enumerate(pieces):
            if k > 1 and not area: break
            X, Y = at(t); y0, y1 = (4 if k == 0 else 0), (12 if k == 3 else 16)
            s.im.paste(im.crop((2, k * 16 + y0, 14, k * 16 + y1)), (X + 2, Y + y0))
    if ES: N = 'SOUTH', 'SNOW', 'MEDIO', 'ABAJO', 'LUNA', 'COSMO'
    else: N = 'SOUTH', 'SNOW', 'MID', 'UNDER', 'MOON', 'SPACE'
    write((0x20, 0x24, 0x28, 0x2c), N[0], 3, 2, 1); write((0x30, 0x34), N[1], 3, 2, 0); write((0x38, 0x3c), N[2], 3, 2, 0)
    write((0x40, 0x44), N[3], 3, 2, 0); write((0x48, 0x4c, 0x50, 0x54), N[4], 1, 3, 1); write((0x58, 0x5c), N[5], 1, 3, 0)
    return s


def sprites(R):
    out = []
    # minigame start / stop boards: 48x32 made of a top and a bottom strip
    s = Sheet(R, 0x4bbc, (0x1b, 0x42b5))
    def strip(tiles): return [(t // 2 % 16 * 8, t // 32 * 16) for t in tiles]
    for top, bot, t in ((range(0x2, 0xe, 2), range(0x10, 0x1c, 2), 'START!'), (range(0x1c, 0x28, 2), range(0x28, 0x34, 2), 'STOP!')):
        im = Image.new('P', (48, 32)); cells = strip(top) + strip(bot)
        for i, (x, y) in enumerate(cells): im.paste(s.im.crop((x, y, x + 8, y + 16)), (i % 6 * 8, i // 6 * 16))
        ImageDraw.Draw(im).rectangle((0, 7, 47, 23), fill=3)
        m = mask(t, 'NanoPlus'); im.paste(1, ((48 - m.width) // 2, 9), m)
        for i, (x, y) in enumerate(cells): s.im.paste(im.crop((i % 6 * 8, i // 6 * 16, i % 6 * 8 + 8, i // 6 * 16 + 16)), (x, y))
    out.append(s)
    for lst in (0x49e8, 0x4a1f):
        s = Sheet(R, lst, (0x1f, 0x4e49)); s.fill(47, 32, 25, 9, 0); s.fill(72, 40, 24, 8, 0)
        s.text(47, 32, 'HIT!', 3, name='game', bold=1, align='c', width=24); s.text(72, 40, 'HIT!', 3, name='game', bold=1, align='c', width=24); out.append(s)
    for lst in (0x488d, 0x48ef):
        s = Sheet(R, lst, (0x1f, 0x4a29)); s.fill(16, 48, 24, 16, 0)
        s.text(16, 48, 'AIM', 3, name='game', bold=1, align='c', width=24); s.text(16, 56, 'HERE', 3, name='game', align='c', width=24); out.append(s)
    s = Sheet(R, 0x598e, (0x21, 0x76ef))
    s.fill(3, 27, 50, 17, 3); s.fill(59, 19, 50, 17, 3)
    s.text(0, 30, 'LAUNCH', 0, name='NanoPlus', align='c', width=56); s.text(56, 22, 'SLEEP', 0, name='NanoPlus', align='c', width=56); out.append(s)
    s = Sheet(R, 0x53ab, (0x20, 0x5481)); s.fill(66, 2, 28, 12, 1); s.text(64, 5, 'OK!!', 3, name='RetroSans', align='c', width=32); out.append(s)
    return out


def raw(rom):
    """Uncompressed tiles: the pause bar at 17:56A0 (rows of 16 tiles)."""
    o = 0x16 * 0x4000 + 0x56a0
    im = gfx.sprite_sheet(bytes(rom[o:o + 512]), False)
    d = ImageDraw.Draw(im); d.rectangle((32, 1, 79, 15), fill=1)
    m = mask('PAUSE', 'RetroSans', bold=1, gap=1); im.paste(3, (56 - m.width // 2, 5), m)
    plain = bytes(rom[o + 7 * 16:o + 8 * 16]); b = gfx.sheet_bytes(im, 32, False)
    for t in (4, 5, 6, 7, 8, 9, 20, 21, 22, 23, 24, 25): rom[o + t * 16:o + t * 16 + 16] = b[t * 16:t * 16 + 16]
    # button hints beside the bar once a stage can be left (tiles 62-6F, 72-7F; 70/71 are overlap variants), label cells 4 -> 5
    s = Image.new('P', (112, 16)); w = 0x17 * 0x4000 + 0x1b00
    for y, a, t in ((0, 'SELECT', 'AREA MAP'), (8, 'D-PAD', 'SWITCH HERO')):
        m = mask(a, 'game', bold=0); assert m.width <= 39, m.width; s.paste(2, (2, y + 1), m)
        m = mask(t, 'game', bold=0); assert m.width <= 71, m.width; s.paste(3, (41, y + 1), m)
    q = s.load()
    for i in range(28):
        x, y = i % 14 * 8, i // 14 * 8; n = b''.join(bytes((sum((q[x + c, y + r] & 1) << 7 - c for c in range(8)), sum((q[x + c, y + r] >> 1) << 7 - c for c in range(8)))) for r in range(8))
        a = o + (34 + i % 14 + i // 14 * 16) * 16; rom[a:a + 16] = n
        if i == 14 + 9: rom[o + 48 * 16:o + 49 * 16] = n
    # tile 47 was both filler and part of the word: the filler moves to 71, whose one other use becomes blank
    rom[o + 49 * 16:o + 50 * 16] = plain; assert rom[w + 0x80 + 32 + 15] == 0x71; rom[w + 0x80 + 32 + 15] = rom[w + 0x80 + 0x40 + 32 + 15] = 0
    for c in (*range(7), *range(13, 20)): assert rom[w + c] == 0x47; rom[w + c] = 0x71
    for v, r in ((1, 0), (2, 0), (3, 0), (3, 1)):
        a = w + v * 0x80 + 0x40 + r * 32 + 10; assert rom[a - 1:a + 1] == b'\x09\x08'; rom[a] = 9
    # second, uncompressed copy of the status bar tiles
    a = 0x17 * 0x4000 + 0x1680; assert rom[a:a + 8].hex() == '0000fefe1010fefe'
    rom[a:a + 16] = hud_r()


def hud_r():
    rows = ('        ', '######  ', '##   ## ', '##   ## ', '######  ', '##  ##  ', '##   ## ', 'oo   oo ')
    return b''.join(bytes(sum((' .o#'.index(c) >> b & 1) << 7 - i for i, c in enumerate(r)) for b in (0, 1)) for r in rows)


def pictures(R):
    """Intro picture labels and shop signs."""
    a = Screen(R, [0x5661]); b = Screen(R, [0x5698])
    for s, x, t in ((a, 9, 'SOUTH'), (b, 140, 'SNOW')):
        s.fill(x + 1, 12, 12, 24, 3); m = mask(t, 'game').convert('L').rotate(-90, expand=True).convert('1')
        s.im.paste(0, (x + 4, 12 + (24 - m.height) // 2 + ((1 if ES else 2) if t == 'SNOW' else 0)), m)
    for s, x, y, t in ((a, 144, 64, 'G'), (b, 3, 3, 'E')):
        if t == 'E': s.fill(2, 2, 14, 14, 3); ImageDraw.Draw(s.im).rectangle((1, 3, 7, 13), outline=1); s.text(3, 5, 'E', 1, name='game'); continue
        ImageDraw.Draw(s.im).rectangle((x, y, x + 12, y + 12), fill=3, outline=1); s.text(x, y + 3, t, 1, name='RetroSans', align='c', width=14)
    c = Screen(R, [0x4650]); c.fill(18, 54, 11, 13, 2); c.fill(34, 54, 11, 13, 2)
    c.text(18, 56, 'GA', 3, name='game', bold=0); c.text(35, 56, 'ME', 3, name='game', bold=0)
    d = Screen(R, [0x469f]); d.fill(58, 51, 44, 10, 2); d.text(58, 52, 'LINK', 3, name='RetroSans', gap=1, align='c', width=44)
    return [a, b, c, d]


def score(R):
    """Minigame score sheet: six row maps kept in WRAM (solo x4, link x2), and the hanging result boards."""
    s = Screen(R, [0x4dfd], [0x4e83, 0x4e91, 0x4e9f, 0x4ead, 0x4ebb, 0x4ec9, None], staged=7)
    s.fill(61, 4, 5, 9, 0)
    e = s; e.fill(66, 2, 31, 12, 0); e.fill(64, 0, 36, 1, 2); e.fill(64, 1, 36, 1, 3); e.fill(64, 14, 36, 1, 3); e.text(64, 5, 'SCORE', 2, align='c', width=31, name='game', bold=0)
    head = s.im.crop((56, 0, 104, 16))
    s.p = 6; s.im.paste(head, (56, 0))
    for p in range(6):
        s.p = p; s.im.paste(head, (56, 0)); w = (64, 48)[p & 1]
        rows = [('GOAL', 'GOEMON')[r] if r < 2 else 'BEST' for r in range(3)]
        if p in (2, 3): rows[1] = 'EBISUMARU'
        if p > 3: rows[:2] = 'RIVAL', 'YOU'
        for i, t in enumerate(rows):
            y = 24 + 32 * i; s.fill(16, y, w, 16, 0); big = mask(t, 'NanoPlus').width <= w - 2
            f = dict(name='NanoPlus') if big else dict(name='RetroSans') if mask(t, 'RetroSans').width <= w else dict(name='game')
            s.text(16, y + (2 if big else 5), t, 2, align='c', width=w, **f)
        if p < 4:
            s.fill(16, 120, 48, 16, 0); s.text(16, 122 + 2 * ES, 'PRIZE', 2, align='c', width=48, name='NanoPlus')
            s.fill(128, 120, 16, 16, 0); s.text(128, 126, 'RYO', 2, align='c', width=16, name='game')
        else:
            for x, t in ((56, 'WIN'), (120, 'LOSE')): s.fill(x, 120, 24, 16, 0); s.text(x, 125, t, 2, align='c', width=24, name='game', bold=1)
            for i, t in enumerate(('CONTINUE', 'OTHER GAME', 'QUIT')): s.fill(56, 160 + 16 * i, 72, 16, 0); s.text(56, 165 + 16 * i, t, 2, name='RetroSans')
    s.p = 0
    # boards (8x16 sprites)
    rec = {}
    for vb in (0, 1): o, i = s.pages[0].vp[vb, 0]; rec[vb] = o
    a = R.block(rec[0]); im = gfx.sprite_sheet(a)
    def wood(img, x, y, w, col):
        for j in range(1, 15):
            v = im0[col, y + j]
            for i in range(w): img.putpixel((x + i, y + j), v)
    im0 = im.copy().load()
    def board(cells, y0, t, col, name='NanoPlus', bold=0):
        b = Image.new('P', (len(cells) * 8, 16))
        for i, (cx, cy) in enumerate(cells): b.paste(im.crop((cx, cy, cx + 8, cy + 16)), (i * 8, 0))
        for j in range(1, 15):
            for i in range(b.width): b.putpixel((i, j), im0[col[0], col[1] + j])
        m = mask(t, name, bold=bold); b.paste(1, ((b.width - m.width) // 2, 8 - m.height // 2), m)
        for i, (cx, cy) in enumerate(cells): im.paste(b.crop((i * 8, 0, i * 8 + 8, 16)), (cx, cy))
    line = lambda c0, n, r: [((r * 16 + c0 + i) % 16 * 8, (r * 16 + c0 + i) // 16 * 16) for i in range(n)]
    board(line(8, 8, 0), 0, 'CLEAR!', (63, 0)); board(line(4, 7, 1), 0, 'FAILED', (102, 16))
    board(line(13, 6, 1), 0, 'WIN!!', (102, 16)); board(line(4, 4, 2), 0, 'LOSE', (30, 32), 'RetroSans', 1); board(line(8, 8, 2), 0, 'DRAW', (63, 32))
    ImageDraw.Draw(im).rectangle((48, 48, 111, 63), fill=2); m = mask('NEW RECORD', 'game', bold=1); im.paste(1, (48 + (64 - m.width) // 2, 52), m)
    a[:] = gfx.sheet_bytes(im, len(a) // 16)
    a = R.block(rec[1]); im = gfx.sprite_sheet(a); b = Image.new('P', (16, 32), 3); b.paste(im.crop((32, 0, 48, 16)), (0, 0)); b.paste(im.crop((104, 0, 120, 16)), (0, 16))
    ImageDraw.Draw(b).rectangle((0, 8, 15, 23), fill=3); m = mask('RYO', 'game'); b.paste(1, (0, 15), m)
    im.paste(b.crop((0, 0, 16, 16)), (32, 0)); im.paste(b.crop((0, 16, 16, 32)), (104, 0)); a[:] = gfx.sheet_bytes(im, len(a) // 16)
    return s


def money(R):
    """The one-tile ryo sign in the status bar and on the file boxes becomes R."""
    hud = ('        ', '######  ', '##   ## ', '##   ## ', '######  ', '##  ##  ', '##   ## ', 'oo   oo ')
    box = ('########', '#     ##', '#  ##  #', '#  ##  #', '#     ##', '#  #  ##', '#  ##  #', '########')
    for l, jobs in R.L.items():
        for o in jobs:
            k = R.d[o], R.d[o + 1] | R.d[o + 2] << 8
            for key, at, art in (((0x13, 0x5ac1), 0x420, hud), ((0x20, 0x557a), 0x30, box)):
                if k == key:
                    for y, r in enumerate(art):
                        v = [' .o#'.index(c) for c in r]
                        R.block(o)[at + 2 * y:at + 2 * y + 2] = bytes(sum((c >> b & 1) << 7 - i for i, c in enumerate(v)) for b in (0, 1))
    return []


def gallery(R):
    """The gallery maps hold ready-drawn '001:-----' cells; blank them, the proportional text draws all of it."""
    for l in (0x53f4, 0x5427, 0x5434):
        for o in R.L[l]:
            if R.d[o] != 0x20 or R.d[o + 3] != 4 or R.d[o + 4:o + 6] != b'\x00\xd5': continue
            b = R.block(o)
            for i, v in enumerate(b):
                if v in (0x0d, 0x0e, 0xd1, 0xf1): b[i] = 6
    return []


def tally(R):
    """After the ending: lucky cat tally banner, and the PERFECT stamp (80x48, tilted, cut into three 16-row strips)."""
    s = Screen(R, [0x5459], [0x409c], staged=5); s.base = 0x1800
    s.fill(18, 4, 124, 18, 3); s.text(18, 7 + 2 * ES, 'LUCKY CATS', 0, name='NanoPlus', bold=1, gap=1, align='c', width=124)
    t = Sheet(R, 0x5459, (0x20, 0x603a)); im = t.im
    cells = [(c, 17 + 8 * i, 0) for i, c in enumerate(range(8, 14))] + [(c, 1 + 8 * i, 16) for i, c in enumerate(range(14, 22))] + [(c, 1 + 8 * i, 32) for i, c in enumerate(range(22, 29))]
    at = lambda c: (c % 16 * 8, c // 16 * 16)
    st = Image.new('P', (80, 48)); st.putpalette(im.getpalette())
    for c, x, y in cells: X, Y = at(c); st.paste(im.crop((X, Y, X + 8, Y + 16)), (x, y))
    import math
    q = st.load(); m = mask('PERFECT', 'RetroSans', gap=1); mp = m.load(); cx, cy = 33.2, 23.9; a = math.atan(0.5); sx, sy = 48 / m.width, 12 / m.height
    ink = set()
    for y in range(48):
        for x in range(80):
            u = (x + .5 - cx) * math.cos(a) - (y + .5 - cy) * math.sin(a); v = (x + .5 - cx) * math.sin(a) + (y + .5 - cy) * math.cos(a)
            if abs(u) < 25.4 and abs(v) < 9.4: q[x, y] = 0
            hit = 0
            for du in (-.3, .3):
                for dv in (-.3, .3):
                    i, j = math.floor((u + du + 24) / sx), math.floor((v + dv + 6) / sy)
                    hit += 0 <= i < m.width and 0 <= j < m.height and mp[i, j] != 0
            if hit >= 2: ink.add((x, y))
    for x, y in ink: q[x, y] = 2
    for c, x, y in cells: im.paste(st.crop((x, y, x + 8, y + 16)), at(c))
    os.makedirs(os.path.join(gfx.ROOT, 'work'), exist_ok=True)
    st.convert('RGB').resize((480, 288), 0).save(os.path.join(gfx.ROOT, 'work', 'stamp.png'))
    return [s, t]


def streets(R):
    """Signs built from level tiles. The same tiles sit in many tile blocks, so they are found by content (hashes in signs.json)."""
    import hashlib, json
    S = json.load(open(os.path.join(gfx.ROOT, 'tools', 'signs.json')))
    where = {}; jobs = {}
    for l in R.L.values():
        for o in l:
            if R.d[o] < 0xf0: jobs.setdefault(R.d[o:o + 3], []).append(o)
    for k, os_ in jobs.items():
        b = bytes(R.B[k[0] * 0x4000 + (k[1] | k[2] << 8) - 0x4000])
        for i in range(0, len(b) - 15, 16): where.setdefault(hashlib.md5(b[i:i + 16]).hexdigest()[:12], []).append((k, i, b[i:i + 16]))
    def px(b): return [[(b[2 * y] >> 7 - x & 1) | (b[2 * y + 1] >> 7 - x & 1) << 1 for x in range(8)] for y in range(8)]
    def put(h, rows, only=lambda k: True):
        n = b''.join(bytes((sum((v & 1) << 7 - i for i, v in enumerate(r)), sum((v >> 1) << 7 - i for i, v in enumerate(r)))) for r in rows)
        for k, i, old in where[h]:
            if not only(k): continue
            for o in jobs[k]: R.block(o)[i:i + 16] = n
    def sign(name, draw):
        g = S[name]; im = Image.new('P', (len(g[0]) * 8, len(g) * 8)); q = im.load()
        for r, row in enumerate(g):
            for c, (h, fl) in enumerate(row):
                t = px(where[h][0][2])
                for y in range(8):
                    for x in range(8): q[c * 8 + x, r * 8 + y] = t[7 - y if fl & 2 else y][7 - x if fl & 1 else x]
        draw(im, ImageDraw.Draw(im)); q = im.load(); seen = {}; twin(g, q)
        for r, row in enumerate(g):
            for c, (h, fl) in enumerate(row):
                n = [[q[c * 8 + (7 - x if fl & 1 else x), r * 8 + (7 - y if fl & 2 else y)] for x in range(8)] for y in range(8)]
                assert seen.setdefault(h, n) == n, (name, 'shared tile drawn two ways'); put(h, n)
    # other towns redraw the same signs with shuffled colour indices: match by shape, work out the index mapping per block
    def canon(p): m = {}; return tuple(m.setdefault(v, len(m)) for r in p for v in r)
    shape = {}
    for h, l in where.items():
        c = canon(px(l[0][2]))
        if max(c) > 0: shape.setdefault(c, []).append(h)
    def twin(g, q):
        found = {}
        for r, row in enumerate(g):
            for c, (h, fl) in enumerate(row):
                p = px(where[h][0][2]); new = [[q[c * 8 + (7 - x if fl & 1 else x), r * 8 + (7 - y if fl & 2 else y)] for x in range(8)] for y in range(8)]
                if new == p: continue
                for h2 in shape[canon(p)]:
                    if h2 == h: continue
                    for k, i, b in where[h2]:
                        m = {u: v for ro, rn in zip(p, px(b)) for u, v in zip(ro, rn)}; found.setdefault(k, []).append((i, m, new))
        for k, l in found.items():
            if len(l) < 2: continue
            full = {}
            for i, m, new in l: full.update(m)
            free = [v for v in range(4) if v not in full.values()]
            for v in range(4):
                if v not in full: full[v] = free.pop(0) if free else v
            for i, m, new in l:
                m = {**full, **m}; n = b''.join(bytes((sum((m[v] & 1) << 7 - x for x, v in enumerate(ro)), sum((m[v] >> 1) << 7 - x for x, v in enumerate(ro)))) for ro in new)
                for o in jobs[k]: R.block(o)[i:i + 16] = n
    def word(im, t, x, y, w, ink, **k): m = mask(t, **k); im.paste(ink, (x + (w - m.width) // 2, y), m)
    def inn(im, d):
        # hand-drawn, 11 pixels wide: the font's INN fills the whole 14 pixel curtain
        d.rectangle((1, 2, 14, 15), fill=2)
        for y, r in enumerate(('#.#..#.#..#', '#.#..#.#..#', '#.##.#.##.#', '#.##.#.##.#', '#.#.##.#.##', '#.#.##.#.##', '#.#..#.#..#', '#.#..#.#..#')):
            for x, c in enumerate(r):
                if c == '#': im.putpixel((2 + x, 6 + y), 0)
    T35 = dict(P='## # ### #  #  ', O='#### ## ## ####', S=' ###   #   ### ', A=' # # ##### ## #', D='## # ## ## ### ', L='#  #  #  #  ###', I='### #  #  # ###')
    def tiny(w, rows=5):       # 3x5 letters side by side -> strings
        return [' '.join(T35[c][3 * y:3 * y + 3] for c in w) for y in range(5)]
    def stamp(im, rows, x, y, ink):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == '#': im.putpixel((x + i, y + j), ink)
    if ES:
        def inn(im, d): d.rectangle((1, 2, 14, 15), fill=2); stamp(im, tiny('POS'), 2, 4, 0); stamp(im, tiny('ADA'), 2, 10, 0)
    def shop(im, d): d.rectangle((2, 2, 29, 2), fill=0); d.rectangle((0, 3, 31, 14), fill=0); word(im, 'SHOP', 0, 5, 32, 3, name='RetroSans')
    def shop2(im, d): d.rectangle((0, 0, 31, 7), fill=0); word(im, 'SHOP', 0, 0, 32, 3, name='RetroSans')
    def food(im, d):
        d.rectangle((1, 0, 14, 14), fill=1); d.rectangle((17, 0, 30, 14), fill=1)
        # hand-drawn, 11 pixels per curtain, so the word clears both outer edges
        for left, rows in ((3, ('##### .### ', '##    ## ##', '##    ## ##', '####  ## ##', '##    ## ##', '##    ## ##', '##    ## ##', '##    .### ')),
                           (18, ('.###  #### ', '## ## ## ##', '## ## ## ##', '## ## ## ##', '## ## ## ##', '## ## ## ##', '## ## ## ##', '.###  #### '))):
            for y, r in enumerate(rows):
                for x, c in enumerate(r):
                    if c == '#': im.putpixel((left + x, y), 3)
    def library(im, d): d.rectangle((2, 2, 45, 19), fill=3); word(im, 'LIBRARY', 1, 8, 46, 1, name='RetroSans')
    if ES:
        def shop(im, d): d.rectangle((2, 2, 29, 2), fill=0); d.rectangle((0, 3, 31, 14), fill=0); word(im, 'TIENDA', 0, 5, 32, 3, name='game')
        def shop2(im, d): d.rectangle((0, 0, 31, 7), fill=0); word(im, 'TIENDA', 0, 0, 32, 3, name='game')
        def food(im, d):
            d.rectangle((1, 0, 14, 14), fill=1); d.rectangle((17, 0, 30, 14), fill=1)
            stamp(im, ('### ### #  #', '#   # # #  #', '#   # # ## #', '##  # # ## #', '#   # # # ##', '#   # # # ##', '#   # # #  #', '#   ### #  #'), 2, 0, 3)
            stamp(im, ('###   ## ', '#  # #  #', '#  # #  #', '#  # #  #', '#  # ####', '#  # #  #', '#  # #  #', '###  #  #'), 19, 0, 3)
        def library(im, d): d.rectangle((2, 2, 45, 19), fill=3); word(im, 'BlBLlOTECA', 1, 8, 46, 1, name='game')
    for n, f in (('inn', inn), ('shop', shop), ('food', food), ('library', library), ('shop2', shop2), ('food2', food)): sign(n, f)
    # doorway plates, one tile per character: 入口 and 出口 (both leave the town) -> EX/IT, 出入口 -> arrows/EX/IT.
    # 出 is thus EX in the towns, but arrows in the two tile sets whose plates have all three characters
    THREE = ((0x3a, 0x67f3), (0x3b, 0x4260))
    arrows = (' #    # ', '##    ##', '########', '##    ##', ' #    # ', '        ', '        ', '        ')
    ex = ('        ', '### # # ', '#   # # ', '##   #  ', '#   # # ', '### # # ', '        ', '        ')
    it = ('        ', ' # ###  ', ' #  #   ', ' #  #   ', ' #  #   ', ' #  #   ', '        ', '        ')
    if ES:      # SA/LI/DA over the two tiles
        c = [r + ' ' for r in tiny('SA') + ['       '] + tiny('LI')[:3] + tiny('LI')[4:] + ['       '] + tiny('DA')]; ex, it = c[:8], c[8:]
    b = bytes(R.B[0x30 * 0x4000 + 0x59ce - 0x4000])
    for off, a in ((0x6d0, None), (0x6f0, ex), (0x6e0, it)):
        h = hashlib.md5(b[off:off + 16]).hexdigest()[:12]
        three = lambda k: (k[0], k[1] | k[2] << 8) in THREE
        assert {(k[0], k[1] | k[2] << 8) for k, _, _ in where[h] if three(k)} == set(THREE)
        for t in (False, True): put(h, [[0 if c == '#' else 3 for c in r] for r in a or (arrows if t else ex)], lambda k: three(k) == t)
    return []


SCREENS = [title, continue_, gameover, filemenu, player, boards, link, hud, bosses, rules, results, credits, signs, sprites, pictures, score, money, gallery, tally, streets]


def apply(rom, S, warn, only=None, show=None):
    base = open(os.path.join(gfx.ROOT, 'rom.gbc'), 'rb').read(); R = Rom(base)
    for fn in SCREENS:
        if only and fn.__name__ not in only: continue
        s = fn(R)
        for t in s if isinstance(s, list) else [s]:
            if t is None: continue
            k = f'{fn.__name__}{s.index(t) if isinstance(s, list) else ""}'
            if show: show(k, t)
            try: r = t.commit(k)
            except SystemExit as e: warn.append(str(e)); continue
            print('  gfx %-14s %3d tiles freed, %3d left' % ((k,) + r))
    if not only:
        import field_art
        field_art.apply(R, rom)
    # free space: bank 3F, then the blank tail of every other graphics bank and of the script bank
    pos = {}
    for k in [0x3f, 0x3e] + list(range(0x10, 0x3c)):
        o = (k - 1) * 0x4000 + 0x4000; e = o + 0x4000
        while e > o and rom[e - 1] == 255: e -= 1
        e += 32 if e > o else 0
        if o + 0x4000 - e > 256: pos[k] = 0x4000 + e - o
    start = dict(pos)
    def alloc(b):
        fit = [k for k in pos if pos[k] + len(b) <= 0x8000]
        if not fit: raise SystemExit('no room for graphics')
        k = min(fit, key=lambda k: (k in (0x3e, 0x3f), 0x8000 - pos[k])); a = pos[k]; o = (k - 1) * 0x4000 + a
        assert all(v == 255 for v in rom[o:o + len(b)]), 'graphics space not free'
        rom[o:o + len(b)] = b; pos[k] += len(b); return k, a
    def patch(o, b):
        assert rom[o:o + 3] == base[o:o + 3]; rom[o:o + 3] = b
    R.store(alloc, patch); raw(rom); title_palette(rom)
    print('  gfx space:', sum(pos[k] - start[k] for k in pos), 'bytes used,', sum(0x8000 - pos[k] for k in pos), 'left')


if __name__ == '__main__':
    d = bytearray(open(os.path.join(gfx.ROOT, 'rom.gbc'), 'rb').read()); w = []; ims = []
    def show(n, t): t.show(os.path.join(gfx.ROOT, 'work', f'g_{n}.png'))
    apply(d, None, w, sys.argv[1:] or None, show); print(w)
