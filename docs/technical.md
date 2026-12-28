# Technical notes

Build: `python -X utf8 tools/build.py` reads `rom.gbc`, writes `build/Ganbare Goemon - Galaxy Knight Dynamites Appears!! (Eng) (v1.0-rc5).gbc` and needs only Python 3 with Pillow. `python -X utf8 tools/build.py es` writes `build/Ganbare Goemon - El Caballero Galactico Dynamites Aparece! (Esp) (v1.0-rc5).gbc`. The original is never modified.

**Text.** Message table `25:4000`, 497 entries of (bank, lo, hi). Shown by `call $36D2` (A = window type, BC = id).
English scripts are in `text/en_*.txt`, names in `text/glossary.md`, control codes in `tools/script.py`.
New text sits in the formerly empty banks 3C-3E; the variable-width drawing code is `asm/vwf.asm`.

**Choices.** The byte after a choice (`BF`) is always `00`: pressing B continues there, which closes the conversation. `build.py` adds it.

**Compressed graphics.** Format and job lists are described at the top of `tools/lz.py`. Job lists live in bank 0E.
`tools/gfx.py` unpacks a screen, lets it be redrawn, and re-packs tiles and maps. `tools/extra.py` has one function per screen. `tools/field_art.py` redraws English-only field and minigame tiles addressed by fixed tile numbers.
Some maps are first built in WRAM and copied by code (`staged=`). Some status bars use fixed tile numbers (`stable`).

**Uncompressed graphics.** Status bar tiles have two copies: compressed `13:5AC1` and raw `17:5260`.
The pause bar tiles are raw at `17:56E0`, its four layouts at `17:5B00` (128 bytes each: 64 tiles, 64 attributes).

**Title logo.** Background palettes 0-3 are raw at file offset `3CE31`. Each 8x8 cell takes the palette that fits it best; the original sprites are
kept only where the old artwork still shows. Colour 0 of palettes 4-7 is the sky, recoloured per line by the game.

**Street signs.** The same tiles recur in many stage tile sets, some with reordered colours.
They are matched by content through `tools/signs.json`.

**Useful RAM.** `C14D` game state, `C14E` step, `C170` stage, `CB66-CB68` lucky cats (BCD).
