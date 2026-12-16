# =====================================================================  TGBT -> SUB-DISTRIBUTION BOARDS (TD)
# Executed by gen_dp.py after hta.py.
#
# A board (coffret, armoire or TGBT) can be fed by the board of another network instead of a transformer
# (installation diagram, sch.py: score elec.up = number of the upstream network, 0 = transformer).
#  * power: the board is live when the upstream network is live (upstream breaker closed and fed);
#    boards are published in passes, so a chain TGBT -> TD -> sub-TD works (3 levels below a transformer).
#  * load: a TD adds the load of its network to the upstream network instead of the transformer, so the TGBT
#    carries the sum of its TDs; protections run from the deepest level up, so an overload or a short circuit
#    on a TD trips the TD only (selectivity), and the TGBT clears it only if the TD breaker is destroyed.
#  * short-circuit current: impedance up to the upstream board (score elec.zb, published on the bus) plus the
#    cable from the upstream board; earthing system and transformer inherited from the upstream network.
# A board does not need a PLC: when placed, it takes the network of the nearest PLC only if no other board feeds
# it yet, otherwise a free network number.

assert NNET == 16      # "elec.up matches 1..16" below
TD_OBJ = ["elec.up", "elec.lvl", "elec.zb"]
F["data/elec/function/grid/init.mcfunction"] += "".join(f"scoreboard objectives add {o} dummy\n" for o in TD_OBJ)
TDSEL = "@e[type=minecraft:marker,tag=elec.cof"
UD = "execute store result storage elec:scr ud.un int 1 run scoreboard players get @s elec.up"
LVL = 3            # deepest level below a transformer-fed board


def fpatch(path, old, new):
    key = f"data/elec/function/{path}.mcfunction"
    assert F[key].count(old) == 1, (path, old[:70], F[key].count(old))
    F[key] = F[key].replace(old, new)


# ---------------------------------------------------------------- tick: publication then protection, by level
fpatch("tick", f"execute as {TDSEL}] at @s run function elec:grid/cof_pub", "function elec:grid/pub_all")
fpatch("tick", f"execute as {TDSEL}] at @s run function elec:grid/cof_prot", "function elec:grid/prot_all")
fn("grid/pub_all",
   "scoreboard players set #ntd elec 0",
   f"execute as {TDSEL}] at @s run function elec:grid/cof_pub",
   ["execute if score #ntd elec matches 1.. run function elec:td/pass"] * LVL)
fn("td/pass", f"execute as {TDSEL},scores={{elec.up=1..16}}] at @s run function elec:td/pub")
fn("grid/prot_all",
   "execute if score #ntd elec matches 1.. run function elec:td/prot",
   f"execute as {TDSEL}] unless score @s elec.lvl matches 1.. at @s run function elec:grid/cof_prot")
fn("td/prot",
   f"execute as {TDSEL},scores={{elec.lvl={LVL}..}}] at @s run function elec:grid/cof_prot",
   [f"execute as {TDSEL},scores={{elec.lvl={k}}}] at @s run function elec:grid/cof_prot" for k in range(LVL - 1, 0, -1)])

# boards fed by a transformer (level 0); the others wait for the passes (level -1 until they are fed)
fn("grid/cof_pub",
   "execute unless data entity @s data{v:3} run function elec:grid/migrate",
   "execute if score @s elec.up matches 1..16 run scoreboard players add #ntd elec 1",
   "execute if score @s elec.up matches 1..16 run return run scoreboard players set @s elec.lvl -1",
   "scoreboard players set @s elec.lvl 0",
   "function elec:td/upw_t with entity @s data",
   "execute if entity @s[tag=elec.armoire] run function elec:arm/pub with entity @s data",
   "execute unless score @s elec.st matches 1 run return 0",
   "function elec:cof/pub with entity @s data")
