# -*- coding: utf-8 -*-
"""Graphic font "elec:ld": bitmap glyphs of the ladder programming software.
Each glyph is 18 px high in the texture (= 9 GUI px, one line of text),
drawn at 2x for sharpness. Backgrounds are opaque for a fixed width."""
from PIL import Image, ImageDraw

H = 18                      # texture height of one band
SHEET = (255, 255, 255, 255)
GRID = (205, 212, 222, 255)
GUT = (231, 235, 241, 255)
GUTTXT = (118, 128, 144, 255)
LINE = (26, 26, 30, 255)
LABEL = (22, 72, 170, 255)
ON = (0, 158, 66, 255)
TOOLBG = (226, 229, 235, 255)
TOOLLINE = (176, 182, 192, 255)
NEG = ""              # negative space (-1 px) that removes the gap between bitmap glyphs

FONT = {
    "A": ["010", "101", "111", "101", "101"], "C": ["011", "100", "100", "100", "011"], "I": ["111", "010", "010", "010", "111"],
    "M": ["101", "111", "111", "101", "101"], "Q": ["010", "101", "101", "110", "011"], "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"], "P": ["110", "101", "110", "100", "100"],
    "i": ["010", "000", "110", "010", "111"], "q": ["000", "011", "101", "011", "001"], "m": ["000", "000", "110", "111", "101"],
    "t": ["010", "111", "010", "010", "011"], "c": ["000", "011", "100", "100", "011"],
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"], "2": ["110", "001", "010", "100", "111"],
    "3": ["110", "001", "010", "001", "110"], "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"], "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "110"],
    "?": ["110", "001", "010", "000", "010"], "#": ["101", "111", "101", "111", "101"],
}


def text(img, x, y, s, col, sc=2):
    px = img.load()
    for ch in s:
        for j, row in enumerate(FONT[ch]):
            for i, b in enumerate(row):
                if b == "1":
                    for dx in range(sc):
                        for dy in range(sc):
                            xx, yy = x + i * sc + dx, y + j * sc + dy
                            if 0 <= xx < img.width and 0 <= yy < img.height:
                                px[xx, yy] = col
        x += 4 * sc


def text_w(s, sc=2):
    return len(s) * 4 * sc - sc


def tile(w, bg=SHEET, h=H):
    img = Image.new("RGBA", (w, h), bg)
    return img, ImageDraw.Draw(img)


def hline(d, x0, x1, col, y=8):
    d.rectangle([x0, y, x1, y + 1], fill=col)


def vline(d, x, y0, y1, col):
    d.rectangle([x, y0, x + 1, y1], fill=col)


G = {}          # name -> (class, image)
CLASSES = {}    # class -> width


def add(cls, name, img):
    G[name] = (cls, img)
    CLASSES[cls] = img.width


