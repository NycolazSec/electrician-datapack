# =====================================================================  INDUSTRIAL POWER: MOTOR STARTERS, DISTRIBUTION CABINET
# Executed by gen_dp.py after prot.py.
#
# Motor starters (tag elec.drv): direct starter (motor circuit breaker or thermal overload relay + contactor),
# star-delta starter, soft starter, variable speed drive. A starter is wired like an output (API n°, terminal Q):
# its coil / run command is the PLC output, and it drives every motor (moteur, conv) wired on the same output.
# Each tick, after the PLC scan, the starter reads its command, runs its sequence, computes the motor current
# (factor of the rated current In, in %) and the apparent power drawn from the network (factor of the rated
# VA, in %), protects the motor (thermal class 10, magnetic 13 x Ir for the motor circuit breaker, electronic
# trips of the soft starter and of the drive) and pushes run / power / speed to its motors.
#   direct        6 x In for 1 s, then In
#   star-delta    2 x In in star (time setting), open transition, 3 x In peak in delta, then In
#   soft starter  3 x In during the ramp, then the by-pass contactor closes
#   drive         speed = f / 50 Hz with acceleration / deceleration ramps; motor current 1.2 x In while
#                 accelerating; network side: P proportional to the speed, cos phi 0.95 (84 % of the VA at 50 Hz)
# A motor whose shaft is jammed by a block (rotor bloqué) draws 6 x In: the thermal relay must trip before the
# winding burns (15 s). The breaker of a board protects the cable, not the motor.
#
# Distribution cabinet (tag elec.armoire, also elec.cof): a head breaker Q0 (same protections as the modular board)
# and four feeder breakers D1..D4. A device wired on a feeder (tournevis: "départ") is powered only when its
# feeder is closed, and its load is added to the feeder: an overload trips the feeder alone (selectivity).
from geom import DRIVES, DMOT_POS, ETOILE_X, ARM_MODS, ARM_HIT, ARM_ZR, PARTS as _PARTS

IRM = [10, 16, 19, 25, 33, 40, 63, 100]        # thermal setting Ir of the starters (0.1 A)
YS = [2, 3, 5, 8]                               # star-delta: time in star (s)
RPS = [2, 5, 10]                                # soft starter: ramp (s)
HZ = [10, 20, 30, 40, 50, 60]                   # drive: frequency (Hz)
RV = [1, 3, 5, 10]                              # drive: acceleration / deceleration ramp (s)
IN_MOT = {"moteur": 33, "conv": 19}             # rated current of the motors (0.1 A)
VA_MOT = {"moteur": 2315, "conv": 1333}
USAGE = ["Éclairage", "Prises", "Moteurs", "Chauffage", "Automatisme", "Borne VE", "Réserve"]
FCAL = [2, 6, 10, 16, 20, 25, 32, 40, 50, 63]   # feeder breakers (A)
FDEF = ((10, 2, 0), (16, 2, 1), (16, 3, 2), (20, 2, 3))   # default (rating, curve, usage) of D1..D4
CURVE_K = {1: 5, 2: 10, 3: 20}
MOTS = "@e[type=minecraft:marker,tag=elec.out,tag=elec.v400]"   # motors and conveyors
SAME_Q = "if score @s elec.net = #dn elec if score @s elec.ch = #dc elec"
DRV_OBJ = ["elec.dtk", "elec.dsig", "elec.dfn", "elec.spd", "elec.spx", "elec.lk", "elec.mth", "elec.acc", "elec.dep", "elec.prt",
           "elec.irm", "elec.ys", "elec.rp", "elec.hz", "elec.rv", "elec.rst", "elec.fbm", "elec.fbd", "elec.ltm", "elec.part",
           "elec.fsel", "elec.amn", "elec.fa"]
ARM_OBJ = [f"elec.f{k}{d}" for k in "scvuhipqx" for d in range(1, 5)]
F["data/elec/function/grid/init.mcfunction"] += "".join(f"scoreboard objectives add {o} dummy\n" for o in DRV_OBJ + ARM_OBJ) + \
    "".join(f"scoreboard players set #{c} elec {c}\n" for c in (3, 5, 12, 13, 20, 84, 200, 230))
TSEL = "as @e[type=minecraft:text_display,tag=elec.{tag},distance=..2] if score @s elec.uid = #uid elec run data modify entity @s text set value"
BSEL = "as @e[type=minecraft:block_display,tag=elec.{tag},distance=..2] if score @s elec.uid = #uid elec run data merge entity @s"
ISEL2 = "as @e[type=minecraft:item_display,tag=elec.{tag},distance=..2] if score @s elec.uid = #uid elec run data merge entity @s"
QNAME = "API$(net) · Q$(c1)"


def flag(tag, block, lit):
    b = "{sky:15,block:15}" if lit else "{sky:0,block:0}"
    return f'{BSEL.format(tag=tag)} {{block_state:{{id:"minecraft:{block}"}},brightness:{b}}}'


# ---------------------------------------------------------------- tick hooks
patch("tick", "execute as @e[type=minecraft:marker,tag=elec.in] at @s run function elec:dev/in",
      "execute as @e[type=minecraft:marker,tag=elec.in] at @s run function elec:dev/in\n"
      "execute as @e[type=minecraft:marker,tag=elec.drv] run function elec:drv/fb")
patch("tick", "execute as @e[type=minecraft:marker,tag=elec.api] at @s run function elec:plc/tick",
      "execute as @e[type=minecraft:marker,tag=elec.api] at @s run function elec:plc/tick\n"
      "execute as @e[type=minecraft:marker,tag=elec.drv] at @s run function elec:drv/tick")
patch("tick", "execute as @e[type=minecraft:marker,tag=elec.cof] at @s run function elec:grid/cof_prot",
      "execute as @e[type=minecraft:marker,tag=elec.cof] at @s run function elec:grid/cof_prot\n"
      "execute as @e[type=minecraft:marker,tag=elec.armoire] at @s run function elec:arm/prot")
patch("grid/slow", "function elec:flt/reset",
      "function elec:flt/reset\n"
      "execute as @e[type=minecraft:marker,tag=elec.moteur] at @s run function elec:dev/mot_lk")

# auxiliary contacts of the starters, read by the PLC: run (KM 13-14) and fault (97-98)
fn("drv/fb",
   "execute if score @s elec.fbm matches 1.. if score @s elec.sig matches 1 run function elec:drv/fb_m with entity @s data",
   "execute if score @s elec.fbd matches 1.. if score @s elec.st matches 2 run function elec:drv/fb_d with entity @s data")
fn("drv/fb_m", "$scoreboard players set n$(net)i$(im) elec.in 1")
fn("drv/fb_d", "$scoreboard players set n$(net)i$(id) elec.in 1")

# ---------------------------------------------------------------- starter, every tick
fn("drv/tick",
   "function elec:dev/pwr with entity @s data",
   "function elec:drv/cmd with entity @s data",
   "scoreboard players operation #dn elec = @s elec.net",
   "scoreboard players operation #dc elec = @s elec.ch",
   "scoreboard players set #inm elec 0",
   "scoreboard players set #lk elec 0",
   f"execute as {MOTS} {SAME_Q} run function elec:drv/scan",
   "scoreboard players set #run elec 0",
   "execute if score #cmd elec matches 1 if score @s elec.pwr matches 1 if score @s elec.st matches 1 run scoreboard players set #run elec 1",
   "execute if score #run elec matches 1 if score @s elec.sig matches 0 run function elec:drv/start",
   "execute if score #run elec matches 0 if score @s elec.sig matches 1 run function elec:drv/stop",
   "execute if score @s elec.sig matches 1 if score @s elec.tmr matches ..29999 run scoreboard players add @s elec.tmr 1",
   "scoreboard players set #fm elec 0",
   "scoreboard players set #fn elec 0",
   "scoreboard players set #ds elec 0",
   "scoreboard players operation #vk elec = @s elec.sig",
   "execute if score @s elec.st matches 2 run scoreboard players add #vk elec 16",
   "execute if score @s elec.st matches 0 run scoreboard players add #vk elec 32",
   "execute if score @s elec.pwr matches 1 run scoreboard players add #vk elec 128",
   "execute if entity @s[tag=elec.dmot] run function elec:drv/p_dir",
   "execute if entity @s[tag=elec.etoile] run function elec:drv/p_yd",
   "execute if entity @s[tag=elec.progressif] run function elec:drv/p_ss",
   "execute if entity @s[tag=elec.variateur] run function elec:drv/p_vfd",
   # motor current (0.1 A), network current, protection
   "scoreboard players operation @s elec.amp = #inm elec",
   "scoreboard players operation @s elec.amp *= #fm elec",
   "scoreboard players operation @s elec.amp /= #100 elec",
   "scoreboard players operation @s elec.amn = #inm elec",
   "scoreboard players operation @s elec.amn *= #fn elec",
   "scoreboard players operation @s elec.amn /= #100 elec",
   "execute if score @s elec.st matches 1 if score @s elec.amp matches 1.. run function elec:drv/therm",
   "execute unless score @s elec.amp matches 1.. run function elec:drv/cool",
   "execute if score @s elec.st matches 1 if entity @s[tag=elec.dmot] if score @s elec.prt matches 1 run function elec:drv/mag",
   "scoreboard players operation #spd elec = @s elec.spd",
   "scoreboard players operation #dep elec = @s elec.dep",
   f"execute as {MOTS} {SAME_Q} run function elec:drv/push",
   "execute unless score @s elec.last = #vk elec run function elec:drv/vis",
   "execute if entity @s[tag=elec.variateur] if score #m4 elec matches 0 run function elec:drv/vfd_scr")
fn("drv/cmd", "$execute store result score #cmd elec run scoreboard players get n$(net)q$(ch) elec.out")
fn("drv/scan",
   "execute if score @s elec.st matches 3 run return 0",
   [f"execute if entity @s[tag=elec.{t}] run scoreboard players add #inm elec {i}" for t, i in IN_MOT.items()],
   "execute if score @s elec.lk matches 1 run scoreboard players set #lk elec 1")
fn("drv/push",
   "scoreboard players set @s elec.dtk 3",
   "scoreboard players operation @s elec.dsig = #ds elec",
   "scoreboard players operation @s elec.dfn = #fn elec",
   "scoreboard players operation @s elec.spd = #spd elec",
   "execute unless score @s elec.dep = #dep elec run function elec:drv/setdep")
fn("drv/setdep",
   "scoreboard players operation @s elec.dep = #dep elec",
   "execute store result entity @s data.dep int 1 run scoreboard players get #dep elec",
   "function elec:lbl/upd")
fn("drv/start",
   "scoreboard players set @s elec.sig 1",
   "scoreboard players set @s elec.tmr 0",
   "scoreboard players set @s elec.ltm 0",
   "execute if entity @s[tag=elec.dmot] run " + snd("contacteur.on", 0.9, 1, "@a[distance=..16]"),
   "execute if entity @s[tag=elec.etoile] run " + snd("contacteur.on", 0.9, 1, "@a[distance=..16]"),
   "execute if entity @s[tag=elec.etoile] run " + snd("contacteur.on", 0.7, 0.9, "@a[distance=..16]"),
   "execute if entity @s[tag=elec.progressif] run " + snd("relais", 0.6, 1, "@a[distance=..16]"))
