# -*- coding: utf-8 -*-
"""README images (docs/en, docs/fr), rendered from the generated resource pack.

    ELEC_LANG=en python3 src/presentation.py      (after gen_dp.py and gen_rp.py)
"""
import os, sys, json, math, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, REPO
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from geom import TYPES, PARTS, ANIM, VOYANT, TOOLS

RP = BUILD + "/ElectricienRealiste_RP/assets/elec"
DOCS = os.path.join(REPO, "docs")
LANG = os.environ.get("ELEC_LANG", "en")   # language of the images: en / fr


def T(fr, en):
    return en if LANG == "en" else fr


def M(name):
    """Model to show: the English variant when it exists."""
    return name + "_en" if LANG == "en" and name in ("api", "mee", "mee_on", "mse", "mse_on") else name

# ---------------------------------------------------------------- style
BG = (19, 23, 30)
CARD = (30, 36, 46)
EDGE = (46, 54, 68)
TEXT = (236, 240, 245)
MUTED = (146, 158, 177)
ACCENT = (255, 196, 46)
VCOL = {"HTB": (239, 96, 84), "HTA": (255, 158, 61), "BT": (88, 168, 255), "TBTS": (104, 212, 122)}
FD = os.environ.get("ELEC_FONTS", "/usr/share/fonts/opentype/inter/").rstrip("/") + "/"
VLAB = {}


def font(name, size):
    return ImageFont.truetype(FD + name + ".otf", size)


F_TITLE = lambda s: font("InterDisplay-Black", s)
F_BOLD = lambda s: font("Inter-Bold", s)
F_SEMI = lambda s: font("Inter-SemiBold", s)
F_REG = lambda s: font("Inter-Regular", s)

# ---------------------------------------------------------------- 3D rendering (painter, orthographic)
NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
SHADE = {"up": 1.0, "down": 0.5, "north": 0.82, "south": 0.82, "west": 0.64, "east": 0.64}
# average colour of the vanilla blocks used by the animated parts (block_display)
BLOCK_RGB = {
    "lime_concrete": (94, 169, 25), "red_concrete": (142, 33, 33), "black_concrete": (12, 14, 19),
    "white_concrete": (207, 213, 214), "gray_concrete": (54, 57, 61), "light_gray_concrete": (125, 125, 115),
    "green_terracotta": (76, 83, 42), "red_terracotta": (143, 61, 47), "brown_terracotta": (77, 51, 36),
    "redstone_block": (196, 30, 10), "orange_concrete": (232, 110, 10), "cyan_concrete": (30, 160, 180),
}
# "lit" state shown in the presentation
LIT = {"vv": "lime_concrete", "vr": "redstone_block", "vo": "orange_concrete", "lampe": "white_concrete",
       "radiateur": "orange_concrete", "borne": "cyan_concrete"}
TEXC = {}


def model_tex(ref):
    name = ref.split(":")[1]
    if name not in TEXC:
        TEXC[name] = Image.open(os.path.join(RP, "textures", name + ".png")).convert("RGBA")
    return TEXC[name]


def solid_tex(rgb, lit=False):
    key = ("solid", rgb, lit)
    if key not in TEXC:
        rnd = np.random.default_rng(zlib.crc32(repr(key).encode()))
        a = np.empty((16, 16, 4), np.uint8)
        base = np.array(rgb, float) * (1.18 if lit else 1.0)
        n = rnd.normal(0, 5, (16, 16, 1))
        a[..., :3] = np.clip(base + n, 0, 255)
        a[..., 3] = 255
        TEXC[key] = Image.fromarray(a, "RGBA")
    return TEXC[key]


def box_faces(f, t):
    x1, y1, z1 = f
    x2, y2, z2 = t
    return {
        "north": [(x2, y2, z1), (x1, y2, z1), (x1, y1, z1), (x2, y1, z1)],
        "south": [(x1, y2, z2), (x2, y2, z2), (x2, y1, z2), (x1, y1, z2)],
        "west": [(x1, y2, z1), (x1, y2, z2), (x1, y1, z2), (x1, y1, z1)],
        "east": [(x2, y2, z2), (x2, y2, z1), (x2, y1, z1), (x2, y1, z2)],
        "up": [(x1, y2, z1), (x2, y2, z1), (x2, y2, z2), (x1, y2, z2)],
        "down": [(x1, y1, z2), (x2, y1, z2), (x2, y1, z1), (x1, y1, z1)],
    }


