# -*- coding: utf-8 -*-
"""Resource pack of "Électricien Réaliste": 3D models + textures drawn in pixel art."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, REF
import json, os, sys, random, math, shutil, zlib
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw
from geom import MODELS, TYPES, TOOLS, DISPLAY

ROOT = sys.argv[1] if len(sys.argv) > 1 else BUILD + "/ElectricienRealiste_RP"
shutil.rmtree(os.path.join(ROOT, "assets"), ignore_errors=True)   # the build folder is reused: no stale files
TEX_B = os.path.join(ROOT, "assets/elec/textures/block")
TEX_I = os.path.join(ROOT, "assets/elec/textures/item")
FILES = {}

# ------------------------------------------------------------------ tiny 3x5 font
FONT = {
    "Y": ["101", "101", "010", "010", "010"],
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"], "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"], "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "H": ["101", "101", "111", "101", "101"], "I": ["111", "010", "010", "010", "111"], "K": ["101", "110", "100", "110", "101"],
    "L": ["100", "100", "100", "100", "111"], "M": ["101", "111", "111", "101", "101"], "N": ["110", "101", "101", "101", "101"],
    "O": ["010", "101", "101", "101", "010"], "P": ["110", "101", "110", "100", "100"], "Q": ["010", "101", "101", "110", "011"],
    "R": ["110", "101", "110", "101", "101"], "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"], "V": ["101", "101", "101", "101", "010"], "W": ["101", "101", "111", "111", "101"],
    "Z": ["111", "001", "010", "100", "111"], "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"], "3": ["110", "001", "010", "001", "110"], "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "110", "001", "110"], "6": ["011", "100", "111", "101", "111"], "8": ["111", "101", "111", "101", "111"],
    "m": ["000", "000", "110", "111", "101"], "k": ["100", "101", "110", "110", "101"], "~": ["000", "000", "011", "110", "000"],
    "-": ["000", "000", "111", "000", "000"], ",": ["000", "000", "000", "010", "100"], ".": ["000", "000", "000", "000", "010"],
    " ": ["000", "000", "000", "000", "000"], "%": ["101", "001", "010", "100", "101"], "/": ["001", "001", "010", "100", "100"],
}


def txt(img, x, y, s, col):
    px = img.load()
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for j, row in enumerate(g):
            for i, b in enumerate(row):
                if b == "1" and 0 <= x + i < img.width and 0 <= y + j < img.height:
                    px[x + i, y + j] = col
        x += 4


def txt_w(s):
    return len(s) * 4 - 1


# ------------------------------------------------------------------ drawing helpers
def new(w, h, col=(0, 0, 0, 0)):
    img = Image.new("RGBA", (w, h), col)
    return img, ImageDraw.Draw(img)


def noise(img, amt, seed):
    rnd = random.Random(seed)
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            d = rnd.randint(-amt, amt)
            px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)), a)
    return img


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + ((c[3],) if len(c) == 4 else (255,))


def box(d, x0, y0, x1, y1, col, light=None, dark=None):
    d.rectangle([x0, y0, x1, y1], fill=col)
    if light:
        d.line([x0, y0, x1, y0], fill=light)
        d.line([x0, y0, x0, y1], fill=light)
    if dark:
        d.line([x0, y1, x1, y1], fill=dark)
        d.line([x1, y0, x1, y1], fill=dark)


def screw(d, cx, cy, r=2, col=(170, 172, 176), slot=(60, 60, 64)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=shade(col, 0.6))
    d.line([cx - r + 1, cy, cx + r - 1, cy], fill=slot)


def save(img, name, item=False):
    path = os.path.join(TEX_I if item else TEX_B, name + ".png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


def flat(name, col, amt=4, size=32, seed=None):
    img, _ = new(size, size, col + (255,))
    save(noise(img, amt, seed or zlib.crc32(name.encode()) & 0xffff), name)


# ------------------------------------------------------------------ materials
flat("gris", (196, 199, 196), 4)
flat("gris_fonce", (86, 90, 95), 4)
flat("noir", (38, 38, 42), 3)
flat("noir_mat", (24, 24, 27), 3)
flat("blanc", (232, 232, 226), 3)
flat("jaune", (236, 188, 24), 4)
flat("rouge", (184, 30, 30), 4)
flat("vert", (44, 138, 70), 4)
flat("bleu", (40, 84, 150), 5)
flat("bleu_fonce", (26, 56, 108), 4)
flat("bleu_capteur", (36, 96, 186), 4)
flat("caoutchouc", (40, 40, 43), 6)

for name, base in (("metal", (178, 182, 188)), ("metal_fonce", (112, 116, 122))):
    img, d = new(32, 32, base + (255,))
    rnd = random.Random(name)
    for y in range(32):
        v = rnd.randint(-10, 10)
        d.line([0, y, 31, y], fill=shade(base, 1 + v / 100))
    save(noise(img, 3, 7), name)

img, d = new(32, 32, (160, 166, 170, 255))
noise(img, 12, 11)
save(img, "tole")

img, d = new(32, 32, (204, 208, 212, 255))
for y in (7, 15, 23, 31):
    d.line([0, y, 31, y], fill=(150, 154, 160))
    d.line([0, y - 1, 31, y - 1], fill=(225, 228, 232))
save(noise(img, 2, 3), "alu")

img, d = new(32, 32, (150, 154, 160, 255))
for k in range(-32, 64, 3):
    d.line([k, 0, k + 32, 32], fill=(96, 100, 106))
save(noise(img, 3, 5), "filetage")

img, d = new(32, 32, (196, 199, 196, 255))
for y in range(4, 30, 4):
    for x in range(3, 30, 9):
        d.rectangle([x, y, x + 6, y + 1], fill=(60, 62, 64))
save(noise(img, 3, 9), "aeration")

for name, horiz in (("ailettes_h", True), ("ailettes_v", False)):
    img, d = new(32, 32, (40, 84, 150, 255))
    for k in range(0, 32, 3):
        if horiz:
            d.line([0, k, 31, k], fill=(22, 50, 96))
            d.line([0, k + 1, 31, k + 1], fill=(62, 110, 182))
        else:
            d.line([k, 0, k, 31], fill=(22, 50, 96))
            d.line([k + 1, 0, k + 1, 31], fill=(62, 110, 182))
    save(noise(img, 3, 13), name)

# ------------------------------------------------------------------ detailed faces
# green terminal block (PLC)
img, d = new(64, 8, (44, 138, 70, 255))
for i in range(12):
    x = 3 + i * 5 + (2 if i >= 6 else 0)
    d.rectangle([x - 2, 1, x + 2, 6], fill=(36, 116, 58))
    screw(d, x, 4, 2)
d.line([0, 0, 63, 0], fill=(70, 170, 96))
d.line([0, 7, 63, 7], fill=(26, 90, 44))
save(img, "bornier")

img, d = new(16, 16, (190, 192, 190, 255))
for i in range(4):
    x = 2 + i * 4
    d.rectangle([x - 1, 1, x + 2, 14], fill=(150, 152, 150))
    screw(d, x + 1, 4, 1)
    screw(d, x + 1, 11, 1)
save(img, "bornier_gris")

img, d = new(32, 32, (10, 12, 16, 255))
d.rectangle([0, 0, 31, 31], outline=(70, 74, 80))
for k in range(6):
    d.line([4 + k, 2, 2, 4 + k], fill=(28, 32, 40))
save(img, "vitre_led")

for word, tex_name in (("API", "etiq_api"), ("PLC", "etiq_api_en")):
    img, d = new(32, 16, (240, 240, 236, 255))
    d.rectangle([0, 0, 31, 15], outline=(160, 160, 160))
    d.rectangle([2, 2, 29, 4], fill=(20, 90, 170))
    big = Image.new("RGBA", (12, 5), (0, 0, 0, 0))
    txt(big, 0, 0, word, (20, 40, 80, 255))
    img.alpha_composite(big.resize((24, 10), Image.NEAREST), (4, 5))
    save(img, tex_name)

img, d = new(16, 8, (30, 30, 34, 255))
d.rectangle([2, 1, 8, 6], fill=(190, 192, 196))
d.rectangle([3, 2, 7, 5], fill=(40, 40, 44))
d.rectangle([11, 2, 13, 3], fill=(60, 200, 80))
d.rectangle([11, 5, 13, 6], fill=(230, 160, 30))
save(img, "port_rj45")

# PC screen: ladder software
img, d = new(64, 40, (14, 22, 40, 255))
d.rectangle([0, 0, 63, 4], fill=(36, 92, 170))
txt(img, 2, 0, "LADDER", (230, 236, 255, 255))
d.rectangle([0, 5, 9, 39], fill=(24, 34, 58))
for y in range(8, 38, 4):
    d.line([2, y, 7, y], fill=(90, 110, 150))
d.line([13, 7, 13, 37], fill=(80, 220, 120))
d.line([60, 7, 60, 37], fill=(80, 220, 120))
for k, y in enumerate((11, 19, 27, 34)):
    on = k in (0, 2)
    c = (80, 220, 120) if on else (130, 140, 160)
    d.line([13, y, 60, y], fill=c)
    for cx in (22, 34):
        d.rectangle([cx - 2, y - 2, cx + 2, y + 2], fill=(14, 22, 40))
        d.line([cx - 2, y - 2, cx - 2, y + 2], fill=c)
        d.line([cx + 2, y - 2, cx + 2, y + 2], fill=c)
    d.ellipse([51, y - 3, 57, y + 3], fill=(14, 22, 40), outline=c)
d.line([18, 11, 18, 15], fill=(80, 220, 120))
d.line([18, 15, 28, 15], fill=(80, 220, 120))
d.line([28, 11, 28, 15], fill=(80, 220, 120))
save(img, "ecran")

img, d = new(64, 16, (70, 74, 80, 255))
for row in range(4):
    for col in range(15):
        x = 2 + col * 4 + (row % 2)
        y = 2 + row * 3
        d.rectangle([x, y, x + 2, y + 1], fill=(30, 32, 36))
        d.point([x, y], fill=(110, 114, 120))
d.rectangle([18, 14, 44, 15], fill=(30, 32, 36))
save(img, "clavier")

img, d = new(16, 32, (26, 26, 30, 255))
d.rectangle([2, 3, 13, 5], fill=(60, 62, 70))
d.rectangle([2, 7, 13, 8], fill=(60, 62, 70))
for y in range(14, 29, 2):
    d.line([3, y, 12, y], fill=(48, 50, 56))
d.ellipse([6, 10, 9, 12], fill=(40, 140, 255))
save(img, "tour")

# ---- modular devices (white body, dark grey toggle, like the usual European DIN-rail ranges)
MOD_W = (238, 238, 234)
MOD_G = (212, 213, 210)
MOD_D = (58, 60, 64)


def mod_base(w, h):
    img, d = new(w, h, MOD_W + (255,))
    d.rectangle([0, 0, w - 1, 5], fill=MOD_G)                       # top terminal cover
    d.rectangle([0, h - 6, w - 1, h - 1], fill=MOD_G)               # bottom terminal cover
    for x in (w // 4, 3 * w // 4):
        for y in (2, h - 4):
            d.rectangle([x - 2, y - 1, x + 2, y + 2], fill=(90, 92, 96))   # terminal openings
            d.point([x, y], fill=(170, 172, 176))
    d.line([0, 6, w - 1, 6], fill=(196, 197, 194))
    d.line([0, h - 7, w - 1, h - 7], fill=(196, 197, 194))
    d.rectangle([0, 0, w - 1, h - 1], outline=(186, 188, 186))
    d.line([w // 2, 7, w // 2, h - 8], fill=(226, 226, 222))           # joint between the two poles
    return img, d


def fine_print(d, x0, y0, rows, w):
    for r in range(rows):
        for x in range(x0, x0 + w, 2):
            if (x * 7 + r * 3) % 5:
                d.point([x, y0 + r * 2], fill=(150, 152, 156))


# 2P breaker: toggle window, contact position indicator window (the coloured block is a display entity)
img, d = mod_base(32, 52)
fine_print(d, 3, 9, 2, 18)
d.rectangle([24, 5, 31, 9], fill=(40, 42, 46))
d.rectangle([4, 13, 27, 37], fill=MOD_D)
d.rectangle([5, 14, 26, 36], fill=(150, 152, 150))                  # toggle recess, light so the toggle shows
for y in range(16, 36, 3):
    d.line([6, y, 25, y], fill=(136, 138, 136))
txt(img, 28, 15, "I", (40, 40, 44, 255))
txt(img, 28, 31, "O", (40, 40, 44, 255))
save(noise(img, 2, 61), "mod_disj")
# 2P residual current device: same body, test button T
img, d = mod_base(32, 52)
fine_print(d, 3, 9, 2, 22)
d.rectangle([4, 13, 27, 37], fill=MOD_D)
d.rectangle([5, 14, 26, 36], fill=(150, 152, 150))                  # toggle recess, light so the toggle shows
for y in range(16, 36, 3):
    d.line([6, y, 25, y], fill=(136, 138, 136))
d.rectangle([24, 39, 30, 44], fill=(150, 152, 156), outline=(90, 92, 96))
txt(img, 26, 39, "T", (30, 30, 34, 255))
save(noise(img, 2, 62), "mod_ddr")
# blank cover plate in place of the RCD
img, d = new(32, 52, MOD_W + (255,))
d.rectangle([0, 0, 31, 51], outline=(196, 197, 194))
for x in (8, 16, 24):
    d.line([x, 3, x, 48], fill=(226, 226, 222))
save(noise(img, 2, 63), "obturateur")
img, d = new(16, 16, (222, 223, 220, 255))
for y in range(2, 15, 3):
    d.line([1, y, 14, y], fill=(206, 207, 204))
save(noise(img, 2, 64), "mod_cote")

# ---- TGBT cabinet (light grey sheet steel) and moulded-case breaker
flat("armoire", (206, 208, 204), 3)
img, d = new(36, 72, (206, 208, 204, 255))
noise(img, 3, 71)
d.rectangle([0, 0, 35, 71], outline=(160, 162, 158))
d.rectangle([1, 1, 34, 70], outline=(224, 226, 222))
d.rectangle([5, 11, 30, 42], fill=(40, 42, 46))                    # cut-out for the breaker (and Vigi)
d.rectangle([4, 10, 31, 43], outline=(150, 152, 148))
d.rectangle([4, 45, 31, 61], outline=(150, 152, 148))               # status screen frame
for y in range(63, 70, 2):
    d.line([8, y, 27, y], fill=(120, 122, 118))                     # louvres
d.polygon([(18, 2), (22, 8), (14, 8)], fill=(20, 20, 20))
d.polygon([(18, 3), (21, 7), (15, 7)], fill=(240, 196, 20))
save(img, "armoire_porte")
img, d = new(36, 52, (34, 35, 38, 255))
d.rectangle([0, 0, 35, 51], outline=(20, 20, 22))
d.rectangle([2, 0, 33, 5], fill=(54, 56, 60))                       # terminal shields
for x in (8, 18, 28):
    d.rectangle([x - 2, 1, x + 2, 4], fill=(22, 22, 24))
    d.rectangle([x - 2, 47, x + 2, 50], fill=(22, 22, 24))
fine_print(d, 4, 7, 2, 28)
d.rectangle([4, 10, 31, 37], fill=(196, 198, 196))                 # front plate
d.rectangle([13, 12, 22, 38], fill=(112, 114, 116), outline=(60, 62, 64))   # toggle slot
txt(img, 25, 13, "I", (30, 30, 34, 255))
txt(img, 25, 31, "O", (30, 30, 34, 255))
d.line([24, 22, 26, 22], fill=(200, 40, 30))                        # tripped mark
d.rectangle([3, 39, 32, 49], fill=(222, 224, 222))                 # trip unit (its settings are a text display)
d.rectangle([29, 40, 31, 42], fill=(200, 40, 30))                   # push to trip
save(noise(img, 2, 72), "mccb_face")
flat("mccb_cote", (36, 37, 40), 3)
img, d = new(36, 14, (34, 35, 38, 255))
d.rectangle([3, 2, 32, 11], fill=(210, 212, 210))
d.ellipse([5, 4, 10, 9], fill=(70, 72, 76), outline=(30, 30, 34))
d.line([7, 6, 9, 5], fill=(240, 240, 240))
d.rectangle([26, 4, 30, 8], fill=(150, 152, 156), outline=(90, 92, 96))
txt(img, 27, 4, "T", (30, 30, 34, 255))
save(noise(img, 2, 73), "vigi_face")

# ---- insulation monitoring device (CPI / IMD)
img, d = new(30, 40, (196, 199, 196, 255))
noise(img, 3, 81)
d.rectangle([0, 0, 29, 39], outline=(150, 152, 150))
txt(img, 3, 2, "ISO", (30, 60, 120, 255))   # same word in both languages
d.rectangle([2, 9, 27, 25], fill=(20, 32, 24))                      # display window
d.rectangle([22, 2, 27, 7], fill=(60, 62, 66))                      # LED bezel
for x, l in ((5, "T"), (17, "R")):
    d.rectangle([x, 29, x + 7, 35], fill=(90, 92, 96), outline=(50, 52, 56))
    txt(img, x + 2, 30, l, (240, 240, 240, 255))
save(img, "cpi_face")

img, d = new(16, 16, (240, 240, 236, 255))
d.polygon([(8, 1), (15, 14), (1, 14)], fill=(20, 20, 20))
d.polygon([(8, 3), (13, 13), (3, 13)], fill=(240, 196, 20))
d.line([(9, 5), (7, 9), (9, 9), (7, 12)], fill=(20, 20, 20))
save(img, "danger")

img, d = new(16, 16, (186, 190, 196, 255))
d.ellipse([1, 1, 14, 14], fill=(212, 216, 222), outline=(120, 124, 130))
d.ellipse([4, 4, 11, 11], fill=(50, 52, 56))
save(img, "collerette")

img, d = new(32, 8, (244, 244, 240, 255))
d.rectangle([0, 0, 31, 7], outline=(150, 150, 150))
save(img, "etiquette")

img, d = new(32, 32, (236, 188, 24, 255))
d.ellipse([1, 1, 30, 30], fill=(248, 206, 40), outline=(170, 130, 10))
d.ellipse([9, 9, 22, 22], fill=(140, 20, 20))
for k in range(16):
    a = k * math.pi / 8
    x, y = 15.5 + 11 * math.cos(a), 15.5 + 11 * math.sin(a)
    d.point([int(x), int(y)], fill=(40, 30, 10))
save(noise(img, 2, 21), "au_disque")

img, d = new(16, 16, (36, 96, 186, 255))
d.ellipse([1, 1, 14, 14], fill=(230, 120, 20), outline=(20, 60, 130))
d.ellipse([4, 4, 11, 11], fill=(245, 150, 40))
save(img, "capteur_face")

img, d = new(32, 32, (238, 238, 232, 255))
d.rectangle([2, 2, 29, 29], outline=(190, 190, 186))
d.rectangle([3, 3, 28, 28], outline=(214, 214, 210))
save(img, "lampe_cadre")

img, d = new(32, 32, (36, 38, 42, 255))
for r in (14, 11, 8, 5):
    d.ellipse([16 - r, 16 - r, 15 + r, 15 + r], outline=(110, 114, 120))
for k in range(8):
    a = k * math.pi / 4
    d.line([16, 16, 16 + 14 * math.cos(a), 16 + 14 * math.sin(a)], fill=(110, 114, 120))
d.ellipse([13, 13, 18, 18], fill=(150, 154, 160))
save(img, "grille")

img, d = new(32, 24, (196, 200, 206, 255))
d.rectangle([0, 0, 31, 23], outline=(120, 124, 130))
for i, line in enumerate(["M 3~", "1,5kW", "400V", "1450"]):
    txt(img, 2, 2 + i * 5, line, (30, 30, 34, 255))
d.ellipse([24, 3, 29, 8], fill=(40, 84, 150))
save(img, "plaque")

img, d = new(32, 32, (42, 42, 45, 255))
noise(img, 5, 31)
for y0 in (2, 12, 22):
    for x in range(4, 30):
        dy = abs(x - 16) // 2
        d.point([x, y0 + dy], fill=(70, 70, 74))
        d.point([x, y0 + dy + 1], fill=(26, 26, 28))
save(img, "bande")

for name, label, led in (("module_e", "I", (60, 210, 90)), ("module_s", "Q", (220, 50, 40))):
    img, d = new(16, 32, (196, 199, 196, 255))
    d.rectangle([0, 0, 15, 5], fill=(60, 160, 90))
    d.rectangle([0, 26, 15, 31], fill=(60, 160, 90))
    for x in (4, 11):
        screw(d, x, 2, 2)
        screw(d, x, 29, 2)
    d.rectangle([3, 9, 12, 20], fill=(236, 236, 230))
    big = Image.new("RGBA", (3, 5), (0, 0, 0, 0))
    txt(big, 0, 0, label, (30, 30, 30, 255))
    img.alpha_composite(big.resize((6, 10), Image.NEAREST), (5, 10))
    d.rectangle([6, 22, 9, 24], fill=led)
    save(img, name)

# ------------------------------------------------------------------ redstone I/O modules (full block)
for name, title, led_on, led_off, letter in (("rel_face", "RELAIS", (255, 70, 40), (90, 24, 20), "Q"),
                                             ("ent_face", "ENTREE", (70, 240, 100), (24, 80, 36), "I"),
                                             ("rel_face_X_en", "RELAY", (255, 70, 40), (90, 24, 20), "Q"),
                                             ("ent_face_X_en", "INPUT", (70, 240, 100), (24, 80, 36), "I")):
    for state in ("off", "on"):
        img, d = new(32, 32, (64, 68, 74, 255))
        noise(img, 3, 41)
        d.rectangle([0, 0, 31, 31], outline=(40, 42, 46))
        d.rectangle([2, 1, 29, 5], fill=(44, 138, 70))
        d.rectangle([2, 26, 29, 30], fill=(44, 138, 70))
        for x in (5, 11, 17, 23):
            screw(d, x + 1, 3, 2)
            screw(d, x + 1, 28, 2)
        d.rectangle([3, 8, 28, 14], fill=(232, 232, 226))
        txt(img, 16 - txt_w(title) // 2, 9, title, (30, 30, 34, 255))
        big = Image.new("RGBA", (3, 5), (0, 0, 0, 0))
        txt(big, 0, 0, letter, (220, 224, 230, 255))
        img.alpha_composite(big.resize((6, 10), Image.NEAREST), (6, 15))
        col = led_on if state == "on" else led_off
        d.ellipse([19, 16, 26, 23], fill=col, outline=(20, 20, 22))
        if state == "on":
            d.point([21, 18], fill=(255, 240, 220))
            d.point([20, 18], fill=(255, 220, 200))
        save(img, name.replace("_X", "_" + state) if "_X" in name else f"{name}_{state}")
img, d = new(32, 32, (92, 96, 102, 255))
noise(img, 3, 43)
for y in range(6, 27, 4):
    d.rectangle([6, y, 25, y + 1], fill=(50, 52, 56))
d.rectangle([0, 0, 31, 31], outline=(60, 62, 66))
save(img, "module_cote")
img, d = new(32, 32, (92, 96, 102, 255))
d.rectangle([3, 3, 28, 28], fill=(44, 138, 70))
for x in (8, 16, 24):
    for y in (9, 22):
        screw(d, x, y, 2)
d.rectangle([0, 0, 31, 31], outline=(60, 62, 66))
save(img, "module_dessus")

# ------------------------------------------------------------------ MV / LV grid
flat("gris_tr", (122, 130, 124), 4)
img, d = new(32, 32, (122, 130, 124, 255))
for x in range(0, 32, 3):
    d.line([x, 0, x, 31], fill=(84, 92, 86))
    d.line([x + 1, 0, x + 1, 31], fill=(150, 158, 152))
save(noise(img, 2, 51), "ailettes_tr")
for name, base, dark, light in (("porcelaine", (120, 58, 30), (78, 36, 18), (160, 84, 48)),
                                ("porcelaine_bt", (226, 222, 210), (170, 166, 156), (246, 244, 236))):
    img, d = new(32, 32, base + (255,))
    for y in range(0, 32, 4):
        d.line([0, y, 31, y], fill=light)
        d.line([0, y + 2, 31, y + 2], fill=dark)
    save(img, name)
for name, lines in (("plaque_tr", ["20kV", "400V", "50kVA"]), ("plaque_ps", ["63kV", "20kV", "HTB"])):
    img, d = new(32, 24, (196, 200, 206, 255))
    d.rectangle([0, 0, 31, 23], outline=(120, 124, 130))
    for i, l in enumerate(lines):
        txt(img, 2, 2 + i * 7, l, (30, 30, 34, 255))
    save(img, name)
img, d = new(32, 48, (240, 242, 240, 255))
d.rectangle([0, 0, 31, 47], outline=(180, 184, 180))
d.rectangle([5, 6, 26, 20], fill=(20, 26, 34))
d.rectangle([0, 26, 31, 30], fill=(40, 170, 90))
d.ellipse([10, 33, 21, 44], fill=(60, 64, 70), outline=(30, 30, 34))
for x, y in ((13, 36), (18, 36), (15, 40)):
    d.point([x, y], fill=(200, 200, 200))
save(img, "borne_face")
img, d = new(64, 40, (238, 238, 234, 255))
for x in range(2, 64, 4):
    d.rectangle([x, 3, x + 1, 36], fill=(206, 206, 200))
d.rectangle([0, 0, 63, 2], fill=(220, 220, 214))
d.rectangle([0, 0, 63, 39], outline=(190, 190, 186))
save(img, "radiateur")
img, d = new(8, 16, (240, 240, 236, 255))
d.ellipse([1, 2, 6, 7], fill=(200, 200, 196), outline=(140, 140, 136))
d.line([3, 3, 4, 6], fill=(60, 60, 60))
save(img, "thermostat")

# ------------------------------------------------------------------ tools (16x16)
img, d = new(16, 16)
for i in range(6):                       # handle
    x, y = 2 + i, 13 - i
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(200, 30, 30))
d.line([(3, 12), (6, 9)], fill=(250, 210, 30))
for i in range(6, 12):                   # insulated shaft
    d.point([2 + i, 13 - i], fill=(200, 30, 30) if i < 10 else (200, 204, 210))
    d.point([3 + i, 13 - i], fill=(130, 20, 20) if i < 10 else (120, 124, 130))
d.point([14, 1], fill=(220, 224, 230))
save(img, "tournevis", item=True)

img, d = new(16, 16)
d.rectangle([5, 4, 10, 15], fill=(240, 196, 24), outline=(120, 90, 10))
d.rectangle([6, 6, 9, 9], fill=(30, 40, 40))
for y in (11, 13):
    d.point([7, y], fill=(220, 30, 30))
    d.point([8, y], fill=(60, 200, 80))
d.rectangle([7, 0, 8, 3], fill=(30, 30, 30))
d.point([7, 0], fill=(200, 204, 210))
save(img, "vat", item=True)

img, d = new(16, 16)
d.rectangle([3, 1, 12, 15], fill=(240, 196, 24), outline=(120, 90, 10))
d.rectangle([4, 2, 11, 6], fill=(150, 170, 150))
txt(img, 5, 2, "8", (30, 40, 30, 255))
txt(img, 8, 2, "8", (30, 40, 30, 255))
d.ellipse([5, 8, 10, 13], fill=(40, 40, 44))
d.line([7, 10, 9, 9], fill=(240, 240, 240))
d.point([4, 14], fill=(220, 30, 30))
d.point([11, 14], fill=(20, 20, 20))
save(img, "multimetre", item=True)

img, d = new(16, 16)
red, dark = (210, 40, 30), (130, 20, 16)
d.rectangle([5, 9, 11, 15], fill=red, outline=dark)      # cuff
d.rectangle([4, 4, 11, 10], fill=red)                    # palm
for x in (4, 6, 8, 10):                                  # fingers
    d.rectangle([x, 1, x + 1, 5], fill=red)
    d.point([x + 1, 1], fill=dark)
d.rectangle([12, 6, 13, 9], fill=red)                    # thumb
d.line([5, 12, 11, 12], fill=(250, 210, 30))
save(img, "gants", item=True)

img, d = new(16, 16)
d.arc([4, 1, 11, 10], 180, 360, fill=(190, 194, 200), width=2)
d.line([4, 5, 4, 8], fill=(190, 194, 200))
d.line([5, 5, 5, 8], fill=(150, 154, 160))
d.line([10, 5, 10, 8], fill=(190, 194, 200))
d.line([11, 5, 11, 8], fill=(150, 154, 160))
d.rectangle([3, 7, 12, 15], fill=(200, 30, 30), outline=(120, 16, 16))
d.ellipse([6, 9, 9, 12], fill=(20, 20, 20))
d.point([7, 13], fill=(20, 20, 20))
save(img, "cadenas", item=True)
img, d = new(16, 16)
d.rectangle([5, 7, 11, 15], fill=(240, 196, 24), outline=(120, 90, 10))
d.rectangle([6, 9, 10, 11], fill=(150, 170, 150))
d.arc([2, 0, 14, 11], 180, 360, fill=(220, 40, 30), width=2)
d.line([2, 5, 4, 8], fill=(220, 40, 30))
d.line([14, 5, 12, 8], fill=(220, 40, 30))
d.point([8, 13], fill=(30, 30, 30))
save(img, "pince", item=True)


# ------------------------------------------------------------------ models
LOCAL2MODEL = {"front": "north", "back": "south", "px": "west", "nx": "east", "up": "up", "down": "down"}


def clamp_uv(u0, u1):
    lo, hi = min(u0, u1), max(u0, u1)
    if hi - lo > 16:
        lo, hi = 0, 16
    if lo < 0:
        hi -= lo
        lo = 0
    if hi > 16:
        lo -= hi - 16
        hi = 16
    return (lo, hi) if u0 <= u1 else (hi, lo)


def auto_uv(face, f, t):
    x1, y1, z1 = f
    x2, y2, z2 = t
    if face == "north":
        u = (16 - x2, 16 - x1); v = (16 - y2, 16 - y1)
    elif face == "south":
        u = (x1, x2); v = (16 - y2, 16 - y1)
    elif face == "west":
        u = (z1, z2); v = (16 - y2, 16 - y1)
    elif face == "east":
        u = (16 - z2, 16 - z1); v = (16 - y2, 16 - y1)
    elif face == "up":
        u = (x1, x2); v = (z1, z2)
    else:
        u = (x1, x2); v = (16 - z2, 16 - z1)
    u = clamp_uv(*u)
    v = clamp_uv(*v)
    return [round(u[0], 3), round(v[0], 3), round(u[1], 3), round(v[1], 3)]


def r3(v):
    return round(v, 4)


def model_json(name, elements):
    textures = {}
    els = []
    for e in elements:
        (cx, cy, cz), (sx, sy, sz) = e["c"], e["s"]
        x0, x1 = cx - sx / 2, cx + sx / 2
        y0, y1 = cy - sy / 2, cy + sy / 2
        z0, z1 = cz - sz / 2, cz + sz / 2
        f = [r3(8 - 16 * x1), r3(8 + 16 * y0), r3(8 - 16 * z1)]
        t = [r3(8 - 16 * x0), r3(8 + 16 * y1), r3(8 - 16 * z0)]
        spec = e["tex"]
        if isinstance(spec, str):
            spec = {"all": spec}
        faces = {}
        for lf, mf in LOCAL2MODEL.items():
            tx = spec.get(lf, spec.get("all"))
            if tx is None:
                continue
            full = isinstance(tx, tuple)
            tname = tx[0] if full else tx
            textures[tname] = f"elec:block/{tname}"
            faces[mf] = {"uv": [0, 0, 16, 16] if full else auto_uv(mf, f, t), "texture": "#" + tname}
        els.append({"from": f, "to": t, "faces": faces})
    first = next(iter(textures))
    textures["particle"] = textures[first]
    out = {"parent": "minecraft:block/block", "ambientocclusion": False, "textures": textures, "elements": els}
    if name in DISPLAY:
        out["display"] = DISPLAY[name]
    return out


def put_json(rel, obj):
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)


ITEM_MODELS = {name: model_json(name, els) for name, els in MODELS.items()}
ITEM_MODELS.update({name: {"parent": d["parent"], "textures": {"layer0": f"elec:item/{name}"}} for name, d in TOOLS.items()})
for name, mdl in ITEM_MODELS.items():
    put_json(f"assets/elec/models/item/{name}.json", mdl)
    put_json(f"assets/elec/items/{name}.json", {"model": {"type": "minecraft:model", "model": f"elec:item/{name}"}})

# OptiFine compatibility: OptiFine ignores the item_model component of these items and shows their base item
# (item frame for devices, stick for tools). Its Custom Item Textures rules match that component and swap in
# the same model. Clients without OptiFine ignore assets/minecraft/optifine and never use the copied models.
# The copies live in minecraft:item/elec/, not next to the rules: OptiFine 26.3_HD_U_K3 replaces every texture
# of a model stored under optifine/cit/ with the item atlas itself (ModelManager.fixMaterial), which renders
# as pink and black squares. Outside that folder the textures keep their elec:... names and resolve normally.
CIT = "assets/minecraft/optifine/cit/elec"
CIT_MODELS = "assets/minecraft/models/item/elec"
for d in (CIT, CIT_MODELS):  # the build folder is reused: drop files from older layouts
    shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
for name, mdl in ITEM_MODELS.items():
    put_json(f"{CIT_MODELS}/{name}.json", mdl)
    os.makedirs(os.path.join(ROOT, CIT), exist_ok=True)
    with open(os.path.join(ROOT, CIT, name + ".properties"), "w", encoding="utf-8") as fh:
        fh.write("type=item\n"
                 "items=minecraft:item_frame minecraft:stick\n"
                 f"components.minecraft\\:item_model=elec:{name}\n"
                 f"model=item/elec/{name}\n")

put_json("pack.mcmeta", {"pack": {"description": [{"text": "Électricien Réaliste ", "color": "gold"}, {"text": "– 3D models · EN/FR", "color": "gray"}],
                                  "pack_format": 104, "min_format": [97, 1], "max_format": [104, 0]}})

# pack icon (pack.png 64x64): stylised PLC
icon = Image.new("RGBA", (64, 64), (30, 34, 44, 255))
d = ImageDraw.Draw(icon)
d.rectangle([8, 14, 55, 49], fill=(196, 199, 196), outline=(120, 124, 128))
d.rectangle([10, 16, 53, 21], fill=(44, 138, 70))
d.rectangle([10, 42, 53, 47], fill=(44, 138, 70))
for x in range(13, 53, 5):
    screw(d, x, 18, 2)
    screw(d, x, 44, 2)
d.rectangle([28, 25, 51, 38], fill=(10, 12, 16))
for i, c in enumerate([(60, 220, 90), (60, 220, 90), (90, 90, 90), (60, 220, 90)]):
    d.rectangle([31 + i * 5, 28, 33 + i * 5, 30], fill=c)
d.polygon([(18, 24), (13, 33), (17, 33), (14, 40), (22, 30), (18, 30), (21, 24)], fill=(250, 200, 30))
icon.save(os.path.join(ROOT, "pack.png"))
shutil.copy(os.path.join(ROOT, "pack.png"), BUILD + "/pack.png")
import glyphs
glyphs.save_font(ROOT)
print("RP ok")
