# -*- coding: utf-8 -*-
"""Electric UI kit: the look of every dialog of the pack.

Resource pack side (save(root)):
  * font "elec:ui": bitmap glyphs drawn at 1 texture px = 1 GUI px (no glyph may exceed 256 px, wide strips are tiled):
    panel line backgrounds (hazard-stripe top, body, card, section header, zebra row, highlighted row, bottom),
    tree connectors, 8 x 8 device icons (and 16 x 16 copies for the card), state dots, gauge bars, chips (tabs /
    drawn buttons), and pixel-precise spaces (negative and positive) to place them.
  * font "elec:big": the vanilla letters at twice their size (the vanilla textures are referenced, not copied),
    for the dialog titles.
Datapack side: the characters of every glyph and helpers that build text components.

Layout rules (dialogs centre each line of a plain message, by its total advance):
  * a panel line is   [background strip, PW px][back to the start][PAD][content: CELLS mono cells of 5 px][PAD]
    so every line is exactly PW px wide;
  * a bitmap glyph advances by its width + 1: strips are joined with a -1 px space;
  * anything taller than a line (9 px) is drawn on the LAST line it covers and reaches up (ascent <= height),
    because the background strip of a following line would paint over it.
"""
import json, os
from PIL import Image, ImageDraw

FONT, BIG = "elec:ui", "elec:big"
MONO = "elec:mono"            # unifont at half size: every character is 5 GUI px wide
CW = 5                        # width of a mono cell
CELLS = 66                    # mono cells in a panel line
PAD = 5
PW = PAD + CELLS * CW + PAD   # 340: width of a panel line
LH = 9                        # height of a text line

# ---------------------------------------------------------------- palette
P = {
    "k": (16, 17, 21), "s": (27, 29, 35), "S": (34, 37, 45), "l": (48, 52, 63), "L": (66, 71, 85),
    "w": (236, 238, 243), "g": (186, 191, 202), "G": (122, 128, 143), "d": (76, 81, 95),
    "y": (255, 204, 26), "Y": (196, 148, 0), "r": (240, 72, 56), "R": (150, 34, 26),
    "e": (96, 222, 92), "E": (40, 140, 52), "o": (255, 150, 32), "O": (180, 90, 10),
    "b": (72, 204, 255), "B": (28, 104, 176), "c": (214, 132, 62), "C": (140, 80, 30),
}
HEX = {"yellow": "#FFCC1A", "text": "#ECEEF3", "dim": "#8A90A0", "id": "#48CCFF", "line": "#424756",
       "red": "#F04838", "green": "#60DE5C", "gold": "#FFAA20", "gray": "#7A8090", "orange": "#FF9620"}


def rgba(c, a=255):
    return P[c] + (a,) if isinstance(c, str) else c + (a,)


# ---------------------------------------------------------------- glyph registry
_glyphs = []                  # (char, image, ascent)
G = {}                        # name -> string that draws it
_next = [0xE000]


def _new(img, ascent):
    # the game measures a bitmap glyph up to its last column holding a pixel: keep the full width
    # with an invisible pixel (alpha 1) when the last column is empty
    if all(img.getpixel((img.width - 1, y))[3] == 0 for y in range(img.height)):
        img = img.copy()
        img.putpixel((img.width - 1, img.height - 1), (0, 0, 0, 1))
    ch = chr(_next[0])
    _next[0] += 1
    _glyphs.append((ch, img, ascent))
    return ch


# pixel-precise spaces: -2^k at U+F800+k, +2^k at U+F810+k
NEG = {1 << k: chr(0xF800 + k) for k in range(10)}
POS = {1 << k: chr(0xF810 + k) for k in range(10)}


def sp(n):
    """space of n GUI px (negative: back)"""
    tab, n, out = (NEG if n < 0 else POS), abs(n), ""
    for v in sorted(tab, reverse=True):
        while n >= v:
            out += tab[v]
            n -= v
    return out


def strip(img, ascent=7, tile=170):
    """registers an image of any width as tiles; returns the string that draws it (advance = width + 1)"""
    out = ""
    for x in range(0, img.width, tile):
        if out:
            out += sp(-1)
        out += _new(img.crop((x, 0, min(x + tile, img.width), img.height)), ascent)
    return out


