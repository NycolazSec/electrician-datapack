# =====================================================================  MV SWITCHGEAR, REMOTE CONTROL, DIRECT WIRING
# Executed by gen_dp.py after indus.py.
#
# 1. Direct wiring: a load (lamp, heater, motor, conveyor, starter) can be fed by its board without a PLC: it runs
#    as soon as the network it is wired on is energised (screwdriver: "⚡ Direct").
# 2. MV cells (tag elec.hta), in the style of the usual air-insulated modular switchboards (no brand). The cells of
#    one MV substation (poste HTA n°P, 1..8) share its busbar.
#      IM  switch-disconnector + earthing switch: links the busbar to the feeder of a primary substation (PS n°S)
#          or to the busbar of another MV substation (loop). Motorised: remote controlled from the desk (ACR).
#      QM  switch + MV fuses + earthing switch: feeds a transformer (the fuses blow on a fault of the transformer).
#      DM  circuit breaker + overcurrent relay I> (threshold, delay): feeds a transformer.
#      CM  voltage transformers: shows the busbar voltage and the power drawn by the substation.
#    Network model: nodes = feeders of the primary substations (hf1..hf8, live when their breaker is closed) and
#    MV busbars (hb1..hb8); each closed IM is an edge between its busbar and its node (feeder or other busbar). A cable
#    is cut if any IM on it is open or earthed (key hk<ck>). Propagation runs until nothing changes, both ways, so a
#    loop can be fed from either end (normally open point). Earthing a live cable = earth fault: the feeder that
#    supplies it trips, then the slow recloser tries once after 15 s.
# 3. Remote control desk (tag elec.acr): opens / closes the primary substations and the motorised IM of the whole
#    network, with a confirmation, alarms and a log. The state of every remote device is mirrored in scores that
#    persist when its chunk is not loaded (hps<S>, hi<P>_<L>, hq<P>_<T>, hm<P>): an order takes effect at once on
#    the mirror and is applied by the device when it is loaded. A primary substation keeps feeding the network when
#    its chunk is not loaded.
from geom import HTA_CELLS, HTA_PIV, HTA_L, HTA_GPIV, HTA_GL, HTA_OPEN, HTA_GOPEN, HTA_Z, HTA_FLAG, hta_bar

R8 = range(1, 9)
LINKS = list(R8) + [10 + p for p in R8]          # link of an IM: 1..8 feeder of PS n°S, 11..18 busbar of poste n°P
ITH = [20, 40, 60, 80, 100, 150, 200, 300]       # DM: threshold I> (0.1 A)
TDL = [4, 10, 20, 40]                            # DM: delay (ticks)
HTA_OBJ = ["elec.dir", "elec.gnd", "elec.tc", "elec.lnk", "elec.ith", "elec.tdl", "elec.mst", "elec.rcmd", "elec.rtm",
           "elec.rnb", "elec.cut", "elec.live", "elec.lsrc", "elec.acrr"]
F["data/elec/function/grid/init.mcfunction"] += "".join(f"scoreboard objectives add {o} dummy\n" for o in HTA_OBJ) + \
    "".join(f"scoreboard players set #{c} elec {c}\n" for c in (6, 24, 60, 3464)) + \
    "scoreboard objectives add elec.acr trigger\n"
QD0 = "@e[type=minecraft:marker,tag=elec.qmdm"   # open selectors (to add arguments) and closed ones
CELLS0 = "@e[type=minecraft:marker,tag=elec.hta"
IMS0 = "@e[type=minecraft:marker,tag=elec.im"
QD, CELLS, IMS = QD0 + "]", CELLS0 + "]", IMS0 + "]"
NEAR = "@a[distance=..24]"


def lit(block, on):
    b = "{sky:15,block:15}" if on else "{sky:0,block:0}"
    return f'{{block_state:{{id:"minecraft:{block}"}},brightness:{b}}}'


def body(text, color="white", **kw):
    """one line of a dialog body"""
    return {"type": "minecraft:plain_message", "width": 320, "contents": dict({"text": text, "color": color}, **kw)}


def act(label, color, cmd, tip=None, w=150):
    a = {"label": {"text": label, "color": color}, "width": w, "action": {"type": "minecraft:run_command", "command": f"trigger elec.acr set {cmd}"}}
    if tip:
        a["tooltip"] = {"text": tip}
    return a


def app_to(store, value):
    return f"data modify storage {store} append value {snbt(value) if not isinstance(value, str) else value}"


# =====================================================================  1. DIRECT WIRING (no PLC)
F["data/elec/function/dev/rdout.mcfunction"] += "execute if score @s elec.dir matches 1 run scoreboard players operation @s elec.sig = @s elec.pwr\n"
F["data/elec/function/drv/cmd.mcfunction"] += "execute if score @s elec.dir matches 1 run scoreboard players set #cmd elec 1\n"
DIRB = bc("⚡ Direct", 19, "gold", "Sans automate : l'appareil fonctionne dès que le disjoncteur du coffret de son réseau (ligne 1) est fermé", 60)
DIR_IDX = {"out": len(cfgQOD)}
F["data/elec/function/init/ui.mcfunction"] += f"data modify storage elec:tok cfgQOD set value {snbt(cfgQOD + [DIRB])}\n"
for _t in DRIVES:
    _acts = CFG_DRV[_t][:-1] + [DIRB, CFG_DRV[_t][-1]]
    DIR_IDX[_t] = len(_acts) - 2
    F["data/elec/function/init/ui.mcfunction"] += f"data modify storage elec:tok cfg_{_t} set value {snbt(_acts)}\n"
patch("ui/cfg_ch", "scoreboard players remove @s elec.ch 11", "scoreboard players remove @s elec.ch 11\nscoreboard players set @s elec.dir 0")
fn("ui/cfg_dir",
   "execute unless entity @s[tag=elec.out,tag=!elec.v24] unless entity @s[tag=elec.drv] run return 0",
   "scoreboard players set @s elec.dir 1",
   "scoreboard players operation #net elec = @s elec.net",
   "function elec:lbl/upd")
patch("ui/cfg_apply2", "execute if score #val elec matches 81..88 run scoreboard players remove #val elec 80",
      "execute if score #val elec matches 19 run function elec:ui/cfg_dir\n"
      "execute if entity @s[tag=elec.source] if score #val elec matches 81..88 run function elec:hta/src_forget with entity @s data\n"
      "execute if entity @s[tag=elec.hta] run function elec:hta/forget with entity @s data\n"
      "execute if score #val elec matches 81..88 run scoreboard players remove #val elec 80")
F["data/elec/function/ui/cfg_apply2.mcfunction"] += "execute if entity @s[tag=elec.hta] run function elec:hta/cfg\n"
patch("ui/t_cfg", "execute if score #val elec matches 11..18 run return run function elec:ui/cfg_msg",
      "execute if score #val elec matches 11..18 run return run function elec:ui/cfg_msg\n"
      "execute if score #val elec matches 19 run return run function elec:ui/cfg_msg_dir")
fn("ui/cfg_msg_dir", tell("@s", tc("✔ Câblé en direct sur le réseau n°", "green"), sc("#net"),
                          tc(" (sans automate) : l'appareil fonctionne dès que le disjoncteur du coffret est fermé.", "green")))
patch("lbl/upd", "execute if entity @s[tag=elec.out] if score @s elec.dep matches 1.. run function elec:lbl/out_d with entity @s data",
      "execute if entity @s[tag=elec.out] if score @s elec.dep matches 1.. run function elec:lbl/out_d with entity @s data\n"
      "execute if entity @s[tag=elec.out] if score @s elec.dir matches 1 run function elec:lbl/out_dir with entity @s data")
fn("lbl/out_dir", '$' + LBLSEL + ' {text:"Réseau $(net) · direct",color:"black"}',
   "execute if score @s elec.dep matches 1.. run function elec:lbl/out_dird with entity @s data")
fn("lbl/out_dird", '$' + LBLSEL + ' {text:"Réseau $(net) · direct · D$(dep)",color:"black"}')
patch("drv/marks", "scoreboard players set @s elec.last -1",
      "execute if score @s elec.dir matches 1 run function elec:drv/mk_dir with storage elec:scr v\nscoreboard players set @s elec.last -1")
fn("drv/mk_dir", "$execute " + TSEL.format(tag="lbl") + ' {text:"Réseau $(net) · direct$(d)",color:"black"}')
# wiring hints of the outputs and starters
_co = F["data/elec/function/ui/cfg_open.mcfunction"]
_h1 = "qui alimente l'appareil.\""
_h2 = "Violet : départ de l'armoire.\""
assert _co.count(_h1) == 1 and _co.count(_h2) == len(DRIVES)
F["data/elec/function/ui/cfg_open.mcfunction"] = _co.replace(_h1, "qui alimente l'appareil · ⚡ Direct : sans automate, sur le tableau de son réseau.\"").replace(
    _h2, "Violet : départ de l'armoire · ⚡ Direct : sans automate, sur le tableau de son réseau.\"")
# no PLC around when the device is placed: wired direct on the nearest board
patch("place/setup", "execute if entity @s[tag=elec.drv] run function elec:place/def_drv",
      "execute if entity @s[tag=elec.drv] run function elec:place/def_drv\n"
      "execute if entity @s[tag=elec.out,tag=!elec.v24] run function elec:place/def_dir\n"
      "execute if entity @s[tag=elec.drv] run function elec:place/def_dir")
fn("place/def_dir",
   "scoreboard players set @s elec.dir 0",
   "execute if entity @e[type=minecraft:marker,tag=elec.api,tag=!elec.new,distance=..48] run return 0",
   "scoreboard players set @s elec.dir 1",
   "execute as @e[type=minecraft:marker,tag=elec.cof,tag=!elec.new,sort=nearest,limit=1,distance=..48] run scoreboard players operation #n elec = @s elec.net",
   "scoreboard players operation @s elec.net = #n elec",
   "execute store result entity @s data.net int 1 run scoreboard players get #n elec",
   "execute as @a[tag=elec.placer] run " + tell("@s", tc("Pas d'automate à proximité : appareil câblé en direct sur le réseau n°", "gold"), sc("#n"),
                                                tc(" (il fonctionne dès que le disjoncteur du coffret est fermé). Schéma : brancher sur une sortie d'automate.", "gray")))

# =====================================================================  2. TICK HOOKS
patch("tick", "function elec:bus/reset",
      "execute as @e[type=minecraft:marker,tag=elec.source] at @s run function elec:hta/src_tick with entity @s data\n"
      "function elec:hta/rec\n"
      "function elec:bus/reset")
patch("tick", "execute as @e[type=minecraft:marker,tag=elec.source,scores={elec.st=1}] run function elec:grid/src_pub with entity @s data",
      "execute as @e[type=minecraft:marker,tag=elec.source,scores={elec.st=1}] run function elec:grid/src_pub with entity @s data\n"
      "function elec:hta/tick")
patch("tick", "execute as @e[type=minecraft:marker,tag=elec.transfo] at @s run function elec:grid/tr_prot",
      "execute as @e[type=minecraft:marker,tag=elec.transfo] at @s run function elec:grid/tr_prot\n"
      "execute as @e[type=minecraft:marker,tag=elec.dm] at @s run function elec:hta/dm_prot with entity @s data\n"
      "execute as @a[scores={elec.acrr=1..}] at @s run function elec:acr/refresh")
patch("tick", "execute as @a[scores={elec.cfg=1..}] at @s run function elec:ui/t_cfg",
      "execute as @a[scores={elec.cfg=1..}] at @s run function elec:ui/t_cfg\n"
      "execute as @a[scores={elec.acr=1..}] at @s run function elec:acr/t")
