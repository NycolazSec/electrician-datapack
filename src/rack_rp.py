# =====================================================================  SERVER RACKS: TEXTURES (1.8)
# Executed by gen_rp.py (shares its helpers: new, save, noise, box, TEX_B).
#
# Each piece of 19" equipment is drawn at 8 px per U and 96 px across (rack ears included), then shown on the
# front of its element in the rack model (geom.RACKS). The lights of a piece are listed while it is drawn, and
# give its animated light textures led_<kind>_<state>_<variant>: transparent but for the lit pixels, shown by an
# item display at full brightness in front of the equipment only when the rack is on (states in geom.RACK_STATES).
from geom import RACKS, RACK_LIT, RACK_STATES

EQ_W = 96
BLK, BZ, BZ2 = (22, 23, 26), (44, 46, 51), (60, 63, 69)
SIL, SIL2, EAR = (150, 155, 162), (108, 112, 118), (32, 33, 37)
HOLE, CADDY, CADDY_L = (8, 8, 10), (64, 66, 72), (92, 95, 102)
CABLES = [(52, 104, 200)] * 6 + [(226, 200, 48)] * 2 + [(150, 152, 156)] * 2 + [(200, 52, 52), (60, 170, 80)]
LEDS = {}                                      # kind -> [(x0, y0, x1, y1, role)]


def eq_base(u, col=BLK):
    img, d = new(EQ_W, 8 * u, col + (255,))
    for x0 in (0, EQ_W - 4):                   # rack ears with their cage-nut screws
        d.rectangle([x0, 0, x0 + 3, 8 * u - 1], fill=EAR)
        for k in range(u):
            for yy in (8 * k + 1, 8 * k + 6):
                d.point([x0 + 1, yy], fill=(120, 124, 130))
                d.point([x0 + 2, yy], fill=(70, 72, 76))
    d.line([4, 0, EQ_W - 5, 0], fill=shade(col, 1.35))      # top edge catching the light
    return img, d


def led(k, x0, y0, role, x1=None, y1=None):
    LEDS.setdefault(k, []).append((x0, y0, x0 if x1 is None else x1, y0 if y1 is None else y1, role))


def ports(d, k, x0, y0, n, rng, plug=0.75, row=0):
    """n RJ45 ports in groups of 6, 2 px wide and 3 px tall; a link light in the top corner of each plugged port"""
    for c in range(n):
        x = x0 + 3 * c + c // 6
        d.rectangle([x, y0, x + 1, y0 + 2], fill=HOLE)
        if rng.random() < plug:
            col = rng.choice(CABLES)
            d.rectangle([x, y0 + 1, x + 1, y0 + 2], fill=col)
            led(k, x, y0, "link" if row == 0 else "link2")


def caddy(d, k, x, y, w, h, role="drv", lx=None, ly=None):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=CADDY)
    d.line([x, y, x + w - 1, y], fill=CADDY_L)
    d.line([x, y + h - 2, x + w - 1, y + h - 2], fill=(40, 41, 45))         # release latch
    led(k, x + w - 1 if lx is None else lx, y + 1 if ly is None else ly, role)


def vents(d, x0, y0, x1, y1, col=BZ):
    d.rectangle([x0, y0, x1, y1], fill=col)
    for y in range(y0, y1 + 1):
        for x in range(x0 + (y % 2), x1 + 1, 2):
            d.point([x, y], fill=HOLE)


