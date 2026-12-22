# =====================================================================  HV / MV / LV GRID, PROTECTION
# executed by gen_dp.py after the other modules: adds substation, transformer, ratings, overload, short circuit.

def patch(path, old, new, count=1):
    key = f"data/elec/function/{path}.mcfunction"
    s = F[key]
    assert s.count(old) >= 1, (path, old[:60])
    F[key] = s.replace(old, new, count)


# Industrial installation, 400 V three-phase + N. Loads in apparent power (VA) = P / (efficiency x cos phi):
#   motor 1.5 kW (eff. 0.81, cos phi 0.80) -> 2315 VA = 3.3 A per phase; geared conveyor motor 0.75 kW -> 1333 VA = 1.9 A;
#   LED luminaire 80 W (PF 0.95), 2 kW heater, PLC 55 VA, relay module 3 VA: single phase 230 V on L1, L2 or L3.
# Each network adds its loads phase by phase (n<N> elec.l1/l2/l3, VA); line current = S of the phase / 230 V.
WATT = {"lampe": 84, "moteur": 2315, "conv": 1333, "radiateur": 2000, "mse": 3}
TRI = ("moteur", "conv", "borne")          # three-phase loads (the others: single phase)
from geom import GROS_VA, GROS_DEV           # big hospital loads (1.7): three-phase, soft-started (no inrush)
TRI = TRI + GROS_DEV                         # their power is set by grid/gros_va: one test per load and per tick
VA_INRUSH = {"moteur": 13890, "conv": 8000}  # direct-on-line start: 6 x In for 1 s
VA_BORNE, VA_API = 22170, 55               # 22 kW three-phase charger (32 A), PLC supply
GRID_OBJ = ["elec.load", "elec.heat", "elec.cal", "elec.kva", "elec.src", "elec.tr", "elec.cause", "elec.amp", "elec.pct", "elec.hpos",
            "elec.l1", "elec.l2", "elec.l3", "elec.ph", "elec.i1", "elec.i2", "elec.i3"]
SNEAK = "elec:sneak"

js("data/elec/predicate/sneak.json", {"type": "minecraft:entity_properties", "entity": "this",
                                     "predicate": {"minecraft:flags": {"is_sneaking": True}}})

# ---- initialisation / migration of old boards
fn("grid/init",
   [f"scoreboard objectives add {o} dummy" for o in GRID_OBJ],
   "scoreboard players set #230 elec 230",
   "scoreboard players set #1000 elec 1000",
   "scoreboard players set #3 elec 3",
   "execute as @e[type=minecraft:marker,tag=elec.coffret] run function elec:grid/migrate")
F["data/elec/function/load.mcfunction"] += "function elec:grid/init\n"

# ---- bus: voltages and loads
fn("bus/reset",
   [f"scoreboard players set n{N} elec.pw 0" for N in NETS],
   [f"scoreboard players set s{N} elec.pw 0" for N in range(1, 9)],
   [f"scoreboard players set t{N} elec.pw 0" for N in range(1, 9)],
   "scoreboard players set s0 elec.pw 1",
   "scoreboard players set t0 elec.pw 1",
   [f"scoreboard players set {k}{N} elec.{o} 0" for k in "nt" for N in (NETS if k == "n" else range(1, 9)) for o in ("load", "l1", "l2", "l3")],
   [f"scoreboard players set n{N}i{c} elec.in 0" for N in NETS for c in range(NIO)],
   [f"scoreboard players set n{N}q{c} elec.out 0" for N in NETS for c in range(NIO)])

fn("tick",
   "scoreboard players add #tick elec 1",
   [f"scoreboard players operation #m{m} elec = #tick elec\nscoreboard players operation #m{m} elec %= #{m} elec" for m in (2, 4, 10, 40)],
   "execute as @a unless score @s elec.pid matches 1.. run function elec:p/newpid",
   "execute as @a[scores={elec.ui=1..}] at @s run function elec:ui/t_ui",
   "execute as @a[scores={elec.cell=1..}] at @s run function elec:ui/t_cell",
   "execute as @a[scores={elec.coil=1..}] at @s run function elec:ui/t_coil",
   "execute as @a[scores={elec.cfg=1..}] at @s run function elec:ui/t_cfg",
   [f"scoreboard players enable @a {o}" for o in TRIG],
   "execute as @e[type=minecraft:item_frame,tag=elec.place] at @s run function elec:place/run",
   "execute as @e[type=minecraft:interaction,tag=elec.hit] if data entity @s attack at @s run function elec:hit/attack",
   "execute as @e[type=minecraft:interaction,tag=elec.hit] if data entity @s interaction at @s run function elec:hit/use",
   # 1. voltages upstream -> downstream
   "function elec:bus/reset",
   "execute as @e[type=minecraft:marker,tag=elec.source,scores={elec.st=1}] run function elec:grid/src_pub with entity @s data",
   "execute as @e[type=minecraft:marker,tag=elec.transfo] run function elec:grid/tr_pub",
   "execute as @e[type=minecraft:marker,tag=elec.cof] at @s run function elec:grid/cof_pub",
   # 2. automation
   "execute as @e[type=minecraft:marker,tag=elec.in] at @s run function elec:dev/in",
   "execute as @e[type=minecraft:marker,tag=elec.api] at @s run function elec:plc/tick",
   "execute as @e[type=minecraft:marker,tag=elec.out] at @s run function elec:dev/out",
   "execute as @e[type=minecraft:marker,tag=elec.borne] at @s run function elec:grid/borne",
   # 3. protection downstream -> upstream
   "execute as @e[type=minecraft:marker,tag=elec.cof] at @s run function elec:grid/cof_prot",
   "execute as @e[type=minecraft:marker,tag=elec.transfo] at @s run function elec:grid/tr_prot",
   # 4. displays, faults
   "execute if score #m40 elec matches 10 as @e[type=minecraft:marker,tag=elec.transfo] at @s if entity @a[distance=..12] run function elec:grid/tr_hum with entity @s data",
   "execute if score #m40 elec matches 10 as @e[type=minecraft:marker,tag=elec.source,scores={elec.st=1}] at @s if entity @a[distance=..16] run " + snd("poste", 1, 1, "@a[distance=..16]"),
   "execute if score #m10 elec matches 0 as @e[type=minecraft:marker,tag=elec.pc] at @s if entity @a[distance=..16] run function elec:pc/screen",
   "execute if score #m10 elec matches 5 run function elec:grid/slow")
