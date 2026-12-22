# =====================================================================  PRIMARY SUBSTATION, HV SIDE (1.7)
# Executed by gen_dp.py after sch.py.
#
# The HV yard of primary substation n°S (S = 1..8, its devices carry elec.net = S, tag elec.htb):
#   63 kV line -> disconnector (sht) -> circuit breaker (dht) -> HV/MV transformer 36 MVA (tht, on-load tap changer
#   rch) -> 20 kV busbar (jdb, capacitor bank bcd) -> MV feeder of the substation (the "source" device, unchanged).
# Without an HV/MV transformer the substation behaves as before (an ideal 63 kV source). With one (ph<S> elec.has):
#   * the feeder s<S> is live only if every disconnector and breaker of S is closed (gate after src_pub);
#   * every 10 ticks, the load of S is computed: a town (peak 0 / 14 / 28 / 40 MW, cos phi 0.85, hourly profile on
#     the time of the game) plus the transformers of the game it feeds (cos phi 0.9), minus the capacitor steps.
#     S = sqrt(P² + Q²), cos phi, currents, load of the transformer, HV voltage (101.5 % at no load, -3 % at full
#     load), voltage drop of the transformer ((0.5 P + 12 Q) % of 36 MVA) and the MV voltage
#     U = 20.6 kV x U_HV x (1 + (tap - 9) x 1.5 %) x (1 - drop), shown on the MV metering cells (CM).
#   * the tap changer in AUTO keeps U within ±1 % of its setpoint (5 s, then 2 s between steps); the capacitor bank in
#     AUTO switches 3 Mvar steps to keep tan phi <= 0.4 (10 s between steps); every step trips on loss of voltage.
#   * transformer above 120 % for 10 s: the breaker trips (log and alarm of the remote control desk).
# Mirrors on fake holders ph<S> (kept when the chunks are not loaded); pt<S> = counters of the current scan.
from geom import HTB_DEV, FOOT, HIT_H, sht_arm

# the devices are life-size (up to 4 blocks high, 3 x 3 for the transformer): their parts are looked up farther
HR = "..4.5"
TSELH = TSEL.replace("distance=..2]", f"distance={HR}]")
BSELH = BSEL.replace("distance=..2]", f"distance={HR}]")
assert TSELH != TSEL and BSELH != BSEL

HTB_OBJ = ["elec.has", "elec.cnt", "elec.so", "elec.dc", "elec.qc", "elec.tap", "elec.rmo", "elec.csg", "elec.rtt", "elec.ctm",
           "elec.vil", "elec.pp", "elec.qq", "elec.sa", "elec.u", "elec.uh", "elec.chg", "elec.ovt", "elec.cos", "elec.ih",
           "elec.ia", "elec.trp", "elec.mo"]
F["data/elec/function/grid/init.mcfunction"] += "".join(f"scoreboard objectives add {o} dummy\n" for o in HTB_OBJ) + \
    "".join(f"scoreboard players set #{c} elec {c}\n" for c in (4, 5, 9, 15, 36, 44, 62, 63, 120, 300, 1091, 3600, 46340))
HTBM = "@e[type=minecraft:marker,tag=elec.htb"
HOUR_PCT = [60, 55, 52, 50, 50, 52, 60, 72, 80, 82, 82, 83, 84, 82, 80, 78, 80, 88, 97, 100, 96, 88, 78, 68]   # town load, 0 h .. 23 h
VIL = [0, 14, 28, 40]                   # town: peak power (MW)
CSG = [2000, 2050, 2100]                # tap changer setpoints (10 V)
assert len(HOUR_PCT) == 24


def vtxt(text, color, **kw):
    """macro line: append a text with $(...) to the display being built"""
    return "$data modify storage elec:scr st append value " + tc(text, color, **kw)


# ---------------------------------------------------------------- every tick: state of the chain, gate of the feeder
fn("htb/tick",
   f"execute if entity {HTBM}] run function elec:htb/scan",
   [f"execute if score ph{s} elec.has matches 1 if score ph{s} elec.cut matches 1.. run scoreboard players set s{s} elec.pw 0" for s in R8],
   f"execute if score #m40 elec matches 10 as {HTBM},tag=elec.tht] at @s if entity @a[distance=..16] run function elec:htb/hum with entity @s data")
fn("htb/scan",
   [f"scoreboard players set pt{s} elec.{o} 0" for s in R8 for o in ("cnt", "cut", "so", "dc", "qc")],
   f"execute as {HTBM}] run function elec:htb/a with entity @s data",
   [f"execute if score pt{s} elec.cnt matches 1.. run function elec:htb/m {{ps:{s}}}" for s in R8])
fn("htb/a",
   "$scoreboard players add pt$(net) elec.cnt 1",
   "$execute if entity @s[tag=elec.sht] unless score @s elec.st matches 1 run scoreboard players add pt$(net) elec.cut 1",
   "$execute if entity @s[tag=elec.sht] unless score @s elec.st matches 1 run scoreboard players add pt$(net) elec.so 1",
   "$execute if entity @s[tag=elec.dht] if score ph$(net) elec.trp matches 1 run function elec:htb/dj_trp with entity @s data",
   "$execute if entity @s[tag=elec.dht] unless score @s elec.st matches 1 run scoreboard players add pt$(net) elec.cut 1",
   "$execute if entity @s[tag=elec.dht] if score @s elec.st matches 1 run scoreboard players add pt$(net) elec.dc 1",
   "$execute if entity @s[tag=elec.tht] run scoreboard players set ph$(net) elec.has 1",
   "$execute if entity @s[tag=elec.tht] run scoreboard players operation ph$(net) elec.vil = @s elec.vil",
   "$execute if entity @s[tag=elec.bcd] run scoreboard players operation pt$(net) elec.qc += @s elec.st",
   "$execute if entity @s[tag=elec.rch] run scoreboard players set ph$(net) elec.rmo 2",
   "$execute if entity @s[tag=elec.rch] if score @s elec.mo matches 1 run scoreboard players set ph$(net) elec.rmo 1",
   "$execute if entity @s[tag=elec.rch] run scoreboard players operation ph$(net) elec.csg = @s elec.csg")
fn("htb/m",
   *[f"$scoreboard players operation ph$(ps) elec.{o} = pt$(ps) elec.{o}" for o in ("cut", "so", "dc", "qc")],
   # a trip not yet applied by its breaker (chunk not loaded) keeps the substation cut
   "$execute if score ph$(ps) elec.trp matches 1 run scoreboard players set ph$(ps) elec.cut 1")
# pending trip, applied when the breaker is loaded again (macro: its data)
fn("htb/dj_trp",
   "$scoreboard players set ph$(net) elec.trp 0",
   "execute if score @s elec.st matches 1 run scoreboard players set @s elec.st 2")
fn("htb/hum", "$execute if score ph$(net) elec.has matches 1 unless score ph$(net) elec.cut matches 1.. run " + snd("transfo", 1.2, 0.75, "@a[distance=..16]"))
fpatch("tick", "function elec:hta/tick", "function elec:htb/tick\nfunction elec:hta/tick")

# ---------------------------------------------------------------- every 10 ticks: load flow of each substation
fn("htb/slow",
   "execute store result score #hr elec run time query time",
   "scoreboard players operation #hr elec /= #1000 elec",
   "scoreboard players add #hr elec 6",
   "scoreboard players operation #hr elec %= #24 elec",
   [f"execute if score #hr elec matches {h} run scoreboard players set #pct elec {v}" for h, v in enumerate(HOUR_PCT)],
   [f"scoreboard players set ph{s} elec.load 0" for s in R8],
   "execute as @e[type=minecraft:marker,tag=elec.transfo] run function elec:htb/pg with entity @s data",
   [f"execute if score ph{s} elec.has matches 1 run function elec:htb/calc {{ps:{s}}}" for s in R8],
   f"execute as {HTBM}] at @s if entity @a[distance=..24] run function elec:htb/vis")
