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
LW, SW, VW = 40, 12, 10          # columns: tree + id + name / type, state, value (then the marker)
MAXD = 16                        # deepest tree level drawn
MAXL = 300                       # lines at most
NAMELEN = 24

# ---------------------------------------------------------------- static tables
def sbtn(label, code, color="white", tip=None, w=110):
    b = {"label": {"text": label, "color": color}, "width": w,
         "action": {"type": "minecraft:run_command", "command": f"trigger elec.sca set {code}"}}
    if tip:
        b["tooltip"] = tip
    return b


SB = {
    "wire": sbtn("⚡ Brancher…", 2, "gold", "Puis cliquez dans le schéma ce qui alimente ou commande l'appareil"),
    "name": sbtn("✎ Nommer", 3, "aqua", "Donner un nom à l'appareil (affiché dans le schéma et sur son étiquette)"),
    "set": sbtn("⚙ Réglages", 4, "yellow", "Calibre, courbe, puissance… (comme le tournevis)"),
    "ch": sbtn("Borne I / Q", 5, "green", "Choisir l'entrée ou la sortie de l'automate"),
    "desel": sbtn("✖ Désélectionner", 7, "gray"),
    "cancel": sbtn("✖ Annuler", 8, "red", "Ne pas changer le branchement"),
    "keep": sbtn("✔ Laisser ainsi", 8, "green", "Garder le branchement proposé à la pose"),
    "refresh": sbtn("↻ Actualiser", 10, "gray"),
    "list": sbtn("☰ Vue complète", 11, "white", "Toute l'installation, une ligne par appareil"),
    "oct": sbtn("✳ Vue pieuvre", 12, "white", "L'appareil au centre, son amont au-dessus, ce qu'il alimente en dessous"),
    "home": sbtn("⌂ Installation", 7, "gray", "Revenir à la vue de toute l'installation"),
    "pub": sbtn("⚡ Réseau public BT", 30, "gold", "Brancher le tableau sur le réseau public (TT, Icc 3 kA)"),
    "hta": sbtn("⚡ Réseau HTA", 31, "gold", "Raccorder le transformateur directement au réseau HTA"),
}
CH = {}
for kind, lab, col in (("i", "I", "yellow"), ("q", "Q", "green")):
    CH[kind] = [{"label": {"text": f"{lab}{c + 1}", "color": "white"}, "width": 70, "tooltip": "Libre",
                 "action": {"type": "minecraft:run_command", "command": f"trigger elec.sca set {100 + c}"}} for c in range(NIO)]
NACTS = [{"label": {"text": "✔ Valider", "color": "green"}, "width": 200,
          "action": {"type": "minecraft:dynamic/run_command", "template": 'function elec:sch/name_op {n:"$(n)"}'}},
         {"label": {"text": "✖ Effacer le nom", "color": "red"}, "width": 200,
          "action": {"type": "minecraft:run_command", "command": "trigger elec.sca set 6"}}]
PRE = [{"text": ("  " * (d - 1) + "└ ") if d else "", "color": "dark_gray"} for d in range(MAXD + 1)]
LWD = [max(6, LW - 2 * d) for d in range(MAXD + 1)]
SPL = [{"text": " " * k} for k in range(LW + SW + VW + 1)]
F["data/elec/function/init/ui.mcfunction"] += (
    f"data modify storage elec:tok sch set value {snbt({'b': SB, 'chi': CH['i'], 'chq': CH['q'], 'pre': PRE, 'lw': LWD, 'sp': SPL, 'nacts': NACTS})}\n")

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
   f"execute if entity {COMP},tag=elec.sfoc] run scoreboard players set #mode elec 1",
   "execute if score #mode elec matches 1 if score @s elec.spk matches 1.. run scoreboard players set #mode elec 2",
   'data modify storage elec:sch hov set value "Clic : sélectionner cet appareil"',
   'execute if score #mode elec matches 2 run data modify storage elec:sch hov set value "Clic : brancher l\'appareil sélectionné ici"',
   # body (header, diagram in the monospace font, legend), buttons, dialog
   "data modify storage elec:sch D set value {}",
   "data modify storage elec:sch D.B set value [{type:\"minecraft:plain_message\",width:330,contents:{text:\"\"}},"
   "{type:\"minecraft:plain_message\",width:330,contents:{text:\"\",font:\"elec:mono\"}},"
   "{type:\"minecraft:plain_message\",width:330,contents:{text:\"\",color:\"gray\"}}]",
   "execute if score @s elec.sview matches 1 run function elec:sch/v_list",
   "execute unless score @s elec.sview matches 1 run function elec:sch/v_oct",
   "data modify storage elec:sch D.B[0].contents set from storage elec:sch H",
   "data modify storage elec:sch D.A set from storage elec:sch A",
   "function elec:sch/show with storage elec:sch D",
   "tag @e[type=minecraft:marker,tag=elec.comp] remove elec.sdone")
