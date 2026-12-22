# =====================================================================  INSTALLATION DIAGRAM (1.5)
# Executed by gen_dp.py after td.py.
#
# Single-line diagram of the whole installation (the loaded part of the world) in a dialog, one line per device:
#   primary substation -> MV substation and its cells -> transformer -> boards (TGBT -> TD) -> PLC -> inputs and
#   outputs; loads wired direct, chargers and insulation monitors under their board / transformer.
# The text uses the monospace font elec:mono (Unifont glyphs forced to 8 columns), so the columns line up:
#   [tree] [id] [name or type] [state] [value] [◀]
# Two views (score elec.sview): the octopus (default) centred on the selected device, its supply chain above and
# its tentacles below (everything it feeds or controls), "+" buttons to attach a device nearby in one click; and the
# full list, one line per device. Every line is clickable (trigger elec.sch = uid of the device):
#   * a click selects the device (aqua, ◀) and shows its supply path in yellow; buttons: wire, name, settings,
#     terminal of the PLC.
#   * "⚡ Wire…" (pick mode, also right after placing a device): the next click on a line connects the selected device
#     to it: board -> board / transformer / public network, PLC -> board, PC -> PLC, input / output -> PLC (then
#     the terminal I1..I16 / Q1..Q16), load -> PLC or board (direct), charger -> board, transformer -> primary
#     substation or MV network, insulation monitor -> transformer.
#   * names (24 characters at most, data.name): operators type them in the dialog; every player can rename a name
#     tag in an anvil and right-click the device with it; a device item renamed in an anvil keeps its name.
# Opened by: the "Schéma" tool (right click anywhere, or on a device to select it), the menu, the screwdriver on a
# device without settings, the link of the settings dialogs, and when a device is placed.
# The device must be within 48 blocks to be changed; the lines are read from everything loaded.
from geom import TYPES

SCH_OBJ = ["elec.spk", "elec.sview"]     # sview: 0 octopus view, 1 list
F["data/elec/function/grid/init.mcfunction"] += (
    "".join(f"scoreboard objectives add {o} dummy\n" for o in SCH_OBJ) +
    "scoreboard objectives add elec.sch trigger\n"
    "scoreboard objectives add elec.sca trigger\n"
    "scoreboard objectives add elec.schu minecraft.used:minecraft.carrot_on_a_stick\n")
_tick = "data/elec/function/tick.mcfunction"
_hook = "execute as @a[scores={elec.cfg=1..}] at @s run function elec:ui/t_cfg\n"
assert F[_tick].count(_hook) == 1
F[_tick] = F[_tick].replace(_hook, _hook +
                            "execute as @a[scores={elec.sch=1..}] at @s run function elec:sch/t_click\n"
                            "execute as @a[scores={elec.sca=1..}] at @s run function elec:sch/t_act\n"
                            "execute as @a[scores={elec.schu=1..}] at @s run function elec:sch/t_use\n"
                            "scoreboard players enable @a elec.sch\n"
                            "scoreboard players enable @a elec.sca\n")

COMP = "@e[type=minecraft:marker,tag=elec.comp"
NEARSEL = COMP + ",distance=..48]"
SELD = "elec.sdev"               # the selected device, found within 48 blocks
MAXD = 16                        # deepest tree level drawn
MAXL = 100                       # lines at most: a row costs ~360 commands, 65536 per tick (hospital: 350+ devices)
NAMELEN = 24

# ---------------------------------------------------------------- static tables
CH = {}
for kind, lab, col in (("i", "I", "yellow"), ("q", "Q", "green")):
    CH[kind] = [{"label": {"text": f"{lab}{c + 1}", "color": "white"}, "width": 70, "tooltip": "Libre",
                 "action": {"type": "minecraft:run_command", "command": f"trigger elec.sca set {100 + c}"}} for c in range(NIO)]
NACTS = [{"label": {"text": "✔ Valider", "color": "green"}, "width": 200,
          "action": {"type": "minecraft:dynamic/run_command", "template": 'function elec:sch/name_op {n:"$(n)"}'}},
         {"label": {"text": "✖ Effacer le nom", "color": "red"}, "width": 200,
          "action": {"type": "minecraft:run_command", "command": "trigger elec.sca set 6"}}]
PRE = [{"text": ("  " * (d - 1) + "└ ") if d else "", "color": "#5A6070"} for d in range(MAXD + 1)]
LWD = [max(6, 40 - 2 * d) for d in range(MAXD + 1)]       # id + name of a row of the list, after its prefix, icon, space
SPL = [{"text": " " * k} for k in range(67)]
F["data/elec/function/init/ui.mcfunction"] += (
    f"data modify storage elec:tok sch set value {snbt({'chi': CH['i'], 'chq': CH['q'], 'pre': PRE, 'lw': LWD, 'sp': SPL, 'nacts': NACTS})}\n")

# ---------------------------------------------------------------- opening
fn("sch/t_use",
   "scoreboard players set @s elec.schu 0",
   'execute unless items entity @s weapon.mainhand *[minecraft:custom_data~{elec:"schema"}] unless items entity @s weapon.offhand *[minecraft:custom_data~{elec:"schema"}] run return 0',
   "scoreboard players set @s elec.spk 0",
   "function elec:sch/open")
# the "Schéma" tool on a device: select it
fn("sch/tool_dev",
   "execute as @a[tag=elec.actor,limit=1] run scoreboard players operation @s elec.sel = #uid elec",
   "execute as @a[tag=elec.actor,limit=1] run scoreboard players set @s elec.spk 0",
   "execute as @a[tag=elec.actor,limit=1] at @s run function elec:sch/open")
# the screwdriver on a device without settings (as the player, elec.sel = device): wire it
fn("sch/from_tool",
   "scoreboard players set @s elec.spk 1",
   "function elec:sch/open")
# when a device is placed (as the new device): diagram with the device selected, ready to be wired
F["data/elec/function/place/setup.mcfunction"] += (
    "execute unless entity @s[tag=elec.hta] as @a[tag=elec.placer,limit=1] run scoreboard players operation @s elec.sel = #uid elec\n"
    "execute unless entity @s[tag=elec.hta] as @a[tag=elec.placer,limit=1] run scoreboard players set @s elec.spk 2\n"
    "execute if entity @s[tag=elec.source] as @a[tag=elec.placer,limit=1] run scoreboard players set @s elec.spk 0\n"
    "execute if entity @s[tag=elec.acr] as @a[tag=elec.placer,limit=1] run scoreboard players set @s elec.spk 0\n"
    "execute unless entity @s[tag=elec.hta] as @a[tag=elec.placer,limit=1] at @s run function elec:sch/open\n")
for _t in ("in", "out", "drv"):
    patch("place/setup", f"execute if entity @s[tag=elec.{_t}] run function elec:place/open_cfg\n", "")

# ---------------------------------------------------------------- look: the electric UI kit (uikit.py)
# The body of the dialog is one plain message: a panel of lines. Every line is [background strip][NC cells of the
# monospace font][end], the glyphs of the kit (icons, dots, connectors, chips) counting in cells, so every line has
# the same width (the dialog centres each line) and the strips stack into a panel.
# The fixed parts (chips, headers, hints, virtual rows) are built at build time for each language (tokens
# elec:tok k, chosen by #lang in init/ui), so each language keeps its own paddings.
import uikit as U
from i18n import tr as _tr

HX = U.HEX
NC = U.CELLS
DARK = "#5A6070"
SCOL = {"red": HX["red"], "green": HX["green"], "gold": HX["gold"], "gray": HX["gray"], "dark_red": "#B0302A",
        "yellow": HX["yellow"], "dark_gray": DARK}
NCAND = 8                        # "+" / "⚡" rows at most
MAXK = 48                        # tentacles drawn at most


def UIC(s, color="#FFFFFF", **kw):
    return U.c(s, color=color, **kw)


def BG(kind):
    return UIC(U.LINES[kind])


class Ln:
    """a fixed panel line (build time); its content counted in cells"""
    def __init__(self, kind="mid"):
        self.p, self.n = [BG(kind)], 0

    def t(self, text, color=None, cells=None, **kw):
        cells = len(text) if cells is None else cells
        assert len(text) <= cells, (text, cells)
        d = {"text": text + " " * (cells - len(text))}
        if color:
            d["color"] = color
        d.update(kw)
        if cells:
            self.p.append(d)
        self.n += cells
        return self

    def g(self, s, cells, color="#FFFFFF", **kw):
        self.p.append(UIC(s, color, **kw))
        self.n += cells
        return self

    def c(self, chip):
        self.p.append(chip[0])
        self.n += chip[1]
        return self

    def to(self, cell):
        assert cell >= self.n, (cell, self.n)
        return self.t("", cells=cell - self.n)

    def done(self, **kw):
        assert self.n <= NC, self.n
        self.to(NC)
        d = {"text": "", "font": U.MONO, "extra": self.p + [UIC(U.sp(U.PAD) + "\n")]}
        d.update(kw)
        return d


def events(cmd, hover=None):
    d = {"click_event": {"action": "run_command", "command": cmd}}
    if hover is not None:
        d["hover_event"] = {"action": "show_text", "value": hover}
    return d


def wrap(text, width):
    out, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    return out + ([cur] if cur else [])


def para(text, color, icon=None, indent=3, kind="mid"):
    """a paragraph wrapped in panel lines (the first one with an icon)"""
    out = []
    for i, s in enumerate(wrap(text, NC - indent)):
        ln = Ln(kind)
        if icon and i == 0:
            ln.g(U.ICON[icon], 2).t(" ", cells=indent - 2)
        else:
            ln.t("", cells=indent)
        out.append(ln.t(s, color).done())
    return out