# ---- voltage publication
fn("grid/src_pub", "$scoreboard players set s$(net) elec.pw 1")
fn("grid/tr_pub2", "$execute if score s$(src) elec.pw matches 1 run scoreboard players set t$(net) elec.pw 1")
fn("grid/cof_pub",
   "execute unless data entity @s data{v:3} run function elec:grid/migrate",
   "execute unless score @s elec.st matches 1 run return 0",
   "function elec:cof/pub with entity @s data")

# ---- loads (power drawn, in W, on the LV network of each board)
# load of a device (as the device): #w = apparent power in VA; three-phase devices share it between the
# three phases, single-phase devices load their own phase (elec.ph 1..3, given at the first use)
fn("grid/addload",
   "execute unless score @s elec.ph matches 0..3 run function elec:grid/ph_init",
   "scoreboard players set #w1 elec 0",
   "scoreboard players set #w2 elec 0",
   "scoreboard players set #w3 elec 0",
   "execute if score @s elec.ph matches 0 run function elec:grid/split3",
   "execute if score @s elec.ph matches 1 run scoreboard players operation #w1 elec = #w elec",
   "execute if score @s elec.ph matches 2 run scoreboard players operation #w2 elec = #w elec",
   "execute if score @s elec.ph matches 3 run scoreboard players operation #w3 elec = #w elec",
   "$scoreboard players operation n$(net) elec.l1 += #w1 elec",
   "$scoreboard players operation n$(net) elec.l2 += #w2 elec",
   "$scoreboard players operation n$(net) elec.l3 += #w3 elec",
   "$scoreboard players operation n$(net) elec.load += #w elec")
fn("grid/split3",
   "scoreboard players operation #w1 elec = #w elec",
   "scoreboard players operation #w1 elec /= #3 elec",
   "scoreboard players operation #w2 elec = #w1 elec",
   "scoreboard players operation #w3 elec = #w1 elec")
# single-phase devices are spread over L1, L2, L3 in the order they are placed
fn("grid/ph_init",
   "scoreboard players operation @s elec.ph = @s elec.uid",
   "scoreboard players operation @s elec.ph %= #3 elec",
   "scoreboard players add @s elec.ph 1",
   [f"execute if entity @s[tag=elec.{t}] run scoreboard players set @s elec.ph 0" for t in TRI])
load_lines = ["execute unless score @s elec.sig matches 1 run return 0", "scoreboard players set #w elec 0"]
for t, w in WATT.items():
    load_lines.append(f"execute if entity @s[tag=elec.{t}] run scoreboard players set #w elec {w}")
load_lines.append("execute if entity @s[tag=elec.gros] run function elec:grid/gros_va")
load_lines += [f"execute if entity @s[tag=elec.{t}] if score @s elec.tmr matches 1.. run scoreboard players set #w elec {VA_INRUSH[t]}" for t in ("moteur", "conv")]
load_lines += ["execute if entity @s[tag=elec.moteur] if score @s elec.tmr matches 1.. run scoreboard players remove @s elec.tmr 1",
               "execute if entity @s[tag=elec.conv] if score @s elec.tmr matches 1.. run scoreboard players remove @s elec.tmr 1",
               "function elec:grid/addload with entity @s data"]
fn("grid/outload", load_lines)
fn("grid/gros_va", [f"execute if entity @s[tag=elec.{t}] run return run scoreboard players set #w elec {va}" for t, va in GROS_VA.items()])
patch("dev/out", "execute if score @s elec.sig matches 1 if entity @s[tag=elec.conv] run function elec:dev/conv_move",
      "function elec:grid/outload\nexecute if score @s elec.sig matches 1 if entity @s[tag=elec.conv] run function elec:dev/conv_move")
# motor inrush current at start-up (6 x In for 1 s)
patch("dev/out_chg", "scoreboard players operation #uid elec = @s elec.uid",
      "scoreboard players operation #uid elec = @s elec.uid\n"
      "execute if entity @s[tag=elec.moteur] if score @s elec.sig matches 1 run scoreboard players set @s elec.tmr 20\n"
      "execute if entity @s[tag=elec.conv] if score @s elec.sig matches 1 run scoreboard players set @s elec.tmr 20\n"
      'execute if entity @s[tag=elec.radiateur] if score @s elec.sig matches 1 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{id:"minecraft:orange_concrete"},brightness:{sky:15,block:15}}\n'
      'execute if entity @s[tag=elec.radiateur] if score @s elec.sig matches 0 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{id:"minecraft:gray_concrete"},brightness:{sky:0,block:0}}')
patch("plc/tick", "scoreboard players set @s elec.last 1",
      f"scoreboard players set @s elec.last 1\nscoreboard players set #w elec {VA_API}\nfunction elec:grid/addload with entity @s data")

