# =====================================================================  BIG HOSPITAL LOADS (1.7)
# Executed by gen_dp.py after secours.py.
#
# Three-phase 400 V loads of a hospital: air-cooled chiller (gfroid), air handling unit (cta), MRI (irm), CT
# scanner (scanner), steam steriliser (sterilo), combi oven (four), server rack (baie), lift machine (ascenseur).
# They are ordinary loads (tag elec.out, elec.v400): their power is GROS_VA (grid/gros_va, split on the three
# phases), they run on a PLC output or direct on the board of their network. Placed, they are wired direct on
# the nearest board (a hospital does not drive its chiller from a PLC output), and they fill their real footprint.
# Status screen above them: running (kVA, A per phase), off, or no voltage; the lens lights green when running.
from geom import GROS_DEV, GROS_VA, FOOT, HIT_H

GR_R = "..3.5"                                  # parts up to 2.1 blocks high on a 3 x 2 footprint
TSELG = TSEL.replace("distance=..2]", f"distance={GR_R}]")
BSELG = BSEL.replace("distance=..2]", f"distance={GR_R}]")
assert TSELG != TSEL and BSELG != BSEL
GROS_A = {t: round(va / (3 ** 0.5 * 400)) for t, va in GROS_VA.items()}

# ---------------------------------------------------------------- placement: tag, direct on the nearest board, footprint
fpatch("place/setup", "execute if entity @s[tag=elec.out,tag=!elec.v24] run function elec:place/def_dir",
       "".join(f"execute if entity @s[tag=elec.{t}] run tag @s add elec.gros\n" for t in GROS_DEV) +
       "execute if entity @s[tag=elec.out,tag=!elec.v24,tag=!elec.gros] run function elec:place/def_dir\n"
       "execute if entity @s[tag=elec.gros] run function elec:gros/def")
fn("gros/def",
   "scoreboard players set @s elec.dir 1",
   "scoreboard players set #n elec 1",
   "execute as @e[type=minecraft:marker,tag=elec.cof,tag=!elec.new,sort=nearest,limit=1,distance=..64] run scoreboard players operation #n elec = @s elec.net",
   "scoreboard players operation @s elec.net = #n elec",
   "execute store result entity @s data.net int 1 run scoreboard players get #n elec",
   "execute as @a[tag=elec.placer] run " + tell(
       "@s", tc("Gros équipement câblé en direct sur le réseau n°", "aqua"), sc("#n"),
       tc(" : il démarre dès que le disjoncteur de son tableau est fermé. Prévoyez le calibre (pince : courant par phase).", "gray")),
   "function elec:gros/vis")


def _foot(t):
    xs, zs, layers = FOOT[t]
    return [(x, y, z) for x in xs for z in zs for y in range(layers) if (x, y, z) != (0, 0, 0)]


for _t in GROS_DEV:
    F[f"data/elec/function/place/t/{_t}.mcfunction"] += "".join(
        f"execute rotated as @s positioned ^{x} ^{y} ^{z} if block ~ ~ ~ minecraft:air run setblock ~ ~ ~ minecraft:barrier\n"
        for x, y, z in _foot(_t)) + "".join(
        f"execute rotated as @s positioned ^{x} ^-0.5 ^{z} run summon minecraft:interaction ~ ~ ~ "
        f'{{Tags:["elec.part","elec.hit","elec.new"],width:1.0f,height:{HIT_H[_t]}f,response:1b}}\n'
        for x, y, z in _foot(_t) if y == 0)
    fn(f"gros/unfoot/{_t}", [f"execute rotated as @s positioned ^{x} ^{y} ^{z} if block ~ ~ ~ minecraft:barrier run setblock ~ ~ ~ minecraft:air"
                             for x, y, z in _foot(_t)])