F["data/elec/function/grid/slow.mcfunction"] += "function elec:htb/slow\n"
# in-game load (VA) of each substation: the transformers it feeds, directly or through the MV cells
fn("htb/pg",
   "$execute unless score t$(net) elec.pw matches 1 run return 0",
   "$scoreboard players set #fs elec $(src)",
   "$execute if score hx$(net) elec.pw matches 1 run scoreboard players operation #fs elec = hy$(net) elec.src",
   "execute unless score #fs elec matches 1..8 run return 0",
   "execute store result storage elec:scr hb.ps int 1 run scoreboard players get #fs elec",
   "$data modify storage elec:scr hb.t set value $(net)",
   "function elec:htb/pg2 with storage elec:scr hb")
fn("htb/pg2", "$scoreboard players operation ph$(ps) elec.load += t$(t) elec.load")
F["data/elec/function/hta/gate.mcfunction"] += \
    "$execute if score @s elec.st matches 1 if score hb$(net) elec.pw matches 1 run scoreboard players operation hy$(tr) elec.src = hb$(net) elec.src\n"


def put(o, v):
    return f"$scoreboard players operation ph$(ps) elec.{o} = {v} elec"


# units: P in 10 kW, Q in 10 kvar, S in 10 kVA, U in 10 V, U_HV and drop in per mille
fn("htb/calc",
   "$execute unless score ph$(ps) elec.tap matches 1..17 run scoreboard players set ph$(ps) elec.tap 9",
   "$execute if score ph$(ps) elec.cut matches 1.. run return run function elec:htb/dead {ps:$(ps)}",
   # town: peak (MW) x hourly % = 10 kW; Q = 0.62 P (cos phi 0.85)
   "$scoreboard players operation #p elec = ph$(ps) elec.vil",
   "scoreboard players operation #p elec *= #pct elec",
   "scoreboard players operation #q elec = #p elec",
   "scoreboard players operation #q elec *= #62 elec",
   "scoreboard players operation #q elec /= #100 elec",
   # the game: VA -> kVA, P = 0.9 S, Q = 0.44 S
   "$scoreboard players operation #g elec = ph$(ps) elec.load",
   "scoreboard players operation #g elec /= #1000 elec",
   "scoreboard players operation #x elec = #g elec",
   "scoreboard players operation #x elec *= #9 elec",
   "scoreboard players operation #x elec /= #100 elec",
   "scoreboard players operation #p elec += #x elec",
   "scoreboard players operation #x elec = #g elec",
   "scoreboard players operation #x elec *= #44 elec",
   "scoreboard players operation #x elec /= #1000 elec",
   "scoreboard players operation #q elec += #x elec",
   # capacitor steps (3 Mvar each)
   "$scoreboard players operation #x elec = ph$(ps) elec.qc",
   "scoreboard players operation #x elec *= #300 elec",
   "scoreboard players operation #q elec -= #x elec",
   # apparent power, cos phi, load, currents
   "scoreboard players operation #a elec = #p elec",
   "scoreboard players operation #a elec *= #p elec",
   "scoreboard players operation #b elec = #q elec",
   "scoreboard players operation #b elec *= #q elec",
   "scoreboard players operation #a elec += #b elec",
   "function elec:htb/sqrt",
   put("pp", "#p"), put("qq", "#q"), put("sa", "#r"),
   "scoreboard players set #c elec 100",
   "execute if score #r elec matches 1.. run scoreboard players operation #c elec = #p elec",
   "execute if score #r elec matches 1.. run scoreboard players operation #c elec *= #100 elec",
   "execute if score #r elec matches 1.. run scoreboard players operation #c elec /= #r elec",
   put("cos", "#c"),
   "scoreboard players operation #x elec = #r elec",
   "scoreboard players operation #x elec /= #36 elec",
   put("chg", "#x"),
   "scoreboard players operation #x elec = #r elec",
   "scoreboard players operation #x elec *= #1000 elec",
   "scoreboard players operation #x elec /= #3464 elec",
   put("ia", "#x"),
   "scoreboard players operation #x elec = #r elec",
   "scoreboard players operation #x elec *= #100 elec",
   "scoreboard players operation #x elec /= #1091 elec",
   put("ih", "#x"),
   # HV voltage: 1015 - S / 120 (per mille)
   "scoreboard players operation #uh elec = #r elec",
   "scoreboard players operation #uh elec /= #120 elec",
   "scoreboard players operation #uh elec *= #-1 elec",
   "scoreboard players add #uh elec 1015",
   put("uh", "#uh"),
   # drop of the transformer (per mille): (5 P + 120 Q) / 3600
   "scoreboard players operation #du elec = #p elec",
   "scoreboard players operation #du elec *= #5 elec",
   "scoreboard players operation #x elec = #q elec",
   "scoreboard players operation #x elec *= #120 elec",
   "scoreboard players operation #du elec += #x elec",
   "scoreboard players operation #du elec /= #3600 elec",
   # MV voltage
   "scoreboard players set #u elec 2060",
   "scoreboard players operation #u elec *= #uh elec",
   "scoreboard players operation #u elec /= #1000 elec",
   "$scoreboard players operation #x elec = ph$(ps) elec.tap",
   "scoreboard players remove #x elec 9",
   "scoreboard players operation #x elec *= #15 elec",
   "scoreboard players add #x elec 1000",
   "scoreboard players operation #u elec *= #x elec",
   "scoreboard players operation #u elec /= #1000 elec",
   "scoreboard players set #x elec 1000",
   "scoreboard players operation #x elec -= #du elec",
   "scoreboard players operation #u elec *= #x elec",
   "scoreboard players operation #u elec /= #1000 elec",
   put("u", "#u"),
   # automatic devices, protection
   "$execute if score ph$(ps) elec.rmo matches 1 run function elec:htb/reg {ps:$(ps)}",
   "$execute if entity @e[type=minecraft:marker,tag=elec.bcd,scores={elec.net=$(ps),elec.mo=1}] run function elec:htb/cap {ps:$(ps)}",
   "$function elec:htb/ovl {ps:$(ps)}")
fn("htb/dead",
   *[f"$scoreboard players set ph$(ps) elec.{o} 0" for o in ("pp", "qq", "sa", "u", "chg", "ia", "ih", "cos", "ovt", "rtt")],
   "$scoreboard players set ph$(ps) elec.uh 1015",
   # the capacitor steps trip on loss of voltage
   "$execute as @e[type=minecraft:marker,tag=elec.bcd,scores={elec.net=$(ps),elec.st=1..}] run scoreboard players set @s elec.st 0")
# integer square root of #a -> #r (Newton, from above)
fn("htb/sqrt",
   "scoreboard players set #r elec 0",
   "execute if score #a elec matches ..0 run return 0",
   "scoreboard players set #r elec 46340",
   "function elec:htb/sqrt_it")
fn("htb/sqrt_it",
   "scoreboard players operation #y elec = #a elec",
   "scoreboard players operation #y elec /= #r elec",
   "scoreboard players operation #y elec += #r elec",
   "scoreboard players operation #y elec /= #2 elec",
   "execute if score #y elec >= #r elec run return 0",
   "scoreboard players operation #r elec = #y elec",
   "function elec:htb/sqrt_it")