# ---- EV charger
fn("grid/borne",
   "execute if entity @s[tag=elec.v230] run function elec:grid/borne_400",
   "function elec:dev/pwr with entity @s data",
   f"scoreboard players set #w elec {VA_BORNE}",
   "execute if score @s elec.st matches 1 if score @s elec.pwr matches 1 run function elec:grid/addload with entity @s data",
   "execute if score #m10 elec matches 3 run function elec:grid/borne_vis")
fn("grid/borne_400", "tag @s remove elec.v230", "tag @s add elec.v400")   # chargers placed before 1.2 (7 kW single phase)
fn("grid/borne_vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   'data modify storage elec:scr st set value {text:"HORS TENSION",color:"red"}',
   'execute if score @s elec.pwr matches 1 if score @s elec.st matches 0 run data modify storage elec:scr st set value {text:"PRÊTE\\nbranchez le véhicule",color:"green"}',
   'execute if score @s elec.pwr matches 1 if score @s elec.st matches 1 run data modify storage elec:scr st set value {text:"EN CHARGE\\n22 kW · 3 × 32 A",color:"aqua"}',
   "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st",
   'execute if score @s elec.pwr matches 1 if score @s elec.st matches 1 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{id:"minecraft:cyan_concrete"},brightness:{sky:15,block:15}}',
   'execute if score @s elec.pwr matches 1 if score @s elec.st matches 0 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{id:"minecraft:lime_concrete"},brightness:{sky:15,block:15}}',
   'execute if score @s elec.pwr matches 0 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{id:"minecraft:gray_concrete"},brightness:{sky:0,block:0}}')
fn("use/borne",
   "function elec:dev/pwr with entity @s data",
   "execute if score @s elec.pwr matches 0 run return run " + bar("@a[tag=elec.actor]", "Borne hors tension : vérifiez le coffret et le transformateur.", "red"),
   "execute store success score @s elec.st if score @s elec.st matches 0",
   "execute if score @s elec.st matches 1 run " + snd("borne.debut", 0.8),
   "execute if score @s elec.st matches 0 run " + snd("borne.fin", 0.8),
   "execute if score @s elec.st matches 1 run " + bar("@a[tag=elec.actor]", "Recharge démarrée : 22 kW triphasé (32 A par phase) sur le réseau", "aqua"),
   "execute if score @s elec.st matches 0 run " + bar("@a[tag=elec.actor]", "Recharge arrêtée", "gray"),
   "function elec:grid/borne_vis")

# ---- board protection: thermal (overload) + magnetic (short circuit)
fn("grid/tr_addload",
   "$scoreboard players operation t$(tr) elec.l1 += #w1 elec",
   "$scoreboard players operation t$(tr) elec.l2 += #w2 elec",
   "$scoreboard players operation t$(tr) elec.l3 += #w3 elec",
   "$scoreboard players operation t$(tr) elec.load += #w elec")
fn("grid/cool",
   "scoreboard players remove @s elec.heat 25",
   "execute if score @s elec.heat matches ..-1 run scoreboard players set @s elec.heat 0")
# ---- transformer protection
fn("grid/tr_prot",
   "execute unless score @s elec.st matches 1 run return run function elec:grid/cool",
   "function elec:grid/tr_load with entity @s data",
   "scoreboard players operation #den elec = @s elec.kva",
   "scoreboard players operation #den elec *= #10 elec",
   "execute if score #den elec matches ..0 run scoreboard players set #den elec 500",
   "scoreboard players operation #pct elec = #wm elec",
   "scoreboard players operation #pct elec /= #den elec",
   "scoreboard players operation @s elec.pct = #pct elec",
   "execute if score #pct elec matches 500.. run return run function elec:grid/tr_trip_cc",
   "execute if score #pct elec matches 106.. run scoreboard players operation @s elec.heat += #pct elec",
   "execute if score #pct elec matches 106.. run scoreboard players remove @s elec.heat 100",
   "execute if score #pct elec matches ..105 run function elec:grid/cool",
   "execute if score #pct elec matches 111.. if score #m10 elec matches 0 run particle minecraft:large_smoke ~ ~0.6 ~ 0.25 0.1 0.25 0.01 4",
   "execute if score @s elec.heat matches 40000.. run function elec:grid/tr_trip_th")
# #w = total apparent power (VA); #wm = 3 x the most loaded phase (what heats the transformer)
fn("grid/tr_load",
   "$scoreboard players operation #w elec = t$(net) elec.load",
   "$scoreboard players operation #wm elec = t$(net) elec.l1",
   "$scoreboard players operation #wm elec > t$(net) elec.l2",
   "$scoreboard players operation #wm elec > t$(net) elec.l3",
   "scoreboard players operation #wm elec *= #3 elec",
   "$scoreboard players operation #w1 elec = t$(net) elec.l1",
   "$scoreboard players operation #w2 elec = t$(net) elec.l2",
   "$scoreboard players operation #w3 elec = t$(net) elec.l3")
fn("grid/tr_trip_th",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 2",
   "scoreboard players set @s elec.heat 0",
   "function elec:grid/tr_vis",
   snd("tgbt.trip", 1.2, 0.85),
   tell("@a[distance=..48]", tc("⚡ Transformateur n°", "gold"), sc("@s", "elec.net"),
        tc(" en surcharge : déclenchement du disjoncteur BT général. Tous les coffrets reliés sont hors tension.", "yellow")))
fn("grid/tr_trip_cc",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 3",
   "function elec:grid/tr_vis",
   "function elec:grid/cc_fx_small",
   tell("@a[distance=..48]", tc("⚡ Court-circuit BT au transformateur n°", "red"), sc("@s", "elec.net")))

# ---- short-circuit / arc effects
fn("grid/cc_fx_small",
   "particle minecraft:electric_spark ~ ~0.3 ~ 0.3 0.3 0.3 0.8 60",
   "particle minecraft:large_smoke ~ ~0.3 ~ 0.2 0.2 0.2 0.02 12",
   snd("arc.petit", 1.2))
