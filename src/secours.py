# =====================================================================  HOSPITAL BACKUP POWER (1.7)
# Executed by gen_dp.py after htb.py.
#
# The emergency supply of a hospital (NF C 15-211: the generating set takes the load within 15 s, the UPS bridges
# the gap of the critical boards). Three devices, generic designs (no brand):
#   * generating set "ge" n°N (N = the transformer it backs up, 1..8): diesel, 100 / 250 / 500 kVA, AUTO or MANU.
#     States (elec.st): 0 stopped, 1 running (400 V 50 Hz, ready to take the load), 2 starting (cranking, run-up:
#     7 s), 3 cooling down unloaded (30 s, then stops), 4 fault (elec.cause: 1 overload, 2 out of fuel,
#     3 overcurrent, 4 emergency stop). Fuel 0..GE_FUEL (20 min at full load, 3 h 30 unloaded).
#     g<N> elec.pw = 1 while it runs (st 1), published every tick before the transfer switch.
#   * automatic transfer switch "ais" n°N: switches the boards of transformer N between I (Normal = the transformer),
#     0 and II (Standby = the generating set N). Position in elec.st (1 = I, 0, 2 = II), mirrored on a<N> elec.pos;
#     the generating set start request on a<N> elec.req. AUTO sequence (elec.sig):
#       0 on Normal -> 1 loss of Normal confirmed for 1 s -> 2 start request, waiting for the generating set ->
#       3 dead time 0.5 s on 0 -> 4 on Standby -> 5 Normal back, stable for 10 s -> 6 dead time on 0 -> 0 (the
#       request drops: the generating set cools down 30 s then stops).
#     Test (elec.tst): the loss of Normal is simulated. MANU: right-click towards II, sneak + right-click towards I.
#     Applied right after the transformers publish their LV voltage: on 0, t<N> is dead; on II, t<N> = g<N>. The
#     transformer does not heat (its load is carried by the generating set, which measures it after tr_prot).
#   * UPS "asi" on the board n°M (elec.net = M): between the supply of board M and the board. When the supply of
#     the board is lost and the board is closed, it keeps network M live on its battery (BAT_MAX: 10 min at full
#     load, longer below) and beeps; the TD boards below are published again. Back to mains: it recharges.
#     elec.sig: 0 off, 1 mains (double conversion), 2 on battery, 3 battery exhausted, 4 stopped on overload; it
#     restarts when the mains comes back. elec.sn = supply of the board present, elec.ss = 0 no board, 1 board open,
#     2 board closed.
from geom import SEC_DEV, FOOT, HIT_H, ais_hdl, GE_STACK

# the generating set is 3 blocks long and its display stands 2.4 blocks high: parts looked up farther
SR_ = "..3.5"
TSELS = TSEL.replace("distance=..2]", f"distance={SR_}]")
BSELS = BSEL.replace("distance=..2]", f"distance={SR_}]")
assert TSELS != TSEL and BSELS != BSEL
GE_KVA = (100, 250, 500)
ASI_KVA = (10, 20, 40, 80, 120, 200)
GE_FUEL = 1000000               # consumption per tick: 4 + 0.38 x load % (42 at full load)
BAT_MAX = 1200000               # drain per tick: load % (3 at least): 12000 ticks = 10 min at full load
T_CONF, T_DEAD, T_RET = 20, 10, 200
T_READY, T_COOL = 140, 600
SEC_OBJ = ["elec.req", "elec.pos", "elec.fuel", "elec.hrs", "elec.bat", "elec.tst", "elec.sn", "elec.ss"]
F["data/elec/function/grid/init.mcfunction"] += "".join(f"scoreboard objectives add {o} dummy\n" for o in SEC_OBJ) + \
    "".join(f"scoreboard players set #{c} elec {c}\n" for c in (38, 60, 80, 1443, 7200, 10000, 12000, 72000, 100000))
NEAR32 = "@a[distance=..32]"
GE = "@e[type=minecraft:marker,tag=elec.ge"


def mtxt(text, color, **kw):
    """macro line: append a text with $(...) to the display being built"""
    return "$data modify storage elec:scr st append value " + tc(text, color, **kw)


def sneak_flag():
    return ["scoreboard players set #sn elec 0", f"execute as {ACTOR} if predicate {SNEAK} run scoreboard players set #sn elec 1"]


# ---------------------------------------------------------------- every tick, before the boards publish
fn("sec/tick",
   [f"scoreboard players set g{n} elec.pw 0" for n in R8],
   [f"scoreboard players set a{n} elec.pos 1" for n in R8],
   f"execute as {GE}] at @s run function elec:sec/ge_tick with entity @s data",
   "execute as @e[type=minecraft:marker,tag=elec.ais] at @s run function elec:sec/ais_tick with entity @s data")
fpatch("tick", "function elec:grid/pub_all", "function elec:sec/tick\nfunction elec:grid/pub_all")
# after the protections: load of the generating sets, fuel, battery of the UPS
fn("sec/after",
   "scoreboard players operation #m80 elec = #tick elec",
   "scoreboard players operation #m80 elec %= #80 elec",
   f"execute as {GE},scores={{elec.st=1..3}}] at @s run function elec:sec/ge_run with entity @s data",
   "execute as @e[type=minecraft:marker,tag=elec.asi] at @s run function elec:sec/ups_run with entity @s data")
fpatch("tick", "execute as @e[type=minecraft:marker,tag=elec.dm] at @s run function elec:hta/dm_prot with entity @s data",
       "execute as @e[type=minecraft:marker,tag=elec.dm] at @s run function elec:hta/dm_prot with entity @s data\nfunction elec:sec/after")
# a transformer whose boards are on the generating set carries no load
fpatch("grid/tr_prot", "execute unless score @s elec.st matches 1 run return run function elec:grid/cool",
       "execute unless score @s elec.st matches 1 run return run function elec:grid/cool\n"
       "scoreboard players set #ap elec 0\n"
       "function elec:sec/tr_pos with entity @s data\n"
       "execute if score #ap elec matches 2 run scoreboard players set @s elec.pct 0\n"
       "execute if score #ap elec matches 2 run return run function elec:grid/cool")
fn("sec/tr_pos", "$execute if score a$(net) elec.pos matches 2 run scoreboard players set #ap elec 2")

# ---------------------------------------------------------------- generating set
fn("sec/ge_tick",
   "scoreboard players set #dem elec 0",
   "$execute if score @s elec.mo matches 1 if score a$(net) elec.req matches 1 run scoreboard players set #dem elec 1",
   "execute if score @s elec.mo matches 0 if score @s elec.sig matches 1 run scoreboard players set #dem elec 1",
   "execute if score @s elec.lock matches 1.. run scoreboard players set #dem elec 0",
   "execute if score @s elec.st matches 0 if score #dem elec matches 1 run function elec:sec/ge_start",
   "execute if score @s elec.st matches 2 run function elec:sec/ge_crank",
   "execute if score @s elec.st matches 1 if score #dem elec matches 0 run function elec:sec/ge_cool0",
   "execute if score @s elec.st matches 3 run function elec:sec/ge_cooling",
   "$execute if score @s elec.st matches 1 run scoreboard players set g$(net) elec.pw 1",
   "execute if score @s elec.st matches 1..3 run function elec:sec/ge_fx")
fn("sec/ge_start",
   "execute if score @s elec.fuel matches ..0 run return run function elec:sec/ge_flt {c:2}",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.tmr 0",
   snd("ge.demarrage", 1.6, 1, NEAR32),
   "function elec:sec/ge_vis")
fn("sec/ge_crank",
   "execute if score #dem elec matches 0 run return run function elec:sec/ge_stop",
   "scoreboard players add @s elec.tmr 1",
   "execute if score @s elec.tmr matches 16..30 run function elec:sec/ge_puff",
   f"execute if score @s elec.tmr matches {T_READY}.. run function elec:sec/ge_ready")
# first firings: black puffs at the exhaust
fn("sec/ge_puff", "execute rotated as @s positioned ^%s ^%s ^%s run particle minecraft:large_smoke ~ ~ ~ 0.05 0.1 0.05 0.02 3" % GE_STACK)
fn("sec/ge_ready",
   "scoreboard players set @s elec.st 1",
   "scoreboard players set @s elec.tmr 0",
   "function elec:sec/ge_vis")
fn("sec/ge_cool0",
   "scoreboard players set @s elec.st 3",
   "scoreboard players set @s elec.tmr 0",
   "function elec:sec/ge_vis")
fn("sec/ge_cooling",
   "execute if score #dem elec matches 1 run return run function elec:sec/ge_ready",
   "scoreboard players add @s elec.tmr 1",
   f"execute if score @s elec.tmr matches {T_COOL}.. run function elec:sec/ge_stop")
fn("sec/ge_stop",
   "scoreboard players set @s elec.st 0",
   "scoreboard players set @s elec.tmr 0",
   "scoreboard players set @s elec.pct 0",
   snd("ge.arret", 1.4, 1, NEAR32),
   "function elec:sec/ge_vis")
