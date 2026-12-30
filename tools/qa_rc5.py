"""Replay report1rc3 with a local Gambatte Libretro core. Run from the repo root.

python tools/qa_rc5.py path/to/gambatte_libretro.dll
Requires Pillow, issues/report1rc3.zip and the English RC5 build. No files in
the report are extracted or changed. Compare the sheets in work/rc5-qa.
"""
import ctypes as c
import hashlib
import io
from pathlib import Path
import sys
from zipfile import ZipFile
import zlib

from PIL import Image
from shots import sheet

OUT = Path('work/rc5-qa')
P, U, B, H = c.c_void_p, c.c_uint, c.c_bool, c.c_size_t
buttons = 0
frame = None
captures = []
labels = []


class Game(c.Structure):
    _fields_ = [('path', c.c_char_p), ('data', P), ('size', H), ('meta', c.c_char_p)]


@c.CFUNCTYPE(B, U, P)
def environment(cmd, ptr):
    global pixel_format
    if cmd == 3:  # GET_CAN_DUPE
        c.cast(ptr, c.POINTER(B))[0] = True
        return True
    if cmd == 10:  # SET_PIXEL_FORMAT
        pixel_format = c.cast(ptr, c.POINTER(U))[0]
        return pixel_format in (1, 2)
    return False


@c.CFUNCTYPE(None, P, U, U, H)
def video(ptr, w, h, pitch):
    global frame
    if ptr:
        mode = 'BGRX' if pixel_format == 1 else 'BGR;16'
        frame = Image.frombytes('RGB', (w,h), c.string_at(ptr,h*pitch), 'raw', mode, pitch)


@c.CFUNCTYPE(H, P, H)
def audio(ptr, frames):
    return frames


@c.CFUNCTYPE(None)
def poll():
    pass


@c.CFUNCTYPE(c.c_short, U, U, U, U)
def input_state(port, device, index, button):
    return (buttons >> button) & 1


def read_states():
    result = {}
    with ZipFile('issues/report1rc3.zip') as archive:
        for i in range(1,13):
            name, = [n for n in archive.namelist() if n.endswith(f'.state{i}')]
            data = archive.read(name)
            # Single-chunk RetroArch RZIP with a RASTATE MEM section.
            if data[:8] != b'#RZIPv\x01#':
                raise ValueError(name)
            raw = zlib.decompress(data[24:])
            if raw[:12] != b'RASTATE\x01MEM ':
                raise ValueError(name)
            result[i] = raw[16:16+int.from_bytes(raw[12:16], 'little')]
    return result


def section(data, name):
    pos = 5 + int.from_bytes(data[2:5], 'big')
    while pos < len(data):
        end = data.index(0, pos)
        size = int.from_bytes(data[end+1:end+4], 'big')
        if data[pos:end] == name:
            return end+4
        pos = end+4+size
    raise ValueError(name)


def write_ram(data, addr, values):
    pos = section(data,b'wram') + addr - 0xc000
    return data[:pos] + bytes(values) + data[pos+len(values):]


def load(data):
    if not core.retro_unserialize(data, H(len(data))):
        raise RuntimeError('Gambatte rejected the state')


def save():
    buf = c.create_string_buffer(core.retro_serialize_size())
    if not core.retro_serialize(buf, H(len(buf))):
        raise RuntimeError('Gambatte could not serialize')
    return buf.raw


def run(count, keys=0):
    global buttons
    buttons = keys
    for _ in range(count):
        core.retro_run()
    return frame


def take(label, image):
    image.save(OUT / (label+'.png'))
    buf = io.BytesIO()
    image.save(buf, format='PNG')
    captures.append(buf.getvalue())
    labels.append(label)


def page(label, cols=4):
    sheet(captures, str(OUT / (label+'.png')), cols=cols, scale=2, labels=labels)
    captures.clear()
    labels.clear()


def start(slot, scene, frames=150):
    # Restart the room loader so VRAM and script pointers come from RC5.
    data = write_ram(states[slot], 0xc14e, [0,0])
    load(write_ram(data, 0xc170, [scene,0]))
    return run(frames)


def play(label, sequence):
    for op in sequence.split(','):
        keys = op.rstrip('0123456789')
        im = run(int(op[len(keys):]), sum(1 << 'bysSudlrax'.index(k) for k in keys))
    if label:
        take(label, im)


def advance(count, wait=75):
    for _ in range(count):
        run(4,256)
        run(wait)


