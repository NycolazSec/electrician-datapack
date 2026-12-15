# =====================================================================  BREAKERS, SHORT-CIRCUIT CURRENT, EARTHING SYSTEMS
# Executed by gen_dp.py after grid.py. A "board" (tag elec.cof) is either the modular board (coffret: 2P breaker
# 10 to 125 A, curves B/C/D, Icn 3 to 25 kA, optional RCD) or the TGBT (moulded-case breaker 100 to 630 A, Ir setting,
# Icu 25 to 100 kA, optional Vigi RCD).
# Units in scores: currents in A (elec.amp and elec.irx in 0.1 A), residual currents in mA, impedances in µΩ.
#
#  * Icc at the board: three-phase fault, Icc = U0 / (Ztr + Zfeeder). Ztr from the transformer rating (ucc 4 % up to
#    630 kVA, 6 % above), 3 kA for a board fed directly by the public network. Feeder: copper, rho = 0.0225 Ohm.mm2/m,
#    section chosen from the rating, length = path along the axes from the transformer + 3 m.
#  * Fault at a device (TN, or second fault in IT): Id = 0.8 U0 / Zloop (conventional method), Zloop = Ztr + 2 Zfeeder
#    + 2 Zfinal (2.5 mm2 final circuit, length = path from the board + 1 m). In IT: 0.8 x sqrt(3) U0 / 2 Zloop.
#  * Breaking: above Icu the breaker is destroyed and the upstream breaker clears the fault; between Ics and Icu it
#    breaks the fault but must be replaced.
from ratings import *  # noqa: F401,F403  (ratings, cable sections, transformer impedances)
ACTOR = "@a[tag=elec.actor]"

PROT_OBJ = ["elec.crb", "elec.icu", "elec.ics", "elec.ddr", "elec.slt", "elec.ztr", "elec.len", "elec.zl", "elec.icc",
            "elec.im", "elec.irx", "elec.ir", "elec.flt", "elec.ifl", "elec.ires", "elec.uc", "elec.fk", "elec.ib",
            "elec.idf", "elec.nflt", "elec.cpi", "elec.hpos2"]
F["data/elec/function/grid/init.mcfunction"] = F["data/elec/function/grid/init.mcfunction"].replace(
    "execute as @e[type=minecraft:marker,tag=elec.coffret] run function elec:grid/migrate\n", "\n".join(
        [f"scoreboard objectives add {o} dummy" for o in PROT_OBJ] +
        ["scoreboard players set #5 elec 5", "scoreboard players set #2 elec 2", "scoreboard players set #692 elec 692", "scoreboard players set #neg elec -1",
         "scoreboard players set #k230 elec 230000000", "scoreboard players set #k184 elec 184000000",
         "scoreboard players set #k159 elec 159000000", "scoreboard players set #zf elec 18000",
         "scoreboard players set t0 elec.slt 3", f"scoreboard players set t0 elec.ztr {Z_PUBLIC}"] +
        [f"execute unless score t{i} elec.ztr matches 1.. run scoreboard players set t{i} elec.ztr {ZTR[50]}" for i in range(1, 9)] +
        [f"execute unless score t{i} elec.slt matches 1.. run scoreboard players set t{i} elec.slt 3" for i in range(1, 9)] +
        ["execute as @e[type=minecraft:marker,tag=elec.transfo] run function elec:grid/tr_migrate",
         "execute as @e[type=minecraft:marker,tag=elec.cof] at @s run function elec:grid/migrate"]) + "\n")
assert "grid/tr_migrate" in F["data/elec/function/grid/init.mcfunction"]

# ---- migration (boards and transformers of 1.0.x) and default settings
fn("grid/migrate",
   "execute unless data entity @s data.tr run data modify entity @s data.tr set value 0",
   "execute unless data entity @s data.cal if entity @s[tag=elec.coffret] run data modify entity @s data.cal set value 16",
   "execute unless data entity @s data.cal if entity @s[tag=elec.tgbt] run data modify entity @s data.cal set value 250",
   "execute unless data entity @s data.crb run data modify entity @s data.crb set value 2",
   "execute unless data entity @s data.icu if entity @s[tag=elec.coffret] run data modify entity @s data.icu set value 6000",
   "execute unless data entity @s data.icu if entity @s[tag=elec.tgbt] run data modify entity @s data.icu set value 36000",
   "execute unless data entity @s data.ddr if entity @s[tag=elec.coffret] run data modify entity @s data.ddr set value 30",
   "execute unless data entity @s data.ddr if entity @s[tag=elec.tgbt] run data modify entity @s data.ddr set value 0",
   "execute unless data entity @s data.ir run data modify entity @s data.ir set value 100",
   "execute store result score @s elec.tr run data get entity @s data.tr",
   "execute store result score @s elec.cal run data get entity @s data.cal",
   "execute store result score @s elec.crb run data get entity @s data.crb",
   "execute store result score @s elec.icu run data get entity @s data.icu",
   "execute store result score @s elec.ddr run data get entity @s data.ddr",
   "execute store result score @s elec.ir run data get entity @s data.ir",
   "execute unless score @s elec.cause matches 0.. run scoreboard players set @s elec.cause 0",
   "function elec:cof/clear",
   "scoreboard players set @s elec.fk 0",
   "scoreboard players set @s elec.idf 0",
   "scoreboard players set @s elec.ib 0",
   "execute unless score @s elec.amp matches 0.. run scoreboard players set @s elec.amp 0",
   "execute unless score @s elec.pct matches 0.. run scoreboard players set @s elec.pct 0",
   "execute unless score @s elec.heat matches 0.. run scoreboard players set @s elec.heat 0",
   [f"execute unless score @s elec.i{k} matches 0.. run scoreboard players set @s elec.i{k} 0" for k in (1, 2, 3)],
   # boards placed with an older version: rebuild the moving parts for the new layout of the modules
   # (v2: 1.1 module layout, v3: 1.2 four-pole modules with lever item displays)
   "execute if entity @s[tag=elec.coffret] unless data entity @s data{v:3} run function elec:cof/rebuild",
   "data modify entity @s data.v set value 3",
   "function elec:cof/marks",
   "function elec:cof/calc")
fn("cof/rebuild",
   "scoreboard players operation #uid elec = @s elec.uid",
   "data modify storage elec:tmp rot set from entity @s Rotation",
   "execute as @e[type=!minecraft:interaction,tag=elec.part,distance=..1.2] if score @s elec.uid = #uid elec run kill @s",
   "function elec:place/t/coffret",
   "execute as @e[tag=elec.part,tag=elec.new,distance=..1.2] run function elec:place/adopt",
   "scoreboard players set @s elec.hpos -1",
   "scoreboard players set @s elec.hpos2 -1")
fn("grid/tr_migrate",
   "execute unless data entity @s data.slt run data modify entity @s data.slt set value 3",
   "execute store result score @s elec.slt run data get entity @s data.slt",
   "function elec:grid/tr_z")
fn("grid/tr_z",
   f"scoreboard players set @s elec.ztr {ZTR[50]}",
   f"scoreboard players set @s elec.icc {icc_tr(50)}",
   [f"execute if score @s elec.kva matches {k} run scoreboard players set @s elec.ztr {ZTR[k]}" for k in KVA],
   [f"execute if score @s elec.kva matches {k} run scoreboard players set @s elec.icc {icc_tr(k)}" for k in KVA],
   "execute if data entity @s data.net run function elec:grid/tr_pubz with entity @s data")
fn("place/link_tr",
   "scoreboard players set #t elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.transfo,tag=!elec.new,sort=nearest,limit=1,distance=..64] run scoreboard players operation #t elec = @s elec.net",
   "scoreboard players operation @s elec.tr = #t elec",
   "execute store result entity @s data.tr int 1 run scoreboard players get #t elec")
fn("place/def_coffret",
   "data merge entity @s {data:{cal:16,crb:2,icu:6000,ddr:30,ir:100,v:2}}",
   "function elec:grid/migrate", "scoreboard players set @s elec.heat 0")
fn("place/def_tgbt",
   "data merge entity @s {data:{cal:250,crb:2,icu:36000,ddr:0,ir:100,v:2}}",
   "function elec:grid/migrate", "scoreboard players set @s elec.heat 0")
fn("place/link_src",
   "scoreboard players set #t elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.source,tag=!elec.new,sort=nearest,limit=1,distance=..96] run scoreboard players operation #t elec = @s elec.net",
   "scoreboard players operation @s elec.src = #t elec",
   "execute store result entity @s data.src int 1 run scoreboard players get #t elec",
   "data merge entity @s {data:{kva:50,slt:3}}",
   "scoreboard players set @s elec.kva 50",
   "scoreboard players set @s elec.slt 3",
   "function elec:grid/tr_z")

# ---- publication on the bus (every tick): earthing system and impedance of each transformer, upstream of each network
fn("grid/tr_pub",
   # transformers of 1.0.x whose chunk was not loaded when the pack was updated: migrate them when they come back
   "execute unless data entity @s data.slt run function elec:grid/tr_migrate",
   "execute unless score @s elec.ztr matches 1.. run function elec:grid/tr_z",
   "function elec:grid/tr_pubz with entity @s data",
   "execute unless score @s elec.st matches 1 run return 0",
   "function elec:grid/tr_pub2 with entity @s data")
fn("grid/tr_pubz", "$scoreboard players operation t$(net) elec.slt = @s elec.slt",
   "$scoreboard players operation t$(net) elec.ztr = @s elec.ztr")