fn("grid/cc_fx_big",
   "particle minecraft:explosion ~ ~0.5 ~ 0.4 0.4 0.4 0 6",
   "particle minecraft:electric_spark ~ ~0.5 ~ 0.6 0.6 0.6 1.2 160",
   "particle minecraft:lava ~ ~0.5 ~ 0.3 0.3 0.3 0 12",
   "particle minecraft:large_smoke ~ ~0.8 ~ 0.4 0.4 0.4 0.03 40",
   snd("arc.fort", 2),
   "execute as @a[distance=..2.5,gamemode=!creative,gamemode=!spectator] run damage @s 8 minecraft:lightning_bolt",
   "execute as @a[distance=..2.5] run " + f'title @s actionbar {tc("⚡ ARC ÉLECTRIQUE – brûlure !", "red", bold=True)}')

# ---- water on a live device -> short circuit
# ---- MV / HV proximity zone (warning)
fn("grid/dma",
   "execute if entity @s[tag=elec.transfo] run " + bar("@a[distance=..4]", "⚠ DANGER – zone de voisinage HTA 20 kV : ne pas démonter sans consignation", "red"),
   "execute if entity @s[tag=elec.source] run " + bar("@a[distance=..5]", "⚠ DANGER DE MORT – HTB 63 kV : consignation obligatoire avant toute intervention", "red"))

# ---- transformer / substation displays
def stat_lines(store="st"):
    return lambda txt, col, **kw: app(txt, col, store=store, **kw)


S_ = stat_lines()
fn("grid/tr_vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "function elec:grid/tr_hdr with entity @s data",
   "function elec:grid/tr_up with entity @s data",
   "execute if score @s elec.st matches 1 if score #up elec matches 1 run function elec:grid/tr_pct",
   "execute if score @s elec.st matches 1 if score #up elec matches 0 run " + S_("⚠ Pas de tension HTA (poste source)", "gold"),
   "execute if score @s elec.st matches 0 run " + S_("○ Interrupteur HTA ouvert", "green"),
   "execute if score @s elec.st matches 2 if score @s elec.cause matches 2 run " + S_("⚡ Déclenché : surcharge", "gold"),
   "execute if score @s elec.st matches 2 if score @s elec.cause matches 3 run " + S_("⚡ Déclenché : court-circuit BT", "red"),
   "execute if score @s elec.st matches 3 run " + S_("✖ Fusibles HTA fondus", "red"),
   "execute if score @s elec.lock matches 1.. run " + S_("\n⚠ CONSIGNÉ", "yellow", bold=True),
   "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..1.5] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st")
fn("grid/tr_hdr", '$data modify storage elec:scr st set value [{text:"TR n°$(net) · 20 kV / 400 V · $(kva) kVA\\n",color:"white"}]')
fn("grid/tr_up", "$execute store result score #up elec run scoreboard players get s$(src) elec.pw")
fn("grid/tr_pct",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.pct",
   "function elec:grid/tr_pct2 with storage elec:scr v")
fn("grid/tr_pct2", '$data modify storage elec:scr st append value {text:"● En service · charge $(p) %",color:"red"}')
fn("grid/src_vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "function elec:grid/src_hdr with entity @s data",
   "execute if score @s elec.st matches 1 run " + S_("● Départ HTA fermé (en service)", "red"),
   "execute if score @s elec.st matches 0 run " + S_("○ Départ HTA ouvert", "green"),
   "execute if score @s elec.st matches 2 run " + S_("⚡ Départ HTA déclenché (défaut)", "gold"),
   "execute if score @s elec.lock matches 1.. run " + S_("\n⚠ CONSIGNÉ", "yellow", bold=True),
   "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..1.5] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st")
fn("grid/src_hdr", '$data modify storage elec:scr st set value [{text:"POSTE SOURCE n°$(net) · 63 kV / 20 kV\\n",color:"white"}]')

def dec(src, a, b):
    """score in tenths (src = 'holder objective') -> storage elec:scr v.<a> (units), v.<b> (tenths)"""
    return [f"scoreboard players operation #x elec = {src}", "scoreboard players operation #x elec /= #10 elec",
            f"execute store result storage elec:scr v.{a} int 1 run scoreboard players get #x elec",
            f"scoreboard players operation #x elec = {src}", "scoreboard players operation #x elec %= #10 elec",
            f"execute store result storage elec:scr v.{b} int 1 run scoreboard players get #x elec"]


PH3 = [dec(f"@s elec.i{k}", "i" + c, "j" + c) for k, c in ((1, "a"), (2, "b"), (3, "c"))]

# ---- board: full display (rating, current, trip cause)
fn("grid/cof_up",
   "$execute store result score #up elec run scoreboard players get t$(tr) elec.pw",
   "execute if score #up elec matches 0 run " + S_("\n⚠ Pas de tension amont (transfo)", "gold"),
   "execute if score #up elec matches 1 run function elec:grid/cof_amp")
fn("grid/cof_amp",
   PH3,
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.pct",
   "function elec:grid/cof_amp2 with storage elec:scr v")
fn("grid/cof_amp2", '$data modify storage elec:scr st append value {text:"\\nL1 $(ia),$(ja) · L2 $(ib),$(jb) · L3 $(ic),$(jc) A · $(p) %",color:"aqua"}')