fn("drv/stop",
   "scoreboard players set @s elec.sig 0",
   "scoreboard players set @s elec.tmr 0",
   "execute if entity @s[tag=elec.dmot] run " + snd("contacteur.off", 0.9, 1, "@a[distance=..16]"),
   "execute if entity @s[tag=elec.etoile] run " + snd("contacteur.off", 0.9, 1, "@a[distance=..16]"),
   "execute if entity @s[tag=elec.progressif] run " + snd("contacteur.off", 0.8, 1, "@a[distance=..16]"))

# ---- sequences: #fm motor current, #fn network VA (% of the rated values), elec.spd speed (%), #ds motors energised
fn("drv/p_dir",
   "execute if score @s elec.sig matches 0 run return run scoreboard players set @s elec.spd 0",
   "scoreboard players set #ds elec 1",
   "scoreboard players set #fm elec 100",
   "execute if score @s elec.tmr matches ..20 run scoreboard players set #fm elec 600",
   "execute if score #lk elec matches 1 run scoreboard players set #fm elec 600",
   "scoreboard players operation #fn elec = #fm elec",
   "scoreboard players operation @s elec.spd = @s elec.tmr",
   "scoreboard players operation @s elec.spd *= #5 elec",
   "scoreboard players operation @s elec.spd < #100 elec")
fn("drv/p_yd",
   "execute if score @s elec.sig matches 0 run return run scoreboard players set @s elec.spd 0",
   "scoreboard players set #ds elec 1",
   "scoreboard players operation #ty elec = @s elec.ys",
   "scoreboard players operation #ty elec *= #20 elec",
   "scoreboard players operation #t elec = @s elec.tmr",
   "scoreboard players operation #t elec -= #ty elec",
   "execute if score #t elec matches ..0 run function elec:drv/yd_star",
   "execute if score #t elec matches 1..3 run scoreboard players set @s elec.spd 90",
   "execute if score #t elec matches 1 run " + snd("contacteur.off", 0.8, 1.1, "@a[distance=..16]"),
   "execute if score #t elec matches 4 run " + snd("contacteur.on", 0.9, 0.9, "@a[distance=..16]"),
   "execute if score #t elec matches 4.. run scoreboard players add #vk elec 4",
   "execute if score #t elec matches 4..6 run scoreboard players set #fm elec 300",
   "execute if score #t elec matches 7.. run scoreboard players set #fm elec 100",
   "execute if score #t elec matches 4.. run scoreboard players set @s elec.spd 100",
   "execute if score #t elec matches 4.. if score #lk elec matches 1 run scoreboard players set #fm elec 600",
   "scoreboard players operation #fn elec = #fm elec")
fn("drv/yd_star",
   "scoreboard players add #vk elec 2",
   "scoreboard players set #fm elec 200",
   "scoreboard players operation @s elec.spd = @s elec.tmr",
   "scoreboard players operation @s elec.spd *= #90 elec",
   "scoreboard players operation @s elec.spd /= #ty elec")
fn("drv/p_ss",
   "execute if score @s elec.sig matches 0 run return run scoreboard players set @s elec.spd 0",
   "scoreboard players set #ds elec 1",
   "scoreboard players operation #ty elec = @s elec.rp",
   "scoreboard players operation #ty elec *= #20 elec",
   "scoreboard players operation #t elec = @s elec.tmr",
   "scoreboard players operation #t elec -= #ty elec",
   "execute if score #t elec matches ..0 run function elec:drv/ss_ramp",
   "execute if score #t elec matches 1 if score #lk elec matches 1 run return run function elec:drv/trip_ss",
   "execute if score #t elec matches 1 run " + snd("contacteur.on", 0.8, 1, "@a[distance=..16]"),
   "execute if score #t elec matches 1.. run scoreboard players add #vk elec 8",
   "execute if score #t elec matches 1.. run scoreboard players set #fm elec 100",
   "execute if score #t elec matches 1.. run scoreboard players set @s elec.spd 100",
   "execute if score #t elec matches 1.. if score #lk elec matches 1 run scoreboard players set #fm elec 600",
   "scoreboard players operation #fn elec = #fm elec")
fn("drv/ss_ramp",
   "scoreboard players add #vk elec 64",
   "scoreboard players set #fm elec 300",
   "scoreboard players operation @s elec.spd = @s elec.tmr",
   "scoreboard players operation @s elec.spd *= #100 elec",
   "scoreboard players operation @s elec.spd /= #ty elec",
   "execute if score #m40 elec matches 0 run " + snd("progressif", 0.8, 1, "@a[distance=..16]"))
fn("drv/p_vfd",
   # speed reference (x10 %: 1000 = 50 Hz) and ramps; the drive keeps turning the motor while decelerating
   "scoreboard players set #tg elec 0",
   "execute if score @s elec.sig matches 1 run scoreboard players operation #tg elec = @s elec.hz",
   "scoreboard players operation #tg elec *= #20 elec",
   "scoreboard players set #acc elec 0",
   "execute if score @s elec.spx < #tg elec run scoreboard players set #acc elec 1",
   "execute if score @s elec.spx > #tg elec run scoreboard players set #acc elec -1",
   "execute if score #acc elec matches 1 run scoreboard players operation @s elec.spx += @s elec.rst",
   "execute if score #acc elec matches 1 run scoreboard players operation @s elec.spx < #tg elec",
   "execute if score #acc elec matches -1 run scoreboard players operation @s elec.spx -= @s elec.rst",
   "execute if score #acc elec matches -1 run scoreboard players operation @s elec.spx > #tg elec",
   "execute if score @s elec.spx matches ..0 run return run scoreboard players set @s elec.spd 0",
   "scoreboard players set #ds elec 1",
   "scoreboard players add #vk elec 8",
   "scoreboard players operation @s elec.spd = @s elec.spx",
   "scoreboard players operation @s elec.spd /= #10 elec",
   "scoreboard players set #fm elec 100",
   "execute if score #acc elec matches 1 run scoreboard players set #fm elec 120",
   "execute if score #acc elec matches -1 run scoreboard players set #fm elec 60",
   "scoreboard players operation #fn elec = @s elec.spx",
   "scoreboard players operation #fn elec *= #84 elec",
   "scoreboard players operation #fn elec /= #1000 elec",
   "execute if score #acc elec matches 1 run scoreboard players operation #fn elec *= #12 elec",
   "execute if score #acc elec matches 1 run scoreboard players operation #fn elec /= #10 elec",
   "execute if score #acc elec matches -1 run scoreboard players set #fn elec 0",
   # jammed motor: current limit 1.5 x In, overtorque fault (OLF) after 2 s
   "execute if score #lk elec matches 1 if score @s elec.sig matches 1 run function elec:drv/vfd_lk",
   "execute unless score #lk elec matches 1 run scoreboard players set @s elec.ltm 0",
   "execute if score #m40 elec matches 0 run function elec:drv/vfd_snd")
fn("drv/vfd_lk",
   "scoreboard players set #fm elec 150",
   "scoreboard players set #fn elec 15",
   "scoreboard players add @s elec.ltm 1",
   "execute if score @s elec.ltm matches 40.. run function elec:drv/trip_vfd")
fn("drv/vfd_snd",
   [f"execute if score @s elec.spd matches {lo}..{hi} run " + snd("variateur", 0.7, p, "@a[distance=..16]")
    for lo, hi, p in ((1, 39, 0.7), (40, 69, 0.85), (70, 94, 1), (95, 109, 1.1), (110, 200, 1.2))])

# ---- protection
fn("drv/therm",
   "scoreboard players operation #pct elec = @s elec.amp",
   "scoreboard players operation #pct elec *= #100 elec",
   "scoreboard players operation #pct elec /= @s elec.irm",
   "scoreboard players operation @s elec.pct = #pct elec",
   "execute if score #pct elec matches 105.. run scoreboard players operation @s elec.heat += #pct elec",
   "execute if score #pct elec matches 105.. run scoreboard players remove @s elec.heat 100",
   "execute if score #pct elec matches ..104 run function elec:drv/cool",
   "execute if score @s elec.heat matches 60000.. run function elec:drv/trip_th")
fn("drv/cool",
   "scoreboard players remove @s elec.heat 150",
   "execute if score @s elec.heat matches ..-1 run scoreboard players set @s elec.heat 0")
fn("drv/mag",
   "scoreboard players operation #x elec = @s elec.irm",
   "scoreboard players operation #x elec *= #13 elec",
   "execute if score @s elec.amp >= #x elec run function elec:drv/trip_mag")
fn("drv/trip_th", "scoreboard players set #cause elec 1", "execute if score #lk elec matches 1 run scoreboard players set #cause elec 2",
   "function elec:drv/trip")
fn("drv/trip_mag", "scoreboard players set #cause elec 3", "function elec:drv/trip")
fn("drv/trip_vfd", "scoreboard players set #cause elec 4", "function elec:drv/trip")
fn("drv/trip_ss", "scoreboard players set #cause elec 5", "function elec:drv/trip")
fn("drv/trip",
   "function elec:drv/amps",
   "scoreboard players set @s elec.st 2",
   "scoreboard players operation @s elec.cause = #cause elec",
   "scoreboard players set @s elec.sig 0",
   "scoreboard players set @s elec.tmr 0",
   "scoreboard players set @s elec.spx 0",
   "scoreboard players set @s elec.spd 0",
   "scoreboard players set #ds elec 0",
   "scoreboard players set #fn elec 0",
   "scoreboard players set #vk elec -1",
   "execute if entity @s[tag=elec.dmot] if score @s elec.prt matches 1 run " + snd("disj.trip", 1, 1.1),
   "execute if entity @s[tag=elec.dmot] if score @s elec.prt matches 2 run " + snd("relais", 1, 0.8),
   "execute if entity @s[tag=elec.etoile] run " + snd("relais", 1, 0.8),
   "execute unless entity @s[tag=elec.variateur] run " + snd("contacteur.off", 0.9, 1, "@a[distance=..16]"),
   "execute if entity @s[tag=elec.progressif] run " + snd("cpi.alarme", 0.5, 1.4),
   "execute if entity @s[tag=elec.variateur] run " + snd("cpi.alarme", 0.5, 1.4),
   "particle minecraft:electric_spark ~ ~ ~ 0.15 0.2 0.1 0.2 8",
   [f"execute if score #cause elec matches {c} run function elec:drv/msg{c} with storage elec:scr da" for c in range(1, 6)])
fn("drv/amps",
   "data modify storage elec:scr da set from entity @s data",
   dec("@s elec.amp", "a", "b"), dec("@s elec.irm", "r", "s"),
   "data modify storage elec:scr da.a set from storage elec:scr v.a",
   "data modify storage elec:scr da.b set from storage elec:scr v.b",
   "data modify storage elec:scr da.r set from storage elec:scr v.r",
   "data modify storage elec:scr da.s set from storage elec:scr v.s")