fn("cof/pub",
   "$execute if score t$(tr) elec.pw matches 1 run scoreboard players set n$(net) elec.pw 1",
   "$scoreboard players set n$(net) elec.tr $(tr)",
   "$scoreboard players operation n$(net) elec.slt = t$(tr) elec.slt")

# ---- characteristics of a board: thresholds, Icc, loop impedance (as the board, at the board)
fn("cof/calc",
   "execute if entity @s[tag=elec.tgbt] run function elec:cof/calc_tg",
   "execute unless entity @s[tag=elec.tgbt] run function elec:cof/calc_mod",
   "scoreboard players set #tf elec 0",
   "function elec:cof/calc_up with entity @s data",
   "scoreboard players set #L elec 0",
   "execute if score #tf elec matches 1 run function elec:cof/calc_len",
   "scoreboard players operation @s elec.len = #L elec",
   "scoreboard players set #zc elec 9000",
   [f"execute if score @s elec.cal matches {a} run scoreboard players set #zc elec {ZC[a]}" for a in sorted(ZC)],
   "scoreboard players operation #zc elec *= #L elec",
   "scoreboard players operation #den elec = #z elec",
   "scoreboard players operation #den elec += #zc elec",
   "execute if score #den elec matches ..0 run scoreboard players set #den elec 1",
   "scoreboard players operation @s elec.icc = #k230 elec",
   "scoreboard players operation @s elec.icc /= #den elec",
   "scoreboard players operation #den elec += #zc elec",
   "scoreboard players operation @s elec.zl = #den elec")
fn("cof/calc_mod",
   "scoreboard players operation @s elec.irx = @s elec.cal",
   "scoreboard players operation @s elec.irx *= #10 elec",
   "scoreboard players operation @s elec.im = @s elec.cal",
   "execute if score @s elec.crb matches 1 run scoreboard players operation @s elec.im *= #5 elec",
   "execute if score @s elec.crb matches 2 run scoreboard players operation @s elec.im *= #10 elec",
   "execute if score @s elec.crb matches 3 run scoreboard players operation @s elec.im *= #20 elec",
   "scoreboard players operation @s elec.ics = @s elec.icu",
   [f"execute if score @s elec.icu matches {i} run scoreboard players set @s elec.ics {ics_of(i)}" for i in ICU_COF])
fn("cof/calc_tg",
   "scoreboard players operation @s elec.irx = @s elec.cal",
   "scoreboard players operation @s elec.irx *= @s elec.ir",
   "scoreboard players operation @s elec.irx /= #10 elec",
   "scoreboard players operation @s elec.im = @s elec.cal",
   "scoreboard players operation @s elec.im *= #10 elec",
   "scoreboard players operation @s elec.ics = @s elec.icu")
fn("cof/calc_up",
   "$scoreboard players operation #z elec = t$(tr) elec.ztr",
   "$scoreboard players operation @s elec.slt = t$(tr) elec.slt",
   "$execute as @e[type=minecraft:marker,tag=elec.transfo,scores={elec.net=$(tr)},limit=1] run function elec:cof/pos_tr")
fn("cof/pos_tr",
   "scoreboard players set #tf elec 1",
   "execute store result score #tx elec run data get entity @s Pos[0]",
   "execute store result score #ty elec run data get entity @s Pos[1]",
   "execute store result score #tz elec run data get entity @s Pos[2]")


def manhattan(dst, x, y, z):
    """Lines adding to the score dst the path along the axes from @s to (x, y, z)."""
    out = []
    for i, ref in enumerate((x, y, z)):
        out += [f"execute store result score #d elec run data get entity @s Pos[{i}]",
                f"scoreboard players operation #d elec -= {ref} elec",
                "execute if score #d elec matches ..-1 run scoreboard players operation #d elec *= #neg elec",
                f"scoreboard players operation {dst} elec += #d elec"]
    return out


fn("cof/calc_len", "scoreboard players set #L elec 3", manhattan("#L", "#tx", "#ty", "#tz"))

# ---- protection (every tick, as the board, at the board): magnetic, RCD, thermal
fn("grid/cof_prot",
   "execute unless score @s elec.st matches 1 run return run function elec:grid/cool",
   "execute unless score @s elec.irx matches 1.. run function elec:cof/calc",
   "function elec:grid/cof_load with entity @s data",
   "execute if score #up elec matches 0 run return run function elec:grid/cool",
   # line currents (0.1 A) of the three phases = S of the phase / 230 V; the breaker sees the most loaded one
   [[f"scoreboard players operation @s elec.i{k} = #w{k} elec", f"scoreboard players operation @s elec.i{k} *= #10 elec",
     f"scoreboard players operation @s elec.i{k} /= #230 elec"] for k in (1, 2, 3)],
   "scoreboard players operation #ia elec = @s elec.i1",
   "scoreboard players operation #ia elec > @s elec.i2",
   "scoreboard players operation #ia elec > @s elec.i3",
   # + fault current found by the last insulation scan
   "scoreboard players operation #x elec = @s elec.ifl",
   "scoreboard players operation #x elec *= #10 elec",
   "scoreboard players operation #ia elec += #x elec",
   "scoreboard players operation @s elec.amp = #ia elec",
   "scoreboard players operation #iA elec = #ia elec",
   "scoreboard players operation #iA elec /= #10 elec",
   "scoreboard players operation #pct elec = #ia elec",
   "scoreboard players operation #pct elec *= #100 elec",
   "scoreboard players operation #pct elec /= @s elec.irx",
   "scoreboard players operation @s elec.pct = #pct elec",
   "execute if score #iA elec >= @s elec.im run return run function elec:grid/cof_trip_mag",
   "execute if score @s elec.ddr matches 1.. unless score @s elec.slt matches 1 if score @s elec.ires >= @s elec.ddr run return run function elec:grid/cof_trip_ddr",
   "execute if score #pct elec matches 114.. run scoreboard players operation @s elec.heat += #pct elec",
   "execute if score #pct elec matches 114.. run scoreboard players remove @s elec.heat 100",
   "execute if score #pct elec matches ..113 run function elec:grid/cool",
   "execute if score @s elec.heat matches 12000.. run return run function elec:grid/cof_trip_th",
   # upstream transformer: loads of the network + insulation fault current (counted on L1)
   "scoreboard players operation #x elec = @s elec.ifl",
   "scoreboard players operation #x elec *= #230 elec",
   "scoreboard players operation #w elec += #x elec",
   "scoreboard players operation #w1 elec += #x elec",
   "execute if score @s elec.tr matches 1.. run function elec:grid/tr_addload with entity @s data")
fn("grid/cof_load",
   "$execute store result score #up elec run scoreboard players get t$(tr) elec.pw",
   "$scoreboard players operation #w elec = n$(net) elec.load",
   "$scoreboard players operation #w1 elec = n$(net) elec.l1",
   "$scoreboard players operation #w2 elec = n$(net) elec.l2",
   "$scoreboard players operation #w3 elec = n$(net) elec.l3")
# neutral current of a board (0.1 A), unbalanced phases (same power factor): IN² = I1² + I2² + I3² - I1·I2 - I2·I3 - I3·I1
fn("grid/neutral",
   "scoreboard players set #nq elec 0",
   [[f"scoreboard players operation #nt elec = @s elec.i{a}", f"scoreboard players operation #nt elec *= @s elec.i{b}",
     f"scoreboard players operation #nq elec {'+=' if a == b else '-='} #nt elec"] for a, b in ((1, 1), (2, 2), (3, 3), (1, 2), (2, 3), (3, 1))],
   "scoreboard players operation #sq elec = #nq elec",
   "function elec:math/isqrt",
   "scoreboard players operation #in elec = #sr elec")
# integer square root of #sq (Newton, starting just above the root)
fn("math/isqrt",
   "scoreboard players set #sr elec 0",
   "execute if score #sq elec matches ..0 run return 0",
   [f"execute if score #sq elec matches {4 ** k}..{min(4 ** (k + 1) - 1, 2 ** 31 - 1)} run scoreboard players set #sr elec {2 ** (k + 1)}" for k in range(16)],
   ["scoreboard players operation #sx elec = #sq elec", "scoreboard players operation #sx elec /= #sr elec",
    "scoreboard players operation #sr elec += #sx elec", "scoreboard players operation #sr elec /= #2 elec"] * 5,
   "scoreboard players operation #sx elec = #sr elec",
   "scoreboard players operation #sx elec *= #sr elec",
   "execute if score #sx elec > #sq elec run scoreboard players remove #sr elec 1")
fn("cof/clear",
   "scoreboard players set @s elec.heat 0",
   "scoreboard players set @s elec.ifl 0",
   "scoreboard players set @s elec.ires 0",
   "scoreboard players set @s elec.uc 0")