# full list
fn("sch/v_list",
   "data modify storage elec:sch L set value []",
   "scoreboard players set #sd elec 0",
   "scoreboard players set #sl elec 0",
   "function elec:sch/tree",
   "execute if score #sl elec matches 0 run function elec:sch/r_empty",
   "function elec:sch/head",
   "function elec:sch/acts",
   "data modify storage elec:sch A append from storage elec:tok sch.b.oct",
   "data modify storage elec:sch D.B[1].contents.extra set from storage elec:sch L",
   'data modify storage elec:sch D.B[2].contents.text set value "Rouge : sous tension, fermé · Vert : ouvert · Or : déclenché · Jaune : alimentation de l\'appareil sélectionné ◀"')
fn("sch/show",
   '$dialog show @s {type:"minecraft:multi_action",title:{text:"Schéma de l\'installation",color:"gold"},pause:false,'
   'columns:3,body:$(B),actions:$(A),exit_action:{label:"Fermer"}}')

# header: what the click does
fn("sch/head",
   'data modify storage elec:sch H set value {text:"Cliquez un appareil pour le sélectionner (brancher, nommer, régler).",color:"gray"}',
   "execute if score #mode elec matches 1.. run function elec:sch/head_sel")
fn("sch/head_sel",
   'data modify storage elec:sch H set value {text:"",extra:[{text:"Sélection : ",color:"gray"},{text:"",color:"aqua"},{text:" ",color:"gray"},{text:"",color:"aqua"}]}',
   f"execute as {COMP},tag=elec.sfoc,limit=1] run function elec:sch/desc",
   "data modify storage elec:sch H.extra[1].text set from storage elec:sch f.id",
   "data modify storage elec:sch H.extra[3].text set from storage elec:sch f.n1",
   "execute if score #mode elec matches 2 run data modify storage elec:sch H.extra[0].text set value \"⚡ Brancher \"",
   "execute if score #mode elec matches 2 run data modify storage elec:sch H.extra append value {text:\" : cliquez dans le schéma ce qui l'alimente ou le commande\",color:\"gold\"}",
   f"execute if score #mode elec matches 2 as {COMP},tag=elec.sfoc,limit=1] run function elec:sch/head_hint")
HINTS = [("elec.cof", "un TGBT ou un tableau, un transformateur, ou « Réseau public BT »"),
         ("elec.api", "le tableau (coffret, TGBT, armoire) qui l'alimente"),
         ("elec.pc", "l'automate à programmer"),
         ("elec.in", "l'automate, puis la borne d'entrée"),
         ("elec.v24", "l'automate, puis la borne de sortie"),
         ("elec.out", "l'automate (puis la sortie Q) ou un tableau (en direct, sans automate)"),
         ("elec.drv", "l'automate (puis la sortie Q) ou un tableau (en direct, sans automate)"),
         ("elec.borne", "le tableau qui l'alimente"),
         ("elec.transfo", "un poste source, ou « Réseau HTA » (raccordement direct)"),
         ("elec.cpi", "le transformateur surveillé")]
fn("sch/head_hint",
   [f'execute if entity @s[tag={t}] run return run data modify storage elec:sch H.extra append value {{text:"\\n({h})",color:"gray"}}' for t, h in HINTS])

# buttons
fn("sch/acts",
   "data modify storage elec:sch A set value []",
   "execute if score #mode elec matches 2 if score @s elec.spk matches 2 run data modify storage elec:sch A append from storage elec:tok sch.b.keep",
   "execute if score #mode elec matches 2 if score @s elec.spk matches 2 run data modify storage elec:sch A append from storage elec:tok sch.b.name",
   "execute if score #mode elec matches 2 if score @s elec.spk matches 1 run data modify storage elec:sch A append from storage elec:tok sch.b.cancel",
   f"execute if score #mode elec matches 1 as {COMP},tag=elec.sfoc,limit=1] run function elec:sch/acts_sel",
   "data modify storage elec:sch A append from storage elec:tok sch.b.refresh")
WIRABLE = "unless entity @s[tag=elec.source] unless entity @s[tag=elec.hta] unless entity @s[tag=elec.acr]"
SETTABLE = "unless entity @s[tag=elec.in] unless entity @s[tag=elec.pc] unless entity @s[tag=elec.acr] unless entity @s[tag=elec.out,tag=elec.v24]"
fn("sch/acts_sel",
   f"execute {WIRABLE} run data modify storage elec:sch A append from storage elec:tok sch.b.wire",
   "data modify storage elec:sch A append from storage elec:tok sch.b.name",
   f"execute {SETTABLE} run data modify storage elec:sch A append from storage elec:tok sch.b.set",
   "execute if entity @s[tag=elec.in] run data modify storage elec:sch A append from storage elec:tok sch.b.ch",
   "execute if entity @s[tag=elec.out] unless score @s elec.dir matches 1 run data modify storage elec:sch A append from storage elec:tok sch.b.ch",
   "execute if entity @s[tag=elec.drv] unless score @s elec.dir matches 1 run data modify storage elec:sch A append from storage elec:tok sch.b.ch",
   "data modify storage elec:sch A append from storage elec:tok sch.b.desel")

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
   'data modify storage elec:sch f merge value {id:"HTA",n1:"Réseau HTA (raccordement direct)",cmd:"/trigger elec.sca set 31"}',
   "function elec:sch/line",
   "scoreboard players add #sd elec 1",
   f"execute as {COMP},tag=elec.transfo,{NOTDONE},scores={{elec.src=0}}] run function elec:sch/n/tr",
   "scoreboard players remove #sd elec 1")