# tap changer, AUTO: band ±1 % of the setpoint, 5 s then 2 s between two steps
fn("htb/reg",
   "$scoreboard players operation #c elec = ph$(ps) elec.csg",
   "execute unless score #c elec matches 1900..2200 run scoreboard players set #c elec 2050",
   "scoreboard players operation #d elec = #c elec",
   "scoreboard players operation #d elec /= #100 elec",
   "scoreboard players operation #hi elec = #c elec",
   "scoreboard players operation #hi elec += #d elec",
   "scoreboard players operation #lo elec = #c elec",
   "scoreboard players operation #lo elec -= #d elec",
   "scoreboard players set #dir elec 0",
   "execute if score #u elec > #hi elec run scoreboard players set #dir elec -1",
   "execute if score #u elec < #lo elec run scoreboard players set #dir elec 1",
   "$execute if score #dir elec matches 0 run return run scoreboard players set ph$(ps) elec.rtt 0",
   "$scoreboard players add ph$(ps) elec.rtt 1",
   "$execute if score ph$(ps) elec.rtt matches ..9 run return 0",
   "$scoreboard players set ph$(ps) elec.rtt 6",
   "$execute if score #dir elec matches 1 if score ph$(ps) elec.tap matches 17.. run return 0",
   "$execute if score #dir elec matches -1 if score ph$(ps) elec.tap matches ..1 run return 0",
   "$scoreboard players operation ph$(ps) elec.tap += #dir elec",
   "$execute as @e[type=minecraft:marker,tag=elec.rch,scores={elec.net=$(ps)}] at @s run function elec:htb/tap_fx")
fn("htb/tap_fx", snd("commutateur", 1, 0.6, "@a[distance=..16]"), "function elec:htb/vis")
# capacitor bank, AUTO: a step in if Q > 0.4 P + 1.5 Mvar, a step out if Q < -1 Mvar; 10 s between two steps
fn("htb/cap",
   "$execute if score ph$(ps) elec.ctm matches 1.. run return run scoreboard players remove ph$(ps) elec.ctm 1",
   "scoreboard players operation #x elec = #p elec",
   "scoreboard players operation #x elec *= #4 elec",
   "scoreboard players operation #x elec /= #10 elec",
   "scoreboard players operation #y elec = #q elec",
   "scoreboard players operation #y elec -= #x elec",
   "scoreboard players set #dir elec 0",
   "execute if score #y elec matches 151.. run scoreboard players set #dir elec 1",
   "execute if score #q elec matches ..-101 run scoreboard players set #dir elec -1",
   "execute if score #dir elec matches 0 run return 0",
   "scoreboard players set #done elec 0",
   "$execute if score #dir elec matches 1 as @e[type=minecraft:marker,tag=elec.bcd,scores={elec.net=$(ps),elec.mo=1,elec.st=..2}] at @s run function elec:htb/cap_step",
   "$execute if score #dir elec matches -1 as @e[type=minecraft:marker,tag=elec.bcd,scores={elec.net=$(ps),elec.mo=1,elec.st=1..}] at @s run function elec:htb/cap_step",
   "$execute if score #done elec matches 1 run scoreboard players set ph$(ps) elec.ctm 20")
fn("htb/cap_step",
   "execute if score #done elec matches 1 run return 0",
   "scoreboard players set #done elec 1",
   "scoreboard players operation @s elec.st += #dir elec",
   "execute if score #dir elec matches 1 run " + snd("contacteur.on", 1, 0.7, "@a[distance=..16]"),
   "execute if score #dir elec matches -1 run " + snd("contacteur.off", 1, 0.7, "@a[distance=..16]"),
   "function elec:htb/vis")
# overload: above 120 % for 10 s, the HV breaker trips
fn("htb/ovl",
   "$execute unless score ph$(ps) elec.chg matches 121.. run return run scoreboard players set ph$(ps) elec.ovt 0",
   "$scoreboard players add ph$(ps) elec.ovt 1",
   "$execute if score ph$(ps) elec.ovt matches ..19 run return 0",
   "$scoreboard players set ph$(ps) elec.ovt 0",
   "$execute unless score ph$(ps) elec.dc matches 1.. run return 0",
   "$function elec:htb/trip {ps:$(ps)}")
fn("htb/trip",
   "scoreboard players set #done elec 0",
   "$execute as @e[type=minecraft:marker,tag=elec.dht,scores={elec.net=$(ps),elec.st=1}] at @s run function elec:htb/dj_trip",
   "$execute if score #done elec matches 0 run scoreboard players set ph$(ps) elec.trp 1",
   "$scoreboard players set ph$(ps) elec.cut 1",
   '$data modify storage elec:scr lg set value {msg:"PS$(ps) : déclenchement du disjoncteur HTB (surcharge du transformateur)",c:"red"}',
   "function elec:acr/log",
   "function elec:acr/alarm")
fn("htb/dj_trip",
   "scoreboard players set #done elec 1",
   "scoreboard players set @s elec.st 2",
   snd("tgbt.trip", 1.6, 0.7, "@a[distance=..32]"),
   "particle minecraft:electric_spark ~ ~1.1 ~ 0.4 0.3 0.4 0.6 40",
   tell("@a[distance=..32]", tc("⚡ Surcharge du transformateur HTB/HTA : ", "gold", bold=True), tc("le disjoncteur HTB du poste source n°", "yellow"),
        sc("@s", "elec.net"), tc(" a déclenché. Baissez la charge de la ville ou enclenchez les condensateurs avant de réarmer.", "yellow")),
   "function elec:htb/vis")

# ---------------------------------------------------------------- MV metering cell: voltage of the substation feeding the busbar
fpatch("hta/cm_calc", "scoreboard players remove #u elec 206",
       "scoreboard players set #ub elec 206\n"
       "data modify storage elec:scr hb.ps set value 0\n"
       "$execute store result storage elec:scr hb.ps int 1 run scoreboard players get hb$(net) elec.src\n"
       "function elec:htb/ub with storage elec:scr hb\n"
       "scoreboard players operation #u elec -= #ub elec")
fn("htb/ub", "$execute if score ph$(ps) elec.has matches 1 if score ph$(ps) elec.u matches 1.. run function elec:htb/ub2 {ps:$(ps)}")
fn("htb/ub2", "$scoreboard players operation #ub elec = ph$(ps) elec.u", "scoreboard players operation #ub elec /= #10 elec")

# ---------------------------------------------------------------- displays
# values of substation $(net) -> storage elec:scr v, #live (HV chain closed), #has (HV/MV transformer)
fn("htb/vals",
   "$data modify storage elec:scr v set value {net:$(net),qs:\"\",cp:\"\"}",
   "scoreboard players set #has elec 0",
   "scoreboard players set #live elec 0",
   "$execute if score ph$(net) elec.has matches 1 run scoreboard players set #has elec 1",
   "$execute if score ph$(net) elec.has matches 1 unless score ph$(net) elec.cut matches 1.. run scoreboard players set #live elec 1",
   "$execute unless score ph$(net) elec.tap matches 1..17 run scoreboard players set ph$(net) elec.tap 9",
   # values not computed yet (no HV/MV transformer so far): 0
   *[f"$scoreboard players add ph$(net) elec.{o} 0" for o in ("u", "uh", "pp", "qq", "cos", "chg", "ia", "ih")],
   "$scoreboard players operation #hv elec = ph$(net) elec.u",
   "scoreboard players operation #hv elec /= #10 elec",
   dec("#hv elec", "ua", "ub"),
   "$scoreboard players operation #hv elec = ph$(net) elec.uh",
   "scoreboard players operation #hv elec *= #63 elec",
   "scoreboard players operation #hv elec /= #100 elec",
   dec("#hv elec", "za", "zb"),
   "$scoreboard players operation #hv elec = ph$(net) elec.pp",
   "scoreboard players operation #hv elec /= #10 elec",
   dec("#hv elec", "pa", "pb"),
   "$scoreboard players operation #hv elec = ph$(net) elec.qq",
   'execute if score #hv elec matches ..-1 run data modify storage elec:scr v.qs set value "−"',
   "execute if score #hv elec matches ..-1 run scoreboard players operation #hv elec *= #-1 elec",
   "scoreboard players operation #hv elec /= #10 elec",
   dec("#hv elec", "qa", "qb"),
   "$scoreboard players operation #hv elec = ph$(net) elec.cos",
   "scoreboard players operation #x elec = #hv elec",
   "scoreboard players operation #x elec /= #100 elec",
   "execute store result storage elec:scr v.c1 int 1 run scoreboard players get #x elec",
   "scoreboard players operation #hv elec %= #100 elec",
   "execute store result storage elec:scr v.c2 int 1 run scoreboard players get #hv elec",
   'execute if score #hv elec matches 0..9 run data modify storage elec:scr v.cp set value "0"',
   "$scoreboard players operation #chg elec = ph$(net) elec.chg",
   *[f"$execute store result storage elec:scr v.{k} int 1 run scoreboard players get ph$(net) elec.{o}"
     for k, o in (("chg", "chg"), ("ia", "ia"), ("ih", "ih"), ("tap", "tap"))])