# exhaust smoke (darker under load) and the running sound, replayed every 2 s
fn("sec/ge_fx",
   "execute if score #m4 elec matches 0 rotated as @s positioned ^%s ^%s ^%s run particle minecraft:smoke ~ ~ ~ 0.03 0.06 0.03 0.01 2" % GE_STACK,
   "execute if score #m4 elec matches 2 if score @s elec.pct matches 70.. rotated as @s positioned ^%s ^%s ^%s run particle minecraft:large_smoke ~ ~ ~ 0.03 0.06 0.03 0.01 1" % GE_STACK,
   "execute if score #m40 elec matches 0 unless score @s elec.st matches 2 run " + snd("ge.marche", 1.6, 1, NEAR32),
   "execute if score #m40 elec matches 0 if score @s elec.st matches 2 if score @s elec.tmr matches 50.. run " + snd("ge.marche", 1.6, 1, NEAR32))
GE_CAUSE = {1: "surcharge (plus de 110 % de sa puissance)", 2: "réservoir de gazole vide",
            3: "surintensité (court-circuit en aval)", 4: "arrêt d'urgence"}
fn("sec/ge_flt",
   "$scoreboard players set @s elec.cause $(c)",
   "scoreboard players set @s elec.st 4",
   "scoreboard players set @s elec.tmr 0",
   "scoreboard players set @s elec.heat 0",
   "scoreboard players set @s elec.pct 0",
   "scoreboard players set @s elec.sig 0",
   snd("ge.arret", 1.4, 1, NEAR32),
   snd("cpi.alarme", 1.5, 0.8, NEAR32),
   [f"execute if score @s elec.cause matches {c} run " + tell("@a[distance=..48]", tc("⚡ Groupe électrogène n°", "gold"), sc("@s", "elec.net"),
                                                              tc(" en défaut : ", "gold"), tc(t, "red"), tc(". Clic droit pour acquitter.", "gray"))
    for c, t in GE_CAUSE.items()],
   "function elec:sec/ge_vis")
# load, fuel, overload (as a running set, macro: its data)
fn("sec/ge_run",
   "scoreboard players add @s elec.hrs 1",
   "scoreboard players set #pct elec 0",
   "$execute if score @s elec.st matches 1 if score a$(net) elec.pos matches 2 run function elec:sec/ge_load with entity @s data",
   "scoreboard players operation @s elec.pct = #pct elec",
   "scoreboard players operation #f elec = #pct elec",
   "scoreboard players operation #f elec *= #38 elec",
   "scoreboard players operation #f elec /= #100 elec",
   "scoreboard players add #f elec 4",
   "scoreboard players operation @s elec.fuel -= #f elec",
   "execute if score @s elec.fuel matches ..0 run scoreboard players set @s elec.fuel 0",
   "execute if score @s elec.fuel matches 0 run return run function elec:sec/ge_flt {c:2}",
   "execute if score #pct elec matches 300.. run return run function elec:sec/ge_flt {c:3}",
   "execute if score #pct elec matches 111.. run scoreboard players operation @s elec.heat += #pct elec",
   "execute if score #pct elec matches 111.. run scoreboard players remove @s elec.heat 100",
   "execute if score #pct elec matches ..110 run function elec:grid/cool",
   "execute if score @s elec.heat matches 2000.. run return run function elec:sec/ge_flt {c:1}")
fn("sec/ge_load",
   "function elec:grid/tr_load with entity @s data",
   "scoreboard players operation #den elec = @s elec.kva",
   "scoreboard players operation #den elec *= #10 elec",
   "execute if score #den elec matches ..0 run scoreboard players set #den elec 2500",
   "scoreboard players operation #pct elec = #wm elec",
   "scoreboard players operation #pct elec /= #den elec")

# values of a generating set -> storage elec:scr v: net, kva, pct, kw, fuel %, hours (h, tenths), current
fn("sec/ge_vals",
   "data modify storage elec:scr v set value {}",
   *[f"execute store result storage elec:scr v.{k} int 1 run scoreboard players get @s elec.{o}" for k, o in (("net", "net"), ("kva", "kva"), ("pct", "pct"))],
   "scoreboard players operation #x elec = @s elec.pct",
   "scoreboard players operation #x elec *= @s elec.kva",
   "scoreboard players operation #x elec *= #8 elec",
   "scoreboard players operation #x elec /= #1000 elec",
   "execute store result storage elec:scr v.kw int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.pct",
   "scoreboard players operation #x elec *= @s elec.kva",
   "scoreboard players operation #x elec *= #1443 elec",
   "scoreboard players operation #x elec /= #100000 elec",
   "execute store result storage elec:scr v.amp int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.fuel",
   "scoreboard players operation #x elec /= #10000 elec",
   "execute store result storage elec:scr v.fu int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.hrs",
   "scoreboard players operation #x elec /= #72000 elec",
   "execute store result storage elec:scr v.hu int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.hrs",
   "scoreboard players operation #x elec /= #7200 elec",
   "scoreboard players operation #x elec %= #10 elec",
   "execute store result storage elec:scr v.hx int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.tmr",
   f"scoreboard players remove #x elec {T_READY}",
   "scoreboard players operation #x elec *= #-1 elec",
   "scoreboard players add #x elec 19",
   "scoreboard players operation #x elec /= #20 elec",
   "execute store result storage elec:scr v.cd int 1 run scoreboard players get #x elec")
F["data/elec/function/grid/init.mcfunction"] += "scoreboard players set #8 elec 8\nscoreboard players set #20 elec 20\nscoreboard players set #-1 elec -1\n"
GE_HDR = '$data modify storage elec:scr st set value [{text:"GROUPE ÉLECTROGÈNE · TR n°$(net) · $(kva) kVA\\n",color:"white"}]'
LOCKED = "execute if score @s elec.lock matches 1.. run " + S_("\n⚠ CONSIGNÉ", "yellow", bold=True)


LCD_G, LCD_D = "#70FF80", "#A0D0A0"
fn("sec/ge_vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "function elec:sec/ge_vals",
   "function elec:sec/ge_hdr with storage elec:scr v",
   "execute if score @s elec.st matches 0 if score @s elec.mo matches 1 run " + S_("○ Arrêt · AUTO : démarre à la demande de l'inverseur", "green"),
   "execute if score @s elec.st matches 0 if score @s elec.mo matches 0 run " + S_("○ Arrêt · MANU : clic droit pour démarrer", "green"),
   "execute if score @s elec.st matches 2 run function elec:sec/ge_v2 with storage elec:scr v",
   "execute if score @s elec.st matches 1 run function elec:sec/ge_v1 with storage elec:scr v",
   "execute if score @s elec.st matches 3 run " + S_("⏱ Refroidissement à vide (30 s) avant l'arrêt", "gold"),
   [f"execute if score @s elec.st matches 4 if score @s elec.cause matches {c} run " + S_(f"⚡ DÉFAUT : {t}", "red") for c, t in GE_CAUSE.items()],
   "execute if score @s elec.st matches 4 run " + S_("\nClic droit : acquitter le défaut", "gray"),
   "function elec:sec/ge_v3 with storage elec:scr v",
   LOCKED,
   f"execute as @e[type=minecraft:text_display,tag=elec.stat,distance={SR_}] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st",
   f"execute if score @s elec.st matches 1 {BSELS.format(tag='lens')} {lit('lime_concrete', True)}",
   f"execute if score @s elec.st matches 2..3 {BSELS.format(tag='lens')} {lit('orange_concrete', True)}",
   f"execute if score @s elec.st matches 4 {BSELS.format(tag='lens')} {lit('red_concrete', True)}",
   f"execute if score @s elec.st matches 0 {BSELS.format(tag='lens')} {lit('gray_concrete', False)}",
   "data modify storage elec:scr v.mo set value \"AUTO\"",
   "execute if score @s elec.mo matches 0 run data modify storage elec:scr v.mo set value \"MANU\"",
   "function elec:sec/ge_lcd with storage elec:scr v")
fn("sec/ge_hdr", GE_HDR)
fn("sec/ge_v1", mtxt("● En marche · 400 V 50 Hz · charge $(pct) % · $(kw) kW", "red"),
   "$execute if score a$(net) elec.pos matches 2 run data modify storage elec:scr st append value " + tc("\nAlimente les tableaux du transformateur n°$(net)", "gold"),
   "$execute unless score a$(net) elec.pos matches 2 run data modify storage elec:scr st append value " + tc("\nÀ vide : l'inverseur est sur le Normal", "gray"),
   "execute if score @s elec.pct matches 101.. run " + S_("\n⚠ SURCHARGE : délestez !", "gold", bold=True))
