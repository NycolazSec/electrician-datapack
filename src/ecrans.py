# =====================================================================  STATUS SCREENS (1.8)
# Up to 1.7 the status of the big devices (substation, backup power, hospital loads, motor label) was a text floating
# above them, turned towards the player. Since 1.8 it is a flat screen fixed on the device front (geom.SCREEN).
# Devices placed before 1.8 get their screen the first time grid/slow sees them loaded; the tag elec.v18 marks
# the devices already done (new ones go through it once, the merge then changes nothing).
from geom import SCREEN

_SCR = {t: next(p for p in PARTS[t] if p.get("tag") == "elec.stat") for t in SCREEN}
_SCR["moteur"] = next(p for p in PARTS["moteur"] if p.get("tag") == "elec.lbl")


def _scr_merge(p):
    lq = quat_axis((1, 0, 0), p["rotx"]) if p.get("rotx") else (0, 0, 0, 1)
    s = p["scale"]
    return (f'data merge entity @s {{billboard:"fixed",line_width:{p["lw"]},'
            f'transformation:{tf(p["c"], (s, s, s), lq)}}}')


fn("scr/migrate",
   "tag @s add elec.v18",
   "scoreboard players operation #uid elec = @s elec.uid",
   [f"execute if entity @s[tag=elec.{t}] as @e[type=minecraft:text_display,tag={p['tag']},distance=..0.1] "
    f"if score @s elec.uid = #uid elec run {_scr_merge(p)}" for t, p in _SCR.items()])
F["data/elec/function/grid/slow.mcfunction"] += (
    "execute as @e[type=minecraft:marker,tag=elec.comp,tag=!elec.v18] at @s run function elec:scr/migrate\n")