patch("tick", "scoreboard players enable @a elec.cfg", "scoreboard players enable @a elec.cfg\nscoreboard players enable @a elec.acr")
F["data/elec/function/bus/reset.mcfunction"] += "".join(
    f"scoreboard players set {h}{n} elec.pw 0\n" for h in ("hb", "hc", "hx", "hy") for n in R8) + "".join(
    # a primary substation keeps feeding the network when its chunk is not loaded (state mirrored in hps<S>)
    f"execute if score hps{s} elec.mst matches 2 run scoreboard players set s{s} elec.pw 1\n" for s in R8)
patch("grid/slow", "execute as @e[type=minecraft:marker,tag=elec.cpi] at @s run function elec:cpi/vis",
      "execute as @e[type=minecraft:marker,tag=elec.cpi] at @s run function elec:cpi/vis\n"
      "execute as @e[type=minecraft:marker,tag=elec.dm] at @s run function elec:hta/dm_stat with entity @s data\n"
      "execute as @e[type=minecraft:marker,tag=elec.cm] at @s run function elec:hta/cm_stat with entity @s data\n"
      "execute as @e[type=minecraft:marker,tag=elec.acr] at @s if entity @a[distance=..16] run function elec:acr/screen")

# =====================================================================  3. PRIMARY SUBSTATIONS: mirror, remote orders, slow recloser
fn("hta/src_tick",
   "$execute if score hps$(net) elec.rcmd matches 1.. run function elec:hta/src_rc with entity @s data",
   "scoreboard players operation #m elec = @s elec.st",
   "scoreboard players add #m elec 1",
   "execute if score @s elec.lock matches 1.. run scoreboard players add #m elec 10",
   # tripped here (arc on the substation): alarm; closed here by hand: the recloser is armed again
   "$execute if score #m elec matches 3 unless score hps$(net) elec.mst matches 3 run function elec:acr/alarm_ps {s:$(net)}",
   "$execute if score #m elec matches 2 unless score hps$(net) elec.mst matches 2 run scoreboard players set hps$(net) elec.rnb 0",
   "$scoreboard players operation hps$(net) elec.mst = #m elec")
fn("hta/src_rc",
   "$scoreboard players operation #rc elec = hps$(net) elec.rcmd",
   "$scoreboard players set hps$(net) elec.rcmd 0",
   "execute if score #rc elec matches 1 if score @s elec.st matches 1 run function elec:hta/src_ro",
   "execute if score #rc elec matches 2 unless score @s elec.st matches 1 unless score @s elec.lock matches 1.. run function elec:hta/src_rf",
   "execute if score #rc elec matches 3 if score @s elec.st matches 1 run function elec:hta/src_rt",
   "function elec:grid/src_vis")
fn("hta/src_ro",
   "scoreboard players set @s elec.st 0",
   snd("hta", 1.5, 1, "@a[distance=..24]"),
   tell("@a[distance=..32]", tc("⇄ Téléconduite : ", "aqua", bold=True), tc("le départ HTA du poste source n°", "yellow"), sc("@s", "elec.net"),
        tc(" a été ouvert à distance par l'ACR. Réseau 20 kV hors tension.", "yellow")))
fn("hta/src_rf",
   "scoreboard players set @s elec.st 1",
   "scoreboard players set @s elec.cause 0",
   snd("hta", 1.5, 1, "@a[distance=..24]"),
   snd("mise_sous_tension", 1.2, 1, "@a[distance=..24]"),
   tell("@a[distance=..32]", tc("⇄ Téléconduite : ", "aqua", bold=True), tc("le départ HTA du poste source n°", "yellow"), sc("@s", "elec.net"),
        tc(" a été fermé à distance par l'ACR. Réseau 20 kV sous tension.", "red")))
fn("hta/src_rt",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 4",
   snd("tgbt.trip", 1.5, 0.8, "@a[distance=..32]"),
   "particle minecraft:electric_spark ~ ~1 ~ 0.4 0.4 0.4 0.6 40",
   tell("@a[distance=..32]", tc("⚡ Défaut sur le réseau HTA : ", "gold", bold=True), tc("le départ du poste source n°", "yellow"), sc("@s", "elec.net"),
        tc(" a déclenché (protection de départ).", "yellow")))
fn("hta/src_forget", *[f"$scoreboard players reset hps$(net) elec.{o}" for o in ("mst", "rcmd", "rtm", "rnb")])
patch("grid/src_vis", "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..1.5] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st",
      "function elec:hta/src_vis2 with entity @s data\n"
      "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..1.5] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st")
fn("hta/src_vis2",
   '$execute if score hps$(net) elec.rtm matches 1.. run data modify storage elec:scr st append value {text:"\\n↻ réenclenchement automatique",color:"aqua"}',
   '$execute if score @s elec.st matches 2 if score hps$(net) elec.rnb matches 2.. run data modify storage elec:scr st append value {text:"\\n✖ déclenchement définitif",color:"red"}')
# free number of a new substation: also skip the ones known by the remote control (chunk not loaded)
fn("place/free_src",
   "scoreboard players set #n elec 0",
   [f"execute if score #n elec matches 0 unless entity @e[type=minecraft:marker,tag=elec.source,tag=!elec.new,scores={{elec.net={i}}}] "
    f"unless score hps{i} elec.mst matches 1.. run scoreboard players set #n elec {i}" for i in R8],
   "execute if score #n elec matches 0 run scoreboard players set #n elec 8",
   "scoreboard players set @s elec.heat 0",
   "scoreboard players set @s elec.cause 0")

# trip of a feeder by a fault on the network (as anything): {s}
fn("hta/trip",
   "$execute unless score hps$(s) elec.mst matches 2 run return 0",
   "$scoreboard players set hps$(s) elec.mst 3",
   "$scoreboard players set hps$(s) elec.rcmd 3",
   "$scoreboard players set s$(s) elec.pw 0",
   "scoreboard players set #rn elec 0",
   "$execute if score hps$(s) elec.rnb matches 1.. run scoreboard players set #rn elec 1",
   "$execute if score #rn elec matches 0 run function elec:hta/rec_arm {s:$(s)}",
   "$execute if score #rn elec matches 1 run function elec:hta/rec_def {s:$(s)}")
fn("hta/rec_arm",
   "$scoreboard players set hps$(s) elec.rnb 1",
   "$scoreboard players set hps$(s) elec.rtm 300",
   '$data modify storage elec:scr lg set value {msg:"PS$(s) : déclenchement sur défaut – réenclenchement dans 15 s",c:"gold"}',
   "function elec:acr/log",
   "function elec:acr/alarm")
fn("hta/rec_def",
   "$scoreboard players set hps$(s) elec.rnb 2",
   "$scoreboard players set hps$(s) elec.rtm 0",
   '$data modify storage elec:scr lg set value {msg:"PS$(s) : déclenchement définitif (défaut permanent)",c:"red"}',
   "function elec:acr/log",
   "function elec:acr/alarm")
fn("hta/rec", [x for s in R8 for x in (f"execute if score hps{s} elec.rtm matches 1.. run function elec:hta/rec_dn {{s:{s}}}",
                                          f"execute if score hps{s} elec.rtm matches ..-1 run function elec:hta/rec_up {{s:{s}}}")])
fn("hta/rec_dn",
   "$scoreboard players remove hps$(s) elec.rtm 1",
   "$execute if score hps$(s) elec.rtm matches 0 run function elec:hta/reclose {s:$(s)}")
fn("hta/rec_up",
   "$scoreboard players add hps$(s) elec.rtm 1",
   "$execute if score hps$(s) elec.rtm matches 0 run scoreboard players set hps$(s) elec.rnb 0")
fn("hta/reclose",
   "$scoreboard players set hps$(s) elec.rtm -1200",
   "$execute unless score hps$(s) elec.mst matches 3 run return 0",
   "$scoreboard players set hps$(s) elec.mst 2",
   "$scoreboard players set hps$(s) elec.rcmd 2",
   '$data modify storage elec:scr lg set value {msg:"PS$(s) : réenclenchement automatique",c:"aqua"}',
   "function elec:acr/log",
   "execute as @e[type=minecraft:marker,tag=elec.acr] at @s run " + snd("acr.bip", 1, 0.8, "@a[distance=..16]"))

# =====================================================================  4. MV CELLS: network
fn("hta/tick",
   [f"scoreboard players operation hf{s} elec.pw = s{s} elec.pw" for s in R8],
   [f"scoreboard players set hf{s} elec.src {s}" for s in R8],
   f"execute as {CELLS} at @s run function elec:hta/a with entity @s data",
   "scoreboard players set #it elec 0",
   "function elec:hta/pass",
   # a feeder energised through a loop also feeds the transformers wired directly on its substation
   [f"scoreboard players operation s{s} elec.pw = hf{s} elec.pw" for s in R8],
   f"execute as {IMS0},scores={{elec.st=1}}] run function elec:hta/mark with entity @s data",
   f"execute as {IMS0},scores={{elec.gnd=1}}] at @s run function elec:hta/gchk with entity @s data",
   f"execute as {QD} run function elec:hta/gate with entity @s data",
   [[f"execute if score hc{p} elec.pw matches 1.. store result score hm{p} elec.mst run scoreboard players get hb{p} elec.pw",
     f"execute if score hc{p} elec.pw matches 1.. run scoreboard players add hm{p} elec.mst 1"] for p in R8],
   f"execute as {CELLS} at @s run function elec:hta/vis with entity @s data")
# phase A, every cell: count, remote orders, mirror, cut cables
fn("hta/a",
   "$scoreboard players add hc$(net) elec.pw 1",
   "execute if entity @s[tag=elec.im] run function elec:hta/a_im with entity @s data",
   "execute if entity @s[tag=elec.qmdm] run function elec:hta/a_qd with entity @s data")
fn("hta/a_im",
   "$execute if score hi$(net)_$(lk) elec.rcmd matches 1.. run function elec:hta/im_rc with entity @s data",
   "scoreboard players operation #m elec = @s elec.st",
   "scoreboard players add #m elec 1",
   "execute if score @s elec.gnd matches 1 run scoreboard players set #m elec 3",
   "execute if score @s elec.lock matches 1.. run scoreboard players add #m elec 10",
   "execute unless score @s elec.tc matches 1 run scoreboard players add #m elec 100",
   "$scoreboard players operation hi$(net)_$(lk) elec.mst = #m elec",
   "$execute unless score @s elec.st matches 1 run scoreboard players operation hk$(ck) elec.cut = #tick elec",
   "$execute if score @s elec.gnd matches 1 run scoreboard players operation hk$(ck) elec.cut = #tick elec")
fn("hta/a_qd",
   "$scoreboard players set hx$(tr) elec.pw 1",
   "scoreboard players operation #m elec = @s elec.st",
   "scoreboard players add #m elec 1",
   "execute if score @s elec.st matches 2..3 run scoreboard players add #m elec 1",
   "execute if score @s elec.gnd matches 1 run scoreboard players set #m elec 3",
   "execute if score @s elec.lock matches 1.. run scoreboard players add #m elec 10",
   "execute if entity @s[tag=elec.dm] run scoreboard players add #m elec 100",
   "$execute if entity @s[tag=elec.qm] run scoreboard players operation hq$(net)_$(tr) elec.mst = #m elec",
   "$execute if entity @s[tag=elec.dm] run scoreboard players operation hd$(net)_$(tr) elec.mst = #m elec")
# phase B: propagation through the closed IM, until nothing changes
fn("hta/pass",
   "scoreboard players set #chg elec 0",
   f"execute as {IMS0},scores={{elec.st=1}}] run function elec:hta/p with entity @s data",
   "scoreboard players add #it elec 1",
   "execute if score #chg elec matches 1 if score #it elec matches ..16 run function elec:hta/pass")