fn("sec/ge_v2", mtxt("⏱ Démarrage… prêt à débiter dans $(cd) s", "gold"))
fn("sec/ge_v3", mtxt("\nGazole $(fu) % · $(hu),$(hx) h de marche", "aqua"))
fn("sec/ge_lcd",
   "$execute if score @s elec.st matches 0 " + TSELS.format(tag="mark") + ' [{text:"$(mo) · ARRÊT\\n",color:"%s"},{text:"0 V · gazole $(fu) %%",color:"%s"}]' % (LCD_G, LCD_D),
   "$execute if score @s elec.st matches 1 " + TSELS.format(tag="mark") + ' [{text:"$(mo) · 400 V 50 Hz\\n",color:"%s"},{text:"$(pct) %% · $(amp) A · ⛽ $(fu) %%",color:"%s"}]' % (LCD_G, LCD_D),
   "$execute if score @s elec.st matches 2 " + TSELS.format(tag="mark") + ' [{text:"$(mo) · DÉMARRAGE\\n",color:"#FFCC40"},{text:"prêt dans $(cd) s",color:"%s"}]' % LCD_D,
   "$execute if score @s elec.st matches 3 " + TSELS.format(tag="mark") + ' [{text:"$(mo) · REFROIDISSEMENT\\n",color:"#FFCC40"},{text:"400 V 50 Hz à vide",color:"%s"}]' % LCD_D,
   "execute if score @s elec.st matches 4 " + TSELS.format(tag="mark") + ' [{text:"DÉFAUT\\n",color:"#FF6050",bold:true},{text:"acquitter : clic droit",color:"%s"}]' % LCD_D)

# right-click: emergency stop (sneak), acknowledge a fault, start / stop by hand (MANU), else what it does
fn("use/ge",
   sneak_flag(),
   "execute if score #sn elec matches 1 if score @s elec.st matches 1..3 run " + snd("au.frappe", 1),
   "execute if score #sn elec matches 1 if score @s elec.st matches 1..3 run return run function elec:sec/ge_flt {c:4}",
   "execute if score @s elec.st matches 4 run return run function elec:sec/ge_ack",
   "execute if score #sn elec matches 1 run return run " + bar(ACTOR, "Arrêt d'urgence : le groupe est déjà à l'arrêt.", "gray"),
   "execute if score @s elec.lock matches 1.. run return run " + tell(ACTOR, tc("⚠ CONSIGNÉ ", "red", bold=True), tc("– retirez le cadenas avant de remettre le groupe en service.", "red")),
   "execute if score @s elec.mo matches 1 run return run function elec:sec/ge_info",
   "execute if score @s elec.st matches 0 run return run function elec:sec/ge_mstart",
   "scoreboard players set @s elec.sig 0",
   "execute if score @s elec.st matches 2 run return run " + bar(ACTOR, "Démarrage interrompu.", "green"),
   bar(ACTOR, "Arrêt demandé : le groupe refroidit 30 s à vide puis s'arrête.", "green"))
fn("sec/ge_mstart",
   "execute if score @s elec.fuel matches ..0 run return run " + bar(ACTOR, "Réservoir vide : faites le plein au tournevis.", "gold"),
   "scoreboard players set @s elec.sig 1",
   bar(ACTOR, "Démarrage du groupe : prêt à débiter dans 7 s (pour reprendre les tableaux, passez l'inverseur en II).", "gold"))
fn("sec/ge_info",
   "execute if score @s elec.st matches 0 run return run " + bar(ACTOR, "Groupe en AUTO, à l'arrêt : il démarre quand l'inverseur perd le Normal (Maj + clic droit sur l'inverseur : essai).", "aqua"),
   "function elec:sec/ge_vals",
   "function elec:sec/ge_i1 with storage elec:scr v")
fn("sec/ge_i1", "$" + bar(ACTOR, "Groupe n°$(net) : charge $(pct) % · $(kw) kW · $(amp) A par phase · gazole $(fu) % · $(hu),$(hx) h de marche", "aqua"))
fn("sec/ge_ack",
   "execute if score @s elec.cause matches 2 if score @s elec.fuel matches ..0 run return run " + bar(ACTOR, "Réservoir vide : faites le plein (tournevis) avant d'acquitter.", "gold"),
   "execute if score @s elec.cause matches 4 run " + snd("au.rearm", 1),
   "scoreboard players set @s elec.st 0",
   "scoreboard players set @s elec.cause 0",
   "scoreboard players set @s elec.heat 0",
   "scoreboard players set @s elec.sig 0",
   bar(ACTOR, "Défaut acquitté : le groupe est prêt à redémarrer.", "green"),
   "function elec:sec/ge_vis")
fn("sec/refuel",
   f"scoreboard players set @s elec.fuel {GE_FUEL}",
   snd("tournevis", 1),
   tell("@a[distance=..8]", tc("⛽ Plein de gazole fait : réservoir à 100 %.", "green")))

# ---------------------------------------------------------------- automatic transfer switch
fn("sec/ais_tick",
   "$execute store result score #nrm elec run scoreboard players get t$(net) elec.pw",
   "scoreboard players operation @s elec.sn = #nrm elec",
   "execute if score @s elec.tst matches 1 run scoreboard players set #nrm elec 0",
   "$execute store result score #sec elec run scoreboard players get g$(net) elec.pw",
   "scoreboard players operation @s elec.ss = #sec elec",
   "execute if score @s elec.mo matches 1 run function elec:sec/ais_auto with entity @s data",
   "$execute if score @s elec.mo matches 0 run scoreboard players set a$(net) elec.req 0",
   "$scoreboard players operation a$(net) elec.pos = @s elec.st",
   "$execute if score @s elec.st matches 0 run scoreboard players set t$(net) elec.pw 0",
   "$execute if score @s elec.st matches 2 run scoreboard players operation t$(net) elec.pw = g$(net) elec.pw",
   "execute unless score @s elec.last = @s elec.st run function elec:sec/ais_draw")
fn("sec/ais_auto", [f"execute if score @s elec.sig matches {p} run return run function elec:sec/ais_p{p} with entity @s data" for p in range(7)],
   "function elec:sec/ais_resync")
fn("sec/ais_go", "$scoreboard players set @s elec.sig $(sg)", "scoreboard players set @s elec.tmr 0")
fn("sec/ais_p0",
   "execute unless score @s elec.st matches 1 run return run function elec:sec/ais_resync",
   "execute if score #nrm elec matches 0 run function elec:sec/ais_go {sg:1}")
fn("sec/ais_p1",
   "execute if score #nrm elec matches 1 run return run function elec:sec/ais_go {sg:0}",
   "scoreboard players add @s elec.tmr 1",
   f"execute if score @s elec.tmr matches {T_CONF}.. run function elec:sec/ais_loss with entity @s data")
fn("sec/ais_loss",
   "$scoreboard players set a$(net) elec.req 1",
   "function elec:sec/ais_go {sg:2}",
   snd("acr.alarme", 1.2, 1, NEAR32),
   tell("@a[distance=..48]", tc("⚠ Inverseur de sources n°", "gold"), sc("@s", "elec.net"),
        tc(" : perte du réseau Normal. Démarrage du groupe électrogène demandé.", "gold")))
fn("sec/ais_p2",
   "execute if score #nrm elec matches 1 run return run function elec:sec/ais_abort with entity @s data",
   "execute if score #sec elec matches 1 run function elec:sec/ais_move {p:0,sg:3}")
fn("sec/ais_p3",
   "scoreboard players add @s elec.tmr 1",
   f"execute if score @s elec.tmr matches ..{T_DEAD - 1} run return 0",
   "execute if score #nrm elec matches 1 run return run function elec:sec/ais_home with entity @s data",
   "$scoreboard players set a$(net) elec.req 1",
   "execute if score #sec elec matches 1 run function elec:sec/ais_move {p:2,sg:4}")
fn("sec/ais_p4",
   "execute unless score @s elec.st matches 2 run return run function elec:sec/ais_resync",
   "$scoreboard players set a$(net) elec.req 1",
   "execute if score #nrm elec matches 1 run function elec:sec/ais_go {sg:5}")
fn("sec/ais_p5",
   "execute if score #nrm elec matches 0 run return run function elec:sec/ais_go {sg:4}",
   "scoreboard players add @s elec.tmr 1",
   f"execute if score #sec elec matches 0 run scoreboard players set @s elec.tmr {T_RET}",
   f"execute if score @s elec.tmr matches {T_RET}.. run function elec:sec/ais_move {{p:0,sg:6}}")
fn("sec/ais_p6",
   "scoreboard players add @s elec.tmr 1",
   f"execute if score @s elec.tmr matches ..{T_DEAD - 1} run return 0",
   "execute if score #nrm elec matches 1 run return run function elec:sec/ais_home with entity @s data",
   "execute if score #sec elec matches 1 run function elec:sec/ais_move {p:2,sg:4}")
# Normal back before the generating set was ready: the switch never left I
fn("sec/ais_abort", "$scoreboard players set a$(net) elec.req 0", "function elec:sec/ais_go {sg:0}")
# back on Normal: the request drops, the generating set cools down then stops
fn("sec/ais_home", "$scoreboard players set a$(net) elec.req 0", "function elec:sec/ais_move {p:1,sg:0}")
fn("sec/ais_move",
   "$scoreboard players set @s elec.st $(p)",
   "$function elec:sec/ais_go {sg:$(sg)}",
   snd("ais.bascule", 1.2, 1, NEAR32),
   "execute if score @s elec.st matches 2 run " + tell("@a[distance=..48]", tc("⚡ Inverseur n°", "gold"), sc("@s", "elec.net"),
                                                      tc(" en II : les tableaux sont secourus par le groupe électrogène.", "gold")),
   "execute if score @s elec.st matches 1 if score @s elec.tst matches 0 run " + tell(
       "@a[distance=..48]", tc("✔ Inverseur n°", "green"), sc("@s", "elec.net"),
       tc(" revenu en I sur le réseau Normal. Le groupe refroidit 30 s à vide puis s'arrête.", "green")))