# ---- voltage present on each device (tester, multimeter, shock)
fn("comp/volt",
   "scoreboard players set #volt elec 0",
   "execute if entity @s[tag=elec.source] if score @s elec.st matches 1 run return run scoreboard players set #volt elec 63000",
   "execute if entity @s[tag=elec.transfo] run return run function elec:grid/tr_volt with entity @s data",
   "function elec:dev/pwr with entity @s data",
   "execute if entity @s[tag=elec.cof] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 400",
   "execute if entity @s[tag=elec.v24] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 24",
   "execute if entity @s[tag=elec.v230] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 230",
   "execute if entity @s[tag=elec.v400] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 400")
fn("grid/tr_volt",
   "$execute if score @s elec.st matches 1 if score s$(src) elec.pw matches 1 run scoreboard players set #volt elec 20000")

# ---- removal while live: LV (gloves possible) / HV (deadly arc)
fn("comp/try_dismantle",
   "function elec:flt/touch_chk",
   "execute if score #uc elec matches 1 run return 0",
   "function elec:comp/volt",
   "execute if score #volt elec matches 1000.. run return run function elec:grid/ht_arc",
   "scoreboard players set #shock elec 0",
   'execute if score #volt elec matches 200.. as @a[tag=elec.actor,limit=1] unless items entity @s weapon.offhand *[minecraft:custom_data~{elec:"gants"}] run scoreboard players set #shock elec 1',
   "execute if score #shock elec matches 1 run return run function elec:comp/shock",
   "execute if score #volt elec matches 200.. as @a[tag=elec.actor] run " + tell(
       "@s", tc("⚠ Intervention sous tension avec gants isolants. ", "gold"), tc("Démontage effectué – la consignation reste la règle !", "gray")),
   "function elec:comp/dismantle")
fn("grid/ht_arc",
   "function elec:grid/cc_fx_big",
   "execute as @a[tag=elec.actor,limit=1] at @s run function elec:p/shock",
   "execute if entity @s[tag=elec.transfo] run scoreboard players set @s elec.st 3",
   "execute if entity @s[tag=elec.transfo] run function elec:grid/tr_vis",
   "execute if entity @s[tag=elec.source] run scoreboard players set @s elec.st 2",
   "execute if entity @s[tag=elec.source] run scoreboard players set @s elec.cause 3",
   "execute if entity @s[tag=elec.source] run function elec:grid/src_vis")
fn("p/shock",
   "execute if score #volt elec matches 1000.. run damage @s 40 minecraft:lightning_bolt",
   "execute if score #volt elec matches 400..999 run damage @s 16 minecraft:lightning_bolt",
   "execute if score #volt elec matches ..399 run damage @s 10 minecraft:lightning_bolt",
   "effect give @s minecraft:slowness 4 3 true",
   "effect give @s minecraft:nausea 7 0 true",
   "effect give @s minecraft:darkness 3 0 true",
   "particle minecraft:electric_spark ~ ~1 ~ 0.3 0.6 0.3 0.8 80",
   snd("choc", 1, 1, cat="player"),
   "playsound minecraft:entity.player.hurt_on_fire player @a ~ ~ ~ 1 0.8",
   "execute if score #volt elec matches 1000.. run " + f'title @s title {tc("⚡ ARC ÉLECTRIQUE HT", "red", bold=True)}',
   "execute if score #volt elec matches ..999 run " + f'title @s title {tc("⚡ ÉLECTRISATION", "red", bold=True)}',
   f'title @s subtitle {tc("Partie active sous tension touchée", "gold")}',
   "execute if score #volt elec matches 1000.. run " + tell("@s", tc("⚡ Arc électrique haute tension ! ", "red", bold=True),
        tc("En HTA/HTB, les gants BT ne protègent pas : ouvrez l'appareil, posez le cadenas, vérifiez l'absence de tension.", "gold")),
   "execute if score #volt elec matches ..999 run " + tell("@s", tc("⚡ Électrisation ! ", "red", bold=True), tc("Vous avez touché une partie active sous ", "red"),
        '{score:{name:"#volt",objective:"elec"},color:"red"}', tc(" V. ", "red"),
        tc("Consignez avant d'intervenir : séparer, condamner, identifier, VAT, MALT-CC. Ou gants isolants en main gauche.", "gold")))

# ---- right-click actions
TOGGLE_HT = lambda what, okmsg, offmsg: [
    "scoreboard players operation #st elec = @s elec.st",
    "execute if score #st elec matches 2 run scoreboard players set @s elec.st 0",
    "execute if score #st elec matches 2 run " + bar("@a[tag=elec.actor]", f"{what} réarmé (ouvert). Cherchez la cause avant de refermer !", "yellow"),
    "execute if score #st elec matches 1 run scoreboard players set @s elec.st 0",
    "execute if score #st elec matches 1 run " + bar("@a[tag=elec.actor]", offmsg, "green"),
    "execute if score #st elec matches 0 if score @s elec.lock matches 1.. run return run " + tell(
        "@a[tag=elec.actor]", tc("⚠ CONSIGNÉ ", "red", bold=True), tc("– retirez le cadenas avant de remettre sous tension.", "red")),
    "execute if score #st elec matches 0 run scoreboard players set @s elec.st 1",
    "execute if score #st elec matches 0 run scoreboard players set @s elec.cause 0",
    "execute if score #st elec matches 0 run " + bar("@a[tag=elec.actor]", okmsg, "red"),
    snd("hta", 1.5),
    "execute if score @s elec.st matches 1 run " + snd("mise_sous_tension", 1.2)]
fn("use/transfo",
   "execute if score @s elec.st matches 3 if score @s elec.lock matches 1.. run return run function elec:grid/tr_fuses",
   "execute if score @s elec.st matches 3 run return run " + tell("@a[tag=elec.actor]", tc("✖ Fusibles HTA fondus. ", "red"),
        tc("Consignez le transformateur (cadenas) puis clic droit pour remplacer les fusibles.", "gray")),
   TOGGLE_HT("Interrupteur HTA", "Interrupteur HTA fermé – transformateur en service", "Interrupteur HTA ouvert – BT hors tension"),
   "function elec:grid/tr_vis")