DMSG = {
    1: ("⚡ Surcharge moteur : ", "gold", f"la protection thermique du départ {QNAME} a déclenché (I = $(a),$(b) A pour Ir = $(r),$(s) A). "
        "Cherchez la cause (charge trop lourde, Ir trop bas ?), laissez refroidir puis réarmez (clic droit)."),
    2: ("⚡ Rotor bloqué : ", "gold", f"le moteur ne tourne pas et absorbe 6 × In. La protection thermique du départ {QNAME} l'a coupé "
        "avant que le bobinage ne brûle. Dégagez l'arbre du moteur puis réarmez (clic droit)."),
    3: ("⚡ Déclenchement magnétique : ", "red", f"le disjoncteur-moteur du départ {QNAME} a vu I = $(a),$(b) A ≥ 13 × Ir au démarrage. "
        "Ir est réglé trop bas : réglez-le sur l'intensité nominale de la plaque du moteur (tournevis)."),
    4: ("⚠ Variateur en défaut OLF (surcouple) : ", "red", f"le moteur du départ {QNAME} ne tourne pas malgré la limitation de courant. "
        "Dégagez l'arbre du moteur puis acquittez le défaut (clic droit)."),
    5: ("⚠ Démarreur progressif en défaut : ", "red", f"démarrage trop long sur le départ {QNAME}, le moteur n'a pas atteint sa vitesse "
        "(rotor bloqué ?). Dégagez-le puis acquittez le défaut (clic droit)."),
}
for c, (head, col, body) in DMSG.items():
    fn(f"drv/msg{c}", "$" + tell("@a[distance=..24]", tc(head, col, bold=True), tc(body, "yellow")))

# ---- right click
patch("comp/use", "execute if entity @s[tag=elec.api] run return run function elec:use/api",
      "execute if entity @s[tag=elec.drv] run return run function elec:use/drv\n"
      "execute if entity @s[tag=elec.api] run return run function elec:use/api")
fn("use/drv",
   "execute if score @s elec.st matches 2 if score @s elec.heat matches 30000.. run return run function elec:drv/hot",
   "execute if score @s elec.st matches 2 run return run function elec:drv/reset",
   "execute if entity @s[tag=elec.dmot] if score @s elec.prt matches 1 run return run function elec:drv/gv",
   "function elec:drv/info")
fn("drv/hot",
   snd("bouton.on", 0.6),
   bar(ACTOR, "Le relais est encore chaud : attendez qu'il refroidisse avant de réarmer (quelques secondes).", "gold"))
fn("drv/reset",
   "scoreboard players set @s elec.cause 0",
   "scoreboard players set @s elec.st 1",
   "scoreboard players set @s elec.ltm 0",
   "execute if entity @s[tag=elec.dmot] if score @s elec.prt matches 1 run scoreboard players set @s elec.st 0",
   "execute if score @s elec.st matches 0 run " + snd("disj.off"),
   "execute if score @s elec.st matches 0 run " + bar(ACTOR, "Disjoncteur-moteur réarmé sur O : clic droit pour le remettre sur I.", "yellow"),
   "execute if score @s elec.st matches 1 run " + snd("bouton.on", 0.8),
   "execute if score @s elec.st matches 1 run " + bar(ACTOR, "Réarmé ✔ – le moteur redémarre si la sortie de l'API est à 1.", "yellow"),
   "scoreboard players set @s elec.last -1")
fn("drv/gv",
   "execute if score @s elec.st matches 1 run return run function elec:drv/gv_off",
   "execute if score @s elec.lock matches 1.. run return run " + tell(ACTOR, tc("⚠ DÉPART CONSIGNÉ ", "red", bold=True),
                                                                   tc("– le cadenas bloque le disjoncteur-moteur sur O.", "red")),
   "scoreboard players set @s elec.st 1",
   snd("disj.on"),
   bar(ACTOR, "Disjoncteur-moteur sur I : le contacteur KM1 obéit à la sortie de l'API.", "red"),
   "scoreboard players set @s elec.last -1")
fn("drv/gv_off",
   "scoreboard players set @s elec.st 0",
   snd("disj.off"),
   bar(ACTOR, "Disjoncteur-moteur sur O : moteur séparé du réseau (cadenassable).", "green"),
   "scoreboard players set @s elec.last -1")
fn("drv/info",
   "function elec:drv/amps",
   "execute if score @s elec.sig matches 1 run function elec:drv/info_on with storage elec:scr da",
   "execute if score @s elec.sig matches 0 run function elec:drv/info_off with storage elec:scr da")
fn("drv/info_on", "$" + bar(ACTOR, f"{QNAME} : en marche · I moteur = $(a),$(b) A (Ir = $(r),$(s) A)", "aqua"))
fn("drv/info_off", "$" + bar(ACTOR, f"{QNAME} : à l'arrêt (sortie à 0) · Ir = $(r),$(s) A", "gray"))
# the motor circuit breaker can be padlocked on O
patch("tool/cadenas", "execute unless entity @s[tag=elec.cof] unless entity @s[tag=elec.transfo] unless entity @s[tag=elec.source] run return run",
      "execute unless entity @s[tag=elec.cof] unless entity @s[tag=elec.transfo] unless entity @s[tag=elec.source] unless entity @s[tag=elec.dmot] run return run")
patch("grid/vis_any", "execute if entity @s[tag=elec.cpi] run function elec:cpi/vis",
      "execute if entity @s[tag=elec.cpi] run function elec:cpi/vis\n"
      "execute if entity @s[tag=elec.drv] run scoreboard players set @s elec.last -1")

# ---- displays
KNOB_C = _PARTS["dmot"][0]["c"]
fn("drv/vis",
   "scoreboard players operation @s elec.last = #vk elec",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute if entity @s[tag=elec.dmot] run function elec:drv/vis_dmot",
   "execute if entity @s[tag=elec.etoile] run function elec:drv/vis_yd",
   "execute if entity @s[tag=elec.progressif] run function elec:drv/vis_ss",
   "execute if entity @s[tag=elec.variateur] run function elec:drv/vis_vfd")
fn("drv/vis_dmot",
   [f"execute if score @s elec.prt matches 1 if score @s elec.st matches {st} {ISEL2.format(tag='knob')} "
    f"{{start_interpolation:0,transformation:{tf(KNOB_C, (1, 1, 1), quat_axis((0, 0, 1), a))}}}" for st, a in ((1, 0), (0, 90), (2, 45))],
   "execute if score @s elec.sig matches 1 " + flag("lens", "lime_concrete", True),
   "execute if score @s elec.sig matches 0 " + flag("lens", "black_concrete", False))
fn("drv/vis_yd",
   "scoreboard players operation #b elec = #vk elec",
   "execute if score #b elec matches 128.. run scoreboard players remove #b elec 128",
   "execute if score #b elec matches 64.. run scoreboard players remove #b elec 64",
   "execute if score #b elec matches 32.. run scoreboard players remove #b elec 32",
   "execute if score #b elec matches 16.. run scoreboard players remove #b elec 16",
   "execute if score #b elec matches 8.. run scoreboard players remove #b elec 8",
   "execute if score @s elec.sig matches 1 " + flag("km1", "lime_concrete", True),
   "execute if score @s elec.sig matches 0 " + flag("km1", "black_concrete", False),
   "execute if score #b elec matches 2..3 " + flag("km2", "lime_concrete", True),
   "execute unless score #b elec matches 2..3 " + flag("km2", "black_concrete", False),
   "execute if score #b elec matches 4.. " + flag("km3", "lime_concrete", True),
   "execute unless score #b elec matches 4.. " + flag("km3", "black_concrete", False))
fn("drv/vis_ss",
   "execute if score @s elec.pwr matches 1 unless score @s elec.st matches 2 " + flag("lens", "lime_concrete", True),
   "execute unless score @s elec.pwr matches 1 " + flag("lens", "gray_concrete", False),
   "execute if score @s elec.st matches 2 " + flag("lens", "gray_concrete", False),
   "execute if score @s elec.sig matches 1 " + flag("lens2", "yellow_concrete", True),
   "execute if score @s elec.sig matches 0 " + flag("lens2", "gray_concrete", False),
   "execute if score @s elec.st matches 2 " + flag("lens3", "red_concrete", True),
   "execute unless score @s elec.st matches 2 " + flag("lens3", "gray_concrete", False))
fn("drv/vis_vfd",
   "execute if score @s elec.spx matches 1.. " + flag("lens", "lime_concrete", True),
   "execute unless score @s elec.spx matches 1.. " + flag("lens", "gray_concrete", False),
   "execute if score @s elec.st matches 2 " + flag("lens3", "red_concrete", True),
   "execute unless score @s elec.st matches 2 " + flag("lens3", "gray_concrete", False),
   "function elec:drv/vfd_scr")
# drive display: output frequency and motor current, fault code, ready
fn("drv/vfd_scr",
   "scoreboard players operation #uid elec = @s elec.uid",
   "scoreboard players operation #x elec = @s elec.spx",
   "scoreboard players operation #x elec /= #2 elec",
   "scoreboard players operation #hz10 elec = #x elec",
   dec("#hz10 elec", "fa", "fb"), dec("@s elec.amp", "ia", "ib"),
   "execute unless score @s elec.pwr matches 1 run return run execute " + TSEL.format(tag="stat") + ' {text:""}',
   "execute if score @s elec.st matches 2 run return run execute " + TSEL.format(tag="stat") +
   ' [{text:"OLF",color:"#ff4030",bold:true},{text:"\\ndéfaut",color:"#ff8070",bold:false}]',
   "execute if score @s elec.spx matches ..0 run return run execute " + TSEL.format(tag="stat") +
   ' [{text:"rdY",color:"#60ff80"},{text:"\\nprêt",color:"#a0c0a0"}]',
   "function elec:drv/vfd_scr2 with storage elec:scr v")
fn("drv/vfd_scr2", "$execute " + TSEL.format(tag="stat") +
   ' [{text:"$(fa),$(fb) Hz",color:"#60ff80"},{text:"\\n$(ia),$(ib) A",color:"#a0c0a0"}]')

# markings: label (API, output, settings), body / parts of the variant of the direct starter
fn("drv/marks",
   "scoreboard players operation #uid elec = @s elec.uid",
   "data modify storage elec:scr v set from entity @s data",
   dec("@s elec.irm", "ia", "ib"),
   "data modify storage elec:scr v.d set value \"\"",
   "execute if score @s elec.dep matches 1.. run function elec:drv/mk_dep with entity @s data",
   "execute if entity @s[tag=elec.dmot] run function elec:drv/mk_dmot with storage elec:scr v",
   "execute if entity @s[tag=elec.etoile] run function elec:drv/mk_yd with storage elec:scr v",
   "execute if entity @s[tag=elec.progressif] run function elec:drv/mk_ss with storage elec:scr v",
   "execute if entity @s[tag=elec.variateur] run function elec:drv/mk_vfd with storage elec:scr v",
   "scoreboard players set @s elec.last -1")
fn("drv/mk_dep", "$data modify storage elec:scr v.d set value \" · D$(dep)\"")
BODY2 = 'as @e[type=minecraft:item_display,tag=elec.{tag},distance=..2] if score @s elec.uid = #uid elec run data modify entity @s item.components."minecraft:item_model" set value'
fn("drv/mk_dmot",
   "$execute " + TSEL.format(tag="lbl") + ' {text:"' + QNAME + ' · KM1$(d)",color:"black"}',
   "$execute " + TSEL.format(tag="mark") + ' {text:"Ir $(ia),$(ib) A",color:"black"}',
   f'execute if score @s elec.prt matches 1 {BODY2.format(tag="body")} "elec:dmot"',
   f'execute if score @s elec.prt matches 2 {BODY2.format(tag="body")} "elec:dmot_rt"',
   f'execute if score @s elec.prt matches 1 {BODY2.format(tag="knob")} "elec:gv_bouton"',
   f'execute if score @s elec.prt matches 2 {BODY2.format(tag="knob")} "elec:vide"',
   [f"execute if score @s elec.prt matches {i} {BSEL.format(tag='lens')} {{transformation:{block_tf(DMOT_POS[v]['lens'], (0.06, 0.035, 0.004))}}}"
    for i, v in ((1, "gv"), (2, "rt"))],
   [f"execute if score @s elec.prt matches {i} as @e[type=minecraft:text_display,tag=elec.mark,distance=..2] if score @s elec.uid = #uid elec "
    f"run data merge entity @s {{transformation:{tf(DMOT_POS[v]['mark'], (0.1, 0.1, 0.1))}}}" for i, v in ((1, "gv"), (2, "rt"))])