# position and sequence made consistent (after MANU, or the position changed by hand)
fn("sec/ais_resync",
   "scoreboard players set @s elec.tmr 0",
   "execute if score @s elec.st matches 1 run scoreboard players set @s elec.sig 0",
   "execute if score @s elec.st matches 2 run scoreboard players set @s elec.sig 4",
   "execute if score @s elec.st matches 0 run scoreboard players set @s elec.sig 3",
   f"execute if score @s elec.st matches 0 run scoreboard players set @s elec.tmr {T_DEAD}")


def _hdl(pos):
    c, s, a = ais_hdl(pos)
    return f"{BSELS.format(tag='hdl')} {{start_interpolation:0,transformation:{block_tf(c, s, quat_axis((0, 0, 1), a))}}}"


fn("sec/ais_draw",
   "scoreboard players operation @s elec.last = @s elec.st",
   "scoreboard players operation #uid elec = @s elec.uid",
   [f"execute if score @s elec.st matches {p} {_hdl(p)}" for p in (1, 0, 2)],
   "function elec:sec/ais_vis")
AIS_PH = {1: "⏱ Perte du Normal : confirmation (1 s)", 2: "⏱ Groupe électrogène en démarrage…",
          3: "⏱ Transfert vers le Secours (temps mort 0,5 s)", 6: "⏱ Transfert vers le Normal (temps mort 0,5 s)"}
fn("sec/ais_vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "data modify storage elec:scr v set value {}",
   "execute store result storage elec:scr v.net int 1 run scoreboard players get @s elec.net",
   f"scoreboard players set #x elec {T_RET + 19}",
   "scoreboard players operation #x elec -= @s elec.tmr",
   "scoreboard players operation #x elec /= #20 elec",
   "execute store result storage elec:scr v.cd int 1 run scoreboard players get #x elec",
   "function elec:sec/ais_hdr with storage elec:scr v",
   "execute if score @s elec.sn matches 1 unless score @s elec.tst matches 1 run " + S_("Normal ● présent", "red"),
   "execute if score @s elec.sn matches 1 if score @s elec.tst matches 1 run " + S_("Normal ● présent (ignoré : essai)", "red"),
   "execute unless score @s elec.sn matches 1 run " + S_("Normal ○ absent", "gray"),
   "execute if score @s elec.ss matches 1 run " + S_(" · Secours ● groupe prêt", "gold"),
   "execute unless score @s elec.ss matches 1 run " + S_(" · Secours ○ hors tension", "gray"),
   "execute if score @s elec.st matches 1 run " + S_("\nPosition I : tableaux sur le Normal", "red"),
   "execute if score @s elec.st matches 0 run " + S_("\nPosition 0 : tableaux hors tension", "green"),
   "execute if score @s elec.st matches 2 run " + S_("\nPosition II : tableaux sur le groupe électrogène", "gold"),
   [f"execute if score @s elec.mo matches 1 if score @s elec.sig matches {p} run " + S_("\n" + t, "aqua") for p, t in AIS_PH.items()],
   "execute if score @s elec.mo matches 1 if score @s elec.sig matches 5 run function elec:sec/ais_v5 with storage elec:scr v",
   "execute if score @s elec.mo matches 0 run " + S_("\nMANU : clic droit vers II, Maj + clic droit vers I", "gold"),
   "execute if score @s elec.tst matches 1 run " + S_("\nESSAI en cours : Maj + clic droit pour le terminer", "yellow", bold=True),
   f"execute as @e[type=minecraft:text_display,tag=elec.stat,distance={SR_}] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st",
   f"execute if score @s elec.sn matches 1 {BSELS.format(tag='lens')} {lit('lime_concrete', True)}",
   f"execute unless score @s elec.sn matches 1 {BSELS.format(tag='lens')} {lit('gray_concrete', False)}",
   f"execute if score @s elec.ss matches 1 {BSELS.format(tag='lens2')} {lit('orange_concrete', True)}",
   f"execute unless score @s elec.ss matches 1 {BSELS.format(tag='lens2')} {lit('gray_concrete', False)}",
   'data modify storage elec:scr v.mo set value "AUTO"',
   'execute if score @s elec.mo matches 0 run data modify storage elec:scr v.mo set value "MANU"',
   'execute if score @s elec.tst matches 1 run data modify storage elec:scr v.mo set value "ESSAI"',
   "function elec:sec/ais_lcd with storage elec:scr v")
fn("sec/ais_hdr", '$data modify storage elec:scr st set value [{text:"INVERSEUR DE SOURCES · TR n°$(net)\\n",color:"white"}]')
fn("sec/ais_v5", mtxt("\n⏱ Normal revenu : retour en I dans $(cd) s", "aqua"))
fn("sec/ais_lcd",
   *["$execute if score @s elec.st matches %d " % p + TSELS.format(tag="mark") +
     ' [{text:"%s",color:"%s",bold:true},{text:"  $(mo)",color:"%s"}]' % (t, c, LCD_D)
     for p, t, c in ((1, "I · NORMAL", LCD_G), (0, "0", "#FFFFFF"), (2, "II · SECOURS", "#FFCC40"))])
fn("use/ais",
   sneak_flag(),
   "execute if score @s elec.mo matches 1 if score #sn elec matches 1 run return run function elec:sec/ais_test",
   "execute if score @s elec.mo matches 1 run return run function elec:sec/ais_info",
   "execute if score #sn elec matches 0 if score @s elec.st matches 2 run return run " + bar(ACTOR, "Déjà en II (Secours). Maj + clic droit : vers I.", "gold"),
   "execute if score #sn elec matches 1 if score @s elec.st matches 1 run return run " + bar(ACTOR, "Déjà en I (Normal). Clic droit : vers II.", "gold"),
   "execute if score #sn elec matches 0 if score @s elec.st matches 1 run return run function elec:sec/ais_set {p:0}",
   "execute if score #sn elec matches 0 if score @s elec.st matches 0 run return run function elec:sec/ais_set {p:2}",
   "execute if score #sn elec matches 1 if score @s elec.st matches 2 run return run function elec:sec/ais_set {p:0}",
   "execute if score #sn elec matches 1 if score @s elec.st matches 0 run return run function elec:sec/ais_set {p:1}")
fn("sec/ais_set",
   "$scoreboard players set @s elec.st $(p)",
   snd("ais.bascule", 1.2, 1, NEAR32),
   "execute if score @s elec.st matches 1 run " + bar(ACTOR, "Position I : tableaux sur le réseau Normal (transformateur)", "red"),
   "execute if score @s elec.st matches 0 run " + bar(ACTOR, "Position 0 : les deux sources sont séparées, tableaux hors tension", "green"),
   "execute if score @s elec.st matches 2 run " + bar(ACTOR, "Position II : tableaux sur le groupe électrogène (démarrez-le s'il est arrêté)", "gold"),
   "function elec:sec/ais_draw")
fn("sec/ais_test",
   "execute if score @s elec.tst matches 1 run return run function elec:sec/ais_test0",
   "scoreboard players set @s elec.tst 1",
   snd("acr.bip", 1),
   bar(ACTOR, "ESSAI : perte du Normal simulée. Le groupe démarre et reprend les tableaux.", "yellow"),
   "function elec:sec/ais_vis")
fn("sec/ais_test0",
   "scoreboard players set @s elec.tst 0",
   snd("acr.bip", 1),
   bar(ACTOR, "Essai terminé : retour en I après 10 s de Normal stable.", "green"),
   "function elec:sec/ais_vis")
fn("sec/ais_info",
   "execute if score @s elec.st matches 1 run return run " + bar(ACTOR, "Inverseur en AUTO, sur le Normal. Maj + clic droit : essai (simule une coupure).", "aqua"),
   "execute if score @s elec.st matches 2 run return run " + bar(ACTOR, "Inverseur en AUTO, sur le groupe : retour au Normal 10 s après son retour.", "aqua"),
   bar(ACTOR, "Inverseur en AUTO, en position 0 : transfert en cours.", "aqua"))

# ---------------------------------------------------------------- UPS
F["data/elec/function/grid/pub_all.mcfunction"] += "function elec:sec/ups_all\n"
fn("sec/ups_all",
   "scoreboard players set #ub elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.asi] at @s run function elec:sec/ups_pub with entity @s data",
   ["execute if score #ub elec matches 1.. if score #ntd elec matches 1.. run function elec:td/pass"] * 3)
fn("sec/ups_pub",
   "tag @s remove elec.ub",
   "scoreboard players set #um elec 0",
   "scoreboard players set #bc elec 0",
   "$execute as @e[type=minecraft:marker,tag=elec.cof,scores={elec.net=$(net)},limit=1] run function elec:sec/ups_up with entity @s data",
   "scoreboard players operation @s elec.sn = #um elec",
   "scoreboard players operation @s elec.ss = #bc elec",
   "execute unless score @s elec.st matches 1 run return run scoreboard players set @s elec.sig 0",
   "execute if score #um elec matches 1 run return run function elec:sec/ups_mains",
   "execute if score @s elec.sig matches 3..4 run return 0",
   "execute unless score @s elec.sig matches 2 run function elec:sec/ups_onbat",
   "execute unless score #bc elec matches 2 run return 0",
   "$scoreboard players set n$(net) elec.pw 1",
   "tag @s add elec.ub",
   "scoreboard players add #ub elec 1")