NET = sc("@s", "elec.net")
fn("grid/cof_trip_mag",
   "scoreboard players operation @s elec.ib = #iA elec",
   "execute if score #iA elec > @s elec.icu run return run function elec:grid/cof_fail",
   "execute if score #iA elec > @s elec.ics run return run function elec:grid/cof_ics",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 3",
   "execute if score @s elec.fk matches 2 run scoreboard players set @s elec.cause 7",
   "execute if score @s elec.fk matches 3 run scoreboard players set @s elec.cause 9",
   "function elec:cof/clear",
   "function elec:cof/vis",
   "function elec:grid/cc_fx_small",
   "execute if score @s elec.cause matches 3 run " + tell(
       "@a[distance=..24]", tc("⚡ Court-circuit : ", "red"), tc("déclenchement magnétique du réseau n°", "yellow"), NET,
       tc(" (I = ", "yellow"), sc("@s", "elec.ib"), tc(" A ≥ Im = ", "yellow"), sc("@s", "elec.im"), tc(" A).", "yellow")),
   "execute if score @s elec.cause matches 7 run " + tell(
       "@a[distance=..24]", tc("⚡ Défaut d'isolement en TN : ", "red"), tc("court-circuit phase-PE de ", "yellow"), sc("@s", "elec.ib"),
       tc(" A ≥ Im = ", "yellow"), sc("@s", "elec.im"), tc(" A, éliminé par le magnétique du réseau n°", "yellow"), NET, tc(".", "yellow")),
   "execute if score @s elec.cause matches 9 run " + tell(
       "@a[distance=..24]", tc("⚡ 2e défaut d'isolement en IT : ", "red"), tc("court-circuit entre phases par les masses (", "yellow"),
       sc("@s", "elec.ib"), tc(" A), éliminé par le magnétique du réseau n°", "yellow"), NET, tc(".", "yellow")))
fn("grid/cof_fail",
   "scoreboard players set @s elec.st 3",
   "scoreboard players set @s elec.cause 5",
   "function elec:cof/clear",
   "function elec:grid/cc_fx_big",
   tell("@a[distance=..32]", tc("💥 Pouvoir de coupure dépassé ! ", "red", bold=True), tc("Le disjoncteur du réseau n°", "red"), NET,
        tc(" devait couper ", "red"), sc("@s", "elec.ib"), tc(" A mais son Icu n'est que de ", "red"), sc("@s", "elec.icu"),
        tc(" A : il est détruit.", "red")),
   "execute if score @s elec.tr matches 1.. run function elec:grid/cof_up_trip with entity @s data",
   "execute if score @s elec.tr matches 0 run " + tell("@a[distance=..32]", tc("Les fusibles du branchement (réseau public) ont fondu à sa place.", "gold")),
   "function elec:cof/vis")
fn("grid/cof_up_trip",
   "$execute as @e[type=minecraft:marker,tag=elec.transfo,scores={elec.net=$(tr),elec.st=1}] at @s run function elec:grid/tr_trip_up")
fn("grid/tr_trip_up",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 3",
   "function elec:grid/tr_vis",
   tell("@a[distance=..48]", tc("⚡ Le disjoncteur BT général du transformateur n°", "gold"), NET,
        tc(" a coupé le défaut à la place du disjoncteur détruit : tous ses coffrets sont hors tension.", "gold")))
fn("grid/cof_ics",
   "scoreboard players set @s elec.st 3",
   "scoreboard players set @s elec.cause 6",
   "function elec:cof/clear",
   "function elec:cof/vis",
   "function elec:grid/cc_fx_small",
   tell("@a[distance=..24]", tc("⚠ Coupure de ", "gold"), sc("@s", "elec.ib"), tc(" A au-delà de Ics (", "gold"), sc("@s", "elec.ics"),
        tc(" A) : le disjoncteur du réseau n°", "gold"), NET, tc(" a coupé mais il doit être remplacé.", "gold")))
fn("grid/cof_trip_ddr",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 1",
   "scoreboard players operation @s elec.ib = @s elec.idf",
   "execute if score @s elec.fk matches 1 run " + tell(
       "@a[distance=..24]", tc("⚡ Défaut d'isolement en TT : ", "gold"), tc("le différentiel ", "yellow"), sc("@s", "elec.ddr"),
       tc(" mA du réseau n°", "yellow"), NET, tc(" a déclenché. Courant de défaut ≈ 6 A vers la terre : trop faible pour le magnétique, ", "yellow"),
       tc("seul le différentiel pouvait l'éliminer.", "yellow")),
   "execute if score @s elec.fk matches 2..3 run " + tell(
       "@a[distance=..24]", tc("⚡ Défaut d'isolement : ", "gold"), tc("le différentiel du réseau n°", "yellow"), NET,
       tc(" a déclenché (Id = ", "yellow"), sc("@s", "elec.ib"), tc(" A, sous le seuil magnétique Im = ", "yellow"), sc("@s", "elec.im"),
       tc(" A).", "yellow")),
   "function elec:cof/clear",
   "execute if entity @s[tag=elec.coffret] run " + snd("disj.trip"),
   "execute if entity @s[tag=elec.tgbt] run " + snd("tgbt.trip", 1.2),
   "particle minecraft:electric_spark ~ ~ ~ 0.2 0.2 0.2 0.4 20",
   "function elec:cof/vis")
fn("grid/cof_trip_th",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 2",
   "execute if score @s elec.ifl matches 1.. if score @s elec.fk matches 2..3 run scoreboard players set @s elec.cause 8",
   "scoreboard players operation @s elec.ib = @s elec.idf",
   "function elec:cof/clear",
   "function elec:cof/vis",
   "execute if entity @s[tag=elec.coffret] run " + snd("disj.trip"),
   "execute if entity @s[tag=elec.tgbt] run " + snd("tgbt.trip", 1.2),
   "execute if score @s elec.cause matches 2 run " + tell(
       "@a[distance=..24]", tc("⚡ Surcharge : ", "gold"), tc("le disjoncteur du réseau n°", "yellow"), NET,
       tc(" a déclenché (relais thermique). Réduisez la charge ou augmentez le calibre.", "yellow")),
   "execute if score @s elec.cause matches 8 run " + tell(
       "@a[distance=..24]", tc("⚡ Le magnétique n'a pas vu le défaut ", "red"), tc("(Id = ", "yellow"), sc("@s", "elec.ib"),
       tc(" A < Im = ", "yellow"), sc("@s", "elec.im"), tc(" A) : déclenchement thermique retardé du réseau n°", "yellow"), NET,
       tc(". Pendant ce temps, les masses étaient sous tension ! Câble trop long, section trop faible ou courbe inadaptée.", "yellow")))

# ---- direct contact (removing a live device by hand): only a 30 mA RCD trips, and never in TN-C
fn("comp/shock",
   "execute as @a[tag=elec.actor,limit=1] at @s run function elec:p/shock",
   "particle minecraft:electric_spark ~ ~ ~ 0.3 0.3 0.3 0.6 50",
   "scoreboard players operation #net elec = @s elec.net",
   "scoreboard players set #n elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.cof,scores={elec.st=1,elec.ddr=1..30}] if score @s elec.net = #net elec unless score @s elec.slt matches 1 at @s run function elec:cof/trip",
   "execute if score #n elec matches 0 run " + tell(ACTOR, tc("Aucun différentiel 30 mA n'a coupé : ", "red"),
                                                    tc("contre le contact direct, seul un DDR 30 mA protège (et il est inopérant en TN-C).", "gold")))
fn("cof/trip",
   "scoreboard players add #n elec 1",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 1",
   "function elec:cof/clear",
   "function elec:cof/vis",
   snd("disj.trip"),
   tell("@a[distance=..24]", tc("⚡ Le différentiel 30 mA a déclenché ", "gold"),
        tc("(courant de fuite à la terre à travers le corps). Clic droit sur le tableau pour réarmer.", "gray")))

# ---- insulation scan (every 10 ticks): wet devices = insulation fault, current according to the earthing system
fn("flt/reset",
   [f"scoreboard players set @e[type=minecraft:marker,tag=elec.cof] {o} 0" for o in ("elec.ifl", "elec.ires", "elec.uc", "elec.fk")],
   [f"scoreboard players set t{T} elec.nflt 0" for T in range(0, 9)],
   [f"scoreboard players set t{T} elec.cpi 0" for T in range(0, 9)])
fn("grid/water",
   "scoreboard players set #wet elec 0",
   "execute if block ~ ~ ~ minecraft:water run scoreboard players set #wet elec 1",
   "execute if block ~ ~1 ~ minecraft:water run scoreboard players set #wet elec 1",
   "execute positioned ^ ^ ^1 if block ~ ~ ~ minecraft:water run scoreboard players set #wet elec 1",
   "execute if score #wet elec matches 0 run return run scoreboard players set @s elec.flt 0",
   "execute if entity @s[tag=elec.transfo] run return run function elec:grid/water_ht",
   "execute if entity @s[tag=elec.source] run return run function elec:grid/water_ht",
   "execute if entity @s[tag=elec.pc] run return 0",
   "execute if entity @s[tag=elec.cpi] run return 0",
   "scoreboard players set @s elec.flt 1",
   "execute unless entity @s[tag=elec.cof] run function elec:flt/it_cnt with entity @s data",
   "execute if entity @s[tag=elec.cof] run function elec:flt/it_cnt_b with entity @s data")
fn("grid/water_ht",
   "function elec:comp/volt",
   "execute if score #volt elec matches 200.. run function elec:grid/fault")
fn("grid/fault",
   "function elec:grid/cc_fx_big",
   tell("@a[distance=..24]", tc("⚡ Court-circuit : ", "red", bold=True), tc("de l'eau est entrée dans un appareil sous tension !", "red")),
   "execute if entity @s[tag=elec.transfo] run scoreboard players set @s elec.st 3",
   "execute if entity @s[tag=elec.transfo] run return run function elec:grid/tr_vis",
   "execute if entity @s[tag=elec.source] run scoreboard players set @s elec.st 2",
   "execute if entity @s[tag=elec.source] run scoreboard players set @s elec.cause 3",
   "execute if entity @s[tag=elec.source] run function elec:grid/src_vis")
fn("flt/it_cnt",
   "$execute unless score n$(net) elec.pw matches 1 run return 0",
   "$execute unless score n$(net) elec.slt matches 4 run return 0",
   "$execute store result storage elec:scr f.tr int 1 run scoreboard players get n$(net) elec.tr",
   "function elec:flt/it_cnt2 with storage elec:scr f")