def rot_z(p, c, deg):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), p[2])


def lever_quads(name, p):
    """Levers of a modular device (item display): in-service position and tilt, in the model coordinates of the device."""
    if name in ANIM:
        y, z = ANIM[name]["on"]
    else:                                   # distribution cabinet: one lever per module, at its in-service position
        y, z = p["c"][1], p["c"][2]
    th = math.radians(ANIM["coffret"]["tilt_on"])
    sub = json.load(open(os.path.join(RP, "models/item", p["model"].split(":")[1] + ".json")))

    def turn(v):  # rotation around the X axis of the entity (the model has X and Z mirrored)
        ex, ey, ez = -v[0], v[1], -v[2]
        ey, ez = ey * math.cos(th) - ez * math.sin(th), ey * math.sin(th) + ez * math.cos(th)
        return (-ex, ey, -ez)

    def place(q):
        r = turn((q[0] - 8, q[1] - 8, q[2] - 8))
        return (r[0] + 8 - 16 * p["c"][0], r[1] + 8 + 16 * y, r[2] + 8 - 16 * z)

    out = []
    for el in sub["elements"]:
        faces = box_faces(el["from"], el["to"])
        for fn, fd in el["faces"].items():
            out.append(dict(pts=[place(q) for q in faces[fn]], n=turn(NORMALS[fn]), shade=SHADE[fn],
                            tex=model_tex(sub["textures"][fd["texture"][1:]]), uv=fd["uv"]))
    return out


def quads(name):
    """Faces of the model + animated parts (in model coordinates, 0..16)."""
    out = []
    m = json.load(open(os.path.join(RP, "models/item", name + ".json")))
    for el in m["elements"]:
        faces = box_faces(el["from"], el["to"])
        for fn, fd in el["faces"].items():
            out.append(dict(pts=faces[fn], n=NORMALS[fn], shade=SHADE[fn], tex=model_tex(m["textures"][fd["texture"][1:]]), uv=fd["uv"]))
    for p in PARTS.get(name, []):
        if p["kind"] == "item" and p["tag"] in ("elec.handle", "elec.handle2", "elec.hd1", "elec.hd2", "elec.hd3", "elec.hd4"):
            out += lever_quads(name, p)
        if p["kind"] != "block":
            continue
        c, s = p["c"], p["s"]
        if name in ANIM:  # rest / in-service position
            c = ANIM[name].get("on", ANIM[name].get("up", c))
        blk = p["block"].split(":")[1]
        lit = False
        if p["tag"] == "elec.lens" and name in LIT:
            blk, lit = LIT[name], True
        mc = (8 - 16 * c[0], 8 + 16 * c[1], 8 - 16 * c[2])
        hs = (8 * s[0], 8 * s[1], 8 * s[2])
        f = (mc[0] - hs[0], mc[1] - hs[1], mc[2] - hs[2])
        t = (mc[0] + hs[0], mc[1] + hs[1], mc[2] + hs[2])
        rz = -p.get("rotz", 0)  # the X axis is mirrored between the entity and the model
        for fn, pts in box_faces(f, t).items():
            nn = NORMALS[fn]
            if rz:
                pts = [rot_z(q, mc, rz) for q in pts]
                nn = rot_z(nn, (0, 0, 0), rz)
            out.append(dict(pts=pts, n=nn, shade=1.0 if lit else SHADE[fn], tex=solid_tex(BLOCK_RGB[blk], lit), uv=[0, 0, 16, 16]))
    return out


def homography(src, dst):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


CAM = (0.62, 0.52, -1.0)


