# -*- coding: utf-8 -*-
"""Pixel-exact preview of the text components (elec:ld font + approximated default font)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, REF
import json, copy
from PIL import Image, ImageDraw, ImageFont
import glyphs as GL
from sim import VM, Ent
INV = {ch: name for name, ch in GL.CHAR.items()}
DF = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
COL = {"gray": (170, 170, 170), "white": (255, 255, 255)}

def flatten(comps):
    out = []
    base = {}
    for i, c in enumerate(comps):
        st = dict(base) if i else {}
        if i == 0:
            base = {k: v for k, v in c.items() if k not in ("text", "click_event", "hover_event")}
            st = dict(base)
        else:
            st = dict(base); st.update({k: v for k, v in c.items() if k != "text"})
        out.append((c.get("text", ""), st))
    return out

def render(comps, scale=2, bg=(36, 40, 48)):
    W, Hh = 600 * scale, 900 * scale
    img = Image.new('RGB', (W, Hh), bg)
    d = ImageDraw.Draw(img)
    lines = [[]]
    for text, st in flatten(comps):
        for i, part in enumerate(text.split("\n")):
            if i:
                lines.append([])
            if part:
                lines[-1].append((part, st))
    y = 8 * scale
    maxw = 0
    for ln in lines:
        # line width
        def walk(draw=False, x0=0):
            x = x0
            for part, st in ln:
                font = st.get("font", "minecraft:default")
                for ch in part:
                    if ch == GL.NEG:
                        x -= 1 * scale
                    elif ch in INV:
                        gimg = GL.G[INV[ch]][1]
                        if draw:
                            gi = gimg.resize((gimg.width * scale // 2, gimg.height * scale // 2), Image.NEAREST)
                            img.paste(gi, (x, y), gi)
                        x += gimg.width * scale // 2 + 1 * scale
                    else:
                        w = int(d.textlength(ch, font=DF)) * scale // 2 + scale
                        if draw:
                            col = st.get("color", "white")
                            col = COL.get(col, (90, 110, 130)) if not col.startswith("#") else tuple(int(col[i:i+2], 16) for i in (1, 3, 5))
                            d.text((x, y), ch, font=DF.font_variant(size=8 * scale), fill=col)
                        x += w
            return x
        w = walk()
        maxw = max(maxw, w)
        walk(True, (W - w) // 2)
        y += 9 * scale
    return img.crop((0, 0, W, y + 8 * scale))

def software_components():
    """Components of the AutoLadder software with example 3 loaded, online, PLC in RUN."""
    vm = VM()
    for f in ("elec:init/tables", "elec:init/ui", "elec:init/ld"):
        vm.run_function(f, None)
    for c in (2, 4, 8, 10, 20, 40, 90, 100, 360, 1000, 10000, 100000):
        vm.ss(f"#{c}", "elec", c, None)
    plc = Ent({"net": 1, "p": copy.deepcopy(vm.storage["elec:tok"]["ex3"])})
    vm.run_function("elec:plc/clear", plc)
    for N in range(1, 9):
        for c in range(8):
            vm.ss(f"n{N}i{c}", "elec.in", 0, plc)
    for n, v in ((1, 1), (2, 1), (0, 1)):
        vm.ss(f"n1i{n}", "elec.in", v, plc)
    for _ in range(30):
        vm.run_function("elec:plc/read", plc, {"net": 1}); vm.run_function("elec:plc/scan", plc)
    vm.ss("#live", "elec", 1, plc); vm.ss("#iol", "elec", 1, plc)
    vm.storage["elec:scr"] = {"ld": copy.deepcopy(vm.storage["elec:tok"]["ld"]["tbar"])}
    status = "PLC No. 1 · RUN · online ●\n" if os.environ.get("ELEC_LANG") == "en" else "API n°1 · RUN · en ligne ●\n"
    vm.storage["elec:scr"]["ld"].append({"text": status, "font": "minecraft:default", "color": "#B9C6D8"})
    vm.run_function("elec:ld/rungs", plc)
    vm.storage["elec:scr"]["ld"].append({"text": "\n", "font": "minecraft:default"})
    vm.run_function("elec:ld/io", plc)
    return vm.storage["elec:scr"]["ld"]

if __name__ == "__main__":
    comps = software_components()
    json.dump(comps, open(BUILD + '/ld_ex3.json', 'w'), ensure_ascii=False)
    print(len(comps), "components,", len(json.dumps(comps, ensure_ascii=False)), "characters")
    render(comps).save(BUILD + '/apercu_logiciel.png')
    pal = json.load(open(BUILD + '/ElectricienRealiste_DP/data/elec/dialog/palette_contact.json'))
    render(pal["body"][1]["contents"]).save(BUILD + '/apercu_palette.png')
    pal = json.load(open(BUILD + '/ElectricienRealiste_DP/data/elec/dialog/palette_bobine.json'))
    render(pal["body"][1]["contents"]).save(BUILD + '/apercu_palette_bobine.png')