fn("flt/it_cnt2", "$scoreboard players add t$(tr) elec.nflt 1")
# water in a board fed by an IT transformer: an insulation fault on the incoming side, seen by the CPI
# even when the board's own breaker is open
fn("flt/it_cnt_b",
   "$execute unless score t$(tr) elec.pw matches 1 run return 0",
   "$execute unless score t$(tr) elec.slt matches 4 run return 0",
   "$scoreboard players add t$(tr) elec.nflt 1")
fn("flt/dev",
   "execute if entity @s[tag=elec.cof] run return run function elec:flt/board",
   "function elec:flt/dev_net with entity @s data")
fn("flt/dev_net",
   "$execute unless score n$(net) elec.pw matches 1 run return 0",
   "$scoreboard players operation #slt elec = n$(net) elec.slt",
   "$execute store result storage elec:scr f.tr int 1 run scoreboard players get n$(net) elec.tr",
   "function elec:flt/nf with storage elec:scr f",
   "scoreboard players set #fk elec 1",
   "execute if score #slt elec matches 1..2 run scoreboard players set #fk elec 2",
   "execute if score #slt elec matches 4 run scoreboard players set #fk elec 4",
   "execute if score #slt elec matches 4 if score #nf elec matches 2.. run scoreboard players set #fk elec 3",
   "execute store result score #dx elec run data get entity @s Pos[0]",
   "execute store result score #dy elec run data get entity @s Pos[1]",
   "execute store result score #dz elec run data get entity @s Pos[2]",
   "$execute as @e[type=minecraft:marker,tag=elec.cof,scores={elec.net=$(net),elec.st=1}] at @s run function elec:flt/acc",
   "execute if score #fk elec matches 2..3 run function elec:flt/fx",
   "execute if score #fk elec matches 1 run particle minecraft:electric_spark ~ ~ ~ 0.2 0.2 0.2 0.2 6")
fn("flt/nf", "$scoreboard players operation #nf elec = t$(tr) elec.nflt")
fn("flt/acc",
   "execute if score #fk elec matches 1 run return run function elec:flt/acc_tt",
   "execute if score #fk elec matches 4 run return run function elec:flt/acc_it1",
   "scoreboard players set #L elec 1",
   manhattan("#L", "#dx", "#dy", "#dz"),
   "scoreboard players operation #L elec *= #zf elec",
   "scoreboard players operation #L elec += @s elec.zl",
   "scoreboard players operation #id elec = #k184 elec",
   "execute if score #fk elec matches 3 run scoreboard players operation #id elec = #k159 elec",
   "scoreboard players operation #id elec /= #L elec",
   "scoreboard players operation @s elec.ifl += #id elec",
   "scoreboard players operation @s elec.idf = #id elec",
   "scoreboard players operation #x elec = #id elec",
   "scoreboard players operation #x elec *= #1000 elec",
   "scoreboard players operation @s elec.ires += #x elec",
   "scoreboard players set @s elec.uc 1",
   "execute if score @s elec.fk < #fk elec run scoreboard players operation @s elec.fk = #fk elec")
fn("flt/acc_tt",
   f"scoreboard players add @s elec.ires {ID_TT}",
   "scoreboard players add @s elec.ifl 6",
   "scoreboard players set @s elec.idf 6",
   "scoreboard players set @s elec.uc 1",
   "execute if score @s elec.fk matches 0 run scoreboard players set @s elec.fk 1")
fn("flt/acc_it1",
   f"scoreboard players add @s elec.ires {ID_IT1}",
   "execute if score @s elec.fk matches 0 run scoreboard players set @s elec.fk 4")
fn("flt/fx",
   "particle minecraft:electric_spark ~ ~ ~ 0.3 0.3 0.3 0.8 40",
   "particle minecraft:large_smoke ~ ~0.2 ~ 0.1 0.1 0.1 0.01 6",
   snd("etincelle"))
fn("flt/board",
   "execute unless score @s elec.st matches 1 run return 0",
   "function elec:grid/cof_load with entity @s data",
   "execute if score #up elec matches 0 run return 0",
   # IT: water in the board is a 1st insulation fault (no current); with a 2nd fault it becomes a double fault
   "execute if score @s elec.slt matches 4 run return run function elec:flt/board_it with entity @s data",
   "scoreboard players operation @s elec.ifl += @s elec.icc",
   "scoreboard players operation @s elec.idf = @s elec.icc",
   "scoreboard players set @s elec.fk 5",
   "function elec:grid/cc_fx_small")

fn("flt/board_it",
   "$execute store result score #nf elec run scoreboard players get t$(tr) elec.nflt",
   "execute if score #nf elec matches ..1 run return run function elec:flt/acc_it1",
   "scoreboard players operation #L elec = @s elec.zl",
   "scoreboard players operation #L elec += #zf elec",
   "scoreboard players operation #id elec = #k159 elec",
   "scoreboard players operation #id elec /= #L elec",
   "scoreboard players operation @s elec.ifl += #id elec",
   "scoreboard players operation @s elec.idf = #id elec",
   "scoreboard players set @s elec.fk 3",
   "function elec:grid/cc_fx_small")

# ---- indirect contact: the exposed conductive parts of a network with an uncleared fault are live
fn("flt/touch_chk",
   "scoreboard players set #uc elec 0",
   "execute unless entity @s[tag=elec.v24] unless entity @s[tag=elec.cof] unless entity @s[tag=elec.pc] unless entity @s[tag=elec.cpi] "
   "unless entity @s[tag=elec.transfo] unless entity @s[tag=elec.source] run function elec:flt/touch with entity @s data")
fn("flt/touch",
   "$execute as @e[type=minecraft:marker,tag=elec.cof,scores={elec.net=$(net),elec.st=1,elec.uc=1}] run scoreboard players set #uc elec 1",
   "execute if score #uc elec matches 0 run return 0",
   'execute as @a[tag=elec.actor,limit=1] if items entity @s weapon.offhand *[minecraft:custom_data~{elec:"gants"}] run return run scoreboard players set #uc elec 0',
   "execute as @a[tag=elec.actor,limit=1] at @s run function elec:p/shock_ind")
fn("p/shock_ind",
   "damage @s 8 minecraft:lightning_bolt",
   "effect give @s minecraft:slowness 3 2 true",
   "effect give @s minecraft:nausea 5 0 true",
   "particle minecraft:electric_spark ~ ~1 ~ 0.3 0.6 0.3 0.8 60",
   snd("choc", 1, 1, cat="player"),
   f'title @s title {tc("⚡ CONTACT INDIRECT", "red", bold=True)}',
   f'title @s subtitle {tc("La masse de l’appareil est sous tension", "gold")}',
   tell("@s", tc("⚡ Contact indirect ! ", "red", bold=True),
        tc("Un défaut d'isolement n'a pas été éliminé : la carcasse métallique de cet appareil est sous tension. ", "red"),
        tc("En TT, seul le différentiel coupe ce défaut ; en TN, le magnétique doit le voir (câble pas trop long). Gants isolants en main gauche pour intervenir.", "gold")))

# ---- displays of a board
fn("cof/vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "function elec:cof/calc",
   # breaker toggle: up when closed; the modular breaker stays up when its RCD trips, the TGBT toggle
   # stops in the middle position when it trips
   "scoreboard players set #hs elec 0",
   "execute if score @s elec.st matches 1 run scoreboard players set #hs elec 1",
   "execute if entity @s[tag=elec.coffret] if score @s elec.st matches 2 if score @s elec.cause matches 1 run scoreboard players set #hs elec 1",
   "execute if entity @s[tag=elec.coffret] if score @s elec.st matches 2 if score @s elec.cause matches 4 run scoreboard players set #hs elec 1",
   "execute if entity @s[tag=elec.tgbt] if score @s elec.st matches 2..3 run scoreboard players set #hs elec 2",
   "scoreboard players set #hs2 elec 1",
   "execute if score @s elec.st matches 2 if score @s elec.cause matches 1 run scoreboard players set #hs2 elec 0",
   "execute if score @s elec.st matches 2 if score @s elec.cause matches 4 run scoreboard players set #hs2 elec 0",
   "execute unless score @s elec.hpos = #hs elec run function elec:cof/handle",
   "execute if entity @s[tag=elec.coffret] unless score @s elec.hpos2 = #hs2 elec run function elec:cof/handle2",
   "function elec:cof/stat with entity @s data")
HSEL = "as @e[type=minecraft:block_display,tag=elec.{tag},distance=..2] if score @s elec.uid = #uid elec run data merge entity @s"
ISEL = "as @e[type=minecraft:item_display,tag=elec.{tag},distance=..2] if score @s elec.uid = #uid elec run data merge entity @s"
A_C, A_T = ANIM["coffret"], ANIM["tgbt"]
H_SIZE = {"tgbt": (0.07, 0.1, 0.05)}


def lever(tag, x, state):
    """Modular board: the four levers of a 4P device tilt and slide together, the model shows the band of the state."""
    y, z = A_C[state]
    t = tf((x, y, z), (1, 1, 1), quat_axis((1, 0, 0), A_C["tilt_" + state]))
    return (f'{ISEL.format(tag=tag)} {{start_interpolation:0,transformation:{t},'
            f'item:{{id:"minecraft:item_frame",count:1,components:{{"minecraft:item_model":"elec:manette4_{state}"}}}}}}')