def render(name, box, cam=CAM, ss=3):
    """Renders model `name` fitted into box=(width, height); anti-aliasing by supersampling."""
    q = quads(M(name))
    cam = np.array(cam, float); cam /= np.linalg.norm(cam)
    fwd = -cam
    right = np.cross(fwd, (0, 1, 0)); right /= np.linalg.norm(right)
    upv = np.cross(right, fwd)
    vis = []
    for f in q:
        if np.dot(f["n"], cam) <= 1e-6:
            continue
        P = [np.array(p, float) - 8 for p in f["pts"]]
        xy = [(p.dot(right), -p.dot(upv)) for p in P]
        vis.append((float(np.mean([p.dot(cam) for p in P])), xy, f, [p.dot(cam) for p in P]))
    xs = [x for _, xy, _, _ in vis for x, _ in xy]; ys = [y for _, xy, _, _ in vis for _, y in xy]
    w0, h0 = max(xs) - min(xs), max(ys) - min(ys)
    k = min(box[0] / w0, box[1] / h0) * ss
    W, H = int(math.ceil(w0 * k)) + 4, int(math.ceil(h0 * k)) + 4
    ox, oy = -min(xs) * k + 2, -min(ys) * k + 2
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    zbuf = np.full((H, W), -np.inf)   # depth buffer (orthographic view: depth is linear on each face)
    vis.sort(key=lambda v: v[0])
    for _, xy, f, dep in vis:
        pts = [(x * k + ox, y * k + oy) for x, y in xy]
        bx0, by0 = int(min(p[0] for p in pts)), int(min(p[1] for p in pts))
        bx1, by1 = int(math.ceil(max(p[0] for p in pts))) + 1, int(math.ceil(max(p[1] for p in pts))) + 1
        if bx1 - bx0 < 2 or by1 - by0 < 2:
            continue
        loc = [(x - bx0, y - by0) for x, y in pts]
        t = f["tex"]; TW, TH = t.size
        u0, v0, u1, v1 = f["uv"]
        src = [(u0 * TW / 16, v0 * TH / 16), (u1 * TW / 16, v0 * TH / 16), (u1 * TW / 16, v1 * TH / 16), (u0 * TW / 16, v1 * TH / 16)]
        try:
            co = homography(src, loc)
        except np.linalg.LinAlgError:
            continue
        warped = t.transform((bx1 - bx0, by1 - by0), Image.PERSPECTIVE, co, Image.NEAREST)
        a = np.asarray(warped).astype(np.float32)
        a[..., :3] *= f["shade"]
        warped = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        mask = Image.new("L", warped.size, 0)
        ImageDraw.Draw(mask).polygon(loc, fill=255)
        alpha = np.minimum(np.asarray(mask), np.asarray(warped)[..., 3])
        A3 = np.array([[pts[i][0], pts[i][1], 1.0] for i in range(3)])
        try:
            a_, b_, c_ = np.linalg.solve(A3, np.array(dep[:3], float))
        except np.linalg.LinAlgError:
            continue
        hh, ww = alpha.shape
        gy, gx = np.mgrid[by0:by0 + hh, bx0:bx0 + ww]
        z = a_ * (gx + 0.5) + b_ * (gy + 0.5) + c_
        zb = zbuf[by0:by0 + hh, bx0:bx0 + ww]
        z = z[:zb.shape[0], :zb.shape[1]]; alpha = alpha[:zb.shape[0], :zb.shape[1]]
        keep = (alpha > 0) & (z >= zb - 1e-3)
        zb[keep] = z[keep]
        alpha = np.where(keep, alpha, 0).astype(np.uint8)
        img.paste(warped.crop((0, 0, alpha.shape[1], alpha.shape[0])), (bx0, by0), Image.fromarray(alpha))
    img = img.resize((max(1, W // ss), max(1, H // ss)), Image.LANCZOS)
    return img.crop(img.getbbox())


def icon(name, size):
    t = Image.open(os.path.join(RP, "textures/item", name + ".png")).convert("RGBA")
    return t.resize((size, size), Image.NEAREST)


def shadow(im, blur=10, off=(0, 10), alpha=150):
    """Soft drop shadow from the silhouette."""
    pad = blur * 3
    a = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0)
    a.paste(im.getchannel("A"), (pad, pad))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", a.size, (0, 0, 0, 255)); sh.putalpha(a)
    return sh, (off[0] - pad, off[1] - pad)


def place(canvas, im, x, y, sh=True, **kw):
    """Pastes im with its top-left corner at (x, y), with its shadow."""
    if sh:
        s, (dx, dy) = shadow(im, **kw)
        canvas.alpha_composite(s, (int(x + dx), int(y + dy)))
    canvas.alpha_composite(im, (int(x), int(y)))


def text_c(d, cx, y, s, f, fill):
    w = d.textlength(s, font=f)
    d.text((cx - w / 2, y), s, font=f, fill=fill)


def pill(d, x, y, s, f, fg, bg, pad=(14, 7)):
    w = d.textlength(s, font=f)
    a, b, c, dd = f.getbbox(s)
    h = dd - b
    d.rounded_rectangle((x, y, x + w + 2 * pad[0], y + h + 2 * pad[1]), radius=(h + 2 * pad[1]) // 2, fill=bg)
    d.text((x + pad[0], y + pad[1] - b), s, font=f, fill=fg)
    return x + w + 2 * pad[0]


def backdrop(W, H, grid=True):
    """Dark gradient background with a faint blueprint grid."""
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((24, 29, 38), float), np.array((15, 18, 24), float)
    a = (top * (1 - y) + bot * y) * np.ones((1, W, 1))
    img = Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")
    if grid:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
        for x in range(0, W, 32):
            d.line((x, 0, x, H), fill=(120, 150, 200, 10 if x % 128 else 20))
        for yy in range(0, H, 32):
            d.line((0, yy, W, yy), fill=(120, 150, 200, 10 if yy % 128 else 20))
        img.alpha_composite(g)
    return img


def glow(canvas, cx, cy, r, rgb, a=70):
    g = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), fill=rgb + (a,))
    canvas.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.45)))