# supply of the board (as the board, macro: its data)
fn("sec/ups_up",
   "scoreboard players set #bc elec 1",
   "execute if score @s elec.st matches 1 run scoreboard players set #bc elec 2",
   "$execute store result score #um elec run scoreboard players get t$(tr) elec.pw",
   "execute if score @s elec.up matches 1..16 run function elec:sec/ups_up2")
fn("sec/ups_up2", "execute store result storage elec:scr ud.un int 1 run scoreboard players get @s elec.up",
   "function elec:sec/ups_up3 with storage elec:scr ud")
fn("sec/ups_up3", "$execute store result score #um elec run scoreboard players get n$(un) elec.pw")
fn("sec/ups_mains",
   "execute if score @s elec.sig matches 2..4 run " + snd("acr.bip", 0.8, 1, "@a[distance=..16]"),
   "scoreboard players set @s elec.sig 1",
   "scoreboard players set @s elec.heat 0")
fn("sec/ups_onbat",
   "scoreboard players set @s elec.sig 2",
   "execute if score @s elec.bat matches ..0 run scoreboard players set @s elec.sig 3",
   snd("asi.bip", 1.2, 1, "@a[distance=..16]"),
   "execute if score @s elec.sig matches 2 run " + tell("@a[distance=..48]", tc("⚠ Onduleur du tableau n°", "gold"), sc("@s", "elec.net"),
                                                      tc(" : coupure du secteur, il secourt le tableau sur sa batterie.", "gold")))
# after the loads: load, battery, alarm (as the UPS, macro: its data)
fn("sec/ups_run",
   "scoreboard players set #pct elec 0",
   "$execute if score @s elec.sig matches 1..2 if score n$(net) elec.pw matches 1 run function elec:sec/ups_load with entity @s data",
   "scoreboard players operation @s elec.pct = #pct elec",
   "execute if score @s elec.sig matches 1 run function elec:sec/ups_charge",
   "execute if score @s elec.sig matches 2 run function elec:sec/ups_drain",
   "execute if score @s elec.sig matches 2 if score @s elec.bat matches 240000.. if score #m80 elec matches 0 run " + snd("asi.bip", 1, 1, "@a[distance=..16]"),
   "execute if score @s elec.sig matches 2 if score @s elec.bat matches ..239999 if score #m10 elec matches 0 run " + snd("asi.bip", 1, 1.1, "@a[distance=..16]"))
fn("sec/ups_load",
   "$scoreboard players operation #wm elec = n$(net) elec.l1",
   "$scoreboard players operation #wm elec > n$(net) elec.l2",
   "$scoreboard players operation #wm elec > n$(net) elec.l3",
   "scoreboard players operation #wm elec *= #3 elec",
   "scoreboard players operation #den elec = @s elec.kva",
   "scoreboard players operation #den elec *= #10 elec",
   "execute if score #den elec matches ..0 run scoreboard players set #den elec 200",
   "scoreboard players operation #pct elec = #wm elec",
   "scoreboard players operation #pct elec /= #den elec")
fn("sec/ups_charge",
   "scoreboard players add @s elec.bat 200",
   f"execute if score @s elec.bat matches {BAT_MAX}.. run scoreboard players set @s elec.bat {BAT_MAX}")
fn("sec/ups_drain",
   "scoreboard players operation #x elec = #pct elec",
   "execute if score #x elec matches ..2 run scoreboard players set #x elec 3",
   "scoreboard players operation @s elec.bat -= #x elec",
   "execute if score #pct elec matches 150.. run return run function elec:sec/ups_stop {c:4}",
   "execute if score #pct elec matches 106.. run scoreboard players operation @s elec.heat += #pct elec",
   "execute if score #pct elec matches 106.. run scoreboard players remove @s elec.heat 100",
   "execute if score #pct elec matches ..105 run function elec:grid/cool",
   "execute if score @s elec.heat matches 1200.. run return run function elec:sec/ups_stop {c:4}",
   "execute if score @s elec.bat matches ..0 run function elec:sec/ups_stop {c:3}")
fn("sec/ups_stop",
   "$scoreboard players set @s elec.sig $(c)",
   "execute if score @s elec.bat matches ..0 run scoreboard players set @s elec.bat 0",
   "scoreboard players set @s elec.heat 0",
   snd("cpi.alarme", 1.2, 0.9, "@a[distance=..32]"),
   "execute if score @s elec.sig matches 3 run " + tell("@a[distance=..48]", tc("✖ Onduleur du tableau n°", "red"), sc("@s", "elec.net"),
                                                      tc(" : batterie épuisée, arrêt en fin d'autonomie. Le tableau est hors tension.", "red")),
   "execute if score @s elec.sig matches 4 run " + tell("@a[distance=..48]", tc("✖ Onduleur du tableau n°", "red"), sc("@s", "elec.net"),
                                                      tc(" : surcharge sur batterie, arrêt. Délestez le tableau avant le retour du secteur.", "red")),
   "function elec:sec/ups_vis")
# values -> storage elec:scr v: net, kva, pct, battery %, autonomy (min) at the present load
fn("sec/ups_vals",
   "data modify storage elec:scr v set value {}",
   *[f"execute store result storage elec:scr v.{k} int 1 run scoreboard players get @s elec.{o}" for k, o in (("net", "net"), ("kva", "kva"), ("pct", "pct"))],
   "scoreboard players operation #x elec = @s elec.bat",
   "scoreboard players operation #x elec /= #12000 elec",
   "execute store result storage elec:scr v.b int 1 run scoreboard players get #x elec",
   "scoreboard players operation #y elec = @s elec.pct",
   "execute if score #y elec matches ..2 run scoreboard players set #y elec 3",
   "scoreboard players operation #x elec = @s elec.bat",
   "scoreboard players operation #x elec /= #y elec",
   "scoreboard players operation #x elec /= #20 elec",
   "scoreboard players operation #x elec /= #60 elec",
   "execute store result storage elec:scr v.mn int 1 run scoreboard players get #x elec")
fn("sec/ups_vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "function elec:sec/ups_vals",
   "function elec:sec/ups_hdr with storage elec:scr v",
   "execute if score @s elec.sig matches 0 run " + S_("○ Arrêt : le tableau n'est pas secouru (clic droit : marche)", "gray"),
   "execute if score @s elec.sig matches 1 run function elec:sec/ups_v1 with storage elec:scr v",
   "execute if score @s elec.sig matches 2 run function elec:sec/ups_v2 with storage elec:scr v",
   "execute if score @s elec.sig matches 3 run " + S_("✖ Batterie épuisée : arrêt en fin d'autonomie", "red"),
   "execute if score @s elec.sig matches 4 run " + S_("✖ Arrêt sur surcharge pendant la marche sur batterie", "red"),
   "execute if score @s elec.sig matches 3..4 run " + S_("\nRedémarre au retour du secteur", "gray"),
   "execute if score @s elec.ss matches 0 run " + S_("\n⚠ Pas de tableau de ce numéro : branchez l'onduleur au schéma", "gold"),
   "execute if score @s elec.ss matches 1 if score @s elec.st matches 1 run " + S_("\nTableau ouvert : sortie hors tension", "gray"),
   f"execute as @e[type=minecraft:text_display,tag=elec.stat,distance={SR_}] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st",
   f"execute if score @s elec.sig matches 1 {BSELS.format(tag='lens')} {lit('lime_concrete', True)}",
   f"execute if score @s elec.sig matches 2 {BSELS.format(tag='lens')} {lit('orange_concrete', True)}",
   f"execute if score @s elec.sig matches 3..4 {BSELS.format(tag='lens')} {lit('red_concrete', True)}",
   f"execute if score @s elec.sig matches 0 {BSELS.format(tag='lens')} {lit('gray_concrete', False)}",
   "function elec:sec/ups_lcd with storage elec:scr v")
fn("sec/ups_hdr", '$data modify storage elec:scr st set value [{text:"ONDULEUR (ASI) · tableau n°$(net) · $(kva) kVA\\n",color:"white"}]')
fn("sec/ups_v1", mtxt("● Secteur · double conversion · charge $(pct) %", "red"),
   "execute if score @s elec.bat matches ..1199999 run function elec:sec/ups_v1c with storage elec:scr v",
   "execute if score @s elec.bat matches 1200000.. run " + S_("\nBatterie 100 % · 10 min à pleine charge", "aqua"),
   "execute if score @s elec.pct matches 101.. run " + S_("\n⚠ Surcharge : by-pass statique sur le secteur", "gold"))