# The lever is animated only when its position changes: sending start_interpolation again with the same
# transformation makes the client replay its last animation (the lever drops and comes back up).
fn("cof/handle",
   "scoreboard players operation @s elec.hpos = #hs elec",
   f"execute if entity @s[tag=elec.coffret] if score #hs elec matches 1 {lever('handle', COF_X[0], 'on')}",
   f"execute if entity @s[tag=elec.coffret] if score #hs elec matches 0 {lever('handle', COF_X[0], 'off')}",
   [f"execute if entity @s[tag=elec.tgbt] if score #hs elec matches {v} {HSEL.format(tag='handle')} {{start_interpolation:0,transformation:{block_tf(A_T[k], H_SIZE['tgbt'])}}}"
    for v, k in ((1, "on"), (2, "trip"), (0, "off"))])
fn("cof/handle2",
   "scoreboard players operation @s elec.hpos2 = #hs2 elec",
   f'execute if score @s elec.ddr matches 0 {ISEL.format(tag="handle2")} {{item:{{id:"minecraft:item_frame",count:1,components:{{"minecraft:item_model":"elec:vide"}}}}}}',
   f"execute if score @s elec.ddr matches 1.. if score #hs2 elec matches 1 {lever('handle2', COF_X[1], 'on')}",
   f"execute if score @s elec.ddr matches 1.. if score #hs2 elec matches 0 {lever('handle2', COF_X[1], 'off')}")

# markings on the modules (rating, curve, breaking capacity, RCD) and model with / without RCD; after a setting change
TSEL = "as @e[type=minecraft:text_display,tag=elec.{tag},distance=..2] if score @s elec.uid = #uid elec run data modify entity @s text set value"
BODY = 'as @e[type=minecraft:item_display,tag=elec.body,distance=..2] if score @s elec.uid = #uid elec run data modify entity @s item.components."minecraft:item_model" set value'
fn("cof/marks",
   "scoreboard players operation #uid elec = @s elec.uid",
   'data modify storage elec:scr h set value {c:"C",k:"6",d:0}',
   'execute if score @s elec.crb matches 1 run data modify storage elec:scr h.c set value "B"',
   'execute if score @s elec.crb matches 3 run data modify storage elec:scr h.c set value "D"',
   [f'execute if score @s elec.icu matches {i} run data modify storage elec:scr h.k set value "{t}"' for i, t in KTXT.items()],
   "execute store result storage elec:scr h.cal int 1 run scoreboard players get @s elec.cal",
   "execute store result storage elec:scr h.icu int 1 run scoreboard players get @s elec.icu",
   "execute store result storage elec:scr h.d int 1 run scoreboard players get @s elec.ddr",
   "scoreboard players operation #x elec = @s elec.cal",
   "scoreboard players operation #x elec *= @s elec.ir",
   "scoreboard players operation #x elec /= #100 elec",
   "execute store result storage elec:scr h.ir int 1 run scoreboard players get #x elec",
   "execute if entity @s[tag=elec.coffret] run function elec:cof/marks_mod with storage elec:scr h",
   "execute if entity @s[tag=elec.tgbt] run function elec:cof/marks_tg with storage elec:scr h",
   f'execute if entity @s[tag=elec.coffret] if score @s elec.ddr matches 1.. {BODY} "elec:coffret"',
   f'execute if entity @s[tag=elec.coffret] if score @s elec.ddr matches 0 {BODY} "elec:coffret_sd"',
   f'execute if entity @s[tag=elec.tgbt] if score @s elec.ddr matches 1.. {BODY} "elec:tgbt_vigi"',
   f'execute if entity @s[tag=elec.tgbt] if score @s elec.ddr matches 0 {BODY} "elec:tgbt"',
   # RCD levers shown or hidden at the next refresh of the displays
   "execute if entity @s[tag=elec.coffret] run scoreboard players set @s elec.hpos2 -1",
   f'execute if score @s elec.ddr matches 0 {TSEL.format(tag="mark2")} {{text:""}}')
fn("cof/marks_mod",
   '$execute ' + TSEL.format(tag="mark") + ' [{text:"$(c)$(cal)",color:"black",bold:true},{text:"\\n$(icu)",color:"#303030",bold:false}]',
   '$execute if score @s elec.ddr matches 1.. ' + TSEL.format(tag="mark2") + ' [{text:"$(d) mA",color:"black",bold:true},{text:"\\nIΔn",color:"#303030",bold:false}]')
fn("cof/marks_tg",
   '$execute ' + TSEL.format(tag="mark") + ' [{text:"In $(cal) A · Ir $(ir) A",color:"black"},{text:"\\nIcu $(k) kA",color:"#303030"}]',
   '$execute if score @s elec.ddr matches 1.. ' + TSEL.format(tag="mark2") + ' {text:"Vigi IΔn $(d) mA",color:"black"}')

# status screen
fn("cof/stat",
   "execute if entity @s[tag=elec.coffret] run function elec:cof/hdr_mod with entity @s data",
   "execute if entity @s[tag=elec.tgbt] run function elec:cof/hdr_tg with entity @s data",
   "execute if score @s elec.st matches 1 run " + S_("● I  EN SERVICE", "red"),
   "execute if score @s elec.st matches 0 run " + S_("○ O  HORS SERVICE", "green"),
   [f"execute if score @s elec.st matches {st} if score @s elec.cause matches {c} run " + S_(txt, col) for st, c, txt, col in (
       (2, 1, "⚡ Déclenché : défaut différentiel", "gold"),
       (2, 2, "⚡ Déclenché : surcharge", "gold"),
       (2, 3, "⚡ Déclenché : court-circuit", "red"),
       (2, 4, "⚡ Déclenché : test différentiel", "gold"),
       (2, 7, "⚡ Déclenché : défaut d'isolement (TN)", "red"),
       (2, 8, "⚡ Déclenché : thermique sur défaut", "red"),
       (2, 9, "⚡ Déclenché : 2e défaut (IT)", "red"),
       (2, 10, "⚡ Déclenché : bouton test", "gold"),
       (3, 5, "✖ HS : pouvoir de coupure dépassé", "red"),
       (3, 6, "✖ HS : coupure au-delà de Ics", "red"))],
   "execute if score @s elec.st matches 2 unless score @s elec.cause matches 1.. run " + S_("⚡ Déclenché", "gold"),
   "execute if score @s elec.st matches 3 run " + S_("\nConsignez puis clic droit : remplacer", "gray"),
   "function elec:cof/stat_slt",
   "function elec:cof/stat_icc",
   "execute if score @s elec.st matches 1 run function elec:grid/cof_up with entity @s data",
   "execute if score @s elec.st matches 1 if score @s elec.uc matches 1 run " + S_("\n⚠ DÉFAUT D'ISOLEMENT NON ÉLIMINÉ", "red", bold=True),
   "execute if score @s elec.st matches 1 if score @s elec.fk matches 4 run " + S_("\n⚠ 1er défaut (IT) : pas de coupure", "gold"),
   "execute if score @s elec.lock matches 1.. run " + S_("\n⚠ CONSIGNÉ", "yellow", bold=True),
   "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..2] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st")
fn("cof/hdr_mod", '$data modify storage elec:scr st set value [{text:"Q1 · réseau n°$(net)\\n",color:"white"}]')
fn("cof/hdr_tg", '$data modify storage elec:scr st set value [{text:"Q0 · TGBT · réseau n°$(net)\\n",color:"white"}]')
fn("cof/stat_slt",
   'data modify storage elec:scr h set value {s:"TT",d:0}',
   [f'execute if score @s elec.slt matches {i + 1} run data modify storage elec:scr h.s set value "{n}"' for i, n in enumerate(SLT)],
   "execute store result storage elec:scr h.d int 1 run scoreboard players get @s elec.ddr",
   "execute if score @s elec.ddr matches 0 run function elec:cof/slt_nd with storage elec:scr h",
   "execute if score @s elec.ddr matches 1.. unless score @s elec.slt matches 1 run function elec:cof/slt_dd with storage elec:scr h",
   "execute if score @s elec.ddr matches 1.. if score @s elec.slt matches 1 run " + S_("\nTN-C · ⚠ DDR inopérant (PEN)", "gold"),
   "execute if score @s elec.slt matches 1 if score @s elec.cal matches ..39 run " + S_("\n⚠ TN-C interdit sous 10 mm²", "red"),
   "execute if score @s elec.slt matches 3 if score @s elec.ddr matches 0 run " + S_("\n⚠ TT sans différentiel : non conforme", "red"))
fn("cof/slt_nd", '$data modify storage elec:scr st append value {text:"\\n$(s) · sans DDR",color:"aqua"}')
fn("cof/slt_dd", '$data modify storage elec:scr st append value {text:"\\n$(s) · DDR $(d) mA",color:"aqua"}')
fn("cof/stat_icc",
   'data modify storage elec:scr h set value {k:"6"}',
   [f'execute if score @s elec.icu matches {i} run data modify storage elec:scr h.k set value "{t}"' for i, t in KTXT.items()],
   "scoreboard players operation #x elec = @s elec.icc",
   "scoreboard players operation #x elec /= #1000 elec",
   "execute store result storage elec:scr h.a int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.icc",
   "scoreboard players operation #x elec %= #1000 elec",
   "scoreboard players operation #x elec /= #100 elec",
   "execute store result storage elec:scr h.b int 1 run scoreboard players get #x elec",
   "execute store result storage elec:scr h.l int 1 run scoreboard players get @s elec.len",
   "execute if score @s elec.icc <= @s elec.icu run function elec:cof/icc_ok with storage elec:scr h",
   "execute if score @s elec.icc > @s elec.icu run function elec:cof/icc_ko with storage elec:scr h")