fn("htb/vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "function elec:htb/vals with entity @s data",
   [f"execute if entity @s[tag=elec.{t}] run function elec:htb/v_{t} with storage elec:scr v" for t in HTB_DEV],
   "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=" + HR + "] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st")
HDR = '$data modify storage elec:scr st set value [{text:"%s\\n",color:"white"}]'
NO_TR = "execute if score #has elec matches 0 run " + S_("⚠ Pas de transformateur HTB/HTA de même numéro", "gold")
LOCKED_S = "execute if score @s elec.lock matches 1.. run " + S_("\n⚠ CONSIGNÉ", "yellow", bold=True)
fn("htb/v_sht",
   HDR % "SECTIONNEUR HTB 63 kV · PS n°$(net)",
   "execute if score @s elec.st matches 1 run " + S_("● Fermé", "red"),
   "execute unless score @s elec.st matches 1 run " + S_("○ Ouvert – coupure visible", "green"),
   LOCKED_S,
   "execute unless score @s elec.last = @s elec.st run function elec:htb/sht_draw")
def _arm(i, opened):
    """arm i of the centre-break disconnector, closed or swung open (interpolated by the display)"""
    c, sz, a = sht_arm(i, opened)
    return (f"{BSELH.format(tag=f'b{i + 1}')} {{start_interpolation:0,transformation:"
            f"{block_tf(c, sz, quat_axis((0, 1, 0), a))}}}")


fn("htb/sht_draw",
   "scoreboard players operation @s elec.last = @s elec.st",
   [f"execute if score @s elec.st matches 1 {_arm(i, False)}" for i in range(6)],
   [f"execute unless score @s elec.st matches 1 {_arm(i, True)}" for i in range(6)])
fn("htb/v_dht",
   HDR % "DISJONCTEUR HTB 63 kV · PS n°$(net)",
   "execute if score @s elec.st matches 1 run function elec:htb/v_dht2 with storage elec:scr v",
   "execute if score @s elec.st matches 0 run " + S_("○ Ouvert", "green"),
   "execute if score @s elec.st matches 2 run " + S_("⚡ Déclenché (surcharge) – réarmer", "gold"),
   LOCKED_S,
   f"execute if score @s elec.st matches 1 {BSELH.format(tag='lens')} {lit('red_concrete', True)}",
   f"execute if score @s elec.st matches 0 {BSELH.format(tag='lens')} {lit('lime_concrete', True)}",
   f"execute if score @s elec.st matches 2 {BSELH.format(tag='lens')} {lit('orange_concrete', True)}",
   "execute if score @s elec.st matches 1 " + TSELH.format(tag="mark") + ' {text:"I",color:"red",bold:true}',
   "execute if score @s elec.st matches 0 " + TSELH.format(tag="mark") + ' {text:"O",color:"green",bold:true}',
   "execute if score @s elec.st matches 2 " + TSELH.format(tag="mark") + ' {text:"⚡",color:"gold",bold:true}')
fn("htb/v_dht2", vtxt("● Fermé · I = $(ih) A", "red"))
fn("htb/v_tht",
   HDR % "TRANSFO HTB/HTA 63/20 kV 36 MVA · PS n°$(net)",
   "execute if score #live elec matches 1 run function elec:htb/v_tht2 with storage elec:scr v",
   "execute if score #live elec matches 0 run " + S_("○ Hors tension (sectionneur ou disjoncteur HTB ouvert)", "green"),
   "execute if score #live elec matches 1 if score #chg elec matches 101..120 run " + S_("\n⚠ SURCHARGE", "gold", bold=True),
   "execute if score #live elec matches 1 if score #chg elec matches 121.. run " + S_("\n⚠ SURCHARGE – déclenchement dans 10 s", "red", bold=True))
fn("htb/v_tht2", vtxt("● En service · charge $(chg) %\nU $(ua),$(ub) kV · prise $(tap)/17 · I = $(ih) A côté 63 kV", "red"))
fn("htb/v_rch",
   HDR % "RÉGLEUR EN CHARGE · PS n°$(net)",
   NO_TR,
   "execute if score #has elec matches 1 run function elec:htb/v_rch2 with storage elec:scr v",
   "execute if score #has elec matches 1 if score @s elec.mo matches 1 run " + S_(" · AUTO", "green"),
   "execute if score #has elec matches 1 unless score @s elec.mo matches 1 run " + S_(" · MANU", "gold"),
   "function elec:htb/v_rch_csg",
   "execute if score #has elec matches 1 if score #live elec matches 1 run function elec:htb/v_rch3 with storage elec:scr v",
   "execute if score #has elec matches 1 if score #live elec matches 0 run " + S_("\nHors tension", "gray"),
   "function elec:htb/m_rch with storage elec:scr v")
# setpoint (10 V) -> kV with one decimal
fn("htb/v_rch_csg",
   "scoreboard players operation #hv elec = @s elec.csg",
   "scoreboard players operation #hv elec /= #10 elec",
   dec("#hv elec", "ka", "kb"))
fn("htb/v_rch2", vtxt("Prise $(tap)/17", "aqua"))
fn("htb/v_rch3", vtxt("\nU $(ua),$(ub) kV · consigne $(ka),$(kb) kV", "aqua"))
fn("htb/m_rch",
   "$execute if score @s elec.mo matches 1 " + TSELH.format(tag="mark") + ' [{text:"$(tap) ",color:"#70FF80",bold:true},{text:"AUTO",color:"#A0D0A0"}]',
   "$execute unless score @s elec.mo matches 1 " + TSELH.format(tag="mark") + ' [{text:"$(tap) ",color:"#FFCC40",bold:true},{text:"MANU",color:"#D0C090"}]')
fn("htb/v_jdb",
   HDR % "JEU DE BARRES 20 kV · PS n°$(net)",
   NO_TR,
   "execute if score #has elec matches 1 if score #live elec matches 1 run function elec:htb/v_jdb2 with storage elec:scr v",
   "execute if score #has elec matches 1 if score #live elec matches 0 run " + S_("○ Hors tension", "green"))
fn("htb/v_jdb2", vtxt("U $(ua),$(ub) kV · I = $(ia) A\nP $(pa),$(pb) MW · Q $(qs)$(qa),$(qb) Mvar\ncos φ $(c1),$(cp)$(c2)", "aqua"))
fn("htb/v_bcd",
   HDR % "CONDENSATEURS 3 × 3 Mvar · PS n°$(net)",
   "execute store result storage elec:scr v.st int 1 run scoreboard players get @s elec.st",
   "scoreboard players operation #hv elec = @s elec.st",
   "scoreboard players operation #hv elec *= #3 elec",
   "execute store result storage elec:scr v.mv int 1 run scoreboard players get #hv elec",
   "function elec:htb/v_bcd2 with storage elec:scr v",
   "execute if score @s elec.mo matches 1 run " + S_(" · AUTO", "green"),
   "execute unless score @s elec.mo matches 1 run " + S_(" · MANU", "gold"),
   "execute if score #has elec matches 0 run " + S_("\n⚠ Pas de transformateur HTB/HTA de même numéro", "gold"),
   "execute if score #has elec matches 1 if score #live elec matches 1 run function elec:htb/v_bcd3 with storage elec:scr v",
   "execute if score #has elec matches 1 if score #live elec matches 0 run " + S_("\nHors tension : gradins déclenchés", "gray"),
   "function elec:htb/m_bcd with storage elec:scr v")
