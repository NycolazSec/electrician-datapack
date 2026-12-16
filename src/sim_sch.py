"""Installation diagram (sch.py): tree, selection and supply path, wiring from the diagram (pick mode), refusals,
names. Run on the generated functions by the mini interpreter of sim.py. ELEC_LANG=en runs the English side."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import VM, Ent
from validate import parse_snbt_full

vm = VM()
for c in (2, 4, 8, 10, 20, 40, 90, 100, 230, 360, 1000, 10000, 100000):
    vm.ss(f"#{c}", "elec", c, None)
vm.run_function("elec:grid/init", None)
vm.run_function("elec:init/ui", None)
# visuals (screens, labels, LEDs) are not modelled here
vm.skip |= {"elec:lbl/upd", "elec:cof/vis", "elec:grid/tr_vis", "elec:cpi/vis", "elec:ui/cfg_msg"}
fails = 0
EN = os.environ.get("ELEC_LANG") == "en"
if EN:
    vm.ss("#lang", "elec", 1, None)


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


def dialog():
    """last dialog shown: (title, lines of the diagram as plain text, line components, buttons)"""
    line = vm.dialogs[-1]
    d = parse_snbt_full(line[len("dialog show @s "):])
    body = d["body"] if isinstance(d["body"], list) else [d["body"]]
    comps = body[1]["contents"].get("extra", []) if len(body) > 1 else []
    text = ["".join(seg.get("text", "") for seg in c.get("extra", [])).removesuffix("\n") for c in comps]
    acts = [a["label"]["text"] if isinstance(a["label"], dict) else a["label"] for a in d.get("actions", [])]
    return d, text, comps, acts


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
widths = {len(l) for l in text}
check(len(widths) == 1, f"every line has the same width in the monospace font: {sorted(widths)}")
check(all(c.get("click_event", {}).get("command", "").startswith("/trigger elec.sch set ") for c in comps),
      "every device line is clickable (trigger elec.sch)")
pre = {i: len(l) - len(l.lstrip(" └")) for i, l in zip(ids, text)}
check(pre["PS1"] < pre["TR1"] < pre[I("R1")] < pre[I("R2")] < pre[I("API2")] < pre["I1"], "each level is indented under its supply")

print("Selecting a device: its supply path")
click(lamp)
d, text, comps, acts = dialog()
check(S(player, "sel") == S(lamp, "uid"), "the click selects the lamp")
yellow = sorted({seg["text"] for c in comps for seg in c.get("extra", []) if seg.get("color") == "yellow" and seg["text"] in ("PS1", "TR1", I("R1"), I("R2"), I("API2"))})
check(yellow == sorted(["PS1", "TR1", I("R1"), I("R2"), I("API2")]), f"supply path in yellow: {yellow}")
aqua = [c for c in comps if any(seg.get("text") == " ◀" for seg in c.get("extra", []))]
check(len(aqua) == 1 and any(seg.get("text") == "Q4" for seg in aqua[0]["extra"]), "the lamp line is marked ◀")
check(len(acts) == 7 and acts[-1].startswith("✳ "), f"buttons: {acts}")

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
check(len(acts) == 16 and d["actions"][3]["label"].get("underlined") == 1, f"terminal picker Q1..Q16, Q4 current ({len(acts)} buttons)")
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
check(len({len(l) for l in text}) == 1, "a long name keeps the columns")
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
def flat(c):
    if isinstance(c, str):
        return c
    return c.get("text", "") + "".join(flat(x) for x in c.get("extra", []))


def octo():
    """last dialog in the octopus view: (dialog, lines of the diagram, button labels, buttons)"""
    d = parse_snbt_full(vm.dialogs[-1][len("dialog show @s "):])
    lines = "".join(flat(c) for c in d["body"][1]["contents"].get("extra", [])).split("\n")
    check(lines[-1] == "", "the diagram ends with a new line")
    return d, lines[:-1], [flat(a["label"]) for a in d.get("actions", [])], d.get("actions", [])


def kids_of(lines):
    """ids of the tentacles: the line after each connector row"""
    out = []
    for i, l in enumerate(lines):
        if l.lstrip().startswith(("├─┬", "├─┐", "└─┬", "└─┐")):
            out += lines[i + 1][2:].split()
    return out


def btn(acts_, label):
    return next((a for a in acts_ if flat(a["label"]).replace("✔ ", "⚡ ").startswith(label)), None)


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
d, lines, labels, A = octo()
check(len({len(l) for l in lines}) == 1 and len(lines[0]) == 62, f"every line 62 characters wide: {sorted({len(l) for l in lines})}")
check(any(("Installation" if EN else "L'installation") in l for l in lines[:3]), "no selection: the whole installation in the box")
k = kids_of(lines)
check(k[:1] == ["PS1"] and I("R7") in k and I("R2") not in k, f"its tentacles: the primary substation and the public board R7: {k}")
check(I("☰ Vue complète") in labels or any("☰" in x for x in labels), f"button full list: {labels}")

click(td)
d, lines, labels, A = octo()
chain = next(l for l in lines if "─▶" in l)
check(chain.split() == ["PS1", "─▶", "TR1", "─▶", I("R1"), "─▶"], f"supply chain above the box: {chain.strip()}")
box = [l for l in lines if l.startswith(("┌", "│ ", "├──", "└──"))]
check(lines[lines.index(chain) + 1].startswith("┌") and I("R2") in lines[lines.index(chain) + 2], "R2 in the box under its supply chain")
check(kids_of(lines) == [I("API2")], f"tentacles of R2: its PLC ({kids_of(lines)})")
plus = [x for x in labels if x.startswith("+ ")]
check(any(x.startswith("+ " + I("R7")) for x in plus) and any(x.startswith("+ Q4") or x.startswith("+ •") or "Lampe" in x for x in plus)
      and not any(I("R1") in x.split()[1] for x in plus), f"+ : boards and loads nearby, not its own supply: {plus}")
check(any(x == "▲ " + I("R1") for x in labels), f"▲ button to its supply R1: {labels}")
check(len({len(l) for l in lines}) == 1, "selection: every line the same width")
def walk(c):
    yield c
    for x in c.get("extra", []) if isinstance(c, dict) else []:
        yield from walk(x)


kidc = [c for top in d["body"][1]["contents"]["extra"] for c in walk(top) if isinstance(c, dict) and c.get("click_event")]
check(any(c["click_event"]["command"] == f"/trigger elec.sch set {S(api, 'uid')}" for c in kidc), "the tentacle API2 is clickable")

print("Octopus: + attaches a device in one click")
act(1000000 + S(pub, "uid"))
check(res() == 4 and S(pub, "up") == 2, "+ R7 on R2: R7 fed by R2")
d, lines, labels, A = octo()
check(sorted(kids_of(lines)) == sorted([I("API2"), I("R7")]), f"R7 now a tentacle of R2: {kids_of(lines)}")
click(api)
d, lines, labels, A = octo()
check(sorted(kids_of(lines)) == sorted(["PC", "I1", "Q1"]), f"tentacles of the PLC: PC, I1, Q1 ({kids_of(lines)})")
act(1000000 + S(lamp9, "uid"))
check(res() == 10 and S(lamp9, "net") == 2 and S(lamp9, "ch") == 1 and S(lamp9, "dir") == 0 and lamp9.nbt["data"]["c1"] == 2,
      "+ lamp on the PLC: first free output Q2, no terminal dialog")
d, lines, labels, A = octo()
check("Q2" in kids_of(lines), "Q2 drawn under the PLC")
act(1000000 + S(g, "uid"))
check(S(g, "up") == 0, "+ with an incompatible device: nothing changes")

print("Octopus: rows of tentacles")
for c in range(8):
    dev("elec.out", 1, c, ["elec.lampe"], dir=1)
click(g)
d, lines, labels, A = octo()
conns = [l for l in lines if l.startswith(("├─┬", "└─┬", "├─┐", "└─┐"))]
check(len(conns) == 2 and conns[0].startswith("├") and conns[1].startswith("└") and conns[0].count("┬") + conns[0].count("┐") == 5,
      f"10 tentacles: two rows of 5 ({len(kids_of(lines))} tentacles)")
check(len({len(l) for l in lines}) == 1, "two rows: every line the same width")

print("Octopus: wiring with the ⚡ buttons")
click(lamp9)
act(2)
d, lines, labels, A = octo()
cur = [x for x in labels if x.startswith("✔ ")]
check(cur == ["✔ " + I("API2") + " " + "Automate"[:10]] or (len(cur) == 1 and cur[0].startswith("✔ " + I("API2"))), f"the present supply marked ✔: {cur}")
b = btn(A, "⚡ " + I("R1"))
check(b is not None and b["action"]["command"] == f"trigger elec.sch set {S(g, 'uid')}", "⚡ R1: wire it on the TGBT")
click(g)
check(res() == 3 and S(lamp9, "dir") == 1 and S(lamp9, "net") == 1, "lamp -> R1 with the ⚡ button: direct")
vm.ss("@s", "elec.sel", S(tr, "uid"), player)
act(2)
d, lines, labels, A = octo()
check(any(x.startswith("⚡") and I("Réseau HTA") in x for x in labels) or any("HTA" in x or "MV" in x for x in labels if x.startswith("⚡")),
      f"transformer: ⚡ MV network button: {labels}")
act(31)
d, lines, labels, A = octo()
chain = next((l for l in lines if "─▶" in l), "")
check(chain.split() == [I("HTA"), "─▶"], f"transformer on the MV network: chain {chain.strip()}")
act(2); click(ps)

print("Octopus: switching views")
act(11)
check(S(player, "sview") == 1 and any("✳" in (x["label"]["text"] if isinstance(x["label"], dict) else x["label"])
                                       for x in parse_snbt_full(vm.dialogs[-1][len("dialog show @s "):])["actions"]), "☰ full list, with a ✳ button back")
act(12)
check(S(player, "sview") == 0, "✳ back to the octopus")
print("failures:", fails)