fn("cof/icc_ok", '$data modify storage elec:scr st append value {text:"\\nIcc $(a),$(b) kA ≤ Icu $(k) kA ✔",color:"green"}')
fn("cof/icc_ko", '$data modify storage elec:scr st append value {text:"\\nIcc $(a),$(b) kA > Icu $(k) kA ✖",color:"red",bold:true}')

# ---- right-click on a board: I / O, reset, replacement, test
fn("use/coffret",
   "execute if entity @a[tag=elec.actor,predicate=elec:sneak] if score @s elec.st matches 1 run return run function elec:grid/cof_test",
   "execute if score @s elec.st matches 3 run return run function elec:grid/cof_hs",
   "scoreboard players operation #st elec = @s elec.st",
   "execute if score #st elec matches 2 run scoreboard players set @s elec.st 0",
   "execute if score #st elec matches 2 run " + tell(ACTOR, tc("Disjoncteur réarmé sur O. ", "yellow"),
                                                    tc("Recherchez la cause du défaut avant de remettre sous tension !", "gray")),
   "execute if score #st elec matches 1 run scoreboard players set @s elec.st 0",
   "execute if score #st elec matches 1 run " + bar(ACTOR, "Disjoncteur ouvert (O) – aval hors tension", "green"),
   "execute if score #st elec matches 0 if score @s elec.lock matches 1.. run " + tell(
       ACTOR, tc("⚠ COFFRET CONSIGNÉ ", "red", bold=True), tc("– le cadenas interdit la fermeture du disjoncteur.", "red")),
   "execute if score #st elec matches 0 if score @s elec.lock matches 1.. run return run " + snd("verrou", 0.8),
   "execute if score #st elec matches 0 run scoreboard players set @s elec.st 1",
   "execute if score #st elec matches 0 run scoreboard players set @s elec.cause 0",
   "execute if score #st elec matches 0 run " + bar(ACTOR, "Disjoncteur fermé (I) – aval sous tension (si le transfo est en service)", "red"),
   "execute if entity @s[tag=elec.coffret] if score @s elec.st matches 1 run " + snd("disj.on"),
   "execute if entity @s[tag=elec.coffret] if score @s elec.st matches 0 run " + snd("disj.off"),
   "execute if entity @s[tag=elec.tgbt] if score @s elec.st matches 1 run " + snd("tgbt.on", 1.2),
   "execute if entity @s[tag=elec.tgbt] if score @s elec.st matches 0 run " + snd("tgbt.off", 1.2),
   "function elec:cof/vis")
fn("grid/cof_hs",
   "execute unless score @s elec.lock matches 1.. run return run " + tell(
       ACTOR, tc("✖ Disjoncteur hors service. ", "red"), tc("Consignez le tableau (cadenas) puis clic droit pour remplacer le disjoncteur.", "gray")),
   "scoreboard players set @s elec.st 0",
   "scoreboard players set @s elec.cause 0",
   snd("pose"),
   tell(ACTOR, tc("✔ Disjoncteur remplacé. ", "green"),
        tc("Avant de remettre sous tension, choisissez un pouvoir de coupure supérieur à l'Icc affiché (tournevis).", "gray")),
   "function elec:cof/vis")
fn("grid/cof_test",
   "execute if score @s elec.ddr matches 0 if entity @s[tag=elec.coffret] run return run " + bar(ACTOR, "Pas de différentiel sur ce coffret (réglage au tournevis).", "gray"),
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 4",
   "execute if score @s elec.ddr matches 0 run scoreboard players set @s elec.cause 10",
   snd("ddr.test"),
   "execute if score @s elec.cause matches 4 run " + tell(ACTOR, tc("✔ Test du différentiel : déclenchement correct. ", "green"), tc("Clic droit pour réarmer.", "gray")),
   "execute if score @s elec.cause matches 10 run " + tell(ACTOR, tc("✔ Bouton test : le déclencheur a ouvert le disjoncteur. ", "green"), tc("Clic droit pour réarmer.", "gray")),
   "function elec:cof/vis")

# ---- transformer: earthing system, Icc at its terminals, insulation monitor
fn("grid/tr_slt",
   'data modify storage elec:scr h set value {s:"TT"}',
   [f'execute if score @s elec.slt matches {i + 1} run data modify storage elec:scr h.s set value "{n}"' for i, n in enumerate(SLT)],
   "scoreboard players operation #x elec = @s elec.icc",
   "scoreboard players operation #x elec /= #1000 elec",
   "execute store result storage elec:scr h.a int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.icc",
   "scoreboard players operation #x elec %= #1000 elec",
   "scoreboard players operation #x elec /= #100 elec",
   "execute store result storage elec:scr h.b int 1 run scoreboard players get #x elec",
   "function elec:grid/tr_slt2 with storage elec:scr h",
   "execute if score @s elec.slt matches 4 run function elec:grid/tr_it with entity @s data")
fn("grid/tr_slt2", '$data modify storage elec:scr st append value {text:"Régime $(s) · Icc $(a),$(b) kA\\n",color:"aqua"}')
fn("grid/tr_it",
   "$execute store result score #x elec run scoreboard players get t$(net) elec.cpi",
   "$execute store result score #nf elec run scoreboard players get t$(net) elec.nflt",
   "execute if score #x elec matches 0 run " + S_("⚠ IT sans CPI : interdit\n", "red"),
   "execute if score #x elec matches 1 if score #nf elec matches 0 run " + S_("CPI : isolement correct\n", "green"),
   "execute if score #x elec matches 1 if score #nf elec matches 1.. run " + S_("⚠ CPI : 1er défaut d'isolement\n", "red"))
F["data/elec/function/grid/tr_vis.mcfunction"] = F["data/elec/function/grid/tr_vis.mcfunction"].replace(
    "function elec:grid/tr_hdr with entity @s data\n", "function elec:grid/tr_hdr with entity @s data\nfunction elec:grid/tr_slt\n", 1)
assert "grid/tr_slt" in F["data/elec/function/grid/tr_vis.mcfunction"]

fn("cpi/pub", "$scoreboard players set t$(tr) elec.cpi 1")
fn("cpi/get",
   "$execute store result score #slt elec run scoreboard players get t$(tr) elec.slt",
   "$execute store result score #pw elec run scoreboard players get t$(tr) elec.pw",
   "$execute store result score #nf elec run scoreboard players get t$(tr) elec.nflt",
   '$data modify storage elec:scr st set value [{text:"CPI · TR n°$(tr)\\n",color:"white"}]')
LED = "as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s"
fn("cpi/vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "function elec:cpi/get with entity @s data",
   "scoreboard players set #al elec 0",
   "execute if score #pw elec matches 1 if score #slt elec matches 4 if score #nf elec matches 1.. run scoreboard players set #al elec 1",
   "execute if score #pw elec matches 0 run " + S_("Hors tension", "gray"),
   "execute if score #pw elec matches 1 unless score #slt elec matches 4 run " + S_("Neutre à la terre (TT / TN) :\nCPI sans objet", "gray"),
   "execute if score #pw elec matches 1 if score #slt elec matches 4 if score #nf elec matches 0 run " + S_("Riso > 1 MΩ\n✔ Isolement correct", "green"),
   "execute if score #al elec matches 1 run " + S_("Riso ≈ 0,5 kΩ\n⚠ DÉFAUT D'ISOLEMENT", "red", bold=True),
   "execute if score #al elec matches 1 if score @s elec.st matches 1 run " + S_("\nalarme acquittée", "gray"),
   "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st",
   f'execute if score #al elec matches 0 unless score #pw elec matches 1 {LED} {{block_state:{{id:"minecraft:gray_concrete"}},brightness:{{sky:0,block:0}}}}',
   f'execute if score #al elec matches 0 if score #pw elec matches 1 {LED} {{block_state:{{id:"minecraft:lime_concrete"}},brightness:{{sky:15,block:15}}}}',
   f'execute if score #al elec matches 1 if score #m40 elec matches ..19 {LED} {{block_state:{{id:"minecraft:red_concrete"}},brightness:{{sky:15,block:15}}}}',
   f'execute if score #al elec matches 1 if score #m40 elec matches 20.. {LED} {{block_state:{{id:"minecraft:gray_concrete"}},brightness:{{sky:0,block:0}}}}',
   "execute if score #al elec matches 1 if score @s elec.sig matches 0 run function elec:cpi/alarm with entity @s data",
   "execute if score #al elec matches 1 if score @s elec.st matches 0 if score #m40 elec matches 5 run " + snd("cpi.alarme", 1.2),
   "execute if score #al elec matches 0 run scoreboard players set @s elec.st 0",
   "scoreboard players operation @s elec.sig = #al elec")
fn("cpi/alarm",
   snd("cpi.alarme", 1.5),
   '$tellraw @a[distance=..48] [{text:"⚠ CPI du TR n°$(tr) : 1er défaut d\'isolement. ",color:"red",bold:true},'
   '{text:"En IT le réseau reste en service : trouvez et éliminez le défaut avant qu\'un 2e défaut ne fasse tout déclencher !",color:"gold",bold:false}]')
fn("use/cpi",
   "execute if score @s elec.sig matches 1 if score @s elec.st matches 0 run return run function elec:cpi/ack",
   snd("cpi.test"),
   bar(ACTOR, "Test du CPI : voyant et alarme fonctionnent. Seuil d'alarme : 1 kΩ.", "aqua"))
