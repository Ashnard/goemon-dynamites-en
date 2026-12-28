"""Field and minigame artwork addressed by the game's fixed tile IDs."""
from PIL import Image, ImageDraw
from gfx import E, LANG, mask, sheet_bytes, sprite_sheet

ES = LANG == 'es'


def panel(block, ids, cols):
    """Gather scattered 8x8 tiles, then write them back without renumbering."""
    im = Image.new('L', (8 * cols, 8 * (len(ids) // cols)))
    cells = []
    for i, t in enumerate(ids):
        buf, n = t if isinstance(t, tuple) else (block, t)
        xy = (8 * (i % cols), 8 * (i // cols))
        data = buf[n * 16:n * 16 + 16]
        assert len(data) == 16
        pixels = sprite_sheet(data, False).crop((0, 0, 8, 8)).tobytes()
        im.paste(Image.frombytes('L', (8, 8), pixels), xy)
        cells.append((buf, n, xy))

    def commit():
        for buf, n, (x, y) in cells:
            buf[16*n:16*n+16] = sheet_bytes(im.crop((x, y, x+8, y+8)), 1, False)
    return im, ImageDraw.Draw(im), commit


def word(im, text, color, y, font='game', bold=0, outline=None, x=None):
    m = mask(text, font, bold=bold)
    if x is None:
        x = (im.width - m.width) // 2
    assert x >= 0 and x + m.width <= im.width and y + m.height <= im.height, text
    if outline is not None:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            im.paste(outline, (x+dx, y+dy), m)
    im.paste(color, (x, y), m)


def stamp(im, x, y, rows, ink):
    for j, row in enumerate(rows):
        for i, dot in enumerate(row):
            if dot == '#':
                im.putpixel((x+i, y+j), ink)


# Three pixels per letter on shop badges and the shared halves of signs.
SMALL = dict(A='25755', B='65656', C='34443', D='65556', E='74647', G='34553', I='72227', L='44447', M='57555',
             N='57775', O='75557', P='75644', R='75655', S='74317',
             T='72222', U='55557', W='55572', X='55255')


def tiny(im, cx, y, text, ink):
    for j, c in enumerate(text):
        for r, bits in enumerate(SMALL[c]):
            for x in range(3):
                if int(bits) & (4 >> x):
                    im.putpixel((cx - len(text)*2 + j*4 + x, y+r), ink)


def banner(rom, block):
    # Five 3x6 frames, streamed directly from bank 2A. Follow the waving cloth.
    letters = ('###../#..#./#...#/#..#./###..', '.###./#...#/#####/#...#/#...#',
               '#...#/##..#/#.#.#/#..##/#...#', '.####/#..../#.###/#...#/.###.',
               '.###./#...#/#...#/#...#/.###.')
    for a in range(0xa8c40, 0xa91e0, 0x120):
        im, d, put = panel(rom, range(a//16, a//16+18), 3)
        for y in range(7, 40):
            for x in range(1, 18):
                if im.getpixel((x, y)) == 3:
                    im.putpixel((x, y), 2)
        for j, letter in enumerate(letters):
            y = 8 + j*6
            xs = [x for x in range(20) if im.getpixel((x, y+2)) == 2]
            x = (min(xs)+max(xs))//2 - 2
            stamp(im, x, y, letter.split('/'), 3)
        put()
    # The Primeval Hagure banner straddles two VRAM banks.
    side = block(0x6748)
    im, d, put = panel(block(0x6754), [(side,17),(side,16),116,115,
                        (side,13),109,(side,12),103,99,98], 2)
    d.rectangle((2,3,13,36), 1)
    for j, letter in enumerate(letters):
        stamp(im, 5, 5+j*6, letter.split('/'), 3)
    put()
    # Round tea emblems above the two doors.
    for job, ids in ((0x6754, [121,120,119,114,113,112]),
                     (0x6729, [5,(block(0x673b),37),(block(0x673b),35),114,104,100])):
        im, d, put = panel(block(job), ids, 3)
        d.ellipse((5,2,18,14), fill=1, outline=3)
        d.rectangle((8,6,13,10),3)
        d.rectangle((14,7,15,9),outline=3)
        d.line((8,12,15,12),3)
        d.point((10,4),3)
        d.point((12,4),3)
        put()


def apply(R, rom):
    def block(job):
        return R.block(E + job)

    banner(rom, block)
    # Both loads of Hagane's target, then the grab and hammer prompts.
    for job in (0x4b24, 0x4ba9):
        im, d, put = panel(block(job), [0,2,4,1,3,5], 3)
        d.rectangle((0,0,23,15), 0)
        word(im, 'HIT', 3, 1, outline=1)
        word(im, 'HERE', 3, 9, outline=1)
        put()
    im, d, put = panel(block(0x5ecd), [0x4b,0x4d], 2)
    d.rectangle((0,0,15,7), 0)
    for x in (0, 9):
        stamp(im, x, 1, ['..#....', '.##....', '#######', '.##....', '..#....']
              if not x else ['....#..', '....##.', '#######', '....##.', '....#..'], 3)
    put()
    im, d, put = panel(block(0x5ecd), [0x4e,0x50,0x52,0x4f,0x51,0x53], 3)
    d.rectangle((0,0,23,9), 0)
    word(im, 'SHAKE', 3, 1, outline=1)
    put()
    im, d, put = panel(block(0x5f19), [0x24,0x26,0x28,0x25,0x27,0x29], 3)
    d.rectangle((0,0,23,9 if ES else 8), 0)
    word(im, 'HIT!', 3, 1, outline=1)
    put()
    # The entrance and exit share their right half.
    labels = ('PASA','SALE') if ES else ('IN','OUT')
    for start, label in ((0x2a,labels[0]), (0x32,labels[1])):
        im, d, put = panel(block(0x5f19), [start,start+2,0x2e,0x30,start+1,start+3,0x2f,0x31], 4)
        d.rectangle((3,3,28,12), 1)
        tiny(im,11 if ES else 10,5,label,3)
        d.polygon([(22,4),(26,8),(22,11)],3)
        d.rectangle((19,7,23,8),3)
        put()
    im, d, put = panel(block(0x61b5), [0x37,0x39,0x3b,0x3a], 2)
    d.rectangle((0,3,15,11), 3)
    tiny(im,8,5,'SAL' if ES else 'EXIT',0)
    put()
    # The lower halves of the Moon Rabbit inn curtains already say INN/ADA.
    im, d, put = panel(block(0x67a4), [8,7], 2)
    d.rectangle((2,3,13,7), 1)
    if ES:
        for j, row in enumerate(('##  ###  ##', '# # # # #  ', '##  # #  # ', '#   # #   #')):
            for i, c in enumerate(row):
                if c == '#':
                    im.putpixel((2+i, 4+j), 0)
    put()
    im, d, put = panel(block(0x6792), range(0x74,0x7c), 4)
    if ES:
        d.rectangle((1,2,30,13), 0)
        word(im, 'SHOP', 3, 5, bold=0)
    else:
        d.rectangle((3,3,28,13), 0)
        word(im, 'SHOP', 3, 5, bold=1)
    put()
    im, d, put = panel(block(0x65fa), [15,21,22,25,26]+[(block(0x65e8),n) for n in (84,83,82)], 4)
    d.rectangle((4,4,27,11), 0)
    word(im, 'DOWN', 3, 5)
    put()
    im, d, put = panel(block(0x662b), [47,46,45,44,38,37,36,35], 4)
    d.rectangle((0,0,31,15),0)
    word(im, 'STOP', 3, 4, bold=1)
    put()
    # Only six rows may be visible above the status bar.
    im, d, put = panel(block(0x662b), [26,23,22,21], 2)
    d.rectangle((0,0,15,15),0)
    tiny(im,8,1,'PUM' if ES else 'BOOM',3)
    stamp(im,4,7,['#..#..#','.#####.','..###..','#######','..###..','.#####.','#..#..#'],3)
    put()
    # Wind and blast kites. Keep the bottom seam and the existing paw kite.
    for start, face in ((11,True),(15,False)):
        im, d, put = panel(block(0x62a2), range(start,start+4), 2)
        d.rectangle((0,0,15,14),3)
        if face:
            stamp(im, 1, 1, ['##..........##','###........###','####.####.####',
                '##############','##############','###..####..###','###..####..###',
                '######..######','##############','####.#..#.####','.####.##.####.',
                '..##########..','....######....'],1)
        else:
            d.polygon([(8,0),(10,5),(15,5),(11,9),(13,14),(8,11),(3,14),(5,9),(1,5),(6,5)],1)
        put()
        for addr, dy in ((0xa9660,0), (0xa9790,1)):
            off = addr + start * 16
            frame = Image.new('L', (16,16), 3)
            frame.paste(im, (0,dy))
            rom[off:off+64] = b''.join(sheet_bytes(frame.crop((x,y,x+8,y+8)),1,False)
                                       for y in (0,8) for x in (0,8))
    arcade(block, rom)
    games(block)
    fortune(block)


def arcade(block, rom):
    im, d, put = panel(block(0x6785), range(44,32,-1), 3)
    d.rectangle((0,0,23,31),2)
    if ES:
        for t, y in (('SALA',2), ('DE',12), ('JUEGO',22)):
            word(im, t, 0, y)
    else:
        word(im, 'GAME', 0, 6)
        word(im, 'HALL', 0, 18)
    put()
    im, d, put = panel(block(0x6785), range(20,32), 6)
    d.rectangle((2,2,45,13),2)
    word(im, 'LINK', 3, 4, 'RetroSans', bold=1)
    put()
    im, d, put = panel(block(0x6773), list(range(113,103,-1))+[103,107], 6)
    d.rectangle((6,3,41,12),0)
    if ES:
        ms = [mask(c, 'game') for c in 'JUEGOS']
        x = 6 + (36 - (sum(m.width for m in ms) + len(ms) - 1)) // 2
        for m, col in zip(ms, (2,1,3,1,3,2)):
            im.paste(col, (x, 4), m); x += m.width + 1
    else:
        for j, c in enumerate('GAMES'):
            word(im, c, (2,1,3,1,2)[j],4,x=8+7*j)
    put()
    # Miniature shop badges also flash in two palette variants inside.
    labels = ('PUM','GIRA','COME','REMA','BAILA') if ES else ('POP','SPIN','EAT','ROW','DANCE')
    for i, label in enumerate(labels):
        def badge(buf, start, ink, bg):
            im, d, put = panel(buf, range(start,start+4), 2)
            d.rectangle((1,1,14,14),bg)
            for y, line in ((2,label[:2]),(8,label[2:])) if len(label)>3 else ((5,label),):
                tiny(im,8,y,line,ink)
            put()
        original = block(0x6785)[64*i:64*i+64]
        badge(block(0x6785),4*i,1 if i<3 else 2,3)
        for j in range(2):
            badge(rom,0xa9aa+i*8+j*4,3 if j else (1 if i<3 else 2), (1 if i<3 else 2) if j else 3)
        for job in (0x466e,0x46bd):
            if block(job)[:64] == original:
                badge(block(job),0,1 if i<3 else 2,3)


def games(block):
    # The finish banner crosses the two VRAM banks.
    ids = [(block(0x4c13),i) for i in (26,27,37,38,39)] + [127,126,125] + list(range(123,115,-1))
    im, d, put = panel(block(0x4c01), ids, 8)
    d.rectangle((3,1,60,13),1)
    word(im, 'GOAL!', 3, 2, 'NanoPlus', bold=1)
    put()
    # Festival lanterns. The two colours share the central tile.
    bank = block(0x4d93)
    for a, ids, bg in ((79, [71,70,69,64,(bank,31),(bank,30)],1),
                       (75, [66,70,65,(bank,28),(bank,27),(bank,26)],3)):
        im, d, put = panel(block(0x4d81), [a,a-1,a-2]+ids,3)
        d.ellipse((4,5,19,23),fill=0)
        d.ellipse((5,6,18,22),fill=bg)
        d.polygon([(12,7),(14,12),(19,12),(15,15),(16,20),(12,17),
                   (8,20),(9,15),(5,12),(10,12)],0)
        put()
    cats(block)


def fortune(block):
    # Use the seer's crystal ball on both doors and a star on his hood.
    for job, ids in ((0x6754,[126,125,118,117]), (0x67a4,[12,11,10,9])):
        im, d, put = panel(block(job),ids,2)
        d.rectangle((1,1,14,14),2)
        d.ellipse((3,2,12,11),fill=3,outline=0)
        d.line((5,5,6,4),2)
        d.rectangle((4,12,11,13),0)
        put()
    im, d, put = panel(block(0x4277),[35],1)
    for y in range(8):
        for x in range(8):
            if im.getpixel((x,y)) == 2:
                im.putpixel((x,y),1)
    stamp(im,0,1,['...#....','...#....','.#####..','..###...','..#.#...','.#...#..'],2)
    put()
    im, d, put = panel(block(0x4295), [57,56,55,49,48,47],3)
    d.rectangle((0,0,23,15),3)
    word(im, 'BAD',0,4,bold=1)
    put()
    ids = [(block(0x4289),i) for i in (2,1,0)] + [52,51,50,42,41,40,32,31,30]
    im, d, put = panel(block(0x4295),ids,3)
    d.rectangle((0,0,23,31),3)
    if ES:
        tiny(im,12,8,'BUENA',0)
        tiny(im,12,19,'SUERTE',0)
    else:
        word(im, 'GOOD',0,6)
        word(im, 'LUCK',0,18)
    put()


def cats(block):
    # The back of the lucky cat reads ura ("back"). Use a paw to
    # distinguish it from the face in every rotated view.
    paw = ['...##..##...','..###..###..','...##..##...','##........##',
           '##..####..##','...######...','..########..','.##########.',
           '.##########.','..###..###..']
    im, d, put = panel(block(0x4c57),[111,110,106,105,102,101,98,97],2)
    d.rectangle((0,0,15,12),1)
    d.rectangle((0,13,15,29),1)
    stamp(im,2,2,paw,3)
    stamp(im,2,17,paw,3)
    put()
    im, d, put = panel(block(0x4c57),[86,85,84,83,81,80,79,78],4)
    d.rectangle((3,0,16,15),1)
    d.rectangle((19,0,31,15),1)
    rotated = [''.join(row[i] for row in paw) for i in reversed(range(12))]
    stamp(im,5,2,rotated,3)
    stamp(im,21,2,rotated,3)
    put()