# ---------------------------------------------------------------- 1. banner
def banner():
    W, H = 1600, 560
    c = backdrop(W, H)
    glow(c, 1170, 300, 430, (255, 196, 46), 34)
    d = ImageDraw.Draw(c)
    x0 = 84
    d.text((x0, 92), "DATAPACK + RESOURCE PACK  ·  MINECRAFT JAVA 26.3 – 26.4", font=F_BOLD(19), fill=ACCENT)
    d.text((x0 - 4, 124), T("Électricien", "Realistic"), font=F_TITLE(100), fill=TEXT)
    d.text((x0 - 4, 228), T("Réaliste", "Electrician"), font=F_TITLE(100), fill=TEXT)
    # lightning bolt
    bolt = [(0, 0), (34, 0), (20, 30), (40, 30), (6, 78), (14, 44), (-4, 44)]
    bx, by = x0 + d.textlength(T("Réaliste", "Electrician"), font=F_TITLE(100)) + 22, 246
    d.polygon([(bx + px, by + py) for px, py in bolt], fill=ACCENT)
    d.text((x0, 352), T("Automates programmés en ladder, réseau HTB / HTA / BT,", "PLCs programmed in ladder logic, an HV / MV / LV grid,"), font=F_REG(25), fill=MUTED)
    d.text((x0, 384), T("protections et consignation, comme sur un vrai chantier.", "protection and lockout, just like on a real job site."), font=F_REG(25), fill=MUTED)
    x = x0
    for s in T(("Automates ladder", "HTB · HTA · BT", "Triphasé 400 V", "Départs moteurs", "Consignation"), ("Ladder PLCs", "HV · MV · LV", "Three-phase 400 V", "Motor starters", "Lockout")):
        x = pill(d, x, 446, s, F_SEMI(18), TEXT, (44, 52, 66)) + 10
    # model composition (back to front)
    scene = [("transfo", (300, 300), 1215, 40), ("coffret", (170, 170), 1018, 70),
             ("pc", (240, 220), 940, 250), ("moteur", (180, 140), 1250, 346),
             ("api", (150, 110), 1415, 250)]
    for n, box, x, y in scene:
        im = render(n, box)
        place(c, im, x, y, blur=12, off=(0, 14), alpha=170)
    return c.convert("RGB")