fn("sch/r_pub",
   "function elec:sch/v0",
   'data modify storage elec:sch f merge value {id:"BT",n1:"Réseau public BT (TT, Icc 3 kA)",st:"SOUS TENS.",sc:"red",cmd:"/trigger elec.sca set 30"}',
   f"execute if entity {COMP},tag=elec.sfoc,tag=elec.cof,scores={{elec.tr=0}}] unless entity {COMP},tag=elec.sfoc,scores={{elec.up=1..}}] run data modify storage elec:sch f.col set value \"yellow\"",
   "function elec:sch/line",
   "scoreboard players add #sd elec 1",
   f"execute as {COMP},tag=elec.cof,{NOTDONE},scores={{elec.tr=0}}] unless score @s elec.up matches 1.. run function elec:sch/n/cof",
   "scoreboard players remove #sd elec 1")
fn("sch/r_orph",
   "function elec:sch/v0",
   'data modify storage elec:sch f merge value {id:"?",n1:"Non raccordé (amont absent ou hors chargement)",col:"gray"}',
   "function elec:sch/line",
   "scoreboard players add #sd elec 1",
   f"execute as {COMP},{NOTDONE},tag=elec.cof] run function elec:sch/n/cof",
   f"execute as {COMP},{NOTDONE},tag=elec.api] run function elec:sch/n/api",
   f"execute as {COMP},{NOTDONE},tag=elec.transfo] run function elec:sch/n/tr",
   f"execute as {COMP},{NOTDONE},tag=!elec.part] run function elec:sch/n/dev",
   "scoreboard players remove #sd elec 1")
fn("sch/r_empty",
   "function elec:sch/v0",
   'data modify storage elec:sch f merge value {id:"—",n1:"Aucun appareil chargé autour de vous",col:"gray"}',
   "function elec:sch/line")
fn("sch/v0", 'data modify storage elec:sch f set value {id:"",n1:"",st:"",sc:"gray",val:"",col:"white",cmd:""}')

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
   '$data modify storage elec:sch f merge value {id:"HTA$(p)",n1:"Poste HTA 20 kV"}',
   '$execute if score hb$(p) elec.pw matches 1 run data modify storage elec:sch f merge value {st:"SOUS TENS.",sc:"red"}',
   '$execute unless score hb$(p) elec.pw matches 1 run data modify storage elec:sch f merge value {st:"HORS TENS.",sc:"gray"}',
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
         "qm": "Interrupteur-fusibles", "dm": "Disjoncteur HTA", "cm": "Mesure de tension", "acr": "Pupitre de téléconduite"}
assert set(SHORT) | {"coffret", "tgbt", "armoire", "transfo"} == set(TYPES), set(TYPES) ^ set(SHORT)
IDS = [("elec.source", "PS$(net)"), ("elec.transfo", "TR$(net)"), ("elec.cof", "R$(net)"), ("elec.api", "API$(net)")]
fn("sch/desc",
   "function elec:sch/v0",
   "execute store result storage elec:sch f.uid int 1 run scoreboard players get @s elec.uid",
   "function elec:sch/cmd with storage elec:sch f",
   # id
   "function elec:sch/id with entity @s data",
   # type, name
   [f'execute if entity @s[tag=elec.{t}] run data modify storage elec:sch f.ty set value "{n}"' for t, n in SHORT.items()],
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
    return f'data modify storage elec:sch f merge value {{st:"{text}",sc:"{color}"}}'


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
   "execute unless score @s elec.amp matches 1.. run return 0",
   "scoreboard players operation #x elec = @s elec.amp",
   "scoreboard players operation #x elec /= #10 elec",
   "execute store result storage elec:sch u.a int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.amp",
   "scoreboard players operation #x elec %= #10 elec",
   "execute store result storage elec:sch u.b int 1 run scoreboard players get #x elec",
   "function elec:sch/v_amp with storage elec:sch u")
