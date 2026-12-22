# =====================================================================  BIG HOSPITAL LOADS (1.7)
# Executed by gen_dp.py after secours.py.
#
# Three-phase 400 V loads of a hospital: air-cooled chiller (gfroid), air handling unit (cta), MRI (irm), CT
# scanner (scanner), steam steriliser (sterilo), combi oven (four), server rack (baie), lift machine (ascenseur).
# They are ordinary loads (tag elec.out, elec.v400): their power is GROS_VA (grid/gros_va, split on the three
# phases), they run on a PLC output or direct on the board of their network. Placed, they are wired direct on
# the nearest board (a hospital does not drive its chiller from a PLC output), and they fill their real footprint.
# Status screen on their front (1.8; above them in 1.7): running (kVA, A per phase), off, or no voltage; the lens lights green when running.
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

# =====================================================================  SERVER RACKS (1.8)
# A rack holds real servers: they boot when the power comes (POST, fans at full speed), their load follows their
# activity (busy by day, backups at night), they shut down cleanly on request (sneak + right-click) and lose
# their power hard when the supply fails: that is what a UPS is for. elec.st: 0 off, 1 starting, 2 running,
# 3 shutting down, 4 servers shut down (standby, the rack still powered). elec.cause 1: the last stop was a hard
# one (the next start checks the disks, longer). elec.itw: the power drawn (VA), elec.pct: the activity (%).
from geom import RACK_DEV, PARTS, GROS_LENS
RACK_PM = {"baie": 80, "baie_sto": 50, "baie_res": 30}         # full load / 100 (VA)
RACK_BASE = {"baie": 45, "baie_sto": 75, "baie_res": 80}       # % of full load with no activity (idle servers, spinning disks)
RACK_ACT = {"baie": "CPU", "baie_sto": "disques", "baie_res": "trafic"}
# activity aimed at, hour by hour: busy by day; the storage runs the backups at night
RACK_HOUR = {"c": [28, 28, 28, 28, 28, 30, 40, 60, 75, 75, 75, 75, 65, 65, 75, 75, 75, 75, 60, 45, 45, 45, 35, 35],
             "s": [88, 88, 88, 88, 88, 60, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 50, 88, 88],
             "n": [20, 20, 20, 20, 20, 25, 35, 55, 70, 70, 70, 70, 60, 60, 70, 70, 70, 70, 55, 40, 40, 40, 30, 30]}
RACK_TG = {"baie": "c", "baie_sto": "s", "baie_res": "n"}
T_BOOT, T_BOOT_FSCK, T_STOP = 48, 80, 20                       # steps of 10 ticks: 24 s, 40 s, 10 s
RSEL = "@e[type=minecraft:marker,tag=elec.{t}]"
F["data/elec/function/grid/init.mcfunction"] += ("scoreboard objectives add elec.itw dummy\n"
                                                  "scoreboard objectives add elec.crash dummy\n"
                                                  "scoreboard players set #693 elec 693\n")

# placement: a new rack is off and starts as soon as it is powered
F["data/elec/function/gros/def.mcfunction"] += "".join(f"execute if entity @s[tag=elec.{t}] run tag @s add elec.rack\n" for t in RACK_DEV) + (
    "execute if entity @s[tag=elec.rack] run function elec:rack/init\n")
fn("rack/init",
   "scoreboard players set @s elec.st 0",
   "scoreboard players set @s elec.tmr 0",
   "scoreboard players set @s elec.pct 40",
   "scoreboard players set @s elec.itw 0",
   "scoreboard players set @s elec.cause 0",
   "scoreboard players set @s elec.crash 0")
# racks placed with 1.7: tag, state, the light overlay they lack, the status bar moved to the top of the door
_LEDP = next(p for p in PARTS["baie"] if p["tag"] == "elec.leds")
_LENSC, _LENSS = GROS_LENS["baie"]
fn("rack/migrate",
   "tag @s add elec.rack",
   "function elec:rack/init",
   "scoreboard players operation #uid elec = @s elec.uid",
   "data modify storage elec:tmp rot set from entity @s Rotation",
   summon_part(_LEDP),
   "execute as @e[type=minecraft:item_display,tag=elec.leds,tag=elec.new,distance=..0.1] run function elec:place/adopt",
   "execute as @e[type=minecraft:block_display,tag=elec.lens,distance=..0.1] if score @s elec.uid = #uid elec run "
   f"data merge entity @s {{transformation:{block_tf(_LENSC, _LENSS, (0, 0, 0, 1))}}}")