fn("sec/ups_v1c", mtxt("\nBatterie $(b) % · en charge", "aqua"))
fn("sec/ups_v2", mtxt("⚠ SUR BATTERIE · charge $(pct) %\nBatterie $(b) % · autonomie ≈ $(mn) min", "gold"))
fn("sec/ups_lcd",
   "execute if score @s elec.sig matches 0 " + TSELS.format(tag="mark") + ' {text:"OFF",color:"#808890"}',
   "$execute if score @s elec.sig matches 1 " + TSELS.format(tag="mark") + ' [{text:"SECTEUR\\n",color:"#7FD8FF",bold:true},{text:"batt. $(b) % · $(pct) %",color:"#A0C8E0"}]',
   "$execute if score @s elec.sig matches 2 " + TSELS.format(tag="mark") + ' [{text:"BATTERIE\\n",color:"#FFCC40",bold:true},{text:"$(b) % · $(mn) min",color:"#E0D0A0"}]',
   "execute if score @s elec.sig matches 3..4 " + TSELS.format(tag="mark") + ' {text:"ARRÊT",color:"#FF6050",bold:true}')
fn("use/asi",
   "execute if score @s elec.st matches 1 run return run function elec:sec/ups_off",
   "scoreboard players set @s elec.st 1",
   "scoreboard players set @s elec.sig 0",
   snd("bouton.on", 1),
   bar(ACTOR, "Onduleur en marche : il secourt son tableau en cas de coupure.", "aqua"),
   "function elec:sec/ups_vis")
fn("sec/ups_off",
   "scoreboard players set @s elec.st 0",
   "scoreboard players set @s elec.sig 0",
   snd("bouton.off", 1),
   bar(ACTOR, "Onduleur arrêté : le tableau n'est plus secouru.", "gray"),
   "function elec:sec/ups_vis")

# ---------------------------------------------------------------- displays (every 10 ticks near a player), right-click
fn("sec/vis",
   "execute if entity @s[tag=elec.ge] run function elec:sec/ge_vis",
   "execute if entity @s[tag=elec.ais] run function elec:sec/ais_vis",
   "execute if entity @s[tag=elec.asi] run function elec:sec/ups_vis")
F["data/elec/function/grid/slow.mcfunction"] += "execute as @e[type=minecraft:marker,tag=elec.sec] at @s if entity @a[distance=..24] run function elec:sec/vis\n"
F["data/elec/function/grid/vis_any.mcfunction"] += "execute if entity @s[tag=elec.sec] run function elec:sec/vis\n"
F["data/elec/function/lbl/upd.mcfunction"] += "execute if entity @s[tag=elec.sec] run function elec:sec/vis\n"
for _t in SEC_DEV:
    fpatch("comp/use", "execute if entity @s[tag=elec.source] run return run function elec:use/source",
           f"execute if entity @s[tag=elec.source] run return run function elec:use/source\n"
           f"execute if entity @s[tag=elec.{_t}] run return run function elec:use/{_t}")

# ---------------------------------------------------------------- tools
fpatch("comp/volt", "execute if entity @s[tag=elec.htb] run return run function elec:htb/volt with entity @s data",
       "execute if entity @s[tag=elec.htb] run return run function elec:htb/volt with entity @s data\n"
       "execute if entity @s[tag=elec.sec] run return run function elec:sec/volt with entity @s data")
fn("sec/volt",
   "execute if entity @s[tag=elec.ge] if score @s elec.st matches 1..3 run scoreboard players set #volt elec 400",
   "execute if entity @s[tag=elec.ais] if score @s elec.sn matches 1 run scoreboard players set #volt elec 400",
   "execute if entity @s[tag=elec.ais] if score @s elec.ss matches 1 run scoreboard players set #volt elec 400",
   "execute if entity @s[tag=elec.asi] if score @s elec.bat matches 1.. run scoreboard players set #volt elec 480",
   "$execute if entity @s[tag=elec.asi] if score n$(net) elec.pw matches 1 run scoreboard players set #volt elec 400")
F["data/elec/function/tool/multi.mcfunction"] += (
    "execute if entity @s[tag=elec.ge] if score @s elec.st matches 1..3 run " + bar(ACTOR, "Multimètre : 400 V~ entre phases · 50,0 Hz (groupe en marche)", "yellow") + "\n"
    "execute if entity @s[tag=elec.ge] unless score @s elec.st matches 1..3 run " + bar(ACTOR, "Multimètre : 0 V (groupe à l'arrêt) · 24 V⎓ sur la batterie de démarrage", "yellow") + "\n"
    "execute if entity @s[tag=elec.ais] if score #volt elec matches 1.. run " + bar(ACTOR, "Multimètre : 400 V~ sur les plages de la source présente (Normal et/ou Secours)", "yellow") + "\n"
    "execute if entity @s[tag=elec.ais] if score #volt elec matches 0 run " + bar(ACTOR, "Multimètre : 0 V sur les deux sources", "yellow") + "\n"
    "execute if entity @s[tag=elec.asi] if score #volt elec matches 400 run " + bar(ACTOR, "Multimètre : sortie 400 V~ 50 Hz · ⚠ 480 V⎓ sur le bus batterie", "yellow") + "\n"
    "execute if entity @s[tag=elec.asi] if score #volt elec matches 480 run " + bar(ACTOR, "Multimètre : 480 V⎓ sur le bus batterie – toujours présents, même sortie coupée !", "red") + "\n")
fpatch("tool/pince", "execute if entity @s[tag=elec.htb] run return run function elec:htb/pince with entity @s data",
       "execute if entity @s[tag=elec.htb] run return run function elec:htb/pince with entity @s data\n"
       "execute if entity @s[tag=elec.sec] run return run function elec:sec/pince with entity @s data")
fn("sec/pince",
   "execute if entity @s[tag=elec.ge] run function elec:sec/ge_vals",
   "execute if entity @s[tag=elec.ge] unless score @s elec.st matches 1 run return run " + bar(ACTOR, "Pince : I = 0 A (groupe à vide ou arrêté)", "gray"),
   "execute if entity @s[tag=elec.ge] run return run function elec:sec/pi_ge with storage elec:scr v",
   "$execute if entity @s[tag=elec.ais] run scoreboard players operation #x elec = t$(net) elec.l1",
   "$execute if entity @s[tag=elec.ais] run scoreboard players operation #x elec > t$(net) elec.l2",
   "$execute if entity @s[tag=elec.ais] run scoreboard players operation #x elec > t$(net) elec.l3",
   "$execute if entity @s[tag=elec.asi] run scoreboard players operation #x elec = n$(net) elec.l1",
   "$execute if entity @s[tag=elec.asi] run scoreboard players operation #x elec > n$(net) elec.l2",
   "$execute if entity @s[tag=elec.asi] run scoreboard players operation #x elec > n$(net) elec.l3",
   "scoreboard players operation #x elec /= #230 elec",
   "execute store result storage elec:scr v.amp int 1 run scoreboard players get #x elec",
   "execute if entity @s[tag=elec.ais] run return run function elec:sec/pi_ais with storage elec:scr v",
   "function elec:sec/pi_asi with storage elec:scr v")
fn("sec/pi_ge", "$" + bar(ACTOR, "Pince : I = $(amp) A par phase · charge $(pct) % de $(kva) kVA", "aqua"))
fn("sec/pi_ais", "$" + bar(ACTOR, "Pince : I = $(amp) A sur la phase la plus chargée des tableaux", "aqua"))
fn("sec/pi_asi", "$" + bar(ACTOR, "Pince : I = $(amp) A sur la phase la plus chargée en sortie d'onduleur", "aqua"))
F["data/elec/function/grid/init.mcfunction"] += "scoreboard players set #230 elec 230\n"
# padlock: the generating set is locked out stopped (no start, even in AUTO)
fpatch("tool/cadenas", "unless entity @s[tag=elec.sht] unless entity @s[tag=elec.dht] run return run",
       "unless entity @s[tag=elec.sht] unless entity @s[tag=elec.dht] unless entity @s[tag=elec.ge] run return run")
fpatch("tool/cadenas", "scoreboard players operation #pid elec = @a[tag=elec.actor,limit=1] elec.pid",
       "execute if entity @s[tag=elec.ge] if score @s elec.st matches 1..3 run return run " + tell(
           ACTOR, tc("Arrêtez d'abord le groupe : ", "red"), tc("passez-le en MANU et arrêtez-le, ou arrêt d'urgence, avant de le condamner.", "gray")) +
       "\nscoreboard players operation #pid elec = @a[tag=elec.actor,limit=1] elec.pid")
# their elec.net is a transformer number: no network of boards to put in fault
fpatch("grid/water", "execute if entity @s[tag=elec.htb] run return 0",
       "execute if entity @s[tag=elec.htb] run return 0\nexecute if entity @s[tag=elec.ge] run return 0\nexecute if entity @s[tag=elec.ais] run return 0")
fpatch("flt/touch_chk", "unless entity @s[tag=elec.source] run function elec:flt/touch with entity @s data",
       "unless entity @s[tag=elec.source] unless entity @s[tag=elec.ge] unless entity @s[tag=elec.ais] run function elec:flt/touch with entity @s data")