fn("hta/p",
   "$execute if score hk$(ck) elec.cut = #tick elec run return 0",
   '$execute if score $(nx) elec.pw matches 1 unless score hb$(net) elec.pw matches 1 run function elec:hta/en {a:"hb$(net)",b:"$(nx)"}',
   '$execute if score hb$(net) elec.pw matches 1 unless score $(nx) elec.pw matches 1 run function elec:hta/en {a:"$(nx)",b:"hb$(net)"}')
fn("hta/en",
   "$scoreboard players set $(a) elec.pw 1",
   "$scoreboard players operation $(a) elec.src = $(b) elec.src",
   "scoreboard players set #chg elec 1")
# phase C: live cables (closed IM on a live busbar), earth faults, transformers fed by QM / DM
fn("hta/mark",
   "$execute unless score hb$(net) elec.pw matches 1 run return 0",
   "$scoreboard players operation hk$(ck) elec.live = #tick elec",
   "$scoreboard players operation hk$(ck) elec.lsrc = hb$(net) elec.src")
fn("hta/gchk",
   "scoreboard players set #fs elec 0",
   "$execute if score @s elec.lnk matches 1..8 if score hf$(lk) elec.pw matches 1 run scoreboard players operation #fs elec = hf$(lk) elec.src",
   "$execute if score hk$(ck) elec.live = #tick elec run scoreboard players operation #fs elec = hk$(ck) elec.lsrc",
   "execute if score #fs elec matches 1.. run function elec:hta/gfault")
fn("hta/gfault",
   "function elec:grid/cc_fx_big",
   "execute store result storage elec:scr fs.s int 1 run scoreboard players get #fs elec",
   "execute store result storage elec:scr fs.p int 1 run scoreboard players get @s elec.net",
   "function elec:hta/gmsg with storage elec:scr fs",
   "function elec:hta/trip with storage elec:scr fs")
fn("hta/gmsg", "$" + tell("@a[distance=..32]", tc("⚡ Défaut à la terre ! ", "red", bold=True),
                          tc("Le sectionneur de terre d'une cellule du poste HTA n°$(p) a été fermé sur un câble sous tension : "
                             "le départ du poste source n°$(s) déclenche. ", "gold"),
                          tc("Vérifiez toujours l'absence de tension (voyants VPIS, VAT HT) avant de mettre à la terre.", "yellow")))
fn("hta/gate", "$execute if score @s elec.st matches 1 if score hb$(net) elec.pw matches 1 run scoreboard players set hy$(tr) elec.pw 1")
# transformers: fed by their cell when one claims them (hx), else directly by their substation
fn("grid/tr_pub2",
   "$execute if score hx$(net) elec.pw matches 1 run return run execute if score hy$(net) elec.pw matches 1 run scoreboard players set t$(net) elec.pw 1",
   "$execute if score s$(src) elec.pw matches 1 run scoreboard players set t$(net) elec.pw 1")
F["data/elec/function/grid/tr_up.mcfunction"] += (
    "scoreboard players set #xc elec 0\n"
    "$execute if score hx$(net) elec.pw matches 1 run scoreboard players set #xc elec 1\n"
    "$execute if score hx$(net) elec.pw matches 1 store result score #up elec run scoreboard players get hy$(net) elec.pw\n")
_nov = 'execute if score @s elec.st matches 1 if score #up elec matches 0 run '
assert _nov in F["data/elec/function/grid/tr_vis.mcfunction"]
F["data/elec/function/grid/tr_vis.mcfunction"] = F["data/elec/function/grid/tr_vis.mcfunction"].replace(
    _nov, 'execute if score @s elec.st matches 1 if score #up elec matches 0 if score #xc elec matches 1 run '
    + app("⚠ Pas de tension HTA (cellule amont ouverte)", "gold", store="st") + "\n"
    + 'execute if score @s elec.st matches 1 if score #up elec matches 0 unless score #xc elec matches 1 run ', 1)
fn("grid/tr_volt",
   "$execute if score @s elec.st matches 1 if score s$(src) elec.pw matches 1 unless score hx$(net) elec.pw matches 1 run scoreboard players set #volt elec 20000",
   "$execute if score @s elec.st matches 1 if score hy$(net) elec.pw matches 1 run scoreboard players set #volt elec 20000")
# arc on a transformer fed by a cell: its fuses blow (QM) or its breaker trips instantly (DM, I>>)
patch("grid/ht_arc", "execute if entity @s[tag=elec.transfo] run scoreboard players set @s elec.st 3",
      "execute if entity @s[tag=elec.transfo] run function elec:hta/tr_arc with entity @s data\n"
      "execute if entity @s[tag=elec.hta] run function elec:hta/arc with entity @s data")
fn("hta/tr_arc",
   "$execute unless score hx$(net) elec.pw matches 1 run return run scoreboard players set @s elec.st 3",
   f"$execute as {QD0},scores={{elec.tr=$(net),elec.st=1}}] at @s run function elec:hta/blow")
fn("hta/blow",
   "execute if entity @s[tag=elec.dm] run return run function elec:hta/dm_trip {c:2}",
   "scoreboard players set @s elec.st 3",
   snd("fusibles", 1.5, 1, "@a[distance=..32]"),
   "particle minecraft:large_smoke ~ ~0.4 ~ 0.2 0.2 0.2 0.02 10",
   "execute store result storage elec:scr fs.p int 1 run scoreboard players get @s elec.net",
   "execute store result storage elec:scr fs.t int 1 run scoreboard players get @s elec.tr",
   "function elec:hta/blow_msg with storage elec:scr fs")
fn("hta/blow_msg", "$" + tell("@a[distance=..32]", tc("✖ Fusible HTA fondu : ", "red", bold=True),
                              tc("le percuteur a ouvert l'interrupteur de la cellule QM du poste HTA n°$(p) (transformateur n°$(t)).", "gold")))
# arc on a live cell (removed under voltage): the feeder that supplies it trips
fn("hta/arc",
   "scoreboard players set #fs elec 0",
   "$execute if score hb$(net) elec.pw matches 1 run scoreboard players operation #fs elec = hb$(net) elec.src",
   "execute if entity @s[tag=elec.im] run function elec:hta/arc_im with entity @s data",
   "execute if score #fs elec matches 1.. store result storage elec:scr fs.s int 1 run scoreboard players get #fs elec",
   "execute if score #fs elec matches 1.. run function elec:hta/trip with storage elec:scr fs")
fn("hta/arc_im",
   "scoreboard players operation #tk1 elec = #tick elec",
   "scoreboard players remove #tk1 elec 1",
   "$execute if score @s elec.lnk matches 1..8 if score hf$(lk) elec.pw matches 1 run scoreboard players operation #fs elec = hf$(lk) elec.src",
   "$execute if score hk$(ck) elec.live >= #tk1 elec run scoreboard players operation #fs elec = hk$(ck) elec.lsrc")

# ---- remote orders received by a motorised IM
fn("hta/im_rc",
   "$scoreboard players operation #rc elec = hi$(net)_$(lk) elec.rcmd",
   "$scoreboard players set hi$(net)_$(lk) elec.rcmd 0",
   "execute unless score @s elec.tc matches 1 run return 0",
   "execute if score #rc elec matches 1 if score @s elec.st matches 1 unless score @s elec.lock matches 1.. run function elec:hta/im_ro",
   "execute if score #rc elec matches 2 if score @s elec.st matches 0 unless score @s elec.gnd matches 1 unless score @s elec.lock matches 1.. run function elec:hta/im_rf")
fn("hta/im_ro",
   "scoreboard players set @s elec.st 0",
   snd("omt", 1.2, 1, NEAR),
   tell("@a[distance=..16]", tc("⇄ Téléconduite : ", "aqua", bold=True), tc("l'interrupteur télécommandé du poste HTA n°", "yellow"), sc("@s", "elec.net"),
        tc(" s'ouvre à distance (ordre de l'ACR).", "yellow")))
fn("hta/im_rf",
   "scoreboard players set @s elec.st 1",
   snd("omt", 1.2, 1, NEAR),
   tell("@a[distance=..16]", tc("⇄ Téléconduite : ", "aqua", bold=True), tc("l'interrupteur télécommandé du poste HTA n°", "yellow"), sc("@s", "elec.net"),
        tc(" se ferme à distance (ordre de l'ACR).", "red")))

# =====================================================================  5. MV CELLS: displays
def _sw(tag, piv, length, a):
    c = hta_bar(piv, length, a) + (HTA_Z,)
    return f'{BSEL.format(tag=tag)} {{start_interpolation:0,transformation:{block_tf(c, (0.022, length, 0.006), quat_axis((0, 0, 1), a))}}}'


fn("hta/vis",
   "scoreboard players set #vk elec 0",
   "execute if score @s elec.st matches 1 run scoreboard players add #vk elec 1",
   "execute if score @s elec.st matches 2..3 run scoreboard players add #vk elec 2",
   "execute if score @s elec.gnd matches 1 run scoreboard players add #vk elec 4",
   "scoreboard players set #vp elec 0",
   "execute if entity @s[tag=elec.im] run function elec:hta/vp_im with entity @s data",
   "$execute if entity @s[tag=elec.qmdm] if score hy$(tr) elec.pw matches 1 run scoreboard players set #vp elec 1",
   "$execute if entity @s[tag=elec.cm] if score hb$(net) elec.pw matches 1 run scoreboard players set #vp elec 1",
   "execute if score #vp elec matches 1 run scoreboard players add #vk elec 8",
   "execute if score @s elec.lock matches 1.. run scoreboard players add #vk elec 16",
   "execute unless score @s elec.last = #vk elec run function elec:hta/redraw")
fn("hta/vp_im",
   "$execute if score @s elec.lnk matches 1..8 if score hf$(lk) elec.pw matches 1 run scoreboard players set #vp elec 1",
   "$execute if score hk$(ck) elec.live = #tick elec run scoreboard players set #vp elec 1")
fn("hta/redraw",
   "scoreboard players operation @s elec.last = #vk elec",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute if score @s elec.st matches 1 " + _sw("sw", HTA_PIV, HTA_L, 0),
   "execute unless score @s elec.st matches 1 " + _sw("sw", HTA_PIV, HTA_L, HTA_OPEN),
   "execute if score @s elec.gnd matches 1 " + _sw("es", HTA_GPIV, HTA_GL, 0),
   "execute unless score @s elec.gnd matches 1 " + _sw("es", HTA_GPIV, HTA_GL, HTA_GOPEN),
   f"execute if score @s elec.st matches 1 {BSEL.format(tag='lens')} {lit('red_concrete', True)}",
   f"execute if score @s elec.st matches 0 {BSEL.format(tag='lens')} {lit('lime_concrete', True)}",    # mechanical flag: always visible
   f"execute if score @s elec.st matches 2..3 {BSEL.format(tag='lens')} {lit('orange_concrete', True)}",
   f"execute if score #vp elec matches 1 {BSEL.format(tag='vp')} {lit('red_concrete', True)}",
   f"execute if score #vp elec matches 0 {BSEL.format(tag='vp')} {lit('gray_concrete', False)}",
   "function elec:hta/lbl")
fn("hta/lbl",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute if entity @s[tag=elec.im] if score @s elec.lnk matches 1..8 run function elec:hta/lb_if with entity @s data",
   "execute if entity @s[tag=elec.im] if score @s elec.lnk matches 11..18 run function elec:hta/lb_ih with entity @s data",
   "execute if entity @s[tag=elec.qm] run function elec:hta/lb_q with entity @s data",
   "execute if entity @s[tag=elec.dm] run function elec:hta/lb_d with entity @s data",
   "execute if entity @s[tag=elec.cm] run function elec:hta/lb_c with entity @s data",
   'execute if entity @s[tag=elec.im] if score @s elec.tc matches 1 run data modify storage elec:scr lb append value {text:"\\n⇄ télécommandée",color:"#1a4a9a"}',
   'execute if score @s elec.gnd matches 1 run data modify storage elec:scr lb append value {text:"\\nà la terre (MALT)",color:"#7a5a00"}',
   'execute if score @s elec.lock matches 1.. run data modify storage elec:scr lb append value {text:"\\n⚠ CONSIGNÉE",color:"#b00000",bold:true}',
   "execute as @e[type=minecraft:text_display,tag=elec.lbl,distance=..2] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr lb")