# ---------------------------------------------------------------- 2. gallery
def gal_data():
    AUTO = (T("Automatisme", "Automation"), [("api", T("Automate (API)", "PLC"), T("8 entrées · 8 sorties", "8 inputs · 8 outputs")),
            ("pc", T("PC AutoLadder", "AutoLadder PC"), T("programmation ladder", "ladder programming")),
            ("mee_on", T("Module d'entrée", "Input module"), T("redstone → automate", "redstone → PLC")),
            ("mse_on", T("Module de sortie", "Output module"), T("relais → redstone", "relay → redstone"))])
    RES = (T("Réseau électrique", "Power grid"), [("source", T("Poste source", "Primary substation"), "63 kV → 20 kV"),
           ("transfo", T("Transformateur", "Transformer"), "20 kV → 400 V"),
           ("coffret", T("Coffret BT", "LV board"), T("10 à 125 A · courbe B, C, D", "10 to 125 A · curve B, C, D")),
           ("tgbt", T("TGBT", "Main LV switchboard"), T("100 à 630 A · Icu 100 kA", "100 to 630 A · Icu 100 kA")),
           ("cpi", T("Contrôleur d'isolement", "Insulation monitor"), T("CPI · régime IT", "IMD · IT system"))])
    CMD = (T("Commande · 24 V", "Control · 24 V"), [("bpv", T("Bouton poussoir", "Push button"), T("vert · contact NO", "green · NO contact")),
           ("bpr", T("Bouton poussoir", "Push button"), T("rouge · contact NF", "red · NC contact")),
           ("au", T("Arrêt d'urgence", "Emergency stop"), T("coup de poing · NF", "mushroom head · NC")),
           ("com", T("Commutateur", "Selector switch"), T("2 positions", "2 positions")),
           ("cap", T("Détecteur inductif", "Inductive sensor"), T("capteur de présence", "proximity detection"))])
    REC = (T("Signalisation et récepteurs", "Signalling and loads"), [("vv", T("Voyant vert", "Green light"), "24 V"),
           ("vr", T("Voyant rouge", "Red light"), "24 V"), ("vo", T("Voyant orange", "Orange light"), "24 V"),
           ("lampe", T("Luminaire LED", "LED light"), "230 V · 80 W"), ("moteur", T("Moteur asynchrone", "Induction motor"), T("400 V · 1,5 kW", "400 V · 1.5 kW")),
           ("conv", T("Tapis convoyeur", "Belt conveyor"), "400 V · 750 W"), ("radiateur", T("Radiateur", "Heater"), "230 V · 2 kW"),
           ("borne", T("Borne de recharge", "EV charger"), T("400 V · 22 kW", "400 V · 22 kW"))])
    IND = (T("Électricité industrielle · 400 V", "Industrial power · 400 V"), [
           ("dmot", T("Départ-moteur direct", "Direct-on-line starter"), T("disj.-moteur + contacteur", "motor CB + contactor")),
           ("etoile", T("Étoile-triangle", "Star-delta starter"), T("KM1 · KM2 Y · KM3 Δ", "KM1 · KM2 Y · KM3 Δ")),
           ("progressif", T("Démarreur progressif", "Soft starter"), T("rampe · 3 × In", "ramp · 3 × In")),
           ("variateur", T("Variateur de vitesse", "Variable speed drive"), "10 – 60 Hz"),
           ("armoire", T("Armoire de distribution", "Distribution cabinet"), T("Q0 + 4 départs", "Q0 + 4 feeders"))])
    HTA = (T("Cellules HTA et téléconduite · 20 kV", "MV switchgear and remote control · 20 kV"), [
           ("im", T("Cellule interrupteur", "Switch cell"), T("IM · télécommandée", "IM · remote controlled")),
           ("qm", T("Cellule interrupteur-fusibles", "Switch-fuse cell"), T("QM · protège un transfo", "QM · protects a transformer")),
           ("dm", T("Cellule disjoncteur", "Circuit-breaker cell"), T("DM · relais I>", "DM · I> relay")),
           ("cm", T("Cellule de mesure", "Metering cell"), T("CM · tension, puissance", "CM · voltage, power")),
           ("acr", T("Pupitre de téléconduite", "Remote control desk"), T("ouvrir / fermer à distance", "remote open / close"))])
    OUT = (T("Outils", "Tools"), [("@tournevis", T("Tournevis isolé", "Insulated screwdriver"), T("câblage et réglages", "wiring and settings")),
           ("@vat", T("VAT", "Voltage tester"), T("absence de tension", "absence of voltage")),
           ("@multimetre", T("Multimètre", "Multimeter"), T("tension et état", "voltage and state")),
           ("@pince", T("Pince ampèremétrique", "Clamp meter"), T("courant et charge", "current and load")),
           ("@gants", T("Gants isolants", "Insulating gloves"), T("classe 0 · BT", "class 0 · LV")),
           ("@cadenas", T("Cadenas", "Padlock"), T("consignation", "lockout"))])
    return [[AUTO], [RES], [HTA], [CMD], [REC], [IND], [OUT]]




