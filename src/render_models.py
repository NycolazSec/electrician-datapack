# -*- coding: utf-8 -*-
"""Aperçu des modèles du resource pack (rendu orthographique logiciel, peintre)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, REF
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RP = BUILD + "/ElectricienRealiste_RP/assets/elec"
TEXC = {}


def tex(ref):
    name = ref.split(":")[1]
    if name not in TEXC:
        TEXC[name] = Image.open(os.path.join(RP, "textures", name + ".png")).convert("RGBA")
    return TEXC[name]


def corners(face, f, t):
    x1, y1, z1 = f
    x2, y2, z2 = t
    return {
        "north": [(x2, y2, z1), (x1, y2, z1), (x1, y1, z1), (x2, y1, z1)],
        "south": [(x1, y2, z2), (x2, y2, z2), (x2, y1, z2), (x1, y1, z2)],
        "west": [(x1, y2, z1), (x1, y2, z2), (x1, y1, z2), (x1, y1, z1)],
        "east": [(x2, y2, z2), (x2, y2, z1), (x2, y1, z1), (x2, y1, z2)],
        "up": [(x1, y2, z1), (x2, y2, z1), (x2, y2, z2), (x1, y2, z2)],
        "down": [(x1, y1, z2), (x2, y1, z2), (x2, y1, z1), (x1, y1, z1)],
    }[face]


NORMALS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
SHADE = {"up": 1.0, "down": 0.5, "north": 0.8, "south": 0.8, "west": 0.62, "east": 0.62}


def homography(src, dst):
    # coefficients PIL (sortie -> entrée) : on résout dst->src
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


def render(model_path, size=320, cam=(0.55, 0.5, -1.0)):
    m = json.load(open(model_path))
    texs = m["textures"]
    cam = np.array(cam, float)
    cam /= np.linalg.norm(cam)
    fwd = -cam
    up = np.array([0, 1, 0.0])
    right = np.cross(fwd, up); right /= np.linalg.norm(right)
    upv = np.cross(right, fwd)
    scale = size / 26.0
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    faces = []
    for el in m["elements"]:
        for fname, fd in el["faces"].items():
            n = np.array(NORMALS[fname])
            if n.dot(cam) <= 1e-6:
                continue
            pts3 = [np.array(p) - 8 for p in corners(fname, el["from"], el["to"])]
            pts = [(size / 2 + p.dot(right) * scale, size / 2 - p.dot(upv) * scale) for p in pts3]
            depth = float(np.mean([p.dot(cam) for p in pts3]))
            faces.append((depth, fname, fd, pts))
    faces.sort(key=lambda x: x[0])
    for depth, fname, fd, pts in faces:
        t = tex(texs[fd["texture"][1:]])
        W, H = t.size
        u0, v0, u1, v1 = fd["uv"]
        src = [(u0 * W / 16, v0 * H / 16), (u1 * W / 16, v0 * H / 16), (u1 * W / 16, v1 * H / 16), (u0 * W / 16, v1 * H / 16)]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        if max(xs) - min(xs) < 0.5 or max(ys) - min(ys) < 0.5:
            continue
        try:
            coeffs = homography(src, pts)
        except np.linalg.LinAlgError:
            continue
        big = t.resize((W * 8, H * 8), Image.NEAREST)
        coeffs8 = homography([(x * 8, y * 8) for x, y in src], pts)
        warped = big.transform((size, size), Image.PERSPECTIVE, coeffs8, Image.NEAREST)
        sh = SHADE[fname]
        arr = np.array(warped).astype(float)
        arr[..., :3] *= sh
        warped = Image.fromarray(arr.clip(0, 255).astype("uint8"))
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        alpha = Image.fromarray(np.minimum(np.array(mask), np.array(warped)[..., 3]).astype("uint8"))
        img.paste(warped, (0, 0), alpha)
    return img


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(__file__))
    from geom import TYPES, TOOLS, ORDER
    names = ORDER + ["accouplement"]
    cell = 300
    cols = 5
    rows = (len(names) + len(TOOLS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * cell + 60), (34, 38, 46))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
        tfont = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except OSError:
        font = tfont = ImageFont.load_default()
    d.text((20, 15), "Électricien Réaliste – modèles 3D du resource pack", fill=(255, 210, 80), font=tfont)
    k = 0
    for n in names:
        im = render(os.path.join(RP, "models/item", n + ".json"), 260)
        x, y = (k % cols) * cell, (k // cols) * cell + 60
        sheet.paste(im, (x + 20, y + 5), im)
        label = TYPES[n]["name"] if n in TYPES else "Accouplement moteur (animé)"
        d.text((x + 12, y + cell - 34), label[:34], fill=(230, 230, 230), font=font)
        k += 1
    for n, dd in TOOLS.items():
        t = Image.open(os.path.join(RP, "textures/item", n + ".png")).resize((160, 160), Image.NEAREST)
        x, y = (k % cols) * cell, (k // cols) * cell + 60
        sheet.paste(t, (x + 70, y + 50), t)
        d.text((x + 12, y + cell - 34), dd["name"][:34], fill=(230, 230, 230), font=font)
        k += 1
    sheet.save(BUILD + "/apercu_modeles.png")
    print("ok", sheet.size)