for _n, _txt in (("lb_if", "Poste $(net) · IM ↔ PS$(lk)"), ("lb_ih", "Poste $(net) · IM ↔ poste $(lp)"), ("lb_q", "Poste $(net) · QM → TR$(tr)"),
                 ("lb_d", "Poste $(net) · DM → TR$(tr)"), ("lb_c", "Poste $(net) · mesure")):
    fn(f"hta/{_n}", f'$data modify storage elec:scr lb set value [{{text:"{_txt}",color:"black"}}]')
patch("lbl/upd", "execute if entity @s[tag=elec.api] run function elec:plc/leds",
      "execute if entity @s[tag=elec.api] run function elec:plc/leds\n"
      "execute if entity @s[tag=elec.hta] run scoreboard players set @s elec.last -1\n"
      "execute if entity @s[tag=elec.hta] run function elec:hta/lbl\n"
      "execute if entity @s[tag=elec.acr] run function elec:acr/screen")
patch("grid/vis_any", "execute if entity @s[tag=elec.cpi] run function elec:cpi/vis",
      "execute if entity @s[tag=elec.cpi] run function elec:cpi/vis\n"
      "execute if entity @s[tag=elec.hta] run scoreboard players set @s elec.last -1")


# power of a substation: #sp (VA), sum of the transformers fed by its QM / DM; poste in #p
def _sum_p():
    return ["scoreboard players set #sp elec 0",
            f"execute as {QD} if score @s elec.net = #p elec run function elec:hta/sum_add with entity @s data"]


fn("hta/sum_add", "$execute if score hy$(tr) elec.pw matches 1 run scoreboard players operation #sp elec += t$(tr) elec.load")
# measuring cell: busbar voltage (20.6 kV at no load, -0.1 kV per 200 kVA) and power
fn("hta/cm_calc",
   "scoreboard players operation #p elec = @s elec.net",
   _sum_p(),
   "scoreboard players operation #u elec = #sp elec",
   "scoreboard players operation #u elec /= #100000 elec",
   "scoreboard players operation #u elec /= #2 elec",
   "scoreboard players remove #u elec 206",
   "scoreboard players operation #u elec *= #-1 elec",
   "$execute unless score hb$(net) elec.pw matches 1 run scoreboard players set #u elec 0",
   "scoreboard players operation #s elec = #sp elec",
   "scoreboard players operation #s elec /= #1000 elec",
   dec("#u elec", "ua", "ub"),
   "execute store result storage elec:scr v.s int 1 run scoreboard players get #s elec")
F["data/elec/function/grid/init.mcfunction"] += "scoreboard players set #-1 elec -1\n"
fn("hta/cm_stat",
   "scoreboard players operation #uid elec = @s elec.uid",
   "function elec:hta/cm_calc with entity @s data",
   "function elec:hta/cm_stat2 with storage elec:scr v")
fn("hta/cm_stat2", "$execute " + TSEL.format(tag="stat") + ' [{text:"U $(ua),$(ub) kV",color:"#70ff80"},{text:"\\nS $(s) kVA",color:"#a0d0a0"}]')
fn("hta/cm_info",
   "function elec:hta/cm_calc with entity @s data",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.net",
   "function elec:hta/cm_info2 with storage elec:scr v")
fn("hta/cm_info2", "$" + bar(ACTOR, "Mesure du poste HTA n°$(p) : U = $(ua),$(ub) kV entre phases · S = $(s) kVA appelés", "aqua"))
# breaker cell: relay display
fn("hta/dm_stat",
   "scoreboard players operation #uid elec = @s elec.uid",
   dec("@s elec.amp", "ia", "ib"), dec("@s elec.ith", "ra", "rb"),
   "execute if score @s elec.st matches 2 run return run execute " + TSEL.format(tag="stat") +
   ' [{text:"DÉCL.",color:"#ff5040",bold:true},{text:"\\nrelais I>",color:"#ff9080",bold:false}]',
   "function elec:hta/dm_stat2 with storage elec:scr v")
fn("hta/dm_stat2", "$execute " + TSEL.format(tag="stat") + ' [{text:"I $(ia),$(ib) A",color:"#70ff80"},{text:"\\nI> $(ra),$(rb) A",color:"#a0d0a0"}]')

# =====================================================================  6. MV CELLS: protection of the breaker cell
fn("hta/dm_prot",
   "scoreboard players set @s elec.amp 0",
   "$execute unless score hy$(tr) elec.pw matches 1 run return run scoreboard players set @s elec.tmr 0",
   "$scoreboard players operation #wm elec = t$(tr) elec.l1",
   "$scoreboard players operation #wm elec > t$(tr) elec.l2",
   "$scoreboard players operation #wm elec > t$(tr) elec.l3",
   "scoreboard players operation #wm elec *= #3 elec",
   "scoreboard players operation #wm elec /= #3464 elec",          # S / (√3 × 20 kV), in 0.1 A
   "scoreboard players operation @s elec.amp = #wm elec",
   "execute if score @s elec.amp > @s elec.ith run scoreboard players add @s elec.tmr 1",
   "execute unless score @s elec.amp > @s elec.ith run scoreboard players set @s elec.tmr 0",
   "execute if score @s elec.tmr >= @s elec.tdl run function elec:hta/dm_trip {c:1}")
fn("hta/dm_trip",
   "scoreboard players set @s elec.st 2",
   "$scoreboard players set @s elec.cause $(c)",
   "scoreboard players set @s elec.tmr 0",
   snd("tgbt.trip", 1.3, 0.9, "@a[distance=..32]"),
   snd("relais", 0.8, 0.8, "@a[distance=..16]"),
   "particle minecraft:electric_spark ~ ~1 ~ 0.3 0.3 0.2 0.3 16",
   "data modify storage elec:scr dm set value {}",
   "execute store result storage elec:scr dm.p int 1 run scoreboard players get @s elec.net",
   "execute store result storage elec:scr dm.t int 1 run scoreboard players get @s elec.tr",
   dec("@s elec.amp", "a", "b"), dec("@s elec.ith", "r", "q"),
   "data modify storage elec:scr dm.a set from storage elec:scr v.a",
   "data modify storage elec:scr dm.b set from storage elec:scr v.b",
   "data modify storage elec:scr dm.r set from storage elec:scr v.r",
   "data modify storage elec:scr dm.q set from storage elec:scr v.q",
   "execute if score @s elec.cause matches 1 run function elec:hta/dm_msg1 with storage elec:scr dm",
   "execute if score @s elec.cause matches 2 run function elec:hta/dm_msg2 with storage elec:scr dm",
   "scoreboard players set @s elec.last -1")
fn("hta/dm_msg1",
   "$" + tell("@a[distance=..32]", tc("⚡ Relais de protection I> : ", "gold", bold=True),
              tc("la cellule disjoncteur du poste HTA n°$(p) a déclenché (I = $(a),$(b) A > I> = $(r),$(q) A). Transformateur n°$(t) hors tension. ", "yellow"),
              tc("Seuil trop bas ? Réglez I> au-dessus du courant HTA du transformateur à pleine charge (tournevis).", "gray")),
   '$data modify storage elec:scr lg set value {msg:"Poste $(p) : DM → TR$(t) déclenché (I>)",c:"gold"}',
   "function elec:acr/log")
fn("hta/dm_msg2",
   "$" + tell("@a[distance=..32]", tc("⚡ Court-circuit HTA : ", "red", bold=True),
              tc("déclenchement instantané (I>>) de la cellule disjoncteur du poste HTA n°$(p). Transformateur n°$(t) hors tension.", "yellow")),
   '$data modify storage elec:scr lg set value {msg:"Poste $(p) : DM → TR$(t) déclenché (I>> court-circuit)",c:"red"}',
   "function elec:acr/log")

# =====================================================================  7. MV CELLS: operation (right click), interlocks
patch("comp/use", "execute if entity @s[tag=elec.drv] run return run function elec:use/drv",
      "execute if entity @s[tag=elec.hta] run return run function elec:use/hta\n"
      "execute if entity @s[tag=elec.acr] run return run function elec:use/acr\n"
      "execute if entity @s[tag=elec.drv] run return run function elec:use/drv")
fn("use/hta",
   "execute if entity @s[tag=elec.cm] run return run function elec:hta/cm_info with entity @s data",
   "scoreboard players set #sn elec 0",
   f"execute if entity @a[tag=elec.actor,limit=1,predicate={SNEAK}] run scoreboard players set #sn elec 1",
   "execute if score #sn elec matches 1 run return run function elec:hta/malt",
   "execute if score @s elec.st matches 3 run return run function elec:hta/fuses",
   "execute if score @s elec.st matches 2 run return run function elec:hta/dm_reset",
   "execute if score @s elec.st matches 1 run return run function elec:hta/open",
   "function elec:hta/close")
LOCKED = tell(ACTOR, tc("⚠ CELLULE CONSIGNÉE ", "red", bold=True), tc("– le cadenas bloque les manœuvres (sur place et à distance).", "red"))
fn("hta/open",
   "execute if score @s elec.lock matches 1.. run return run " + LOCKED,
   "scoreboard players set @s elec.st 0",
   "execute if entity @s[tag=elec.dm] run " + snd("tgbt.off", 1.2, 0.9, NEAR),
   "execute unless entity @s[tag=elec.dm] run " + snd("hta", 1.2, 1, NEAR),
   "execute if entity @s[tag=elec.dm] run " + bar(ACTOR, "Disjoncteur HTA ouvert (O) – transformateur hors tension", "green"),
   "execute unless entity @s[tag=elec.dm] run " + bar(ACTOR, "Interrupteur HTA ouvert (O)", "green"))
fn("hta/close",
   "execute if score @s elec.gnd matches 1 run return run " + tell(
       ACTOR, tc("⚠ Verrouillage : ", "red", bold=True), tc("le sectionneur de terre est fermé. Ouvrez-le d'abord (Maj + clic droit).", "red")),
   "execute if score @s elec.lock matches 1.. run return run " + LOCKED,
   "scoreboard players set @s elec.st 1",
   "execute if entity @s[tag=elec.dm] run " + snd("tgbt.on", 1.2, 0.9, NEAR),
   "execute unless entity @s[tag=elec.dm] run " + snd("hta", 1.2, 1, NEAR),
   "execute if entity @s[tag=elec.dm] run " + bar(ACTOR, "Disjoncteur HTA fermé (I)", "red"),
   "execute unless entity @s[tag=elec.dm] run " + bar(ACTOR, "Interrupteur HTA fermé (I)", "red"))
fn("hta/malt",
   "execute if score @s elec.lock matches 1.. run return run " + LOCKED,
   "execute if score @s elec.st matches 1 run return run " + tell(
       ACTOR, tc("⚠ Verrouillage : ", "red", bold=True), tc("l'appareil est fermé. Ouvrez-le avant de manœuvrer le sectionneur de terre.", "red")),
   "execute if score @s elec.gnd matches 1 run return run function elec:hta/malt_off",
   "scoreboard players set @s elec.gnd 1",
   snd("malt", 1.2, 1, NEAR),
   bar(ACTOR, "Sectionneur de terre fermé : câble mis à la terre et en court-circuit (MALT-CC)", "yellow"))