def battles():
    for slot, scene, name, before, after in [
        (3,1,'Jumbo',15,19), (3,2,'Brrnyago',17,20), (3,3,'Nyagal',16,20),
        (7,28,'Rockat',14,18), (8,28,'Dadan',14,18)
    ]:
        start(slot, scene, 135)
        if slot == 8:
            # Select the final transformation script instead of Rockat's.
            load(write_ram(save(),0xd06d,[0xeb,0x76]))
        for j in range(33):
            run(3,256)
            im = run(29)
            if j in (before,after):
                take(name + (' hidden' if j==before else ' shown'), im)
                colors = im.crop((0,112,160,144)).getcolors()
                assert (len(colors)==1) == (j==before), name
            if j==32 and scene==3:
                take('Hagane target',im)
            if slot==7 and j in (25,32):
                take('Impact 2000' if j==25 else 'Impact battle',im)
    load(states[10])
    play('Grab','r740')


def stages():
    # Slot 4 is already at the far end. Refresh only its five cached sign
    # tiles from an actual stage load, preserving position and tile map.
    start(4,0x12,155)
    fresh, old = save(), states[4]
    a = section(fresh,b'vram') + 0xb70
    b = section(old,b'vram') + 0xb70
    load(old[:b] + fresh[a:a+80] + old[b+80:])
    take('Tunnel exit',run(2))
    start(9,0x23,160)
    play('Hammer','r140,20')
    start(9,0x23,160)
    play('Entrance','r182,ra14,b5,150')
    start(9,0x24)
    play('Portal exit','1090')
    start(9,0x26)
    play('Fuse','r610')
    start(9,0x26)
    play('Bomb','r1200,ra30,r680,S4,20')
    start(9,0x25,160)
    play('Down','r360,ra30,r280,l225,la30,l60,la30,l160,da25,60,r35'+',da10,25'*10+',l160,r490')
    page('Battles and stages')


def towns():
    start(5,0x35,120)
    play('Dango Pass 1','d62,l120,d60,l80,d100,r35')
    for i in range(2,6):
        take('Dango Pass '+str(i),run(15))
    start(5,0x3e,140)
    play('Omitsu','r120')
    play('Fortune sign','l240')
    start(5,0x40)
    play('Moon inn','d20,l170')
    start(5,0x36,160)
    play('Moon shop','d20,l310')
    start(5,0x40)
    play('Moon fortune','r210')
    start(5,0x3d,140)
    play('Arcade','r80,u28')
    play('Spin and eat','r80')
    play('Row and dance','r140')
    play('Link','r100')
    take('Fortune teller',start(11,22))
    start(6,0x15,160)
    play(None,'r90,a4,25,r360')
    advance(19,60)
    play('Star kites','u40')
    play('Cat kites','b2400')


def minigames():
    for n in range(24,29):
        take('Game '+str(n-23),start(11,n))
        advance(3)
        if n==25:
            take('Lucky Cat Twirl',run(875))
        if n==28:
            take('Odd Dancer Out',run(310))
        if n==27:
            for j in range(50):
                run(1,256 if j%2 else 1)
            run(2300,256)
            # Extend the test run to see the goal even on a slow route.
            load(write_ram(save(),0xce58,[0,0]))
            take('Raft goal',run(1730,256))
    page('Towns and games')


def main(path=None, route=None):
    global core, states
    OUT.mkdir(exist_ok=True, parents=True)
    states = read_states() if route is None else {}
    core = c.CDLL(str(Path(sys.argv[1]).resolve()))
    core.retro_set_environment(environment)
    core.retro_set_video_refresh(video)
    core.retro_set_audio_sample_batch(audio)
    core.retro_set_input_poll(poll)
    core.retro_set_input_state(input_state)
    core.retro_serialize_size.restype = H
    core.retro_load_game.restype = B
    core.retro_unserialize.restype = B
    core.retro_serialize.restype = B
    core.retro_init()
    if path is None:
        path, = Path('build').glob('*Eng*rc5*.gbc')
    data = path.read_bytes()
    print('ROM SHA-1', hashlib.sha1(data).hexdigest())
    buf = c.create_string_buffer(data)
    game = Game(str(path).encode(), c.addressof(buf), len(data), None)
    if not core.retro_load_game(c.byref(game)):
        raise RuntimeError('Could not load ROM')
    try:
        if route is not None:
            route()
            return
        take('Cold boot',run(610))
        for i, state in states.items():
            load(state)
            take('Slot %02d'%i,run(2))
        page('Loaded states',5)
        battles()
        stages()
        towns()
        minigames()
    finally:
        core.retro_unload_game()
        core.retro_deinit()


if __name__ == '__main__':
    main()