# transformer hum, only when energised (every 2 s, the sound lasts 2.1 s)
fn("grid/tr_hum", "$execute if score t$(net) elec.pw matches 1 run " + snd("transfo", 0.8, 1, "@a[distance=..12]"))
fn("grid/tr_fuses",
   "scoreboard players set @s elec.st 0",
   snd("tournevis"),
   tell("@a[tag=elec.actor]", tc("✔ Fusibles HTA remplacés. ", "green"), tc("Retirez le cadenas puis refermez l'interrupteur.", "gray")),
   "function elec:grid/tr_vis")
fn("use/source",
   TOGGLE_HT("Départ HTA", "Départ HTA fermé – réseau 20 kV sous tension", "Départ HTA ouvert – transformateurs hors tension"),
   "function elec:grid/src_vis")
patch("comp/use", "execute if entity @s[tag=elec.mse] run return run function elec:use/module",
      "execute if entity @s[tag=elec.mse] run return run function elec:use/module\n"
      "execute if entity @s[tag=elec.transfo] run return run function elec:use/transfo\n"
      "execute if entity @s[tag=elec.source] run return run function elec:use/source\n"
      "execute if entity @s[tag=elec.borne] run return run function elec:use/borne")
patch("comp/use", '''execute if score #tool elec matches 4 run return run function elec:tool/cadenas''',
      '''execute if score #tool elec matches 4 run return run function elec:tool/cadenas
execute as @a[tag=elec.actor,limit=1] if items entity @s weapon.mainhand *[minecraft:custom_data~{elec:"pince"}] run return run function elec:tool/pince_as''')
fn("tool/pince_as", "execute as @e[type=minecraft:marker,tag=elec.comp,distance=..1.5] if score @s elec.uid = #uid elec at @s run function elec:tool/pince")

# ---- tools
fn("tool/pince",
   snd("pince", 0.7),
   "execute if entity @s[tag=elec.cof] run return run function elec:tool/pince_cof",
   "execute if entity @s[tag=elec.transfo] run return run function elec:tool/pince_tr",
   "function elec:dev/pwr with entity @s data",
   "scoreboard players set #w elec 0",
   [f"execute if entity @s[tag=elec.{t}] if score @s elec.sig matches 1 run scoreboard players set #w elec {w}" for t, w in WATT.items()],
   "execute if entity @s[tag=elec.gros] if score @s elec.sig matches 1 run function elec:grid/gros_va",
   f"execute if entity @s[tag=elec.borne] if score @s elec.st matches 1 if score @s elec.pwr matches 1 run scoreboard players set #w elec {VA_BORNE}",
   f"execute if entity @s[tag=elec.api] if score @s elec.pwr matches 1 run scoreboard players set #w elec {VA_API}",
   "execute unless score @s elec.ph matches 0..3 run function elec:grid/ph_init",
   "scoreboard players operation #w elec *= #10 elec",
   # rounded to the nearest 0.1 A
   "execute if score @s elec.ph matches 0 run scoreboard players add #w elec 346",
   "execute if score @s elec.ph matches 0 run scoreboard players operation #w elec /= #692 elec",
   "execute unless score @s elec.ph matches 0 run scoreboard players add #w elec 115",
   "execute unless score @s elec.ph matches 0 run scoreboard players operation #w elec /= #230 elec",
   "function elec:tool/pince_show")
fn("tool/pince_show",
   "scoreboard players operation #x elec = #w elec",
   "scoreboard players operation #x elec /= #10 elec",
   "execute store result storage elec:scr v.ax int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = #w elec",
   "scoreboard players operation #x elec %= #10 elec",
   "execute store result storage elec:scr v.ay int 1 run scoreboard players get #x elec",
   "execute store result storage elec:scr v.ph int 1 run scoreboard players get @s elec.ph",
   "execute if score @s elec.ph matches 0 run function elec:tool/pince_msg3 with storage elec:scr v",
   "execute unless score @s elec.ph matches 0 run function elec:tool/pince_msg with storage elec:scr v")
fn("tool/pince_msg", '$title @a[tag=elec.actor] actionbar [{text:"Pince ampèremétrique : ",color:"yellow"},{text:"I = $(ax),$(ay) A",color:"aqua"},{text:" sur la phase L$(ph) (monophasé 230 V)",color:"gray"}]')
fn("tool/pince_msg3", '$title @a[tag=elec.actor] actionbar [{text:"Pince ampèremétrique : ",color:"yellow"},{text:"I = $(ax),$(ay) A",color:"aqua"},{text:" par phase (triphasé 400 V)",color:"gray"}]')
fn("tool/pince_cof",
   "execute unless score @s elec.st matches 1 run return run " + bar("@a[tag=elec.actor]", "Pince ampèremétrique : I = 0 A (disjoncteur ouvert)", "yellow"),
   "execute store result storage elec:scr v.c int 1 run scoreboard players get @s elec.cal",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.pct",
   PH3,
   "function elec:grid/neutral",
   dec("#in elec", "na", "nb"),
   "function elec:tool/pince_cof2 with storage elec:scr v")
