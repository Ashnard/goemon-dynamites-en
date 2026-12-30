"""Replay issue 2 from cleared SRAM. Run at the repo root with Pillow.
python tools/qa_issue2.py path/to/gambatte_libretro.dll build/goemon-en-preview.gbc
"""
import ctypes as c
from pathlib import Path
import sys

import qa_rc5 as qa
from qa_rc5 import advance, load, play, run, save, start, take, write_ram


def replay():
    src, = Path('issues/issue2').glob('*.srm')
    data = src.read_bytes()
    qa.core.retro_get_memory_data.restype = c.c_void_p
    qa.core.retro_get_memory_size.restype = c.c_size_t
    ram = qa.core.retro_get_memory_data(0)
    if not ram or len(data) != qa.core.retro_get_memory_size(0):
        raise ValueError('Unexpected SRAM size')
    c.memmove(ram, data, len(data))
    qa.core.retro_reset()
    run(776)
    play('Clear save', 'S5,100,a5,120')
    play(None, 'a5,140')
    world = save()
    play(None, 'a5,160')
    qa.states[5] = save()
    start(5, 0x3a, 175)
    play('Snow', 'l72')
    start(5, 0x39, 175)
    play('Blaze', 'u35,d15,l100')
    start(5, 0x37, 175)
    play(None, 'r404,u40,135')
    qa.states[1] = save()
    for scene, label in [(12, 'Fortune'), (3, 'Other'), (19, 'Shop'), (22, 'Moon')]:
        take(label, start(1, scene))
    start(1, 28)
    advance(3)
    run(310)
    take('Dance', run(10, 256))

    load(world)
    play(None, 'r100,50,a5,200,r140')
    qa.states[2] = save()
    start(2, 45, 170)
    play(None, 'l89,la32,l47,la30,l75')
    for _ in range(6):
        play(None, 'lb8,l8,lab10,la14,l10')
    play(None, 'l120')
    for _ in range(28):
        play(None, 'lb4,l14')
    fork = save()
    for _ in range(8):
        play(None, 'lb4,l14')
    take('Survival', qa.frame)
    # Move the camera and player to the lower path and walk left.
    camera = (164, 220, 164, 220-1536)
    lower = write_ram(fork, 0xc168, b''.join(v.to_bytes(2,'little',signed=True) for v in camera))
    load(write_ram(lower, 0xdc15, [4,1,0,83,1]))
    take('Free', run(139, 64))

    take('Fire', start(2, 28, 165))
    # Display the loaded 8x16 pickup for one frame via shadow OAM.
    # This tests its appearance, not collection.
    load(write_ram(save(), 0xc300, [96,82,68,4]))
    take('Pickup', run(1))
    qa.page('Overview', 4)


if __name__ == '__main__':
    path = Path(sys.argv[2])
    qa.OUT = Path('work/issue2') / path.stem
    qa.main(path, replay)