fn("drv/mk_yd",
   "$execute " + TSEL.format(tag="lbl") + ' {text:"' + QNAME + ' · étoile $(ys) s → triangle$(d)",color:"black"}',
   "$execute " + TSEL.format(tag="mark") + ' {text:"Ir $(ia),$(ib) A",color:"black"}',
   "$execute " + TSEL.format(tag="mark2") + ' {text:"$(ys) s",color:"black"}')
fn("drv/mk_ss",
   "$execute " + TSEL.format(tag="lbl") + ' {text:"' + QNAME + '$(d)",color:"black"}',
   "$execute " + TSEL.format(tag="mark") + ' {text:"$(rp) s · In $(ia),$(ib) A",color:"black"}')
fn("drv/mk_vfd",
   "$execute " + TSEL.format(tag="lbl") + ' {text:"' + QNAME + ' · $(hz) Hz · $(rv) s$(d)",color:"black"}')
patch("lbl/upd", "execute if entity @s[tag=elec.out] run function elec:lbl/out with entity @s data",
      "execute if entity @s[tag=elec.out] run function elec:lbl/out with entity @s data\n"
      "execute if entity @s[tag=elec.out] if score @s elec.dep matches 1.. run function elec:lbl/out_d with entity @s data\n"
      "execute if entity @s[tag=elec.drv] run function elec:drv/marks")
fn("lbl/out_d", '$' + LBLSEL + ' {text:"API$(net) · Q$(c1) · D$(dep)",color:"black"}')

# ---- placement: default settings, wiring palette
patch("place/setup", "execute if entity @s[tag=elec.tgbt] run function elec:place/def_tgbt",
      "execute if entity @s[tag=elec.tgbt] run function elec:place/def_tgbt\n"
      "execute if entity @s[tag=elec.armoire] run function elec:place/def_armoire")
# after the generic reset of st / sig / last: a starter is ready (st 1), except the motor circuit breaker (handle on O)
patch("place/setup", "scoreboard players set @s elec.ang 0",
      "scoreboard players set @s elec.ang 0\n"
      "execute if entity @s[tag=elec.drv] run function elec:place/def_drv")
patch("place/setup", "execute if entity @s[tag=elec.out] run function elec:place/open_cfg",
      "execute if entity @s[tag=elec.out] run function elec:place/open_cfg\n"
      "execute if entity @s[tag=elec.drv] run function elec:place/open_cfg")
fn("place/def_drv",
   "data merge entity @s {data:{irm:33,prt:1,ys:3,rp:5,hz:50,rv:3}}",
   [f"scoreboard players set @s elec.{o} {v}" for o, v in (("irm", 33), ("prt", 1), ("ys", 3), ("rp", 5), ("hz", 50), ("rv", 3), ("rst", 16),
                                                           ("st", 1), ("spx", 0), ("spd", 0), ("heat", 0), ("cause", 0), ("dep", 0),
                                                           ("fbm", 0), ("fbd", 0), ("amp", 0), ("amn", 0), ("last", -1))],
   "execute if entity @s[tag=elec.dmot] run scoreboard players set @s elec.st 0",
   "execute as @a[tag=elec.placer] run " + tell("@s", tc("Démarreur posé. ", "aqua"),
                                                tc("Câblez-le sur une sortie Q de l'API, puis câblez le moteur sur la même sortie : le démarreur le commandera. "
                                                   "Réglez Ir sur l'intensité de la plaque du moteur (3,3 A ; tapis 1,9 A).", "gray")))

# ---------------------------------------------------------------- motor side
patch("dev/out", "function elec:dev/rdout with entity @s data",
      "function elec:dev/rdout with entity @s data\n"
      "execute if score @s elec.dtk matches 1.. run function elec:drv/apply\n"
      "execute unless score @s elec.dtk matches 1.. run scoreboard players set @s elec.spd 100\n"
      "execute if entity @s[tag=elec.moteur] run function elec:dev/mot_heat")
fn("drv/apply",
   "scoreboard players operation @s elec.sig = @s elec.dsig",
   "scoreboard players remove @s elec.dtk 1")
# contactor clicks: played by the starter when there is one; start-up roar of the motor only for a direct start
patch("dev/out_chg", "execute if entity @s[tag=elec.v400] if score @s elec.sig matches 1 run",
      "execute if entity @s[tag=elec.v400] unless score @s elec.dtk matches 1.. if score @s elec.sig matches 1 run")
patch("dev/out_chg", "execute if entity @s[tag=elec.v400] if score @s elec.sig matches 0 run",
      "execute if entity @s[tag=elec.v400] unless score @s elec.dtk matches 1.. if score @s elec.sig matches 0 run")
_roar = "execute if entity @s[tag=elec.moteur] if score @s elec.sig matches 1 run " + snd("moteur.demarrage", 0.8, 1, "@a[distance=..16]")
patch("dev/out_chg", _roar,
      _roar.replace("if score @s elec.sig matches 1 run", "if score @s elec.sig matches 1 unless score @s elec.dtk matches 1.. run") + "\n" +
      _roar.replace("if score @s elec.sig matches 1 run", "if score @s elec.sig matches 1 if score @s elec.dtk matches 1.. if score @s elec.dfn matches 500.. run"))
# power drawn: driven motors follow their starter; a jammed motor started direct-on-line keeps drawing 6 x In
patch("grid/outload", "function elec:grid/addload with entity @s data",
      f"execute if entity @s[tag=elec.moteur] if score @s elec.lk matches 1 unless score @s elec.dtk matches 1.. run scoreboard players set #w elec {VA_INRUSH['moteur']}\n"
      "execute if score @s elec.dtk matches 1.. run function elec:drv/va\n"
      "function elec:grid/addload with entity @s data")
fn("drv/va",
   [f"execute if entity @s[tag=elec.{t}] run scoreboard players set #w elec {v}" for t, v in VA_MOT.items()],
   "scoreboard players operation #w elec *= @s elec.dfn",
   "scoreboard players operation #w elec /= #100 elec")
# rotation of the coupling and conveyor speed follow the speed (drive); a jammed motor groans and does not turn
fn("dev/mot_run",
   "execute if score @s elec.lk matches 1 run return run function elec:dev/mot_jam",
   "scoreboard players operation @s elec.acc += @s elec.spd",
   "execute if score @s elec.acc matches 200.. run function elec:dev/mot_step",
   [f"execute if score #m40 elec matches 0 if score @s elec.spd matches {lo}..{hi} run " + snd("moteur.marche", 0.7, p, "@a[distance=..16]")
    for lo, hi, p in ((1, 39, 0.6), (40, 69, 0.75), (70, 94, 0.9), (95, 109, 1), (110, 200, 1.1))])
fn("dev/mot_jam",
   "execute if score #m40 elec matches 0 run " + snd("moteur.bloque", 0.9, 1, "@a[distance=..16]"),
   "execute if score #m10 elec matches 0 run particle minecraft:smoke ~ ~0.2 ~ 0.15 0.1 0.15 0.01 3")
patch("dev/mot_step", "scoreboard players add @s elec.ang 1",
      "scoreboard players remove @s elec.acc 200\nscoreboard players add @s elec.ang 1")
fn("dev/conv_move",
   "scoreboard players operation #cs elec = @s elec.spd",
   [f"execute if score #cs elec matches {lo}..{hi} positioned ~-0.5 ~ ~-0.5 as @e[type=!#elec:ignore,dx=0,dy=0,dz=0] positioned as @s run tp @s ^ ^ ^{v}"
    for lo, hi, v in ((1, 29, 0.016), (30, 49, 0.032), (50, 69, 0.048), (70, 89, 0.064), (90, 109, 0.08), (110, 200, 0.096))])
# jammed shaft: a block (other than slabs, carpets, ...) right in front of the coupling
js("data/elec/tags/block/nojam.json", {"values": ["#minecraft:replaceable", "#minecraft:slabs", "#minecraft:wool_carpets", "minecraft:moss_carpet", "minecraft:pale_moss_carpet", "#minecraft:pressure_plates",
                                                  "#minecraft:buttons", "#minecraft:rails", "minecraft:barrier", "minecraft:light",
                                                  "minecraft:redstone_wire", "minecraft:torch", "minecraft:wall_torch"]})
fn("dev/mot_lk",
   "scoreboard players set #lk0 elec 0",
   "execute positioned ^ ^ ^1 unless block ~ ~ ~ #elec:nojam run scoreboard players set #lk0 elec 1",
   "execute if score #lk0 elec matches 1 unless score @s elec.lk matches 1 if score @s elec.sig matches 1 run " + tell(
       "@a[distance=..16]", tc("⚠ Rotor bloqué : ", "gold", bold=True), tc("un bloc coince l'arbre du moteur, il absorbe 6 × In et chauffe !", "yellow")),
   "scoreboard players operation @s elec.lk = #lk0 elec",
   "execute if score @s elec.st matches 3 run particle minecraft:large_smoke ~ ~0.2 ~ 0.1 0.1 0.1 0.01 2")
# winding temperature: a jammed and energised motor burns after 15 s
fn("dev/mot_heat",
   "execute if score @s elec.st matches 3 run return run scoreboard players set @s elec.sig 0",
   "execute if score @s elec.sig matches 1 if score @s elec.lk matches 1 run scoreboard players add @s elec.mth 1",
   "execute unless score @s elec.lk matches 1 run scoreboard players remove @s elec.mth 1",
   "execute unless score @s elec.sig matches 1 run scoreboard players remove @s elec.mth 1",
   "execute if score @s elec.mth matches ..-1 run scoreboard players set @s elec.mth 0",
   "execute if score @s elec.mth matches 300.. run function elec:dev/mot_burn")
fn("dev/mot_burn",
   "scoreboard players set @s elec.st 3",
   "scoreboard players set @s elec.sig 0",
   "scoreboard players set @s elec.mth 0",
   snd("moteur.grille", 1.2, 1, "@a[distance=..24]"),
   "particle minecraft:large_smoke ~ ~0.3 ~ 0.2 0.2 0.2 0.02 40",
   "particle minecraft:flame ~ ~0.1 ~ 0.15 0.1 0.15 0.01 10",
   "function elec:lbl/burnt",
   tell("@a[distance=..24]", tc("💥 Moteur grillé ! ", "red", bold=True),
        tc("Rotor bloqué pendant 15 s sans protection adaptée : le bobinage a brûlé. Le disjoncteur du coffret protège le câble, pas le moteur : "
           "il faut un relais thermique réglé à In (départ-moteur). Démontez le moteur pour le remplacer.", "gold")))

fn("lbl/burnt",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute " + TSEL.format(tag="lbl").replace("..2]", "..1.5]") + ' {text:"✖ GRILLÉ",color:"dark_red",bold:true}')
# the label of a burnt motor survives the label refreshes (language, settings)
F["data/elec/function/lbl/upd.mcfunction"] += "execute if entity @s[tag=elec.moteur] if score @s elec.st matches 3 run function elec:lbl/burnt\n"