fn("htb/v_bcd2", vtxt("$(st)/3 gradins · $(mv) Mvar", "aqua"))
fn("htb/v_bcd3", vtxt("\ncos φ du poste $(c1),$(cp)$(c2)", "aqua"))
fn("htb/m_bcd", "$execute " + TSELH.format(tag="mark") + ' {text:"$(st)/3",color:"#70FF80"}')
F["data/elec/function/grid/init.mcfunction"] += "scoreboard players set #3 elec 3\n"

# ---------------------------------------------------------------- source (MV feeder): no HV voltage
F["data/elec/function/hta/src_vis2.mcfunction"] += (
    '$execute if score ph$(net) elec.has matches 1 if score ph$(net) elec.cut matches 1.. run data modify storage elec:scr st append value '
    + tc("\n⚠ Pas de tension HTB : sectionneur ou disjoncteur HTB ouvert", "gold") + "\n"
    "$execute if score ph$(net) elec.has matches 1 unless score ph$(net) elec.cut matches 1.. run function elec:htb/src_u with entity @s data\n")
fn("htb/src_u", "function elec:htb/vals with entity @s data", "function elec:htb/src_u2 with storage elec:scr v")
fn("htb/src_u2", vtxt("\nTransfo HTB/HTA : U $(ua),$(ub) kV · charge $(chg) %", "aqua"))

# ---------------------------------------------------------------- right-click
for _t in HTB_DEV:
    fpatch("comp/use", "execute if entity @s[tag=elec.source] run return run function elec:use/source",
           f"execute if entity @s[tag=elec.source] run return run function elec:use/source\n"
           f"execute if entity @s[tag=elec.{_t}] run return run function elec:use/{_t} with entity @s data")
fn("use/sht",
   "$execute if score ph$(net) elec.dc matches 1.. run return run " + tell(
       ACTOR, tc("⛔ Manœuvre refusée : ", "red", bold=True),
       tc("le disjoncteur HTB du poste source n°$(net) est fermé. Un sectionneur ne coupe pas le courant de charge : ouvrez d'abord le disjoncteur.", "gold")),
   "execute if score @s elec.st matches 0 if score @s elec.lock matches 1.. run return run " + tell(
       ACTOR, tc("⚠ CONSIGNÉ ", "red", bold=True), tc("– retirez le cadenas avant de refermer le sectionneur.", "red")),
   "execute store success score #x elec if score @s elec.st matches 0",
   "scoreboard players operation @s elec.st = #x elec",
   "execute if score @s elec.st matches 1 run " + bar(ACTOR, "Sectionneur HTB fermé : fermez ensuite le disjoncteur HTB", "red"),
   "execute if score @s elec.st matches 0 run " + bar(ACTOR, "Sectionneur HTB ouvert : coupure visible, poste isolé du réseau 63 kV", "green"),
   snd("omt", 1.4, 0.8, "@a[distance=..24]"),
   "function elec:htb/vis")
fn("use/dht",
   TOGGLE_HT("Disjoncteur HTB", "Disjoncteur HTB fermé : transformateur HTB/HTA sous tension", "Disjoncteur HTB ouvert : poste source hors tension"),
   "function elec:htb/vis")
fn("use/tht", "function elec:htb/vals with entity @s data",
   "execute if score #live elec matches 0 run return run " + bar(ACTOR, "Transfo HTB/HTA hors tension : fermez le sectionneur puis le disjoncteur HTB.", "green"),
   "function elec:htb/i_tht with storage elec:scr v")
fn("htb/i_tht", "$" + bar(ACTOR, "Transfo HTB/HTA PS n°$(net) : charge $(chg) % · P $(pa),$(pb) MW · Q $(qs)$(qa),$(qb) Mvar · U HTB $(za),$(zb) kV · prise $(tap)/17", "aqua"))
fn("use/jdb", "function elec:htb/vals with entity @s data",
   "execute if score #has elec matches 0 run return run " + bar(ACTOR, "Pas de transformateur HTB/HTA de même numéro : le poste source est une source idéale.", "gold"),
   "execute if score #live elec matches 0 run return run " + bar(ACTOR, "Jeu de barres hors tension.", "green"),
   "function elec:htb/i_jdb with storage elec:scr v")
fn("htb/i_jdb", "$" + bar(ACTOR, "Jeu de barres PS n°$(net) : U $(ua),$(ub) kV · I = $(ia) A · P $(pa),$(pb) MW · cos φ $(c1),$(cp)$(c2)", "aqua"))
fn("use/rch",
   "execute if score @s elec.mo matches 1 run return run " + bar(ACTOR, "Régleur en AUTO : passez-le en MANU au tournevis pour changer de prise à la main.", "gold"),
   "scoreboard players set #dir elec 1",
   f"execute as {ACTOR} if predicate {SNEAK} run scoreboard players set #dir elec -1",
   "$execute unless score ph$(net) elec.tap matches 1..17 run scoreboard players set ph$(net) elec.tap 9",
   "$execute if score #dir elec matches 1 if score ph$(net) elec.tap matches 17.. run return run " + bar(ACTOR, "Butée haute : prise 17 (+12 %)", "gold"),
   "$execute if score #dir elec matches -1 if score ph$(net) elec.tap matches ..1 run return run " + bar(ACTOR, "Butée basse : prise 1 (−12 %)", "gold"),
   "$scoreboard players operation ph$(net) elec.tap += #dir elec",
   "function elec:htb/tap_fx",
   "$execute store result storage elec:scr v.tap int 1 run scoreboard players get ph$(net) elec.tap",
   "function elec:htb/i_rch with storage elec:scr v")
fn("htb/i_rch", "$" + bar(ACTOR, "Régleur : prise $(tap)/17 (une prise = 1,5 % de la tension)", "aqua"))
fn("use/bcd",
   "execute if score @s elec.mo matches 1 run return run " + bar(ACTOR, "Batterie en AUTO : passez-la en MANU au tournevis pour manœuvrer les gradins.", "gold"),
   "$execute unless score ph$(net) elec.has matches 1 run return run " + bar(ACTOR, "Pas de transformateur HTB/HTA de même numéro : rien à compenser.", "gold"),
   "$execute if score ph$(net) elec.cut matches 1.. run return run " + bar(ACTOR, "Jeu de barres hors tension : la batterie ne peut pas être enclenchée.", "gold"),
   "scoreboard players set #dir elec 1",
   f"execute as {ACTOR} if predicate {SNEAK} run scoreboard players set #dir elec -1",
   "execute if score #dir elec matches 1 if score @s elec.st matches 3.. run return run " + bar(ACTOR, "Les 3 gradins sont déjà en service (9 Mvar).", "gold"),
   "execute if score #dir elec matches -1 if score @s elec.st matches ..0 run return run " + bar(ACTOR, "Aucun gradin en service.", "gold"),
   "scoreboard players operation @s elec.st += #dir elec",
   "execute if score #dir elec matches 1 run " + snd("contacteur.on", 1, 0.7, "@a[distance=..16]"),
   "execute if score #dir elec matches -1 run " + snd("contacteur.off", 1, 0.7, "@a[distance=..16]"),
   "function elec:htb/vis",
   "function elec:htb/i_bcd with storage elec:scr v")