# every 10 ticks (grid/slow): the hour's activity, then each loaded rack
F["data/elec/function/grid/slow.mcfunction"] += (
    "execute store result score #rh elec run time query time\n"
    "scoreboard players operation #rh elec /= #1000 elec\n"
    "scoreboard players add #rh elec 6\n"
    "scoreboard players operation #rh elec %= #24 elec\n"
    "scoreboard players set #rkm elec 0\n"
    "execute if entity @e[type=minecraft:marker,tag=elec.gros,limit=1] run function elec:rack/hour\n" +
    "".join(f"execute as {RSEL.format(t=t)} at @s run function elec:rack/tick\n" for t in RACK_DEV))
fn("rack/hour", [f"execute if score #rh elec matches {h} run scoreboard players set #tg{k} elec {v}"
                 for k, vals in RACK_HOUR.items() for h, v in enumerate(vals)])
fn("rack/tick",
   "execute unless entity @s[tag=elec.rack] run function elec:rack/migrate",
   "function elec:rack/edge",
   "execute if score @s elec.st matches 1 run function elec:rack/booting",
   "execute if score @s elec.st matches 2 run function elec:rack/act",
   "execute if score @s elec.st matches 3 run function elec:rack/stopping",
   "function elec:rack/va",
   # fans: full speed while starting, steady hum in service (the room of a few racks is loud)
   "execute if score #m40 elec matches 5 if score @s elec.st matches 1 run " + snd("baie.marche", 0.9, 1.3, "@a[distance=..16]"),
   "execute if score #m40 elec matches 5 if score @s elec.st matches 2..3 run " + snd("baie.marche", 0.55, 1, "@a[distance=..16]"))
# the supply came or went (also called at once when the output changes)
fn("rack/edge",
   "execute unless score @s elec.sig matches 1 if score @s elec.st matches 1..3 run return run function elec:rack/lost",
   "execute unless score @s elec.sig matches 1 if score @s elec.st matches 4 run return run function elec:rack/set {n:0}",
   "execute if score @s elec.sig matches 1 if score @s elec.st matches 0 run function elec:rack/boot")
F["data/elec/function/dev/out_chg.mcfunction"] += "execute if entity @s[tag=elec.rack] run function elec:rack/edge\n"
fn("rack/boot",
   "function elec:rack/set {n:1}",
   f"scoreboard players set @s elec.tmr {T_BOOT}",
   f"execute if score @s elec.cause matches 1 run scoreboard players set @s elec.tmr {T_BOOT_FSCK}",
   snd("baie.demarrage", 1.0, 1, "@a[distance=..16]"),
   "function elec:gros/vis")
fn("rack/booting",
   "scoreboard players remove @s elec.tmr 1",
   "execute if score @s elec.tmr matches ..0 run function elec:rack/up")
fn("rack/up",
   "scoreboard players set @s elec.cause 0",
   "scoreboard players set @s elec.pct 30",
   "function elec:rack/set {n:2}")
fn("rack/stopping",
   "scoreboard players remove @s elec.tmr 1",
   "execute if score @s elec.tmr matches ..0 run " + snd("baie.arret", 0.6, 1, "@a[distance=..16]"),
   "execute if score @s elec.tmr matches ..0 run function elec:rack/set {n:4}")
# hard power loss: the servers stop at once, without closing their files
fn("rack/lost",
   "scoreboard players set @s elec.cause 1",
   "scoreboard players add @s elec.crash 1",
   snd("baie.arret", 1.0, 1, "@a[distance=..16]"),
   "function elec:rack/set {n:0}",
   "execute if score #rkm elec matches 0 run " + tell(
       "@a[distance=..32]", tc("⚠ Coupure brutale de la baie informatique : ", "red"),
       tc("les serveurs se sont arrêtés sans être éteints (fichiers ouverts, risque de perte de données). "
          "Une baie se secourt par un onduleur ; avant une consignation, arrêtez-les proprement (Maj + clic droit).", "gold")),
   "scoreboard players set #rkm elec 1")
# activity: random walk pulled toward the hour's target
fn("rack/act",
   [f"execute if entity @s[tag=elec.{t}] run scoreboard players operation #tg elec = #tg{RACK_TG[t]} elec" for t in RACK_DEV],
   "execute store result score #rr elec run random value -6..6",
   "scoreboard players operation @s elec.pct += #rr elec",
   "scoreboard players operation #d elec = #tg elec",
   "scoreboard players operation #d elec -= @s elec.pct",
   "scoreboard players operation #d elec /= #8 elec",
   "scoreboard players operation @s elec.pct += #d elec",
   "execute if score @s elec.pct matches ..2 run scoreboard players set @s elec.pct 3",
   "execute if score @s elec.pct matches 100.. run scoreboard players set @s elec.pct 99")