fn("hta/malt_off",
   "scoreboard players set @s elec.gnd 0",
   snd("malt", 1.2, 1.15, NEAR),
   bar(ACTOR, "Sectionneur de terre ouvert", "gray"))
fn("hta/fuses",
   "execute unless score @s elec.gnd matches 1 run return run " + tell(
       ACTOR, tc("✖ Fusible HTA fondu : ", "red", bold=True),
       tc("le percuteur a ouvert l'interrupteur. Mettez la cellule à la terre (Maj + clic droit) avant d'ouvrir le compartiment des fusibles.", "gold")),
   "scoreboard players set @s elec.st 0",
   snd("tournevis", 1, 0.8),
   tell(ACTOR, tc("✔ Fusibles HTA remplacés ", "green"), tc("(les trois, même si un seul a fondu). Ouvrez le sectionneur de terre puis refermez l'interrupteur.", "gray")))
fn("hta/dm_reset",
   "scoreboard players set @s elec.st 0",
   "scoreboard players set @s elec.cause 0",
   "scoreboard players set @s elec.tmr 0",
   snd("bouton.on", 0.8),
   tell(ACTOR, tc("Disjoncteur HTA réarmé (ouvert). ", "yellow"), tc("Cherchez la cause du déclenchement avant de refermer !", "gray")))

# ---- tools
patch("comp/volt", "execute if entity @s[tag=elec.transfo] run return run function elec:grid/tr_volt with entity @s data",
      "execute if entity @s[tag=elec.transfo] run return run function elec:grid/tr_volt with entity @s data\n"
      "execute if entity @s[tag=elec.hta] run return run function elec:hta/volt with entity @s data")
fn("hta/volt",
   "$execute if score hb$(net) elec.pw matches 1 run scoreboard players set #volt elec 20000",
   "$execute if entity @s[tag=elec.qmdm] if score hy$(tr) elec.pw matches 1 run scoreboard players set #volt elec 20000",
   "execute if entity @s[tag=elec.im] run function elec:hta/volt_im with entity @s data")
fn("hta/volt_im",
   "scoreboard players operation #tk1 elec = #tick elec",
   "scoreboard players remove #tk1 elec 1",
   "$execute if score @s elec.lnk matches 1..8 if score hf$(lk) elec.pw matches 1 run scoreboard players set #volt elec 20000",
   "$execute if score hk$(ck) elec.live >= #tk1 elec run scoreboard players set #volt elec 20000")
patch("tool/multi", 'execute if entity @s[tag=elec.pc] run',
      'execute if entity @s[tag=elec.hta] run ' + bar(ACTOR, "Multimètre : interdit en HTA ! Lisez les voyants VPIS ou utilisez la VAT HT.", "red") + "\n"
      'execute if entity @s[tag=elec.pc] run')
patch("tool/cadenas", "unless entity @s[tag=elec.dmot] run return run",
      "unless entity @s[tag=elec.dmot] unless entity @s[tag=elec.hta,tag=!elec.cm] run return run")
patch("tool/pince", "execute if entity @s[tag=elec.drv] run return run function elec:tool/pince_drv",
      "execute if entity @s[tag=elec.hta] run return run function elec:hta/pince with entity @s data\n"
      "execute if entity @s[tag=elec.drv] run return run function elec:tool/pince_drv")
fn("hta/pince",
   "scoreboard players operation #p elec = @s elec.net",
   _sum_p(),
   "execute if entity @s[tag=elec.qmdm] run scoreboard players set #sp elec 0",
   "$execute if entity @s[tag=elec.qmdm] if score hy$(tr) elec.pw matches 1 run scoreboard players operation #sp elec = t$(tr) elec.load",
   "scoreboard players operation #i elec = #sp elec",
   "scoreboard players operation #i elec /= #3464 elec",
   "scoreboard players operation #s elec = #sp elec",
   "scoreboard players operation #s elec /= #1000 elec",
   dec("#i elec", "ia", "ib"),
   "execute store result storage elec:scr v.s int 1 run scoreboard players get #s elec",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.net",
   "execute if entity @s[tag=elec.qmdm] run function elec:hta/pince_t with storage elec:scr v",
   "execute unless entity @s[tag=elec.qmdm] run function elec:hta/pince_p with storage elec:scr v")
fn("hta/pince_t", "$" + bar(ACTOR, "Tores de la cellule : I = $(ia),$(ib) A par phase côté 20 kV · transformateur : $(s) kVA", "aqua"))
fn("hta/pince_p", "$" + bar(ACTOR, "Tores : I = $(ia),$(ib) A par phase côté 20 kV · poste HTA n°$(p) : $(s) kVA", "aqua"))
patch("grid/water", "execute if entity @s[tag=elec.pc] run return 0",
      "execute if entity @s[tag=elec.hta] run return 0\nexecute if entity @s[tag=elec.acr] run return 0\nexecute if entity @s[tag=elec.pc] run return 0")
patch("tool/tournevis", "scoreboard players operation #uid elec = @s elec.uid",
      "execute if entity @s[tag=elec.acr] run return run function elec:use/acr\nscoreboard players operation #uid elec = @s elec.uid")

# =====================================================================  8. MV CELLS: placement, removal, settings
fn("hta/key",
   "execute store result entity @s data.lk int 1 run scoreboard players get @s elec.lnk",
   "execute if score @s elec.lnk matches 1..8 run function elec:hta/key_f with entity @s data",
   "execute if score @s elec.lnk matches 11..18 run function elec:hta/key_h")
fn("hta/key_f",
   "scoreboard players operation #ck elec = @s elec.net",
   "scoreboard players operation #ck elec *= #10 elec",
   "scoreboard players operation #ck elec += @s elec.lnk",
   "execute store result entity @s data.ck int 1 run scoreboard players get #ck elec",
   '$data modify entity @s data.nx set value "hf$(lk)"')
fn("hta/key_h",
   "scoreboard players operation #lp elec = @s elec.lnk",
   "scoreboard players remove #lp elec 10",
   "execute store result entity @s data.lp int 1 run scoreboard players get #lp elec",
   "scoreboard players operation #lo elec = @s elec.net",
   "scoreboard players operation #lo elec < #lp elec",
   "scoreboard players operation #hi elec = @s elec.net",
   "scoreboard players operation #hi elec > #lp elec",
   "scoreboard players operation #ck elec = #lo elec",
   "scoreboard players operation #ck elec *= #10 elec",
   "scoreboard players operation #ck elec += #hi elec",
   "scoreboard players add #ck elec 1000",
   "execute store result entity @s data.ck int 1 run scoreboard players get #ck elec",
   "function elec:hta/key_h2 with entity @s data")
fn("hta/key_h2", '$data modify entity @s data.nx set value "hb$(lp)"')
fn("hta/forget",
   "$scoreboard players reset hm$(net) elec.mst",
   "execute if entity @s[tag=elec.im] run function elec:hta/forget_im with entity @s data",
   "execute if entity @s[tag=elec.qmdm] run function elec:hta/forget_qd with entity @s data")
fn("hta/forget_im", "$scoreboard players reset hi$(net)_$(lk) elec.mst", "$scoreboard players reset hi$(net)_$(lk) elec.rcmd")
fn("hta/forget_qd", "$scoreboard players reset hq$(net)_$(tr) elec.mst", "$scoreboard players reset hd$(net)_$(tr) elec.mst")
patch("comp/dismantle", "execute if entity @s[tag=elec.armoire] if block ~ ~1 ~ minecraft:barrier run setblock ~ ~1 ~ minecraft:air",
      "execute if entity @s[tag=elec.armoire] if block ~ ~1 ~ minecraft:barrier run setblock ~ ~1 ~ minecraft:air\n"
      "execute if entity @s[tag=elec.hta] if block ~ ~1 ~ minecraft:barrier run setblock ~ ~1 ~ minecraft:air\n"
      "execute if entity @s[tag=elec.hta] run function elec:hta/forget with entity @s data\n"
      "execute if entity @s[tag=elec.source] run function elec:hta/src_forget with entity @s data")
for _t in HTA_CELLS:
    F[f"data/elec/function/place/t/{_t}.mcfunction"] += "execute if block ~ ~1 ~ minecraft:air run setblock ~ ~1 ~ minecraft:barrier\n"
for _t in ("qm", "dm"):
    F[f"data/elec/function/place/t/{_t}.mcfunction"] += "tag @s add elec.qmdm\n"
_h = "execute if entity @s[tag=elec.tgbt] as @e[type=minecraft:interaction,tag=elec.hit,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s height set value 2.0f\n"
assert _h in F["data/elec/function/place/setup.mcfunction"]
F["data/elec/function/place/setup.mcfunction"] = F["data/elec/function/place/setup.mcfunction"].replace(_h, _h + _h.replace("elec.tgbt]", "elec.hta]"), 1)
patch("place/setup", "execute if entity @s[tag=elec.drv] run function elec:place/def_dir",
      "execute if entity @s[tag=elec.drv] run function elec:place/def_dir\n"
      "execute if entity @s[tag=elec.hta] run function elec:place/def_hta")
patch("place/setup", "execute if entity @s[tag=elec.drv] run function elec:place/open_cfg",
      "execute if entity @s[tag=elec.drv] run function elec:place/open_cfg\n"
      "execute if entity @s[tag=elec.hta,tag=!elec.cm] run function elec:place/open_cfg")
fn("place/def_hta",
   # a switchboard is a row of cells: same substation as the nearest cell, else the first free number
   "scoreboard players set #n elec 0",
   f"execute as {CELLS0},tag=!elec.new,sort=nearest,limit=1,distance=..4] run scoreboard players operation #n elec = @s elec.net",
   "execute if score #n elec matches 0 run function elec:hta/free_p",
   "scoreboard players operation @s elec.net = #n elec",
   "execute store result entity @s data.net int 1 run scoreboard players get #n elec",
   "function elec:hta/defaults",
   "execute if entity @s[tag=elec.im] run function elec:hta/def_im",
   "execute if entity @s[tag=elec.qm] run function elec:hta/def_tr",
   "execute if entity @s[tag=elec.dm] run function elec:hta/def_tr",
   "execute if entity @s[tag=elec.cm] run scoreboard players set @s elec.st 1",
   "execute if entity @s[tag=elec.cm] as @a[tag=elec.placer] run " + tell("@s", tc("Cellule de mesure posée dans le poste HTA n°", "red"), sc("#n"),
                                                                       tc(". Clic droit : tension et puissance du poste.", "gray")))
# every key read by the macro functions exists on every cell (a missing macro argument stops the whole function)
fn("hta/defaults",
   'data merge entity @s {data:{tr:0,lk:0,lp:0,ck:0,nx:"hf0"}}',
   [f"scoreboard players set @s elec.{o} {v}" for o, v in (("st", 0), ("gnd", 0), ("cause", 0), ("tmr", 0), ("amp", 0), ("last", -1), ("tc", 0),
                                                         ("lnk", 0), ("tr", 0), ("ith", 150), ("tdl", 10))])
fn("hta/def_tr_try",
   "execute unless score #t elec matches 0 run return 0",
   "scoreboard players operation #tt elec = @s elec.net",
   "scoreboard players set #cl elec 0",
   f"execute as {QD0},tag=!elec.new] if score @s elec.tr = #tt elec run scoreboard players set #cl elec 1",
   "execute if score #cl elec matches 0 run scoreboard players operation #t elec = #tt elec")
fn("hta/free_p",
   [f"execute if score #n elec matches 0 unless entity {CELLS0},tag=!elec.new,scores={{elec.net={p}}}] unless score hm{p} elec.mst matches 1.. "
    f"run scoreboard players set #n elec {p}" for p in R8],
   "execute if score #n elec matches 0 run scoreboard players set #n elec 1")