# ---------------------------------------------------------------- measurements on a starter
patch("tool/pince", "execute if entity @s[tag=elec.cof] run return run function elec:tool/pince_cof",
      "execute if entity @s[tag=elec.armoire] if score #part elec matches 2..5 run return run function elec:arm/pince\n"
      "execute if entity @s[tag=elec.drv] run return run function elec:tool/pince_drv\n"
      "execute if entity @s[tag=elec.cof] run return run function elec:tool/pince_cof")
fn("tool/pince_drv",
   "function elec:drv/amps",
   dec("@s elec.amn", "n", "m"),
   "data modify storage elec:scr da.n set from storage elec:scr v.n",
   "data modify storage elec:scr da.m set from storage elec:scr v.m",
   "execute store result storage elec:scr da.p int 1 run scoreboard players get @s elec.pct",
   "execute unless score @s elec.amp matches 1.. run data modify storage elec:scr da.p set value 0",
   "execute unless entity @s[tag=elec.variateur] run function elec:tool/pince_drv1 with storage elec:scr da",
   "execute if entity @s[tag=elec.variateur] run function elec:tool/pince_drv2 with storage elec:scr da")
fn("tool/pince_drv1", '$title @a[tag=elec.actor] actionbar [{text:"Pince : ",color:"yellow"},{text:"I moteur = $(a),$(b) A",color:"aqua"},'
   '{text:" par phase · Ir $(r),$(s) A · $(p) %",color:"gray"}]')
fn("tool/pince_drv2", '$title @a[tag=elec.actor] actionbar [{text:"Pince : ",color:"yellow"},{text:"I moteur = $(a),$(b) A",color:"aqua"},'
   '{text:" · côté réseau $(n),$(m) A (cos φ 0,95) · In réglé $(r),$(s) A",color:"gray"}]')
fn("tool/multi_drv",
   "function elec:drv/cmd with entity @s data",
   "function elec:drv/amps",
   "execute store result storage elec:scr da.q int 1 run scoreboard players get #cmd elec",
   "execute if score @s elec.pwr matches 1 run function elec:tool/multi_drv1 with storage elec:scr da",
   "execute unless score @s elec.pwr matches 1 run function elec:tool/multi_drv0 with storage elec:scr da")
fn("tool/multi_drv1", "$" + bar(ACTOR, "Multimètre : 400 V~ en amont · ordre de marche Q$(c1) = $(q) (24 V⎓ si 1)", "yellow"))
fn("tool/multi_drv0", "$" + bar(ACTOR, "Multimètre : 0 V en amont (coffret ouvert) · ordre de marche Q$(c1) = $(q)", "yellow"))
patch("tool/multi", "execute if entity @s[tag=elec.api] run function elec:tool/multi_api",
      "execute if entity @s[tag=elec.api] run function elec:tool/multi_api\n"
      "execute if entity @s[tag=elec.drv] run function elec:tool/multi_drv")

# ---------------------------------------------------------------- feeders of a cabinet: power and loads of the devices
patch("bus/reset", "scoreboard players set s0 elec.pw 1",
      "scoreboard players set s0 elec.pw 1\n" + "".join(f"scoreboard players set n{N}f{d} elec.pw 0\n" for N in range(1, 9) for d in range(1, 5)) +
      "".join(f"scoreboard players set n{N} elec.fa 0\n" for N in range(1, 9)))
fn("dev/pwr", "$scoreboard players operation @s elec.pwr = n$(net) elec.pw",
   "execute if score @s elec.dep matches 1.. run function elec:dev/pwr_f with entity @s data")
fn("dev/pwr_f", "$execute if score n$(net) elec.fa matches 1 unless score n$(net)f$(dep) elec.pw matches 1 run scoreboard players set @s elec.pwr 0")
patch("dev/rdout", "$scoreboard players operation @s elec.pwr = n$(net) elec.pw",
      "$scoreboard players operation @s elec.pwr = n$(net) elec.pw\n"
      "execute if score @s elec.dep matches 1.. run function elec:dev/pwr_f with entity @s data")
F["data/elec/function/grid/addload.mcfunction"] += "execute if score @s elec.dep matches 1.. run function elec:grid/addload_f with entity @s data\n"
fn("grid/addload_f", [f"$scoreboard players operation n$(net)f$(dep) elec.l{k} += #w{k} elec" for k in (1, 2, 3)])

# ---------------------------------------------------------------- cabinet
patch("grid/cof_pub", "execute unless score @s elec.st matches 1 run return 0",
      "execute if entity @s[tag=elec.armoire] run function elec:arm/pub with entity @s data\n"
      "execute unless score @s elec.st matches 1 run return 0")
fn("arm/pub",
   [f"$scoreboard players set n$(net)f{d} elec.l{k} 0" for d in range(1, 5) for k in (1, 2, 3)],
   "$scoreboard players set n$(net) elec.fa 1",
   "scoreboard players set #fp elec 0",
   "$execute if score @s elec.st matches 1 if score t$(tr) elec.pw matches 1 run scoreboard players set #fp elec 1",
   [f"$execute if score #fp elec matches 1 if score @s elec.fs{d} matches 1 run scoreboard players set n$(net)f{d} elec.pw 1" for d in range(1, 5)])
fn("arm/prot",
   [f"execute if score @s elec.fs{d} matches 1 if score @s elec.st matches 1 run function elec:arm/fp{d} with entity @s data" for d in range(1, 5)],
   [f"execute unless score @s elec.fs{d} matches 1 run function elec:arm/f0{d}" for d in range(1, 5)],
   [f"execute unless score @s elec.st matches 1 run function elec:arm/f0{d}" for d in range(1, 5)])
for d in range(1, 5):
    fn(f"arm/fp{d}",
       [[f"$scoreboard players operation #f{k} elec = n$(net)f{d} elec.l{k}", f"scoreboard players operation #f{k} elec *= #10 elec",
         f"scoreboard players operation #f{k} elec /= #230 elec"] for k in (1, 2, 3)],
       "scoreboard players operation #fi elec = #f1 elec",
       "scoreboard players operation #fi elec > #f2 elec",
       "scoreboard players operation #fi elec > #f3 elec",
       f"scoreboard players operation @s elec.fi{d} = #fi elec",
       "scoreboard players operation #fp elec = #fi elec",
       "scoreboard players operation #fp elec *= #10 elec",
       f"scoreboard players operation #fp elec /= @s elec.fc{d}",
       f"scoreboard players operation @s elec.fp{d} = #fp elec",
       # magnetic threshold (0.1 A): rating x 5 / 10 / 20 (curve B / C / D) x 10
       f"scoreboard players operation #im elec = @s elec.fc{d}",
       "scoreboard players operation #im elec *= #100 elec",
       f"execute if score @s elec.fv{d} matches 1 run scoreboard players operation #im elec /= #2 elec",
       f"execute if score @s elec.fv{d} matches 3 run scoreboard players operation #im elec *= #2 elec",
       f"execute if score #fi elec >= #im elec run return run function elec:arm/trip{d} {{c:3}}",
       f"execute if score #fp elec matches 114.. run scoreboard players operation @s elec.fh{d} += #fp elec",
       f"execute if score #fp elec matches 114.. run scoreboard players remove @s elec.fh{d} 100",
       f"execute if score #fp elec matches ..113 run function elec:arm/fc{d}",
       f"execute if score @s elec.fh{d} matches 12000.. run function elec:arm/trip{d} {{c:2}}")
    # feeder (or head breaker) open: no current, the thermal release cools down
    fn(f"arm/f0{d}",
       f"scoreboard players set @s elec.fi{d} 0",
       f"scoreboard players set @s elec.fp{d} 0",
       f"function elec:arm/fc{d}")
    fn(f"arm/fc{d}",
       f"scoreboard players remove @s elec.fh{d} 25",
       f"execute if score @s elec.fh{d} matches ..-1 run scoreboard players set @s elec.fh{d} 0")
    fn(f"arm/trip{d}",
       f"scoreboard players set @s elec.fs{d} 2",
       f"$scoreboard players set @s elec.fq{d} $(c)",
       f"scoreboard players set @s elec.fh{d} 0",
       snd("disj.trip", 1, 1.05),
       "particle minecraft:electric_spark ~ ~1 ~ 0.2 0.3 0.2 0.3 12",
       f"scoreboard players set #fd elec {d}",
       "function elec:arm/finfo",
       f"execute if score @s elec.fq{d} matches 2 run function elec:arm/tmsg2 with storage elec:scr fd",
       f"execute if score @s elec.fq{d} matches 3 run function elec:arm/tmsg3 with storage elec:scr fd",
       "function elec:arm/vis")
# feeder d (#fd): storage elec:scr fd = {d, cal, c (curve), u (use), a, b (current), net}
fn("arm/finfo",
   'data modify storage elec:scr fd set value {c:"C",u:""}',
   "execute store result storage elec:scr fd.net int 1 run scoreboard players get @s elec.net",
   "execute store result storage elec:scr fd.d int 1 run scoreboard players get #fd elec",
   [[f"execute if score #fd elec matches {d} run scoreboard players operation #fc elec = @s elec.fc{d}",
     f"execute if score #fd elec matches {d} run scoreboard players operation #fv elec = @s elec.fv{d}",
     f"execute if score #fd elec matches {d} run scoreboard players operation #fu elec = @s elec.fu{d}",
     f"execute if score #fd elec matches {d} run scoreboard players operation #fi elec = @s elec.fi{d}",
     f"execute if score #fd elec matches {d} run scoreboard players operation #fs elec = @s elec.fs{d}",
     f"execute if score #fd elec matches {d} run scoreboard players operation #fpc elec = @s elec.fp{d}"] for d in range(1, 5)],
   "execute store result storage elec:scr fd.cal int 1 run scoreboard players get #fc elec",
   "execute store result storage elec:scr fd.p int 1 run scoreboard players get #fpc elec",
   'execute if score #fv elec matches 1 run data modify storage elec:scr fd.c set value "B"',
   'execute if score #fv elec matches 3 run data modify storage elec:scr fd.c set value "D"',
   [f'execute if score #fu elec matches {i} run data modify storage elec:scr fd.u set value "{u}"' for i, u in enumerate(USAGE)],
   dec("#fi elec", "a", "b"),
   "data modify storage elec:scr fd.a set from storage elec:scr v.a",
   "data modify storage elec:scr fd.b set from storage elec:scr v.b")
fn("arm/tmsg2", "$" + tell("@a[distance=..24]", tc("⚡ Surcharge : ", "gold", bold=True),
                           tc("le départ D$(d) « $(u) » ($(c)$(cal)) de l'armoire du réseau n°$(net) a déclenché. ", "yellow"),
                           tc("Les autres départs restent alimentés : c'est la sélectivité.", "gray")))
fn("arm/tmsg3", "$" + tell("@a[distance=..24]", tc("⚡ Déclenchement magnétique : ", "red", bold=True),
                           tc("le départ D$(d) « $(u) » ($(c)$(cal)) de l'armoire du réseau n°$(net) a vu $(a),$(b) A. ", "yellow"),
                           tc("Pointe de démarrage trop forte pour cette courbe ? (courbe D pour les moteurs)", "gray")))

# right click on a lever: Q0 = head breaker (as a board), D1..D4 = feeders
patch("hit/use", "data remove entity @s interaction",
      "data remove entity @s interaction\nexecute store result score #part elec run scoreboard players get @s elec.part")