fn("sch/v_amp", '$data modify storage elec:sch f.val set value "$(a),$(b) A"')
fn("sch/st_tr",
   "$execute store result score #x elec run scoreboard players get t$(net) elec.pw",
   "execute if score @s elec.st matches 1 if score #x elec matches 1 run " + ST("EN SERVICE", "red"),
   "execute if score @s elec.st matches 1 unless score #x elec matches 1 run " + ST("HORS TENS.", "gray"),
   "execute if score @s elec.st matches 0 run " + ST("OUVERT", "green"),
   "execute if score @s elec.st matches 2 run " + ST("DÉCLENCHÉ", "gold"),
   "execute if score @s elec.st matches 3 run " + ST("FUS. FONDUS", "gold"),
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
# The selected device in a box; above it its supply chain (clickable), below it its tentacles: one column per device
# it feeds or controls (5 per row: id, name, state), each clickable to centre on it. "+" buttons attach a compatible
# device nearby (the 6 nearest) in one click; in pick mode, "⚡" buttons list the devices it can be wired to.
# Every line has the same width (OW characters): the dialog centres each line of the text.
OW, CW, NCOL, BOXW = 62, 12, 5, 40
NCAND = 6                        # "+" / "⚡" buttons at most (2 rows of 3)
assert 2 + NCOL * CW == OW and OW < len(SPL)


def conn(first, k):
    return {"text": (first + "─" + "".join(("┐" if j == k - 1 else "┬") + ("─" * (CW - 1) if j < k - 1 else "") for j in range(k))).ljust(OW) + "\n",
            "color": "dark_gray"}


OTOK = {"ocm": [None] + [conn("├", k) for k in range(1, NCOL + 1)], "ocl": [None] + [conn("└", k) for k in range(1, NCOL + 1)],
        "otm": {"text": "│ ", "color": "dark_gray"}, "otl": {"text": "  "},
        "obt": {"text": ("┌" + "─" * (BOXW - 2) + "┐").ljust(OW) + "\n", "color": "aqua"},
        "obb1": {"text": ("├" + "─" * (BOXW - 2) + "┘").ljust(OW) + "\n", "color": "aqua"},
        "obb0": {"text": ("└" + "─" * (BOXW - 2) + "┘").ljust(OW) + "\n", "color": "aqua"}}
OTOK["ocm"][0] = OTOK["ocl"][0] = {"text": ""}
OTOK["orp"] = [{"text": " " * ((NCOL - k) * CW)} for k in range(NCOL + 1)]
F["data/elec/function/init/ui.mcfunction"] += f"data modify storage elec:tok sch merge value {snbt(OTOK)}\n"


def ocell(src, width, color=None, color_from=None, ell=False):
    """segment of the storage path src, cut (with "…" if ell) and padded to width characters (appended to P)"""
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
   'data modify storage elec:sch P append value {text:"…",color:"dark_gray"}',
   "scoreboard players set #w elec 1",
   "execute if score #el elec matches 1 run scoreboard players set #w elec 0")
fn("sch/o/fit2", "$data modify storage elec:sch t set string storage elec:sch s $(k) $(r)")


fn("sch/v_oct",
   "data modify storage elec:sch O set value []",
   "data modify storage elec:sch OR set value []",
   "data modify storage elec:sch RI set value []",
   "data modify storage elec:sch RN set value []",
   "data modify storage elec:sch RS set value []",
   "data modify storage elec:sch CA set value []",
   "scoreboard players set #rk elec 0",
   "scoreboard players set #nk elec 0",
   "scoreboard players set #nc elec 0",
   # the direct supply (last of the chain), then the chain above the box
   "data modify storage elec:sch UP set value {}",
   "data modify storage elec:sch UP set from storage elec:sch U[-1]",
   "scoreboard players set #upu elec -1",
   "execute store result score #upu elec run data get storage elec:sch UP.uid",
   "function elec:sch/o/chain",
   # the box and the tentacles
   "execute if score #mode elec matches 0 run function elec:sch/o/root",
   f"execute if score #mode elec matches 1.. as {COMP},tag=elec.sfoc,limit=1] run function elec:sch/o/focus",
   "execute if score #rk elec matches 1.. run function elec:sch/o/flush_l",
   "execute if score #nk elec matches 1.. run data modify storage elec:sch O append from storage elec:tok sch.obb1",
   "execute if score #nk elec matches 0 run function elec:sch/o/none",
   "data modify storage elec:sch O append from storage elec:sch OR[]",
   # header, buttons, legend
   "function elec:sch/head",
   'execute if score #mode elec matches 0 run data modify storage elec:sch H set value {text:"Cliquez un appareil pour le centrer : au-dessus son amont, en dessous ce qu\'il alimente.",color:"gray"}',
   'execute if score #mode elec matches 1 run data modify storage elec:sch H.extra append value {text:"\\n+ : associer un appareil proche · clic : centrer sur un appareil",color:"gray"}',
   'execute if score #mode elec matches 2 run data modify storage elec:sch H.extra append value {text:"\\nBoutons ⚡ ci-dessous, ou clic dans le schéma.",color:"gray"}',
   "function elec:sch/o/acts",
   "data modify storage elec:sch D.B[1].contents.extra set from storage elec:sch O",
   'data modify storage elec:sch D.B[2].contents.text set value "Rouge : sous tension, fermé · Vert : ouvert · Or : déclenché · Jaune : amont"')