fn("hta/def_im",
   "scoreboard players set #l elec 1",
   "execute as @e[type=minecraft:marker,tag=elec.source,sort=nearest,limit=1] run scoreboard players operation #l elec = @s elec.net",
   "scoreboard players operation @s elec.lnk = #l elec",
   "scoreboard players set @s elec.tc 1",
   "function elec:hta/key",
   "execute as @a[tag=elec.placer] run " + tell("@s", tc("Cellule interrupteur posée dans le poste HTA n°", "red"), sc("#n"), tc(", reliée au départ du poste source n°", "red"), sc("#l"),
                                                tc(". Ouverte, télécommandée. Tournevis : poste, liaison (poste source ou autre poste HTA), télécommande.", "gray")))
fn("hta/def_tr",
   # the nearest transformer that no other cell feeds yet, else the nearest one
   "scoreboard players set #t elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.transfo,sort=nearest,distance=..32] run function elec:hta/def_tr_try",
   "execute if score #t elec matches 0 as @e[type=minecraft:marker,tag=elec.transfo,sort=nearest,limit=1,distance=..32] run scoreboard players operation #t elec = @s elec.net",
   "execute if score #t elec matches 0 run scoreboard players set #t elec 1",
   "scoreboard players operation @s elec.tr = #t elec",
   "execute store result entity @s data.tr int 1 run scoreboard players get #t elec",
   "execute as @a[tag=elec.placer] run " + tell("@s", tc("Cellule posée dans le poste HTA n°", "red"), sc("#n"), tc(" : elle alimente le transformateur n°", "red"), sc("#t"),
                                                tc(" (son réglage « poste source » est alors ignoré). Fermez une cellule IM d'arrivée pour mettre le jeu de barres sous tension.", "gray")))

# settings dialogs (screwdriver)
cfgPH = [bc(f"P{p}", p, tip=f"Poste HTA n°{p} : les cellules de même numéro partagent le jeu de barres") for p in R8]
cfgIM = (cfgPH + [bc(f"PS{s}", 400 + s, "red", f"Câble vers le départ HTA du poste source n°{s}") for s in R8] +
         [bc(f"↔P{p}", 410 + p, "gold", f"Câble vers le jeu de barres du poste HTA n°{p} (boucle)") for p in R8] +
         [bc("⇄ oui", 421, "aqua", "Interrupteur motorisé : manœuvrable à distance depuis le pupitre de téléconduite (ACR)", 50),
          bc("⇄ non", 422, "aqua", "Commande locale seulement", 50), bc("✔ OK", 99, "green")])
cfgQM = cfgPH + [bc(f"TR{t}", 430 + t, "gold", f"Alimente le transformateur n°{t}") for t in R8] + [bc("✔ OK", 99, "green")]
cfgDM = (cfgPH + [bc(f"TR{t}", 430 + t, "gold", f"Alimente le transformateur n°{t}") for t in R8] +
         [bc(f"{v / 10:g}A".replace(".", ","), 441 + i, "aqua", f"Seuil I> = {v / 10:g} A côté 20 kV".replace(".", ",")) for i, v in enumerate(ITH)] +
         [bc(f"{d / 20:g}s".replace(".", ","), 451 + i, "yellow", f"Temporisation : {d / 20:g} s".replace(".", ",")) for i, d in enumerate(TDL)] +
         [bc("✔ OK", 99, "green")])
cfgCM = cfgPH + [bc("✔ OK", 99, "green")]
F["data/elec/function/init/ui.mcfunction"] += "".join(
    f"data modify storage elec:tok {k} set value {snbt(v)}\n" for k, v in (("cfgIM", cfgIM), ("cfgQM", cfgQM), ("cfgDM", cfgDM), ("cfgCM", cfgCM)))
HTA_DLG = (
    ("im", "Cellule HTA interrupteur (IM)", "Blanc : poste HTA (jeu de barres commun) · Rouge : câble vers un départ de poste source · Or : câble vers un autre poste HTA · Bleu : télécommande depuis l'ACR", "cfgIM"),
    ("qm", "Cellule HTA protection transformateur (QM)", "Blanc : poste HTA · Or : transformateur alimenté (fusibles HTA)", "cfgQM"),
    ("dm", "Cellule HTA disjoncteur (DM)", "Blanc : poste HTA · Or : transformateur alimenté · Bleu : seuil I> (courant côté 20 kV : 400 kVA ≈ 11,5 A) · Jaune : temporisation", "cfgDM"),
    ("cm", "Cellule HTA mesure (CM)", "Numéro du poste HTA mesuré.", "cfgCM"))
patch("ui/cfg_open", "execute if score #i elec matches 0.. run function elec:ui/cfg_mark with storage elec:ui d",
      "\n".join(x for t, title, hint, acts in HTA_DLG for x in (
          f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.title set value "{title}"',
          f'execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.hint set value "{hint}"',
          f"execute if entity {CFGC},tag=elec.{t}] run data modify storage elec:ui d.acts set from storage elec:tok {acts}")) +
      "\nexecute if score #i elec matches 0.. run function elec:ui/cfg_mark with storage elec:ui d")
patch("ui/cfg_open", "function elec:ui/cfg_show with storage elec:ui d",
      "execute if score #k7 elec matches 0.. store result storage elec:ui m.i int 1 run scoreboard players get #k7 elec\n"
      "execute if score #k7 elec matches 0.. run function elec:ui/cfg_mk with storage elec:ui m\n"
      "function elec:ui/cfg_show with storage elec:ui d")
_last = "execute store result storage elec:ui d.i int 1 run scoreboard players get #i elec"
assert F["data/elec/function/ui/cfg_idx.mcfunction"].count(_last) == 1
patch("ui/cfg_idx", _last, "\n".join(
    ["scoreboard players set #k7 elec -1",
     f"execute if entity @s[tag=elec.out,tag=!elec.v24] if score @s elec.dir matches 1 run scoreboard players set #k7 elec {DIR_IDX['out']}"] +
    [f"execute if entity @s[tag=elec.{t}] if score @s elec.dir matches 1 run scoreboard players set #k7 elec {DIR_IDX[t]}" for t in DRIVES] +
    ["execute if score #k7 elec matches 0.. run scoreboard players set #j elec -1"] +
    [f"execute if entity @s[tag=elec.im] if score @s elec.lnk matches {lk} run scoreboard players set #j elec {8 + i}" for i, lk in enumerate(LINKS)] +
    ["execute if entity @s[tag=elec.im] if score @s elec.tc matches 1 run scoreboard players set #k elec 24",
     "execute if entity @s[tag=elec.im] unless score @s elec.tc matches 1 run scoreboard players set #k elec 25",
     "execute if entity @s[tag=elec.qmdm] store result score #j elec run scoreboard players get @s elec.tr",
     "execute if entity @s[tag=elec.qmdm] run scoreboard players add #j elec 7"] +
    idx_of("k", "dm", "ith", ITH, 16) + idx_of("k2", "dm", "tdl", TDL, 24) + [_last]))
assert cfgIM[24]["label"]["text"] == "⇄ oui" and cfgDM[16]["label"]["text"] == "2A" and cfgDM[24]["label"]["text"] == "0,2s"
patch("ui/t_cfg", "scoreboard players operation #fsel elec = @s elec.fsel\n",
      "execute if score #val elec matches 401..499 run scoreboard players set #reopen elec 1\n"
      f"execute if score #val elec matches 1..8 if entity {CFGC},tag=elec.hta] run scoreboard players set #reopen elec 1\n"
      "scoreboard players operation #fsel elec = @s elec.fsel\n")
fn("hta/cfg",
   [f"execute if score #val elec matches {400 + s} if entity @s[tag=elec.im] run scoreboard players set @s elec.lnk {s}" for s in R8],
   [f"execute if score #val elec matches {410 + p} if entity @s[tag=elec.im] run scoreboard players set @s elec.lnk {10 + p}" for p in R8],
   "execute if score #val elec matches 421 run scoreboard players set @s elec.tc 1",
   "execute if score #val elec matches 422 run scoreboard players set @s elec.tc 0",
   [f"execute if score #val elec matches {430 + t} if entity @s[tag=elec.qmdm] run scoreboard players set @s elec.tr {t}" for t in R8],
   [f"execute if score #val elec matches {441 + i} if entity @s[tag=elec.dm] run scoreboard players set @s elec.ith {v}" for i, v in enumerate(ITH)],
   [f"execute if score #val elec matches {451 + i} if entity @s[tag=elec.dm] run scoreboard players set @s elec.tdl {v}" for i, v in enumerate(TDL)],
   "scoreboard players operation #x elec = @s elec.net",
   "scoreboard players add #x elec 10",
   "execute if entity @s[tag=elec.im] if score @s elec.lnk = #x elec run function elec:hta/self",
   "execute if entity @s[tag=elec.qmdm] store result entity @s data.tr int 1 run scoreboard players get @s elec.tr",
   "execute if entity @s[tag=elec.im] run function elec:hta/key",
   "scoreboard players set @s elec.last -1",
   "function elec:hta/lbl")
fn("hta/self",
   "scoreboard players set @s elec.lnk 1",
   tell("@a[tag=elec.cfg_who]", tc("⚠ Un interrupteur ne peut pas relier son propre poste : ", "gold"), tc("liaison remise sur le poste source n°1.", "gray")))
patch("ui/t_cfg", f"execute as {CFGC}] at @s run function elec:ui/cfg_apply2",
      f"tag @s add elec.cfg_who\nexecute as {CFGC}] at @s run function elec:ui/cfg_apply2\ntag @s remove elec.cfg_who")

# =====================================================================  9. REMOTE CONTROL DESK (ACR)
fn("use/acr", "execute as @a[tag=elec.actor,limit=1] at @s run function elec:acr/main")
fn("acr/t",
   "scoreboard players operation #v elec = @s elec.acr",
   "scoreboard players set @s elec.acr 0",
   "execute unless entity @e[type=minecraft:marker,tag=elec.acr,distance=..8] run return run " + tell(
       "@s", tc("Pupitre de téléconduite hors de portée (approchez-vous à moins de 8 blocs).", "red")),
   "execute if score #v elec matches 1 run return run function elec:acr/main",
   "execute if score #v elec matches 11..58 run return run function elec:acr/t_ps",
   "execute if score #v elec matches 101..108 run return run function elec:acr/t_p",
   "execute if score #v elec matches 2101..5818 run return run function elec:acr/t_im")
fn("acr/t_ps",
   "scoreboard players operation #s elec = #v elec",
   "scoreboard players operation #s elec %= #10 elec",
   "scoreboard players operation #a elec = #v elec",
   "scoreboard players operation #a elec /= #10 elec",
   "execute store result storage elec:scr ac.s int 1 run scoreboard players get #s elec",
   "scoreboard players operation #x elec = #s elec",
   "scoreboard players add #x elec 30",
   "execute store result storage elec:scr ac.xo int 1 run scoreboard players get #x elec",
   "scoreboard players add #x elec 10",
   "execute store result storage elec:scr ac.xf int 1 run scoreboard players get #x elec",
   "execute if score #a elec matches 1 run function elec:acr/c_pso with storage elec:scr ac",
   "execute if score #a elec matches 2 run function elec:acr/c_psf with storage elec:scr ac",
   "execute if score #a elec matches 3 run function elec:acr/xo_ps with storage elec:scr ac",
   "execute if score #a elec matches 4 run function elec:acr/xf_ps with storage elec:scr ac",
   "execute if score #a elec matches 5 run function elec:acr/lk_ps with storage elec:scr ac")
fn("acr/t_p",
   "scoreboard players operation #p elec = #v elec",
   "scoreboard players remove #p elec 100",
   "execute store result storage elec:scr ac.p int 1 run scoreboard players get #p elec",
   "function elec:acr/pgo")