def draw_eq(k, u, rng):
    img, d = eq_base(u, {"sw": (46, 48, 54), "lto": (52, 55, 60), "core": (40, 42, 47), "rt": (46, 48, 54),
                         "fw": (48, 44, 46)}.get(k, BLK))
    h = 8 * u
    if k in ("v", "v2"):                                # blanking panel: pressed ribs
        for k2 in range(u):
            for yy in (8 * k2 + 2, 8 * k2 + 5):
                d.line([6, yy, EQ_W - 7, yy], fill=(34, 35, 39))
    elif k == "pp":                                     # patch panel: label strip, 2 x 12 ports, patch cords
        d.line([8, 1, 87, 1], fill=(196, 196, 190))
        for x in range(9, 87, 3):
            d.point([x, 1], fill=(90, 90, 90))
        for g, x0 in enumerate((10, 50)):
            for c in range(12):
                x = x0 + 3 * c
                d.rectangle([x, 3, x + 1, 5], fill=HOLE)
                if rng.random() < 0.8:
                    col = rng.choice(CABLES)
                    d.rectangle([x, 4, x + 1, 5], fill=col)
                    d.line([x, 6, x, 7], fill=shade(col, 0.8))          # cord going down to the manager
    elif k == "cm":                                     # cable manager: bundles behind the fingers
        for y in range(2, 6):
            for x in range(6, 90):
                if rng.random() < 0.85:
                    d.point([x, y], fill=shade(rng.choice(CABLES), 0.85 + 0.1 * (y % 2)))
        for x in range(8, 90, 11):
            d.rectangle([x, 0, x + 1, 7], fill=(14, 14, 16))
            d.point([x, 0], fill=(60, 62, 66))
    elif k == "sw":                                     # 48-port switch, 4 uplink cages
        d.rectangle([5, 2, 8, 4], fill=(60, 80, 110))                   # console port
        led(k, 10, 2, "sys"), led(k, 10, 5, "fan")
        ports(d, k, 15, 1, 24, rng, 0.85, 0)
        ports(d, k, 15, 4, 24, rng, 0.85, 1)
        for x, y in ((89, 1), (89, 4), (91, 1), (91, 4)):
            d.rectangle([x - 1, y, x, y + 2], fill=SIL2)
            d.point([x, y + 1], fill=HOLE)
        led(k, 88, 1, "up"), led(k, 88, 4, "up")
    elif k == "fo":                                     # fibre panel: LC duplex adapters, yellow cords
        for c in range(12):
            x = 10 + 6 * c
            d.rectangle([x, 3, x + 3, 4], fill=(0, 160, 190))
            if rng.random() < 0.7:
                d.rectangle([x, 4, x + 3, 5], fill=(226, 200, 40))
                d.line([x + 1, 6, x + 1, 7], fill=(200, 176, 30))
    elif k == "s1":                                     # 1 U server: controls, 8 small drives, vents, ports
        d.ellipse([5, 2, 8, 5], fill=(70, 72, 78), outline=(120, 124, 130))
        led(k, 10, 2, "pwr"), led(k, 10, 5, "hlth")
        for i in range(8):
            caddy(d, k, 13 + 6 * i, 1, 5, 6)
        vents(d, 62, 1, 84, 6)
        d.rectangle([86, 2, 87, 2], fill=(30, 40, 80)), d.rectangle([86, 4, 88, 4], fill=(40, 60, 140))
        d.line([86, 6, 89, 6], fill=(190, 190, 186))                    # pull-out service tag
    elif k == "s2":                                     # 2 U server: controls and LCD, 8 drives, media bay, vents
        d.ellipse([5, 2, 8, 5], fill=(70, 72, 78), outline=(120, 124, 130))
        led(k, 10, 2, "pwr"), led(k, 10, 5, "hlth"), led(k, 10, 8, "id")
        d.rectangle([5, 10, 11, 13], fill=(24, 34, 30))
        led(k, 5, 10, "lcd", 11, 13)
        for i in range(8):
            caddy(d, k, 15 + 5 * i, 1, 4, 14, lx=15 + 5 * i + 2, ly=2)
        d.rectangle([57, 1, 84, 4], fill=BZ2), d.line([60, 3, 81, 3], fill=HOLE)
        vents(d, 57, 6, 84, 14)
        d.rectangle([86, 3, 88, 3], fill=(40, 60, 140)), d.line([86, 13, 89, 13], fill=(190, 190, 186))
    elif k == "sff":                                    # 2 U array: 24 small drives standing
        led(k, 6, 3, "pwr"), led(k, 6, 6, "hlth")
        for i in range(24):
            caddy(d, k, 9 + 3 * i + i // 12, 1, 2, 14, "drvb", lx=9 + 3 * i + i // 12, ly=2)
    elif k == "lff":                                    # 2 U shelf: 12 large drives, 3 rows of 4
        led(k, 6, 3, "pwr"), led(k, 6, 6, "hlth")
        for r in range(3):
            for c in range(4):
                caddy(d, k, 9 + 20 * c, 1 + 5 * r, 19, 4, lx=9 + 20 * c + 16, ly=2 + 5 * r)
    elif k == "kvm":                                    # console drawer: handle, latches
        d.rectangle([30, 3, 65, 4], fill=SIL), d.line([30, 5, 65, 5], fill=SIL2)
        for x in (6, 88):
            d.rectangle([x, 2, x + 1, 5], fill=(90, 92, 98))
        led(k, 12, 3, "pwr")
    elif k == "lto":                                    # tape autoloader: magazines, LCD, buttons, slot
        for x in (6, 86):
            d.rectangle([x, 2, x + 3, 13], fill=(34, 35, 39)), d.line([x + 1, 4, x + 1, 11], fill=SIL2)
        d.rectangle([30, 3, 52, 8], fill=(24, 34, 30))
        led(k, 30, 3, "lcd", 52, 8)
        for i in range(4):
            d.rectangle([30 + 5 * i, 10, 32 + 5 * i, 11], fill=(120, 124, 130))
        led(k, 56, 4, "pwr"), led(k, 56, 6, "drv")
        d.rectangle([58, 8, 84, 11], fill=SIL2), d.rectangle([59, 9, 83, 10], fill=HOLE)
    elif k == "core":                                   # modular core switch: 2 supervisors, 4 line cards, power supplies
        for s in range(6):
            y = 1 + 8 * s
            box(d, 5, y, 90, y + 6, (34, 36, 40), light=(70, 72, 78), dark=(16, 16, 18))
            led(k, 7, y + 2, "sys")
            if s < 2:                                   # supervisors: console, management, uplinks
                d.rectangle([12, y + 2, 15, y + 4], fill=(60, 80, 110))
                ports(d, k, 20, y + 2, 4, rng, 1.0, 0)
                for c in range(4):
                    d.rectangle([40 + 4 * c, y + 2, 42 + 4 * c, y + 4], fill=SIL2)
                    led(k, 40 + 4 * c, y + 1, "up")
            else:
                ports(d, k, 12, y + 1, 24, rng, 0.9, 0)
                ports(d, k, 12, y + 4, 24, rng, 0.9, 1)
        for p in range(4):                              # power supplies at the bottom
            x = 6 + 22 * p
            box(d, x, 49, x + 19, 54, (52, 55, 60), light=(80, 84, 90), dark=(20, 20, 22))
            vents(d, x + 2, 50, x + 13, 53, (52, 55, 60))
            led(k, x + 16, 51, "pwr")
    elif k == "rt":                                     # router: SFP cages, ports, module slots
        led(k, 6, 3, "pwr"), led(k, 6, 6, "sys")
        for c in range(8):
            d.rectangle([12 + 4 * c, 2, 14 + 4 * c, 4], fill=SIL2), d.point([13 + 4 * c, 3], fill=HOLE)
            led(k, 12 + 4 * c, 1, "up")
        ports(d, k, 46, 2, 12, rng, 0.8, 0)
        for m in range(2):
            box(d, 12 + 38 * m, 8, 46 + 38 * m, 14, (38, 40, 44), light=(66, 68, 74), dark=(16, 16, 18))
            for sx in (14 + 38 * m, 43 + 38 * m):
                d.point([sx, 11], fill=(120, 124, 130))
    elif k == "fw":                                     # firewall: red accent, ports, LEDs
        d.line([4, 7, EQ_W - 5, 7], fill=(170, 40, 40))
        led(k, 7, 2, "pwr"), led(k, 7, 5, "sys"), led(k, 10, 2, "hlth")
        ports(d, k, 20, 2, 12, rng, 0.75, 0)
        for c in range(4):
            d.rectangle([62 + 4 * c, 2, 64 + 4 * c, 4], fill=SIL2)
            led(k, 62 + 4 * c, 1, "up")
        d.rectangle([82, 2, 88, 5], fill=(24, 34, 30))
    return noise(img, 2, zlib.crc32(k.encode()))


def rear(name, u, kind):
    img, d = new(EQ_W, 8 * u, (28, 29, 32, 255))
    rng = random.Random(zlib.crc32(name.encode()))
    h = 8 * u
    if kind == "srv":                                   # server: fans, I/O with cables, 2 power supplies and cords
        vents(d, 6, 1, 30, h - 2, (36, 37, 41))
        for x in (34, 40, 46, 52):
            d.rectangle([x, h // 2 - 1, x + 1, h // 2 + 1], fill=rng.choice(CABLES))
        d.rectangle([58, h // 2 - 1, 61, h // 2], fill=(40, 60, 140))
        for x in (66, 79):
            box(d, x, 1, x + 11, h - 2, (58, 60, 65), light=(86, 88, 94), dark=(20, 20, 22))
            d.point([x + 9, 2], fill=(60, 200, 80))
            d.rectangle([x + 2, h - 4, x + 4, h - 2], fill=(12, 12, 14))                 # power cord
    elif kind == "net":                                 # switch / firewall: power supplies and fans
        for x in (8, 22):
            d.ellipse([x, 1, x + 5, 6], fill=(36, 37, 41), outline=(70, 72, 76))
        box(d, 70, 1, 88, 6, (58, 60, 65), light=(86, 88, 94), dark=(20, 20, 22))
        d.point([86, 2], fill=(60, 200, 80))
    elif kind == "core":                                # core switch: fan trays and power inlets
        for r in range(3):
            for c in range(5):
                x, y = 8 + 16 * c, 3 + 17 * r
                d.ellipse([x, y, x + 12, y + 12], fill=(36, 37, 41), outline=(76, 78, 82))
                d.ellipse([x + 5, y + 5, x + 7, y + 7], fill=(70, 72, 76))
        for p in range(4):
            d.rectangle([8 + 22 * p, 52, 18 + 22 * p, 54], fill=(12, 12, 14))
    else:                                               # patching: the bundles going to the sides
        for y in range(1, h - 1):
            for x in range(5, EQ_W - 5):
                if rng.random() < 0.6:
                    d.point([x, y], fill=shade(rng.choice(CABLES), 0.7))
    save(noise(img, 2, zlib.crc32(name.encode())), name)


ON = {"pwr": (80, 230, 90), "hlth": (80, 230, 90), "sys": (80, 230, 90), "fan": (80, 230, 90), "id": (70, 140, 255),
      "drv": (70, 230, 90), "drvb": (80, 150, 255), "link": (80, 230, 90), "link2": (250, 176, 40), "up": (80, 230, 90),
      "lcd": (52, 110, 200)}
AMBER = (255, 170, 40)


def light_frame(k, state, var, f, rng):
    img, d = new(EQ_W, 8 * dict(RACK_U_OF)[k])
    px = img.load()
    for x0, y0, x1, y1, role in LEDS.get(k, []):
        col = None
        if state == "on":
            col = ON[role]
            if role == "id" and var != 0:
                col = None
            elif role in ("drv", "link", "link2", "up") and rng.random() < 0.45:
                col = None                               # activity: the light blinks off
            elif role == "drvb" and rng.random() < 0.3:
                col = (60, 220, 90)                      # array: blue = online, green flash = access
        elif state == "boot":
            if role in ("pwr", "sys", "hlth"):
                col = AMBER if (f + var) % 4 < 2 or role == "hlth" else None
            elif role in ("drv", "drvb"):
                col = ON["drv"] if (x0 // 6 + f) % 8 < 4 else None        # drives spun up one after the other
            elif role in ("link", "link2", "up"):
                col = AMBER if (x0 // 3 + f) % 2 else ON["link"]             # port self-test
            elif role == "lcd":
                col = (52, 110, 200)
        else:                                            # servers shut down: standby lights, network still up
            if k in ("sw", "core", "rt", "fw"):
                col = ON["sys"] if role in ("sys", "pwr", "fan") else (ON["up"] if role == "up" and rng.random() < 0.6 else None)
            elif role == "pwr":
                col = AMBER
        if col is None:
            continue
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px[x, y] = col + (255,)
        if role == "lcd":                                # two lines of text on the backlit screen
            for x in range(x0 + 1, x1, 2):
                px[x, y0 + 1] = (200, 230, 255, 255)
            if y1 - y0 >= 3:
                for x in range(x0 + 1, (x0 + x1) // 2):
                    px[x, y0 + 3] = (200, 230, 255, 255)
    return img


def save_anim(name, frames, frametime):
    """frames scaled x2 (multiples of 16 for the atlas) and stacked; non-square frames are declared in the .mcmeta"""
    w, h = frames[0].width * 2, frames[0].height * 2
    sheet = Image.new("RGBA", (w, h * len(frames)), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f.resize((w, h), Image.NEAREST), (0, h * i))
    path = os.path.join(TEX_B, name + ".png")
    sheet.save(path)
    with open(path + ".mcmeta", "w", encoding="utf-8") as fh:
        json.dump({"animation": {"frametime": frametime, "width": w, "height": h, "interpolate": False}}, fh)


RACK_U_OF = sorted({(k, u) for lay in RACKS.values() for k, u in lay})
assert len({k for k, _u in RACK_U_OF}) == len(RACK_U_OF), "one height per kind of equipment"
for _k, _u in RACK_U_OF:
    save(draw_eq(_k, _u, random.Random(zlib.crc32(("eq" + _k).encode()))), f"eq_{_k}")
for _k, _u in RACK_U_OF:
    if _k not in RACK_LIT:
        continue
    assert _k in LEDS, _k
    for _s in RACK_STATES:
        for _v in range(3):
            _rng = random.Random(zlib.crc32(f"{_k}{_s}{_v}".encode()))
            save_anim(f"led_{_k}_{_s}_{_v}", [light_frame(_k, _s, _v, _f, _rng) for _f in range(8)], 6 if _s == "boot" else 3)
rear("eq_ar1", 1, "srv")
rear("eq_ar2", 2, "srv")
rear("eq_arn", 1, "net")
rear("eq_arc", 7, "core")
rear("eq_arp", 1, "patch")

# ---- cabinet: perforated front door, split rear door, side panels, roof, rails, PDUs
def door(name, split):
    img, d = new(64, 192, (20, 20, 23, 255))
    px = img.load()
    for y in range(4, 188):
        for x in range(4, 60):
            if split and 30 <= x <= 33:
                continue                                 # meeting stiles of the two leaves
            if not split and x >= 53:
                continue                                 # solid stile carrying the handle
            if (y % 3) and (x + (y // 3) % 2) % 3:
                px[x, y] = (0, 0, 0, 0)                  # hexagonal perforation, about 45 % open
    d.rectangle([0, 0, 63, 191], outline=(34, 34, 38))
    save(img, name)


door("baie_porte", False)
door("baie_porte_ar", True)
img, d = new(48, 96, (26, 26, 29, 255))                  # side panel: two sheets, lifting latches
d.line([24, 0, 24, 95], fill=(16, 16, 18))
for x in (8, 40):
    d.rectangle([x - 2, 4, x + 2, 6], fill=(14, 14, 16))
save(noise(img, 2, 801), "baie_cote")
img, d = new(32, 48, (26, 26, 29, 255))                  # roof: perforated, two brush cable entries
vents(d, 6, 18, 25, 30, (26, 26, 29))
for y0 in (5, 38):
    d.rectangle([8, y0, 23, y0 + 4], fill=(10, 10, 12))
    for x in range(8, 24):
        d.point([x, y0 + 2], fill=(70, 70, 74))
save(noise(img, 2, 802), "baie_toit")
img, d = new(8, 96, (70, 72, 78, 255))                   # 19" rail: square cage-nut holes
for y in range(1, 96, 2):
    d.rectangle([3, y, 4, y], fill=(10, 10, 12))
save(img, "baie_rail")
img, d = new(8, 192, (20, 20, 23, 255))                  # vertical PDU: ammeter display, C13 outlets with cords
d.rectangle([1, 4, 6, 12], fill=(10, 10, 12))
for x, y in ((2, 6), (4, 6), (2, 9), (4, 9)):
    d.point([x, y], fill=(220, 40, 30))
for y in range(18, 186, 7):
    d.rectangle([2, y, 5, y + 3], fill=(8, 8, 10))
    d.rectangle([3, y + 1, 4, y + 2], fill=(46, 46, 50))
save(img, "pdu")