# an ancestor (as it): prepended to the chain U
fn("sch/o/up",
   "function elec:sch/desc",
   'data modify storage elec:sch U prepend value {id:"",cmd:""}',
   "data modify storage elec:sch U[0].id set from storage elec:sch f.id",
   "data modify storage elec:sch U[0].cmd set from storage elec:sch f.cmd",
   "data modify storage elec:sch U[0].uid set from storage elec:sch f.uid")
# the chain: "PS1 ─▶ TR1 ─▶ R1 ─▶", wrapped at OW characters
fn("sch/o/chain",
   "execute unless data storage elec:sch U[0] run return 0",
   "data modify storage elec:sch P set value []",
   f"scoreboard players set #w elec {OW}",
   "function elec:sch/o/ch1",
   "function elec:sch/o/nl")
fn("sch/o/ch1",
   "execute unless data storage elec:sch U[0] run return 0",
   "execute store result score #l elec run data get storage elec:sch U[0].id",
   "scoreboard players add #l elec 4",
   "execute if score #l elec > #w elec run function elec:sch/o/chbr",
   'data modify storage elec:sch P append value {text:"",color:"yellow"}',
   "data modify storage elec:sch P[-1].text set from storage elec:sch U[0].id",
   "data modify storage elec:sch e set from storage elec:sch U[0]",
   'execute unless data storage elec:sch e{cmd:""} run function elec:sch/o/chclick with storage elec:sch e',
   'data modify storage elec:sch P append value {text:" ─▶ ",color:"dark_gray"}',
   "scoreboard players operation #w elec -= #l elec",
   "data remove storage elec:sch U[0]",
   "function elec:sch/o/ch1")
fn("sch/o/chclick",
   '$data modify storage elec:sch P[-1] merge value {click_event:{action:"run_command",command:"$(cmd)"},hover_event:{action:"show_text",value:""}}',
   "data modify storage elec:sch P[-1].hover_event.value set from storage elec:sch hov")
fn("sch/o/chbr", "function elec:sch/o/nl", 'data modify storage elec:sch P set value [{text:"  "}]', f"scoreboard players set #w elec {OW - 2}")
# end of a line of P: pad to OW, new line, into O
fn("sch/o/nl",
   "function elec:sch/pad",
   'data modify storage elec:sch P append value {text:"\\n"}',
   'data modify storage elec:sch O append value {text:""}',
   "data modify storage elec:sch O[-1].extra set from storage elec:sch P")
# the box of the device (storage f)
fn("sch/o/box",
   "data modify storage elec:sch O append from storage elec:tok sch.obt",
   'data modify storage elec:sch P set value [{text:"│ ",color:"aqua"}]',
   ocell("f.id", 5, "aqua"), "function elec:sch/l_sp",
   ocell("f.n1", 19, "white", ell=True), "function elec:sch/l_sp",
   ocell("f.st", 10, color_from="f.sc"),
   'data modify storage elec:sch P append value {text:" │",color:"aqua"}',
   f"scoreboard players set #w elec {OW - BOXW}", "function elec:sch/o/nl",
   'data modify storage elec:sch P set value [{text:"│ ",color:"aqua"}]',
   ocell("f.n2", 25, "gray", ell=True), "function elec:sch/l_sp",
   "execute store result score #l elec run data get storage elec:sch f.val",
   "scoreboard players set #w elec 10", "scoreboard players operation #w elec -= #l elec", "function elec:sch/pad",
   "scoreboard players set #w elec 10", 'data modify storage elec:sch s set from storage elec:sch f.val',
   'data modify storage elec:sch c set value "aqua"', "function elec:sch/seg",
   'data modify storage elec:sch P append value {text:" │",color:"aqua"}',
   f"scoreboard players set #w elec {OW - BOXW}", "function elec:sch/o/nl")
fn("sch/o/none",
   "data modify storage elec:sch O append from storage elec:tok sch.obb0",
   'data modify storage elec:sch P set value [{text:"  "}]',
   'data modify storage elec:sch s set value "(rien en aval)"', 'data modify storage elec:sch c set value "dark_gray"',
   f"scoreboard players set #w elec {OW - 2}", "function elec:sch/seg", "function elec:sch/o/nl")
# no selection: the whole installation in the box, its roots as tentacles
fn("sch/o/root",
   'data modify storage elec:sch f set value {id:"",n1:"L\'installation",n2:"",st:"",sc:"gray",val:"",col:"aqua",cmd:""}',
   "function elec:sch/o/box",
   f"execute as {COMP},tag=elec.source] run function elec:sch/o/kid",
   f"execute as {COMP},tag=elec.transfo,scores={{elec.src=0}}] run function elec:sch/o/kid_tr with entity @s data",
   f"execute as {COMP},tag=elec.cof,scores={{elec.tr=0}}] unless score @s elec.up matches 1.. run function elec:sch/o/kid",
   f"execute as {COMP},tag=elec.im,scores={{elec.lnk=..0}}] run function elec:sch/o/kid")