fn("cpi/ack",
   "scoreboard players set @s elec.st 1",
   snd("cpi.ack"),
   tell(ACTOR, tc("Alarme CPI acquittée. ", "yellow"), tc("Le défaut est toujours là : recherchez l'appareil en défaut (de l'eau ?).", "gray")),
   "function elec:cpi/vis")

# ---- setting dialogs (screwdriver): boards, transformer, substation, insulation monitor
def bc(label, val, color="white", tip=None, w=34):
    return btn_cfg(label, val, color, tip, w)


def kshort(i):
    return KTXT[i] + "kA"


# upstream of a board: a transformer, the board (TGBT) of another network (1.4), or the public network.
# Row 1: the network fed by the board (its devices, and the PLC of the same number if there is one).
cfgUP = ([bc(f"TR{i}", 30 + i, "gold", f"Alimenté par le transformateur n°{i}") for i in range(1, 9)] +
         [bc(f"TGBT{i}", 500 + i, "gold", f"Alimenté par le TGBT (ou le tableau) du réseau n°{i}") for i in range(1, 9)] +
         [bc("Direct", 30, "gray", "Branché sur le réseau public (TT, Icc 3 kA)")])
UP0 = 8 + len(cfgUP)          # index of the first button after the upstream rows
UP_DIRECT = UP0 - 1           # index of the "Direct" (public network) button
cfgNET = [bc(f"R{i}", i, tip=f"Ce tableau alimente le réseau n°{i} (appareils de ce réseau, et l'automate n°{i} s'il y en a un)") for i in range(1, 9)]
cfgCOF = (cfgNET + cfgUP +
          [bc(f"{a}A", 101 + i, "aqua", f"Calibre In : {a} A (câble {SECTION[a]:g} mm²)".replace(".", ",")) for i, a in enumerate(CAL_COF)] +
          [bc(c, 121 + i, "yellow", tip) for i, (c, k, tip) in enumerate(CURVES)] +
          [bc(kshort(v), 131 + i, "light_purple", f"Pouvoir de coupure Icn : {v} A (Ics = {ics_of(v)} A)", 38) for i, v in enumerate(ICU_COF)] +
          [bc("30mA", 141, "red", "Différentiel 30 mA : protège aussi du contact direct", 38),
           bc("300mA", 142, "red", "Différentiel 300 mA : contact indirect et incendie", 38),
           bc("aucun", 143, "red", "Sans différentiel", 38),
           bc("✔ OK", 99, "green")])
cfgTG = (cfgNET + cfgUP +
         [bc(f"{a}A", 171 + i, "aqua", f"Calibre In : {a} A (câble {SECTION[a]:g} mm²)") for i, a in enumerate(CAL_TG)] +
         [bc(f"{r / 100:g}".replace(".", ","), 181 + i, "yellow", f"Réglage thermique Ir = {r / 100:g} × In".replace(".", ",")) for i, r in enumerate(IR_TG)] +
         [bc(kshort(v), 191 + i, "light_purple", f"Pouvoir de coupure Icu : {v} A (Ics = 100 % Icu)", 38) for i, v in enumerate(ICU_TG)] +
         [bc("30mA", 141, "red", "Bloc Vigi 30 mA", 38), bc("300mA", 142, "red", "Bloc Vigi 300 mA", 38),
          bc("aucun", 143, "red", "Sans bloc Vigi", 38), bc("✔ OK", 99, "green")])
cfgTR = ([bc(f"TR{i}", 50 + i, "gold", f"Numéro du transformateur : {i}") for i in range(1, 9)] +
         [bc(f"PS{i}", 60 + i, "red", f"Alimenté par le poste source n°{i}") for i in range(1, 9)] +
         [bc("Direct", 60, "gray", "Raccordé directement au réseau HTA")] +
         [bc(f"{k}", 151 + i, "aqua", f"Puissance : {k} kVA · Icc {icc_tr(k)} A") for i, k in enumerate(KVA)] +
         [bc(n, 161 + i, "green", tip, 38) for i, (n, tip) in enumerate((
             ("TN-C", "TN-C : neutre et PE confondus (PEN). Le défaut est un court-circuit coupé par le magnétique. DDR interdit, 10 mm² minimum."),
             ("TN-S", "TN-S : neutre et PE séparés. Le défaut est un court-circuit coupé par le magnétique (longueur de câble limitée)."),
             ("TT", "TT : neutre à la terre, masses à une prise de terre. Le défaut (quelques ampères) n'est coupé que par un différentiel."),
             ("IT", "IT : neutre isolé. 1er défaut signalé par le CPI sans coupure, 2e défaut coupé par le magnétique.")))] +
         [bc("✔ OK", 99, "green")])
cfgPS = [bc(f"PS{i}", 80 + i, "red", f"Numéro du poste source : {i}") for i in range(1, 9)]
cfgCPI = [bc(f"TR{i}", 30 + i, "gold", f"Surveille le transformateur n°{i}") for i in range(1, 9)] + [bc("✔ OK", 99, "green")]
F["data/elec/function/init/ui.mcfunction"] += "".join(
    f"data modify storage elec:tok {k} set value {snbt(v)}\n"
    for k, v in (("cfgCOF", cfgCOF), ("cfgTG", cfgTG), ("cfgTR", cfgTR), ("cfgPS", cfgPS), ("cfgCPI", cfgCPI)))

CFGC = "@e[type=minecraft:marker,tag=elec.cfgc"
DIALOGS = (
    ("coffret", "Coffret modulaire", "Blanc : réseau alimenté (pas besoin d'automate) · Or : amont, transformateur ou TGBT · Bleu : calibre In · Jaune : courbe · Violet : pouvoir de coupure · Rouge : différentiel", "cfgCOF"),
    ("tgbt", "TGBT – disjoncteur de puissance", "Blanc : réseau alimenté · Or : amont · Bleu : calibre In · Jaune : réglage Ir · Violet : pouvoir de coupure Icu · Rouge : bloc Vigi", "cfgTG"),
    ("transfo", "Transformateur HTA/BT", "Or : numéro · Rouge : poste source amont · Bleu : puissance (kVA) · Vert : régime de neutre", "cfgTR"),
    ("source", "Poste source HTB/HTA", "Numéro du poste source.", "cfgPS"),
    ("cpi", "Contrôleur permanent d'isolement", "Transformateur surveillé (le CPI n'agit qu'en régime IT).", "cfgCPI"),
)
fn("ui/cfg_open",
   "tag @e[type=minecraft:marker,tag=elec.cfgc] remove elec.cfgc",
   "scoreboard players operation #sel elec = @s elec.sel",
   "execute as @e[type=minecraft:marker,tag=elec.comp,distance=..10] if score @s elec.uid = #sel elec run tag @s add elec.cfgc",
   f"execute unless entity {CFGC}] run return 0",
   "data modify storage elec:ui d set value {}",
   f"execute as {CFGC},limit=1] run function elec:ui/cfg_idx",
   'data modify storage elec:ui d.title set value "Réglage du numéro"',
   'data modify storage elec:ui d.hint set value "Choisissez le numéro de réseau / d\'automate."',
   "data modify storage elec:ui d.acts set from storage elec:tok cfg1",
   f'execute if entity {CFGC},tag=elec.in] run data modify storage elec:ui d.title set value "Câblage d\'une entrée"',
   f'execute if entity {CFGC},tag=elec.out] run data modify storage elec:ui d.title set value "Câblage d\'une sortie"',
   f'execute if entity {CFGC},tag=elec.in] run data modify storage elec:ui d.hint set value "Ligne du haut : l\'automate.  Ligne du bas : la borne d\'entrée I1 à I8."',
   f'execute if entity {CFGC},tag=elec.out] run data modify storage elec:ui d.hint set value "Ligne du haut : l\'automate.  Ligne du bas : la borne de sortie Q1 à Q8."',
   f"execute if entity {CFGC},tag=elec.in] run data modify storage elec:ui d.acts set from storage elec:tok cfgIO",
   f"execute if entity {CFGC},tag=elec.out] run data modify storage elec:ui d.acts set from storage elec:tok cfgQO",
   [[f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.title set value "{title}"',
     f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.hint set value "{hint}"',
     f"execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.acts set from storage elec:tok {acts}"]
    for t, title, hint, acts in DIALOGS],
   "execute if score #i elec matches 0.. run function elec:ui/cfg_mark with storage elec:ui d",
   [[f"execute if score #{v} elec matches 0.. store result storage elec:ui m.i int 1 run scoreboard players get #{v} elec",
     f"execute if score #{v} elec matches 0.. run function elec:ui/cfg_mk with storage elec:ui m"] for v in ("j", "k", "k2", "k3", "k4")],
   "function elec:ui/cfg_show with storage elec:ui d")
fn("ui/cfg_mk",
   '$data modify storage elec:ui d.acts[$(i)].label.color set value "green"',
   '$data modify storage elec:ui d.acts[$(i)].label.underlined set value 1b')


def idx_of(var, sel, score, values, base):
    return [f"execute if entity @s[tag=elec.{sel}] if score @s elec.{score} matches {v} run scoreboard players set #{var} elec {base + i}"
            for i, v in enumerate(values)]