fn("htb/i_bcd", "$" + bar(ACTOR, "Batterie : $(st)/3 gradins en service ($(mv) Mvar)", "aqua"))

# ---------------------------------------------------------------- tools
fpatch("comp/volt", "execute if entity @s[tag=elec.hta] run return run function elec:hta/volt with entity @s data",
       "execute if entity @s[tag=elec.hta] run return run function elec:hta/volt with entity @s data\n"
       "execute if entity @s[tag=elec.htb] run return run function elec:htb/volt with entity @s data")
fn("htb/volt",
   "execute if entity @s[tag=elec.sht] if score @s elec.st matches 1 run scoreboard players set #volt elec 63000",
   "$execute if entity @s[tag=elec.dht] unless score ph$(net) elec.so matches 1.. run scoreboard players set #volt elec 63000",
   "$execute if entity @s[tag=elec.tht] if score ph$(net) elec.has matches 1 unless score ph$(net) elec.cut matches 1.. run scoreboard players set #volt elec 63000",
   "$execute if entity @s[tag=elec.vhta] if score ph$(net) elec.has matches 1 unless score ph$(net) elec.cut matches 1.. run scoreboard players set #volt elec 20000")
F["data/elec/function/tool/multi.mcfunction"] += (
    "execute if entity @s[tag=elec.htb,tag=elec.vhtb] run " + bar(ACTOR, "Multimètre : interdit en HTB ! Utilisez la VAT HT et la perche.", "red") + "\n"
    "execute if entity @s[tag=elec.htb,tag=elec.vhta] run " + bar(ACTOR, "Multimètre : interdit en HTA ! Utilisez la VAT HT.", "red") + "\n"
    "execute if entity @s[tag=elec.rch] run " + bar(ACTOR, "Multimètre : 230 V~ sur les auxiliaires de l'armoire du régleur", "yellow") + "\n")
fpatch("tool/pince", "execute if entity @s[tag=elec.transfo] run return run function elec:tool/pince_tr",
       "execute if entity @s[tag=elec.transfo] run return run function elec:tool/pince_tr\n"
       "execute if entity @s[tag=elec.htb] run return run function elec:htb/pince with entity @s data")
fn("htb/pince",
   "function elec:htb/vals with entity @s data",
   "execute if entity @s[tag=elec.rch] run return run " + bar(ACTOR, "Pince : rien à mesurer sur l'armoire du régleur (auxiliaires 230 V).", "gray"),
   "execute if score #live elec matches 0 run return run " + bar(ACTOR, "Pince : I = 0 A (poste source hors tension)", "gray"),
   "scoreboard players operation #hv elec = @s elec.st",
   "scoreboard players operation #hv elec *= #866 elec",
   "scoreboard players operation #hv elec /= #10 elec",
   "execute store result storage elec:scr v.ic int 1 run scoreboard players get #hv elec",
   "execute if entity @s[tag=elec.bcd] run return run function elec:htb/pi_bcd with storage elec:scr v",
   "execute if entity @s[tag=elec.jdb] run return run function elec:htb/pi_jdb with storage elec:scr v",
   "execute if entity @s[tag=elec.dht] unless score @s elec.st matches 1 run return run " + bar(ACTOR, "Pince : I = 0 A (disjoncteur HTB ouvert)", "gray"),
   "execute if entity @s[tag=elec.sht] unless score @s elec.st matches 1 run return run " + bar(ACTOR, "Pince : I = 0 A (sectionneur ouvert)", "gray"),
   "function elec:htb/pi_htb with storage elec:scr v")
F["data/elec/function/grid/init.mcfunction"] += "scoreboard players set #866 elec 866\n"
fn("htb/pi_htb", "$" + bar(ACTOR, "Tores HTB : I = $(ih) A par phase côté 63 kV · $(ia) A côté 20 kV · charge $(chg) %", "aqua"))
fn("htb/pi_jdb", "$" + bar(ACTOR, "Tores du jeu de barres : I = $(ia) A par phase (20 kV)", "aqua"))
fn("htb/pi_bcd", "$" + bar(ACTOR, "Pince : I = $(ic) A par phase dans les gradins enclenchés (20 kV)", "aqua"))
fpatch("tool/cadenas", "unless entity @s[tag=elec.hta,tag=!elec.cm] run return run",
       "unless entity @s[tag=elec.hta,tag=!elec.cm] unless entity @s[tag=elec.sht] unless entity @s[tag=elec.dht] run return run")
F["data/elec/function/grid/vis_any.mcfunction"] += "execute if entity @s[tag=elec.htb] run function elec:htb/vis\n"
F["data/elec/function/lbl/upd.mcfunction"] += "execute if entity @s[tag=elec.htb] run function elec:htb/vis\n"
fpatch("grid/water", "execute if entity @s[tag=elec.hta] run return 0", "execute if entity @s[tag=elec.hta] run return 0\nexecute if entity @s[tag=elec.htb] run return 0")

# ---------------------------------------------------------------- settings (screwdriver): #val 501..599
cfgHPS = [bc(f"PS{s}", 500 + s, "red", f"Appartient au poste source n°{s}") for s in R8]
OKB = bc("✔ OK", 99, "green")
MODEB = lambda tip_a, tip_m: [bc("AUTO", 521, "green", tip_a, 50), bc("MANU", 522, "gold", tip_m, 50)]
cfgHTB = cfgHPS + [OKB]
cfgTHT = cfgHPS + [bc(f"{v} MW", 511 + i, "gold", tip, 50) for i, (v, tip) in enumerate(zip(VIL, (
    "Ville déconnectée : seul le réseau du jeu est alimenté",
    "Petite ville : pointe de 14 MW à 19 h",
    "Ville moyenne : pointe de 28 MW à 19 h (91 % du transformateur)",
    "Grande ville : pointe de 40 MW, au-delà de 120 % le transformateur déclenche sans compensation")))] + [OKB]
cfgRCH = cfgHPS + MODEB("Régulation automatique de la tension HTA (prise + ou − au bout de 5 s hors de la plage ±1 %)",
                        "Prises changées à la main : clic droit prise +, Maj + clic droit prise −") + \
    [bc(f"{c / 100:.1f} kV".replace(".", ","), 531 + i, "aqua", f"Consigne de tension HTA : {c / 100:.1f} kV".replace(".", ","), 50) for i, c in enumerate(CSG)] + [OKB]
cfgBCD = cfgHPS + MODEB("Gradins enclenchés et déclenchés automatiquement pour viser tan φ ≤ 0,4",
                        "Gradins manœuvrés à la main : clic droit gradin +, Maj + clic droit gradin −") + [OKB]
F["data/elec/function/init/ui.mcfunction"] += "".join(
    f"data modify storage elec:tok {k} set value {snbt(v)}\n" for k, v in (("cfgHTB", cfgHTB), ("cfgTHT", cfgTHT), ("cfgRCH", cfgRCH), ("cfgBCD", cfgBCD)))
HTB_DLG = (
    ("sht", "Sectionneur HTB 63 kV", "Rouge : poste source auquel il appartient.", "cfgHTB"),
    ("dht", "Disjoncteur HTB 63 kV", "Rouge : poste source auquel il appartient. Il déclenche si le transformateur dépasse 120 % pendant 10 s.", "cfgHTB"),
    ("tht", "Transformateur HTB/HTA 36 MVA", "Rouge : poste source · Or : pointe de la ville alimentée (la charge suit l'heure du jeu, pointe à 19 h)", "cfgTHT"),
    ("rch", "Régleur en charge", "Rouge : poste source · Vert / or : AUTO ou MANU · Bleu : consigne de tension HTA (plage ±1 %)", "cfgRCH"),
    ("jdb", "Jeu de barres 20 kV", "Rouge : poste source auquel il appartient.", "cfgHTB"),
    ("bcd", "Batterie de condensateurs", "Rouge : poste source · Vert / or : AUTO (vise tan φ ≤ 0,4) ou MANU (clic droit)", "cfgBCD"))