fn("acr/refresh",
   "scoreboard players operation #p elec = @s elec.acrr",
   "scoreboard players set @s elec.acrr 0",
   "execute if score #p elec matches 1 run return run function elec:acr/main",
   "scoreboard players remove #p elec 100",
   "function elec:acr/pgo")
fn("acr/pgo", [f"execute if score #p elec matches {p} run return run function elec:acr/p{p}" for p in R8])
fn("acr/t_im",
   "scoreboard players operation #a elec = #v elec",
   "scoreboard players operation #a elec /= #1000 elec",
   "scoreboard players operation #r elec = #v elec",
   "scoreboard players operation #r elec %= #1000 elec",
   "scoreboard players operation #p elec = #r elec",
   "scoreboard players operation #p elec /= #100 elec",
   "scoreboard players operation #l elec = #r elec",
   "scoreboard players operation #l elec %= #100 elec",
   "execute unless score #p elec matches 1..8 run return 0",
   "data modify storage elec:scr ac set value {}",
   "execute store result storage elec:scr ac.p int 1 run scoreboard players get #p elec",
   "execute store result storage elec:scr ac.l int 1 run scoreboard players get #l elec",
   "scoreboard players operation #x elec = #r elec",
   "scoreboard players add #x elec 3000",
   "execute store result storage elec:scr ac.xo int 1 run scoreboard players get #x elec",
   "scoreboard players add #x elec 2000",
   "execute store result storage elec:scr ac.xf int 1 run scoreboard players get #x elec",
   'execute if score #l elec matches 1..8 run function elec:acr/t_imf with storage elec:scr ac',
   "execute if score #l elec matches 11..18 run function elec:acr/t_imh")
fn("acr/t_imf", '$data modify storage elec:scr ac.n set value "PS$(l)"', "function elec:acr/t_im2")
fn("acr/t_imh",
   "scoreboard players remove #l elec 10",
   "execute store result storage elec:scr ac.lp int 1 run scoreboard players get #l elec",
   "function elec:acr/t_imh2 with storage elec:scr ac")
fn("acr/t_imh2", '$data modify storage elec:scr ac.n set value "poste $(lp)"', "function elec:acr/t_im2")
fn("acr/t_im2",
   "execute if score #a elec matches 2 run function elec:acr/c_imo with storage elec:scr ac",
   "execute if score #a elec matches 4 run function elec:acr/c_imf with storage elec:scr ac",
   "execute if score #a elec matches 3 run function elec:acr/xo_im with storage elec:scr ac",
   "execute if score #a elec matches 5 run function elec:acr/xf_im with storage elec:scr ac")


# confirmation (select, then execute)
def confirm(name, text, yes):
    fn(f"acr/{name}",
       '$dialog show @s {type:"minecraft:confirmation",title:"Téléconduite – confirmation",'
       'body:{type:"minecraft:plain_message",width:300,contents:{text:"' + text + '"}},'
       'yes:{label:{text:"✔ Exécuter",color:"' + yes + '"},action:{type:"minecraft:run_command",command:"trigger elec.acr set $(go)"}},'
       'no:{label:"✖ Annuler",action:{type:"minecraft:run_command",command:"trigger elec.acr set 1"}}}')


fn("acr/c_pso", "$function elec:acr/c_pso2 {s:$(s),go:$(xo)}")
fn("acr/c_psf", "$function elec:acr/c_psf2 {s:$(s),go:$(xf)}")
confirm("c_pso2", "Ouvrir à distance le départ HTA du poste source n°$(s) ?\\n\\nTous les postes HTA et les transformateurs qu'il alimente seront mis hors tension.", "green")
confirm("c_psf2", "Fermer à distance le départ HTA du poste source n°$(s) ?\\n\\nVérifiez qu'aucune équipe n'intervient sur le réseau : il sera remis sous tension.", "red")
fn("acr/c_imo", '$function elec:acr/c_imo2 {p:$(p),n:"$(n)",go:$(xo)}')
fn("acr/c_imf", '$function elec:acr/c_imf2 {p:$(p),n:"$(n)",go:$(xf)}')
confirm("c_imo2", "Ouvrir à distance l'interrupteur IM ↔ $(n) du poste HTA n°$(p) ?", "green")
confirm("c_imf2", "Fermer à distance l'interrupteur IM ↔ $(n) du poste HTA n°$(p) ?\\n\\nVérifiez qu'aucune équipe n'intervient sur ce câble.", "red")

# execution of the orders: the mirror changes at once, the device applies the order when its chunk is loaded
BIP = snd("acr.bip", 1, 1, "@s", "master")
fn("acr/xo_ps",
   "$execute unless score hps$(s) elec.mst matches 1.. run return run " + tell("@s", tc("Poste source n°$(s) inconnu de la téléconduite.", "red")),
   "$execute unless score hps$(s) elec.mst matches 2 run return run " + tell("@s", tc("Le départ du poste source n°$(s) est déjà ouvert.", "gray")),
   "$scoreboard players set hps$(s) elec.mst 1",
   "$scoreboard players set hps$(s) elec.rcmd 1",
   "$scoreboard players set hps$(s) elec.rtm 0",
   '$data modify storage elec:scr lg set value {msg:"PS$(s) : ouverture à distance",c:"green"}',
   "function elec:acr/log",
   BIP,
   "$" + bar("@s", "⇄ Ordre d'ouverture transmis au poste source n°$(s)", "green"),
   "scoreboard players set @s elec.acrr 1")
fn("acr/xf_ps",
   "$execute unless score hps$(s) elec.mst matches 1.. run return run " + tell("@s", tc("Poste source n°$(s) inconnu de la téléconduite.", "red")),
   "$execute if score hps$(s) elec.mst matches 10.. run return run function elec:acr/lk_ps {s:$(s)}",
   "$execute if score hps$(s) elec.mst matches 2 run return run " + tell("@s", tc("Le départ du poste source n°$(s) est déjà fermé.", "gray")),
   "$scoreboard players set hps$(s) elec.mst 2",
   "$scoreboard players set hps$(s) elec.rcmd 2",
   "$scoreboard players set hps$(s) elec.rnb 0",
   "$scoreboard players set hps$(s) elec.rtm 0",
   '$data modify storage elec:scr lg set value {msg:"PS$(s) : fermeture à distance",c:"red"}',
   "function elec:acr/log",
   BIP,
   "$" + bar("@s", "⇄ Ordre de fermeture transmis au poste source n°$(s)", "red"),
   "scoreboard players set @s elec.acrr 1")
fn("acr/lk_ps", "$" + tell("@s", tc("⚠ Poste source n°$(s) consigné sur place (cadenas) : ", "red", bold=True),
                           tc("manœuvre à distance refusée. L'intervenant doit déconsigner.", "gold")))
fn("acr/xo_im",
   "$scoreboard players operation #c elec = hi$(p)_$(l) elec.mst",
   "function elec:acr/im_chk",
   "execute if score #ok elec matches 0 run return 0",
   "execute unless score #c elec matches 2 run return run " + tell("@s", tc("Cet interrupteur est déjà ouvert.", "gray")),
   "$scoreboard players set hi$(p)_$(l) elec.mst 1",
   "$scoreboard players set hi$(p)_$(l) elec.rcmd 1",
   '$data modify storage elec:scr lg set value {msg:"Poste $(p) : IM ↔ $(n) ouvert à distance",c:"green"}',
   "function elec:acr/log",
   BIP,
   "scoreboard players operation @s elec.acrr = #p elec",
   "scoreboard players add @s elec.acrr 100")
fn("acr/xf_im",
   "$scoreboard players operation #c elec = hi$(p)_$(l) elec.mst",
   "function elec:acr/im_chk",
   "execute if score #ok elec matches 0 run return 0",
   "execute if score #c elec matches 3 run return run " + tell("@s", tc("⚠ Sectionneur de terre fermé : ", "red", bold=True), tc("fermeture refusée (verrouillage).", "gold")),
   "execute unless score #c elec matches 1 run return run " + tell("@s", tc("Cet interrupteur est déjà fermé.", "gray")),
   "$scoreboard players set hi$(p)_$(l) elec.mst 2",
   "$scoreboard players set hi$(p)_$(l) elec.rcmd 2",
   '$data modify storage elec:scr lg set value {msg:"Poste $(p) : IM ↔ $(n) fermé à distance",c:"red"}',
   "function elec:acr/log",
   BIP,
   "scoreboard players operation @s elec.acrr = #p elec",
   "scoreboard players add @s elec.acrr 100")
fn("acr/im_chk",
   "scoreboard players set #ok elec 0",
   "execute unless score #c elec matches 1.. run return run " + tell("@s", tc("Interrupteur inconnu de la téléconduite.", "red")),
   "execute if score #c elec matches 100.. run return run " + tell("@s", tc("Cet interrupteur n'est pas télécommandé : manœuvre sur place uniquement.", "gold")),
   "execute if score #c elec matches 10.. run return run " + tell("@s", tc("⚠ Cellule consignée sur place (cadenas) : ", "red", bold=True), tc("manœuvre à distance refusée.", "gold")),
   "scoreboard players set #ok elec 1")

# main view: primary substations, MV substations, log
ST_PS = {2: ("● FERMÉ – sous tension", "red"), 1: ("○ OUVERT", "green"), 3: ("⚡ DÉCLENCHÉ", "gold")}
_main = ["data modify storage elec:ui a set value {bd:[],ac:[]}"]
for s in R8:
    for code, (txt, col) in ST_PS.items():
        _main.append(f"execute if score hps{s} elec.mst matches {code} run " + app_to("elec:ui a.bd", {
            "type": "minecraft:plain_message", "width": 320, "contents": [{"text": f"Poste source n°{s} · départ HTA : ", "color": "white"}, {"text": txt, "color": col}]}))
    _main.append(f"execute if score hps{s} elec.mst matches 11..13 run " + app_to("elec:ui a.bd", {
        "type": "minecraft:plain_message", "width": 320, "contents": [{"text": f"Poste source n°{s} · départ HTA : ", "color": "white"}, {"text": "⚠ CONSIGNÉ sur place", "color": "yellow"}]}))
    _main.append(f"execute if score hps{s} elec.rtm matches 1.. run " + app_to("elec:ui a.bd", body("    ↻ réenclenchement automatique en cours", "aqua")))
    _main.append(f"execute if score hps{s} elec.mst matches 2 run " + app_to("elec:ui a.ac", act(f"PS{s} : ouvrir", "green", 10 + s, f"Ouvrir à distance le départ HTA du poste source n°{s}")))
    _main.append(f"execute if score hps{s} elec.mst matches 1 run " + app_to("elec:ui a.ac", act(f"PS{s} : fermer", "red", 20 + s, f"Fermer à distance le départ HTA du poste source n°{s}")))
    _main.append(f"execute if score hps{s} elec.mst matches 3 run " + app_to("elec:ui a.ac", act(f"PS{s} : refermer", "gold", 20 + s, "Refermer après déclenchement : le défaut est-il éliminé ?")))
    _main.append(f"execute if score hps{s} elec.mst matches 11..13 run " + app_to("elec:ui a.ac", act(f"PS{s} : 🔒", "gray", 50 + s, "Consigné sur place : manœuvre à distance interdite")))
for p in R8:
    _main.append(f"execute if score hm{p} elec.mst matches 2 run " + app_to("elec:ui a.bd", {
        "type": "minecraft:plain_message", "width": 320, "contents": [{"text": f"Poste HTA n°{p} : ", "color": "white"}, {"text": "● sous tension", "color": "red"}]}))
    _main.append(f"execute if score hm{p} elec.mst matches 1 run " + app_to("elec:ui a.bd", {
        "type": "minecraft:plain_message", "width": 320, "contents": [{"text": f"Poste HTA n°{p} : ", "color": "white"}, {"text": "○ hors tension", "color": "green"}]}))
    _main.append(f"execute if score hm{p} elec.mst matches 1.. run " + app_to("elec:ui a.ac", act(f"Poste HTA {p} ▸", "aqua", 100 + p, f"Cellules du poste HTA n°{p}")))