fn("ui/cfg_idx",
   "execute store result score #i elec run data get entity @s data.net",
   "scoreboard players remove #i elec 1",
   [f"scoreboard players set #{v} elec -1" for v in ("j", "k", "k2", "k3", "k4")],
   "execute if entity @s[tag=elec.cpi] run scoreboard players set #i elec -1",
   "execute if entity @s[tag=elec.in] store result score #j elec run data get entity @s data.ch",
   "execute if entity @s[tag=elec.in] run scoreboard players add #j elec 8",
   "execute if entity @s[tag=elec.out] store result score #j elec run data get entity @s data.ch",
   "execute if entity @s[tag=elec.out] run scoreboard players add #j elec 8",
   # upstream transformer (boards: after the 8 networks, Direct last; insulation monitor: first row)
   "execute if entity @s[tag=elec.cof] store result score #j elec run data get entity @s data.tr",
   "execute if entity @s[tag=elec.cof] run scoreboard players add #j elec 7",
   f"execute if entity @s[tag=elec.cof] if score #j elec matches 7 run scoreboard players set #j elec {UP_DIRECT}",
   "execute if entity @s[tag=elec.cof] if score @s elec.up matches 1..8 run scoreboard players operation #j elec = @s elec.up",
   "execute if entity @s[tag=elec.cof] if score @s elec.up matches 1..8 run scoreboard players add #j elec 15",
   "execute if entity @s[tag=elec.cpi] store result score #j elec run data get entity @s data.tr",
   "execute if entity @s[tag=elec.cpi] run scoreboard players remove #j elec 1",
   idx_of("k", "coffret", "cal", CAL_COF, UP0),
   idx_of("k2", "coffret", "crb", (1, 2, 3), UP0 + len(CAL_COF)),
   idx_of("k3", "coffret", "icu", ICU_COF, UP0 + 3 + len(CAL_COF)),
   idx_of("k4", "coffret", "ddr", DDR, UP0 + 3 + len(CAL_COF) + len(ICU_COF)),
   idx_of("k", "tgbt", "cal", CAL_TG, UP0),
   idx_of("k2", "tgbt", "ir", IR_TG, UP0 + len(CAL_TG)),
   idx_of("k3", "tgbt", "icu", ICU_TG, UP0 + len(CAL_TG) + len(IR_TG)),
   idx_of("k4", "tgbt", "ddr", DDR, UP0 + len(CAL_TG) + len(IR_TG) + len(ICU_TG)),
   "execute if entity @s[tag=elec.transfo] store result score #j elec run data get entity @s data.src",
   "execute if entity @s[tag=elec.transfo] run scoreboard players add #j elec 7",
   "execute if entity @s[tag=elec.transfo] if score #j elec matches 7 run scoreboard players set #j elec 16",
   idx_of("k", "transfo", "kva", KVA, 17),
   idx_of("k2", "transfo", "slt", (1, 2, 3, 4), 17 + len(KVA)),
   "execute store result storage elec:ui d.i int 1 run scoreboard players get #i elec")
assert cfgCOF[UP0 + len(CAL_COF) + 3 + len(ICU_COF)]["label"]["text"] == "30mA"
assert cfgTG[UP0 + len(CAL_TG) + len(IR_TG) + len(ICU_TG)]["label"]["text"] == "30mA"
assert cfgCOF[UP_DIRECT]["label"]["text"] == "Direct" and cfgCOF[16]["label"]["text"] == "TGBT1" and cfgCOF[UP0]["label"]["text"] == f"{CAL_COF[0]}A"
assert cfgTR[17 + len(KVA)]["label"]["text"] == "TN-C"
fn("ui/t_cfg",
   "scoreboard players operation #val elec = @s elec.cfg",
   "scoreboard players set @s elec.cfg 0",
   "tag @e[type=minecraft:marker,tag=elec.cfgc] remove elec.cfgc",
   "scoreboard players operation #sel elec = @s elec.sel",
   "execute as @e[type=minecraft:marker,tag=elec.comp,distance=..10] if score @s elec.uid = #sel elec run tag @s add elec.cfgc",
   f"execute unless entity {CFGC}] run return run " + tell("@s", tc("Appareil introuvable (trop loin ?).", "red")),
   "scoreboard players set #dup elec 0",
   "scoreboard players set #reopen elec 0",
   f"execute if score #val elec matches 1..8 if entity {CFGC},tag=elec.in] run scoreboard players set #reopen elec 1",
   f"execute if score #val elec matches 1..8 if entity {CFGC},tag=elec.out] run scoreboard players set #reopen elec 1",
   f"execute if score #val elec matches 1..8 if entity {CFGC},tag=elec.cof] run scoreboard players set #reopen elec 1",
   "execute if score #val elec matches 30..68 run scoreboard players set #reopen elec 1",
   "execute if score #val elec matches 101..199 run scoreboard players set #reopen elec 1",
   "execute if score #val elec matches 21..28 run scoreboard players remove #val elec 20",
   f"execute as {CFGC}] at @s run function elec:ui/cfg_apply2",
   snd("tournevis", 0.6, 1, "@s", "master"),
   "execute if score #dup elec matches 2.. run " + tell("@s", tc("⚠ Deux appareils de ce type portent ce numéro !", "gold")),
   "execute if score #reopen elec matches 1 run return run function elec:ui/cfg_open",
   "execute if score #val elec matches 11..18 run return run function elec:ui/cfg_msg",
   tell("@s", tc("✔ Réglage enregistré.", "green")))


def set_val(score, key, val):
    return [f"scoreboard players set @s elec.{score} {val}", f"data modify entity @s data.{key} set value {val}"]


fn("ui/cfg_apply2",
   "execute if score #val elec matches 81..88 run scoreboard players remove #val elec 80",
   "execute if score #val elec matches 51..58 run scoreboard players remove #val elec 50",
   "execute if score #val elec matches 1..8 run function elec:ui/cfg_net",
   "execute if score #val elec matches 11..18 run function elec:ui/cfg_ch",
   "execute if score #val elec matches 30..38 run function elec:ui/cfg_tr",
   "execute if score #val elec matches 60..68 run function elec:ui/cfg_src",
   [f"execute if score #val elec matches {101 + i} if entity @s[tag=elec.coffret] run function elec:ui/cfg_set {{s:cal,v:{a}}}" for i, a in enumerate(CAL_COF)],
   [f"execute if score #val elec matches {121 + i} if entity @s[tag=elec.coffret] run function elec:ui/cfg_set {{s:crb,v:{i + 1}}}" for i in range(3)],
   [f"execute if score #val elec matches {131 + i} if entity @s[tag=elec.coffret] run function elec:ui/cfg_set {{s:icu,v:{v}}}" for i, v in enumerate(ICU_COF)],
   [f"execute if score #val elec matches {141 + i} if entity @s[tag=elec.cof] run function elec:ui/cfg_set {{s:ddr,v:{v}}}" for i, v in enumerate(DDR)],
   [f"execute if score #val elec matches {151 + i} if entity @s[tag=elec.transfo] run function elec:ui/cfg_set {{s:kva,v:{k}}}" for i, k in enumerate(KVA)],
   [f"execute if score #val elec matches {161 + i} if entity @s[tag=elec.transfo] run function elec:ui/cfg_set {{s:slt,v:{i + 1}}}" for i in range(4)],
   [f"execute if score #val elec matches {171 + i} if entity @s[tag=elec.tgbt] run function elec:ui/cfg_set {{s:cal,v:{a}}}" for i, a in enumerate(CAL_TG)],
   [f"execute if score #val elec matches {181 + i} if entity @s[tag=elec.tgbt] run function elec:ui/cfg_set {{s:ir,v:{r}}}" for i, r in enumerate(IR_TG)],
   [f"execute if score #val elec matches {191 + i} if entity @s[tag=elec.tgbt] run function elec:ui/cfg_set {{s:icu,v:{v}}}" for i, v in enumerate(ICU_TG)],
   "execute if entity @s[tag=elec.transfo] run function elec:grid/tr_z",
   "execute if entity @s[tag=elec.cof] run function elec:cof/marks",
   "function elec:grid/vis_any")
fn("ui/cfg_set", "$scoreboard players set @s elec.$(s) $(v)", "$data modify entity @s data.$(s) set value $(v)")
fn("ui/cfg_tr",
   "scoreboard players operation @s elec.tr = #val elec",
   "scoreboard players remove @s elec.tr 30",
   "execute store result entity @s data.tr int 1 run scoreboard players get @s elec.tr")
fn("grid/vis_any",
   "execute if entity @s[tag=elec.cof] run function elec:cof/vis",
   "execute if entity @s[tag=elec.transfo] run function elec:grid/tr_vis",
   "execute if entity @s[tag=elec.source] run function elec:grid/src_vis",
   "execute if entity @s[tag=elec.cpi] run function elec:cpi/vis")

# ---- every 10 ticks: insulation scan, then the displays
fn("grid/slow",
   "function elec:flt/reset",
   "execute as @e[type=minecraft:marker,tag=elec.cpi] run function elec:cpi/pub with entity @s data",
   "execute as @e[type=minecraft:marker,tag=elec.comp,tag=!elec.v24] at @s run function elec:grid/water",
   "execute as @e[type=minecraft:marker,tag=elec.comp,scores={elec.flt=1}] at @s run function elec:flt/dev",
   "execute as @e[type=minecraft:marker,tag=elec.cof] at @s run function elec:cof/vis",
   "execute as @e[type=minecraft:marker,tag=elec.transfo] at @s run function elec:grid/tr_vis",
   "execute as @e[type=minecraft:marker,tag=elec.source] at @s run function elec:grid/src_vis",
   "execute as @e[type=minecraft:marker,tag=elec.cpi] at @s run function elec:cpi/vis",
   "execute as @e[type=minecraft:marker,tag=elec.transfo,scores={elec.st=1}] at @s if entity @a[distance=..4] run function elec:grid/dma",
   "execute as @e[type=minecraft:marker,tag=elec.source,scores={elec.st=1}] at @s if entity @a[distance=..5] run function elec:grid/dma")