fpatch("ui/cfg_open", "execute if score #i elec matches 0.. run function elec:ui/cfg_mark with storage elec:ui d",
       "\n".join(x for t, title, hint, acts in HTB_DLG for x in (
           f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.title set value "{title}"',
           f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.hint set value "{hint}"',
           f"execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.acts set from storage elec:tok {acts}")) +
       "\nexecute if score #i elec matches 0.. run function elec:ui/cfg_mark with storage elec:ui d")
fpatch("ui/cfg_idx", "execute unless entity @s[tag=elec.transfo] unless entity @s[tag=elec.source] unless entity @s[tag=elec.hta] run",
       "execute unless entity @s[tag=elec.transfo] unless entity @s[tag=elec.source] unless entity @s[tag=elec.hta] unless entity @s[tag=elec.htb] run")
fpatch("ui/cfg_idx", _last, "\n".join(
    idx_of("j", "tht", "vil", VIL, 8) + idx_of("j", "rch", "mo", (1, 0), 8) + idx_of("k", "rch", "csg", CSG, 10) +
    idx_of("j", "bcd", "mo", (1, 0), 8) + [_last]))
assert cfgTHT[8]["label"]["text"] == "0 MW" and cfgRCH[10]["label"]["text"] == "20,0 kV" and cfgBCD[9]["label"]["text"] == "MANU"
fpatch("ui/t_cfg", "execute if score #val elec matches 401..499 run scoreboard players set #reopen elec 1\n",
       "execute if score #val elec matches 401..499 run scoreboard players set #reopen elec 1\n"
       "execute if score #val elec matches 501..599 run scoreboard players set #reopen elec 1\n")
F["data/elec/function/ui/cfg_apply2.mcfunction"] += "execute if entity @s[tag=elec.htb] run function elec:htb/cfg\n"
fn("htb/cfg",
   [f"execute if score #val elec matches {500 + s} run function elec:htb/set_net {{ps:{s}}}" for s in R8],
   [f"execute if score #val elec matches {511 + i} if entity @s[tag=elec.tht] run scoreboard players set @s elec.vil {v}" for i, v in enumerate(VIL)],
   "execute if score #val elec matches 521 run scoreboard players set @s elec.mo 1",
   "execute if score #val elec matches 522 run scoreboard players set @s elec.mo 0",
   [f"execute if score #val elec matches {531 + i} if entity @s[tag=elec.rch] run scoreboard players set @s elec.csg {c}" for i, c in enumerate(CSG)],
   "scoreboard players set @s elec.last -1",
   "function elec:htb/vis")
fn("htb/set_net",
   "function elec:htb/forget with entity @s data",
   "$scoreboard players set @s elec.net $(ps)",
   "$data modify entity @s data.net set value $(ps)",
   "$execute unless score ph$(ps) elec.tap matches 1..17 run scoreboard players set ph$(ps) elec.tap 9")
# a device leaving substation $(net) (dismantled, renumbered): what only it was telling
fn("htb/forget",
   "$execute if entity @s[tag=elec.tht] run scoreboard players reset ph$(net) elec.has",
   "$execute if entity @s[tag=elec.rch] run scoreboard players reset ph$(net) elec.rmo",
   "$execute if entity @s[tag=elec.dht] run scoreboard players reset ph$(net) elec.trp")

# ---------------------------------------------------------------- placement, removal
# Life-size devices: barriers fill their footprint (FOOT, turned with the device) and every outer column gets its own
# click box, so that the device can be used and dismantled from any side.
def _foot(t):
    xs, zs, layers = FOOT[t]
    return [(x, y, z) for x in xs for z in zs for y in range(layers) if (x, y, z) != (0, 0, 0)]


for _t in HTB_DEV:
    F[f"data/elec/function/place/t/{_t}.mcfunction"] += "".join(
        f"execute rotated as @s positioned ^{x} ^{y} ^{z} if block ~ ~ ~ minecraft:air run setblock ~ ~ ~ minecraft:barrier\n"
        for x, y, z in _foot(_t)) + "".join(
        f"execute rotated as @s positioned ^{x} ^-0.5 ^{z} run summon minecraft:interaction ~ ~ ~ "
        f'{{Tags:["elec.part","elec.hit","elec.new"],width:1.0f,height:{HIT_H[_t]}f,response:1b}}\n'
        for x, y, z in _foot(_t) if y == 0)
    fn(f"htb/unfoot/{_t}", [f"execute rotated as @s positioned ^{x} ^{y} ^{z} if block ~ ~ ~ minecraft:barrier run setblock ~ ~ ~ minecraft:air"
                            for x, y, z in _foot(_t)])
assert all(f'"elec.b{i}"' in F["data/elec/function/place/t/sht.mcfunction"] for i in range(1, 7))
_h = "execute if entity @s[tag=elec.tgbt] as @e[type=minecraft:interaction,tag=elec.hit,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s height set value 2.0f\n"
fpatch("place/setup", _h, _h + "".join(_h.replace("elec.tgbt]", f"elec.{t}]").replace("2.0f", f"{HIT_H[t]}f") for t in HTB_DEV))
# parts up to 3.5 blocks above the marker and click boxes of the outer columns: adopted, then removed, farther away
fpatch("place/setup", "execute as @e[tag=elec.part,tag=elec.new,distance=..2] run function elec:place/adopt",
       "execute as @e[tag=elec.part,tag=elec.new,distance=..2] run function elec:place/adopt\n"
       f"execute if entity @s[tag=elec.htb] as @e[tag=elec.part,tag=elec.new,distance={HR}] run function elec:place/adopt")
assert "distance=..2] if score @s elec.uid = #uid elec at @s run function elec:comp/try_dismantle" in F["data/elec/function/hit/attack.mcfunction"]
fpatch("place/setup", "execute if entity @s[tag=elec.hta] run function elec:place/def_hta",
       "execute if entity @s[tag=elec.hta] run function elec:place/def_hta\n"
       "execute if entity @s[tag=elec.htb] run function elec:htb/def")
fn("htb/def",
   # the substation of the HV yard around, else of the nearest primary substation
   "scoreboard players set #n elec 1",
   "execute as @e[type=minecraft:marker,tag=elec.source,tag=!elec.new,sort=nearest,limit=1,distance=..48] run scoreboard players operation #n elec = @s elec.net",
   f"execute as {HTBM},tag=!elec.new,sort=nearest,limit=1,distance=..8] run scoreboard players operation #n elec = @s elec.net",
   "scoreboard players operation @s elec.net = #n elec",
   "execute store result entity @s data.net int 1 run scoreboard players get #n elec",
   "scoreboard players set @s elec.st 1",
   "execute if entity @s[tag=elec.bcd] run scoreboard players set @s elec.st 0",
   "scoreboard players set @s elec.mo 1",
   "scoreboard players set @s elec.csg 2050",
   "scoreboard players set @s elec.vil 28",
   "scoreboard players set @s elec.last -1",
   "function elec:htb/def_tap with entity @s data",
   "execute as @a[tag=elec.placer] run " + tell("@s", tc("Appareil HTB rattaché au poste source n°", "red"), sc("#n"),
                                                tc(". Tournevis : réglages et numéro · schéma : il apparaît sous son poste source.", "gray")),
   "execute if entity @s[tag=elec.tht] as @a[tag=elec.placer] run " + tell(
       "@s", tc("Le transformateur HTB/HTA alimente maintenant le poste source : ", "gold"),
       tc("ville de 28 MW (pointe à 19 h), sectionneur et disjoncteur HTB en série s'ils sont posés.", "gray")),
   "execute if entity @s[tag=elec.sht] as @a[tag=elec.placer] run " + tell(
       "@s", tc("Sectionneur posé fermé. ", "gold"), tc("Il ne se manœuvre que disjoncteur HTB ouvert.", "gray")))