fn("tool/pince_cof2", '$title @a[tag=elec.actor] actionbar [{text:"Pince : ",color:"yellow"},{text:"L1 $(ia),$(ja) · L2 $(ib),$(jb) · L3 $(ic),$(jc) · N $(na),$(nb) A",color:"aqua"},{text:" · calibre $(c) A · charge $(p) %",color:"gray"}]')
fn("tool/pince_tr",
   "function elec:grid/tr_load with entity @s data",
   "scoreboard players operation #x elec = #w elec",
   "scoreboard players operation #x elec /= #1000 elec",
   "execute store result storage elec:scr v.kw int 1 run scoreboard players get #x elec",
   [[f"scoreboard players operation #x elec = #w{k} elec", "scoreboard players operation #x elec /= #230 elec",
     f"execute store result storage elec:scr v.i{c} int 1 run scoreboard players get #x elec",
     f"execute unless score @s elec.st matches 1 run data modify storage elec:scr v.i{c} set value 0"] for k, c in ((1, "a"), (2, "b"), (3, "c"))],
   "execute store result storage elec:scr v.kva int 1 run scoreboard players get @s elec.kva",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.pct",
   "execute unless score @s elec.st matches 1 run data modify storage elec:scr v.p set value 0",
   "execute unless score @s elec.st matches 1 run data modify storage elec:scr v.kw set value 0",
   "function elec:tool/pince_tr2 with storage elec:scr v")
fn("tool/pince_tr2", '$title @a[tag=elec.actor] actionbar [{text:"Pince (côté BT) : ",color:"yellow"},{text:"L1 $(ia) · L2 $(ib) · L3 $(ic) A · $(kw) kVA",color:"aqua"},{text:" sur $(kva) kVA · charge $(p) %",color:"gray"}]')

fn("tool/vat",
   "function elec:comp/volt",
   "execute if score #volt elec matches 60000.. run return run function elec:grid/vat_ht {txt:\"HTB 63 kV\"}",
   "execute if score #volt elec matches 1000.. run return run function elec:grid/vat_ht {txt:\"HTA 20 kV\"}",
   "execute if score #volt elec matches 1.. run title @a[tag=elec.actor] actionbar [" + tc("VAT : ⚠ PRÉSENCE DE TENSION ", "red", bold=True) + ',{score:{name:"#volt",objective:"elec"},color:"red"},' + tc(" V", "red") + "]",
   "execute if score #volt elec matches 1.. run " + snd("vat.presence", 0.8),
   "execute if score #volt elec matches 0 run " + bar("@a[tag=elec.actor]", "VAT : ✔ ABSENCE DE TENSION (testez la VAT avant/après sur une source connue)", "green"),
   "execute if score #volt elec matches 0 run " + snd("vat.absence", 0.7))
fn("grid/vat_ht",
   '$title @a[tag=elec.actor] actionbar [{text:"VAT HT : ⚠ PRÉSENCE DE TENSION $(txt) – DANGER DE MORT",color:"red",bold:true}]',
   snd("vat.ht"))
patch("tool/multi", 'execute if entity @s[tag=elec.pc] run',
      'execute if entity @s[tag=elec.transfo] run ' + bar("@a[tag=elec.actor]", "Multimètre : côté BT 400 V entre phases / 230 V phase-neutre (si en service). Côté HTA : interdit !", "yellow") + "\n"
      'execute if entity @s[tag=elec.source] run ' + bar("@a[tag=elec.actor]", "Multimètre : interdit en HTB ! Utilisez la VAT HT et la perche.", "red") + "\n"
      'execute if entity @s[tag=elec.borne] run ' + bar("@a[tag=elec.actor]", "Multimètre : 400 V~ triphasé si le coffret est fermé · pince pour le courant", "yellow") + "\n"
      'execute if entity @s[tag=elec.pc] run')
fn("tool/cadenas",
   "execute unless entity @s[tag=elec.cof] unless entity @s[tag=elec.transfo] unless entity @s[tag=elec.source] run return run " + bar("@a[tag=elec.actor]", "Le cadenas se pose sur un tableau, un transformateur ou un poste source.", "gray"),
   "scoreboard players operation #pid elec = @a[tag=elec.actor,limit=1] elec.pid",
   "execute if score @s elec.st matches 1 run return run " + tell("@a[tag=elec.actor]", tc("Séparez d'abord : ", "red"), tc("ouvrez l'appareil (O) avant de le condamner.", "gray")),
   "execute if score @s elec.lock matches 1.. unless score @s elec.lock = #pid elec run return run " + tell("@a[tag=elec.actor]", tc("Ce cadenas appartient à un autre intervenant !", "red")),
   "execute if score @s elec.lock matches 1.. run return run function elec:tool/cadenas_off",
   "scoreboard players operation @s elec.lock = #pid elec",
   snd("cadenas.pose"),
   tell("@a[tag=elec.actor]", tc("⚠ Appareil condamné (cadenas posé). ", "yellow"), tc("Identifiez le circuit puis vérifiez l'absence de tension avec la VAT.", "gray")),
   "function elec:grid/vis_any")
patch("tool/cadenas_off", "function elec:cof/vis", "function elec:grid/vis_any")
patch("lbl/upd", "execute if entity @s[tag=elec.api] run function elec:plc/leds",
      "execute if entity @s[tag=elec.api] run function elec:plc/leds\n"
      "execute if entity @s[tag=elec.transfo] run function elec:grid/tr_vis\n"
      "execute if entity @s[tag=elec.source] run function elec:grid/src_vis\n"
      "execute if entity @s[tag=elec.borne] run function elec:lbl/borne with entity @s data\n"
      "execute if entity @s[tag=elec.borne] run function elec:grid/borne_vis")
fn("lbl/borne", '$' + LBLSEL + ' {text:"Réseau n°$(net)",color:"black"}')

# ---- placement: numbers, upstream links, default values
patch("place/setup", "execute if entity @s[tag=elec.api] run function elec:place/free_net",
      "execute if entity @s[tag=elec.api] run function elec:place/free_net\n"
      "execute if entity @s[tag=elec.source] run function elec:place/free_src\n"
      "execute if entity @s[tag=elec.transfo] run function elec:place/free_tr")