def glyph(name, img, ascent=7):
    G[name] = strip(img, ascent)
    return G[name]


def adv(img):
    return img.width + 1


# ---------------------------------------------------------------- panel line backgrounds (PW x 9)
def _mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(P[a], P[b]))


def _panel(kind):
    im = Image.new("RGBA", (PW, LH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fill, edge = rgba("s", 238), rgba("l")
    d.rectangle([0, 0, PW - 1, LH - 1], fill=fill)
    d.line([0, 0, 0, LH - 1], fill=edge)
    d.line([PW - 1, 0, PW - 1, LH - 1], fill=edge)
    if kind == "top":                      # hazard stripes, rounded corners
        d.rectangle([0, 0, PW - 1, LH - 1], fill=rgba("k"))
        for x in range(-LH, PW, 12):
            d.polygon([(x, LH - 2), (x + 6, 1), (x + 12, 1), (x + 6, LH - 2)], fill=rgba("y"))
        d.line([0, LH - 1, PW - 1, LH - 1], fill=rgba("Y"))
        d.line([0, 0, PW - 1, 0], fill=rgba("k"))
        for x, y in ((0, 0), (PW - 1, 0)):
            im.putpixel((x, y), (0, 0, 0, 0))
    elif kind == "bot":
        d.line([0, LH - 1, PW - 1, LH - 1], fill=edge)
        for x in (0, PW - 1):
            im.putpixel((x, LH - 1), (0, 0, 0, 0))
        d.line([1, LH - 2, PW - 2, LH - 2], fill=rgba("k", 120))
    elif kind in ("card1", "card2"):       # the selected device: lighter, framed, yellow bar on the left
        x0, x1 = 2, PW - 3
        d.rectangle([x0, 0, x1, LH - 1], fill=rgba("S"))
        d.line([x0, 0, x0, LH - 1], fill=rgba("L"))
        d.line([x1, 0, x1, LH - 1], fill=rgba("L"))
        if kind == "card1":
            d.line([x0, 0, x1, 0], fill=rgba("L"))
        else:
            d.line([x0, LH - 1, x1, LH - 1], fill=rgba("L"))
        d.rectangle([x0 + 1, 1 if kind == "card1" else 0, x0 + 2, LH - 1 if kind == "card1" else LH - 2], fill=rgba("y"))
    elif kind == "head":                   # section title: underline
        d.line([PAD, LH - 1, PW - 1 - PAD, LH - 1], fill=rgba("l"))
        d.line([PAD, LH - 1, PAD + 14, LH - 1], fill=rgba("y"))
    elif kind == "alt":                    # zebra row
        d.rectangle([2, 0, PW - 3, LH - 1], fill=_mix("s", "S", 0.6) + (238,))
    elif kind == "hi":                     # highlighted row (selected device, present supply)
        d.rectangle([2, 0, PW - 3, LH - 1], fill=_mix("s", "C", 0.35) + (238,))
        d.line([2, 0, 2, LH - 1], fill=rgba("y"))
    return im


LINES = {}
for _k in ("top", "mid", "bot", "card1", "card2", "head", "alt", "hi"):
    # the game measures a message's height by cutting it again at the width of its widest line (PW):
    # a line must never go past PW on the way, or it counts as two. The strip is drawn from -1 (its advance
    # is PW + 1) so that it ends at PW.
    LINES[_k] = sp(-1) + glyph("bg_" + _k, _panel(_k)) + sp(-(PW + 1)) + sp(PAD + 1)

# ---------------------------------------------------------------- icons (8 x 8, one per kind of device)
ICONS = {
    "source": ["...yy...", "..gyyg..", ".g.gg.g.", "gggggggg", "..g..g..", ".g.gg.g.", ".gg..gg.", "g......g"],
    "transfo": ["........", ".yyyooo.", "y..oy..o", "y..oy..o", "y..oy..o", ".yyyooo.", "........", "........"],
    "coffret": ["GGGGGGGG", "GddddddG", "GwwwwwwG", "GwywwywG", "GwwwwwwG", "GddddddG", "GddddddG", "GGGGGGGG"],
    "tgbt": ["yyyyyyyy", "GGGGGGGG", "GwwwwwwG", "GwywwywG", "GddddddG", "GwwwwwwG", "GwywwywG", "GGGGGGGG"],
    "armoire": [".GGGGGG.", ".GwywwG.", ".GwwwwG.", ".GddddG.", ".GwwywG.", ".GwwwwG.", ".GddddG.", ".GGGGGG."],
    "api": ["GGGGGGGG", "GbbbbddG", "GbbbbddG", "GGGGGGGG", "GeEeEerG", "GddddddG", "GwdwdwdG", "GGGGGGGG"],
    "pc": ["GGGGGGGG", "GbbbbbbG", "GbBbbbbG", "GbbbbBbG", "GbbbbbbG", "GGGGGGGG", "...GG...", "..GGGG.."],
    "btn": ["..GGGG..", ".GwwwwG.", "GwwgwwwG", "GwgwwwwG", "GwwwwwgG", "GwwwwggG", ".GwwwwG.", "..GGGG.."],
    "au": ["..yyyy..", ".yrrrry.", "yrwrrrry", "yrrrrrry", "yrrrrRry", "yrrrRRry", ".yrrrry.", "..yyyy.."],
    "com": ["..GGGG..", ".GggggG.", "Gggggk gG".replace(" ", ""), "GgggkggG", "GggkgggG", "GgkggggG", ".GggggG.", "..GGGG.."],
    "cap": ["........", "GGGGG...", "GbbbGrr.", "GbbbG..r", "GbbbGrr.", "GGGGG...", "........", "........"],
    "mee": ["GGGGGGGG", "GrdrdrdG", "GddddddG", "GwdwdwdG", "GGGGGGGG", "........", "........", "........"],
    "light": ["..GGGG..", ".GwwwwG.", "GwwwwgwG", "GwwwwwwG", "GwwgwwwG", "GwwwwwwG", ".GwwwwG.", "..GGGG.."],
    "lampe": ["..yyyy..", ".yywwyy.", ".ywwyyy.", ".yyyyyy.", "..yyyy..", "..gGgG..", "..GgGg..", "...dd..."],
    "moteur": ["..GGGG..", ".GddddG.", "GdwdwddG", "GdwwwddG", "GdwdwddG", ".GddddG.", "..GGGG..", ".GG..GG."],
    "conv": ["........", "dddddddd", "GwGwGwGw", "dddddddd", ".G..G..G", "GgG.GgG.", ".G..G..G", "........"],
    "mse": ["GGGGGGGG", "GrRrrRrG", "GGGGGGGG", "..r..r..", "..r..r..", "........", "........", "........"],
    "radiateur": ["wGwGwGw.", "wGwGwGw.", "wGwGwGw.", "wGwGwGw.", "wGwGwGw.", "wGwGwGw.", "GGGGGGG.", "G.....G."],
    "borne": [".GGGGG..", ".GbbbG..", ".GbbbG..", ".GGGGG..", ".GwywG.e", ".GGGGG.e", ".GGGGGee", "........"],
    "cpi": [".GGGGGG.", "GwwwwwwG", "Gwe.orwG", "Gw..k.wG", "Gw.k..wG", "GwwwwwwG", ".GGGGGG.", "........"],
    "drv": ["GGGGGGGG", "GwwwwwwG", "GwkwwkwG", "GwkwwkwG", "GGGGGGGG", "GdeddrdG", "GddddddG", "GGGGGGGG"],
    "hta": ["GGGGGGGG", "GrdGGdeG", "GdyyyydG", "GdyddydG", "GdyyyydG", "GddddddG", "GwwwwwwG", "GGGGGGGG"],
    "acr": ["........", ".GGGGGG.", ".GbbrbG.", ".GbebbG.", ".GGGGGG.", "GGGGGGGG", "GdddddGG", "........"],
    "pub": ["...c....", "cccccc..", "...c....", ".ccccc..", "...c....", "...c....", "...c....", "..ccc..."],
    "net": [".....yy.", "....yy..", "...yy...", "..yyyyy.", "....yy..", "...yy...", "..yy....", ".yy....."],
    "gear": ["...gg...", ".gggggg.", ".gg..gg.", "gg....gg", "gg....gg", ".gg..gg.", ".gggggg.", "...gg..."],
    "pen": ["......yy", ".....yyy", "....ooy.", "...ooo..", "..ooo...", ".ooo....", "wwo.....", "ww......"],
    "up": ["...ww...", "..wwww..", ".wwwwww.", "wwwwwwww", "..wwww..", "..wwww..", "..wwww..", "........"],
    "refresh": ["..wwww..", ".w....ww", "w....www", "w.......", "w......w", "w......w", ".w....w.", "..wwww.."],
    "oct": ["..wwww..", "..wwww..", "...ww...", ".wwwwww.", ".w.ww.w.", ".w.ww.w.", "ww.ww.ww", "ww.ww.ww"],
    "list": ["ww.wwwww", "........", "ww.wwwww", "........", "ww.wwwww", "........", "ww.wwwww", "........"],
    "plus": ["...ee...", "...ee...", "...ee...", "eeeeeeee", "eeeeeeee", "...ee...", "...ee...", "...ee..."],
    "cross": ["rr....rr", "rrr..rrr", ".rrrrrr.", "..rrrr..", "..rrrr..", ".rrrrrr.", "rrr..rrr", "rr....rr"],
    "check": ["........", ".......e", "......ee", "e....ee.", "ee..ee..", ".eeee...", "..ee....", "........"],
    "tag": ["wwww....", "w..ww...", "w.w.ww..", "w...www.", "ww...www", ".ww...ww", "..ww..w.", "...www.."],
    # primary substation, HV side
    "sect": ["...g....", "...g....", "..ggg...", "......y.", ".....y..", "....y...", "...y....", "..ggg..."],
    "disj": ["...gg...", "...gg...", ".rrrrrr.", ".rr..rr.", ".r.rr.r.", ".rr..rr.", ".rrrrrr.", "...gg..."],
    "trhtb": [".rrrr...", "r....r..", "r..yyyy.", "r.y.r..y", ".ryrr..y", "..y....y", "...yyyy.", "........"],
    "regl": [".e....r.", "eee...r.", ".e....r.", ".e....r.", ".e....r.", ".e....r.", ".e...rrr", ".e....r."],
    "jdb": ["........", "cccccccc", "........", "cccccccc", "........", "cccccccc", "..g..g..", "..g..g.."],
    "condo": ["...gg...", "...gg...", "bbbbbbbb", "........", "bbbbbbbb", "...gg...", "...gg...", "........"],
    # hospital backup power
    "ge": [".....d..", ".....d..", "EEEEEEEE", "EdEgg.dE", "EdEggydE", "EdEEEEdE", "kkkkkkkk", "k......k"],
    "ais": [".gggggg.", ".gkkkkg.", ".gkeokg.", ".gggggg.", ".gkkkkg.", ".gkywkg.", ".gkkkkg.", ".gggggg."],
    "asi": [".kkkkkk.", ".kbbbbk.", ".kbbbbk.", ".keeeek.", ".kddddk.", ".kyyyyk.", ".kddddk.", ".kkkkkk."],
    # big hospital loads
    "gfroid": ["kgk.kgk.", "GGGGGGGG", "GbGbGbGb", "GbGbGbGb", "GGGGGGGG", "GddddeyG", "GddddddG", "kk....kk"],
    "cta": [".LL..LL.", ".LL..LL.", "GGGGGGGG", "GgGgGgGG", "GgGgGgGe", "GgGgGgGG", "GGGGGGGG", "dddddddd"],
    "irm": ["..wwww..", ".wwwwww.", "wwbkkbww", "wwkkkkww", "wwkkkkww", "wwbkkbww", ".wwwwww.", "..gggg.."],
    "scanner": [".gwwwwg.", "gwwwwwwg", "wwkkkkww", "wkkkkkkw", "gggggggg", "wwkkkkww", "gwwwwwwg", ".gwwwwg."],
    "sterilo": ["gggggggg", "gwwwwwgb", "gwkkkwgb", "gwkkkwgg", "gwkkkwge", "gwwwwwgg", "gggggggg", "dddddddd"],
    "four": ["gggggggg", "gkkkkkbg", "gkoookgg", "gkoookyg", "gkkkkkgg", "gggggggg", "g.g..g.g", "g.g..g.g"],
    "baie": [".kkkkkk.", ".kGGGek.", ".kGGGek.", ".kGGGbk.", ".kGGGek.", ".kGGGbk.", ".kGGGek.", ".kkkkkk."],
    "baie_sto": [".kkkkkk.", ".kbbbbk.", ".kGGGGk.", ".kbbbbk.", ".kGGGGk.", ".kbbbbk.", ".kGGGGk.", ".kkkkkk."],
    "baie_res": [".kkkkkk.", ".kyyyyk.", ".kGGGGk.", ".kbybyk.", ".kGGGGk.", ".keeeek.", ".kGGGGk.", ".kkkkkk."],
    "ascenseur": ["...gg...", "...gg...", "..dddd..", ".dGGGGd.", ".dGkkGd.", ".dGGGGd.", "..dddd..", "GGGGGGGG"],
    # tools
    "tournevis": ["......yy", ".....yyy", "....yyy.", "...Gy...", "..G.....", ".G......", "G.......", "........"],
    "schema": ["..yyyy..", "..y..y..", "..yyyy..", "...yy...", ".yyyyyy.", ".y....y.", "yyy..yyy", "y.y..y.y"],
    "vat": ["..rrrr..", ".rGGGGr.", ".rGeeGr.", ".rGGGGr.", ".rwwwwr.", ".rwrrwr.", ".rrrrrr.", "..G..G.."],
    "multimetre": [".GGGGGG.", ".GbbbbG.", ".GbBbbG.", ".GGGGGG.", ".GgddgG.", ".GdyydG.", ".GgddgG.", ".GGGGGG."],
    "gants": ["..o.o.o.", "..o.o.o.", "..ooooo.", "o.ooooo.", "oooooo..", ".ooooo..", "..ooo...", "..ooo..."],
    "cadenas": ["..GGGG..", ".G....G.", ".G....G.", "rrrrrrrr", "rrrkkrrr", "rrrkkrrr", "rrrrrrrr", "rrrrrrrr"],
    "pince": [".yyyy...", "y....y..", "y.....y.", "y.....y.", ".y...y..", "..GGG...", "..GbG...", "..GGG..."],
    "notice": [".BBBBBB.", ".BwwwwB.", ".BwddwB.", ".BwwwwB.", ".BwddwB.", ".BwwwwB.", ".BBBBBB.", "........"],
    "home": ["...yy...", "..yyyy..", ".yyyyyy.", "yyyyyyyy", ".ywwwwy.", ".ywkkwy.", ".ywkkwy.", ".yyyyyy."],
}
TYPE_ICON = {"source": "source", "transfo": "transfo", "coffret": "coffret", "tgbt": "tgbt", "armoire": "armoire",
             "api": "api", "pc": "pc", "bpv": "btn", "bpr": "btn", "au": "au", "com": "com", "cap": "cap", "mee": "mee",
             "vv": "light", "vr": "light", "vo": "light", "lampe": "lampe", "moteur": "moteur", "conv": "conv",
             "mse": "mse", "radiateur": "radiateur", "borne": "borne", "cpi": "cpi", "dmot": "drv", "etoile": "drv",
             "progressif": "drv", "variateur": "drv", "im": "hta", "qm": "hta", "dm": "hta", "cm": "hta", "acr": "acr",
             "sht": "sect", "dht": "disj", "tht": "trhtb", "rch": "regl", "jdb": "jdb", "bcd": "condo",
             "ge": "ge", "ais": "ais", "asi": "asi", "gfroid": "gfroid", "cta": "cta", "irm": "irm", "scanner": "scanner",
             "sterilo": "sterilo", "four": "four", "baie": "baie", "ascenseur": "ascenseur",
             "baie_sto": "baie_sto", "baie_res": "baie_res"}
TINT = {"bpv": HEX["green"], "bpr": HEX["red"], "vv": HEX["green"], "vr": HEX["red"], "vo": HEX["orange"]}


def _icon(rows, scale=1):
    im = Image.new("RGBA", (8 * scale, 8 * scale), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        assert len(row) == 8, (rows, row)
        for x, c in enumerate(row):
            if c != ".":
                for dx in range(scale):
                    for dy in range(scale):
                        im.putpixel((x * scale + dx, y * scale + dy), rgba(c))
    return im


ICON, ICON2 = {}, {}
for _n, _rows in ICONS.items():
    ICON[_n] = glyph("i_" + _n, _icon(_rows), 7) + sp(1)          # 2 mono cells
    ICON2[_n] = glyph("I_" + _n, _icon(_rows, 2), 15)             # card: drawn on its 2nd line, reaching up

# ---------------------------------------------------------------- small pieces
def _img(w, h, rows=None, fill=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if rows:
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c != ".":
                    im.putpixel((x, y), rgba(c) if fill is None else fill)
    return im


# state dot (white, tinted by the text colour): 5 x 5
DOT = glyph("dot", _img(5, 7, [".....", ".www.", "wwwww", "wwwww", "wwwww", ".www.", "....."]), 6) + sp(-1)   # 1 mono cell
# tree: vertical, tee, corner (9 x 9: continuous from a line to the next); each one is 2 mono cells
_t = lambda rows: _img(9, 9, rows)
TREE = {
    "v": glyph("t_v", _t(["...l....."] * 9), 7),
    "tee": glyph("t_tee", _t(["...l....."] * 4 + ["...llllll"] + ["...l....."] * 4), 7),
    "end": glyph("t_end", _t(["...l....."] * 4 + ["...llllll"] + ["........."] * 4), 7),
    "blank": sp(10),
}
# gauge: 10 segments of 3 x 5 (+1), coloured by the text colour; G_BAR[n] = n lit segments
_seg_on = glyph("seg1", _img(3, 7, ["..."] + ["www"] * 5 + ["..."]), 7)
_seg_off = glyph("seg0", _img(3, 7, ["..."] + ["lll"] * 5 + ["..."]), 7)
SEG_ON, SEG_OFF = _seg_on, _seg_off

# ---------------------------------------------------------------- chips (tabs, drawn buttons): text in the vanilla font
MCW = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mcw.json"), encoding="utf-8"))


def text_w(s):
    """advance of a string in the vanilla font (build time only: static labels)"""
    return sum(MCW.get(c, 6) for c in s)


CHIP_H, CHIP_ASC = 12, 10          # chip: drawn on the 2nd of two lines, its top 6 px below the 1st line top
CHIP_COL = {"on": ("y", "Y", "Y"), "off": ("l", "L", "S"), "go": ("E", "e", "k"), "warn": ("R", "r", "k")}


def _chip_piece(kind, w, part):
    """part: l (left cap, 2 px), m (middle, w px), r (right cap, 2 px)"""
    fill, edge, under = CHIP_COL[kind]
    im = Image.new("RGBA", (w, CHIP_H), (0, 0, 0, 0))
    for x in range(w):
        top = 1 if (part == "l" and x == 0) or (part == "r" and x == w - 1) else 0
        bot = CHIP_H - (4 if top else 3)
        for y in range(top, bot + 1):
            im.putpixel((x, y), rgba(fill))
        if not top:
            im.putpixel((x, 1), rgba(edge))
            im.putpixel((x, CHIP_H - 2), rgba(under))
    return im


CHIP = {k: {"l": glyph(f"chip_{k}_l", _chip_piece(k, 2, "l"), CHIP_ASC),
            "r": glyph(f"chip_{k}_r", _chip_piece(k, 2, "r"), CHIP_ASC),
            "m": {1 << i: glyph(f"chip_{k}_{1 << i}", _chip_piece(k, 1 << i, "m"), CHIP_ASC) for i in range(8)}}
        for k in CHIP_COL}


def chip_bg(kind, w):
    """background of a chip w px wide (advance w)"""
    p = CHIP[kind]
    out, n = p["l"] + sp(-1), w - 4
    for v in sorted(p["m"], reverse=True):
        while n >= v:
            out += p["m"][v] + sp(-1)
            n -= v
    return out + p["r"] + sp(-1)


def chip_w(labels, icon=None):
    """width of a chip that fits each of labels (one per language), a multiple of a mono cell"""
    w = (13 + 6 if icon else 12) + max(text_w(x) for x in labels)
    return -(-w // CW) * CW


def chip(label, kind="off", icon=None, w=None, color=None):
    """drawn button: [background][back][icon][label centred, vanilla letters]; returns (components, advance).
    It covers two lines: put it on the 2nd one (the label sits on that line). The label carries its own
    paddings (one string per language), the chip keeps its width w."""
    x0 = 13 if icon else 0
    tw = text_w(label)
    w = w or chip_w([label], icon)
    assert x0 + tw <= w, (label, w)
    left = (w - x0 - tw) // 2
    col = color or {"on": "#1A1B20", "off": HEX["text"], "go": "#FFFFFF", "warn": "#FFFFFF"}[kind]
    head = chip_bg(kind, w) + sp(-w) + ((sp(4) + G["i_" + icon]) if icon else "")
    lab = {"text": sp(left) + label + sp(w - x0 - left - tw), "font": FONT, "color": col}
    if kind == "on":
        lab["shadow_color"] = 0
    return [c(head), lab], w


# ---------------------------------------------------------------- component helpers (datapack side)
def c(text, font=FONT, color="#FFFFFF", **kw):
    d = {"text": text, "font": font, "color": color}
    if font == FONT:
        d["shadow_color"] = 0
    d.update(kw)
    return d


def bg(kind):
    """start of a panel line: its background, then the cursor at the content start"""
    return c(LINES[kind])


def end():
    return c(sp(PAD) + "\n")


def mono(text, color=HEX["text"], **kw):
    return c(text, MONO, color, **kw)


def bar(n, color):
    """load gauge: 10 segments (40 px = 8 mono cells), n lit in colour"""
    return [c(SEG_ON * n, color=color), c(SEG_OFF * (10 - n))]


# ---------------------------------------------------------------- fonts
def big_font(vanilla_default):
    """elec:big: the vanilla ASCII and accented sheets at twice their size"""
    prov = []
    for p in vanilla_default["providers"]:
        if p.get("file") in ("minecraft:font/ascii.png", "minecraft:font/accented.png"):
            q = dict(p)
            q["height"] = 2 * p.get("height", 8)
            q["ascent"] = 2 * p["ascent"]
            prov.append(q)
    # the space first (the sheet's own space is an empty cell: 1 px wide), the normal letters for the rest (–, ⚡…)
    return {"providers": [{"type": "space", "advances": {" ": 8}}] + prov + [{"type": "reference", "id": "minecraft:default"}]}


# the two sheets of the vanilla default font (character grids of assets/minecraft/font/include/default.json)
VANILLA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mc_default_font.json")


def save(root):
    """writes the fonts and textures of the kit into the resource pack folder root"""
    fdir = os.path.join(root, "assets", "elec", "font")
    tdir = os.path.join(root, "assets", "elec", "textures", "font")
    os.makedirs(fdir, exist_ok=True)
    os.makedirs(tdir, exist_ok=True)
    prov = [{"type": "space", "advances": {**{v: -k for k, v in NEG.items()}, **{v: k for k, v in POS.items()}}}]
    tail = [{"type": "reference", "id": "minecraft:default"}]
    for i, (ch, img, ascent) in enumerate(_glyphs):
        # the game refuses the whole font if one glyph breaks these rules (every glyph would show as a box)
        assert ascent <= img.height and img.width <= 256 and img.height <= 256, (i, img.size, ascent)
        img.save(os.path.join(tdir, f"ui_{i}.png"))
        prov.append({"type": "bitmap", "file": f"elec:font/ui_{i}.png", "height": img.height, "ascent": ascent, "chars": [ch]})
    with open(os.path.join(fdir, "ui.json"), "w", encoding="utf-8") as f:
        json.dump({"providers": prov + tail}, f, ensure_ascii=False)
    with open(VANILLA, encoding="utf-8") as f:
        van = json.load(f)
    with open(os.path.join(fdir, "big.json"), "w", encoding="utf-8") as f:
        json.dump(big_font(van), f, ensure_ascii=False)
    return len(_glyphs)