fn("td/upw_t", "$execute store result score #tdw elec run scoreboard players get t$(tr) elec.pw")
F["data/elec/function/cof/pub.mcfunction"] += ("$scoreboard players set n$(net) elec.lvl 0\n"
                                               "$scoreboard players operation n$(net) elec.zb = @s elec.zb\n")
fpatch("arm/pub", "$execute if score @s elec.st matches 1 if score t$(tr) elec.pw matches 1 run scoreboard players set #fp elec 1",
       "execute if score @s elec.st matches 1 if score #tdw elec matches 1 run scoreboard players set #fp elec 1")
# board fed by another network (as the board)
fn("td/pub", UD, "function elec:td/pub2 with storage elec:scr ud")
fn("td/pub2",
   "$execute store result score #tdw elec run scoreboard players get n$(un) elec.pw",
   "$execute if score #tdw elec matches 1 store result score #tdt elec run scoreboard players get n$(un) elec.tr",
   "$execute if score #tdw elec matches 1 store result score #tdl elec run scoreboard players get n$(un) elec.lvl",
   # transformer and earthing system of the upstream network
   "execute if score #tdw elec matches 1 unless score @s elec.tr = #tdt elec run function elec:td/settr",
   "execute if entity @s[tag=elec.armoire] run function elec:arm/pub with entity @s data",
   "execute unless score @s elec.st matches 1 run return 0",
   "execute unless score #tdw elec matches 1 run return 0",
   "scoreboard players operation @s elec.lvl = #tdl elec",
   "scoreboard players add @s elec.lvl 1",
   "function elec:td/pub3 with entity @s data")
fn("td/settr",
   "scoreboard players operation @s elec.tr = #tdt elec",
   "execute store result entity @s data.tr int 1 run scoreboard players get #tdt elec",
   "scoreboard players set @s elec.irx 0")
fn("td/pub3",
   "$scoreboard players set n$(net) elec.pw 1",
   "$scoreboard players set n$(net) elec.tr $(tr)",
   "$scoreboard players operation n$(net) elec.slt = t$(tr) elec.slt",
   "$scoreboard players operation n$(net) elec.lvl = @s elec.lvl",
   "$scoreboard players operation n$(net) elec.zb = @s elec.zb")

# ---------------------------------------------------------------- protection: upstream voltage, load passed upstream
fn("td/up_n", UD, "function elec:td/up_n2 with storage elec:scr ud")
fn("td/up_n2", "$execute store result score #up elec run scoreboard players get n$(un) elec.pw")
fpatch("grid/cof_load", "$execute store result score #up elec run scoreboard players get t$(tr) elec.pw\n",
       "$execute store result score #up elec run scoreboard players get t$(tr) elec.pw\n"
       "execute if score @s elec.up matches 1..16 run function elec:td/up_n\n")
fpatch("grid/cof_prot", "execute if score @s elec.tr matches 1.. run function elec:grid/tr_addload with entity @s data",
       "execute if score @s elec.up matches 1..16 run return run function elec:td/addup\n"
       "execute if score @s elec.tr matches 1.. run function elec:grid/tr_addload with entity @s data")
fn("td/addup", UD, "function elec:td/addup2 with storage elec:scr ud")
fn("td/addup2",
   [f"$scoreboard players operation n$(un) elec.l{k} += #w{k} elec" for k in (1, 2, 3)],
   "$scoreboard players operation n$(un) elec.load += #w elec")

# ---------------------------------------------------------------- short-circuit current at a TD
fpatch("cof/calc", "function elec:cof/calc_up with entity @s data\n",
       "execute unless score @s elec.up matches 1..16 run function elec:cof/calc_up with entity @s data\n"
       "execute if score @s elec.up matches 1..16 run function elec:td/calc_up\n")
fpatch("cof/calc", "scoreboard players operation @s elec.icc /= #den elec\n",
       "scoreboard players operation @s elec.icc /= #den elec\n"
       "scoreboard players operation @s elec.zb = #den elec\n")
