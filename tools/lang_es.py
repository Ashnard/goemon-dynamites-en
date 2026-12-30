"""Spanish text for the graphics: English string -> Spanish, or (Spanish, font, bold) where the space needs another font.
A (string, font) key applies to that font only. gfx.mask() looks every string up here."""
SMALL = 'game', 0
TEXT = {
    'PUSH START': 'PULSA START',
    'CONTINUE?': ('¿CONTINUAR?', 'RetroSans', 0), 'Yeah!': ('¡Claro!', 'RetroSans', 0), 'Nope!': ('¡Paso!', 'RetroSans', 0),       # GAME OVER stays: the Japanese says it in English too
    'Copy': 'Copiar', 'Erase': 'Borrar', 'Copy it?': '¿Copiar?', 'Erase it?': '¿Borrar?',
    'No save data.': 'Sin datos.', 'Save broken.': 'Dañados.', 'Save failed.': 'No guardó.',
    'PLAYER SELECT': 'ELIGE JUGADOR', 'START': 'INICIO',
    'TIME': ('TIEMPO', *SMALL), 'sec': 'seg', ('SCORE', 'game'): 'PUNTOS', 'LEFT': ('FALTAN', *SMALL), 'TRY': ('VEZ', 'game', 1),
    'PLEASE WAIT...': 'ESPERA...', 'LINK ERROR!': ('ERROR DE LINK', 'RetroSans', 0),
    'Fireworks Kaboom': 'Pura Pólvora', 'Wanko Soba Rush': 'Wanko Soba', 'Lucky Cat Twirl': 'Neko Trompo',
    'Speedy Raft King': 'Rey de la Balsa', 'Odd Dancer Out': 'Bailarín Colado',
    'Choose a game!': '¡Elige un juego!', 'Choose the same game!': '¡Elijan el mismo!',
    'FOE': 'ENE', 'OIL': 'ACE',
    'HIT': 'DALE', 'HERE': 'AQUÍ', 'SHAKE': 'AGITA', 'DOWN': 'BAJA', 'STOP': 'ALTO', 'SHOP': 'TIENDA',
    'GOAL!': '¡META!', 'BAD': 'MALA',
    'Pad:': 'Cruceta:', 'Button:': 'Botón:', 'fireworks': 'cohetes', 'Pad: move raft': 'Cruceta: mover balsa', 'Button: row!': 'Botón: ¡a remar!',
    'Left: pick left': 'Izq.: el izquierdo', 'Up/Dn: pick middle': 'Arr./Ab.: el de en medio', 'Right: pick right': 'Der.: el derecho',
    'Pad: mash it!!': 'Cruceta: ¡¡dale duro!!', 'Button: mash it!!': 'Botón: ¡¡dale duro!!',
    'Pad: pick left': 'Cruceta: izquierdo', 'Button: middle': 'Botón: en medio', 'Button: right': 'Botón: derecho',
    'STAFF': 'EQUIPO', 'Program': 'Programación', 'Graphics': 'Gráficos', 'Product Design': 'Diseño de producto',
    'Sound Producer': 'Productor de sonido', 'Producers': 'Productores', 'Executive Producer': 'Productor ejecutivo',
    'Produced by': 'Producido por', 'THE END': ('FIN', 'RetroSans', 0),
    'START!': '¡YA!', 'STOP!': '¡ALTO!', 'HIT!': ('¡PUM!', *SMALL), 'AIM': ('DALE', *SMALL), 'HERE': 'AQUÍ', 'LAUNCH': 'LANZAR', 'SLEEP': 'DORMIR',
    'PAUSE': 'PAUSA', 'AREA MAP': 'IR AL MAPA', 'D-PAD': 'CRUCETA', 'SWITCH HERO': 'CAMBIAR HÉROE',
    'SOUTH': 'SUR', 'SNOW': 'NIEVE',
    'GOAL': 'META', 'BEST': 'MEJOR', 'YOU': 'TÚ', 'PRIZE': ('PREMIO', 'RetroSans', 0), 'WIN': ('VIC.', *SMALL), ('LOSE', 'game'): ('DER.', *SMALL),
    'CONTINUE': 'SEGUIR', 'OTHER GAME': 'OTRO JUEGO', 'QUIT': 'SALIR',
    'CLEAR!': '¡BIEN!', 'FAILED': 'FALLO', 'WIN!!': 'GANAS', 'LOSE': '¡UY!', 'DRAW': 'EMPATE', 'NEW RECORD': ('NUEVO RÉCORD', *SMALL),
    'LUCKY CATS': ('MANEKI-NEKO', 'RetroSans', 0), 'PERFECT': 'PERFECTO',
}
KEEP = {'GOEMON', 'EBISUMARU', 'RYO', 'OK!!', 'RIVAL', 'LINK', 'GA', 'ME', 'G', 'E', 'SELECT', 'GAME OVER', 'Director', 'GANBARE',
        'Konami Computer', 'Entertainment Kobe', 'KONAMI CO., LTD.', 'SPACE'}
KEEP |= {'Atsushi Sasakura', 'Etsunobu Ebisu', 'Hideaki Shinkawa', 'Hideki Koide', 'Hideki Yanagihara', 'Keita Kawaminami', 'Kouki Maekawa', 'Masanori Nagata',
         'Miwa Matsuoka', 'Rieko Taya', 'Shigeharu Umezaki', 'Shingo Murakami', 'Shogo Hayashi', 'Takanori Mori', 'Tomoya Tomita'}
missing = set()


def look(s, name, bold):
    v = TEXT.get((s, name), TEXT.get(s))
    if v is None:
        if s not in KEEP and s not in SPANISH: missing.add(s)
        return s, name, bold
    return (v, name, bold) if isinstance(v, str) else v


# strings the Spanish drawing code passes directly
import re
SPANISH = {'TPO.', 'PTOS.', 'CABALLERO GALÁCTICO', '¡APARECE!', 'Robot', 'Sabor Atún', 'Friolento', 'Chica Fashion', 'Escape Científico', 'Nya-Rey de la Conquista',
           'JUMBO NYARMOR X', 'BRRNYAGO G', 'NYAGYARU W', 'COHEGATO V3', 'DADAN DYNAMITES ZX', 'MEDIO', 'ABAJO', 'LUNA', 'COSMO', 'LAND', 'A', 'TIENDA', 'BlBLlOTECA',
           'SALA', 'DE', 'JUEGO'}
SPANISH |= set('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')      # boss names are drawn letter by letter