# power drawn: idle share + activity share while running, 70 % while starting (fans at full speed), 3 % on standby
fn("rack/va",
   [f"execute if entity @s[tag=elec.{t}] run scoreboard players set #pm elec {RACK_PM[t]}" for t in RACK_DEV],
   [f"execute if entity @s[tag=elec.{t}] run scoreboard players set #pb elec {RACK_BASE[t]}" for t in RACK_DEV],
   "scoreboard players set #x elec 0",
   "execute if score @s elec.st matches 1 run scoreboard players set #x elec 70",
   "execute if score @s elec.st matches 3 run scoreboard players set #x elec 55",
   "execute if score @s elec.st matches 4 run scoreboard players set #x elec 3",
   "execute if score @s elec.st matches 2 run function elec:rack/va_run",
   "execute store result score @s elec.itw run scoreboard players operation #x elec *= #pm elec")
fn("rack/va_run",
   "scoreboard players set #x elec 100",
   "scoreboard players operation #x elec -= #pb elec",
   "scoreboard players operation #x elec *= @s elec.pct",
   "scoreboard players operation #x elec /= #100 elec",
   "scoreboard players operation #x elec += #pb elec")
fn("rack/set",
   "$scoreboard players set @s elec.st $(n)",
   "scoreboard players set @s elec.tmr 0",
   "function elec:rack/va",
   "scoreboard players operation #uid elec = @s elec.uid",
   "data modify storage elec:scr rk set value {m:\"baie\",s:\"off\"}",
   [f"execute unless score @s elec.st matches 0 if entity @s[tag=elec.{t}] run data modify storage elec:scr rk.m set value \"{t}\"" for t in RACK_DEV],
   "execute if score @s elec.st matches 1 run data modify storage elec:scr rk.s set value \"boot\"",
   "execute if score @s elec.st matches 2..3 run data modify storage elec:scr rk.s set value \"on\"",
   "execute if score @s elec.st matches 4 run data modify storage elec:scr rk.s set value \"veille\"",
   "function elec:rack/lights with storage elec:scr rk",
   "function elec:gros/vis")
fn("rack/lights",
   "$execute as @e[type=minecraft:item_display,tag=elec.leds,distance=..0.1] if score @s elec.uid = #uid elec run "
   "data modify entity @s item.components.\"minecraft:item_model\" set value \"elec:$(m)_$(s)\"",
   "execute as @e[type=minecraft:item_display,tag=elec.leds,distance=..0.1] if score @s elec.uid = #uid elec run "
   "data merge entity @s {brightness:{sky:15,block:15}}")

# status screen on the rack door
fpatch("gros/vis", "function elec:dev/pwr with entity @s data",
       "function elec:dev/pwr with entity @s data\nexecute if entity @s[tag=elec.rack] run return run function elec:rack/vis")
fn("rack/vis",
   "execute store result storage elec:scr rk.cd int 1 run scoreboard players get @s elec.tmr",
   "execute store result storage elec:scr rk.cd int 0.5 run scoreboard players get @s elec.tmr",
   "execute store result storage elec:scr rk.p int 1 run scoreboard players get @s elec.pct",
   "scoreboard players operation #x elec = @s elec.itw",
   "scoreboard players operation #x elec /= #100 elec",
   "scoreboard players operation #y elec = #x elec",
   "scoreboard players operation #y elec %= #10 elec",
   "execute store result storage elec:scr rk.kd int 1 run scoreboard players get #y elec",
   "execute store result storage elec:scr rk.kv int 0.1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.itw",
   "scoreboard players add #x elec 346",
   "execute store result storage elec:scr rk.a int 1 run scoreboard players operation #x elec /= #693 elec",
   [f"execute if entity @s[tag=elec.{t}] run data modify storage elec:scr rk.l set value \"{RACK_ACT[t]}\"" for t in RACK_DEV],
   "data modify storage elec:scr st set value []",
   "execute if score @s elec.st matches 2 run function elec:rack/v_run with storage elec:scr rk",
   "execute if score @s elec.st matches 1 unless score @s elec.cause matches 1 run function elec:rack/v_boot with storage elec:scr rk",
   "execute if score @s elec.st matches 1 if score @s elec.cause matches 1 run function elec:rack/v_fsck with storage elec:scr rk",
   "execute if score @s elec.st matches 3 run function elec:rack/v_stop with storage elec:scr rk",
   "execute if score @s elec.st matches 4 run function elec:rack/v_veille with storage elec:scr rk",
   "execute if score @s elec.st matches 0 if score @s elec.pwr matches 1 run " + S_("■ ARRÊT\nsortie de l'automate à 0", "#9AA0AE"),
   "execute if score @s elec.st matches 0 unless score @s elec.pwr matches 1 run " + S_("✖ HORS TENSION", "#F04838"),
   "execute if score @s elec.st matches 0 if score @s elec.cause matches 1 run " + S_("\n⚠ serveurs arrêtés brutalement", "gold"),
   "execute if score @s elec.lock matches 1.. run " + S_("\n⚠ CONSIGNÉ", "yellow", bold=True),
   f"execute {TSELG.format(tag='stat').replace(' set value', ' set from storage elec:scr st')}",
   f"execute if score @s elec.st matches 2 {BSELG.format(tag='lens')} " + '{block_state:{id:"minecraft:lime_concrete"},brightness:{sky:15,block:15}}',
   f"execute if score @s elec.st matches 1 {BSELG.format(tag='lens')} " + '{block_state:{id:"minecraft:orange_concrete"},brightness:{sky:15,block:15}}',
   f"execute if score @s elec.st matches 3..4 {BSELG.format(tag='lens')} " + '{block_state:{id:"minecraft:yellow_concrete"},brightness:{sky:15,block:15}}',
   f"execute if score @s elec.st matches 0 {BSELG.format(tag='lens')} " + '{block_state:{id:"minecraft:gray_concrete"},brightness:{sky:0,block:0}}')