fn("td/calc_up",
   "scoreboard players set #z elec 0",
   UD, "function elec:td/calc_up2 with storage elec:scr ud",
   # upstream board not computed yet: from the transformer
   "execute unless score #z elec matches 1.. run function elec:cof/calc_up with entity @s data")
fn("td/calc_up2",
   "$execute if score n$(un) elec.zb matches 1.. run scoreboard players operation #z elec = n$(un) elec.zb",
   "$execute if score n$(un) elec.slt matches 1.. run scoreboard players operation @s elec.slt = n$(un) elec.slt",
   f"$execute as {TDSEL},scores={{elec.net=$(un)}},sort=nearest,limit=1] run function elec:cof/pos_tr")

# ---------------------------------------------------------------- TD breaker destroyed: the upstream board clears the fault
fpatch("grid/cof_fail", "execute if score @s elec.tr matches 1.. run function elec:grid/cof_up_trip with entity @s data",
       "execute if score @s elec.up matches 1..16 run function elec:td/up_trip\n"
       "execute unless score @s elec.up matches 1..16 if score @s elec.tr matches 1.. run function elec:grid/cof_up_trip with entity @s data")
fpatch("grid/cof_fail", "execute if score @s elec.tr matches 0 run tellraw",
       "execute unless score @s elec.up matches 1..16 if score @s elec.tr matches 0 run tellraw")
fn("td/up_trip",
   "scoreboard players operation #tdn elec = @s elec.net",
   UD, "function elec:td/up_trip2 with storage elec:scr ud")
fn("td/up_trip2", f"$execute as {TDSEL},scores={{elec.net=$(un),elec.st=1}}] at @s run function elec:td/trip_up")
fn("td/trip_up",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 3",
   "function elec:cof/clear",
   "function elec:cof/vis",
   "execute if entity @s[tag=elec.tgbt] run " + snd("tgbt.trip", 1.2),
   "execute unless entity @s[tag=elec.tgbt] run " + snd("disj.trip"),
   tell("@a[distance=..48]", tc("⚡ Le disjoncteur amont du réseau n°", "gold"), sc("@s", "elec.net"),
        tc(" a coupé le défaut à la place du disjoncteur détruit du réseau n°", "gold"), sc("#tdn"),
        tc(" : tout ce qu'il alimente est hors tension.", "gold")))

# ---------------------------------------------------------------- displays
_k = "data/elec/function/grid/cof_up.mcfunction"
_old_msg = next(l for l in F[_k].splitlines() if "if score #up elec matches 0" in l)
fpatch("grid/cof_up", "$execute store result score #up elec run scoreboard players get t$(tr) elec.pw\n",
       "$execute store result score #up elec run scoreboard players get t$(tr) elec.pw\n"
       "execute if score @s elec.up matches 1..16 run function elec:td/up_n\n")
fpatch("grid/cof_up", _old_msg + "\n",
       _old_msg.replace("if score #up elec matches 0", "if score #up elec matches 0 unless score @s elec.up matches 1..16") + "\n"
       "execute if score #up elec matches 0 if score @s elec.up matches 1..16 run " + app("\n⚠ Pas de tension amont (TGBT)", "gold", store="st") + "\n")
# header of the screen: "Q1 · réseau n°2 ← TGBT n°1"
_k = "data/elec/function/cof/stat.mcfunction"
_l = F[_k].splitlines()
_j = next(i for i, l in enumerate(_l) if "EN SERVICE" in l)
_l.insert(_j, "execute if score @s elec.up matches 1..16 run function elec:td/hdr")
F[_k] = "\n".join(_l) + "\n"
fn("td/hdr",
   "execute store result storage elec:scr ud.un int 1 run scoreboard players get @s elec.up",
   "execute store result storage elec:scr ud.net int 1 run scoreboard players get @s elec.net",
   'data modify storage elec:scr ud.uk set value "tableau"',
   "function elec:td/hdr_k with storage elec:scr ud",
   "execute if entity @s[tag=elec.coffret] run function elec:td/hdr_mod with storage elec:scr ud",
   "execute if entity @s[tag=elec.tgbt] run function elec:td/hdr_tg with storage elec:scr ud",
   "execute if entity @s[tag=elec.armoire] run function elec:td/hdr_arm with storage elec:scr ud")