for _f in ("hit/use", "hit/attack"):
    patch(_f, "as @e[type=minecraft:marker,tag=elec.comp,distance=..0.7]", "as @e[type=minecraft:marker,tag=elec.comp,distance=..2]")
patch("comp/use", "execute if entity @s[tag=elec.cof] run return run function elec:use/coffret",
      "execute if entity @s[tag=elec.armoire] if score #part elec matches 2..5 run return run function elec:arm/use\n"
      "execute if entity @s[tag=elec.armoire] unless score #part elec matches 1..5 run return run " +
      bar(ACTOR, "Armoire : clic droit sur une manette (Q0 tête, D1 à D4 départs) · tournevis : réglages · pince : courants", "gray") + "\n"
      "execute if entity @s[tag=elec.cof] run return run function elec:use/coffret")
fn("arm/use",
   "scoreboard players operation #fd elec = #part elec",
   "scoreboard players remove #fd elec 1",
   [[f"execute if score #fd elec matches {d} run scoreboard players operation #fs elec = @s elec.fs{d}"] for d in range(1, 5)],
   "execute if score #fs elec matches 0 if score @s elec.lock matches 1.. run return run " + tell(
       ACTOR, tc("⚠ ARMOIRE CONSIGNÉE ", "red", bold=True), tc("– le cadenas interdit la fermeture des disjoncteurs.", "red")),
   "scoreboard players set #nfs elec 0",
   "execute if score #fs elec matches 0 run scoreboard players set #nfs elec 1",
   [f"execute if score #fd elec matches {d} run scoreboard players operation @s elec.fs{d} = #nfs elec" for d in range(1, 5)],
   [f"execute if score #fd elec matches {d} run scoreboard players set @s elec.fq{d} 0" for d in range(1, 5)],
   "function elec:arm/finfo",
   "execute if score #nfs elec matches 1 run " + snd("disj.on"),
   "execute if score #nfs elec matches 0 run " + snd("disj.off"),
   "execute if score #nfs elec matches 1 run function elec:arm/umsg1 with storage elec:scr fd",
   "execute if score #nfs elec matches 0 if score #fs elec matches 1 run function elec:arm/umsg0 with storage elec:scr fd",
   "execute if score #fs elec matches 2 run function elec:arm/umsg2 with storage elec:scr fd",
   "function elec:arm/vis",
   "function elec:cof/stat with entity @s data")
fn("arm/umsg1", "$" + bar(ACTOR, "Départ D$(d) « $(u) » fermé (I) – $(c)$(cal)", "red"))
fn("arm/umsg0", "$" + bar(ACTOR, "Départ D$(d) « $(u) » ouvert (O) – aval hors tension", "green"))
fn("arm/umsg2", "$" + tell(ACTOR, tc("Départ D$(d) réarmé sur O. ", "yellow"), tc("Cherchez la cause du défaut avant de le refermer !", "gray")))
fn("arm/pince",
   "scoreboard players operation #fd elec = #part elec",
   "scoreboard players remove #fd elec 1",
   "function elec:arm/finfo",
   "function elec:arm/pince_ph with storage elec:scr fd")
fn("arm/pince_ph",
   [[f"$scoreboard players operation #f{k} elec = n$(net)f$(d) elec.l{k}", f"scoreboard players operation #f{k} elec *= #10 elec",
     f"scoreboard players operation #f{k} elec /= #230 elec"] for k in (1, 2, 3)],
   "execute unless score @s elec.st matches 1 run scoreboard players set #f1 elec 0",
   "execute unless score @s elec.st matches 1 run scoreboard players set #f2 elec 0",
   "execute unless score @s elec.st matches 1 run scoreboard players set #f3 elec 0",
   "execute unless score #fs elec matches 1 run scoreboard players set #f1 elec 0",
   "execute unless score #fs elec matches 1 run scoreboard players set #f2 elec 0",
   "execute unless score #fs elec matches 1 run scoreboard players set #f3 elec 0",
   dec("#f1 elec", "ia", "ja"), dec("#f2 elec", "ib", "jb"), dec("#f3 elec", "ic", "jc"),
   "data modify storage elec:scr v.d set from storage elec:scr fd.d",
   "data modify storage elec:scr v.u set from storage elec:scr fd.u",
   "data modify storage elec:scr v.c set from storage elec:scr fd.c",
   "data modify storage elec:scr v.cal set from storage elec:scr fd.cal",
   "data modify storage elec:scr v.p set from storage elec:scr fd.p",
   "function elec:arm/pince_msg with storage elec:scr v")
fn("arm/pince_msg", '$title @a[tag=elec.actor] actionbar [{text:"Pince D$(d) « $(u) » : ",color:"yellow"},'
   '{text:"L1 $(ia),$(ja) · L2 $(ib),$(jb) · L3 $(ic),$(jc) A",color:"aqua"},{text:" · $(c)$(cal) · charge $(p) %",color:"gray"}]')

# levers, markings and screen of the cabinet
def lever_at(tag, x, y0, state):
    t = tf((x, y0 + (0.147 if state == "on" else 0.123), ARM_ZR + 0.085), (1, 1, 1), quat_axis((1, 0, 0), -16 if state == "on" else 16))
    return (f'{ISEL2.format(tag=tag)} {{start_interpolation:0,transformation:{t},'
            f'item:{{id:"minecraft:item_frame",count:1,components:{{"minecraft:item_model":"elec:manette4_{state}"}}}}}}')


patch("cof/handle", "scoreboard players operation @s elec.hpos = #hs elec",
      "scoreboard players operation @s elec.hpos = #hs elec\n"
      f"execute if entity @s[tag=elec.armoire] if score #hs elec matches 1 {lever_at('handle', ARM_MODS[0][0], ARM_MODS[0][1], 'on')}\n"
      f"execute if entity @s[tag=elec.armoire] unless score #hs elec matches 1 {lever_at('handle', ARM_MODS[0][0], ARM_MODS[0][1], 'off')}")
patch("cof/vis", "function elec:cof/stat with entity @s data",
      "execute if entity @s[tag=elec.armoire] run function elec:arm/vis\nfunction elec:cof/stat with entity @s data")
fn("arm/vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   [[f"scoreboard players set #h elec 0",
     f"execute if score @s elec.fs{d} matches 1 run scoreboard players set #h elec 1",
     f"execute unless score @s elec.fx{d} = #h elec if score #h elec matches 1 {lever_at(f'hd{d}', ARM_MODS[d][0], ARM_MODS[d][1], 'on')}",
     f"execute unless score @s elec.fx{d} = #h elec if score #h elec matches 0 {lever_at(f'hd{d}', ARM_MODS[d][0], ARM_MODS[d][1], 'off')}",
     f"scoreboard players operation @s elec.fx{d} = #h elec"] for d in range(1, 5)])
patch("cof/marks", "execute if entity @s[tag=elec.tgbt] run function elec:cof/marks_tg with storage elec:scr h",
      "execute if entity @s[tag=elec.tgbt] run function elec:cof/marks_tg with storage elec:scr h\n"
      "execute if entity @s[tag=elec.armoire] run function elec:arm/marks_q0 with storage elec:scr h\n"
      "execute if entity @s[tag=elec.armoire] run function elec:arm/marks\n"
      f'execute if entity @s[tag=elec.armoire] if score @s elec.ddr matches 1.. {BODY2.format(tag="body")} "elec:armoire"\n'
      f'execute if entity @s[tag=elec.armoire] if score @s elec.ddr matches 0 {BODY2.format(tag="body")} "elec:armoire_sd"')
fn("arm/marks_q0",
   '$execute ' + TSEL.format(tag="mark") + ' [{text:"$(c)$(cal)",color:"black",bold:true},{text:"\\n$(icu)",color:"#303030",bold:false}]',
   '$execute if score @s elec.ddr matches 1.. ' + TSEL.format(tag="mark2") + ' {text:"Q0 · arrivée · DDR $(d) mA",color:"black"}',
   'execute if score @s elec.ddr matches 0 ' + TSEL.format(tag="mark2") + ' {text:"Q0 · arrivée",color:"black"}')
fn("arm/marks",
   "scoreboard players operation #uid elec = @s elec.uid",
   [[f"scoreboard players set #fd elec {d}", "function elec:arm/finfo", f"function elec:arm/mk{d} with storage elec:scr fd"] for d in range(1, 5)])
for d in range(1, 5):
    fn(f"arm/mk{d}",
       '$execute ' + TSEL.format(tag=f"fm{d}") + ' [{text:"$(c)$(cal)",color:"black",bold:true},{text:"\\nD$(d)",color:"#303030",bold:false}]',
       '$execute ' + TSEL.format(tag=f"fl{d}") + ' {text:"D$(d) · $(u)",color:"black"}')
# status screen: head breaker (as a board) + one line per feeder
patch("cof/stat", "execute if entity @s[tag=elec.tgbt] run function elec:cof/hdr_tg with entity @s data",
      "execute if entity @s[tag=elec.tgbt] run function elec:cof/hdr_tg with entity @s data\n"
      "execute if entity @s[tag=elec.armoire] run function elec:arm/hdr with entity @s data")
fn("arm/hdr", '$data modify storage elec:scr st set value [{text:"Q0 · armoire · réseau n°$(net)\\n",color:"white"}]')
_stat = F["data/elec/function/cof/stat.mcfunction"].rstrip("\n").split("\n")
assert "elec.stat" in _stat[-1]
F["data/elec/function/cof/stat.mcfunction"] = "\n".join(_stat[:-1] + ["execute if entity @s[tag=elec.armoire] run function elec:arm/stat", _stat[-1]]) + "\n"
fn("arm/stat",
   [[f"scoreboard players set #fd elec {d}", "function elec:arm/finfo",
     "execute unless score @s elec.st matches 1 run data modify storage elec:scr fd.a set value 0",
     "execute unless score @s elec.st matches 1 run data modify storage elec:scr fd.b set value 0",
     f"execute if score @s elec.fs{d} matches 1 run function elec:arm/st1 with storage elec:scr fd",
     f"execute if score @s elec.fs{d} matches 0 run function elec:arm/st0 with storage elec:scr fd",
     f"execute if score @s elec.fs{d} matches 2 run function elec:arm/st2 with storage elec:scr fd"] for d in range(1, 5)])
fn("arm/st1", '$data modify storage elec:scr st append value {text:"\\nD$(d) $(c)$(cal) $(u) · ● $(a),$(b) A",color:"red"}')
fn("arm/st0", '$data modify storage elec:scr st append value {text:"\\nD$(d) $(c)$(cal) $(u) · ○ O",color:"green"}')
fn("arm/st2", '$data modify storage elec:scr st append value {text:"\\nD$(d) $(c)$(cal) $(u) · ⚡ déclenché",color:"gold"}')

# placement: head breaker as a modular board, feeders closed, 2 blocks high, click zones of the levers
fn("place/def_armoire",
   "data merge entity @s {data:{cal:63,crb:2,icu:10000,ddr:30,ir:100,v:3}}",
   [[f"scoreboard players set @s elec.fc{d} {c}", f"scoreboard players set @s elec.fv{d} {v}", f"scoreboard players set @s elec.fu{d} {u}",
     f"scoreboard players set @s elec.fs{d} 1", f"scoreboard players set @s elec.fh{d} 0", f"scoreboard players set @s elec.fi{d} 0",
     f"scoreboard players set @s elec.fp{d} 0", f"scoreboard players set @s elec.fq{d} 0", f"scoreboard players set @s elec.fx{d} -1"]
    for d, (c, v, u) in enumerate(FDEF, 1)],
   "function elec:grid/migrate",
   "scoreboard players set @s elec.heat 0",
   "execute as @a[tag=elec.placer] run " + tell("@s", tc("Armoire posée : elle alimente le réseau n°", "yellow"), sc("#n"),
                                                tc(". Q0 est ouvert ; D1 éclairage, D2 prises, D3 moteurs, D4 chauffage sont fermés. "
                                                   "Tournevis sur un appareil : choisissez son départ.", "gray")))