# chips: fr label, en label, icon, command, fr tooltip, en tooltip (None: the translation table)
CHIPS = {
    "oct": ("Pieuvre", "Octopus", "oct", "/trigger elec.sca set 12", "L'appareil au centre, son amont au-dessus, ce qu'il alimente en dessous", None),
    "list": ("Liste", "List", "list", "/trigger elec.sca set 11", "Toute l'installation, une ligne par appareil", None),
    "refresh": ("", "", "refresh", "/trigger elec.sca set 10", "Actualiser", "Refresh"),
    "wire": ("Brancher", "Connect", "net", "/trigger elec.sca set 2", "Puis cliquez dans le schéma ce qui alimente ou commande l'appareil", None),
    "name": ("Nommer", "Name", "pen", "/trigger elec.sca set 3", "Donner un nom à l'appareil (affiché dans le schéma et sur son étiquette)", None),
    "set": ("Réglages", "Settings", "gear", "/trigger elec.sca set 4", "Calibre, courbe, puissance… (comme le tournevis)", None),
    "ch": ("Borne", "Terminal", "api", "/trigger elec.sca set 5", "Choisir l'entrée ou la sortie de l'automate", None),
    "cancel": ("Annuler", "Cancel", "cross", "/trigger elec.sca set 8", "Ne pas changer le branchement", None),
    "keep": ("Laisser ainsi", "Leave it so", "check", "/trigger elec.sca set 8", "Garder le branchement proposé à la pose", None),
}
CHIP_KIND = {"wire": "go", "cancel": "warn", "keep": "go"}
CHIPC = {k: U.chip_w([v[0], v[1]], v[2]) // U.CW for k, v in CHIPS.items()}      # cells of each chip
UPW = 9                                                                          # the chip "▲ R1": 9 cells
UPHEAD = UIC(U.chip_bg("off", UPW * U.CW) + U.sp(-UPW * U.CW) + U.sp(4) + U.G["i_up"] + U.sp(2))   # 3 cells
HEADS = {"kids": ("ALIMENTE", "FEEDS"), "roots": ("SOURCES", "SOURCES"), "cand": ("À BRANCHER ICI", "ATTACH HERE"),
         "pick": ("BRANCHER SUR", "CONNECT TO")}
HDC = {k: max(len(a), len(b)) for k, (a, b) in HEADS.items()}
W1 = ("BRANCHER", "CONNECT")
W2 = (" : cliquez ce qui l'alimente ou le commande", ": click what feeds or controls it")
W1C, W2C = max(map(len, W1)), max(map(len, W2))
assert 2 + 1 + W1C + 1 + 6 + W2C <= NC
WIRABLE = "unless entity @s[tag=elec.source] unless entity @s[tag=elec.hta] unless entity @s[tag=elec.acr]"
SETTABLE = "unless entity @s[tag=elec.in] unless entity @s[tag=elec.pc] unless entity @s[tag=elec.acr] unless entity @s[tag=elec.out,tag=elec.v24]"
HINTS = [("elec.cof", "un TGBT ou un tableau, un transformateur, ou « Réseau public BT »"),
         ("elec.api", "le tableau (coffret, TGBT, armoire) qui l'alimente"),
         ("elec.pc", "l'automate à programmer"),
         ("elec.in", "l'automate, puis la borne d'entrée"),
         ("elec.v24", "l'automate, puis la borne de sortie"),
         ("elec.out", "l'automate (puis la sortie Q) ou un tableau (en direct, sans automate)"),
         ("elec.drv", "l'automate (puis la sortie Q) ou un tableau (en direct, sans automate)"),
         ("elec.borne", "le tableau qui l'alimente"),
         ("elec.transfo", "un poste source, ou « Réseau HTA » (raccordement direct)"),
         ("elec.cpi", "le transformateur surveillé"),
         ("elec.htb", "le poste source dont il fait partie"),
         ("elec.ge", "le transformateur qu'il secourt"),
         ("elec.ais", "le transformateur dont il bascule les tableaux"),
         ("elec.asi", "le tableau qu'il secourt")]
# columns of a row (octopus): prefix 2, icon 2, space, id 6, name 26, space, dot, space, state 11, value 15
assert 2 + 2 + 1 + 6 + 26 + 1 + 1 + 1 + 11 + 15 == NC


def kit_tokens(lang):
    fr = lang == "fr"

    def x(f, e=None):
        if fr:
            return f
        t = e if e is not None else _tr(f)
        assert t is not None, f
        return t

    def chip(key, kind=None):
        f, e, icon, cmd, tf, te = CHIPS[key]
        comps, w = U.chip(f if fr else e, kind or CHIP_KIND.get(key, "off"), icon, CHIPC[key] * U.CW)
        return {"text": "", "extra": comps, **events(cmd, x(tf, te))}, CHIPC[key]

    def tabs(view):
        ln = Ln("mid").c(chip("oct", "on" if view == 0 else "off")).t(" ").c(chip("list", "on" if view == 1 else "off"))
        return ln.to(NC - CHIPC["refresh"]).c(chip("refresh")).done()

    def vrow(icon, ident, name, cmd, hover, cur, state=None, val=""):
        ln = Ln("hi" if cur else "mid").g(U.ICON["check" if cur else "net"], 2).g(U.ICON[icon], 2).t(" ")
        ln.t(x(ident), HX["id"], 6).t(name, HX["text"], 26).t(" ")
        if state:
            ln.g(U.DOT, 1, SCOL["red"]).t(" ").t(x(state), SCOL["red"], 11)
        else:
            ln.t("", cells=13)
        return ln.t(val.rjust(15), HX["dim"]).done(**events(cmd, x(hover)))

    pub_n, hta_n = x("⚡ Réseau public BT")[2:], x("⚡ Réseau HTA")[2:]
    leg = Ln("mid").t(" ")
    for col, f, e in (("red", "Sous tension", "Live"), ("green", "Ouvert", "Open"), ("gold", "Déclenché", "Tripped")):
        leg.g(U.DOT, 1, SCOL[col]).t(" ").t(f if fr else e, HX["dim"]).t("   ")
    leg.t("Amont" if fr else "Supply", HX["yellow"])
    return {
        "top": Ln("top").done(), "blank": Ln("mid").done(), "bot": Ln("bot").done(),
        "tabs": [tabs(0), tabs(1)],
        "c": {k: chip(k)[0] for k in CHIPS},
        "hd": {k: {"text": f if fr else e, "color": HX["yellow"]} for k, (f, e) in HEADS.items()},
        "w1": {"text": W1[0] if fr else W1[1], "color": HX["yellow"]},
        "w2": {"text": W2[0] if fr else W2[1], "color": HX["text"]},
        "home": UIC(U.ICON["home"], **events("/trigger elec.sca set 7", x("Revenir à la vue de toute l'installation"))),
        "h0": para(x("Cliquez un appareil pour le centrer : au-dessus son amont, en dessous ce qu'il alimente."), HX["dim"], "home"),
        "h1": para(x("Cliquez un appareil pour le sélectionner (brancher, nommer, régler)."), HX["dim"], "home"),
        "hint": [para(x("(" + h + ")", _tr("\n(" + h + ")").strip() if not fr else None), HX["dim"]) for _t, h in HINTS],
        "none": Ln("mid").g(U.TREE["end"], 2).t("   ").t(x("(rien en aval)"), DARK).done(),
        "more": Ln("mid").g(U.TREE["end"], 2).t("   ").t(x(f"(liste limitée à {MAXL} lignes : vue Pieuvre pour la suite)"), DARK).done(),
        "pub": [vrow("pub", "BT", pub_n, "/trigger elec.sca set 30", "Brancher le tableau sur le réseau public (TT, Icc 3 kA)", c, "SOUS TENS.", "TT · 3 kA") for c in (0, 1)],
        "hta": [vrow("hta", "HTA", hta_n, "/trigger elec.sca set 31", "Raccorder le transformateur directement au réseau HTA", c) for c in (0, 1)],
        "legend": leg.done(),
        "title": {"text": "", "extra": [UIC(U.ICON2["net"] + U.sp(4)), {"text": "SCHÉMA" if fr else "DIAGRAM", "font": U.BIG, "color": HX["yellow"]}]},
        "close": x("Fermer"),
        # pieces of the dynamic lines
        "bg": {k: BG(k) for k in ("mid", "alt", "hi", "head", "card1", "card2")},
        "end": UIC(U.sp(U.PAD) + "\n"),
        "g": {"tee": UIC(U.TREE["tee"]), "end": UIC(U.TREE["end"]), "plus": UIC(U.ICON["plus"]), "bolt": UIC(U.ICON["net"]),
              "check": UIC(U.ICON["check"]), "dot": UIC(U.DOT), "nodot": UIC(U.sp(5))},
        "gg": [{"text": "", "extra": [UIC(U.SEG_ON * n), UIC(U.SEG_OFF * (10 - n))]} for n in range(11)],
        "up": UPHEAD,
    }


F["data/elec/function/init/ui.mcfunction"] += (
    f"execute unless score #lang elec matches 1 run data modify storage elec:tok k set value {snbt(kit_tokens('fr'))}\n"
    f"execute if score #lang elec matches 1 run data modify storage elec:tok k set value {snbt(kit_tokens('en'))}\n")


def KTITLE(icon, src):
    """commands: storage elec:sch TT = [icon] + the text of src in the big letters"""
    return ["data modify storage elec:sch TT set value " + snbt({"text": "", "extra": [UIC(U.ICON2[icon] + U.sp(4)), {"text": "", "font": U.BIG, "color": HX["yellow"]}]}),
            f"data modify storage elec:sch TT.extra[1].text set from storage {src}",
            # a long title in the normal letters (bold), to stay on the screen
            "execute store result score #tl elec run data get storage elec:sch TT.extra[1].text",
            'execute if score #tl elec matches 23.. run data modify storage elec:sch TT.extra[1] merge value {font:"minecraft:default",bold:1b}']


# runtime: a line is built in P (#w = cells left), then sch/u/nl closes it into LN
def START(kind):
    return ["data modify storage elec:sch P set value []", f"data modify storage elec:sch P append from storage elec:tok k.bg.{kind}",
            f"scoreboard players set #w elec {NC}"]


def VAL(width, color):
    """f.val right-aligned in width cells"""
    return ["execute store result score #l elec run data get storage elec:sch f.val",
            f"scoreboard players set #w elec {width}", "scoreboard players operation #w elec -= #l elec", "function elec:sch/pad",
            f"scoreboard players set #w elec {width}", "data modify storage elec:sch s set from storage elec:sch f.val",
            f'data modify storage elec:sch c set value "{color}"', "function elec:sch/seg", "scoreboard players set #w elec 0"]


fn("sch/u/nl",
   "function elec:sch/pad",
   "data modify storage elec:sch P append from storage elec:tok k.end",
   'data modify storage elec:sch LN set value {text:"",font:"elec:mono"}',
   "data modify storage elec:sch LN.extra set from storage elec:sch P")
fn("sch/u/icon",
   'data modify storage elec:sch P append value {text:"",font:"elec:ui",color:"#FFFFFF",shadow_color:0}',
   "data modify storage elec:sch P[-1].text set from storage elec:sch f.ic",
   "data modify storage elec:sch P[-1].color set from storage elec:sch f.icc")
fn("sch/u/dot",
   'execute if data storage elec:sch f{st:""} run return run data modify storage elec:sch P append from storage elec:tok k.g.nodot',
   "data modify storage elec:sch P append from storage elec:tok k.g.dot",
   "data modify storage elec:sch P[-1].color set from storage elec:sch f.sc")
fn("sch/u/gauge",
   'execute if data storage elec:sch f{gn:-1} run return run data modify storage elec:sch P append value {text:"        "}',
   "function elec:sch/u/gauge2 with storage elec:sch f",
   "data modify storage elec:sch P[-1].extra[0].color set from storage elec:sch f.gc")
fn("sch/u/gauge2", "$data modify storage elec:sch P append from storage elec:tok k.gg[$(gn)]")
fn("sch/u/hdn", '$data modify storage elec:sch s set value "$(n)"')


def KHEAD(key, score):
    """section header "ALIMENTE · 3" (count: score)"""
    return [*START("head"), f"data modify storage elec:sch P append from storage elec:tok k.hd.{key}",
            f'data modify storage elec:sch P append value {{text:" · ",color:"{DARK}"}}',
            f"execute store result storage elec:sch m.n int 1 run scoreboard players get {score} elec",
            "function elec:sch/u/hdn with storage elec:sch m", f'data modify storage elec:sch c set value "{HX["dim"]}"',
            f"execute store result score #x elec run data get storage elec:tok k.hd.{key}.text",
            f"scoreboard players set #w elec {NC - 3}", "scoreboard players operation #w elec -= #x elec", "function elec:sch/seg",
            "function elec:sch/u/nl", "data modify storage elec:sch O append from storage elec:sch LN"]


# ---------------------------------------------------------------- the diagram (as the player)
# elec.spk: 0 = selection, 1 = pick mode (wire the selected device), 2 = pick mode right after placing it
fn("sch/open",
   "tag @e[type=minecraft:marker,tag=elec.comp] remove elec.sfoc",
   "tag @e[type=minecraft:marker,tag=elec.comp] remove elec.spath",
   "tag @e[type=minecraft:marker,tag=elec.comp] remove elec.sdone",
   "scoreboard players operation #sel elec = @s elec.sel",
   f"execute as {COMP}] if score @s elec.uid = #sel elec run tag @s add elec.sfoc",
   f"execute unless entity {COMP},tag=elec.sfoc] run scoreboard players set @s elec.spk 0",
   [f"scoreboard players set #sp{p} elec 0" for p in range(1, 9)],
   [f"scoreboard players set #pp{p} elec 0" for p in range(1, 9)],
   "scoreboard players set #ad elec 0",
   "data modify storage elec:sch U set value []",
   f"execute as {COMP},tag=elec.sfoc] run function elec:sch/anc",
   "scoreboard players set #mode elec 0",
   "scoreboard players operation #spk elec = @s elec.spk",
   f"execute if entity {COMP},tag=elec.sfoc] run scoreboard players set #mode elec 1",
   "execute if score #mode elec matches 1 if score @s elec.spk matches 1.. run scoreboard players set #mode elec 2",
   # the direct supply (last of the chain)
   "data modify storage elec:sch UP set value {}",
   "data modify storage elec:sch UP set from storage elec:sch U[-1]",
   "scoreboard players set #upu elec -1",
   "execute store result score #upu elec run data get storage elec:sch UP.uid",
   'data modify storage elec:sch hov set value "Clic : sélectionner cet appareil"',
   'execute if score #mode elec matches 2 run data modify storage elec:sch hov set value "Clic : brancher l\'appareil sélectionné ici"',
   # the panel: top strip, view tabs, the view, bottom strip
   "data modify storage elec:sch O set value []",
   "data modify storage elec:sch O append from storage elec:tok k.top",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   "execute if score @s elec.sview matches 1 run data modify storage elec:sch O append from storage elec:tok k.tabs[1]",
   "execute unless score @s elec.sview matches 1 run data modify storage elec:sch O append from storage elec:tok k.tabs[0]",
   "execute if score @s elec.sview matches 1 run function elec:sch/v_list",
   "execute unless score @s elec.sview matches 1 run function elec:sch/v_oct",
   "data modify storage elec:sch O append from storage elec:tok k.bot",
   'data modify storage elec:sch D set value {B:[{type:"minecraft:plain_message",width:350,contents:{text:""}}]}',
   "data modify storage elec:sch D.B[0].contents.extra set from storage elec:sch O",
   "data modify storage elec:sch D.T set from storage elec:tok k.title",
   "data modify storage elec:sch D.X set from storage elec:tok k.close",
   "function elec:sch/show with storage elec:sch D",
   "tag @e[type=minecraft:marker,tag=elec.comp] remove elec.sdone")
fn("sch/show", '$dialog show @s {type:"minecraft:notice",title:$(T),pause:false,body:$(B),action:{label:$(X)}}')
# full list: the selected device (card, chips), then one row per device, then the legend
fn("sch/v_list",
   "data modify storage elec:sch L set value []",
   "scoreboard players set #sd elec 0",
   "scoreboard players set #sl elec 0",
   "function elec:sch/tree",
   "execute if score #sl elec matches 0 run function elec:sch/r_empty",
   "execute if score #mode elec matches 0 run data modify storage elec:sch O append from storage elec:tok k.h1[]",
   "execute if score #mode elec matches 1.. run data modify storage elec:sch O append from storage elec:tok k.blank",
   f"execute if score #mode elec matches 1.. as {COMP},tag=elec.sfoc,limit=1] run function elec:sch/o/sel",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   "data modify storage elec:sch O append from storage elec:sch L[]",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   "data modify storage elec:sch O append from storage elec:tok k.legend")

# ---------------------------------------------------------------- supply path of the selected device (tags elec.spath)
APIX, COFX, TRX = "tag=elec.api,tag=!elec.spath", "tag=elec.cof,tag=!elec.spath", "tag=elec.transfo,tag=!elec.spath"
fn("sch/anc",
   "tag @s add elec.spath",
   "scoreboard players add #ad elec 1",
   "execute if score #ad elec matches 24.. run return 0",
   "execute unless entity @s[tag=elec.sfoc] run function elec:sch/o/up",
   'execute if entity @s[tag=elec.cof] if score @s elec.tr matches 0 unless score @s elec.up matches 1.. run data modify storage elec:sch U prepend value {id:"BT",cmd:""}',
   "execute if entity @s[tag=elec.in] run return run function elec:sch/a/plc with entity @s data",
   "execute if entity @s[tag=elec.pc] run return run function elec:sch/a/plc with entity @s data",
   "execute if entity @s[tag=elec.borne] run return run function elec:sch/a/cof with entity @s data",
   "execute if score @s elec.dir matches 1 run return run function elec:sch/a/cof with entity @s data",
   "execute if entity @s[tag=elec.out] run return run function elec:sch/a/plc with entity @s data",
   "execute if entity @s[tag=elec.drv] run return run function elec:sch/a/plc with entity @s data",
   "execute if entity @s[tag=elec.api] run return run function elec:sch/a/cof with entity @s data",
   "execute if entity @s[tag=elec.cof] if score @s elec.up matches 1.. run return run function elec:sch/a/up",
   "execute if entity @s[tag=elec.cof] run return run function elec:sch/a/tr with entity @s data",
   "execute if entity @s[tag=elec.cpi] run return run function elec:sch/a/tr with entity @s data",
   "execute if entity @s[tag=elec.transfo] run return run function elec:sch/a/trup with entity @s data",
   "execute if entity @s[tag=elec.hta] run return run function elec:sch/a/cell with entity @s data")
fn("sch/a/plc", f"$execute as {COMP},{APIX},scores={{elec.net=$(net)}},limit=1] run function elec:sch/anc")
fn("sch/a/cof", f"$execute as {COMP},{COFX},scores={{elec.net=$(net)}},limit=1] run function elec:sch/anc")
fn("sch/a/up", "execute store result storage elec:sch u.un int 1 run scoreboard players get @s elec.up", "function elec:sch/a/up2 with storage elec:sch u")
fn("sch/a/up2", f"$execute as {COMP},{COFX},scores={{elec.net=$(un)}},limit=1] run function elec:sch/anc")
fn("sch/a/tr", f"$execute as {COMP},{TRX},scores={{elec.net=$(tr)}},limit=1] run function elec:sch/anc")
fn("sch/a/trup",
   f"$execute if score hx$(net) elec.pw matches 1 as {COMP},tag=elec.qmdm,tag=!elec.spath,scores={{elec.tr=$(net)}},limit=1] run return run function elec:sch/anc",
   'execute if score @s elec.src matches 0 run data modify storage elec:sch U prepend value {id:"HTA",cmd:""}',
   f"$execute as {COMP},tag=elec.source,tag=!elec.spath,scores={{elec.net=$(src)}},limit=1] run function elec:sch/anc")
fn("sch/a/cell",
   "$scoreboard players set #pp$(net) elec 1",
   f"$execute as {COMP},tag=elec.im,scores={{elec.net=$(net),elec.lnk=1..8}}] run function elec:sch/a/im")
fn("sch/a/im", "execute store result storage elec:sch u.lk int 1 run scoreboard players get @s elec.lnk", "function elec:sch/a/im2 with storage elec:sch u")
fn("sch/a/im2", f"$tag @e[type=minecraft:marker,tag=elec.source,scores={{elec.net=$(lk)}}] add elec.spath",
   f"$execute as @e[type=minecraft:marker,tag=elec.source,scores={{elec.net=$(lk)}}] run function elec:sch/o/up")

# ---------------------------------------------------------------- tree
NOTDONE = "tag=!elec.sdone"
fn("sch/tree",
   # primary substations, then the MV substations and transformers left, the public LV network, the rest
   [f"execute as {COMP},tag=elec.source,{NOTDONE},scores={{elec.net={s}}}] run function elec:sch/n/ps" for s in range(1, 9)],
   f"execute as {COMP},tag=elec.source,{NOTDONE}] run function elec:sch/n/ps",
   [f"execute unless score #sp{p} elec matches 1 if entity {COMP},tag=elec.hta,scores={{elec.net={p}}}] run function elec:sch/n/poste {{p:{p}}}" for p in range(1, 9)],
   f"execute if entity {COMP},tag=elec.transfo,{NOTDONE}] run function elec:sch/r_hta",
   "scoreboard players set #pub elec 0",
   f"execute if entity {COMP},tag=elec.cof,{NOTDONE},scores={{elec.tr=0}}] run scoreboard players set #pub elec 1",
   f"execute if score #mode elec matches 2 if entity {COMP},tag=elec.sfoc,tag=elec.cof] run scoreboard players set #pub elec 1",
   "execute if score #pub elec matches 1 run function elec:sch/r_pub",
   f"execute if entity {COMP},{NOTDONE},tag=!elec.part] run function elec:sch/r_orph")
# virtual roots
fn("sch/r_hta",
   "function elec:sch/v0",
   'data modify storage elec:sch f merge value {id:"HTA",n1:"Réseau HTA (raccordement direct)",cmd:"/trigger elec.sca set 31",ic:"%s"}' % U.ICON["hta"],
   "function elec:sch/line",
   "scoreboard players add #sd elec 1",
   f"execute as {COMP},tag=elec.transfo,{NOTDONE},scores={{elec.src=0}}] run function elec:sch/n/tr",
   "scoreboard players remove #sd elec 1")
fn("sch/r_pub",
   "function elec:sch/v0",
   'data modify storage elec:sch f merge value {id:"BT",n1:"Réseau public BT (TT, Icc 3 kA)",st:"SOUS TENS.",sc:"%s",cmd:"/trigger elec.sca set 30",ic:"%s"}' % (SCOL["red"], U.ICON["pub"]),
   f"execute if entity {COMP},tag=elec.sfoc,tag=elec.cof,scores={{elec.tr=0}}] unless entity {COMP},tag=elec.sfoc,scores={{elec.up=1..}}] run data modify storage elec:sch f.col set value \"yellow\"",
   "function elec:sch/line",
   "scoreboard players add #sd elec 1",
   f"execute as {COMP},tag=elec.cof,{NOTDONE},scores={{elec.tr=0}}] unless score @s elec.up matches 1.. run function elec:sch/n/cof",
   "scoreboard players remove #sd elec 1")
fn("sch/r_orph",
   "function elec:sch/v0",
   'data modify storage elec:sch f merge value {id:"?",n1:"Non raccordé (amont absent ou hors chargement)",col:"%s",ic:"%s"}' % (SCOL["gray"], U.ICON["cross"]),
   "function elec:sch/line",
   "scoreboard players add #sd elec 1",
   f"execute as {COMP},{NOTDONE},tag=elec.cof] run function elec:sch/n/cof",
   f"execute as {COMP},{NOTDONE},tag=elec.api] run function elec:sch/n/api",
   f"execute as {COMP},{NOTDONE},tag=elec.transfo] run function elec:sch/n/tr",
   f"execute as {COMP},{NOTDONE},tag=!elec.part] run function elec:sch/n/dev",
   "scoreboard players remove #sd elec 1")
fn("sch/r_empty",
   "function elec:sch/v0",
   'data modify storage elec:sch f merge value {id:"—",n1:"Aucun appareil chargé autour de vous",col:"%s"}' % SCOL["gray"],
   "function elec:sch/line")
fn("sch/v0", "data modify storage elec:sch f set value " + snbt({"id": "", "n1": "", "st": "", "sc": SCOL["gray"], "val": "", "col": HX["id"], "cmd": "",
                                                            "ic": U.sp(10), "ik": U.sp(20), "icc": "#FFFFFF", "gn": -1, "gc": HX["green"]}))

# nodes (as the device)
fn("sch/n/ps",
   "execute if entity @s[tag=elec.sdone] run return 0",
   "function elec:sch/node",
   "scoreboard players add #sd elec 1",
   "function elec:sch/k/ps with entity @s data",
   "scoreboard players remove #sd elec 1")
fn("sch/k/ps",
   f"$execute as {COMP},tag=elec.transfo,{NOTDONE},scores={{elec.src=$(net)}}] run function elec:sch/n/tr_if with entity @s data",
   f"$execute as {COMP},tag=elec.im,scores={{elec.lnk=$(net)}}] run function elec:sch/n/poste_im")
fn("sch/n/tr_if", "$execute if score hx$(net) elec.pw matches 1 run return 0", "function elec:sch/n/tr")
fn("sch/n/poste_im", "execute store result storage elec:sch u.p int 1 run scoreboard players get @s elec.net",
   "function elec:sch/n/poste_if with storage elec:sch u")
fn("sch/n/poste_if", "$execute if score #sp$(p) elec matches 1 run return 0", "$function elec:sch/n/poste {p:$(p)}")
# MV substation (virtual line), then its cells: IM, QM, DM, CM
fn("sch/n/poste",
   "$scoreboard players set #sp$(p) elec 1",
   "function elec:sch/v0",
   '$data modify storage elec:sch f merge value {id:"HTA$(p)",n1:"Poste HTA 20 kV",ic:"%s"}' % U.ICON["hta"],
   '$execute if score hb$(p) elec.pw matches 1 run data modify storage elec:sch f merge value {st:"SOUS TENS.",sc:"%s"}' % SCOL["red"],
   '$execute unless score hb$(p) elec.pw matches 1 run data modify storage elec:sch f merge value {st:"HORS TENS.",sc:"%s"}' % SCOL["gray"],
   '$execute if score #pp$(p) elec matches 1 run data modify storage elec:sch f.col set value "yellow"',
   "function elec:sch/line",
   "scoreboard players add #sd elec 1",
   [f"$execute as {COMP},tag=elec.{c},{NOTDONE},scores={{elec.net=$(p)}}] run function elec:sch/n/cell" for c in ("im", "qm", "dm", "cm")],
   "scoreboard players remove #sd elec 1")
fn("sch/n/cell",
   "execute if entity @s[tag=elec.sdone] run return 0",
   "function elec:sch/node",
   "scoreboard players add #sd elec 1",
   "execute if entity @s[tag=elec.qmdm] run function elec:sch/k/qd with entity @s data",
   "execute if entity @s[tag=elec.im] if score @s elec.lnk matches 11..18 run function elec:sch/k/im",
   "scoreboard players remove #sd elec 1")
fn("sch/k/qd", f"$execute as {COMP},tag=elec.transfo,{NOTDONE},scores={{elec.net=$(tr)}}] run function elec:sch/n/tr")
fn("sch/k/im", "execute store result storage elec:sch u.p int 1 run scoreboard players get @s elec.lnk",
   "execute store result score #x elec run data get storage elec:sch u.p", "scoreboard players remove #x elec 10",
   "execute store result storage elec:sch u.p int 1 run scoreboard players get #x elec",
   "function elec:sch/n/poste_if with storage elec:sch u")
fn("sch/n/tr",
   "execute if entity @s[tag=elec.sdone] run return 0",
   "function elec:sch/node",
   "scoreboard players add #sd elec 1",
   "function elec:sch/k/tr with entity @s data",
   "scoreboard players remove #sd elec 1")
fn("sch/k/tr",
   f"$execute as {COMP},tag=elec.cof,{NOTDONE},scores={{elec.tr=$(net)}}] unless score @s elec.up matches 1.. run function elec:sch/n/cof",
   f"$execute as {COMP},tag=elec.cpi,{NOTDONE},scores={{elec.tr=$(net)}}] run function elec:sch/n/dev")
fn("sch/n/cof",
   "execute if entity @s[tag=elec.sdone] run return 0",
   "function elec:sch/node",
   "scoreboard players add #sd elec 1",
   "function elec:sch/k/cof with entity @s data",
   "scoreboard players remove #sd elec 1")
fn("sch/k/cof",
   f"$execute as {COMP},tag=elec.cof,{NOTDONE},scores={{elec.up=$(net)}}] run function elec:sch/n/cof",
   f"$execute as {COMP},tag=elec.api,{NOTDONE},scores={{elec.net=$(net)}}] run function elec:sch/n/api",
   f"$execute as {COMP},tag=elec.borne,{NOTDONE},scores={{elec.net=$(net)}}] run function elec:sch/n/dev",
   f"$execute as {COMP},{NOTDONE},scores={{elec.net=$(net),elec.dir=1}}] run function elec:sch/n/dev")
fn("sch/n/api",
   "execute if entity @s[tag=elec.sdone] run return 0",
   "function elec:sch/node",
   "scoreboard players add #sd elec 1",
   "function elec:sch/k/api with entity @s data",
   "scoreboard players remove #sd elec 1")
fn("sch/k/api",
   f"$execute as {COMP},tag=elec.pc,{NOTDONE},scores={{elec.net=$(net)}}] run function elec:sch/n/dev",
   [f"$execute as {COMP},tag=elec.in,{NOTDONE},scores={{elec.net=$(net),elec.ch={c}}}] run function elec:sch/n/dev" for c in range(NIO)],
   [f"$execute as {COMP},tag=elec.{k},{NOTDONE},scores={{elec.net=$(net),elec.ch={c}}}] unless score @s elec.dir matches 1 run function elec:sch/n/dev"
    for c in range(NIO) for k in ("drv", "out")])
fn("sch/n/dev",
   "execute if entity @s[tag=elec.sdone] run return 0",
   "execute if entity @s[tag=elec.source] run return run function elec:sch/n/ps",
   "execute if entity @s[tag=elec.hta] run return run function elec:sch/n/cell",
   "function elec:sch/node")
fn("sch/node",
   "tag @s add elec.sdone",
   f"execute if score #sl elec matches {MAXL}.. run return 0",
   "function elec:sch/desc",
   'execute if entity @s[tag=elec.spath] run data modify storage elec:sch f.col set value "yellow"',
   'execute if entity @s[tag=elec.sfoc] run data modify storage elec:sch f merge value {col:"aqua",mk:1b}',
   "function elec:sch/line")

# ---------------------------------------------------------------- description of a device (as the device) -> storage f
SHORT = {"api": "Automate", "pc": "Poste de programmation", "bpv": "BP vert", "bpr": "BP rouge", "au": "Arrêt d'urgence",
         "com": "Commutateur", "cap": "Capteur", "mee": "Module d'entrée", "vv": "Voyant vert", "vr": "Voyant rouge",
         "vo": "Voyant orange", "lampe": "Luminaire", "moteur": "Moteur 1,5 kW", "conv": "Convoyeur", "mse": "Relais redstone",
         "radiateur": "Radiateur 2 kW", "borne": "Borne de recharge 22 kW", "source": "Poste source 63/20 kV",
         "cpi": "Contrôleur d'isolement", "dmot": "Départ-moteur", "etoile": "Démarreur étoile-triangle",
         "progressif": "Démarreur progressif", "variateur": "Variateur de vitesse", "im": "Interrupteur arrivée",
         "qm": "Interrupteur-fusibles", "dm": "Disjoncteur HTA", "cm": "Mesure de tension", "acr": "Pupitre de téléconduite",
         "sht": "Sectionneur HTB", "dht": "Disjoncteur HTB", "tht": "Transfo HTB/HTA 36 MVA", "rch": "Régleur en charge",
         "jdb": "Jeu de barres 20 kV", "bcd": "Condensateurs 3 × 3 Mvar", "ge": "Groupe électrogène",
         "ais": "Inverseur de sources", "asi": "Onduleur (ASI)", "gfroid": "Groupe froid 100 kVA", "cta": "CTA 25 kVA",
         "irm": "IRM 80 kVA", "scanner": "Scanner 60 kVA", "sterilo": "Stérilisateur 45 kVA", "four": "Four mixte 40 kVA",
         "baie": "Baie informatique 8 kVA", "ascenseur": "Ascenseur 18 kVA",
         "baie_sto": "Baie de stockage 5 kVA", "baie_res": "Baie réseau 3 kVA"}
assert set(SHORT) | {"coffret", "tgbt", "armoire", "transfo"} == set(TYPES), set(TYPES) ^ set(SHORT)
def ICONS_OF(t):
    """icon (2 cells), icon of the card (4 cells), tint of a type of device"""
    n = U.TYPE_ICON[t]
    return {"ic": U.ICON[n], "ik": U.sp(3) + U.ICON2[n], "icc": U.TINT.get(t, "#FFFFFF")}


assert set(TYPES) <= set(U.TYPE_ICON), set(TYPES) - set(U.TYPE_ICON)
IDS = [("elec.source", "PS$(net)"), ("elec.transfo", "TR$(net)"), ("elec.cof", "R$(net)"), ("elec.api", "API$(net)")]
fn("sch/desc",
   "function elec:sch/v0",
   "execute store result storage elec:sch f.uid int 1 run scoreboard players get @s elec.uid",
   "function elec:sch/cmd with storage elec:sch f",
   # id
   "function elec:sch/id with entity @s data",
   # type, name
   [f'execute if entity @s[tag=elec.{t}] run data modify storage elec:sch f merge value ' + snbt(dict(({"ty": SHORT[t]} if t in SHORT else {}), **ICONS_OF(t)))
    for t in sorted(TYPES)],
   "execute if entity @s[tag=elec.cof] run function elec:sch/ty_cof",
   "execute if entity @s[tag=elec.transfo] run function elec:sch/ty_tr",
   "data modify storage elec:sch f.n1 set from storage elec:sch f.ty",
   "execute if data entity @s data.name run data modify storage elec:sch f.n2 set from storage elec:sch f.ty",
   "execute if data entity @s data.name run data modify storage elec:sch f.n1 set string entity @s data.name",
   # state, value
   "function elec:sch/st")
fn("sch/cmd", '$data modify storage elec:sch f.cmd set value "/trigger elec.sch set $(uid)"')
fn("sch/id",
   [f'$execute if entity @s[tag={t}] run return run data modify storage elec:sch f.id set value "{i}"' for t, i in IDS],
   '$execute if entity @s[tag=elec.in] run return run data modify storage elec:sch f.id set value "I$(c1)"',
   'execute if score @s elec.dir matches 1 run return run data modify storage elec:sch f.id set value "•"',
   '$execute if entity @s[tag=elec.out] run return run data modify storage elec:sch f.id set value "Q$(c1)"',
   '$execute if entity @s[tag=elec.drv] run return run data modify storage elec:sch f.id set value "Q$(c1)"',
   [f'execute if entity @s[tag=elec.{t}] run return run data modify storage elec:sch f.id set value "{t.upper()}"' for t in ("im", "qm", "dm", "cm", "pc", "cpi", "acr")],
   'data modify storage elec:sch f.id set value "•"')
fn("sch/ty_cof",
   'data modify storage elec:sch u set value {c:"C"}',
   'execute if score @s elec.crb matches 1 run data modify storage elec:sch u.c set value "B"',
   'execute if score @s elec.crb matches 3 run data modify storage elec:sch u.c set value "D"',
   "execute store result storage elec:sch u.cal int 1 run scoreboard players get @s elec.cal",
   "execute if entity @s[tag=elec.coffret] run function elec:sch/ty_mod with storage elec:sch u",
   "execute if entity @s[tag=elec.tgbt] run function elec:sch/ty_tg with storage elec:sch u",
   "execute if entity @s[tag=elec.armoire] run function elec:sch/ty_arm with storage elec:sch u")
fn("sch/ty_mod", '$data modify storage elec:sch f.ty set value "Coffret $(cal) A $(c)"')
fn("sch/ty_tg", '$data modify storage elec:sch f.ty set value "TGBT $(cal) A"')
fn("sch/ty_arm", '$data modify storage elec:sch f.ty set value "Armoire $(cal) A"')
fn("sch/ty_tr",
   'data modify storage elec:sch u set value {s:"TT"}',
   'execute if score @s elec.slt matches 1 run data modify storage elec:sch u.s set value "TN-C"',
   'execute if score @s elec.slt matches 2 run data modify storage elec:sch u.s set value "TN-S"',
   'execute if score @s elec.slt matches 4 run data modify storage elec:sch u.s set value "IT"',
   "execute store result storage elec:sch u.kva int 1 run scoreboard players get @s elec.kva",
   "function elec:sch/ty_tr2 with storage elec:sch u")
fn("sch/ty_tr2", '$data modify storage elec:sch f.ty set value "Transfo $(kva) kVA $(s)"')


def ST(text, color):
    return f'data modify storage elec:sch f merge value {{st:"{text}",sc:"{SCOL[color]}"}}'


fn("sch/st",
   "execute if entity @s[tag=elec.cof] run return run function elec:sch/st_cof with entity @s data",
   "execute if entity @s[tag=elec.transfo] run return run function elec:sch/st_tr with entity @s data",
   "execute if entity @s[tag=elec.source] run return run function elec:sch/st_ps",
   "execute if entity @s[tag=elec.hta] run return run function elec:sch/st_cell with entity @s data",
   "execute if entity @s[tag=elec.api] run return run function elec:sch/st_api",
   "execute if entity @s[tag=elec.cpi] run return run function elec:sch/st_cpi",
   "execute if entity @s[tag=elec.pc] run return 0",
   "execute if entity @s[tag=elec.acr] run return 0",
   "execute if entity @s[tag=elec.borne] run return run function elec:sch/st_borne",
   "function elec:dev/pwr with entity @s data",
   "execute if entity @s[tag=elec.in] run return run function elec:sch/st_in",
   "function elec:sch/st_out")
fn("sch/st_cof",
   "$execute store result score #x elec run scoreboard players get n$(net) elec.pw",
   "execute if score @s elec.st matches 1 if score #x elec matches 1 run " + ST("FERMÉ", "red"),
   "execute if score @s elec.st matches 1 unless score #x elec matches 1 run " + ST("SANS TENS.", "gray"),
   "execute if score @s elec.st matches 0 run " + ST("OUVERT", "green"),
   "execute if score @s elec.st matches 0 if score @s elec.lock matches 1.. run " + ST("CONSIGNÉ", "yellow"),
   "execute if score @s elec.st matches 2 run " + ST("DÉCLENCHÉ", "gold"),
   "execute if score @s elec.st matches 3 run " + ST("HS", "dark_red"),
   "execute if score @s elec.cal matches 1.. run function elec:sch/u/gcof",
   "execute unless score @s elec.amp matches 1.. run return 0",
   "scoreboard players operation #x elec = @s elec.amp",
   "scoreboard players operation #x elec /= #10 elec",
   "execute store result storage elec:sch u.a int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.amp",
   "scoreboard players operation #x elec %= #10 elec",
   "execute store result storage elec:sch u.b int 1 run scoreboard players get #x elec",
   "function elec:sch/v_amp with storage elec:sch u")
fn("sch/u/gcof", "scoreboard players operation #g elec = @s elec.amp", "scoreboard players operation #g elec /= @s elec.cal", "function elec:sch/u/gset")
fn("sch/u/gset",
   "execute if score #g elec matches ..-1 run scoreboard players set #g elec 0",
   "execute if score #g elec matches 11.. run scoreboard players set #g elec 10",
   "execute store result storage elec:sch f.gn int 1 run scoreboard players get #g elec",
   f'execute if score #g elec matches 7..9 run data modify storage elec:sch f.gc set value "{HX["gold"]}"',
   f'execute if score #g elec matches 10 run data modify storage elec:sch f.gc set value "{HX["red"]}"')
fn("sch/v_amp", '$data modify storage elec:sch f.val set value "$(a),$(b) A"')
fn("sch/st_tr",
   "$execute store result score #x elec run scoreboard players get t$(net) elec.pw",
   "execute if score @s elec.st matches 1 if score #x elec matches 1 run " + ST("EN SERVICE", "red"),
   "execute if score @s elec.st matches 1 unless score #x elec matches 1 run " + ST("HORS TENS.", "gray"),
   "execute if score @s elec.st matches 0 run " + ST("OUVERT", "green"),
   "execute if score @s elec.st matches 2 run " + ST("DÉCLENCHÉ", "gold"),
   "execute if score @s elec.st matches 3 run " + ST("FUS. FONDUS", "gold"),
   "scoreboard players operation #g elec = @s elec.pct",
   "scoreboard players operation #g elec /= #10 elec",
   "function elec:sch/u/gset",
   "execute unless score @s elec.pct matches 1.. run return 0",
   "execute store result storage elec:sch u.p int 1 run scoreboard players get @s elec.pct",
   "function elec:sch/v_pct with storage elec:sch u")
fn("sch/v_pct", '$data modify storage elec:sch f.val set value "$(p) %"')
fn("sch/st_ps",
   "execute if score @s elec.st matches 1 run " + ST("EN SERVICE", "red"),
   "execute if score @s elec.st matches 0 run " + ST("OUVERT", "green"),
   "execute if score @s elec.st matches 2 run " + ST("DÉCLENCHÉ", "gold"))
fn("sch/st_cell",
   "execute if entity @s[tag=elec.cm] run return run function elec:sch/st_cm with entity @s data",
   "execute if score @s elec.st matches 1 run " + ST("FERMÉ", "red"),
   "execute if score @s elec.st matches 0 run " + ST("OUVERT", "green"),
   "execute if entity @s[tag=elec.qm] if score @s elec.st matches 2.. run " + ST("FUS. FONDUS", "gold"),
   "execute if entity @s[tag=elec.dm] if score @s elec.st matches 2.. run " + ST("DÉCLENCHÉ", "gold"),
   "execute if score @s elec.gnd matches 1 run " + ST("À LA TERRE", "yellow"))
fn("sch/st_cm",
   "$execute if score hb$(net) elec.pw matches 1 run " + ST("SOUS TENS.", "red"),
   "$execute unless score hb$(net) elec.pw matches 1 run " + ST("HORS TENS.", "gray"))
fn("sch/st_api",
   "function elec:dev/pwr with entity @s data",
   "execute if score @s elec.pwr matches 0 run return run " + ST("HORS TENS.", "gray"),
   "execute if score @s elec.run matches 1 run return run " + ST("RUN", "green"),
   ST("STOP", "gold"))
fn("sch/st_cpi",
   "execute if score @s elec.sig matches 1 run return run " + ST("ALARME", "gold"),
   ST("SURVEILLE", "green"))
fn("sch/st_borne",
   "function elec:dev/pwr with entity @s data",
   "execute if score @s elec.pwr matches 0 run return run " + ST("HORS TENS.", "gray"),
   "execute if score @s elec.st matches 1 run return run " + ST("EN CHARGE", "red"),
   ST("LIBRE", "gray"))
fn("sch/st_in",
   "execute if score @s elec.pwr matches 0 run return run " + ST("HORS TENS.", "gray"),
   "execute if score @s elec.sig matches 1 run return run " + ST("1", "green"),
   ST("0", "dark_gray"))
fn("sch/st_out",
   "execute if score @s elec.sig matches 1 run return run " + ST("MARCHE", "red"),
   ST("ARRÊT", "gray"))

# ---------------------------------------------------------------- octopus view (default)
# A breadcrumb of the supply chain (clickable), the selected device in a card (icon, name, state, value, load
# gauge), its chips (wire, name, settings, terminal, up), then its tentacles: one row per device it feeds or
# controls (clickable: centre on it), and "+" rows to attach a compatible device nearby in one click. In pick mode,
# rows "⚡" list the devices it can be wired to (✔ = its present supply), with the public LV / MV networks.
def ocell(src, width, color=None, color_from=None, ell=False):
    """segment of the storage path src, cut (with "…" if ell) and padded to width cells (appended to P)"""
    return ['data modify storage elec:sch s set value ""',
            f"data modify storage elec:sch s set from storage elec:sch {src}",
            f'data modify storage elec:sch c set value "{color}"' if color else f"data modify storage elec:sch c set from storage elec:sch {color_from}",
            f"scoreboard players set #w elec {width}", "function elec:sch/o/fit" if ell else "function elec:sch/seg", "function elec:sch/pad"]


# s in #w characters at most: cut to #w - 1 and "…" when longer (no space before the "…")
fn("sch/o/fit",
   "execute store result score #nl elec run data get storage elec:sch s",
   "execute if score #nl elec <= #w elec run return run function elec:sch/seg",
   "scoreboard players remove #w elec 1",
   "execute store result storage elec:sch m.r int 1 run scoreboard players get #w elec",
   "scoreboard players remove #w elec 1",
   "execute store result storage elec:sch m.k int 1 run scoreboard players get #w elec",
   "function elec:sch/o/fit2 with storage elec:sch m",
   # last character kept a space: one less (setting t to " " fails when it is one already)
   'execute store success score #el elec run data modify storage elec:sch t set value " "',
   "execute if score #el elec matches 1 run scoreboard players add #w elec 1",
   "function elec:sch/seg",
   f'data modify storage elec:sch P append value {{text:"…",color:"{DARK}"}}',
   "scoreboard players set #w elec 1",
   "execute if score #el elec matches 1 run scoreboard players set #w elec 0")
fn("sch/o/fit2", "$data modify storage elec:sch t set string storage elec:sch s $(k) $(r)")

fn("sch/v_oct",
   "data modify storage elec:sch KR set value []",
   "data modify storage elec:sch CR set value []",
   "scoreboard players set #nk elec 0",
   "scoreboard players set #nc elec 0",
   "execute if score #mode elec matches 0 run function elec:sch/o/root",
   f"execute if score #mode elec matches 1.. as {COMP},tag=elec.sfoc,limit=1] run function elec:sch/o/focus",
   # sections
   "execute if score #mode elec matches 2 run function elec:sch/o/s_pick",
   "execute if score #mode elec matches 2 run data modify storage elec:sch O append from storage elec:tok k.blank",
   "execute if score #mode elec matches 0 run function elec:sch/o/s_roots",
   "execute if score #mode elec matches 1.. run function elec:sch/o/s_kids",
   "execute if score #mode elec matches 1 if score #nc elec matches 1.. run function elec:sch/o/s_cand")
fn("sch/o/s_kids", KHEAD("kids", "#nk"), "function elec:sch/o/s_rows")
fn("sch/o/s_roots", KHEAD("roots", "#nk"), "function elec:sch/o/s_rows")
fn("sch/o/s_rows",
   "execute if score #nk elec matches 0 run return run data modify storage elec:sch O append from storage elec:tok k.none",
   "data modify storage elec:sch KR[-1].extra[1] set from storage elec:tok k.g.end",
   "data modify storage elec:sch O append from storage elec:sch KR[]")
fn("sch/o/s_cand", "data modify storage elec:sch O append from storage elec:tok k.blank", KHEAD("cand", "#nc"),
   "data modify storage elec:sch O append from storage elec:sch CR[]")
fn("sch/o/s_pick",
   # the public LV network for a board, the MV network for a transformer (✔ when it is the present supply)
   f"execute if entity {COMP},tag=elec.sfoc,tag=elec.cof] run function elec:sch/o/v_pub",
   f"execute if entity {COMP},tag=elec.sfoc,tag=elec.transfo] run function elec:sch/o/v_hta",
   KHEAD("pick", "#nc"),
   "data modify storage elec:sch O append from storage elec:sch CR[]")
fn("sch/o/v_pub",
   "scoreboard players add #nc elec 1",
   "scoreboard players set #x elec 0",
   f"execute if entity {COMP},tag=elec.sfoc,tag=elec.cof,scores={{elec.tr=0}}] unless entity {COMP},tag=elec.sfoc,scores={{elec.up=1..}}] run scoreboard players set #x elec 1",
   "execute if score #x elec matches 0 run data modify storage elec:sch CR append from storage elec:tok k.pub[0]",
   "execute if score #x elec matches 1 run data modify storage elec:sch CR append from storage elec:tok k.pub[1]")
fn("sch/o/v_hta",
   "scoreboard players add #nc elec 1",
   f"execute if entity {COMP},tag=elec.sfoc,tag=elec.transfo,scores={{elec.src=0}}] run return run data modify storage elec:sch CR append from storage elec:tok k.hta[1]",
   "data modify storage elec:sch CR append from storage elec:tok k.hta[0]")
# an ancestor (as it): prepended to the chain U
fn("sch/o/up",
   "function elec:sch/desc",
   'data modify storage elec:sch U prepend value {id:"",cmd:""}',
   "data modify storage elec:sch U[0].id set from storage elec:sch f.id",
   "data modify storage elec:sch U[0].cmd set from storage elec:sch f.cmd",
   "data modify storage elec:sch U[0].uid set from storage elec:sch f.uid")
# breadcrumb "⌂ › PS1 › TR1 › R1 › R2", wrapped at the end of the line
fn("sch/o/crumb",
   *START("mid"),
   "data modify storage elec:sch P append from storage elec:tok k.home",
   "scoreboard players remove #w elec 2",
   "function elec:sch/o/cr1",
   "data modify storage elec:sch U set value [{id:\"\",cmd:\"\"}]",
   "data modify storage elec:sch U[0].id set from storage elec:sch fid",
   "function elec:sch/o/cr1",
   "data modify storage elec:sch P[-1].color set value \"#FFFFFF\"",
   "function elec:sch/u/nl",
   "data modify storage elec:sch O append from storage elec:sch LN")
fn("sch/o/cr1",
   "execute unless data storage elec:sch U[0] run return 0",
   "execute store result score #l elec run data get storage elec:sch U[0].id",
   "scoreboard players add #l elec 3",
   "execute if score #l elec > #w elec run function elec:sch/o/crbr",
   f'data modify storage elec:sch P append value {{text:" › ",color:"{DARK}"}}',
   f'data modify storage elec:sch P append value {{text:"",color:"{HX["yellow"]}"}}',
   "data modify storage elec:sch P[-1].text set from storage elec:sch U[0].id",
   "data modify storage elec:sch e set from storage elec:sch U[0]",
   'execute unless data storage elec:sch e{cmd:""} run function elec:sch/o/chclick with storage elec:sch e',
   "scoreboard players operation #w elec -= #l elec",
   "data remove storage elec:sch U[0]",
   "function elec:sch/o/cr1")
fn("sch/o/chclick",
   '$data modify storage elec:sch P[-1] merge value {click_event:{action:"run_command",command:"$(cmd)"},hover_event:{action:"show_text",value:""}}',
   "data modify storage elec:sch P[-1].hover_event.value set from storage elec:sch hov")
fn("sch/o/crbr", "function elec:sch/u/nl", "data modify storage elec:sch O append from storage elec:sch LN", *START("mid"),
   'data modify storage elec:sch P append value {text:"  "}', "scoreboard players remove #w elec 2")
# the card of a device (storage f): 2 lines
fn("sch/o/card",
   *START("card1"),
   'data modify storage elec:sch P append value {text:"     "}',
   ocell("f.id", 6, HX["id"]),
   ocell("f.n1", 37, "#FFFFFF", ell=True),
   "function elec:sch/u/dot",
   'data modify storage elec:sch P append value {text:" "}',
   ocell("f.st", 11, color_from="f.sc"),
   "scoreboard players set #w elec 5",
   "function elec:sch/u/nl",
   "data modify storage elec:sch O append from storage elec:sch LN",
   *START("card2"),
   'data modify storage elec:sch P append value {text:"",font:"elec:ui",color:"#FFFFFF",shadow_color:0}',
   "data modify storage elec:sch P[-1].text set from storage elec:sch f.ik",
   'data modify storage elec:sch P append value {text:" "}',
   ocell("f.n2", 29, HX["dim"], ell=True),
   VAL(10, HX["text"]),
   'data modify storage elec:sch P append value {text:"  "}',
   "function elec:sch/u/gauge",
   "scoreboard players set #w elec 12",
   "function elec:sch/u/nl",
   "data modify storage elec:sch O append from storage elec:sch LN")
# no selection: the whole installation in the card, its roots as tentacles
fn("sch/o/root",
   "data modify storage elec:sch O append from storage elec:tok k.h0[]",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   "function elec:sch/v0",
   f'data modify storage elec:sch f merge value {{n1:"L\'installation",ik:"{U.sp(3) + U.ICON2["home"]}"}}',
   "function elec:sch/o/card",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   f"execute as {COMP},tag=elec.source] run function elec:sch/o/kid",
   f"execute as {COMP},tag=elec.transfo,scores={{elec.src=0}}] run function elec:sch/o/kid_tr with entity @s data",
   f"execute as {COMP},tag=elec.cof,scores={{elec.tr=0}}] unless score @s elec.up matches 1.. run function elec:sch/o/kid",
   f"execute as {COMP},tag=elec.im,scores={{elec.lnk=..0}}] run function elec:sch/o/kid")
# the selected device (as it), both views: card, then its chips (selection) or what to click (pick mode)
fn("sch/o/sel",
   "function elec:sch/desc",
   "data modify storage elec:sch fid set from storage elec:sch f.id",
   "function elec:sch/o/card",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   "execute if score #mode elec matches 1 run function elec:sch/o/chips",
   "execute if score #mode elec matches 2 run function elec:sch/o/pickhead")
fn("sch/o/chips",
   *START("mid"),
   f"execute {WIRABLE} run function elec:sch/o/c_wire",
   "function elec:sch/o/c_name",
   f"execute {SETTABLE} run function elec:sch/o/c_set",
   "execute if entity @s[tag=elec.in] run function elec:sch/o/c_ch",
   "execute if entity @s[tag=elec.out] unless score @s elec.dir matches 1 run function elec:sch/o/c_ch",
   "execute if entity @s[tag=elec.drv] unless score @s elec.dir matches 1 run function elec:sch/o/c_ch",
   "execute if data storage elec:sch UP.uid run function elec:sch/o/c_up with storage elec:sch UP",
   "function elec:sch/u/nl",
   "data modify storage elec:sch O append from storage elec:sch LN")
for _k in CHIPS:
    fn(f"sch/o/c_{_k}", f"data modify storage elec:sch P append from storage elec:tok k.c.{_k}",
       'data modify storage elec:sch P append value {text:" "}', f"scoreboard players remove #w elec {CHIPC[_k] + 1}")
# "▲ R1": up to the supply (its id in 6 cells)
fn("sch/o/c_up",
   "data modify storage elec:sch P append from storage elec:tok k.up",
   '$data modify storage elec:sch P[-1] merge value {click_event:{action:"run_command",command:"/trigger elec.sch set $(uid)"},'
   'hover_event:{action:"show_text",value:"Remonter à ce qui l\'alimente"}}',
   "data modify storage elec:sch K set from storage elec:sch P[-1]",
   'data modify storage elec:sch K merge value {text:"",color:"#ECEEF3",font:"elec:mono"}',
   "data remove storage elec:sch K.shadow_color",
   "data modify storage elec:sch K.text set from storage elec:sch UP.id",
   "data modify storage elec:sch P append from storage elec:sch K",
   "execute store result score #l elec run data get storage elec:sch K.text",
   "scoreboard players set #x elec 6",
   "scoreboard players operation #x elec -= #l elec",
   "execute store result storage elec:sch m.k int 1 run scoreboard players get #x elec",
   "function elec:sch/pad2 with storage elec:sch m",
   f"scoreboard players remove #w elec {UPW}")
# pick mode: "⚡ BRANCHER R2 : cliquez ce qui l'alimente", the hint for its kind, then Cancel / Leave it so
fn("sch/o/pickhead",
   *START("mid"),
   "data modify storage elec:sch P append from storage elec:tok k.g.bolt",
   'data modify storage elec:sch P append value {text:" "}',
   "data modify storage elec:sch P append from storage elec:tok k.w1",
   'data modify storage elec:sch P append value {text:" "}',
   "scoreboard players set #w elec 6",
   "data modify storage elec:sch s set from storage elec:sch fid",
   'data modify storage elec:sch c set value "#7FE8FF"',
   "function elec:sch/seg",
   "scoreboard players operation #x elec = #w elec",
   "data modify storage elec:sch P append from storage elec:tok k.w2",
   f"scoreboard players set #w elec {NC - (2 + 1 + 1 + 6)}",
   "scoreboard players operation #w elec += #x elec",
   "execute store result score #x elec run data get storage elec:tok k.w1.text",
   "scoreboard players operation #w elec -= #x elec",
   "execute store result score #x elec run data get storage elec:tok k.w2.text",
   "scoreboard players operation #w elec -= #x elec",
   "function elec:sch/u/nl",
   "data modify storage elec:sch O append from storage elec:sch LN",
   [f"execute if entity @s[tag={t}] run return run function elec:sch/o/pk{i}" for i, (t, _h) in enumerate(HINTS)],
   "function elec:sch/o/pkend")
for _i in range(len(HINTS)):
    fn(f"sch/o/pk{_i}", f"data modify storage elec:sch O append from storage elec:tok k.hint[{_i}][]", "function elec:sch/o/pkend")
fn("sch/o/pkend",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   *START("mid"),
   "execute if score #spk elec matches 1 run function elec:sch/o/c_cancel",
   "execute if score #spk elec matches 2 run function elec:sch/o/c_keep",
   "execute if score #spk elec matches 2 run function elec:sch/o/c_name",
   "function elec:sch/u/nl",
   "data modify storage elec:sch O append from storage elec:sch LN")
fn("sch/o/focus",
   "function elec:sch/o/crumb_as",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   "function elec:sch/o/sel",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   "execute if entity @s[tag=elec.source] run function elec:sch/o/k_ps with entity @s data",
   "execute if entity @s[tag=elec.im] run function elec:sch/o/k_im with entity @s data",
   "execute if entity @s[tag=elec.qmdm] run function elec:sch/o/k_qd with entity @s data",
   "execute if entity @s[tag=elec.transfo] run function elec:sch/o/k_tr with entity @s data",
   "execute if entity @s[tag=elec.cof] run function elec:sch/o/k_cof with entity @s data",
   "execute if entity @s[tag=elec.api] run function elec:sch/o/k_api with entity @s data",
   # what kind of device it is (#fk: as a supply, #ck: as a load)
   "scoreboard players set #fk elec 0",
   "execute if entity @s[tag=elec.source] run scoreboard players set #fk elec 1",
   "execute if entity @s[tag=elec.transfo] run scoreboard players set #fk elec 2",
   "execute if entity @s[tag=elec.cof] run scoreboard players set #fk elec 3",
   "execute if entity @s[tag=elec.api] run scoreboard players set #fk elec 4",
   "scoreboard players set #ck elec 0",
   "execute if entity @s[tag=elec.cof] run scoreboard players set #ck elec 1",
   "execute if entity @s[tag=elec.api] run scoreboard players set #ck elec 2",
   "execute if entity @s[tag=elec.pc] run scoreboard players set #ck elec 3",
   "execute if entity @s[tag=elec.in] run scoreboard players set #ck elec 4",
   "execute if entity @s[tag=elec.out,tag=elec.v24] run scoreboard players set #ck elec 4",
   "execute if entity @s[tag=elec.out,tag=!elec.v24] run scoreboard players set #ck elec 5",
   "execute if entity @s[tag=elec.drv] run scoreboard players set #ck elec 5",
   "execute if entity @s[tag=elec.borne] run scoreboard players set #ck elec 6",
   "execute if entity @s[tag=elec.transfo] run scoreboard players set #ck elec 7",
   "execute if entity @s[tag=elec.cpi] run scoreboard players set #ck elec 8",
   f"execute if score #mode elec matches 1 as {COMP},distance=..48,tag=!elec.sfoc,tag=!elec.spath,tag=!elec.sdone,sort=nearest] run function elec:sch/o/cand",
   f"execute if score #mode elec matches 2 as {COMP},distance=..48,tag=!elec.sfoc,tag=!elec.sdone,sort=nearest] run function elec:sch/o/pcand")
# breadcrumb: the id of the selected device first (as it)
fn("sch/o/crumb_as", "function elec:sch/desc", "data modify storage elec:sch fid set from storage elec:sch f.id", "function elec:sch/o/crumb")
# tentacles of each kind of supply (as it, macro: its data)
fn("sch/o/k_ps",
   f"$execute as {COMP},tag=elec.transfo,scores={{elec.src=$(net)}}] run function elec:sch/o/kid_tr with entity @s data",
   f"$execute as {COMP},tag=elec.im,scores={{elec.lnk=$(net)}}] run function elec:sch/o/kid")
fn("sch/o/k_im", f"$execute as {COMP},tag=elec.hta,tag=!elec.sfoc,scores={{elec.net=$(net)}}] run function elec:sch/o/kid")
fn("sch/o/k_qd", f"$execute as {COMP},tag=elec.transfo,scores={{elec.net=$(tr)}}] run function elec:sch/o/kid")
fn("sch/o/k_tr",
   f"$execute as {COMP},tag=elec.cof,scores={{elec.tr=$(net)}}] unless score @s elec.up matches 1.. run function elec:sch/o/kid",
   f"$execute as {COMP},tag=elec.cpi,scores={{elec.tr=$(net)}}] run function elec:sch/o/kid")
fn("sch/o/k_cof",
   f"$execute as {COMP},tag=elec.cof,scores={{elec.up=$(net)}}] run function elec:sch/o/kid",
   f"$execute as {COMP},tag=elec.api,scores={{elec.net=$(net)}}] run function elec:sch/o/kid",
   f"$execute as {COMP},tag=elec.borne,scores={{elec.net=$(net)}}] run function elec:sch/o/kid",
   f"$execute as {COMP},tag=!elec.cof,scores={{elec.net=$(net),elec.dir=1}}] run function elec:sch/o/kid")
fn("sch/o/k_api",
   f"$execute as {COMP},tag=elec.pc,scores={{elec.net=$(net)}}] run function elec:sch/o/kid",
   [f"$execute as {COMP},tag=elec.in,scores={{elec.net=$(net),elec.ch={c}}}] run function elec:sch/o/kid" for c in range(NIO)],
   [f"$execute as {COMP},tag=elec.{k},scores={{elec.net=$(net),elec.ch={c}}}] unless score @s elec.dir matches 1 run function elec:sch/o/kid"
    for c in range(NIO) for k in ("out", "drv")])
fn("sch/o/kid_tr", "$execute if score hx$(net) elec.pw matches 1 run return 0", "function elec:sch/o/kid")
# one row of the panel for a device (storage f; storage bk = background, pre = prefix glyph) -> LN
fn("sch/o/row",
   "data modify storage elec:sch P set value []",
   "data modify storage elec:sch P append from storage elec:sch bk",
   "data modify storage elec:sch P append from storage elec:sch pre",
   "function elec:sch/u/icon",
   'data modify storage elec:sch P append value {text:" "}',
   ocell("f.id", 6, HX["id"]),
   ocell("f.n1", 26, HX["text"], ell=True),
   'data modify storage elec:sch P append value {text:" "}',
   "function elec:sch/u/dot",
   'data modify storage elec:sch P append value {text:" "}',
   ocell("f.st", 11, color_from="f.sc"),
   VAL(15, HX["dim"]),
   "function elec:sch/u/nl")
# one tentacle (as the device): a row, zebra, clickable (centre on it)
fn("sch/o/kid",
   "execute if entity @s[tag=elec.sdone] run return 0",
   "tag @s add elec.sdone",
   f"execute if score #nk elec matches {MAXK}.. run return 0",
   "function elec:sch/desc",
   "scoreboard players add #nk elec 1",
   "scoreboard players operation #x elec = #nk elec",
   "scoreboard players operation #x elec %= #2 elec",
   "data modify storage elec:sch bk set from storage elec:tok k.bg.mid",
   "execute if score #x elec matches 0 run data modify storage elec:sch bk set from storage elec:tok k.bg.alt",
   "data modify storage elec:sch pre set from storage elec:tok k.g.tee",
   "function elec:sch/o/row",
   "data modify storage elec:sch KR append from storage elec:sch LN",
   "function elec:sch/o/kclick with storage elec:sch f")
fn("sch/o/kclick",
   '$data modify storage elec:sch KR[-1] merge value {click_event:{action:"run_command",command:"$(cmd)"},hover_event:{action:"show_text",value:""}}',
   'data modify storage elec:sch KR[-1].hover_event.value set value {text:"",extra:["","  ","","\\n",""]}',
   "data modify storage elec:sch KR[-1].hover_event.value.extra[0] set from storage elec:sch f.id",
   "data modify storage elec:sch KR[-1].hover_event.value.extra[2] set from storage elec:sch f.n1",
   "data modify storage elec:sch KR[-1].hover_event.value.extra[4] set from storage elec:sch hov")
# "+": a device nearby that the selected one can feed or control (as the device; #fk = kind of the selected one)
fn("sch/o/cand",
   f"execute if score #nc elec matches {NCAND}.. run return 0",
   "scoreboard players set #ok elec 0",
   "execute if score #fk elec matches 1 if entity @s[tag=elec.transfo] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 2 if entity @s[tag=elec.cof] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 2 if entity @s[tag=elec.cpi] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 3 if entity @s[tag=elec.cof] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 3 if entity @s[tag=elec.api] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 3 if entity @s[tag=elec.borne] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 3 if entity @s[tag=elec.out,tag=!elec.v24] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 3 if entity @s[tag=elec.drv] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 4 if entity @s[tag=elec.in] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 4 if entity @s[tag=elec.out] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 4 if entity @s[tag=elec.drv] run scoreboard players set #ok elec 1",
   "execute if score #fk elec matches 4 if entity @s[tag=elec.pc] run scoreboard players set #ok elec 1",
   "execute if score #ok elec matches 0 run return 0",
   "scoreboard players add #nc elec 1",
   "function elec:sch/desc",
   "data modify storage elec:sch bk set from storage elec:tok k.bg.mid",
   "data modify storage elec:sch pre set from storage elec:tok k.g.plus",
   "function elec:sch/o/row",
   "execute store result score #x elec run scoreboard players get @s elec.uid",
   "scoreboard players add #x elec 1000000",
   "execute store result storage elec:sch m.k int 1 run scoreboard players get #x elec",
   "function elec:sch/o/candev with storage elec:sch m",
   'data modify storage elec:sch LN.hover_event.value set value {text:"",extra:["","  ","","\\n","Associer à ",""]}',
   "data modify storage elec:sch LN.hover_event.value.extra[0] set from storage elec:sch f.id",
   "data modify storage elec:sch LN.hover_event.value.extra[2] set from storage elec:sch f.n1",
   "data modify storage elec:sch LN.hover_event.value.extra[5] set from storage elec:sch fid",
   "data modify storage elec:sch CR append from storage elec:sch LN")
fn("sch/o/candev", '$data modify storage elec:sch LN merge value {click_event:{action:"run_command",command:"/trigger elec.sca set $(k)"},hover_event:{action:"show_text",value:""}}')
# "⚡": a device the selected one can be wired to (as that device; #ck = kind of the selected one)
fn("sch/o/pcand",
   f"execute if score #nc elec matches {NCAND}.. run return 0",
   "scoreboard players set #ok elec 0",
   "execute if score #ck elec matches 1 if entity @s[tag=elec.cof] run scoreboard players set #ok elec 1",
   "execute if score #ck elec matches 1 if entity @s[tag=elec.transfo] run scoreboard players set #ok elec 1",
   "execute if score #ck elec matches 2 if entity @s[tag=elec.cof] run scoreboard players set #ok elec 1",
   "execute if score #ck elec matches 3..4 if entity @s[tag=elec.api] run scoreboard players set #ok elec 1",
   "execute if score #ck elec matches 5 if entity @s[tag=elec.api] run scoreboard players set #ok elec 1",
   "execute if score #ck elec matches 5..6 if entity @s[tag=elec.cof] run scoreboard players set #ok elec 1",
   "execute if score #ck elec matches 7 if entity @s[tag=elec.source] run scoreboard players set #ok elec 1",
   "execute if score #ck elec matches 8 if entity @s[tag=elec.transfo] run scoreboard players set #ok elec 1",
   "execute if score #ok elec matches 0 run return 0",
   "scoreboard players add #nc elec 1",
   "function elec:sch/desc",
   "data modify storage elec:sch bk set from storage elec:tok k.bg.mid",
   "data modify storage elec:sch pre set from storage elec:tok k.g.bolt",
   # the present supply: ✔ on a highlighted row
   "execute if score @s elec.uid = #upu elec run data modify storage elec:sch bk set from storage elec:tok k.bg.hi",
   "execute if score @s elec.uid = #upu elec run data modify storage elec:sch pre set from storage elec:tok k.g.check",
   "function elec:sch/o/row",
   "function elec:sch/o/pcandev with storage elec:sch f",
   'data modify storage elec:sch LN.hover_event.value set value {text:"",extra:["","  ","","\\n","Brancher ","",""]}',
   "data modify storage elec:sch LN.hover_event.value.extra[0] set from storage elec:sch f.id",
   "data modify storage elec:sch LN.hover_event.value.extra[2] set from storage elec:sch f.n1",
   "data modify storage elec:sch LN.hover_event.value.extra[5] set from storage elec:sch fid",
   'execute if score @s elec.uid = #upu elec run data modify storage elec:sch LN.hover_event.value.extra[6] set value " (actuel)"',
   "execute if score @s elec.uid = #upu elec run data modify storage elec:sch CR prepend from storage elec:sch LN",
   "execute unless score @s elec.uid = #upu elec run data modify storage elec:sch CR append from storage elec:sch LN")
fn("sch/o/pcandev", '$data modify storage elec:sch LN merge value {click_event:{action:"run_command",command:"/trigger elec.sch set $(uid)"},hover_event:{action:"show_text",value:""}}')

# "+" clicked: device #val - 1000000 wired to the selected one (an input / output takes the first free terminal)
fn("sch/assoc",
   "scoreboard players operation #v elec = #val elec",
   "scoreboard players remove #v elec 1000000",
   "tag @e[type=minecraft:marker,tag=elec.comp] remove elec.sx",
   "scoreboard players operation #sel elec = @s elec.sel",
   f"execute as {NEARSEL} if score @s elec.uid = #sel elec run tag @s add elec.sx",
   f"execute unless entity {COMP},tag=elec.sx] run function elec:sch/sel_ok",
   f"execute unless entity {COMP},tag=elec.sx] run return run function elec:sch/open",
   f"tag @e[type=minecraft:marker,tag=elec.comp] remove {SELD}",
   f"execute as {NEARSEL} if score @s elec.uid = #v elec run tag @s add {SELD}",
   f"execute unless entity {COMP},tag={SELD}] run " + tell("@s", tc("Approchez-vous de l'appareil (48 blocs au plus) pour le modifier.", "red")),
   f"execute unless entity {COMP},tag={SELD}] run return run function elec:sch/open",
   "scoreboard players set #res elec 0",
   "execute store result score #tn elec run scoreboard players get @e[type=minecraft:marker,tag=elec.sx,limit=1] elec.net",
   f"execute as {COMP},tag={SELD}] run function elec:sch/c/dev",
   f"execute if score #res elec matches 2 as {COMP},tag={SELD}] run function elec:sch/c/autoch",
   "execute if score #res elec matches 2 run function elec:ui/cfg_msg",
   "execute if score #res elec matches 2 run scoreboard players set #res elec 10",
   "tag @e[type=minecraft:marker,tag=elec.sx] remove elec.sx",
   "function elec:sch/c/done")
# first free terminal of the PLC #tn for the input / output (as it)
fn("sch/c/autoch",
   "tag @e[type=minecraft:marker,tag=elec.comp] remove elec.socc",
   f"execute if entity @s[tag=elec.in] as {COMP},tag=elec.in,tag=!{SELD}] if score @s elec.net = #tn elec run tag @s add elec.socc",
   f"execute unless entity @s[tag=elec.in] as {COMP},tag=elec.out,tag=!{SELD}] if score @s elec.net = #tn elec unless score @s elec.dir matches 1 run tag @s add elec.socc",
   f"execute unless entity @s[tag=elec.in] as {COMP},tag=elec.drv,tag=!{SELD}] if score @s elec.net = #tn elec unless score @s elec.dir matches 1 run tag @s add elec.socc",
   "scoreboard players set #c elec -1",
   [f"execute if score #c elec matches -1 unless entity {COMP},tag=elec.socc,scores={{elec.ch={c}}}] run scoreboard players set #c elec {c}" for c in range(NIO)],
   "execute if score #c elec matches -1 run scoreboard players operation #c elec = @s elec.ch",
   "tag @e[type=minecraft:marker,tag=elec.comp] remove elec.socc",
   "function elec:sch/ch_set2")

# ---------------------------------------------------------------- one row of the full list (storage f, depth #sd)
# [tree prefix 2 x depth][icon][space][id name, type][space][dot][space][state 11][value 9]; the selected device
# on a highlighted row, its supply path in yellow
fn("sch/line",
   f"execute if score #sl elec matches {MAXL}.. run return 0",
   "scoreboard players add #sl elec 1",
   f"execute if score #sl elec matches {MAXL} run return run data modify storage elec:sch L append from storage elec:tok k.more",
   "execute store result storage elec:sch f.d int 1 run scoreboard players get #sd elec",
   f"execute if score #sd elec matches {MAXD + 1}.. run data modify storage elec:sch f.d set value {MAXD}",
   "data modify storage elec:sch P set value []",
   "scoreboard players operation #x elec = #sl elec",
   "scoreboard players operation #x elec %= #2 elec",
   "execute if score #x elec matches 1 run data modify storage elec:sch P append from storage elec:tok k.bg.mid",
   "execute if score #x elec matches 0 run data modify storage elec:sch P append from storage elec:tok k.bg.alt",
   "execute if data storage elec:sch f{mk:1b} run data modify storage elec:sch P[0] set from storage elec:tok k.bg.hi",
   "function elec:sch/l_pre with storage elec:sch f",
   "function elec:sch/u/icon",
   'data modify storage elec:sch P append value {text:" "}',
   # id
   'data modify storage elec:sch P append value {text:""}',
   "data modify storage elec:sch P[-1].text set from storage elec:sch f.id",
   "data modify storage elec:sch P[-1].color set from storage elec:sch f.col",
   "execute store result score #l elec run data get storage elec:sch f.id",
   "scoreboard players operation #w elec -= #l elec",
   "execute unless data storage elec:sch f{id:\"\"} run function elec:sch/l_sp",
   # name or type, then the type after a name if there is room
   "data modify storage elec:sch s set from storage elec:sch f.n1",
   f'data modify storage elec:sch c set value "{HX["text"]}"',
   "execute if data storage elec:sch f{mk:1b} run data modify storage elec:sch c set value \"#FFFFFF\"",
   "function elec:sch/seg",
   "execute if data storage elec:sch f.n2 if score #w elec matches 6.. run function elec:sch/seg2",
   "function elec:sch/pad",
   # state
   'data modify storage elec:sch P append value {text:" "}',
   "function elec:sch/u/dot",
   'data modify storage elec:sch P append value {text:" "}',
   ocell("f.st", 11, color_from="f.sc"),
   # value, right-aligned
   VAL(9, HX["dim"]),
   "function elec:sch/u/nl",
   # the line: click and hover for the whole line
   "data modify storage elec:sch L append from storage elec:sch LN",
   "execute unless data storage elec:sch f{cmd:\"\"} run function elec:sch/l_click with storage elec:sch f")
fn("sch/l_pre",
   "$data modify storage elec:sch P append from storage elec:tok sch.pre[$(d)]",
   "$execute store result score #w elec run data get storage elec:tok sch.lw[$(d)]")
fn("sch/l_sp", 'data modify storage elec:sch P append value {text:" "}', "scoreboard players remove #w elec 1")
fn("sch/l_click",
   '$data modify storage elec:sch L[-1].click_event set value {action:"run_command",command:"$(cmd)"}',
   'data modify storage elec:sch L[-1].hover_event set value {action:"show_text",value:""}',
   "data modify storage elec:sch L[-1].hover_event.value set from storage elec:sch hov")
# segment s (color c) cut to #w characters; #w -= its length
fn("sch/seg",
   "execute store result score #l elec run data get storage elec:sch s",
   "execute if score #l elec > #w elec run function elec:sch/cut",
   'data modify storage elec:sch P append value {text:""}',
   "data modify storage elec:sch P[-1].text set from storage elec:sch s",
   "data modify storage elec:sch P[-1].color set from storage elec:sch c",
   "scoreboard players operation #w elec -= #l elec")
fn("sch/cut",
   "execute if score #w elec matches ..0 run scoreboard players set #w elec 0",
   "execute store result storage elec:sch m.k int 1 run scoreboard players get #w elec",
   "function elec:sch/cut2 with storage elec:sch m",
   "scoreboard players operation #l elec = #w elec")
fn("sch/cut2", "$data modify storage elec:sch s set string storage elec:sch s 0 $(k)")
fn("sch/seg2",
   "function elec:sch/l_sp",
   "data modify storage elec:sch s set from storage elec:sch f.n2",
   f'data modify storage elec:sch c set value "{HX["dim"]}"',
   "function elec:sch/seg")
fn("sch/pad",
   "execute unless score #w elec matches 1.. run return 0",
   "execute store result storage elec:sch m.k int 1 run scoreboard players get #w elec",
   "function elec:sch/pad2 with storage elec:sch m",
   "scoreboard players set #w elec 0")
fn("sch/pad2", "$data modify storage elec:sch P append from storage elec:tok sch.sp[$(k)]")

# ---------------------------------------------------------------- clicks
fn("sch/t_click",
   "scoreboard players operation #v elec = @s elec.sch",
   "scoreboard players set @s elec.sch 0",
   "tag @e[type=minecraft:marker,tag=elec.comp] remove elec.sx",
   f"execute as {COMP}] if score @s elec.uid = #v elec run tag @s add elec.sx",
   f"execute unless entity {COMP},tag=elec.sx] run " + tell("@s", tc("Appareil introuvable (zone déchargée ?).", "red")),
   f"execute unless entity {COMP},tag=elec.sx] run return run function elec:sch/open",
   "scoreboard players operation #pk elec = @s elec.spk",
   "execute if score #pk elec matches 1.. run function elec:sch/connect",
   "execute if score #pk elec matches 1.. run return run tag @e[type=minecraft:marker,tag=elec.sx] remove elec.sx",
   "scoreboard players operation @s elec.sel = #v elec",
   snd("tournevis", 0.4, 1.6, "@s", "master"),
   "function elec:sch/open")
CLICKS = [
    ("1", "scoreboard players set @s elec.spk 0\nfunction elec:sch/open"),
    ("2", "function elec:sch/pick"),
    ("3", "function elec:sch/name_dlg"),
    ("4", "function elec:sch/settings"),
    ("5", "function elec:sch/ch_open"),
    ("6", "function elec:sch/name_clear"),
    ("7", "scoreboard players set @s elec.sel 0\nscoreboard players set @s elec.spk 0\nfunction elec:sch/open"),
    ("8", "scoreboard players set @s elec.spk 0\nfunction elec:sch/open"),
    ("9", "scoreboard players set @s elec.spk 0\nfunction elec:sch/open"),
    ("10", "function elec:sch/open"),
    ("11", "scoreboard players set @s elec.sview 1\nfunction elec:sch/open"),
    ("12", "scoreboard players set @s elec.sview 0\nfunction elec:sch/open"),
    ("30..31", "function elec:sch/root"),
    (f"100..{99 + NIO}", "function elec:sch/ch_set"),
]
fn("sch/t_act",
   "scoreboard players operation #val elec = @s elec.sca",
   "scoreboard players set @s elec.sca 0",
   "execute if score #val elec matches 1000000.. run return run function elec:sch/assoc",
   [f"execute if score #val elec matches {r} run return run function elec:sch/a_{i}" for i, (r, _) in enumerate(CLICKS)])
for i, (r, body) in enumerate(CLICKS):
    fn(f"sch/a_{i}", body.split("\n"))
# the selected device, within 48 blocks: tag elec.sdev (0 = not found, message)
fn("sch/sel_ok",
   f"tag @e[type=minecraft:marker,tag=elec.comp] remove {SELD}",
   "scoreboard players operation #sel elec = @s elec.sel",
   f"execute as {NEARSEL} if score @s elec.uid = #sel elec run tag @s add {SELD}",
   f"execute if entity {COMP},tag={SELD}] run return 1",
   "scoreboard players set #far elec 0",
   f"execute as {COMP}] if score @s elec.uid = #sel elec run scoreboard players set #far elec 1",
   "execute if score #far elec matches 1 run " + tell("@s", tc("Approchez-vous de l'appareil (48 blocs au plus) pour le modifier.", "red")),
   "execute if score #far elec matches 0 run " + tell("@s", tc("Sélectionnez d'abord un appareil dans le schéma.", "red")),
   "return 0")
fn("sch/pick",
   "execute store result score #ok elec run function elec:sch/sel_ok",
   "execute if score #ok elec matches 1 run scoreboard players set @s elec.spk 1",
   "function elec:sch/open")
fn("sch/settings",
   "execute store result score #ok elec run function elec:sch/sel_ok",
   "execute if score #ok elec matches 0 run return run function elec:sch/open",
   "scoreboard players set @s elec.fsel 0",
   "function elec:ui/cfg_open")
# a virtual root clicked: public LV network (30), MV network (31)
fn("sch/root",
   "execute unless score @s elec.spk matches 1.. run return run function elec:sch/open",
   "execute store result score #ok elec run function elec:sch/sel_ok",
   "execute if score #ok elec matches 0 run return run function elec:sch/open",
   "scoreboard players set #res elec 0",
   f"execute if score #val elec matches 30 as {COMP},tag={SELD},tag=elec.cof] run function elec:sch/c/cof_pub",
   f"execute if score #val elec matches 31 as {COMP},tag={SELD},tag=elec.transfo] run function elec:sch/c/tr_hta",
   f"execute if score #res elec matches 0 if score #val elec matches 30 run scoreboard players set #res elec 20",
   f"execute if score #res elec matches 0 if score #val elec matches 31 run scoreboard players set #res elec 26",
   "function elec:sch/c/done")

# ---------------------------------------------------------------- wiring (pick mode): device elec.sdev -> target elec.sx
fn("sch/connect",
   "execute store result score #ok elec run function elec:sch/sel_ok",
   "execute if score #ok elec matches 0 run scoreboard players set @s elec.spk 0",
   "execute if score #ok elec matches 0 run return run function elec:sch/open",
   "scoreboard players set #res elec 0",
   f"execute store result score #tn elec run scoreboard players get @e[type=minecraft:marker,tag=elec.sx,limit=1] elec.net",
   f"execute if entity {COMP},tag=elec.sx,tag={SELD}] run scoreboard players set #res elec 13",
   f"execute if score #res elec matches 0 as {COMP},tag={SELD}] run function elec:sch/c/dev",
   "function elec:sch/c/done")
SX = "@e[type=minecraft:marker,tag=elec.sx"
fn("sch/c/dev",
   # boards
   f"execute if entity @s[tag=elec.cof] if entity {SX},tag=elec.cof] run return run function elec:sch/c/cof_cof",
   f"execute if entity @s[tag=elec.cof] if entity {SX},tag=elec.transfo] run return run function elec:sch/c/cof_tr",
   "execute if entity @s[tag=elec.cof] run return run scoreboard players set #res elec 20",
   # PLC, PC
   f"execute if entity @s[tag=elec.api] if entity {SX},tag=elec.cof] run return run function elec:sch/c/api_cof",
   "execute if entity @s[tag=elec.api] run return run scoreboard players set #res elec 21",
   f"execute if entity @s[tag=elec.pc] if entity {SX},tag=elec.api] run return run function elec:sch/c/net",
   "execute if entity @s[tag=elec.pc] run return run scoreboard players set #res elec 22",
   # inputs, 24 V outputs: a PLC, then the terminal
   f"execute if entity @s[tag=elec.in] if entity {SX},tag=elec.api] run return run function elec:sch/c/io",
   f"execute if entity @s[tag=elec.out,tag=elec.v24] if entity {SX},tag=elec.api] run return run function elec:sch/c/io",
   "execute if entity @s[tag=elec.in] run return run scoreboard players set #res elec 23",
   "execute if entity @s[tag=elec.out,tag=elec.v24] run return run scoreboard players set #res elec 23",
   # loads and starters: a PLC (output Q) or a board (direct)
   f"execute if entity @s[tag=elec.out] if entity {SX},tag=elec.api] run return run function elec:sch/c/io",
   f"execute if entity @s[tag=elec.drv] if entity {SX},tag=elec.api] run return run function elec:sch/c/io",
   f"execute if entity @s[tag=elec.out] if entity {SX},tag=elec.cof] run return run function elec:sch/c/dir",
   f"execute if entity @s[tag=elec.drv] if entity {SX},tag=elec.cof] run return run function elec:sch/c/dir",
   "execute if entity @s[tag=elec.out] run return run scoreboard players set #res elec 24",
   "execute if entity @s[tag=elec.drv] run return run scoreboard players set #res elec 24",
   # charger: a board
   f"execute if entity @s[tag=elec.borne] if entity {SX},tag=elec.cof] run return run function elec:sch/c/net",
   "execute if entity @s[tag=elec.borne] run return run scoreboard players set #res elec 25",
   # transformer: a primary substation; insulation monitor: a transformer
   f"execute if entity @s[tag=elec.transfo] if entity {SX},tag=elec.source] run return run function elec:sch/c/tr_ps",
   "execute if entity @s[tag=elec.transfo] run return run scoreboard players set #res elec 26",
   f"execute if entity @s[tag=elec.cpi] if entity {SX},tag=elec.transfo] run return run function elec:sch/c/cpi",
   "execute if entity @s[tag=elec.cpi] run return run scoreboard players set #res elec 27",
   "scoreboard players set #res elec 28")
fn("sch/c/net",
   "scoreboard players operation @s elec.net = #tn elec",
   "execute store result entity @s data.net int 1 run scoreboard players get #tn elec",
   "scoreboard players set @s elec.dir 0",
   "function elec:lbl/upd",
   "scoreboard players set #res elec 1")
fn("sch/c/io", "function elec:sch/c/net", "scoreboard players set #res elec 2")
fn("sch/c/dir", "function elec:sch/c/net", "scoreboard players set @s elec.dir 1", "function elec:lbl/upd", "scoreboard players set #res elec 3")
# board -> board: no loop, 3 boards in cascade at most below a board fed by a transformer
# (#cc = level of the target board, #h = boards in cascade below the board moved)
fn("sch/c/cof_cof",
   "execute if score #tn elec = @s elec.net run return run scoreboard players set #res elec 13",
   "scoreboard players operation #cn elec = #tn elec",
   "scoreboard players operation #cd elec = @s elec.net",
   "scoreboard players set #cc elec 0",
   "scoreboard players set #cyc elec 0",
   "function elec:sch/c/walk",
   "execute if score #cyc elec matches 1 run return run scoreboard players set #res elec 12",
   "scoreboard players set #h elec 0",
   f"execute as {COMP},tag=elec.cof,tag=!{SELD},scores={{elec.up=1..}}] run function elec:sch/c/sub",
   "scoreboard players operation #cc elec += #h elec",
   f"execute if score #cc elec matches {LVL}.. run return run scoreboard players set #res elec 14",
   "scoreboard players operation @s elec.up = #tn elec",
   "scoreboard players set @s elec.irx 0",
   "function elec:cof/vis",
   "scoreboard players set #res elec 4")
# walk up from network #cn: #cc = number of boards above it fed by a board, #cyc = 1 if #cd is met
fn("sch/c/walk",
   "execute if score #cn elec = #cd elec run return run scoreboard players set #cyc elec 1",
   "scoreboard players set #nx elec 0",
   "execute store result storage elec:sch u.cn int 1 run scoreboard players get #cn elec",
   "function elec:sch/c/walk2 with storage elec:sch u",
   "execute unless score #nx elec matches 1.. run return 0",
   "scoreboard players add #cc elec 1",
   "execute if score #cc elec matches 20.. run return 0",
   "scoreboard players operation #cn elec = #nx elec",
   "function elec:sch/c/walk")
# a board fed by a board: #h = max(#h, its distance to the board moved, network #cd)
fn("sch/c/sub", "scoreboard players operation #cn elec = @s elec.up", "scoreboard players set #k elec 1", "function elec:sch/c/sub2")
fn("sch/c/sub2",
   "execute if score #cn elec = #cd elec run return run scoreboard players operation #h elec > #k elec",
   "scoreboard players set #nx elec 0",
   "execute store result storage elec:sch u.cn int 1 run scoreboard players get #cn elec",
   "function elec:sch/c/walk2 with storage elec:sch u",
   "execute unless score #nx elec matches 1.. run return 0",
   "scoreboard players add #k elec 1",
   "execute if score #k elec matches 20.. run return 0",
   "scoreboard players operation #cn elec = #nx elec",
   "function elec:sch/c/sub2")
fn("sch/c/walk2", f"$execute as {COMP},tag=elec.cof,scores={{elec.net=$(cn),elec.up=1..}},limit=1] run scoreboard players operation #nx elec = @s elec.up")
fn("sch/c/cof_tr",
   "scoreboard players set @s elec.up 0",
   "execute store result score @s elec.tr run scoreboard players get @e[type=minecraft:marker,tag=elec.sx,limit=1] elec.net",
   "execute store result entity @s data.tr int 1 run scoreboard players get @s elec.tr",
   "scoreboard players set @s elec.irx 0",
   "function elec:cof/vis",
   "scoreboard players set #res elec 5")
fn("sch/c/cof_pub",
   "scoreboard players set @s elec.up 0",
   "scoreboard players set @s elec.tr 0",
   "data modify entity @s data.tr set value 0",
   "scoreboard players set @s elec.irx 0",
   "function elec:cof/vis",
   "scoreboard players set #res elec 6")
# PLC -> board: the network of the board, one PLC per network; its PC and its inputs / outputs follow it
fn("sch/c/api_cof",
   "execute if score #tn elec = @s elec.net run return run scoreboard players set #res elec 1",
   "scoreboard players set #busy elec 0",
   f"execute as {COMP},tag=elec.api,tag=!{SELD}] if score @s elec.net = #tn elec run scoreboard players set #busy elec 1",
   "execute if score #busy elec matches 1 run return run scoreboard players set #res elec 11",
   "scoreboard players operation #on elec = @s elec.net",
   f"execute as {COMP},tag=!{SELD}] if score @s elec.net = #on elec run function elec:sch/c/follow",
   "function elec:sch/c/net",
   "scoreboard players set #res elec 7")
fn("sch/c/follow",
   "execute if score @s elec.dir matches 1 run return 0",
   "execute unless entity @s[tag=elec.in] unless entity @s[tag=elec.out] unless entity @s[tag=elec.drv] unless entity @s[tag=elec.pc] run return 0",
   "scoreboard players operation @s elec.net = #tn elec",
   "execute store result entity @s data.net int 1 run scoreboard players get #tn elec",
   "function elec:lbl/upd")
fn("sch/c/tr_ps",
   "execute store result score @s elec.src run scoreboard players get @e[type=minecraft:marker,tag=elec.sx,limit=1] elec.net",
   "execute store result entity @s data.src int 1 run scoreboard players get @s elec.src",
   "function elec:grid/tr_vis",
   "scoreboard players set #res elec 8")
fn("sch/c/tr_hta",
   "scoreboard players set @s elec.src 0",
   "data modify entity @s data.src set value 0",
   "function elec:grid/tr_vis",
   "scoreboard players set #res elec 8")
fn("sch/c/cpi",
   "execute store result score @s elec.tr run scoreboard players get @e[type=minecraft:marker,tag=elec.sx,limit=1] elec.net",
   "execute store result entity @s data.tr int 1 run scoreboard players get @s elec.tr",
   "function elec:cpi/vis",
   "scoreboard players set #res elec 9")
RES = {
    1: ("✔ Branché.", "green"),
    3: ("✔ Câblé en direct sur le tableau : l'appareil fonctionne dès que son disjoncteur est fermé.", "green"),
    4: ("✔ Tableau alimenté par ce tableau (sélectivité : une surcharge ne coupe que le tableau aval).", "green"),
    5: ("✔ Tableau alimenté par ce transformateur.", "green"),
    6: ("✔ Tableau branché sur le réseau public (TT, Icc 3 kA).", "green"),
    7: ("✔ Automate alimenté par ce tableau (son PC et ses entrées / sorties le suivent).", "green"),
    8: ("✔ Transformateur raccordé.", "green"),
    9: ("✔ Le CPI surveille ce transformateur.", "green"),
    11: ("Ce tableau alimente déjà un automate : un seul automate par tableau.", "red"),
    12: ("Impossible : ce tableau est alimenté par celui que vous branchez (boucle).", "red"),
    13: ("Cliquez un autre appareil : l'appareil sélectionné ne peut pas s'alimenter lui-même.", "red"),
    14: ("Trop de niveaux : 3 tableaux en cascade au plus sous un tableau alimenté par un transformateur.", "red"),
    20: ("Un tableau se branche sur un TGBT ou un tableau, un transformateur ou le réseau public.", "red"),
    21: ("Un automate se branche sur le tableau qui l'alimente.", "red"),
    22: ("Un PC se relie à un automate.", "red"),
    23: ("Se câble sur une borne d'automate : cliquez un automate.", "red"),
    24: ("Se câble sur une sortie d'automate (cliquez l'automate) ou en direct sur un tableau.", "red"),
    25: ("Une borne de recharge se branche sur un tableau.", "red"),
    26: ("Un transformateur se raccorde à un poste source, ou au « Réseau HTA ».", "red"),
    27: ("Le CPI surveille un transformateur : cliquez un transformateur.", "red"),
    28: ("Cet appareil se règle au tournevis (numéros, liaisons HTA).", "red"),
    29: ("Un appareil HTB se rattache à son poste source : cliquez un poste source.", "red"),
    30: ("Un groupe électrogène ou un inverseur de sources se rattache au transformateur qu'il secourt : cliquez un transformateur.", "red"),
    31: ("Un onduleur se branche sur le tableau qu'il secourt : cliquez un tableau.", "red"),
}
fn("sch/c/done",
   [f"execute if score #res elec matches {k} run " + tell("@s", tc(t, c)) for k, (t, c) in RES.items()],
   f"execute if score #res elec matches 1..10 run " + snd("tournevis", 0.6, 1, "@s", "master"),
   "execute if score #res elec matches 1..10 run scoreboard players set @s elec.spk 0",
   # an input / output wired on a PLC: its terminal
   "execute if score #res elec matches 2 run return run function elec:sch/ch_open",
   "function elec:sch/open")

# ---------------------------------------------------------------- terminal of the PLC (I1..I16 / Q1..Q16)
fn("sch/ch_open",
   "execute store result score #ok elec run function elec:sch/sel_ok",
   "execute if score #ok elec matches 0 run return run function elec:sch/open",
   f"execute as {COMP},tag={SELD}] run function elec:sch/ch_build",
   f"execute as {COMP},tag={SELD}] run function elec:sch/u/devhead",
   "data modify storage elec:sch g.hb set from storage elec:sch HB",
   *KTITLE("api", "elec:sch g.tt"),
   "data modify storage elec:sch g.T set from storage elec:sch TT",
   "function elec:sch/ch_show with storage elec:sch g")
fn("sch/ch_build",
   'data modify storage elec:sch g set value {tt:"Borne I / Q"}',
   "execute store result storage elec:sch g.net int 1 run scoreboard players get @s elec.net",
   "execute store result storage elec:sch g.ch int 1 run scoreboard players get @s elec.ch",
   'data modify storage elec:sch g.t set value "Borne d\'entrée de l\'automate"',
   "data modify storage elec:sch A set from storage elec:tok sch.chi",
   'execute unless entity @s[tag=elec.in] run data modify storage elec:sch g.t set value "Sortie de l\'automate"',
   "execute unless entity @s[tag=elec.in] run data modify storage elec:sch A set from storage elec:tok sch.chq",
   "function elec:sch/ch_mark with storage elec:sch g",
   "data modify storage elec:sch g.A set from storage elec:sch A")
fn("sch/ch_mark",
   [f"$execute if entity @s[tag=elec.in] as {COMP},tag=elec.in,tag=!{SELD},scores={{elec.net=$(net),elec.ch={c}}}] run function elec:sch/ch_occ {{c:{c}}}"
    for c in range(NIO)],
   [f"$execute unless entity @s[tag=elec.in] as {COMP},tag={k},tag=!{SELD},scores={{elec.net=$(net),elec.ch={c}}}] unless score @s elec.dir matches 1 run function elec:sch/ch_occ {{c:{c}}}"
    for c in range(NIO) for k in ("elec.out", "elec.drv")],
   "$data modify storage elec:sch A[$(ch)].label.color set value \"green\"",
   "$data modify storage elec:sch A[$(ch)].label.underlined set value 1b")
fn("sch/ch_occ",
   "function elec:sch/desc",
   '$data modify storage elec:sch A[$(c)].label.color set value "gold"',
   "$data modify storage elec:sch A[$(c)].tooltip set from storage elec:sch f.n1")
fn("sch/ch_show",
   '$dialog show @s {type:"minecraft:multi_action",title:$(T),pause:false,columns:4,'
   'body:[$(hb),{type:"minecraft:plain_message",width:300,contents:{text:"$(t) API$(net)",color:"#FFCC1A"}},'
   '{type:"minecraft:plain_message",width:300,contents:{text:"Vert souligné : borne actuelle · Or : déjà câblée (survolez pour voir l\'appareil).",color:"gray"}}],'
   'actions:$(A),exit_action:{label:"◀ Schéma",action:{type:"minecraft:run_command",command:"trigger elec.sca set 1"}}}')
fn("sch/ch_set",
   "execute store result score #ok elec run function elec:sch/sel_ok",
   "execute if score #ok elec matches 0 run return run function elec:sch/open",
   "scoreboard players operation #c elec = #val elec",
   "scoreboard players remove #c elec 100",
   f"execute as {COMP},tag={SELD}] run function elec:sch/ch_set2",
   snd("tournevis", 0.6, 1, "@s", "master"),
   "function elec:ui/cfg_msg",
   "scoreboard players set @s elec.spk 0",
   "function elec:sch/open")
fn("sch/ch_set2",
   "scoreboard players operation @s elec.ch = #c elec",
   "execute store result entity @s data.ch int 1 run scoreboard players get #c elec",
   "scoreboard players operation #ch1 elec = #c elec",
   "scoreboard players add #ch1 elec 1",
   "execute store result entity @s data.c1 int 1 run scoreboard players get #ch1 elec",
   "scoreboard players set @s elec.dir 0",
   "scoreboard players operation #net elec = @s elec.net",
   "tag @s add elec.cfgc",
   "function elec:lbl/upd")
# the wiring message reads the device tagged elec.cfgc
F["data/elec/function/ui/cfg_msg.mcfunction"] += "tag @e[type=minecraft:marker,tag=elec.cfgc] remove elec.cfgc\n"
patch("ui/cfg_msg", "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run",
      "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.drv] run tellraw @s [" + tc("✔ Câblé : API n°", "green") + "," + sc("#net") + "," + tc(" · sortie Q", "green") + "," + sc("#ch1") + "]\n"
      "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run")

# ---------------------------------------------------------------- names
fn("sch/name_dlg",
   "execute store result score #ok elec run function elec:sch/sel_ok",
   "execute if score #ok elec matches 0 run return run function elec:sch/open",
   "data modify storage elec:sch g set value {I:{type:\"minecraft:text\",key:\"n\",label:\"Nom\",width:220,max_length:" + str(NAMELEN) + "}}",
   "data modify storage elec:sch g.A set from storage elec:tok sch.nacts",
   f"execute as {COMP},tag={SELD}] if data entity @s data.name run data modify storage elec:sch g.I.initial set string entity @s data.name",
   f"execute as {COMP},tag={SELD}] run function elec:sch/u/devhead",
   "data modify storage elec:sch g.hb set from storage elec:sch HB",
   'data modify storage elec:sch g.tt set value "Nommer l\'appareil"',
   *KTITLE("pen", "elec:sch g.tt"),
   "data modify storage elec:sch g.T set from storage elec:sch TT",
   "function elec:sch/name_show with storage elec:sch g")
fn("sch/name_show",
   '$dialog show @s {type:"minecraft:multi_action",title:$(T),pause:false,columns:1,inputs:[$(I)],'
   'body:[$(hb),{type:"minecraft:plain_message",width:300,contents:{text:"Opérateur : tapez le nom puis « Valider ».\\n'
   'Tout joueur : renommez une étiquette (name tag) à l\'enclume, puis clic droit sur l\'appareil avec. '
   'Un appareil renommé à l\'enclume avant d\'être posé garde son nom.",color:"gray"}}],'
   'actions:$(A),'
   'exit_action:{label:"◀ Schéma",action:{type:"minecraft:run_command",command:"trigger elec.sca set 1"}}}')
# operators (the dialog runs the function with the typed text)
fn("sch/name_op",
   '$data modify storage elec:sch nm set value "$(n)"',
   "execute store result score #ok elec run function elec:sch/sel_ok",
   "execute if score #ok elec matches 0 run return 0",
   f"execute as {COMP},tag={SELD}] run function elec:sch/name_set",
   "function elec:sch/open")
# any player: name tag renamed in an anvil, right click on the device (as the device, the player tagged elec.actor).
# The name is read from a copy of the item in a temporary item display (the player's own data does not give it).
SNM = "@e[type=minecraft:item_display,tag=elec.snm,limit=1]"
fn("sch/name_tag",
   "kill @e[type=minecraft:item_display,tag=elec.snm]",
   'summon minecraft:item_display ~ ~ ~ {Tags:["elec.snm"]}',
   f"item replace entity {SNM} contents from entity @a[tag=elec.actor,limit=1] weapon.mainhand",
   "data remove storage elec:sch nm",
   f'data modify storage elec:sch nm set string entity {SNM} item.components."minecraft:custom_name"',
   "kill @e[type=minecraft:item_display,tag=elec.snm]",
   "execute unless data storage elec:sch nm as @a[tag=elec.actor,limit=1] run return run " +
   bar("@s", "Renommez d'abord l'étiquette à l'enclume : son nom sera donné à l'appareil.", "gold"),
   "function elec:sch/name_set",
   "execute as @a[tag=elec.actor] run " + bar("@s", "✔ Nom donné à l'appareil (schéma : outil Schéma ou menu).", "green"),
   snd("tournevis", 0.6, 1.4, "@a[tag=elec.actor]", "master"))
fn("sch/name_set",
   "execute store result score #l elec run data get storage elec:sch nm",
   f"execute if score #l elec matches {NAMELEN + 1}.. run data modify storage elec:sch nm set string storage elec:sch nm 0 {NAMELEN}",
   "execute if score #l elec matches 0 run return run function elec:sch/name_del",
   "data modify entity @s data.name set from storage elec:sch nm",
   "function elec:lbl/upd",
   "execute if entity @s[tag=elec.cof] run function elec:cof/vis",
   "scoreboard players set #named elec 1")
fn("sch/name_del",
   "data remove entity @s data.name",
   "function elec:lbl/upd",
   "execute if entity @s[tag=elec.cof] run function elec:cof/vis")
fn("sch/name_clear",
   "execute store result score #ok elec run function elec:sch/sel_ok",
   "execute if score #ok elec matches 0 run return run function elec:sch/open",
   f"execute as {COMP},tag={SELD}] run function elec:sch/name_del",
   tell("@s", tc("Nom effacé.", "gray")),
   "function elec:sch/open")
patch("sch/name_op", "function elec:sch/open", tell("@s", tc("✔ Nom enregistré.", "green")) + "\nfunction elec:sch/open")
# placement: an item renamed in an anvil gives its name to the device
patch("place/run", "kill @s\n",
      "data remove storage elec:sch nm\n"
      "execute if data entity @s CustomName run data modify storage elec:sch nm set string entity @s CustomName\n"
      "kill @s\n")
assert F["data/elec/function/place/setup.mcfunction"].count("\nfunction elec:lbl/upd\n") == 1
F["data/elec/function/place/setup.mcfunction"] = F["data/elec/function/place/setup.mcfunction"].replace(
    "\nfunction elec:lbl/upd\n", "\nexecute if data storage elec:sch nm run function elec:sch/name_place\nfunction elec:lbl/upd\n", 1)
fn("sch/name_place",
   "execute store result score #l elec run data get storage elec:sch nm",
   f"execute if score #l elec matches {NAMELEN + 1}.. run data modify storage elec:sch nm set string storage elec:sch nm 0 {NAMELEN}",
   "execute if score #l elec matches 1.. run data modify entity @s data.name set from storage elec:sch nm")

# right click on a device: the "Schéma" tool selects it, a name tag names it (before the other tools)
patch("comp/use", "function elec:flt/touch_chk\n",
      'execute as @a[tag=elec.actor,limit=1] if items entity @s weapon.mainhand *[minecraft:custom_data~{elec:"schema"}] run return run function elec:sch/tool_dev\n'
      "execute as @a[tag=elec.actor,limit=1] if items entity @s weapon.mainhand minecraft:name_tag run return run function elec:sch/name_tag_as\n"
      "function elec:flt/touch_chk\n")
fn("sch/name_tag_as", f"execute as {COMP}] if score @s elec.uid = #uid elec run function elec:sch/name_tag")

# ---------------------------------------------------------------- names on the devices
# label of the inputs / outputs and chargers (rewritten by lbl/upd): the name above the wiring mark
F["data/elec/function/lbl/upd.mcfunction"] += ("execute if entity @s[tag=elec.in] if data entity @s data.name run function elec:sch/lbl_name\n"
                                               "execute if entity @s[tag=elec.out] if data entity @s data.name run function elec:sch/lbl_name\n"
                                               "execute if entity @s[tag=elec.borne] if data entity @s data.name run function elec:sch/lbl_name\n")
fn("sch/lbl_name",
   "scoreboard players operation #uid elec = @s elec.uid",
   'data modify storage elec:sch lb set value {text:"",color:"black",extra:["","\\n",""]}',
   "data modify storage elec:sch lb.extra[0] set string entity @s data.name",
   "execute as @e[type=minecraft:text_display,tag=elec.lbl,distance=..1.5] if score @s elec.uid = #uid elec run function elec:sch/lbl_name2")
fn("sch/lbl_name2",
   "data modify storage elec:sch lb.extra[2] set from entity @s text",
   "data modify entity @s text set from storage elec:sch lb")
# screen of the boards: the name on the first line
_k = "data/elec/function/cof/stat.mcfunction"
_l = F[_k].splitlines()
_j = next(i for i, l in enumerate(_l) if "EN SERVICE" in l)
_l.insert(_j, "execute if data entity @s data.name run function elec:sch/stat_name")
F[_k] = "\n".join(_l) + "\n"
fn("sch/stat_name",
   'data modify storage elec:scr st prepend value {text:"\\n",color:"white"}',
   'data modify storage elec:scr st prepend value {text:"",color:"aqua"}',
   "data modify storage elec:scr st[0].text set string entity @s data.name")

# ---------------------------------------------------------------- links: settings dialogs, menu
fn("ui/cfg_show",
   '$dialog show @s {type:"minecraft:multi_action",title:$(T),pause:false,columns:8,'
   'body:[$(hb),{type:"minecraft:plain_message",width:290,contents:{text:"$(hint)\\nEn vert souligné : réglage actuel.",color:"gray"}},'
   '{type:"minecraft:plain_message",width:290,contents:{text:"⚡ Branchement et nom : schéma de l\'installation ▸",color:"aqua",underlined:true,'
   'click_event:{action:"run_command",command:"/trigger elec.sca set 9"}}}],'
   'actions:$(acts),exit_action:{label:"Fermer"}}')
# the menu button (trigger elec.sca set 1) is in lang.py, which writes the menu

# ---------------------------------------------------------------- the other dialogs in the kit
# Header of the dialogs about one device (settings, terminal, name): the panel with its card (as the device)
fn("sch/u/devhead",
   "data modify storage elec:sch O set value []",
   "data modify storage elec:sch O append from storage elec:tok k.top",
   "data modify storage elec:sch O append from storage elec:tok k.blank",
   "function elec:sch/desc",
   "function elec:sch/o/card",
   "data modify storage elec:sch O append from storage elec:tok k.bot",
   'data modify storage elec:sch HB set value {type:"minecraft:plain_message",width:350,contents:{text:""}}',
   "data modify storage elec:sch HB.contents.extra set from storage elec:sch O")


# catalogue: two columns per line, a section per family; click = the item, hover = its name and description
CAT_GROUPS = [
    (("TABLEAUX", "BOARDS"), ["coffret", "tgbt", "armoire"]),
    (("AUTOMATISME", "AUTOMATION"), ["api", "pc", "bpv", "bpr", "au", "com", "cap", "mee"]),
    (("SORTIES ET CHARGES", "OUTPUTS AND LOADS"), ["vv", "vr", "vo", "lampe", "moteur", "conv", "mse", "radiateur", "borne"]),
    (("DÉMARREURS", "STARTERS"), ["dmot", "etoile", "progressif", "variateur"]),
    (("POSTE SOURCE 63 / 20 kV", "PRIMARY SUBSTATION 63 / 20 kV"), ["source", "sht", "dht", "tht", "rch", "jdb", "bcd"]),
    (("RÉSEAU HTA", "MV NETWORK"), ["transfo", "im", "qm", "dm", "cm", "cpi", "acr"]),
    (("SECOURS HÔPITAL", "HOSPITAL BACKUP POWER"), ["ge", "ais", "asi"]),
    (("ÉQUIPEMENTS HÔPITAL", "HOSPITAL EQUIPMENT"), ["gfroid", "cta", "irm", "scanner", "sterilo", "four", "baie", "baie_sto", "baie_res", "ascenseur"]),
    (("OUTILS", "TOOLS"), list(TOOLS) + ["notice"]),
]
assert sorted(t for _, g in CAT_GROUPS for t in g) == sorted(ALL_ITEMS), set(ALL_ITEMS) ^ {t for _, g in CAT_GROUPS for t in g}
CATN = {"api": ("Automate (API)", "PLC"), "pc": ("PC AutoLadder", "AutoLadder PC"),
        "coffret": ("Coffret modulaire 400 V", "Modular board 400 V"), "tgbt": ("TGBT 100 à 630 A", "MLVS 100 to 630 A"),
        "armoire": ("Armoire 4 départs", "Cabinet, 4 feeders"), "bpv": ("BP vert (NO)", "Green PB (NO)"),
        "bpr": ("BP rouge (NF)", "Red PB (NC)"), "au": ("Arrêt d'urgence", "Emergency stop"),
        "com": ("Commutateur 2 positions", "2-position selector"), "cap": ("Détecteur inductif", "Inductive sensor"),
        "mee": ("Module d'entrée redstone", "Redstone input module"), "vv": ("Voyant vert", "Green light"),
        "vr": ("Voyant rouge", "Red light"), "vo": ("Voyant orange", "Orange light"), "lampe": ("Luminaire LED", "LED light fitting"),
        "moteur": ("Moteur 400 V", "Motor 400 V"), "conv": ("Tapis convoyeur", "Conveyor belt"),
        "mse": ("Module de sortie redstone", "Redstone output module"), "radiateur": ("Radiateur 2 kW", "Heater 2 kW"),
        "borne": ("Borne de recharge 22 kW", "EV charger 22 kW"), "dmot": ("Départ-moteur direct", "DOL motor starter"),
        "etoile": ("Démarreur étoile-triangle", "Star-delta starter"), "progressif": ("Démarreur progressif", "Soft starter"),
        "variateur": ("Variateur de vitesse", "Variable speed drive"), "source": ("Poste source 63/20 kV", "Primary substation"),
        "transfo": ("Transformateur 20 kV/400 V", "Transformer 20 kV/400 V"), "im": ("Cellule interrupteur", "Switch cell"),
        "qm": ("Cellule inter-fusibles", "Fused switch cell"), "dm": ("Cellule disjoncteur", "Circuit-breaker cell"),
        "cm": ("Cellule mesure", "Metering cell"), "cpi": ("Contrôleur d'isolement", "Insulation monitor"),
        "acr": ("Pupitre de téléconduite", "Remote control desk"), "tournevis": ("Tournevis 1000 V", "Insulated screwdriver"),
        "schema": ("Outil Schéma", "Diagram tool"), "vat": ("VAT", "Voltage tester"), "multimetre": ("Multimètre", "Multimeter"),
        "gants": ("Gants isolants", "Insulating gloves"), "cadenas": ("Cadenas", "Padlock"),
        "pince": ("Pince ampèremétrique", "Clamp meter"), "notice": ("Notice", "Manual"),
        "sht": ("Sectionneur HTB 63 kV", "HV disconnector 63 kV"), "dht": ("Disjoncteur HTB 63 kV", "HV circuit breaker 63 kV"),
        "tht": ("Transfo HTB/HTA 36 MVA", "HV/MV transformer 36 MVA"), "rch": ("Régleur en charge", "On-load tap changer"),
        "jdb": ("Jeu de barres 20 kV", "20 kV busbar"), "bcd": ("Condensateurs 3 × 3 Mvar", "Capacitor bank 3 × 3 Mvar"),
        "ge": ("Groupe électrogène 400 V", "Diesel generating set 400 V"),
        "ais": ("Inverseur de sources auto", "Automatic transfer switch"),
        "asi": ("Onduleur ASI 10 à 200 kVA", "UPS 10 to 200 kVA"),
        "gfroid": ("Groupe froid 100 kVA", "Chiller 100 kVA"), "cta": ("Traitement d'air 25 kVA", "Air handling unit 25 kVA"),
        "irm": ("IRM 1,5 T 80 kVA", "MRI 1.5 T 80 kVA"), "scanner": ("Scanner 60 kVA", "CT scanner 60 kVA"),
        "sterilo": ("Stérilisateur 45 kVA", "Steriliser 45 kVA"), "four": ("Four mixte 40 kVA", "Combi oven 40 kVA"),
        "baie": ("Baie serveurs 8 kVA", "Server rack 8 kVA"), "ascenseur": ("Ascenseur 18 kVA", "Lift machine 18 kVA"),
        "baie_sto": ("Baie stockage 5 kVA", "Storage rack 5 kVA"), "baie_res": ("Baie réseau 3 kVA", "Network rack 3 kVA")}
CATW = NC // 2                                   # 33 cells a column: space, icon, space, name 28, space
assert all(len(a) <= CATW - 5 and len(b) <= CATW - 5 for a, b in CATN.values())


def catalogue(lang):
    fr = lang == "fr"

    def x(f):
        return f if fr else (_tr(f) or f)        # texts without words ("⚠ 20 kV") have no entry

    def cell(t):
        d = TYPES.get(t) or TOOLS.get(t) or {"name": "Notice électricien", "lore": []}
        full = x(d["name"]) if t != "notice" else ("Notice électricien" if fr else "Electrician's manual")
        lore = [x(s) for s in d.get("lore", [])]
        assert full and all(lore), t
        hover = {"text": "", "extra": [{"text": full, "color": HX["yellow"]}] + [{"text": "\n" + s, "color": HX["dim"]} for s in lore]}
        icon = U.ICON[U.TYPE_ICON.get(t, t)]
        name = CATN[t][0 if fr else 1]
        comp = {"text": "", "extra": [{"text": " "}, UIC(icon, U.TINT.get(t, "#FFFFFF")), {"text": " "},
                                      {"text": name.ljust(CATW - 5), "color": HX["text"]}, {"text": " "}],
                **events(f"/trigger elec.ui set {200 + ALL_ITEMS.index(t)}", hover)}
        return comp, CATW

    lines = [Ln("top").done(), Ln("mid").done()]
    lines += para("Cliquez un objet pour le recevoir · survolez-le pour lire sa description." if fr else
                  "Click an item to get it · hover it to read its description.", HX["dim"], "net")
    for (hf, he), items in CAT_GROUPS:
        lines.append(Ln("mid").done())
        lines.append(Ln("head").t(hf if fr else he, HX["yellow"]).t(" · ", DARK).t(str(len(items)), HX["dim"]).done())
        for r in range(0, len(items), 2):
            ln = Ln("alt" if (r // 2) % 2 else "mid").c(cell(items[r]))
            if r + 1 < len(items):
                ln.c(cell(items[r + 1]))
            lines.append(ln.done())
    lines += [Ln("mid").done(), Ln("bot").done()]
    title = {"text": "", "extra": [UIC(U.ICON2["tournevis"] + U.sp(4)), {"text": "CATALOGUE", "font": U.BIG, "color": HX["yellow"]}]}
    return {"type": "minecraft:notice", "title": title,
            "external_title": {"text": "⚡ Catalogue électricien" if fr else "⚡ Electrician catalogue"}, "pause": False,
            "body": [{"type": "minecraft:plain_message", "width": 350, "contents": {"text": "", "extra": lines}}],
            "action": {"label": "Fermer" if fr else "Close"}}


js("data/elec/dialog/catalogue.json", catalogue("fr"))
js("data/elec/dialog/en/catalogue.json", catalogue("en"))

# settings of a device (screwdriver): the device in the panel, the title in the big letters, the vanilla buttons
patch("ui/cfg_open", "function elec:ui/cfg_show with storage elec:ui d",
      f"execute as {COMP},tag=elec.cfgc,limit=1] run function elec:sch/u/devhead\n"
      "data modify storage elec:ui d.hb set from storage elec:sch HB\n" +
      "\n".join(KTITLE("gear", "elec:ui d.title")) + "\n"
      "data modify storage elec:ui d.T set from storage elec:sch TT\n"
      "function elec:ui/cfg_show with storage elec:ui d")

# ---------------------------------------------------------------- notice
_i = NOTICE.index(next(p for p in NOTICE if p.startswith("§l3. Câblage")))
NOTICE[_i + 1:_i + 1] = ["§lSchéma§r\nOutil Schéma, clic droit : l'appareil au centre, son amont au-dessus, ce qu'il alimente "
                         "en dessous. Clic : recentrer.\n+ : brancher dessus un appareil proche.\n⚡ Brancher : choisir son amont.\n"
                         "Nommer · Réglages · onglet Liste."]
js("data/elec/loot_table/item/notice.json", {"pools": [{"rolls": 1, "entries": [
    {"type": "minecraft:item", "name": "minecraft:written_book", "modifier": [
        {"type": "minecraft:set_components", "components": {"minecraft:written_book_content": {
            "title": "Notice électricien", "author": "Électricien Réaliste", "pages": NOTICE}}}]}]}]})
