# Ganbare Goemon: Galaxy Knight Dynamites Appears!! - English translation (Game Boy Color)

[Español latino](README.es.md)

An unofficial English fan translation of *Ganbare Goemon: Seikūshi Dynamites Arawaru!!* (Konami, 2000).
The story, towns, shops, minigames, menus, ending, credits and text drawn as graphics are in English.

**Version 1.0-rc5** (release candidate) - [releases](https://github.com/Ashnard/goemon-dynamites-en/releases)

## Screenshots

| ![Title screen](screenshots/title.png) | ![Player select: Goemon or Ebisumaru](screenshots/player.png) | ![South area map: Smoky Highway](screenshots/map.png) |
|---|---|---|
| ![Goemon is off in the South Country](screenshots/intro.png) | ![Dynamites, the Conquest King](screenshots/dynamites.png) | ![Innkeeper: Howdy, y'all!](screenshots/inn.png) |
| ![Town with English inn curtains](screenshots/town.png) | ![Town shop sign](screenshots/shop.png) | ![Speed-eating minigame](screenshots/minigame.png) |
| ![Minigame controls: mash it!!](screenshots/rules.png) | ![Boss card: Science Escape Robo Rockat V3](screenshots/boss.png) | ![Giant robot battle](screenshots/impact.png) |

## How to patch

You need your own copy of the Japanese ROM:

| | |
|---|---|
| Size | 1,048,576 bytes |
| CRC32 | `2EA8D9D4` |
| SHA-1 | `fc44dd6ac4a91ab32dc7096a364406433b48b7d8` |

1. If you downloaded the ZIP, extract `goemon_dynamites_en_v1.0-rc5.bps`.
2. Open a BPS patcher, such as Floating IPS (Flips) or RomPatcher.js.
3. Choose the patch and your Japanese ROM, then save the result as a new `.gbc` file.

The patcher checks the ROM for you and refuses the wrong file. The patched ROM has SHA-1 `1800a40ff57857aaf12dd2da5c8434f5bd0d7df6`.

Start a fresh game or use a normal in-game save. Do not use emulator savestates made with the Japanese version.

## Translation notes

- Characters use Konami's official English names where they have one: Goemon, Ebisumaru, Sasuke, Yae.
- Puns are rewritten to work in English.
- Money is shown as R, for ryo.
- Some minor scenery still stays in Japanese, such as the shopfronts in the intro picture.

## Known limits

- Tested in an emulator, not on a real Game Boy Color.
- Every stage was opened and checked, but the game has not been played from start to finish in one go.
- Link play needs a second Game Boy and has not been tested.

If you find a mistake or a glitch, please open an issue with a screenshot.

## Building from source

You need Python 3 with `Pillow`. Put your own Japanese ROM in this folder as `rom.gbc`, then run:

```sh
python -X utf8 tools/build.py    # English
python -X utf8 tools/build.py es # Spanish
```

The ROM goes to `build/`, named by title, language and version, for example
`Ganbare Goemon - Galaxy Knight Dynamites Appears!! (Eng) (v1.0-rc5).gbc`.

The English text is in `text/`. See the [technical notes](docs/technical.md) and [font licences](docs/fonts.md).

## Credits

- **Original game:** Konami and Konami Computer Entertainment Kobe
- **Fonts:** RetroSans, NanoPlus and CannedPixels by SpicyGame Studios (CC0)
- **Emulation:** SameBoy by Lior Halphon
- **Patch tool:** `bps.py` from mtlgames' translate-retro-game

This is an unofficial fan project, not affiliated with or endorsed by Konami. Please do not share patched ROMs.

### AI disclaimer

<sub>The translation, code and graphics text in this patch were made with extensive help from AI (Anthropic's Claude), and it has not been reviewed by a professional translator. Mistakes are possible, and corrections are welcome.</sub>
