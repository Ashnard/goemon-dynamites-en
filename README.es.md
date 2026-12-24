# Ganbare Goemon: ¡El Caballero Galáctico Dynamites aparece! - traducción al español latino (Game Boy Color)

[English version](README.md)

Traducción no oficial, hecha por fans, de *Ganbare Goemon: Seikūshi Dynamites Arawaru!!* (Konami, 2000).
Está traducida directamente del japonés. La historia, los pueblos, las tiendas, los minijuegos, los menús, el final, los créditos y los textos dibujados como gráficos están en español.

**Versión 1.0-rc3** (candidata a versión final) - [descarga el parche](https://github.com/Ashnard/goemon-dynamites-en/releases/tag/v1.0-es-rc3)

## Capturas

| ![Pantalla de título](screenshots/es/title.png) | ![Elige jugador](screenshots/es/player.png) | ![Mapa de Surlandia](screenshots/es/map.png) |
|---|---|---|
| ![Goemon en las Tierras del Sur](screenshots/es/intro.png) | ![Dynamites, el Caballero Galáctico](screenshots/es/dynamites.png) | ![Tendero: ¡Pase, con confianza!](screenshots/es/shop.png) |
| ![La posada](screenshots/es/inn.png) | ![La fonda](screenshots/es/food.png) | ![Minijuego](screenshots/es/minigame.png) |
| ![¿Continuar? ¡Claro! ¡Paso!](screenshots/es/continue.png) | ![Cohegato V3, Robot Escape Científico](screenshots/es/boss.png) | ![Pelea de robots gigantes](screenshots/es/impact.png) |

## Cómo aplicar el parche

Necesitas tu propia copia de la ROM japonesa:

| | |
|---|---|
| Tamaño | 1,048,576 bytes |
| CRC32 | `2EA8D9D4` |
| SHA-1 | `fc44dd6ac4a91ab32dc7096a364406433b48b7d8` |

1. Descarga `goemon_dynamites_es_v1.0-rc3.bps` de la [página de versiones](https://github.com/Ashnard/goemon-dynamites-en/releases/tag/v1.0-es-rc3).
2. Abre un programa para parches BPS, como Floating IPS (Flips) o RomPatcher.js.
3. Elige el parche y tu ROM japonesa, y guarda el resultado como un archivo `.gbc` nuevo.

La ROM ya parchada tiene el SHA-1 `2681e31645c6a482993ab084833034c8ec2b0498`.

Empieza una partida nueva o usa una partida guardada dentro del juego. No uses savestates de la versión japonesa ni de la inglesa.

## Notas de la traducción

- Se conservan los honoríficos: Goemon-san, Goemon-han, Goemon-dono, Yae-chan, Dynamites-sama.
- También las muletillas: los michis mecánicos dicen "nya", Sasuke suelta su "de gozaru" de vez en cuando, los Conejianos "rabi", y cada adivino tiene la suya.
- El español es latino neutro. Algunos pueblos tienen su propia manera de hablar, como en el original.
- Los juegos de palabras se rehicieron para que funcionen en español.
- El dinero aparece como R, de ryo.
- Parte del escenario sigue en japonés: faroles de festival, cometas, papeles de la suerte, la bandera y la cortina de la casa de té, y las tiendas del dibujo de la introducción.

## Límites conocidos

- Probada en emulador, no en una Game Boy Color real.
- Se abrieron y revisaron todos los niveles, pero nadie ha jugado esta versión de principio a fin.
- El juego por cable link no se ha probado.

Si encuentras un error, abre un issue con una captura.

## Compilar

Con Python 3, `Pillow` y tu ROM japonesa en esta carpeta como `rom.gbc`:

```sh
python -X utf8 tools/build.py es    # build/goemon-es.gbc
```

Los textos están en `text/es_*.txt` y los textos de los gráficos en `tools/lang_es.py`. Los créditos de herramientas y fuentes están en el [README en inglés](README.md#credits).

Proyecto de fans no oficial, sin relación con Konami. Por favor, no compartas ROMs parchadas.

### Aviso sobre IA

<sub>La traducción, el código y los gráficos se hicieron con mucha ayuda de IA (Claude, de Anthropic) y no los ha revisado un traductor profesional. Puede haber errores; las correcciones son bienvenidas.</sub>