# the selected device (as it): box, tentacles, buttons "+" or "⚡"
fn("sch/o/focus",
   "function elec:sch/desc",
   'data modify storage elec:sch f.col set value "aqua"',
   "function elec:sch/o/box",
   "data modify storage elec:sch fid set from storage elec:sch f.id",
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
# one tentacle (as the device): id, name, state in the columns of the current row
fn("sch/o/kid",
   "execute if entity @s[tag=elec.sdone] run return 0",
   "tag @s add elec.sdone",
   "function elec:sch/desc",
   f"execute if score #rk elec matches {NCOL} run function elec:sch/o/flush_m",
   "scoreboard players add #rk elec 1",
   "scoreboard players add #nk elec 1",
   'data modify storage elec:sch K set value {text:""}',
   "function elec:sch/o/kclick with storage elec:sch f",
   "data modify storage elec:sch P set value []", ocell("f.id", CW - 1, color_from="f.col"), "function elec:sch/o/kcol",
   "data modify storage elec:sch RI append from storage elec:sch K",
   "data modify storage elec:sch P set value []", ocell("f.n1", CW - 1, "white", ell=True), "function elec:sch/o/kcol",
   "data modify storage elec:sch RN append from storage elec:sch K",
   "data modify storage elec:sch P set value []", ocell("f.st", CW - 1, color_from="f.sc"), "function elec:sch/o/kcol",
   "data modify storage elec:sch RS append from storage elec:sch K")
fn("sch/o/kcol", 'data modify storage elec:sch P append value {text:" "}', "data modify storage elec:sch K.extra set from storage elec:sch P")
fn("sch/o/kclick",
   '$data modify storage elec:sch K merge value {click_event:{action:"run_command",command:"$(cmd)"},hover_event:{action:"show_text",value:""}}',
   'data modify storage elec:sch K.hover_event.value set value {text:"",extra:["","  ","","\\n",""]}',
   "data modify storage elec:sch K.hover_event.value.extra[0] set from storage elec:sch f.id",
   "data modify storage elec:sch K.hover_event.value.extra[2] set from storage elec:sch f.n1",
   "data modify storage elec:sch K.hover_event.value.extra[4] set from storage elec:sch hov")
# a full row of tentacles: connector, then the lines of ids, names and states
fn("sch/o/flush_m",
   "execute store result storage elec:sch m.k int 1 run scoreboard players get #rk elec",
   "function elec:sch/o/fm with storage elec:sch m",
   "data modify storage elec:sch T set from storage elec:tok sch.otm",
   "function elec:sch/o/rows")
fn("sch/o/flush_l",
   "execute store result storage elec:sch m.k int 1 run scoreboard players get #rk elec",
   "function elec:sch/o/fl with storage elec:sch m",
   "data modify storage elec:sch T set from storage elec:tok sch.otl",
   "function elec:sch/o/rows")
fn("sch/o/fm", "$data modify storage elec:sch OR append from storage elec:tok sch.ocm[$(k)]")
fn("sch/o/fl", "$data modify storage elec:sch OR append from storage elec:tok sch.ocl[$(k)]")
fn("sch/o/rows",
   "execute store result storage elec:sch m.r int 1 run scoreboard players get #rk elec",
   [['data modify storage elec:sch OR append value {text:""}',
     f"data modify storage elec:sch OR[-1].extra set from storage elec:sch {r}",
     "data modify storage elec:sch OR[-1].extra prepend from storage elec:sch T",
     "function elec:sch/o/rpad with storage elec:sch m",
     'data modify storage elec:sch OR[-1].extra append value {text:"\\n"}',
     f"data modify storage elec:sch {r} set value []"] for r in ("RI", "RN", "RS")],
   "scoreboard players set #rk elec 0")
fn("sch/o/rpad", "$data modify storage elec:sch OR[-1].extra append from storage elec:tok sch.orp[$(r)]")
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
   'data modify storage elec:sch K set value {label:{text:"",extra:[{text:"+ ",color:"green"},{text:"",color:"aqua"},{text:" "},{text:"",color:"white"}]},width:110,'
   'tooltip:{text:"",extra:["","  ","","\\n","Associer à ",""]},action:{type:"minecraft:run_command",command:""}}',
   "function elec:sch/o/btn",
   "execute store result score #x elec run scoreboard players get @s elec.uid",
   "scoreboard players add #x elec 1000000",
   "execute store result storage elec:sch m.k int 1 run scoreboard players get #x elec",
   "function elec:sch/o/btncmd with storage elec:sch m",
   "data modify storage elec:sch CA append from storage elec:sch K")
fn("sch/o/bcut",
   "data modify storage elec:sch s set string storage elec:sch s 0 10",
   "data modify storage elec:sch t set string storage elec:sch s 9 10",
   'execute store success score #el elec run data modify storage elec:sch t set value " "',
   "execute if score #el elec matches 0 run data modify storage elec:sch s set string storage elec:sch s 0 9")