# ------------------------------------------------------------------ cells (30 GUI px)
CW = 60
img, d = tile(CW)
d.point([0, 0], fill=GRID)
add("cell", "c_top_blank", img)
for k, K in enumerate("IQMTC"):
    for n in range(16 if K in "IQ" else 8):
        for nc in (False, True):
            lab = (K.lower() if nc else K) + str(n + 1)
            img, d = tile(CW)
            d.point([0, 0], fill=GRID)
            text(img, (CW - text_w(lab)) // 2, 6, lab, LABEL)
            add("cell", f"c_top_{lab}", img)
for col, suf in ((LINE, ""), (ON, "_on")):
    img, d = tile(CW)
    hline(d, 0, CW - 1, col)
    add("cell", "c_wire" + suf, img)
    for nc in (False, True):
        img, d = tile(CW)
        hline(d, 0, 21, col)
        hline(d, 38, CW - 1, col)
        vline(d, 22, 1, 16, col)
        vline(d, 36, 1, 16, col)
        if nc:
            for s in range(0, 20):
                x = 20 + s
                y = 16 - int(s * 15 / 19)
                d.rectangle([x, y - 1, x + 1, y], fill=col)
        add("cell", ("c_nc" if nc else "c_no") + suf, img)
img, d = tile(CW)
for x in range(0, CW, 6):
    d.rectangle([x, 8, x + 1, 9], fill=GRID)
add("cell", "c_empty", img)

# ------------------------------------------------------------------ links (4 GUI px)
BW = 8
for name in ("b_blank", "b_wire", "b_tee", "b_vert", "b_up", "b_up_l", "b_up_r", "b_up_lr"):
    img, d = tile(BW)
    if name in ("b_wire", "b_tee", "b_up_lr"):
        hline(d, 0, BW - 1, LINE)
    if name == "b_tee":
        vline(d, 3, 8, H - 1, LINE)
    if name == "b_vert":
        vline(d, 3, 0, H - 1, LINE)
    if name in ("b_up", "b_up_l", "b_up_r", "b_up_lr"):
        vline(d, 3, 0, 9, LINE)
    if name == "b_up_l":
        hline(d, 0, 4, LINE)
    if name == "b_up_r":
        hline(d, 3, BW - 1, LINE)
    add("bnd", name, img)

# ------------------------------------------------------------------ coils (36 GUI px)
QW = 72
img, d = tile(QW)
add("coil", "q_top_blank", img)
add("coil", "q_blank", tile(QW)[0])
for K in "QMTC":
    for n in range(16 if K == "Q" else 8):
        lab = f"{K}{n + 1}"
        img, d = tile(QW)
        text(img, (QW - text_w(lab)) // 2, 6, lab, LABEL)
        add("coil", f"q_top_{lab}", img)
for col, suf in ((LINE, ""), (ON, "_on")):
    img, d = tile(QW)
    for x in range(0, QW, 6):
        d.rectangle([x, 8, x + 2, 9], fill=GRID)
    add("coil", "q_0" + suf, img)
    for t, letter in ((1, ""), (2, "S"), (3, "R"), (6, "T")):
        img, d = tile(QW)
        hline(d, 0, 22, col)
        hline(d, 49, QW - 1, col)
        d.arc([22, 0, 49, 17], 112, 248, fill=col, width=2)
        d.arc([22, 0, 49, 17], -68, 68, fill=col, width=2)
        if letter:
            text(img, 33, 4, letter, col)
        add("coil", f"q_{t}{suf}", img)
    for t, letters in ((4, "TT"), (5, "CC")):
        img, d = tile(QW)
        hline(d, 0, 19, col)
        hline(d, 52, QW - 1, col)
        d.rectangle([20, 1, 51, 16], outline=col, width=2)
        text(img, (QW - text_w(letters)) // 2, 4, letters, col)
        add("coil", f"q_{t}{suf}", img)

# ------------------------------------------------------------------ rails and gutter
img, d = tile(4)
vline(d, 1, 0, H - 1, LINE)
add("rail", "rail", img)
GW = 28
add("gut", "g_blank", tile(GW, GUT)[0])
for n in range(8):
    img, d = tile(GW, GUT)
    s = f"00{n + 1}"
    text(img, (GW - text_w(s)) // 2, 4, s, GUTTXT)
    add("gut", f"g_n{n + 1}", img)
for lab in ("I", "Q"):
    img, d = tile(GW, GUT)
    text(img, (GW - text_w(lab)) // 2, 4, lab, GUTTXT)
    add("gut", f"g_{lab}", img)

# ------------------------------------------------------------------ I/O lights (14 GUI px: light + 1 or 2 digits)
for n in range(16):
    for on in (False, True):
        img, d = tile(28)
        d.ellipse([1, 4, 10, 13], fill=(40, 200, 90, 255) if on else (150, 156, 166, 255),
                  outline=(10, 110, 50, 255) if on else (110, 116, 126, 255))
        if on:
            d.point([4, 6], fill=(200, 255, 210, 255))
        text(img, 12, 4, str(n + 1), LINE)
        add("led", f"led_{'on' if on else 'off'}_{n + 1}", img)

# ------------------------------------------------------------------ toolbar (18 GUI px icons)
IW = 36


def icon(name, draw):
    img = Image.new("RGBA", (IW, 2 * H), TOOLBG)
    d = ImageDraw.Draw(img)
    draw(img, d)
    d.line([0, 2 * H - 1, IW - 1, 2 * H - 1], fill=TOOLLINE)
    add("icon", f"i_{name}_t", img.crop((0, 0, IW, H)))
    add("icon", f"i_{name}_b", img.crop((0, H, IW, 2 * H)))


BLUE, BLUE2 = (30, 110, 220, 255), (16, 70, 160, 255)


def module(d, x, y):
    d.rectangle([x, y, x + 15, y + 9], fill=(200, 203, 200, 255), outline=(90, 94, 100, 255))
    d.rectangle([x + 1, y + 1, x + 14, y + 2], fill=(44, 138, 70, 255))
    d.rectangle([x + 8, y + 4, x + 13, y + 7], fill=(20, 24, 30, 255))


def i_up(img, d):          # PC -> PLC
    module(d, 10, 24)
    d.rectangle([16, 4, 19, 14], fill=BLUE)
    d.polygon([(11, 14), (24, 14), (17, 21)], fill=BLUE)


def i_down(img, d):        # PLC -> PC
    module(d, 10, 24)
    d.rectangle([16, 9, 19, 19], fill=(120, 80, 200, 255))
    d.polygon([(11, 10), (24, 10), (17, 3)], fill=(120, 80, 200, 255))


def i_run(img, d):
    d.polygon([(11, 6), (11, 29), (28, 17)], fill=(30, 170, 70, 255), outline=(10, 110, 40, 255))


def i_stop(img, d):
    d.rectangle([10, 8, 25, 23], fill=(210, 40, 40, 255), outline=(130, 20, 20, 255))


def i_net(img, d):
    module(d, 3, 13)
    text(img, 22, 11, "#", BLUE2)


def i_ex(img, d):
    d.rectangle([6, 10, 29, 27], fill=(240, 196, 60, 255), outline=(170, 120, 20, 255))
    d.rectangle([6, 7, 16, 10], fill=(240, 196, 60, 255), outline=(170, 120, 20, 255))
    d.line([10, 16, 25, 16], fill=(170, 120, 20, 255))


def i_help(img, d):
    d.ellipse([7, 5, 28, 26], fill=BLUE, outline=BLUE2)
    text(img, 15, 10, "?", (255, 255, 255, 255))


def i_clear(img, d):
    d.rectangle([11, 10, 24, 28], fill=(150, 156, 166, 255), outline=(80, 84, 92, 255))
    d.rectangle([9, 7, 26, 9], fill=(80, 84, 92, 255))
    for x in (14, 18, 22):
        d.line([x, 13, x, 25], fill=(80, 84, 92, 255))


for nm, fnc in (("up", i_up), ("down", i_down), ("run", i_run), ("stop", i_stop), ("net", i_net),
                ("ex", i_ex), ("help", i_help), ("clear", i_clear)):
    icon(nm, fnc)
for half in ("t", "b"):
    img, d = tile(8, TOOLBG)
    if half == "b":
        d.line([0, H - 1, 7, H - 1], fill=TOOLLINE)
    add("sep", f"s_{half}", img)
    img, d = tile(8, TOOLBG)
    d.line([3, 3 if half == "t" else 0, 3, H - 1 if half == "t" else 13], fill=TOOLLINE)
    if half == "b":
        d.line([0, H - 1, 7, H - 1], fill=TOOLLINE)
    add("sep", f"s_div_{half}", img)

# ------------------------------------------------------------------ character assignment
CHAR = {}
_order = ["cell", "bnd", "coil", "rail", "gut", "led", "icon", "sep"]
_cp = 0xE000
PROVIDERS = []
for cls in _order:
    names = [n for n, (c, _) in G.items() if c == cls]
    cols = 16
    rows = (len(names) + cols - 1) // cols
    w = CLASSES[cls]
    sheet = Image.new("RGBA", (w * cols, H * rows), (0, 0, 0, 0))
    chars = []
    for r in range(rows):
        row = ""
        for c in range(cols):
            i = r * cols + c
            if i < len(names):
                ch = chr(_cp)
                _cp += 1
                CHAR[names[i]] = ch
                sheet.paste(G[names[i]][1], (c * w, r * H))
                row += ch
            else:
                row += "\u0000"
        chars.append(row)
    PROVIDERS.append((cls, sheet, chars))


def g(*names):
    """string of glyphs, each followed by the negative space."""
    return "".join(CHAR[n] + NEG for n in names)


def font_json():
    prov = [{"type": "space", "advances": {NEG: -1}}]
    for cls, sheet, chars in PROVIDERS:
        prov.append({"type": "bitmap", "file": f"elec:font/ld_{cls}.png", "height": 9, "ascent": 7, "chars": chars})
    return {"providers": prov}


def save_font(root):
    import os, json
    tex = os.path.join(root, "assets/elec/textures/font")
    os.makedirs(tex, exist_ok=True)
    for cls, sheet, chars in PROVIDERS:
        sheet.save(os.path.join(tex, f"ld_{cls}.png"))
    fdir = os.path.join(root, "assets/elec/font")
    os.makedirs(fdir, exist_ok=True)
    with open(os.path.join(fdir, "ld.json"), "w", encoding="utf-8") as f:
        json.dump(font_json(), f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    print(len(G), "glyphs", {c: w for c, w in CLASSES.items()})