_h = "execute if entity @s[tag=elec.tgbt] as @e[type=minecraft:interaction,tag=elec.hit,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s height set value 2.0f\n"
fpatch("place/setup", _h, _h + "".join(_h.replace("elec.tgbt]", f"elec.{t}]").replace("2.0f", f"{HIT_H[t]}f") for t in GROS_DEV))
fpatch("place/setup", "execute as @e[tag=elec.part,tag=elec.new,distance=..2] run function elec:place/adopt",
       "execute as @e[tag=elec.part,tag=elec.new,distance=..2] run function elec:place/adopt\n"
       f"execute if entity @s[tag=elec.gros] as @e[tag=elec.part,tag=elec.new,distance={GR_R}] run function elec:place/adopt")
fpatch("comp/dismantle", "execute if entity @s[tag=elec.solid] run setblock ~ ~ ~ minecraft:air",
       "execute if entity @s[tag=elec.solid] run setblock ~ ~ ~ minecraft:air\n" +
       "".join(f"execute if entity @s[tag=elec.{t}] run function elec:gros/unfoot/{t}\n" for t in GROS_DEV) +
       f"execute if entity @s[tag=elec.gros] as @e[tag=elec.part,distance={GR_R}] if score @s elec.uid = #uid elec run kill @s")

# ---------------------------------------------------------------- status screen and lens
_RUN = {t: f'{{text:"",extra:[{{text:"▶ EN MARCHE\\n",color:"#60DE5C"}},{{text:"{GROS_VA[t] // 1000} kVA · {GROS_A[t]} A par phase",color:"#C8CCD6"}}]}}'
        for t in GROS_DEV}
fn("gros/vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "function elec:dev/pwr with entity @s data",
   [f"execute if entity @s[tag=elec.{t}] if score @s elec.sig matches 1 {TSELG.format(tag='stat')} {_RUN[t]}" for t in GROS_DEV],
   "execute unless score @s elec.sig matches 1 if score @s elec.pwr matches 1 " + TSELG.format(tag="stat") +
   ' {text:"■ ARRÊT\\nsortie de l\'automate à 0",color:"#9AA0AE"}',
   "execute unless score @s elec.sig matches 1 unless score @s elec.pwr matches 1 " + TSELG.format(tag="stat") +
   ' {text:"✖ HORS TENSION",color:"#F04838"}',
   f"execute if score @s elec.sig matches 1 {BSELG.format(tag='lens')} " + '{block_state:{id:"minecraft:lime_concrete"},brightness:{sky:15,block:15}}',
   f"execute unless score @s elec.sig matches 1 {BSELG.format(tag='lens')} " + '{block_state:{id:"minecraft:gray_concrete"},brightness:{sky:0,block:0}}')
F["data/elec/function/dev/out_chg.mcfunction"] += "execute if entity @s[tag=elec.gros] run function elec:gros/vis\n"
F["data/elec/function/grid/slow.mcfunction"] += "execute as @e[type=minecraft:marker,tag=elec.gros] at @s if entity @a[distance=..24] run function elec:gros/vis\n"
F["data/elec/function/grid/vis_any.mcfunction"] += "execute if entity @s[tag=elec.gros] run function elec:gros/vis\n"
F["data/elec/function/lbl/upd.mcfunction"] += "execute if entity @s[tag=elec.gros] run function elec:gros/vis\n"

# ---------------------------------------------------------------- right-click: what it is, what it draws
fpatch("comp/use", "execute if entity @s[tag=elec.source] run return run function elec:use/source",
       "execute if entity @s[tag=elec.source] run return run function elec:use/source\n"
       "execute if entity @s[tag=elec.gros] run return run function elec:gros/use")
fn("gros/use",
   "function elec:dev/pwr with entity @s data",
   "function elec:gros/vis",
   [f"execute if entity @s[tag=elec.{t}] if score @s elec.sig matches 1 run return run " +
    bar(ACTOR, f"{TYPES[t]['name']} : en marche, {GROS_A[t]} A par phase sur le réseau", "aqua") for t in GROS_DEV],
   "execute if score @s elec.pwr matches 1 run return run " + bar(ACTOR, "À l'arrêt : la sortie de l'automate qui le commande est à 0.", "gray"),
   "return run " + bar(ACTOR, "Hors tension : fermez le disjoncteur du tableau de son réseau.", "red"))