fn("td/hdr_k", '$execute if entity @e[type=minecraft:marker,tag=elec.tgbt,scores={elec.net=$(un)}] run data modify storage elec:scr ud.uk set value "TGBT"')
fn("td/hdr_mod", '$data modify storage elec:scr st set value [{text:"Q1 · réseau n°$(net) ← $(uk) n°$(un)\\n",color:"white"}]')
fn("td/hdr_tg", '$data modify storage elec:scr st set value [{text:"Q0 · TGBT · réseau n°$(net) ← $(uk) n°$(un)\\n",color:"white"}]')
fn("td/hdr_arm", '$data modify storage elec:scr st set value [{text:"Q0 · armoire · réseau n°$(net) ← $(uk) n°$(un)\\n",color:"white"}]')

# ---------------------------------------------------------------- settings (screwdriver)
fpatch("ui/cfg_apply2", "execute if score #val elec matches 30..38 run function elec:ui/cfg_tr\n",
       "execute if score #val elec matches 30..38 run function elec:ui/cfg_tr\n"
       "execute if score #val elec matches 501..508 if entity @s[tag=elec.cof] run function elec:ui/cfg_up\n")
F["data/elec/function/ui/cfg_tr.mcfunction"] += "scoreboard players set @s elec.up 0\nscoreboard players set @s elec.irx 0\n"
fn("ui/cfg_up",
   "scoreboard players operation @s elec.up = #val elec",
   "scoreboard players remove @s elec.up 500",
   "execute if score @s elec.up = @s elec.net run scoreboard players set #upself elec 1",
   "execute if score @s elec.up = @s elec.net run scoreboard players set @s elec.up 0",
   "scoreboard players set @s elec.irx 0")
F["data/elec/function/ui/cfg_net.mcfunction"] += (
    f"execute if entity @s[tag=elec.cof] as {TDSEL}] if score @s elec.net = #n elec run scoreboard players add #dup elec 1\n"
    "execute if entity @s[tag=elec.cof] if score @s elec.up = @s elec.net run scoreboard players set @s elec.up 0\n")
fpatch("ui/t_cfg", "scoreboard players set #dup elec 0\n", "scoreboard players set #dup elec 0\nscoreboard players set #upself elec 0\n")
fpatch("ui/t_cfg", "execute if score #val elec matches 101..199 run scoreboard players set #reopen elec 1\n",
       "execute if score #val elec matches 101..199 run scoreboard players set #reopen elec 1\n"
       "execute if score #val elec matches 501..508 run scoreboard players set #reopen elec 1\n")
fpatch("ui/t_cfg", "execute if score #reopen elec matches 1 run return run function elec:ui/cfg_open",
       "execute if score #upself elec matches 1 run " + tell("@s", tc("Un tableau ne peut pas s'alimenter lui-même : ", "red"),
                                                            tc("choisissez le TGBT d'un autre réseau.", "gray")) + "\n"
       "execute if score #reopen elec matches 1 run return run function elec:ui/cfg_open")

# ---------------------------------------------------------------- placement: network number and upstream
fpatch("place/setup", "execute if entity @s[tag=elec.api] run function elec:place/free_net\n",
       "execute if entity @s[tag=elec.api] run function elec:place/free_net\n"
       "execute if entity @s[tag=elec.cof] run function elec:place/free_cof\n")