# ---------------------------------------------------------------- settings (screwdriver): #val 601..699
OKS = bc("✔ OK", 99, "green")
cfgSTR = [bc(f"TR{n}", 600 + n, "gold", f"Secourt le transformateur n°{n}") for n in R8]
MODES = lambda a, m: [bc("AUTO", 611, "green", a, 50), bc("MANU", 612, "gold", m, 50)]
cfgGE = cfgSTR + MODES("Démarre à la demande de l'inverseur de même numéro, s'arrête après son retour au Normal",
                       "Clic droit : marche / arrêt à la main (l'inverseur doit être en II pour qu'il débite)") + \
    [bc(f"{k} kVA", 621 + i, "aqua", f"Puissance du groupe : {k} kVA ({round(k * 1.443)} A par phase)", 60) for i, k in enumerate(GE_KVA)] + \
    [bc("⛽ Plein", 640, "yellow", "Remplit le réservoir de gazole (20 min à pleine charge)", 60), OKS]
cfgAIS = cfgSTR + MODES("Bascule seul : perte du Normal 1 s → groupe → II ; retour en I après 10 s de Normal stable",
                        "Clic droit : vers II · Maj + clic droit : vers I (passage par 0)") + [OKS]
cfgASI = [bc(f"{k} kVA", 631 + i, "aqua", f"Puissance de l'onduleur : {k} kVA (10 min d'autonomie à pleine charge)", 60) for i, k in enumerate(ASI_KVA)] + [OKS]
F["data/elec/function/init/ui.mcfunction"] += "".join(
    f"data modify storage elec:tok {k} set value {snbt(v)}\n" for k, v in (("cfgGE", cfgGE), ("cfgAIS", cfgAIS), ("cfgASI", cfgASI)))
SEC_DLG = (
    ("ge", "Groupe électrogène", "Or : transformateur secouru · Vert / or : AUTO ou MANU · Bleu : puissance · Jaune : plein de gazole", "cfgGE"),
    ("ais", "Inverseur de sources automatique", "Or : transformateur dont il bascule les tableaux · Vert / or : AUTO ou MANU", "cfgAIS"),
    ("asi", "Onduleur (ASI)", "Bleu : puissance. Le tableau secouru se choisit au schéma.", "cfgASI"))
fpatch("ui/cfg_open", "execute if score #i elec matches 0.. run function elec:ui/cfg_mark with storage elec:ui d",
       "\n".join(x for t, title, hint, acts in SEC_DLG for x in (
           f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.title set value "{title}"',
           f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.hint set value "{hint}"',
           f"execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.acts set from storage elec:tok {acts}")) +
       "\nexecute if score #i elec matches 0.. run function elec:ui/cfg_mark with storage elec:ui d")
fpatch("ui/cfg_idx", "unless entity @s[tag=elec.hta] unless entity @s[tag=elec.htb] run",
       "unless entity @s[tag=elec.hta] unless entity @s[tag=elec.htb] unless entity @s[tag=elec.ge] unless entity @s[tag=elec.ais] run")
_LAST = "execute store result storage elec:ui d.i int 1 run scoreboard players get #i elec"
fpatch("ui/cfg_idx", _LAST, "\n".join(
    idx_of("j", "ge", "mo", (1, 0), 8) + idx_of("k", "ge", "kva", GE_KVA, 10) + idx_of("j", "ais", "mo", (1, 0), 8) +
    idx_of("k", "asi", "kva", ASI_KVA, 0) + [_LAST]))
assert cfgGE[8]["label"]["text"] == "AUTO" and cfgGE[10]["label"]["text"] == "100 kVA" and cfgASI[0]["label"]["text"] == "10 kVA"
fpatch("ui/t_cfg", "execute if score #val elec matches 501..599 run scoreboard players set #reopen elec 1\n",
       "execute if score #val elec matches 501..599 run scoreboard players set #reopen elec 1\n"
       "execute if score #val elec matches 601..699 run scoreboard players set #reopen elec 1\n")
F["data/elec/function/ui/cfg_apply2.mcfunction"] += "execute if entity @s[tag=elec.sec] run function elec:sec/cfg\n"
fn("sec/cfg",
   [f"execute if score #val elec matches {600 + n} unless entity @s[tag=elec.asi] run function elec:sec/set_net {{n:{n}}}" for n in R8],
   "execute if score #val elec matches 611 run function elec:sec/mode {m:1}",
   "execute if score #val elec matches 612 run function elec:sec/mode {m:0}",
   [f"execute if score #val elec matches {621 + i} if entity @s[tag=elec.ge] run scoreboard players set @s elec.kva {k}" for i, k in enumerate(GE_KVA)],
   [f"execute if score #val elec matches {631 + i} if entity @s[tag=elec.asi] run scoreboard players set @s elec.kva {k}" for i, k in enumerate(ASI_KVA)],
   "execute if score #val elec matches 640 if entity @s[tag=elec.ge] run function elec:sec/refuel",
   "scoreboard players set @s elec.last -1",
   "function elec:sec/vis")
fn("sec/set_net",
   "function elec:sec/forget with entity @s data",
   "$scoreboard players set @s elec.net $(n)",
   "$data modify entity @s data.net set value $(n)")
fn("sec/mode",
   "$scoreboard players set @s elec.mo $(m)",
   "scoreboard players set @s elec.sig 0",
   "scoreboard players set @s elec.tst 0",
   "execute if entity @s[tag=elec.ais] run function elec:sec/ais_resync")
# a device leaving transformer $(net) (dismantled, renumbered): the start request of its transfer switch drops
fn("sec/forget", "$execute if entity @s[tag=elec.ais] run scoreboard players set a$(net) elec.req 0")

# ---------------------------------------------------------------- placement, removal
def _foot(t):
    xs, zs, layers = FOOT[t]
    return [(x, y, z) for x in xs for z in zs for y in range(layers) if (x, y, z) != (0, 0, 0)]


for _t in SEC_DEV:
    F[f"data/elec/function/place/t/{_t}.mcfunction"] += "".join(
        f"execute rotated as @s positioned ^{x} ^{y} ^{z} if block ~ ~ ~ minecraft:air run setblock ~ ~ ~ minecraft:barrier\n"
        for x, y, z in _foot(_t)) + "".join(
        f"execute rotated as @s positioned ^{x} ^-0.5 ^{z} run summon minecraft:interaction ~ ~ ~ "
        f'{{Tags:["elec.part","elec.hit","elec.new"],width:1.0f,height:{HIT_H[_t]}f,response:1b}}\n'
        for x, y, z in _foot(_t) if y == 0)
    fn(f"sec/unfoot/{_t}", [f"execute rotated as @s positioned ^{x} ^{y} ^{z} if block ~ ~ ~ minecraft:barrier run setblock ~ ~ ~ minecraft:air"
                            for x, y, z in _foot(_t)])
_h = "execute if entity @s[tag=elec.tgbt] as @e[type=minecraft:interaction,tag=elec.hit,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s height set value 2.0f\n"
fpatch("place/setup", _h, _h + "".join(_h.replace("elec.tgbt]", f"elec.{t}]").replace("2.0f", f"{HIT_H[t]}f") for t in SEC_DEV))
fpatch("place/setup", "execute as @e[tag=elec.part,tag=elec.new,distance=..2] run function elec:place/adopt",
       "execute as @e[tag=elec.part,tag=elec.new,distance=..2] run function elec:place/adopt\n"
       f"execute if entity @s[tag=elec.sec] as @e[tag=elec.part,tag=elec.new,distance={SR_}] run function elec:place/adopt")
fpatch("place/setup", "execute if entity @s[tag=elec.htb] run function elec:htb/def",
       "execute if entity @s[tag=elec.htb] run function elec:htb/def\n"
       "execute if entity @s[tag=elec.sec] run function elec:sec/def")
fn("sec/def",
   # the generating set and the transfer switch: the nearest transformer; the UPS: the nearest board
   "scoreboard players set #n elec 1",
   "execute if entity @s[tag=elec.asi] as @e[type=minecraft:marker,tag=elec.cof,tag=!elec.new,sort=nearest,limit=1,distance=..48] run scoreboard players operation #n elec = @s elec.net",
   "execute unless entity @s[tag=elec.asi] as @e[type=minecraft:marker,tag=elec.transfo,tag=!elec.new,sort=nearest,limit=1,distance=..48] run scoreboard players operation #n elec = @s elec.net",
   "execute unless entity @s[tag=elec.asi] unless score #n elec matches 1..8 run scoreboard players set #n elec 1",
   "scoreboard players operation @s elec.net = #n elec",
   "execute store result entity @s data.net int 1 run scoreboard players get #n elec",
   "scoreboard players set @s elec.mo 1",
   "scoreboard players set @s elec.last -1",
   "scoreboard players set @s elec.tst 0",
   "scoreboard players set @s elec.hrs 0",
   "scoreboard players set @s elec.heat 0",
   "execute if entity @s[tag=elec.ge] run scoreboard players set @s elec.kva 250",
   f"execute if entity @s[tag=elec.ge] run scoreboard players set @s elec.fuel {GE_FUEL}",
   "execute if entity @s[tag=elec.ais] run scoreboard players set @s elec.st 1",
   "execute if entity @s[tag=elec.asi] run scoreboard players set @s elec.st 1",
   "execute if entity @s[tag=elec.asi] run scoreboard players set @s elec.kva 20",
   f"execute if entity @s[tag=elec.asi] run scoreboard players set @s elec.bat {BAT_MAX}",
   "execute if entity @s[tag=elec.ge] as @a[tag=elec.placer] run " + tell(
       "@s", tc("Groupe électrogène posé : il secourt le transformateur n°", "dark_green"), sc("#n"),
       tc(". AUTO : il démarre à la demande de l'inverseur de même numéro. Tournevis : numéro, puissance, plein.", "gray")),
   "execute if entity @s[tag=elec.ais] as @a[tag=elec.placer] run " + tell(
       "@s", tc("Inverseur de sources posé sur le transformateur n°", "gold"), sc("#n"),
       tc(" : ses tableaux basculent sur le groupe électrogène de même numéro en cas de coupure.", "gray")),
   "execute if entity @s[tag=elec.asi] as @a[tag=elec.placer] run " + tell(
       "@s", tc("Onduleur posé sur le tableau n°", "aqua"), sc("#n"),
       tc(" : il le tient sous tension pendant une coupure (10 min à pleine charge). Schéma pour changer de tableau.", "gray")),
   "function elec:sec/vis")