fn("sch/o/btncmd", '$data modify storage elec:sch K.action.command set value "trigger elec.sca set $(k)"')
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
   'data modify storage elec:sch K set value {label:{text:"",extra:[{text:"⚡ ",color:"gold"},{text:"",color:"aqua"},{text:" "},{text:"",color:"white"}]},width:110,'
   'tooltip:{text:"",extra:["","  ","","\\n","Brancher ","",""]},action:{type:"minecraft:run_command",command:""}}',
   "function elec:sch/o/btn",
   # the present supply: ✔
   'execute if score @s elec.uid = #upu elec run data modify storage elec:sch K.label.extra[0] set value {text:"✔ ",color:"green"}',
   'execute if score @s elec.uid = #upu elec run data modify storage elec:sch K.tooltip.extra[6] set value " (actuel)"',
   "function elec:sch/o/pbcmd with storage elec:sch f",
   "data modify storage elec:sch CA append from storage elec:sch K")
fn("sch/o/pbcmd", '$data modify storage elec:sch K.action.command set value "trigger elec.sch set $(uid)"')
# label "+ R2 Coffret 16 A" and tooltip of a button K (storage f: the device)
fn("sch/o/btn",
   "data modify storage elec:sch K.label.extra[1].text set from storage elec:sch f.id",
   "data modify storage elec:sch s set from storage elec:sch f.n1",
   "execute store result score #l elec run data get storage elec:sch s",
   "execute if score #l elec matches 12.. run function elec:sch/o/bcut",
   "data modify storage elec:sch K.label.extra[3].text set from storage elec:sch s",
   'execute if score #l elec matches 12.. run data modify storage elec:sch K.label.extra append value {text:"…",color:"white"}',
   "data modify storage elec:sch K.tooltip.extra[0] set from storage elec:sch f.id",
   "data modify storage elec:sch K.tooltip.extra[2] set from storage elec:sch f.n1",
   "data modify storage elec:sch K.tooltip.extra[5] set from storage elec:sch fid")
# buttons of the octopus view
fn("sch/o/acts",
   "data modify storage elec:sch A set value []",
   # pick mode: where to wire it
   "execute if score #mode elec matches 2 run data modify storage elec:sch A append from storage elec:sch CA[]",
   f"execute if score #mode elec matches 2 if entity {COMP},tag=elec.sfoc,tag=elec.cof] run data modify storage elec:sch A append from storage elec:tok sch.b.pub",
   f"execute if score #mode elec matches 2 if entity {COMP},tag=elec.sfoc,tag=elec.transfo] run data modify storage elec:sch A append from storage elec:tok sch.b.hta",
   "execute if score #mode elec matches 2 if score @s elec.spk matches 2 run data modify storage elec:sch A append from storage elec:tok sch.b.keep",
   "execute if score #mode elec matches 2 if score @s elec.spk matches 1 run data modify storage elec:sch A append from storage elec:tok sch.b.cancel",
   "execute if score #mode elec matches 2 if score @s elec.spk matches 2 run data modify storage elec:sch A append from storage elec:tok sch.b.name",
   # selection: attach, wire, name, settings, terminal, up, home
   "execute if score #mode elec matches 1 run data modify storage elec:sch A append from storage elec:sch CA[]",
   f"execute if score #mode elec matches 1 as {COMP},tag=elec.sfoc,limit=1] run function elec:sch/acts_sel",
   "execute if score #mode elec matches 1 run data remove storage elec:sch A[-1]",
   "execute if score #mode elec matches 1 if data storage elec:sch UP.uid run function elec:sch/o/upbtn with storage elec:sch UP",
   "execute if score #mode elec matches 1 run data modify storage elec:sch A append from storage elec:tok sch.b.home",
   "data modify storage elec:sch A append from storage elec:tok sch.b.list",
   "data modify storage elec:sch A append from storage elec:tok sch.b.refresh")
fn("sch/o/upbtn",
   '$data modify storage elec:sch A append value {label:{text:"▲ $(id)",color:"yellow"},width:110,tooltip:"Remonter à ce qui l\'alimente",'
   'action:{type:"minecraft:run_command",command:"trigger elec.sch set $(uid)"}}')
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