F["data/elec/function/place/t/armoire.mcfunction"] += (
    "execute if block ~ ~1 ~ minecraft:air run setblock ~ ~1 ~ minecraft:barrier\n" +
    "".join(f'execute rotated as @s positioned ^{x} ^{y} ^{z} run summon minecraft:interaction ~ ~ ~ '
            f'{{Tags:["elec.part","elec.hit","elec.new","elec.hd"],width:0.3f,height:0.14f,response:1b}}\n'
            f"execute rotated as @s positioned ^{x} ^{y} ^{z} as @e[type=minecraft:interaction,tag=elec.hd,tag=elec.new,distance=..0.01] "
            f"run scoreboard players set @s elec.part {i + 1}\n" for i, (x, y, z) in enumerate(ARM_HIT)))
patch("place/setup", "execute as @e[tag=elec.part,tag=elec.new,distance=..1.2] run function elec:place/adopt",
      "execute as @e[tag=elec.part,tag=elec.new,distance=..2] run function elec:place/adopt")
F["data/elec/function/place/setup.mcfunction"] = F["data/elec/function/place/setup.mcfunction"].replace(
    "execute if entity @s[tag=elec.tgbt] as @e[type=minecraft:interaction,tag=elec.hit,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s height set value 2.0f\n",
    "execute if entity @s[tag=elec.tgbt] as @e[type=minecraft:interaction,tag=elec.hit,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s height set value 2.0f\n"
    "execute if entity @s[tag=elec.armoire] as @e[type=minecraft:interaction,tag=elec.hit,tag=!elec.hd,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s height set value 2.0f\n")
patch("comp/dismantle", "execute if entity @s[tag=elec.tgbt] if block ~ ~1 ~ minecraft:barrier run setblock ~ ~1 ~ minecraft:air",
      "execute if entity @s[tag=elec.tgbt] if block ~ ~1 ~ minecraft:barrier run setblock ~ ~1 ~ minecraft:air\n"
      "execute if entity @s[tag=elec.armoire] if block ~ ~1 ~ minecraft:barrier run setblock ~ ~1 ~ minecraft:air")

# the head breaker behaves as the modular board (ratings, curves, RCD, tests, sounds)
for _f in ("grid/cof_trip_ddr", "grid/cof_trip_th", "use/coffret"):
    assert "tag=elec.coffret]" in F[f"data/elec/function/{_f}.mcfunction"], _f
    F[f"data/elec/function/{_f}.mcfunction"] = F[f"data/elec/function/{_f}.mcfunction"].replace(
        "execute if entity @s[tag=elec.coffret] run playsound", "execute if entity @s[tag=elec.cof,tag=!elec.tgbt] run playsound").replace(
        "execute if entity @s[tag=elec.coffret] if score @s elec.st matches", "execute if entity @s[tag=elec.cof,tag=!elec.tgbt] if score @s elec.st matches")
assert "if entity @s[tag=elec.coffret] run function elec:ui/cfg_set" in F["data/elec/function/ui/cfg_apply2.mcfunction"]
F["data/elec/function/ui/cfg_apply2.mcfunction"] = F["data/elec/function/ui/cfg_apply2.mcfunction"].replace(
    "if entity @s[tag=elec.coffret] run function elec:ui/cfg_set", "if entity @s[tag=elec.cof,tag=!elec.tgbt] run function elec:ui/cfg_set")

# ---------------------------------------------------------------- settings (screwdriver)
def _fr(v):
    return f"{v / 10:g}".replace(".", ",")


DEP = ([bc("—", 280, "light_purple", "Pas de départ d'armoire : branché directement sur le réseau")] +
       [bc(f"D{d}", 280 + d, "light_purple", f"Alimenté par le départ D{d} de l'armoire de ce réseau") for d in range(1, 5)])
cfgNETD = [bc(f"API{i}", i, tip=f"Automate n°{i} (réseau n°{i})") for i in range(1, 9)]
cfgQD = [bc(f"Q{i}", 10 + i, "green", f"Sortie Q{i} de l'API : bobine du contacteur / ordre de marche") for i in range(1, 9)]
cfgIR = [bc(_fr(v), 201 + i, "aqua", f"Réglage Ir = {_fr(v)} A (moteur 1,5 kW : 3,3 A · tapis : 1,9 A)") for i, v in enumerate(IRM)]
SPEC = {
    "dmot": [bc("Disj.-moteur", 211, "yellow", "Disjoncteur-moteur : thermique + magnétique 13 × Ir, manette I / O cadenassable", 70),
             bc("Relais therm.", 212, "yellow", "Contacteur + relais thermique : protection thermique seule, réarmement par bouton bleu", 70)],
    "etoile": [bc(f"Y {s} s", 221 + i, "yellow", f"Temps en étoile : {s} s, puis passage en triangle", 38) for i, s in enumerate(YS)],
    "progressif": [bc(f"{s} s", 231 + i, "yellow", f"Rampe de démarrage : {s} s", 38) for i, s in enumerate(RPS)],
    "variateur": [bc(f"{h} Hz", 241 + i, "yellow", f"Fréquence : {h} Hz → vitesse {2 * h} % (50 Hz = vitesse nominale)", 38) for i, h in enumerate(HZ)] +
                 [bc(f"↗ {r} s", 251 + i, "light_purple", f"Rampes d'accélération et de décélération : {r} s", 38) for i, r in enumerate(RV)],
}
FBM = [bc(f"I{i}", 260 + i, "gold", f"Contact de marche (13-14) du contacteur → entrée I{i} de l'API (re-clic : débrancher)") for i in range(1, 9)]
FBD = [bc(f"I{i}", 270 + i, "red", f"Contact de défaut (97-98) de la protection → entrée I{i} de l'API (re-clic : débrancher)") for i in range(1, 9)]
OK = bc("✔ OK", 99, "green")
CFG_DRV = {t: cfgNETD + cfgQD + cfgIR + SPEC[t] + FBM + FBD + DEP + [OK] for t in DRIVES}
BASE = {t: 24 + len(SPEC[t]) for t in DRIVES}                       # first button of the run contact row
cfgQOD = cfgnet + cfgQ + DEP
cfg1D = cfgnet1 + DEP
cfgARM = cfgCOF[:-1] + [bc(f"D{d} ▸", 300 + d, "gold", f"Régler le départ D{d} : calibre, courbe, usage", 50) for d in range(1, 5)] + [OK]
cfgFD = ([bc(f"{a}A", 311 + i, "aqua", f"Calibre du disjoncteur du départ : {a} A") for i, a in enumerate(FCAL)] +
         [bc(c, 321 + i, "yellow", tip) for i, (c, k, tip) in enumerate(CURVES)] +
         [bc(u, 331 + i, "gold", f"Étiquette du départ : {u}", 70) for i, u in enumerate(USAGE)] +
         [bc("◀ Retour", 300, "gray", "Revenir au disjoncteur de tête Q0", 60), OK])
assert cfgARM[UP0 + len(CAL_COF) + 3 + len(ICU_COF)]["label"]["text"] == "30mA"
F["data/elec/function/init/ui.mcfunction"] += "".join(
    f"data modify storage elec:tok {k} set value {snbt(v)}\n"
    for k, v in [("cfgQOD", cfgQOD), ("cfg1D", cfg1D), ("cfgARM", cfgARM), ("cfgFD", cfgFD)] + [(f"cfg_{t}", CFG_DRV[t]) for t in DRIVES])
HINT_DRV = ("Blanc : automate · Vert : sortie Q (commande) · Bleu : réglage Ir (plaque du moteur) · Jaune : {spec} · "
            "Or : contact de marche → entrée I · Rouge : contact de défaut → entrée I · Violet : départ de l'armoire.")
SPEC_HINT = {"dmot": "protection", "etoile": "temps en étoile", "progressif": "rampe", "variateur": "fréquence, violet ↗ : rampes"}
TITLE = {"dmot": "Départ-moteur direct", "etoile": "Démarreur étoile-triangle", "progressif": "Démarreur progressif", "variateur": "Variateur de vitesse"}
patch("ui/cfg_open", "execute if score #i elec matches 0.. run function elec:ui/cfg_mark with storage elec:ui d",
      "\n".join(
          [f"execute if entity {CFGC},tag=elec.out,tag=!elec.v24] run data modify storage elec:ui d.acts set from storage elec:tok cfgQOD",
           f'execute if entity {CFGC},tag=elec.out,tag=!elec.v24] run data modify storage elec:ui d.hint set value "Ligne 1 : l\'automate · ligne 2 : la sortie Q1 à Q8 · violet : départ de l\'armoire qui alimente l\'appareil."',
           f"execute if entity {CFGC},tag=elec.api] run data modify storage elec:ui d.acts set from storage elec:tok cfg1D",
           f"execute if entity {CFGC},tag=elec.borne] run data modify storage elec:ui d.acts set from storage elec:tok cfg1D",
           f'execute if entity {CFGC},tag=elec.api] run data modify storage elec:ui d.hint set value "Numéro de l\'automate · violet : départ de l\'armoire qui l\'alimente."',
           f'execute if entity {CFGC},tag=elec.borne] run data modify storage elec:ui d.hint set value "Réseau qui alimente la borne · violet : départ de l\'armoire."'] +
          [x for t in DRIVES for x in (
              f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.title set value "{TITLE[t]}"',
              f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.hint set value "{HINT_DRV.format(spec=SPEC_HINT[t])}"',
              f"execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.acts set from storage elec:tok cfg_{t}")] +
          [f'execute if entity {CFGC},tag=elec.armoire] run data modify storage elec:ui d.title set value "Armoire de distribution – Q0 (tête)"',
           f'execute if entity {CFGC},tag=elec.armoire] run data modify storage elec:ui d.hint set value "Blanc : réseau alimenté · Or : amont, transformateur ou TGBT · Bleu : calibre de Q0 · Jaune : courbe · Violet : pouvoir de coupure · Rouge : différentiel · D1 à D4 ▸ : régler un départ"',
           f"execute if entity {CFGC},tag=elec.armoire] run data modify storage elec:ui d.acts set from storage elec:tok cfgARM",
           f"execute if entity {CFGC},tag=elec.armoire] if score @s elec.fsel matches 1..4 run function elec:arm/cfg_fd",
           "execute if score #i elec matches 0.. run function elec:ui/cfg_mark with storage elec:ui d"]))
patch("ui/cfg_open", "function elec:ui/cfg_show with storage elec:ui d",
      "\n".join(x for v in ("k5", "k6") for x in (
          f"execute if score #{v} elec matches 0.. store result storage elec:ui m.i int 1 run scoreboard players get #{v} elec",
          f"execute if score #{v} elec matches 0.. run function elec:ui/cfg_mk with storage elec:ui m")) + "\nfunction elec:ui/cfg_show with storage elec:ui d")