APIS = "@e[type=minecraft:marker,tag=elec.api,tag=!elec.new"
COFS = "@e[type=minecraft:marker,tag=elec.cof,tag=!elec.new"
fn("place/free_cof",
   "scoreboard players set #tdp elec 0",
   # the network of the nearest PLC, if no board feeds it yet (a TGBT does not take it)
   f"execute unless entity @s[tag=elec.tgbt] as {APIS},sort=nearest,limit=1,distance=..48] run scoreboard players operation #tdp elec = @s elec.net",
   "scoreboard players set #n elec 0",
   [f"execute if score #tdp elec matches {i} unless entity {COFS},scores={{elec.net={i}}}] run scoreboard players set #n elec {i}" for i in NETS],
   # otherwise a network with no board and no PLC, then a network with no board
   [f"execute if score #n elec matches 0 unless entity {COFS},scores={{elec.net={i}}}] unless entity {APIS},scores={{elec.net={i}}}] run scoreboard players set #n elec {i}" for i in NETS],
   [f"execute if score #n elec matches 0 unless entity {COFS},scores={{elec.net={i}}}] run scoreboard players set #n elec {i}" for i in NETS],
   "execute if score #n elec matches 0 run scoreboard players operation #n elec = #tdp elec",
   "execute if score #n elec matches 0 run scoreboard players set #n elec 1")
F["data/elec/function/place/link_tr.mcfunction"] += (
    "scoreboard players set @s elec.up 0\n"
    "execute if entity @s[tag=elec.cof] unless entity @s[tag=elec.tgbt] run function elec:place/link_tg\n")
fn("place/link_tg",
   "scoreboard players set #tdu elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.tgbt,tag=!elec.new,sort=nearest,limit=1,distance=..48] run function elec:place/link_tg2",
   "execute if score #tdu elec matches 0 run return 0",
   "execute if score #tdu elec = @s elec.net run return 0",
   "scoreboard players operation @s elec.up = #tdu elec",
   "scoreboard players operation @s elec.tr = #tdt elec",
   "execute store result entity @s data.tr int 1 run scoreboard players get #tdt elec")
fn("place/link_tg2", "scoreboard players operation #tdu elec = @s elec.net", "scoreboard players operation #tdt elec = @s elec.tr")
F["data/elec/function/place/setup.mcfunction"] += (
    "execute if entity @s[tag=elec.cof] if score @s elec.up matches 1..16 run scoreboard players operation #tdu elec = @s elec.up\n"
    "execute if entity @s[tag=elec.cof] if score @s elec.up matches 1..16 as @a[tag=elec.placer] run " +
    tell("@s", tc("↳ Alimenté par le TGBT du réseau n°", "yellow"), sc("#tdu"),
         tc(" : fermez le TGBT puis ce disjoncteur. Outil Schéma : changer d'amont.", "gray")) + "\n")

# ---------------------------------------------------------------- notice
_i = NOTICE.index(next(p for p in NOTICE if p.startswith("§lRéseau HTB/HTA/BT")))
NOTICE[_i] = ("§lRéseau HTB/HTA/BT§r\nPoste source 63/20 kV\n→ transfo HTA/BT 20 kV/400 V\n→ TGBT → coffrets (TD)\n→ charges, automates.\n\n"
              "Outil Schéma : branchez chaque appareil sur son amont (PS, TR, TGBT).")
_i = NOTICE.index(next(p for p in NOTICE if p.startswith("§lSans automate")))
NOTICE[_i + 1:_i + 1] = ["§lTGBT et coffrets§r\nSchéma : sélectionnez le coffret, ⚡ Brancher, puis cliquez le TGBT.\nLe coffret est alimenté par ce TGBT, qui porte sa charge.\n"
                         "Une surcharge ne coupe que le coffret : sélectivité.\nUn coffret n'a pas besoin d'automate."]
js("data/elec/loot_table/item/notice.json", {"pools": [{"rolls": 1, "entries": [
    {"type": "minecraft:item", "name": "minecraft:written_book", "modifier": [
        {"type": "minecraft:set_components", "components": {"minecraft:written_book_content": {
            "title": "Notice électricien", "author": "Électricien Réaliste", "pages": NOTICE}}}]}]}]})