# ---------------------------------------------------------------- one line of the diagram (storage f, depth #sd)
fn("sch/line",
   f"execute if score #sl elec matches {MAXL}.. run return 0",
   "scoreboard players add #sl elec 1",
   f"execute if score #sl elec matches {MAXL} run return run data modify storage elec:sch L append value {{text:\"…\\n\",color:\"gray\"}}",
   "execute store result storage elec:sch f.d int 1 run scoreboard players get #sd elec",
   f"execute if score #sd elec matches {MAXD + 1}.. run data modify storage elec:sch f.d set value {MAXD}",
   "data modify storage elec:sch P set value []",
   "function elec:sch/l_pre with storage elec:sch f",
   # id
   'data modify storage elec:sch P append value {text:""}',
   "data modify storage elec:sch P[-1].text set from storage elec:sch f.id",
   "data modify storage elec:sch P[-1].color set from storage elec:sch f.col",
   "execute store result score #l elec run data get storage elec:sch f.id",
   "scoreboard players operation #w elec -= #l elec",
   "execute unless data storage elec:sch f{id:\"\"} run function elec:sch/l_sp",
   # name or type, then the type after a name if there is room
   "data modify storage elec:sch s set from storage elec:sch f.n1",
   "data modify storage elec:sch c set from storage elec:sch f.col",
   "function elec:sch/seg",
   "execute if data storage elec:sch f.n2 if score #w elec matches 6.. run function elec:sch/seg2",
   "function elec:sch/pad",
   # state
   f"scoreboard players set #w elec {SW}",
   "function elec:sch/l_sp",
   "data modify storage elec:sch s set from storage elec:sch f.st",
   "data modify storage elec:sch c set from storage elec:sch f.sc",
   "function elec:sch/seg",
   "function elec:sch/pad",
   # value, right-aligned
   "execute store result score #l elec run data get storage elec:sch f.val",
   f"scoreboard players set #w elec {VW}",
   "scoreboard players operation #w elec -= #l elec",
   "function elec:sch/pad",
   f"scoreboard players set #w elec {VW}",
   "data modify storage elec:sch s set from storage elec:sch f.val",
   'data modify storage elec:sch c set value "aqua"',
   "function elec:sch/seg",
   # same width on every line: the dialog centres each line of the text
   'execute if data storage elec:sch f{mk:1b} run data modify storage elec:sch P append value {text:" ◀",color:"aqua"}',
   'execute unless data storage elec:sch f{mk:1b} run data modify storage elec:sch P append value {text:"  "}',
   'data modify storage elec:sch P append value {text:"\\n"}',
   # the line: click and hover for the whole line
   'data modify storage elec:sch L append value {text:""}',
   "execute unless data storage elec:sch f{cmd:\"\"} run function elec:sch/l_click with storage elec:sch f",
   "data modify storage elec:sch L[-1].extra set from storage elec:sch P")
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
   'data modify storage elec:sch c set value "gray"',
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
   "function elec:sch/ch_show with storage elec:sch g")
fn("sch/ch_build",
   "data modify storage elec:sch g set value {}",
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
   '$dialog show @s {type:"minecraft:multi_action",title:"$(t) API$(net)",pause:false,columns:4,'
   'body:{type:"minecraft:plain_message",width:300,contents:{text:"Vert souligné : borne actuelle · Or : déjà câblée (survolez pour voir l\'appareil).",color:"gray"}},'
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
   "function elec:sch/name_show with storage elec:sch g")
fn("sch/name_show",
   '$dialog show @s {type:"minecraft:multi_action",title:"Nommer l\'appareil",pause:false,columns:1,inputs:[$(I)],'
   'body:{type:"minecraft:plain_message",width:300,contents:{text:"Opérateur : tapez le nom puis « Valider ».\\n'
   'Tout joueur : renommez une étiquette (name tag) à l\'enclume, puis clic droit sur l\'appareil avec. '
   'Un appareil renommé à l\'enclume avant d\'être posé garde son nom.",color:"gray"}},'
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
patch("place/run", "execute as @e[type=minecraft:marker,tag=elec.new] at @s run function elec:place/setup",
      "data remove storage elec:sch nm\n"
      "execute if data entity @s CustomName run data modify storage elec:sch nm set string entity @s CustomName\n"
      "execute as @e[type=minecraft:marker,tag=elec.new] at @s run function elec:place/setup")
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
   '$dialog show @s {type:"minecraft:multi_action",title:"$(title)",pause:false,columns:8,'
   'body:[{type:"minecraft:plain_message",width:290,contents:{text:"$(hint)\\nEn vert souligné : réglage actuel.",color:"gray"}},'
   '{type:"minecraft:plain_message",width:290,contents:{text:"⚡ Branchement et nom : schéma de l\'installation ▸",color:"aqua",underlined:true,'
   'click_event:{action:"run_command",command:"/trigger elec.sca set 9"}}}],'
   'actions:$(acts),exit_action:{label:"Fermer"}}')
# the menu button (trigger elec.sca set 1) is in lang.py, which writes the menu

# ---------------------------------------------------------------- notice
_i = NOTICE.index(next(p for p in NOTICE if p.startswith("§l3. Câblage")))
NOTICE[_i + 1:_i + 1] = ["§lSchéma§r\nOutil Schéma, clic droit : l'appareil au centre, son amont au-dessus, ce qu'il alimente "
                         "en dessous. Clic : recentrer.\n+ : brancher dessus un appareil proche.\n⚡ Brancher : choisir son amont.\n"
                         "✎ Nommer · ☰ Vue complète."]
js("data/elec/loot_table/item/notice.json", {"pools": [{"rolls": 1, "entries": [
    {"type": "minecraft:item", "name": "minecraft:written_book", "modifier": [
        {"type": "minecraft:set_components", "components": {"minecraft:written_book_content": {
            "title": "Notice électricien", "author": "Électricien Réaliste", "pages": NOTICE}}}]}]}]})