patch("ui/cfg_idx", "execute store result storage elec:ui d.i int 1 run scoreboard players get #i elec",
      "\n".join(
          ["scoreboard players set #k5 elec -1", "scoreboard players set #k6 elec -1",
           "execute if entity @s[tag=elec.drv] store result score #j elec run data get entity @s data.ch",
           "execute if entity @s[tag=elec.drv] run scoreboard players add #j elec 8"] +
          idx_of("k", "drv", "irm", IRM, 16) +
          idx_of("k2", "dmot", "prt", (1, 2), 24) + idx_of("k2", "etoile", "ys", YS, 24) + idx_of("k2", "progressif", "rp", RPS, 24) +
          idx_of("k2", "variateur", "hz", HZ, 24) + idx_of("k3", "variateur", "rv", RV, 30) +
          [x for t in DRIVES for x in (
              f"execute if entity @s[tag=elec.{t}] if score @s elec.fbm matches 1.. run scoreboard players operation #k4 elec = @s elec.fbm",
              f"execute if entity @s[tag=elec.{t}] if score @s elec.fbm matches 1.. run scoreboard players add #k4 elec {BASE[t] - 1}",
              f"execute if entity @s[tag=elec.{t}] if score @s elec.fbd matches 1.. run scoreboard players operation #k5 elec = @s elec.fbd",
              f"execute if entity @s[tag=elec.{t}] if score @s elec.fbd matches 1.. run scoreboard players add #k5 elec {BASE[t] + 7}",
              f"execute if entity @s[tag=elec.{t}] run scoreboard players operation #k6 elec = @s elec.dep",
              f"execute if entity @s[tag=elec.{t}] run scoreboard players add #k6 elec {BASE[t] + 16}")] +
          ["execute if entity @s[tag=elec.out,tag=!elec.v24] run scoreboard players operation #k6 elec = @s elec.dep",
           "execute if entity @s[tag=elec.out,tag=!elec.v24] run scoreboard players add #k6 elec 16",
           "execute if entity @s[tag=elec.api] run scoreboard players operation #k6 elec = @s elec.dep",
           "execute if entity @s[tag=elec.api] run scoreboard players add #k6 elec 8",
           "execute if entity @s[tag=elec.borne] run scoreboard players operation #k6 elec = @s elec.dep",
           "execute if entity @s[tag=elec.borne] run scoreboard players add #k6 elec 8"] +
          idx_of("k", "armoire", "cal", CAL_COF, UP0) + idx_of("k2", "armoire", "crb", (1, 2, 3), UP0 + len(CAL_COF)) +
          idx_of("k3", "armoire", "icu", ICU_COF, UP0 + 3 + len(CAL_COF)) + idx_of("k4", "armoire", "ddr", DDR, UP0 + 3 + len(CAL_COF) + len(ICU_COF)) +
          ["execute store result storage elec:ui d.i int 1 run scoreboard players get #i elec"]))
for t in DRIVES:     # the marked buttons are the ones expected
    assert CFG_DRV[t][BASE[t]]["label"]["text"] == "I1" and CFG_DRV[t][BASE[t] + 8]["label"]["text"] == "I1" and CFG_DRV[t][BASE[t] + 16]["label"]["text"] == "—"
assert cfgQOD[16]["label"]["text"] == "—" and cfg1D[8]["label"]["text"] == "—" and CFG_DRV["variateur"][30]["label"]["text"] == "↗ 1 s"
# feeder dialog of the cabinet
fn("arm/cfg_fd",
   [f'execute if score @s elec.fsel matches {d} run data modify storage elec:ui d.title set value "Armoire – départ D{d}"' for d in range(1, 5)],
   'data modify storage elec:ui d.hint set value "Bleu : calibre du disjoncteur du départ · Jaune : courbe (B : 5 In, C : 10 In, D : 20 In pour les moteurs) · Or : étiquette · ◀ Retour : disjoncteur de tête Q0."',
   "data modify storage elec:ui d.acts set from storage elec:tok cfgFD",
   "scoreboard players operation #fsel elec = @s elec.fsel",
   [f"scoreboard players set #{v} elec -1" for v in ("i", "j", "k", "k2", "k3", "k4", "k5", "k6")],
   f"execute as {CFGC},limit=1] run function elec:arm/fd_idx")
fn("arm/fd_idx",
   [f"execute if score #fsel elec matches {d} if score @s elec.fc{d} matches {a} run scoreboard players set #k elec {i}" for d in range(1, 5) for i, a in enumerate(FCAL)],
   [f"execute if score #fsel elec matches {d} if score @s elec.fv{d} matches {c} run scoreboard players set #k2 elec {9 + c}" for d in range(1, 5) for c in (1, 2, 3)],
   [f"execute if score #fsel elec matches {d} if score @s elec.fu{d} matches {u} run scoreboard players set #k3 elec {13 + u}" for d in range(1, 5) for u in range(len(USAGE))])
assert cfgFD[10]["label"]["text"] == "B" and cfgFD[13]["label"]["text"] == USAGE[0]
patch("ui/t_cfg", f"execute as {CFGC}] at @s run function elec:ui/cfg_apply2",
      "execute if score #val elec matches 201..399 run scoreboard players set #reopen elec 1\n"
      f"execute if score #val elec matches 1..18 if entity {CFGC},tag=elec.drv] run scoreboard players set #reopen elec 1\n"
      "execute if score #val elec matches 300..304 run scoreboard players operation @s elec.fsel = #val elec\n"
      "execute if score #val elec matches 300..304 run scoreboard players remove @s elec.fsel 300\n"
      "scoreboard players operation #fsel elec = @s elec.fsel\n"
      f"execute as {CFGC}] at @s run function elec:ui/cfg_apply2")
patch("tool/tournevis", "execute as @a[tag=elec.actor,limit=1] at @s run function elec:ui/cfg_open",
      "scoreboard players set @a[tag=elec.actor,limit=1] elec.fsel 0\nexecute as @a[tag=elec.actor,limit=1] at @s run function elec:ui/cfg_open")
patch("ui/cfg_apply2", "execute if entity @s[tag=elec.transfo] run function elec:grid/tr_z",
      "execute if entity @s[tag=elec.drv] run function elec:drv/cfg\n"
      "execute if entity @s[tag=elec.armoire] if score #val elec matches 311..337 run function elec:arm/cfg\n"
      "execute if score #val elec matches 280..284 run function elec:ui/cfg_dep\n"
      "execute if entity @s[tag=elec.transfo] run function elec:grid/tr_z")
fn("drv/cfg",
   [f"execute if score #val elec matches {201 + i} run function elec:ui/cfg_set {{s:irm,v:{v}}}" for i, v in enumerate(IRM)],
   "execute if score #val elec matches 211 if entity @s[tag=elec.dmot] run function elec:ui/cfg_set {s:prt,v:1}",
   "execute if score #val elec matches 212 if entity @s[tag=elec.dmot] run function elec:ui/cfg_set {s:prt,v:2}",
   "execute if score @s elec.prt matches 2 if score @s elec.st matches 0 run scoreboard players set @s elec.st 1",
   [f"execute if score #val elec matches {221 + i} if entity @s[tag=elec.etoile] run function elec:ui/cfg_set {{s:ys,v:{v}}}" for i, v in enumerate(YS)],
   [f"execute if score #val elec matches {231 + i} if entity @s[tag=elec.progressif] run function elec:ui/cfg_set {{s:rp,v:{v}}}" for i, v in enumerate(RPS)],
   [f"execute if score #val elec matches {241 + i} if entity @s[tag=elec.variateur] run function elec:ui/cfg_set {{s:hz,v:{v}}}" for i, v in enumerate(HZ)],
   [f"execute if score #val elec matches {251 + i} if entity @s[tag=elec.variateur] run function elec:ui/cfg_set {{s:rv,v:{v}}}" for i, v in enumerate(RV)],
   [f"execute if score #val elec matches {251 + i} if entity @s[tag=elec.variateur] run scoreboard players set @s elec.rst {50 // v}" for i, v in enumerate(RV)],
   [f"execute if score #val elec matches {260 + i} run function elec:drv/cfg_fb {{o:fbm,k:im,v:{i},m:{i - 1}}}" for i in range(1, 9)],
   [f"execute if score #val elec matches {270 + i} run function elec:drv/cfg_fb {{o:fbd,k:id,v:{i},m:{i - 1}}}" for i in range(1, 9)],
   "function elec:drv/marks")
fn("drv/cfg_fb",
   "$execute if score @s elec.$(o) matches $(v) run return run scoreboard players set @s elec.$(o) 0",
   "$scoreboard players set @s elec.$(o) $(v)",
   "$data modify entity @s data.$(k) set value $(m)")
fn("ui/cfg_dep",
   "scoreboard players operation @s elec.dep = #val elec",
   "scoreboard players remove @s elec.dep 280",
   "execute store result entity @s data.dep int 1 run scoreboard players get @s elec.dep",
   "function elec:lbl/upd")
fn("arm/cfg",
   [f"execute if score #fsel elec matches {d} if score #val elec matches {311 + i} run scoreboard players set @s elec.fc{d} {a}" for d in range(1, 5) for i, a in enumerate(FCAL)],
   [f"execute if score #fsel elec matches {d} if score #val elec matches {320 + c} run scoreboard players set @s elec.fv{d} {c}" for d in range(1, 5) for c in (1, 2, 3)],
   [f"execute if score #fsel elec matches {d} if score #val elec matches {331 + u} run scoreboard players set @s elec.fu{d} {u}" for d in range(1, 5) for u in range(len(USAGE))])
patch("lbl/upd", "execute if entity @s[tag=elec.borne] run function elec:lbl/borne with entity @s data",
      "execute if entity @s[tag=elec.borne] run function elec:lbl/borne with entity @s data\n"
      "execute if entity @s[tag=elec.borne] if score @s elec.dep matches 1.. run function elec:lbl/borne_d with entity @s data")
fn("lbl/borne_d", '$' + LBLSEL + ' {text:"Réseau n°$(net) · D$(dep)",color:"black"}')

# ---------------------------------------------------------------- notice
_i = NOTICE.index(next(p for p in NOTICE if p.startswith("§lProtections")))
NOTICE[_i:_i] = [
    "§lDéparts moteurs§r\nDémarreur câblé sur une sortie Q, moteur câblé sur la même sortie : le démarreur le commande.\nDirect : 6 In au démarrage.\nÉtoile-triangle : 2 In puis Δ.\nProgressif : 3 In, rampe.\nVariateur : vitesse = f / 50 Hz.",
    "§lProtection moteur§r\nRéglez Ir = In de la plaque (3,3 A).\nIr trop bas : déclenche au démarrage.\nIr trop haut : un rotor bloqué (bloc contre l'arbre) grille le moteur en 15 s !\nContacts de marche / défaut → entrées I.",
    "§lArmoire§r\nQ0 en tête + départs D1 à D4.\nTournevis sur un appareil : choisissez son départ.\nUne surcharge ne coupe que son départ : sélectivité.\nClic droit sur une manette : I / O.",
]
js("data/elec/loot_table/item/notice.json", {"pools": [{"rolls": 1, "entries": [
    {"type": "minecraft:item", "name": "minecraft:written_book", "modifier": [
        {"type": "minecraft:set_components", "components": {"minecraft:written_book_content": {
            "title": "Notice électricien", "author": "Électricien Réaliste", "pages": NOTICE}}}]}]}]})