patch("place/setup", "execute store result entity @s data.net int 1 run scoreboard players get #n elec",
      "execute store result entity @s data.net int 1 run scoreboard players get #n elec\n"
      "execute if entity @s[tag=elec.cof] run function elec:place/link_tr\n"
      "execute if entity @s[tag=elec.cpi] run function elec:place/link_tr\n"
      "execute if entity @s[tag=elec.coffret] run function elec:place/def_coffret\n"
      "execute if entity @s[tag=elec.tgbt] run function elec:place/def_tgbt\n"
      "execute if entity @s[tag=elec.transfo] run function elec:place/link_src")
patch("place/setup", snd("pose", 0.8),
      snd("pose", 0.8) + "\n"
      'execute if entity @s[tag=elec.source] run interaction_height_placeholder\n'
      'execute if entity @s[tag=elec.tgbt] run interaction_height_placeholder\n'
      "execute if entity @s[tag=elec.tgbt] as @a[tag=elec.placer] run " + tell("@s", tc("TGBT posé : il alimente le réseau n°", "yellow"), sc("#n"), tc(" (250 A, Icu 36 kA). Tournevis : calibre, Ir, pouvoir de coupure, Vigi.", "gray")) + "\n"
      "execute if entity @s[tag=elec.cpi] run scoreboard players operation #t elec = @s elec.tr\n"
      "execute if entity @s[tag=elec.cpi] as @a[tag=elec.placer] run " + tell("@s", tc("CPI posé : il surveille le transformateur n°", "aqua"), sc("#t"), tc(". Il ne sert qu'en régime IT (tournevis sur le transformateur).", "gray")) + "\n"
      "execute if entity @s[tag=elec.source] as @a[tag=elec.placer] run " + tell("@s", tc("Poste source n°", "red"), sc("#n"), tc(" en service (63 kV / 20 kV). Reliez-y vos transformateurs.", "gray")) + "\n"
      "execute if entity @s[tag=elec.transfo] as @a[tag=elec.placer] run " + tell("@s", tc("Transformateur n°", "red"), sc("#n"), tc(" posé (50 kVA, régime TT). Clic droit pour fermer l'interrupteur HTA. Tournevis : poste source, puissance, régime de neutre.", "gray")))
for _t in ("source", "tgbt"):
    F["data/elec/function/place/setup.mcfunction"] = F["data/elec/function/place/setup.mcfunction"].replace(
        f"execute if entity @s[tag=elec.{_t}] run interaction_height_placeholder\n",
        f"execute if entity @s[tag=elec.{_t}] as @e[type=minecraft:interaction,tag=elec.hit,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s height set value 2.0f\n")
for kind, tag in (("src", "source"), ("tr", "transfo")):
    fn(f"place/free_{kind}",
       "scoreboard players set #n elec 0",
       [f"execute if score #n elec matches 0 unless entity @e[type=minecraft:marker,tag=elec.{tag},tag=!elec.new,scores={{elec.net={i}}}] run scoreboard players set #n elec {i}" for i in range(1, 9)],
       "execute if score #n elec matches 0 run scoreboard players set #n elec 8",
       "scoreboard players set @s elec.heat 0",
       "scoreboard players set @s elec.cause 0")
F["data/elec/function/place/t/source.mcfunction"] += "scoreboard players set @s elec.st 1\n"
for _t in ("source", "tgbt"):
    patch(f"place/t/{_t}", "setblock ~ ~ ~ minecraft:barrier",
          "setblock ~ ~ ~ minecraft:barrier\nexecute if block ~ ~1 ~ minecraft:air run setblock ~ ~1 ~ minecraft:barrier")
patch("comp/dismantle", "execute if entity @s[tag=elec.solid] run setblock ~ ~ ~ minecraft:air",
      "execute if entity @s[tag=elec.solid] run setblock ~ ~ ~ minecraft:air\n"
      "execute if entity @s[tag=elec.source] if block ~ ~1 ~ minecraft:barrier run setblock ~ ~1 ~ minecraft:air\n"
      "execute if entity @s[tag=elec.tgbt] if block ~ ~1 ~ minecraft:barrier run setblock ~ ~1 ~ minecraft:air")

# ---- wiring / settings (palettes): board, transformer, substation
def btn_cfg(label, val, color="white", tip=None, w=34):
    b = {"label": {"text": label, "color": color}, "width": w, "action": {"type": "minecraft:run_command", "command": f"trigger elec.cfg set {val}"}}
    if tip:
        b["tooltip"] = tip
    return b


patch("ui/cfg_net", "execute if entity @s[tag=elec.api] as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #n elec run scoreboard players add #dup elec 1",
      "execute if entity @s[tag=elec.api] as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #n elec run scoreboard players add #dup elec 1\n"
      "execute if entity @s[tag=elec.transfo] as @e[type=minecraft:marker,tag=elec.transfo] if score @s elec.net = #n elec run scoreboard players add #dup elec 1\n"
      "execute if entity @s[tag=elec.source] as @e[type=minecraft:marker,tag=elec.source] if score @s elec.net = #n elec run scoreboard players add #dup elec 1")
fn("ui/cfg_src",
   "scoreboard players operation @s elec.src = #val elec",
   "scoreboard players remove @s elec.src 60",
   "execute store result entity @s data.src int 1 run scoreboard players get @s elec.src")
# ---- kit: fewer conveyors, plus the new devices
F["data/elec/function/kit.mcfunction"] = F["data/elec/function/kit.mcfunction"].replace("loot give @s loot elec:item/conv\n" * 6, "loot give @s loot elec:item/conv\n" * 3)