fn("rack/v_run", mtxt("▶ EN SERVICE · $(l) $(p) %\n", "#60DE5C"), mtxt("$(kv),$(kd) kVA · $(a) A par phase", "#C8CCD6"))
fn("rack/v_boot", mtxt("⏱ DÉMARRAGE DES SERVEURS · $(cd) s\n", "#FFB040"), mtxt("ventilateurs à fond · $(kv),$(kd) kVA", "#C8CCD6"))
fn("rack/v_fsck", mtxt("⏱ REDÉMARRAGE APRÈS COUPURE · $(cd) s\n", "#FFB040"), mtxt("vérification des disques · $(kv),$(kd) kVA", "#C8CCD6"))
fn("rack/v_stop", mtxt("⏻ ARRÊT PROPRE · $(cd) s\n", "#FFCC1A"), S_("les serveurs ferment leurs fichiers", "#C8CCD6"))
fn("rack/v_veille", S_("○ SERVEURS ÉTEINTS (veille)\n", "#FFCC1A"), mtxt("clic droit : démarrer · $(kv),$(kd) kVA", "#C8CCD6"))

# right-click: what it does; sneak + right-click: clean shutdown; right-click on standby: start
fpatch("gros/use", "function elec:gros/vis\n", "function elec:gros/vis\nexecute if entity @s[tag=elec.rack] run return run function elec:rack/use\n")
fn("rack/use",
   sneak_flag(),
   "execute if score #sn elec matches 1 if score @s elec.st matches 2 run return run function elec:rack/shutdown",
   "execute if score @s elec.st matches 4 if score @s elec.sig matches 1 run return run function elec:rack/boot",
   "execute if score @s elec.st matches 1 run return run " + bar(ACTOR, "Les serveurs démarrent : attendez la fin du démarrage.", "gold"),
   "execute if score @s elec.st matches 3 run return run " + bar(ACTOR, "Arrêt propre en cours : les serveurs ferment leurs fichiers.", "gold"),
   "execute if score @s elec.st matches 2 run return run function elec:rack/use_run with storage elec:scr rk",
   "execute if score @s elec.cause matches 1 run return run " + bar(ACTOR, "Serveurs arrêtés brutalement : ils vérifieront leurs disques au retour de la tension.", "red"),
   "execute if score @s elec.pwr matches 1 run return run " + bar(ACTOR, "À l'arrêt : la sortie de l'automate qui la commande est à 0.", "gray"),
   "return run " + bar(ACTOR, "Hors tension : fermez le disjoncteur du tableau de son réseau.", "red"))
fn("rack/use_run", "$" + bar(ACTOR, "En service : $(l) $(p) %, $(kv),$(kd) kVA, $(a) A par phase · Maj + clic droit : arrêt propre des serveurs", "aqua"))
fn("rack/shutdown",
   "function elec:rack/set {n:3}",
   f"scoreboard players set @s elec.tmr {T_STOP}",
   "function elec:gros/vis",
   bar(ACTOR, "Arrêt propre : les serveurs s'éteignent en 10 s. Vous pourrez ensuite couper la baie sans risque.", "yellow"))
# power drawn by a rack (grid, clamp meter): its own, set above
fpatch("grid/gros_va", "execute if entity @s[tag=elec.gfroid]",
       "execute if entity @s[tag=elec.rack] run return run scoreboard players operation #w elec = @s elec.itw\nexecute if entity @s[tag=elec.gfroid]")