fpatch("comp/dismantle", "execute if entity @s[tag=elec.htb] run function elec:htb/forget with entity @s data",
       "execute if entity @s[tag=elec.htb] run function elec:htb/forget with entity @s data\n"
       "".join(f"execute if entity @s[tag=elec.{t}] run function elec:sec/unfoot/{t}\n" for t in SEC_DEV) +
       f"execute if entity @s[tag=elec.sec] as @e[tag=elec.part,distance={SR_}] if score @s elec.uid = #uid elec run kill @s\n"
       "execute if entity @s[tag=elec.sec] run function elec:sec/forget with entity @s data")

# ---------------------------------------------------------------- installation diagram
# the generating set and the transfer switch under their transformer, the UPS under its board
SECTR = "tag=elec.sec,tag=!elec.asi"
F["data/elec/function/sch/k/tr.mcfunction"] = (f"$execute as {COMP},{SECTR},{NOTDONE},scores={{elec.net=$(net)}}] run function elec:sch/n/dev\n"
                                              + F["data/elec/function/sch/k/tr.mcfunction"])
F["data/elec/function/sch/o/k_tr.mcfunction"] = (f"$execute as {COMP},{SECTR},scores={{elec.net=$(net)}}] run function elec:sch/o/kid\n"
                                                + F["data/elec/function/sch/o/k_tr.mcfunction"])
F["data/elec/function/sch/k/cof.mcfunction"] += f"$execute as {COMP},tag=elec.asi,{NOTDONE},scores={{elec.net=$(net)}}] run function elec:sch/n/dev\n"
F["data/elec/function/sch/o/k_cof.mcfunction"] += f"$execute as {COMP},tag=elec.asi,scores={{elec.net=$(net)}}] run function elec:sch/o/kid\n"
F["data/elec/function/sch/anc.mcfunction"] += ("execute if entity @s[tag=elec.asi] run return run function elec:sch/a/cof with entity @s data\n"
                                              "execute if entity @s[tag=elec.sec] run return run function elec:sch/a/trn with entity @s data\n")
fn("sch/a/trn", f"$execute as {COMP},{TRX},scores={{elec.net=$(net)}},limit=1] run function elec:sch/anc")
fpatch("sch/o/focus", "execute if entity @s[tag=elec.htb] run scoreboard players set #ck elec 9",
       "execute if entity @s[tag=elec.htb] run scoreboard players set #ck elec 9\n"
       "execute if entity @s[tag=elec.ge] run scoreboard players set #ck elec 10\n"
       "execute if entity @s[tag=elec.ais] run scoreboard players set #ck elec 10\n"
       "execute if entity @s[tag=elec.asi] run scoreboard players set #ck elec 11")
fpatch("sch/o/cand", "execute if score #fk elec matches 1 if entity @s[tag=elec.htb] run scoreboard players set #ok elec 1",
       "execute if score #fk elec matches 1 if entity @s[tag=elec.htb] run scoreboard players set #ok elec 1\n"
       f"execute if score #fk elec matches 2 if entity @s[{SECTR}] run scoreboard players set #ok elec 1\n"
       "execute if score #fk elec matches 3 if entity @s[tag=elec.asi] run scoreboard players set #ok elec 1")
fpatch("sch/o/pcand", "execute if score #ck elec matches 9 if entity @s[tag=elec.source] run scoreboard players set #ok elec 1",
       "execute if score #ck elec matches 9 if entity @s[tag=elec.source] run scoreboard players set #ok elec 1\n"
       "execute if score #ck elec matches 10 if entity @s[tag=elec.transfo] run scoreboard players set #ok elec 1\n"
       "execute if score #ck elec matches 11 if entity @s[tag=elec.cof] run scoreboard players set #ok elec 1")
fpatch("sch/c/dev", "execute if entity @s[tag=elec.htb] run return run scoreboard players set #res elec 29\n",
       "execute if entity @s[tag=elec.htb] run return run scoreboard players set #res elec 29\n"
       f"execute if entity @s[tag=elec.asi] if entity {SX},tag=elec.cof] run return run function elec:sec/c_net\n"
       "execute if entity @s[tag=elec.asi] run return run scoreboard players set #res elec 31\n"
       f"execute if entity @s[tag=elec.sec] if entity {SX},tag=elec.transfo] run return run function elec:sec/c_net\n"
       "execute if entity @s[tag=elec.sec] run return run scoreboard players set #res elec 30\n")
fn("sec/c_net", "function elec:sec/forget with entity @s data", "function elec:sch/c/net", "scoreboard players set @s elec.last -1")
fpatch("sch/st", "execute if entity @s[tag=elec.htb] run return run function elec:htb/st with entity @s data",
       "execute if entity @s[tag=elec.htb] run return run function elec:htb/st with entity @s data\n"
       "execute if entity @s[tag=elec.sec] run return run function elec:sec/st with entity @s data")
fn("sec/st",
   "execute if entity @s[tag=elec.ais] run return run function elec:sec/st_ais",
   "execute if entity @s[tag=elec.asi] run return run function elec:sec/st_asi",
   "data modify storage elec:scr v set value {}",
   "execute store result storage elec:scr v.k int 1 run scoreboard players get @s elec.kva",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.pct",
   "execute if score @s elec.st matches 4 run " + ST("DÉFAUT", "red"),
   "execute if score @s elec.st matches 2 run " + ST("DÉMARRAGE", "gold"),
   "execute if score @s elec.st matches 3 run " + ST("REFROID.", "gold"),
   "execute if score @s elec.st matches 0 run " + ST("ARRÊT", "gray"),
   "execute if score @s elec.st matches 1 run " + ST("EN MARCHE", "red"),
   "execute if score @s elec.st matches 1 run return run function elec:sec/sv_pct with storage elec:scr v",
   "function elec:sec/sv_kva with storage elec:scr v")
fn("sec/sv_kva", '$data modify storage elec:sch f.val set value "$(k) kVA"')
fn("sec/sv_pct", '$data modify storage elec:sch f.val set value "charge $(p) %"')
fn("sec/st_ais",
   "execute if score @s elec.st matches 1 run " + ST("I NORMAL", "red"),
   "execute if score @s elec.st matches 0 run " + ST("0 OUVERT", "green"),
   "execute if score @s elec.st matches 2 run " + ST("II SECOURS", "gold"),
   'execute if score @s elec.mo matches 1 run data modify storage elec:sch f.val set value "AUTO"',
   'execute if score @s elec.mo matches 0 run data modify storage elec:sch f.val set value "MANU"',
   'execute if score @s elec.tst matches 1 run data modify storage elec:sch f.val set value "ESSAI"')
fn("sec/st_asi",
   "execute if score @s elec.sig matches 0 run " + ST("ARRÊT", "gray"),
   "execute if score @s elec.sig matches 1 run " + ST("SECTEUR", "red"),
   "execute if score @s elec.sig matches 2 run " + ST("BATTERIE", "gold"),
   "execute if score @s elec.sig matches 3 run " + ST("BATT. VIDE", "red"),
   "execute if score @s elec.sig matches 4 run " + ST("SURCHARGE", "red"),
   "scoreboard players operation #x elec = @s elec.bat",
   "scoreboard players operation #x elec /= #12000 elec",
   "execute store result storage elec:scr v.b int 1 run scoreboard players get #x elec",
   "function elec:sec/sv_bat with storage elec:scr v")
fn("sec/sv_bat", '$data modify storage elec:sch f.val set value "batterie $(b) %"')
fn("sch/id_sec",
   *[f'$execute if entity @s[tag=elec.{t}] run return run data modify storage elec:sch f.id set value "{i}$(net)"'
     for t, i in (("ge", "GE"), ("ais", "INV"), ("asi", "ASI"))])
fpatch("sch/id", '\nexecute if entity @s[tag=elec.htb] run return run function elec:sch/id_htb with entity @s data\n',
       '\nexecute if entity @s[tag=elec.htb] run return run function elec:sch/id_htb with entity @s data\n'
       'execute if entity @s[tag=elec.sec] run return run function elec:sch/id_sec with entity @s data\n')
