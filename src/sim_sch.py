"""Installation diagram (sch.py): tree, selection and supply path, wiring from the diagram (pick mode), refusals,
names. Run on the generated functions by the mini interpreter of sim.py. ELEC_LANG=en runs the English side."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import VM, Ent
from validate import parse_snbt_full
import uikit as U

vm = VM()
for c in (2, 4, 8, 10, 20, 40, 90, 100, 230, 360, 1000, 10000, 100000):
    vm.ss(f"#{c}", "elec", c, None)
EN = os.environ.get("ELEC_LANG") == "en"
if EN:
    vm.ss("#lang", "elec", 1, None)
vm.run_function("elec:grid/init", None)
vm.run_function("elec:init/ui", None)
# visuals (screens, labels, LEDs) are not modelled here
vm.skip |= {"elec:lbl/upd", "elec:cof/vis", "elec:grid/tr_vis", "elec:cpi/vis", "elec:ui/cfg_msg"}
fails = 0


def I(x):
    """identifier of a line as drawn in the current language (FR: R1, API2, HTA, BT)"""
    if not EN:
        return x
    for fr, en in (("API", "PLC"), ("HTA", "MV"), ("BT", "LV"), ("R", "N")):
        if x.startswith(fr):
            return en + x[len(fr):]
    return x


def check(c, m):
    global fails
    print(("  OK  " if c else "  FAIL  ") + m)
    fails += 0 if c else 1


uid = [0]


def mk(tags, data, **sc):
    e = Ent(dict({"ch": 0, "c1": 1}, **data))
    e.nbt["Tags"] = ["elec.comp"] + tags
    uid[0] += 1
    base = dict(uid=uid[0], lock=0, st=1, sig=0, run=1, amp=0, pct=0, dir=0, dep=0, ch=data.get("ch", 0), up=0)
    base.update(sc)
    for k, v in base.items():
        vm.ss("@s", f"elec.{k}", v, e)
    vm.ents.append(e)
    return e


def S(e, o):
    return vm.gs("@s", f"elec.{o}", e)


def source(n=1):
    return mk(["elec.source"], {"net": n}, net=n)


def transfo(n=1, src=1, kva=400):
    return mk(["elec.transfo"], {"net": n, "src": src, "kva": kva, "slt": 3}, net=n, src=src, kva=kva, slt=3)


def board(n, tr=1, up=0, kind="coffret", cal=16):
    b = mk(["elec.cof", "elec." + kind], {"net": n, "tr": tr, "cal": cal, "crb": 2, "icu": 36000, "ddr": 0, "ir": 100, "v": 3},
           net=n, tr=tr, up=up, cal=cal, crb=2, icu=36000, ddr=0, ir=100, cause=0, heat=0)
    vm.run_function("elec:grid/migrate", b)
    return b


def dev(tag, n, ch=0, extra=(), **sc):
    return mk([tag] + list(extra), {"net": n, "ch": ch, "c1": ch + 1}, net=n, ch=ch, **sc)


def tick():
    vm.run_function("elec:bus/reset", None)
    for s in [e for e in vm.ents if "elec.source" in e.nbt["Tags"]]:
        vm.run_function("elec:grid/src_pub", s, s.nbt["data"])
    for t in [e for e in vm.ents if "elec.transfo" in e.nbt["Tags"]]:
        vm.run_function("elec:grid/tr_pub", t)
    vm.run_function("elec:grid/pub_all", None)


player = Ent({})
player.nbt["Tags"] = []
player.nbt["type"] = "minecraft:player"
for o in ("sel", "spk", "sch", "sca", "fsel"):
    vm.ss("@s", f"elec.{o}", 0, player)
vm.ss("@s", "elec.sview", 1, player)      # the full list first (the octopus view is tested at the end)
vm.players.append(player)


# ------------------------------------------------------------------ reading the panel (electric UI kit)
PUA = re.compile("[\ue000-\uf8ff]")
ADV = {ch: img.width + 1 for ch, img, _a in U._glyphs}
ADV.update({ch: -v for v, ch in U.NEG.items()})
ADV.update({ch: v for v, ch in U.POS.items()})
G1 = {k: U.TREE[k] for k in ("tee", "end")}
G1.update({k: U.ICON[k] for k in ("plus", "net", "check")})


def flat(c):
    if isinstance(c, str):
        return c
    return c.get("text", "") + "".join(flat(x) for x in c.get("extra", []))


def clean(c):
    """text of a component without the glyphs of the kit"""
    return PUA.sub("", flat(c)).removesuffix("\n")


def advs(c, font=None):
    """advance of each character of a component, in order"""
    if isinstance(c, str):
        c = {"text": c}
    font = c.get("font", font)
    for ch in c.get("text", "").replace("\n", ""):
        yield U.CW if font == U.MONO else ADV[ch] if font == U.FONT and ch in ADV else U.MCW.get(ch, 6)
    for x in c.get("extra", []):
        yield from advs(x, font)


def peak(c):
    """widest point a line reaches while it is drawn (the game cuts the line there if it passes the end)"""
    w = m = 0
    for a in advs(c):
        w += a
        m = max(m, w)
    return m


def px(c, font=None):
    """advance of a component in GUI px"""
    if isinstance(c, str):
        c = {"text": c}
    font = c.get("font", font)
    w = 0
    for ch in c.get("text", "").replace("\n", ""):
        if font == U.MONO:
            w += U.CW
        elif font == U.FONT and ch in ADV:
            w += ADV[ch]
        else:
            w += U.MCW.get(ch, 6)
    return w + sum(px(x, font) for x in c.get("extra", []))


def cmds(c):
    """commands of every clickable component under c"""
    out = [c["click_event"]["command"]] if isinstance(c, dict) and "click_event" in c else []
    for x in c.get("extra", []) if isinstance(c, dict) else []:
        out += cmds(x)
    return out


def panel():
    """last dialog shown: (dialog, its panel lines)"""
    d = parse_snbt_full(vm.dialogs[-1][len("dialog show @s "):])
    body = d.get("body", [])
    if isinstance(body, list) and body and "extra" in body[0].get("contents", {}):
        return d, body[0]["contents"]["extra"]
    return d, []


def is_row(c):
    """a row of a device (list or octopus) or of a virtual network"""
    cmd = c.get("click_event", {}).get("command", "")
    return cmd.startswith(("/trigger elec.sch set ", "/trigger elec.sca set 30", "/trigger elec.sca set 31")) or \
        (cmd.startswith("/trigger elec.sca set 1") and len(cmd) > len("/trigger elec.sca set 1000"))


def rid(c):
    t = clean(c).replace("└", " ").split()
    return t[0] if t else ""


def pre(c):
    """glyph before the icon of a row of the octopus: tee, end, plus, net, check"""
    t = c["extra"][1].get("text", "") if len(c.get("extra", [])) > 1 else ""
    return next((k for k, g in G1.items() if t == g), None)


def dialog():
    """last dialog shown: (dialog, lines as plain text, line components, chip / tab commands)"""
    d, lines = panel()
    rows = [c for c in lines if is_row(c)]
    text = [clean(c) for c in rows]
    return d, text, rows, [x for c in lines if not is_row(c) for x in cmds(c)]


def widths():
    w = sorted({px(c) for c in panel()[1]} | {peak(c) for c in panel()[1]})
    if w != [U.PW]:
        for c in panel()[1]:
            if px(c) != U.PW or peak(c) != U.PW:
                print("   ", px(c), peak(c), repr(clean(c)))
    return w


def click(e):
    """click on the line of device e in the diagram (trigger elec.sch)"""
    vm.ss("@s", "elec.sch", S(e, "uid"), player)
    vm.run_function("elec:sch/t_click", player)


def act(code):
    vm.ss("@s", "elec.sca", code, player)
    vm.run_function("elec:sch/t_act", player)


def res():
    return vm.gs("#res", "elec", None)


def line_of(text, ident):
    return next((l for l in text if l.split() and l.split()[0].lstrip("└") == ident or (" " + ident + " ") in l), None)


# ------------------------------------------------------------------ the tree
print("Diagram of the whole installation")
ps = source(1)
tr = transfo(1)
g = board(1, kind="tgbt", cal=250)
td = board(2, tr=0, up=1, cal=40)
api = dev("elec.api", 2)
bp = dev("elec.in", 2, 0, ["elec.bpv"])
lamp = dev("elec.out", 2, 3, ["elec.lampe"])
rad = dev("elec.out", 1, 0, ["elec.radiateur"], dir=1)
pc = dev("elec.pc", 2)
tick()
vm.run_function("elec:sch/open", player)
d, text, comps, acts = dialog()
ids = [l.replace("└", " ").split()[0] for l in text if l.strip()]
check(ids[:4] == [I("PS1"), I("TR1"), I("R1"), I("R2")], f"order PS1 -> TR1 -> TGBT R1 -> TD R2: {ids[:6]}")
check(ids.index(I("API2")) > ids.index(I("R2")) and ids.index("I1") > ids.index(I("API2")) and ids.index("Q4") > ids.index(I("API2")),
      "the PLC under its board, its input I1 and output Q4 under the PLC")
check(ids.count("•") == 1 and "PC" in ids, "the radiator wired direct (•) and the PC are drawn")
check(widths() == [U.PW], f"every line of the panel is {U.PW} px wide: {widths()}")
check(all(c.get("click_event", {}).get("command", "").startswith("/trigger elec.sch set ") for c in comps),
      "every device line is clickable (trigger elec.sch)")
ind = {i: len(l) - len(l.lstrip(" └")) for i, l in zip(ids, text)}
check(ind["PS1"] < ind["TR1"] < ind[I("R1")] < ind[I("R2")] < ind[I("API2")] < ind["I1"], "each level is indented under its supply")

print("Selecting a device: its supply path")
click(lamp)
d, text, comps, acts = dialog()
check(S(player, "sel") == S(lamp, "uid"), "the click selects the lamp")
yellow = sorted({seg["text"] for c in comps for seg in c.get("extra", []) if seg.get("color") == "yellow" and seg["text"] in ("PS1", "TR1", I("R1"), I("R2"), I("API2"))})
check(yellow == sorted(["PS1", "TR1", I("R1"), I("R2"), I("API2")]), f"supply path in yellow: {yellow}")
hi = [c for c in comps if c["extra"][0]["text"] == U.LINES["hi"]]
check(len(hi) == 1 and rid(hi[0]) == "Q4", "the lamp row is highlighted")
check({"/trigger elec.sca set 2", "/trigger elec.sca set 3", "/trigger elec.sca set 4", "/trigger elec.sca set 5"} <= set(acts)
      and f"/trigger elec.sch set {S(api, 'uid')}" in acts, f"chips: wire, name, settings, terminal, up to API2: {acts}")
check(widths() == [U.PW], "selection: every line the same width")

# ------------------------------------------------------------------ wiring from the diagram
print("Wiring from the diagram (pick mode)")
act(2)
check(S(player, "spk") == 1, "⚡ Wire: pick mode")
click(g)
check(res() == 3 and S(lamp, "dir") == 1 and S(lamp, "net") == 1 and lamp.nbt["data"]["net"] == 1,
      "lamp -> TGBT R1: wired direct on network 1")
check(S(player, "spk") == 0 and S(player, "sel") == S(lamp, "uid"), "back to selection, the lamp stays selected")
act(2); click(api)
check(res() == 2 and S(lamp, "dir") == 0 and S(lamp, "net") == 2, "lamp -> API2: output of the PLC")
d, text, comps, acts = dialog()
check(len(d["actions"]) == 16 and d["actions"][3]["label"].get("underlined") == 1, f"terminal picker Q1..Q16, Q4 current ({len(d['actions'])} buttons)")
act(100 + 9)
check(S(lamp, "ch") == 9 and lamp.nbt["data"]["c1"] == 10 and S(player, "spk") == 0, "Q10 chosen: ch 9")
vm.ss("@s", "elec.sel", S(bp, "uid"), player)
act(5)
d, text, comps, acts = dialog()
check(d["actions"][0]["label"].get("underlined") == 1 and d["actions"][0]["label"]["color"] == "green", "input I1: current terminal in green")
vm.ss("@s", "elec.sel", S(lamp, "uid"), player)
act(5)
d, text, comps, acts = dialog()
check(d["actions"][9]["label"]["color"] == "green", "lamp: Q10 green")

print("Boards: loops and depth")
vm.ss("@s", "elec.sel", S(g, "uid"), player)
act(2); click(td)
check(res() == 12 and S(g, "up") == 0, "TGBT R1 under its own TD R2: refused (loop)")
r3 = board(3, tr=0, up=2)
r4 = board(4, tr=0, up=3)
r5 = board(5)
vm.ss("@s", "elec.sel", S(r5, "uid"), player)
act(2); click(r4)
check(res() == 14 and S(r5, "up") == 0, "R5 under R4 (level 3): refused, 3 levels at most")
act(2); click(r3)
check(res() == 4 and S(r5, "up") == 3, "R5 under R3: level 3, accepted")
vm.ss("@s", "elec.sel", S(r3, "uid"), player)
act(2); click(r5)
check(res() == 12, "R3 under R5 (which it feeds): refused (loop)")
r6 = board(6, tr=0, up=1)
vm.ss("@s", "elec.sel", S(td, "uid"), player)
act(2); click(r6)
check(res() == 14 and S(td, "up") == 1, "TD R2 (2 levels of boards below it) under R6 (level 1): refused (level 4)")
act(2); click(tr)
check(res() == 5 and S(td, "up") == 0 and S(td, "tr") == 1 and td.nbt["data"]["tr"] == 1, "TD R2 on the transformer TR1")
act(2); act(30)
check(res() == 6 and S(td, "tr") == 0, "R2 on the public LV network")
tick()
vm.run_function("elec:sch/open", player)
d, text, comps, acts = dialog()
ids = [l.replace("└", " ").split()[0] for l in text if l.strip()]
check(I("BT") in ids and ids.index(I("R2")) > ids.index(I("BT")), "R2 drawn under the public LV network")

print("PLC moved to another board: its PC and its inputs / outputs follow")
vm.ss("@s", "elec.sel", S(api, "uid"), player)
act(2); click(r6)
check(res() == 7 and S(api, "net") == 6 and S(bp, "net") == 6 and S(lamp, "net") == 6 and S(pc, "net") == 6 and S(rad, "net") == 1,
      "API -> R6: API6, I1, Q10 and the PC on network 6, the direct radiator stays on network 1")
api2 = dev("elec.api", 5)
act(2); click(r5)
check(res() == 11 and S(api, "net") == 6, "R5 already feeds a PLC: refused")
vm.ss("@s", "elec.sel", S(bp, "uid"), player)
act(2); click(g)
check(res() == 23 and S(bp, "net") == 6, "an input on a board: refused (a PLC terminal)")

print("Transformers and the MV network")
vm.ss("@s", "elec.sel", S(tr, "uid"), player)
act(2); act(31)
check(res() == 8 and S(tr, "src") == 0 and tr.nbt["data"]["src"] == 0, "TR1 on the MV network (direct connection)")
vm.run_function("elec:sch/open", player)
d, text, comps, acts = dialog()
ids = [l.replace("└", " ").split()[0] for l in text if l.strip()]
check(ids.index("TR1") == ids.index(I("HTA")) + 1, "TR1 drawn under « MV network »")
act(2); click(ps)
check(res() == 8 and S(tr, "src") == 1, "TR1 back on the primary substation PS1")

print("Names")
vm.ss("@s", "elec.sel", S(lamp, "uid"), player)
vm.run_function("elec:sch/name_op", player, {"n": "Éclairage atelier"})
check(lamp.nbt["data"].get("name") == "Éclairage atelier", "an operator names the lamp")
d, text, comps, acts = dialog()
check(any("Éclairage atelier" in l and "Q10" in l for l in text), "the name in the diagram, on the line of Q10")
vm.run_function("elec:sch/name_op", player, {"n": "x" * 40})
check(lamp.nbt["data"].get("name") == "x" * 24, "names cut to 24 characters")
d, text, comps, acts = dialog()
check(widths() == [U.PW], "a long name keeps the columns")
act(6)
check("name" not in lamp.nbt["data"], "name cleared")
vm.ss("#uid", "elec", S(g, "uid"), None)
vm.ss("@s", "elec.sel", 0, player)
player.nbt["mainhand"] = {"id": "minecraft:name_tag", "count": 1}
vm.run_function("elec:sch/name_tag_as", player)
check("name" not in g.nbt["data"], "a name tag never renamed: no name")
player.nbt["mainhand"] = {"id": "minecraft:name_tag", "count": 1, "components": {"minecraft:custom_name": "TGBT atelier"}}
player.nbt["Tags"].append("elec.actor")
vm.run_function("elec:sch/name_tag_as", player)
check(g.nbt["data"].get("name") == "TGBT atelier", "any player: a renamed name tag on the TGBT")
player.nbt["Tags"].remove("elec.actor")

print("Far away or no selection")
vm.ss("@s", "elec.sel", 999, player)
n = len(vm.msgs)
act(2)
check(S(player, "spk") == 0 and len(vm.msgs) == n + 1, "⚡ Wire without a selection: message, no pick mode")

# ------------------------------------------------------------------ octopus view
def octo():
    """last dialog in the octopus view: (dialog, lines as text, line components, rows, commands of the chips)"""
    d, lines = panel()
    check(all(flat(c).endswith("\n") for c in lines), "every line of the panel ends with a new line")
    rows = [c for c in lines if is_row(c)]
    return d, [clean(c) for c in lines], lines, rows, [x for c in lines if not is_row(c) for x in cmds(c)]


def kids_of(rows):
    return [rid(c) for c in rows if pre(c) in ("tee", "end")]


def crumb(lines):
    return next((l.split() for l in lines if "›" in l), [])


print("Octopus view")
vm.ents[:] = [e for e in vm.ents if "elec.comp" not in e.nbt["Tags"]]
vm.ss("@s", "elec.sview", 0, player)
vm.ss("@s", "elec.sel", 0, player)
vm.ss("@s", "elec.spk", 0, player)
ps = source(1)
tr = transfo(1)
g = board(1, kind="tgbt", cal=250)
td = board(2, tr=0, up=1, cal=40)
api = dev("elec.api", 2)
bp = dev("elec.in", 2, 0, ["elec.bpv"])
lamp = dev("elec.out", 2, 0, ["elec.lampe"])
pc = dev("elec.pc", 2)
rad = dev("elec.out", 1, 0, ["elec.radiateur"], dir=1)
pub = board(7, tr=0)
lamp9 = dev("elec.out", 9, 3, ["elec.lampe"])
tick()
vm.run_function("elec:sch/open", player)
d, lines, comps, rows, A = octo()
check(widths() == [U.PW], f"every line {U.PW} px wide: {widths()}")
check(any(("Installation" if EN else "L'installation") in l for l in lines[:8]), "no selection: the whole installation in the card")
k = kids_of(rows)
check(k[:1] == ["PS1"] and I("R7") in k and I("R2") not in k, f"its tentacles: the primary substation and the public board R7: {k}")
check([pre(c) for c in rows if pre(c) in ("tee", "end")][-1] == "end", "the last tentacle ends the tree")
check({"/trigger elec.sca set 11", "/trigger elec.sca set 12", "/trigger elec.sca set 10"} <= set(A), f"tabs octopus / list, refresh: {A}")

click(td)
d, lines, comps, rows, A = octo()
check(crumb(lines) == ["›", "PS1", "›", "TR1", "›", I("R1"), "›", I("R2")], f"breadcrumb of the supply chain: {crumb(lines)}")
card = [c for c in comps if c["extra"][0]["text"] == U.LINES["card1"]]
check(len(card) == 1 and I("R2") in clean(card[0]), "R2 in the card")
check(kids_of(rows) == [I("API2")], f"tentacles of R2: its PLC ({kids_of(rows)})")
plus = [rid(c) for c in rows if pre(c) == "plus"]
check(I("R7") in plus and ("Q4" in plus or "•" in plus) and I("R1") not in plus, f"+ : boards and loads nearby, not its own supply: {plus}")
check(f"/trigger elec.sch set {S(g, 'uid')}" in A and any(I("R1") in clean(c) and f"/trigger elec.sch set {S(g, 'uid')}" in cmds(c)
                                                          for c in comps if c["extra"][0]["text"] == U.LINES["mid"] and not is_row(c)),
      "▲ R1 chip: up to its supply")
check(widths() == [U.PW], "octopus selection: every line the same width")
check(any(c["click_event"]["command"] == f"/trigger elec.sch set {S(api, 'uid')}" for c in rows), "the tentacle API2 is clickable")

print("Octopus: + attaches a device in one click")
check(any(c["click_event"]["command"] == f"/trigger elec.sca set {1000000 + S(pub, 'uid')}" for c in rows if pre(c) == "plus"), "+ R7 clickable")
act(1000000 + S(pub, "uid"))
check(res() == 4 and S(pub, "up") == 2, "+ R7 on R2: R7 fed by R2")
d, lines, comps, rows, A = octo()
check(sorted(kids_of(rows)) == sorted([I("API2"), I("R7")]), f"R7 now a tentacle of R2: {kids_of(rows)}")
click(api)
d, lines, comps, rows, A = octo()
check(sorted(kids_of(rows)) == sorted(["PC", "I1", "Q1"]), f"tentacles of the PLC: PC, I1, Q1 ({kids_of(rows)})")
act(1000000 + S(lamp9, "uid"))
check(res() == 10 and S(lamp9, "net") == 2 and S(lamp9, "ch") == 1 and S(lamp9, "dir") == 0 and lamp9.nbt["data"]["c1"] == 2,
      "+ lamp on the PLC: first free output Q2, no terminal dialog")
d, lines, comps, rows, A = octo()
check("Q2" in kids_of(rows), "Q2 drawn under the PLC")
act(1000000 + S(g, "uid"))
check(S(g, "up") == 0, "+ with an incompatible device: nothing changes")

print("Octopus: rows of tentacles")
for c in range(8):
    dev("elec.out", 1, c, ["elec.lampe"], dir=1)
vm.ss("@s", "elec.amp", 1250, g)
click(g)
d, lines, comps, rows, A = octo()
ks = [pre(c) for c in rows if pre(c) in ("tee", "end")]
check(len(ks) == 10 and ks[-1] == "end" and ks.count("end") == 1, f"10 tentacles, one row each ({len(ks)})")
check(widths() == [U.PW], "10 rows: every line the same width")
card2 = next(c for c in comps if c["extra"][0]["text"] == U.LINES["card2"])
check(any(x.get("text") == U.SEG_ON * 5 for c in card2["extra"] for x in c.get("extra", [])) and "125,0 A".replace(",", "." if EN else ",") in clean(card2),
      f"card of the TGBT 250 A at 125 A: 125.0 A, gauge 5 / 10 ({clean(card2).strip()})")

print("Octopus: wiring with the ⚡ buttons")
click(lamp9)
act(2)
d, lines, comps, rows, A = octo()
cur = [rid(c) for c in rows if pre(c) == "check"]
check(cur == [I("API2")], f"the present supply marked ✔: {cur}")
b = next((c for c in rows if pre(c) == "net" and rid(c) == I("R1")), None)
check(b is not None and b["click_event"]["command"] == f"/trigger elec.sch set {S(g, 'uid')}", "⚡ R1: wire it on the TGBT")
check("/trigger elec.sca set 8" in A, "pick mode: cancel chip")
check(widths() == [U.PW], "pick mode: every line the same width")
click(g)
check(res() == 3 and S(lamp9, "dir") == 1 and S(lamp9, "net") == 1, "lamp -> R1 with the ⚡ button: direct")
vm.ss("@s", "elec.sel", S(tr, "uid"), player)
act(2)
d, lines, comps, rows, A = octo()
check(any(c["click_event"]["command"] == "/trigger elec.sca set 31" and rid(c) == I("HTA") for c in rows), "transformer: ⚡ MV network row")
act(31)
d, lines, comps, rows, A = octo()
check(crumb(lines) == ["›", I("HTA"), "›", "TR1"], f"transformer on the MV network: breadcrumb {crumb(lines)}")
act(2); click(ps)

print("Octopus: switching views")
act(11)
check(S(player, "sview") == 1 and "/trigger elec.sca set 12" in dialog()[3] and widths() == [U.PW], "☰ full list, with the octopus tab back")
act(12)
check(S(player, "sview") == 0, "✳ back to the octopus")

print("Primary substation, HV side: the HV yard under its substation")
vm.skip |= {"elec:htb/vis"}
vm.ss("@s", "elec.sview", 1, player)
vm.ss("@s", "elec.sel", 0, player)
vm.ss("@s", "elec.spk", 0, player)
ps2 = source(2)
hv = dict(mo=1, csg=2050, vil=28, last=-1)
hsec = mk(["elec.htb", "elec.sht", "elec.vhtb"], {"net": 2}, net=2, **hv)
htr = mk(["elec.htb", "elec.tht", "elec.vhtb"], {"net": 2}, net=2, **hv)
hcap = mk(["elec.htb", "elec.bcd", "elec.vhta"], {"net": 2}, net=2, **hv)
tick()
vm.run_function("elec:sch/open", player)
d, text, comps, acts = dialog()
ids = [l.replace("└", " ").split()[0] for l in text if l.strip()]
ind = {i: len(l) - len(l.lstrip(" └")) for i, l in zip(ids, text)}
check("SA2" in ids and ids.index("SA2") == ids.index("PS2") + 1 and "TP2" in ids and "BC2" in ids and ind["SA2"] > ind["PS2"],
      f"disconnector SA2, transformer TP2, capacitors BC2 drawn under PS2: {ids}")
check(widths() == [U.PW], "every line the same width with the HV yard")
vm.ss("@s", "elec.sel", S(hsec, "uid"), player)
act(2); click(tr)
check(res() == 29 and S(hsec, "net") == 2, "an HV device cannot be wired on a transformer")
act(2); click(ps)
check(res() == 1 and S(hsec, "net") == 1 and hsec.nbt["data"]["net"] == 1, "disconnector moved to PS1 from the diagram")
vm.ss("@s", "elec.sview", 0, player)
click(ps)
d, lines, comps, rows, A = octo()
check("SA1" in kids_of(rows), f"octopus: SA1 is a tentacle of PS1 ({kids_of(rows)})")
plus = [rid(c) for c in rows if pre(c) == "plus"]
check("TP2" in plus, f"+ : the HV devices of another substation nearby can be attached ({plus})")
# ---------------------------------------------------------------- 1.7: hospital backup power
print("Hospital backup power: generating set and transfer switch under their transformer, UPS under its board")
vm.skip |= {"elec:sec/vis"}
vm.ss("@s", "elec.sview", 1, player)
vm.ss("@s", "elec.sel", 0, player)
vm.ss("@s", "elec.spk", 0, player)
gen = mk(["elec.sec", "elec.ge"], {"net": 1}, net=1, mo=1, kva=250, fuel=1000000, st=0)
inv = mk(["elec.sec", "elec.ais"], {"net": 1}, net=1, mo=1, st=1)
ups = mk(["elec.sec", "elec.asi"], {"net": 2}, net=2, kva=20, bat=1200000, st=1, sig=1)
tick()
vm.run_function("elec:sch/open", player)
d, text, comps, acts = dialog()
ids = [l.replace("└", " ").split()[0] for l in text if l.strip()]
ind = {i: len(l) - len(l.lstrip(" └")) for i, l in zip(ids, text)}
GE1, INV1, ASI2, R2 = ("GEN1", "ATS1", "UPS2", "N2") if EN else ("GE1", "INV1", "ASI2", "R2")
check(GE1 in ids and INV1 in ids and ind[GE1] > ind["TR1"] and ind[INV1] > ind["TR1"],
      f"generating set {GE1} and transfer switch {INV1} drawn under TR1: {ids}")
check(ASI2 in ids and ids.index(ASI2) > ids.index(R2) and ind[ASI2] > ind[R2], f"UPS {ASI2} drawn under board 2: {ids}")
check(widths() == [U.PW], "every line the same width with the backup power devices")
vm.ss("@s", "elec.sel", S(gen, "uid"), player)
act(2); click(g)
check(res() == 30 and S(gen, "net") == 1, "a generating set cannot be wired on a board")
vm.ss("@s", "elec.sel", S(ups, "uid"), player)
act(2); click(tr)
check(res() == 31 and S(ups, "net") == 2, "a UPS cannot be wired on a transformer")
act(2); click(g)
check(res() == 1 and S(ups, "net") == 1 and ups.nbt["data"]["net"] == 1, "UPS moved to board 1 from the diagram")
vm.ss("@s", "elec.sview", 0, player)
click(tr)
d, lines, comps, rows, A = octo()
check({GE1, INV1} <= set(kids_of(rows)), f"octopus: {GE1} and {INV1} are tentacles of TR1 ({kids_of(rows)})")
print("failures:", fails)