def gallery():
    cw, ch, gap, ggap, left = 200, 250, 14, 40, 60
    W = left * 2 + 8 * cw + 7 * gap
    GAL = gal_data()
    H = 120 + len(GAL) * (46 + ch + 30) + 20
    c = backdrop(W, H, grid=False)
    d = ImageDraw.Draw(c)
    d.text((left, 30), T("Le matériel", "The hardware"), font=F_TITLE(40), fill=TEXT)
    d.text((left + d.textlength(T("Le matériel", "The hardware"), font=F_TITLE(40)) + 18, 47), T("modèles 3D du resource pack", "3D models from the resource pack"), font=F_REG(21), fill=MUTED)
    y = 120
    for row in GAL:
        x = left
        for title, items in row:
            d.rounded_rectangle((x, y + 4, x + 5, y + 28), radius=2, fill=ACCENT)
            d.text((x + 16, y + 2), title.upper(), font=F_BOLD(19), fill=ACCENT)
            for n, label, sub in items:
                yy = y + 46
                d.rounded_rectangle((x, yy, x + cw, yy + ch), radius=14, fill=CARD, outline=EDGE)
                if n.startswith("@"):
                    im = icon(n[1:], 112); sh = False
                else:
                    im = render(n, (150, 140)); sh = True
                place(c, im, x + (cw - im.width) // 2, yy + 16 + (152 - im.height) // 2, sh=sh, blur=7, off=(0, 8), alpha=150)
                fs = 18
                while d.textlength(label, font=F_SEMI(fs)) > cw - 22:
                    fs -= 1
                text_c(d, x + cw / 2, yy + ch - 64, label, F_SEMI(fs), TEXT)
                text_c(d, x + cw / 2, yy + ch - 37, sub, F_REG(15), MUTED)
                x += cw + gap
            x += ggap - gap
        y += 46 + ch + 30
    return c.convert("RGB")


# ---------------------------------------------------------------- 3. grid
def grid():
    W, H = 1700, 760
    c = backdrop(W, H)
    glow(c, 850, 380, 700, (88, 168, 255), 16)
    d = ImageDraw.Draw(c)
    d.text((70, 40), T("Du poste source à la prise", "From the substation to the socket"), font=F_TITLE(40), fill=TEXT)
    d.text((70, 96), T("Chaque étage a sa protection. Une surcharge en aval peut faire déclencher l'amont.", "Every stage has its own protection. An overload downstream can trip upstream."), font=F_REG(21), fill=MUTED)
    base = 610           # titles line = base - 128
    floor = base - 150   # bottom of the models
    VLAB.update(T({"HTB": "HTB", "HTA": "HTA", "BT": "BT"}, {"HTB": "HV", "HTA": "MV", "BT": "LV"}))
    nodes = [
        ("source", (270, 270), T("Poste source", "Primary substation"), ["HTB", "HTA"], "63 kV → 20 kV",
         T(["Interrupteur HTA", "Condamnable au cadenas"], ["MV switch", "Can be locked with a padlock"])),
        ("transfo", (230, 230), T("Transformateur", "Transformer"), ["HTA", "BT"], T("20 kV → 400 V · 25 à 2500 kVA", "20 kV → 400 V · 25 to 2500 kVA"),
         T(["Disjoncteur BT général", "> 105 % : échauffement", "Régime TT, TN-S, TN-C ou IT"], ["Main LV breaker", "> 105 %: heating up", "TT, TN-S, TN-C or IT system"])),
        ("coffret", (190, 190), T("Coffret BT", "LV board"), ["BT"], T("10 à 125 A · TGBT 630 A", "10 to 125 A · MLVS 630 A"),
         T(["Courbe B, C ou D", "Icc calculé, Icu et Ics", "Différentiel 30 / 300 mA"], ["Curve B, C or D", "Computed Icc, Icu and Ics", "30 / 300 mA RCD"])),
    ]
    colx = [70, 470, 900]
    centers = []
    for (n, box, title, volts, spec, prot), x in zip(nodes, colx):
        im = render(n, box)
        cx = x + 150
        place(c, im, cx - im.width // 2, floor - im.height, blur=10, off=(0, 12), alpha=170)
        centers.append((cx - im.width // 2, cx + im.width // 2))
        d.text((x, base - 128), title, font=F_BOLD(27), fill=TEXT)
        px = x
        for v in volts:
            px = pill(d, px, base - 86, VLAB[v], F_BOLD(15), (20, 22, 28), VCOL[v], pad=(10, 5)) + 6
        d.text((px + 4, base - 84), spec, font=F_REG(17), fill=MUTED)
        for i, s in enumerate(prot):
            d.ellipse((x + 2, base - 37 + i * 28, x + 10, base - 29 + i * 28), fill=ACCENT)
            d.text((x + 20, base - 45 + i * 28), s, font=F_REG(18), fill=TEXT)
    # loads: 2 x 2 grid
    rx = 1320
    rec = [("lampe", (96, 96), 0, 0), ("radiateur", (130, 90), 1, 0), ("moteur", (126, 100), 0, 1), ("borne", (92, 110), 1, 1)]
    for n, box, i, j in rec:
        im = render(n, box)
        cx, by = rx + 75 + i * 160, floor - 130 + j * 130
        place(c, im, cx - im.width // 2, by - im.height, blur=8, off=(0, 9), alpha=160)
    d.text((rx, base - 128), T("Récepteurs", "Loads"), font=F_BOLD(27), fill=TEXT)
    pill(d, rx, base - 86, VLAB["BT"], F_BOLD(15), (20, 22, 28), VCOL["BT"], pad=(10, 5))
    d.text((rx + 52, base - 84), T("triphasé · L1 L2 L3 N", "three-phase · L1 L2 L3 N"), font=F_REG(17), fill=MUTED)
    for i, s in enumerate(T(["Courant d'appel moteur 6 × In", "Eau sur un appareil : court-circuit", "Arc électrique en HTA / HTB"], ["Motor inrush current 6 × In", "Water on a device: short circuit", "Arc flash at MV / HV"])):
        d.ellipse((rx + 2, base - 37 + i * 28, rx + 10, base - 29 + i * 28), fill=ACCENT)
        d.text((rx + 20, base - 45 + i * 28), s, font=F_REG(18), fill=TEXT)
    # arrows between stages, half-way up the models
    ends = centers + [(rx + 10, None)]
    y = floor - 110
    for k, (lab, col) in enumerate((("20 kV", VCOL["HTA"]), ("400 V", VCOL["BT"]), ("230 / 400 V", VCOL["BT"]))):
        x1, x2 = ends[k][1] + 22, ends[k + 1][0] - 22
        d.line((x1, y, x2 - 12, y), fill=col, width=5)
        d.polygon([(x2, y), (x2 - 16, y - 10), (x2 - 16, y + 10)], fill=col)
        text_c(d, (x1 + x2) / 2, y - 34, lab, F_BOLD(17), col)
    return c.convert("RGB")


# ---------------------------------------------------------------- 4. software
def crop_bg(im, bg):
    a = np.asarray(im.convert("RGB")).astype(int)
    m = (np.abs(a - np.array(bg)).sum(axis=2) > 12)
    ys, xs = np.where(m)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def software():
    import preview_ld as PL
    bg = (36, 40, 48)
    sw = crop_bg(PL.render(PL.software_components(), scale=3, bg=bg), bg)
    pals = []
    for f in ("palette_contact", "palette_bobine"):
        dj = json.load(open(BUILD + f"/ElectricienRealiste_DP/data/elec/dialog/{T('', 'en/')}{f}.json"))
        p = crop_bg(PL.render(dj["body"][1]["contents"], scale=2, bg=bg), bg)
        a = np.asarray(p.convert("RGB")).copy()
        a[(np.abs(a.astype(int) - np.array(bg)).sum(axis=2) <= 12)] = 255
        pals.append(Image.fromarray(a))
    pw = max(p.width for p in pals)
    W = 70 + sw.width + 70 + pw + 70
    H = 150 + max(sw.height + 46, sum(p.height for p in pals) + 2 * 46 + 30) + 60
    c = backdrop(W, H)
    d = ImageDraw.Draw(c)
    d.text((70, 40), T("AutoLadder, le logiciel de programmation", "AutoLadder, the programming software"), font=F_TITLE(38), fill=TEXT)
    d.text((70, 92), T("Schéma dessiné et cliquable, visualisation en ligne : les contacts passants s'allument en vert.", "Drawn, clickable diagram with online monitoring: conducting contacts light up green."), font=F_REG(21), fill=MUTED)

    def window(x, y, im, title):
        s, (dx, dy) = shadow(Image.new("RGBA", (im.width + 4, im.height + 40), (0, 0, 0, 255)), blur=16, off=(0, 18), alpha=140)
        c.alpha_composite(s, (x - 2 + dx, y - 38 + dy))
        d.rounded_rectangle((x - 2, y - 38, x + im.width + 2, y + im.height + 2), radius=10, fill=(58, 66, 82))
        for i, col in enumerate(((237, 95, 87), (245, 190, 60), (95, 200, 90))):
            d.ellipse((x + 12 + i * 20, y - 26, x + 24 + i * 20, y - 14), fill=col)
        d.text((x + 82, y - 30), title, font=F_SEMI(17), fill=(220, 226, 235))
        c.paste(im, (x, y))

    window(70, 190, sw, T("AutoLadder · API n°1", "AutoLadder · PLC No. 1"))
    # notation legend, under the software
    ly = 190 + sw.height + 44
    d.rounded_rectangle((70, ly, 70 + sw.width, ly + 192), radius=12, fill=CARD, outline=EDGE)
    d.text((92, ly + 18), T("NOTATION FAÇON ZELIO", "ZELIO-STYLE NOTATION"), font=F_BOLD(16), fill=ACCENT)
    leg = T([("I1", "contact NO"), ("i1", "contact NF"), ("[Q1", "bobine"),
             ("SQ1 / RQ1", "set / reset"), ("TQ1", "télérupteur"), ("M1", "bit interne"),
             ("TT1", "tempo travail"), ("CC1", "compteur"), ("RT1 / RC1", "remise à 0")],
            [("I1", "NO contact"), ("i1", "NC contact"), ("[Q1", "coil"),
             ("SQ1 / RQ1", "set / reset"), ("TQ1", "impulse relay"), ("M1", "internal bit"),
             ("TT1", "on-delay timer"), ("CC1", "counter"), ("RT1 / RC1", "reset")])
    colw = (sw.width - 44) // 3
    for i, (k, v) in enumerate(leg):
        xx, yy = 92 + (i % 3) * colw, ly + 54 + (i // 3) * 42
        d.text((xx, yy), k, font=F_BOLD(19), fill=(120, 170, 255))
        d.text((xx + d.textlength(k, font=F_BOLD(19)) + 8, yy + 2), v, font=F_REG(17), fill=TEXT)
    x2 = 70 + sw.width + 70
    y = 190
    for p, t in zip(pals, T(("Palette des contacts", "Palette des bobines"), ("Contact palette", "Coil palette"))):
        window(x2, y, p, t)
        y += p.height + 46 + 30
    return c.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(DOCS, LANG)
    os.makedirs(out, exist_ok=True)
    only = set(sys.argv[1:])
    for nm, f in (("banner", banner), ("gallery", gallery), ("grid", grid), ("software", software)):
        if only and nm not in only:
            continue
        im = f()
        im.save(os.path.join(out, nm + ".png"))
        print(nm, im.size)