fn("htb/def_tap", "$execute unless score ph$(net) elec.tap matches 1..17 run scoreboard players set ph$(net) elec.tap 9")
fpatch("comp/dismantle", "execute if entity @s[tag=elec.source] run function elec:hta/src_forget with entity @s data",
       "execute if entity @s[tag=elec.source] run function elec:hta/src_forget with entity @s data\n"
       "".join(f"execute if entity @s[tag=elec.{t}] run function elec:htb/unfoot/{t}\n" for t in HTB_DEV) +
       f"execute if entity @s[tag=elec.htb] as @e[tag=elec.part,distance={HR}] if score @s elec.uid = #uid elec run kill @s\n"
       "execute if entity @s[tag=elec.htb] run function elec:htb/forget with entity @s data")

# ---------------------------------------------------------------- installation diagram: the HV yard under its substation
F["data/elec/function/sch/k/ps.mcfunction"] = (f"$execute as {COMP},tag=elec.htb,{NOTDONE},scores={{elec.net=$(net)}}] run function elec:sch/n/dev\n"
                                              + F["data/elec/function/sch/k/ps.mcfunction"])
F["data/elec/function/sch/o/k_ps.mcfunction"] = (f"$execute as {COMP},tag=elec.htb,scores={{elec.net=$(net)}}] run function elec:sch/o/kid\n"
                                                + F["data/elec/function/sch/o/k_ps.mcfunction"])
F["data/elec/function/sch/anc.mcfunction"] += "execute if entity @s[tag=elec.htb] run return run function elec:sch/a/htb with entity @s data\n"
fn("sch/a/htb", f"$execute as {COMP},tag=elec.source,tag=!elec.spath,scores={{elec.net=$(net)}},limit=1] run function elec:sch/anc")
fpatch("sch/o/focus", "execute if entity @s[tag=elec.cpi] run scoreboard players set #ck elec 8",
       "execute if entity @s[tag=elec.cpi] run scoreboard players set #ck elec 8\nexecute if entity @s[tag=elec.htb] run scoreboard players set #ck elec 9")
fpatch("sch/o/cand", "execute if score #fk elec matches 1 if entity @s[tag=elec.transfo] run scoreboard players set #ok elec 1",
       "execute if score #fk elec matches 1 if entity @s[tag=elec.transfo] run scoreboard players set #ok elec 1\n"
       "execute if score #fk elec matches 1 if entity @s[tag=elec.htb] run scoreboard players set #ok elec 1")
fpatch("sch/o/pcand", "execute if score #ck elec matches 8 if entity @s[tag=elec.transfo] run scoreboard players set #ok elec 1",
       "execute if score #ck elec matches 8 if entity @s[tag=elec.transfo] run scoreboard players set #ok elec 1\n"
       "execute if score #ck elec matches 9 if entity @s[tag=elec.source] run scoreboard players set #ok elec 1")
fpatch("sch/c/dev", "execute if entity @s[tag=elec.cpi] run return run scoreboard players set #res elec 27\n",
       "execute if entity @s[tag=elec.cpi] run return run scoreboard players set #res elec 27\n"
       f"execute if entity @s[tag=elec.htb] if entity {SX},tag=elec.source] run return run function elec:htb/c_ps\n"
       "execute if entity @s[tag=elec.htb] run return run scoreboard players set #res elec 29\n")
fn("htb/c_ps", "function elec:htb/forget with entity @s data", "function elec:sch/c/net", "function elec:htb/def_tap with entity @s data")
fpatch("sch/st", "execute if entity @s[tag=elec.source] run return run function elec:sch/st_ps",
       "execute if entity @s[tag=elec.source] run return run function elec:sch/st_ps\n"
       "execute if entity @s[tag=elec.htb] run return run function elec:htb/st with entity @s data")
F["data/elec/function/sch/st_ps.mcfunction"] += "execute if score @s elec.st matches 1 run function elec:htb/st_ps with entity @s data\n"
fn("htb/st_ps", "$execute if score ph$(net) elec.has matches 1 if score ph$(net) elec.cut matches 1.. run " + ST("SANS HTB", "gold"))
fn("htb/st",
   "function elec:htb/vals with entity @s data",
   "execute if entity @s[tag=elec.sht] run return run function elec:htb/st_sw",
   "execute if entity @s[tag=elec.dht] run return run function elec:htb/st_sw",
   "execute if entity @s[tag=elec.rch] if score @s elec.mo matches 1 run " + ST("AUTO", "green"),
   "execute if entity @s[tag=elec.rch] unless score @s elec.mo matches 1 run " + ST("MANU", "gold"),
   "execute if entity @s[tag=elec.rch] run return run function elec:htb/sv_tap with storage elec:scr v",
   "execute if score #live elec matches 0 run return run " + ST("HORS TENS.", "gray"),
   "execute if entity @s[tag=elec.tht] run " + ST("EN SERVICE", "red"),
   "execute if entity @s[tag=elec.tht] run scoreboard players operation #g elec = #chg elec",
   "execute if entity @s[tag=elec.tht] run scoreboard players operation #g elec /= #10 elec",
   "execute if entity @s[tag=elec.tht] run function elec:sch/u/gset",
   "execute if entity @s[tag=elec.tht] run return run function elec:htb/sv_pct with storage elec:scr v",
   "execute if entity @s[tag=elec.jdb] run " + ST("SOUS TENS.", "red"),
   "execute if entity @s[tag=elec.jdb] run return run function elec:htb/sv_u with storage elec:scr v",
   "execute if entity @s[tag=elec.bcd] if score @s elec.st matches 1.. run " + ST("EN SERVICE", "red"),
   "execute if entity @s[tag=elec.bcd] if score @s elec.st matches 0 run " + ST("HORS SERV.", "gray"),
   "scoreboard players operation #hv elec = @s elec.st",
   "scoreboard players operation #hv elec *= #3 elec",
   "execute store result storage elec:scr v.mv int 1 run scoreboard players get #hv elec",
   "function elec:htb/sv_q with storage elec:scr v")
fn("htb/st_sw",
   "execute if score @s elec.st matches 1 run return run " + ST("FERMÉ", "red"),
   "execute if score @s elec.lock matches 1.. run return run " + ST("CONSIGNÉ", "yellow"),
   "execute if score @s elec.st matches 2 run return run " + ST("DÉCLENCHÉ", "gold"),
   ST("OUVERT", "green"))
fn("htb/sv_pct", '$data modify storage elec:sch f.val set value "$(chg) %"')
fn("htb/sv_u", '$data modify storage elec:sch f.val set value "$(ua),$(ub) kV"')
fn("htb/sv_q", '$data modify storage elec:sch f.val set value "$(mv) Mvar"')
fn("htb/sv_tap", '$data modify storage elec:sch f.val set value "prise $(tap)/17"')
fn("sch/id_htb",
   *[f'$execute if entity @s[tag=elec.{t}] run return run data modify storage elec:sch f.id set value "{i}$(net)"'
     for t, i in (("sht", "SA"), ("dht", "DJ"), ("tht", "TP"), ("rch", "RG"), ("jdb", "JB"), ("bcd", "BC"))])
fpatch("sch/id", '\ndata modify storage elec:sch f.id set value "•"\n',
       '\nexecute if entity @s[tag=elec.htb] run return run function elec:sch/id_htb with entity @s data\ndata modify storage elec:sch f.id set value "•"\n')