fn("acr/main",
   _main,
   "execute unless data storage elec:ui a.bd[0] run " + app_to("elec:ui a.bd", body("Aucun poste source ni poste HTA vu par la téléconduite.", "gray")),
   app_to("elec:ui a.bd", body(" ", "gray")),
   app_to("elec:ui a.bd", body("Journal", "gold", bold=True)),
   "data modify storage elec:ui a.bd append from storage elec:acr log[]",
   app_to("elec:ui a.ac", act("↻ Actualiser", "white", 1)),
   "function elec:acr/show with storage elec:ui a")
fn("acr/show", '$dialog show @s {type:"minecraft:multi_action",title:"Téléconduite HTA – ACR",pause:false,columns:2,body:$(bd),actions:$(ac),'
   'exit_action:{label:"Fermer"}}')
# view of an MV substation: its IM (remote controlled or not) and its QM / DM
for p in R8:
    lines = ["data modify storage elec:ui a set value {bd:[],ac:[]}",
             f"execute if score hm{p} elec.mst matches 2 run " + app_to("elec:ui a.bd", body(f"Poste HTA n°{p} : ● jeu de barres sous tension", "red")),
             f"execute if score hm{p} elec.mst matches 1 run " + app_to("elec:ui a.bd", body(f"Poste HTA n°{p} : ○ jeu de barres hors tension", "green"))]
    for lk in LINKS:
        n = f"PS{lk}" if lk <= 8 else f"poste {lk - 10}"
        lines.append(f"execute if score hi{p}_{lk} elec.mst matches 1.. run function elec:acr/im {{p:{p},l:{lk},n:\"{n}\","
                     f"co:{2000 + 100 * p + lk},cf:{4000 + 100 * p + lk}}}")
    lines += [f"execute if score {h}{p}_{t} elec.mst matches 1.. run function elec:acr/qd {{h:{h},p:{p},t:{t}}}" for h in ("hq", "hd") for t in R8]
    lines += [app_to("elec:ui a.ac", act("◀ Retour", "gray", 1)), app_to("elec:ui a.ac", act("↻ Actualiser", "white", 100 + p)),
              f"data modify storage elec:ui a.p set value {p}", "function elec:acr/show_p with storage elec:ui a"]
    fn(f"acr/p{p}", lines)
fn("acr/show_p", '$dialog show @s {type:"minecraft:multi_action",title:"Téléconduite – poste HTA n°$(p)",pause:false,columns:2,body:$(bd),actions:$(ac),'
   'exit_action:{label:"Fermer"}}')


def _state_line(prefix_macro, states, extra):
    """storage elec:scr ln <- [prefix, state, suffixes] as a dialog body line, from #cb #cl #cn"""
    out = ["data modify storage elec:scr ln set value []",
           f'$data modify storage elec:scr ln append value {{text:"{prefix_macro}",color:"white"}}']
    out += [f"execute if score #cb elec matches {k} run " + app_to("elec:scr ln", {"text": t, "color": c}) for k, (t, c) in states.items()]
    out += [f"execute if score #{v} elec matches 1 run " + app_to("elec:scr ln", {"text": t, "color": c}) for v, (t, c) in extra.items()]
    out += ['data modify storage elec:scr bl set value {type:"minecraft:plain_message",width:320}',
            "data modify storage elec:scr bl.contents set from storage elec:scr ln",
            "data modify storage elec:ui a.bd append from storage elec:scr bl"]
    return out


def _split_code(h):
    return [f"$scoreboard players operation #c elec = {h} elec.mst",
            "scoreboard players operation #cb elec = #c elec", "scoreboard players operation #cb elec %= #10 elec",
            "scoreboard players operation #cl elec = #c elec", "scoreboard players operation #cl elec /= #10 elec", "scoreboard players operation #cl elec %= #10 elec",
            "scoreboard players operation #cn elec = #c elec", "scoreboard players operation #cn elec /= #100 elec"]


fn("acr/im",
   _split_code("hi$(p)_$(l)"),
   _state_line("Cellule IM ↔ $(n) : ", {1: ("○ ouverte", "green"), 2: ("● fermée", "red"), 3: ("à la terre (MALT)", "gold")},
               {"cl": (" · ⚠ consignée", "yellow"), "cn": (" · commande locale seulement", "gray")}),
   "execute if score #c elec matches 2 run " + app_to("elec:ui a.ac", '{label:{text:"Ouvrir IM ↔ $(n)",color:"green"},width:150,'
                                                      'action:{type:"minecraft:run_command",command:"trigger elec.acr set $(co)"}}').replace("execute", "$execute", 1),
   "execute if score #c elec matches 1 run " + app_to("elec:ui a.ac", '{label:{text:"Fermer IM ↔ $(n)",color:"red"},width:150,'
                                                      'action:{type:"minecraft:run_command",command:"trigger elec.acr set $(cf)"}}').replace("execute", "$execute", 1))
_im = F["data/elec/function/acr/im.mcfunction"].split("\n")
F["data/elec/function/acr/im.mcfunction"] = "\n".join(("$" + l if "$(" in l and not l.startswith("$") else l) for l in _im)
fn("acr/qd",
   _split_code("$(h)$(p)_$(t)"),
   "data modify storage elec:scr ac.k set value \"QM\"",
   "execute if score #cn elec matches 1 run data modify storage elec:scr ac.k set value \"DM\"",
   "$data modify storage elec:scr ac.t set value $(t)",
   "function elec:acr/qd2 with storage elec:scr ac")
fn("acr/qd2", _state_line("Cellule $(k) → TR$(t) : ", {1: ("○ ouverte", "green"), 2: ("● fermée", "red"), 3: ("à la terre (MALT)", "gold"),
                                                         4: ("⚡ déclenchée", "gold"), 5: ("✖ fusible fondu", "red")},
                          {"cl": (" · ⚠ consignée", "yellow")}))

# log (6 lines, newest first) with the time of day of the world
fn("acr/log",
   "execute store result score #dt elec run time query time",               # 26.x: time of the world clock (days included)
   "scoreboard players operation #hh elec = #dt elec",
   "scoreboard players operation #hh elec /= #1000 elec",
   "scoreboard players add #hh elec 6",
   "scoreboard players operation #hh elec %= #24 elec",
   "scoreboard players operation #mm elec = #dt elec",
   "scoreboard players operation #mm elec %= #1000 elec",
   "scoreboard players operation #mm elec *= #60 elec",
   "scoreboard players operation #mm elec /= #1000 elec",
   [[f"scoreboard players operation #x elec = #{v} elec", f"scoreboard players operation #x elec {op} #10 elec",
     f"execute store result storage elec:scr lg.{k} int 1 run scoreboard players get #x elec"]
    for v, op, k in (("hh", "/=", "h1"), ("hh", "%=", "h2"), ("mm", "/=", "m1"), ("mm", "%=", "m2"))],
   "function elec:acr/log2 with storage elec:scr lg")
fn("acr/log2",
   '$data modify storage elec:acr log prepend value {type:"minecraft:plain_message",width:320,contents:{text:"$(h1)$(h2):$(m1)$(m2)  $(msg)",color:"$(c)"}}',
   "data remove storage elec:acr log[6]")
fn("acr/alarm",
   "execute as @e[type=minecraft:marker,tag=elec.acr] at @s run " + snd("acr.alarme", 1, 1, "@a[distance=..16]"),
   "execute as @e[type=minecraft:marker,tag=elec.acr] at @s run " + tell("@a[distance=..16]", tc("⚠ ACR : alarme réseau HTA ", "red", bold=True),
                                                                         tc("– ouvrez la téléconduite (clic droit sur le pupitre) et lisez le journal.", "gold")))
fn("acr/alarm_ps",
   '$data modify storage elec:scr lg set value {msg:"PS$(s) : déclenchement (défaut au poste source)",c:"gold"}',
   "function elec:acr/log",
   "function elec:acr/alarm")
# screen of the desk: states at a glance + last event
_scr = ['data modify storage elec:scr sc set value [{text:""},{text:"TÉLÉCONDUITE HTA · ACR",color:"#70a8ff",bold:true},{text:"\\n"}]']
for s in R8:
    _scr += [f"execute if score hps{s} elec.mst matches 2 run " + app_to("elec:scr sc", {"text": f"PS{s} ● ", "color": "red"}),
             f"execute if score hps{s} elec.mst matches 1 run " + app_to("elec:scr sc", {"text": f"PS{s} ○ ", "color": "green"}),
             f"execute if score hps{s} elec.mst matches 11..13 run " + app_to("elec:scr sc", {"text": f"PS{s} 🔒 ", "color": "yellow"}),
             f"execute if score hps{s} elec.mst matches 3 run " + app_to("elec:scr sc", {"text": f"PS{s} ⚡ ", "color": "gold"})]
_scr.append(app_to("elec:scr sc", {"text": "\n"}))
for p in R8:
    _scr += [f"execute if score hm{p} elec.mst matches 2 run " + app_to("elec:scr sc", {"text": f"P{p} ● ", "color": "red"}),
             f"execute if score hm{p} elec.mst matches 1 run " + app_to("elec:scr sc", {"text": f"P{p} ○ ", "color": "green"})]
fn("acr/screen",
   "scoreboard players operation #uid elec = @s elec.uid",
   _scr,
   "execute if data storage elec:acr log[0] run " + app_to("elec:scr sc", {"text": "\n"}),
   "execute if data storage elec:acr log[0] run data modify storage elec:scr sc append from storage elec:acr log[0].contents",
   "execute as @e[type=minecraft:text_display,tag=elec.scr,distance=..1.5] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr sc")

# =====================================================================  10. NOTICE
_i = NOTICE.index(next(p for p in NOTICE if p.startswith("§lHTA / HTB")))
NOTICE[_i + 1:_i + 1] = [
    "§lCellules HTA§r\nMême n° de poste = même jeu de barres.\nIM : câble vers un poste source ou un autre poste.\nQM : fusibles → transfo.\nDM : disjoncteur + relais I> → transfo.\nCM : mesure.\nMaj + clic droit : terre.",
    "§lConsignation HTA§r\n1. Ouvrir (O).\n2. Voyants VPIS éteints, VAT HT : absence de tension.\n3. Fermer le sectionneur de terre.\n4. Cadenas.\nTerre fermée sur un câble sous tension = défaut : le poste source déclenche !",
    "§lTéléconduite (ACR)§r\nLe pupitre ouvre et ferme à distance les postes sources et les IM télécommandées, avec confirmation.\nRéenclencheur : 1 essai après 15 s.\nCadenas = aucune manœuvre à distance.",
]
_i = NOTICE.index(next(p for p in NOTICE if p.startswith("§l3. Câblage")))
NOTICE[_i + 1:_i + 1] = ["§lSans automate§r\nSchéma : sélectionnez la lampe, le radiateur, le moteur…, ⚡ Brancher, puis cliquez le tableau.\nL'appareil fonctionne dès que le disjoncteur du coffret de son réseau est fermé : pas besoin d'API."]
js("data/elec/loot_table/item/notice.json", {"pools": [{"rolls": 1, "entries": [
    {"type": "minecraft:item", "name": "minecraft:written_book", "modifier": [
        {"type": "minecraft:set_components", "components": {"minecraft:written_book_content": {
            "title": "Notice électricien", "author": "Électricien Réaliste", "pages": NOTICE}}}]}]}]})
