# =====================================================================  RÉSEAU HTB / HTA / BT, PROTECTIONS
# exécuté en dernier par gen_dp.py : ajoute poste source, transformateur, calibres, surcharge, court-circuit.

def patch(path, old, new, count=1):
    key = f"data/elec/function/{path}.mcfunction"
    s = F[key]
    assert s.count(old) >= 1, (path, old[:60])
    F[key] = s.replace(old, new, count)


CAL = [10, 16, 20, 32, 40, 63]
KVA = [25, 50, 100, 160, 250, 400]
WATT = {"lampe": 80, "moteur": 1500, "conv": 750, "radiateur": 2000, "mse": 3}
GRID_OBJ = ["elec.load", "elec.heat", "elec.cal", "elec.kva", "elec.src", "elec.tr", "elec.cause", "elec.amp", "elec.pct", "elec.hpos"]
SNEAK = "elec:sneak"

js("data/elec/predicate/sneak.json", {"condition": "minecraft:entity_properties", "entity": "this",
                                     "predicate": {"flags": {"is_sneaking": True}}})

# ---- initialisation / migration des anciens coffrets
fn("grid/init",
   [f"scoreboard objectives add {o} dummy" for o in GRID_OBJ],
   "scoreboard players set #230 elec 230",
   "scoreboard players set #1000 elec 1000",
   "execute as @e[type=minecraft:marker,tag=elec.coffret] run function elec:grid/migrate")
fn("grid/migrate",
   "execute unless data entity @s data.tr run data modify entity @s data.tr set value 0",
   "execute unless data entity @s data.cal run data modify entity @s data.cal set value 16",
   "execute store result score @s elec.tr run data get entity @s data.tr",
   "execute store result score @s elec.cal run data get entity @s data.cal")
F["data/elec/function/load.mcfunction"] += "function elec:grid/init\n"

# ---- bus : tensions et charges
fn("bus/reset",
   [f"scoreboard players set n{N} elec.pw 0" for N in range(1, 9)],
   [f"scoreboard players set s{N} elec.pw 0" for N in range(1, 9)],
   [f"scoreboard players set t{N} elec.pw 0" for N in range(1, 9)],
   "scoreboard players set s0 elec.pw 1",
   "scoreboard players set t0 elec.pw 1",
   [f"scoreboard players set n{N} elec.load 0" for N in range(1, 9)],
   [f"scoreboard players set t{N} elec.load 0" for N in range(1, 9)],
   [f"scoreboard players set n{N}i{c} elec.in 0" for N in range(1, 9) for c in range(8)],
   [f"scoreboard players set n{N}q{c} elec.out 0" for N in range(1, 9) for c in range(8)])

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
   # 1. tensions amont -> aval
   "function elec:bus/reset",
   "execute as @e[type=minecraft:marker,tag=elec.source,scores={elec.st=1}] run function elec:grid/src_pub with entity @s data",
   "execute as @e[type=minecraft:marker,tag=elec.transfo] run function elec:grid/tr_pub",
   "execute as @e[type=minecraft:marker,tag=elec.coffret] run function elec:grid/cof_pub",
   # 2. automatismes
   "execute as @e[type=minecraft:marker,tag=elec.in] at @s run function elec:dev/in",
   "execute as @e[type=minecraft:marker,tag=elec.api] at @s run function elec:plc/tick",
   "execute as @e[type=minecraft:marker,tag=elec.out] at @s run function elec:dev/out",
   "execute as @e[type=minecraft:marker,tag=elec.borne] at @s run function elec:grid/borne",
   # 3. protections aval -> amont
   "execute as @e[type=minecraft:marker,tag=elec.coffret] at @s run function elec:grid/cof_prot",
   "execute as @e[type=minecraft:marker,tag=elec.transfo] at @s run function elec:grid/tr_prot",
   # 4. affichages, défauts
   "execute if score #m10 elec matches 0 as @e[type=minecraft:marker,tag=elec.pc] at @s if entity @a[distance=..16] run function elec:pc/screen",
   "execute if score #m10 elec matches 5 run function elec:grid/slow")
fn("grid/slow",
   "execute as @e[type=minecraft:marker,tag=elec.coffret] at @s run function elec:cof/vis",
   "execute as @e[type=minecraft:marker,tag=elec.transfo] at @s run function elec:grid/tr_vis",
   "execute as @e[type=minecraft:marker,tag=elec.source] at @s run function elec:grid/src_vis",
   "execute as @e[type=minecraft:marker,tag=elec.comp,tag=!elec.v24] at @s run function elec:grid/water",
   "execute as @e[type=minecraft:marker,tag=elec.transfo,scores={elec.st=1}] at @s if entity @a[distance=..4] run function elec:grid/dma",
   "execute as @e[type=minecraft:marker,tag=elec.source,scores={elec.st=1}] at @s if entity @a[distance=..5] run function elec:grid/dma")

# ---- publication des tensions
fn("grid/src_pub", "$scoreboard players set s$(net) elec.pw 1")
fn("grid/tr_pub",
   "execute unless score @s elec.st matches 1 run return 0",
   "function elec:grid/tr_pub2 with entity @s data")
fn("grid/tr_pub2", "$execute if score s$(src) elec.pw matches 1 run scoreboard players set t$(net) elec.pw 1")
fn("grid/cof_pub",
   "execute unless data entity @s data.tr run function elec:grid/migrate",
   "execute unless score @s elec.st matches 1 run return 0",
   "function elec:cof/pub with entity @s data")
fn("cof/pub", "$execute if score t$(tr) elec.pw matches 1 run scoreboard players set n$(net) elec.pw 1")

# ---- charges (puissance consommée, en W, sur le réseau BT de chaque coffret)
fn("grid/addload", "$scoreboard players operation n$(net) elec.load += #w elec")
load_lines = ["execute unless score @s elec.sig matches 1 run return 0", "scoreboard players set #w elec 0"]
for t, w in WATT.items():
    load_lines.append(f"execute if entity @s[tag=elec.{t}] run scoreboard players set #w elec {w}")
load_lines += ["execute if entity @s[tag=elec.moteur] if score @s elec.tmr matches 1.. run scoreboard players set #w elec 9000",
               "execute if entity @s[tag=elec.moteur] if score @s elec.tmr matches 1.. run scoreboard players remove @s elec.tmr 1",
               "execute if entity @s[tag=elec.conv] if score @s elec.tmr matches 1.. run scoreboard players set #w elec 4500",
               "execute if entity @s[tag=elec.conv] if score @s elec.tmr matches 1.. run scoreboard players remove @s elec.tmr 1",
               "function elec:grid/addload with entity @s data"]
fn("grid/outload", load_lines)
patch("dev/out", "execute if score @s elec.sig matches 1 if entity @s[tag=elec.conv] run function elec:dev/conv_move",
      "function elec:grid/outload\nexecute if score @s elec.sig matches 1 if entity @s[tag=elec.conv] run function elec:dev/conv_move")
# courant d'appel au démarrage des moteurs (6 x In pendant 1 s)
patch("dev/out_chg", "scoreboard players operation #uid elec = @s elec.uid",
      "scoreboard players operation #uid elec = @s elec.uid\n"
      "execute if entity @s[tag=elec.moteur] if score @s elec.sig matches 1 run scoreboard players set @s elec.tmr 20\n"
      "execute if entity @s[tag=elec.conv] if score @s elec.sig matches 1 run scoreboard players set @s elec.tmr 20\n"
      'execute if entity @s[tag=elec.radiateur] if score @s elec.sig matches 1 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{Name:"minecraft:orange_concrete"},brightness:{sky:15,block:15}}\n'
      'execute if entity @s[tag=elec.radiateur] if score @s elec.sig matches 0 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{Name:"minecraft:gray_concrete"},brightness:{sky:0,block:0}}')
patch("plc/tick", "scoreboard players set @s elec.last 1",
      "scoreboard players set @s elec.last 1\nscoreboard players set #w elec 50\nfunction elec:grid/addload with entity @s data")

# ---- borne de recharge
fn("grid/borne",
   "function elec:dev/pwr with entity @s data",
   "scoreboard players set #w elec 7360",
   "execute if score @s elec.st matches 1 if score @s elec.pwr matches 1 run function elec:grid/addload with entity @s data",
   "execute if score #m10 elec matches 3 run function elec:grid/borne_vis")
fn("grid/borne_vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   'data modify storage elec:scr st set value {text:"HORS TENSION",color:"red"}',
   'execute if score @s elec.pwr matches 1 if score @s elec.st matches 0 run data modify storage elec:scr st set value {text:"PRÊTE\\nbranchez le véhicule",color:"green"}',
   'execute if score @s elec.pwr matches 1 if score @s elec.st matches 1 run data modify storage elec:scr st set value {text:"EN CHARGE\\n7,4 kW · 32 A",color:"aqua"}',
   "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st",
   'execute if score @s elec.pwr matches 1 if score @s elec.st matches 1 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{Name:"minecraft:cyan_concrete"},brightness:{sky:15,block:15}}',
   'execute if score @s elec.pwr matches 1 if score @s elec.st matches 0 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{Name:"minecraft:lime_concrete"},brightness:{sky:15,block:15}}',
   'execute if score @s elec.pwr matches 0 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{Name:"minecraft:gray_concrete"},brightness:{sky:0,block:0}}')
fn("use/borne",
   "function elec:dev/pwr with entity @s data",
   "execute if score @s elec.pwr matches 0 run return run " + bar("@a[tag=elec.actor]", "Borne hors tension : vérifiez le coffret et le transformateur.", "red"),
   "execute store success score @s elec.st if score @s elec.st matches 0",
   "playsound minecraft:block.note_block.pling block @a ~ ~ ~ 0.5 1.6",
   "execute if score @s elec.st matches 1 run " + bar("@a[tag=elec.actor]", "Recharge démarrée : 7,4 kW (32 A) sur le réseau", "aqua"),
   "execute if score @s elec.st matches 0 run " + bar("@a[tag=elec.actor]", "Recharge arrêtée", "gray"),
   "function elec:grid/borne_vis")

# ---- protection des coffrets : thermique (surcharge) + magnétique (court-circuit)
fn("grid/cof_prot",
   "execute unless score @s elec.st matches 1 run return run function elec:grid/cool",
   "function elec:grid/cof_load with entity @s data",
   "scoreboard players operation #ia elec = #w elec",
   "scoreboard players operation #ia elec *= #10 elec",
   "scoreboard players operation #ia elec /= #230 elec",
   "scoreboard players operation @s elec.amp = #ia elec",
   "scoreboard players operation #den elec = @s elec.cal",
   "scoreboard players operation #den elec *= #230 elec",
   "execute if score #den elec matches ..0 run scoreboard players set #den elec 3680",
   "scoreboard players operation #pct elec = #w elec",
   "scoreboard players operation #pct elec *= #100 elec",
   "scoreboard players operation #pct elec /= #den elec",
   "scoreboard players operation @s elec.pct = #pct elec",
   "execute if score #pct elec matches 1000.. run return run function elec:grid/cof_trip_mag",
   "execute if score #pct elec matches 114.. run scoreboard players operation @s elec.heat += #pct elec",
   "execute if score #pct elec matches 114.. run scoreboard players remove @s elec.heat 100",
   "execute if score #pct elec matches ..113 run function elec:grid/cool",
   "execute if score @s elec.heat matches 12000.. run return run function elec:grid/cof_trip_th",
   "execute if score @s elec.tr matches 1.. run function elec:grid/tr_addload with entity @s data")
fn("grid/cof_load", "$scoreboard players operation #w elec = n$(net) elec.load")
fn("grid/tr_addload", "$scoreboard players operation t$(tr) elec.load += #w elec")
fn("grid/cool",
   "scoreboard players remove @s elec.heat 25",
   "execute if score @s elec.heat matches ..-1 run scoreboard players set @s elec.heat 0")
fn("grid/cof_trip_th",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 2",
   "scoreboard players set @s elec.heat 0",
   "function elec:cof/vis",
   "playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 1 0.8",
   tell("@a[distance=..24]", tc("⚡ Surcharge : ", "gold"), tc("le disjoncteur du coffret n°", "yellow"), sc("@s", "elec.net"),
        tc(" a déclenché (relais thermique). Réduisez la charge ou augmentez le calibre.", "yellow")))
fn("grid/cof_trip_mag",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 3",
   "scoreboard players set @s elec.heat 0",
   "function elec:cof/vis",
   "function elec:grid/cc_fx_small",
   tell("@a[distance=..24]", tc("⚡ Court-circuit : ", "red"), tc("déclenchement magnétique instantané du coffret n°", "yellow"), sc("@s", "elec.net")))

# ---- protection des transformateurs
fn("grid/tr_prot",
   "execute unless score @s elec.st matches 1 run return run function elec:grid/cool",
   "function elec:grid/tr_load with entity @s data",
   "scoreboard players operation #den elec = @s elec.kva",
   "scoreboard players operation #den elec *= #10 elec",
   "execute if score #den elec matches ..0 run scoreboard players set #den elec 500",
   "scoreboard players operation #pct elec = #w elec",
   "scoreboard players operation #pct elec /= #den elec",
   "scoreboard players operation @s elec.pct = #pct elec",
   "execute if score #pct elec matches 500.. run return run function elec:grid/tr_trip_cc",
   "execute if score #pct elec matches 106.. run scoreboard players operation @s elec.heat += #pct elec",
   "execute if score #pct elec matches 106.. run scoreboard players remove @s elec.heat 100",
   "execute if score #pct elec matches ..105 run function elec:grid/cool",
   "execute if score #pct elec matches 111.. if score #m10 elec matches 0 run particle minecraft:large_smoke ~ ~0.6 ~ 0.25 0.1 0.25 0.01 4",
   "execute if score @s elec.heat matches 40000.. run function elec:grid/tr_trip_th")
fn("grid/tr_load", "$scoreboard players operation #w elec = t$(net) elec.load")
fn("grid/tr_trip_th",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 2",
   "scoreboard players set @s elec.heat 0",
   "function elec:grid/tr_vis",
   "playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 1 0.5",
   tell("@a[distance=..48]", tc("⚡ Transformateur n°", "gold"), sc("@s", "elec.net"),
        tc(" en surcharge : déclenchement du disjoncteur BT général. Tous les coffrets reliés sont hors tension.", "yellow")))
fn("grid/tr_trip_cc",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 3",
   "function elec:grid/tr_vis",
   "function elec:grid/cc_fx_small",
   tell("@a[distance=..48]", tc("⚡ Court-circuit BT au transformateur n°", "red"), sc("@s", "elec.net")))

# ---- effets de court-circuit / arc
fn("grid/cc_fx_small",
   "particle minecraft:electric_spark ~ ~0.3 ~ 0.3 0.3 0.3 0.8 60",
   "particle minecraft:large_smoke ~ ~0.3 ~ 0.2 0.2 0.2 0.02 12",
   "playsound minecraft:block.redstone_torch.burnout block @a ~ ~ ~ 1 0.8",
   "playsound minecraft:entity.generic.explode block @a ~ ~ ~ 0.4 1.8")
fn("grid/cc_fx_big",
   "particle minecraft:explosion ~ ~0.5 ~ 0.4 0.4 0.4 0 6",
   "particle minecraft:electric_spark ~ ~0.5 ~ 0.6 0.6 0.6 1.2 160",
   "particle minecraft:lava ~ ~0.5 ~ 0.3 0.3 0.3 0 12",
   "particle minecraft:large_smoke ~ ~0.8 ~ 0.4 0.4 0.4 0.03 40",
   "playsound minecraft:entity.lightning_bolt.impact block @a ~ ~ ~ 1.2 1.2",
   "playsound minecraft:entity.generic.explode block @a ~ ~ ~ 1 1",
   "execute as @a[distance=..2.5,gamemode=!creative,gamemode=!spectator] run damage @s 8 minecraft:lightning_bolt",
   "execute as @a[distance=..2.5] run " + f'title @s actionbar {tc("⚡ ARC ÉLECTRIQUE – brûlure !", "red", bold=True)}')

# ---- eau sur un appareil sous tension -> court-circuit
fn("grid/water",
   "scoreboard players set #wet elec 0",
   "execute if block ~ ~ ~ minecraft:water run scoreboard players set #wet elec 1",
   "execute if block ~ ~1 ~ minecraft:water run scoreboard players set #wet elec 1",
   "execute positioned ^ ^ ^1 if block ~ ~ ~ minecraft:water run scoreboard players set #wet elec 1",
   "execute if score #wet elec matches 0 run return 0",
   "function elec:comp/volt",
   "execute if score #volt elec matches 200.. run function elec:grid/fault")
fn("grid/fault",
   "function elec:grid/cc_fx_big",
   tell("@a[distance=..24]", tc("⚡ Court-circuit : ", "red", bold=True), tc("de l'eau est entrée dans un appareil sous tension !", "red")),
   "execute if entity @s[tag=elec.transfo] run scoreboard players set @s elec.st 3",
   "execute if entity @s[tag=elec.transfo] run return run function elec:grid/tr_vis",
   "execute if entity @s[tag=elec.source] run scoreboard players set @s elec.st 2",
   "execute if entity @s[tag=elec.source] run scoreboard players set @s elec.cause 3",
   "execute if entity @s[tag=elec.source] run return run function elec:grid/src_vis",
   "execute if entity @s[tag=elec.coffret] run return run function elec:grid/cof_trip_mag",
   "scoreboard players operation #net elec = @s elec.net",
   "execute as @e[type=minecraft:marker,tag=elec.coffret,scores={elec.st=1}] if score @s elec.net = #net elec at @s run function elec:grid/cof_trip_mag")

# ---- zone de voisinage HTA / HTB (avertissement)
fn("grid/dma",
   "execute if entity @s[tag=elec.transfo] run " + bar("@a[distance=..4]", "⚠ DANGER – zone de voisinage HTA 20 kV : ne pas démonter sans consignation", "red"),
   "execute if entity @s[tag=elec.source] run " + bar("@a[distance=..5]", "⚠ DANGER DE MORT – HTB 63 kV : consignation obligatoire avant toute intervention", "red"))

# ---- affichages transfo / poste source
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

# ---- coffret : affichage complet (calibre, courant, cause du déclenchement)
fn("cof/stat",
   "$data modify storage elec:scr st set value [{text:\"Q1 · réseau n°$(net) · $(cal) A\\n\",color:\"white\"}]",
   "execute if score @s elec.st matches 1 run " + S_("● I  EN SERVICE", "red"),
   "execute if score @s elec.st matches 0 run " + S_("○ O  HORS SERVICE", "green"),
   "execute if score @s elec.st matches 2 if score @s elec.cause matches 1 run " + S_("⚡ Déclenché : défaut différentiel", "gold"),
   "execute if score @s elec.st matches 2 if score @s elec.cause matches 2 run " + S_("⚡ Déclenché : surcharge", "gold"),
   "execute if score @s elec.st matches 2 if score @s elec.cause matches 3 run " + S_("⚡ Déclenché : court-circuit", "red"),
   "execute if score @s elec.st matches 2 if score @s elec.cause matches 4 run " + S_("⚡ Déclenché : test différentiel", "gold"),
   "execute if score @s elec.st matches 2 unless score @s elec.cause matches 1.. run " + S_("⚡ Déclenché", "gold"),
   "execute if score @s elec.st matches 1 run function elec:grid/cof_up with entity @s data",
   "execute if score @s elec.lock matches 1.. run " + S_("\n⚠ CONSIGNÉ", "yellow", bold=True),
   "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st")
fn("grid/cof_up",
   "$execute store result score #up elec run scoreboard players get t$(tr) elec.pw",
   "execute if score #up elec matches 0 run " + S_("\n⚠ Pas de tension amont (transfo)", "gold"),
   "execute if score #up elec matches 1 run function elec:grid/cof_amp")
fn("grid/cof_amp",
   "scoreboard players operation #x elec = @s elec.amp",
   "scoreboard players operation #x elec /= #10 elec",
   "execute store result storage elec:scr v.ax int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.amp",
   "scoreboard players operation #x elec %= #10 elec",
   "execute store result storage elec:scr v.ay int 1 run scoreboard players get #x elec",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.pct",
   "function elec:grid/cof_amp2 with storage elec:scr v")
fn("grid/cof_amp2", '$data modify storage elec:scr st append value {text:"\\nI = $(ax),$(ay) A · $(p) %",color:"aqua"}')

# ---- tension présente sur chaque appareil (VAT, multimètre, électrisation)
fn("comp/volt",
   "scoreboard players set #volt elec 0",
   "execute if entity @s[tag=elec.source] if score @s elec.st matches 1 run return run scoreboard players set #volt elec 63000",
   "execute if entity @s[tag=elec.transfo] run return run function elec:grid/tr_volt with entity @s data",
   "function elec:dev/pwr with entity @s data",
   "execute if entity @s[tag=elec.coffret] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 230",
   "execute if entity @s[tag=elec.v24] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 24",
   "execute if entity @s[tag=elec.v230] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 230",
   "execute if entity @s[tag=elec.v400] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 400")
fn("grid/tr_volt",
   "$execute if score @s elec.st matches 1 if score s$(src) elec.pw matches 1 run scoreboard players set #volt elec 20000")

# ---- démontage sous tension : BT (gants possibles) / HT (arc mortel)
fn("comp/try_dismantle",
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
   "playsound minecraft:block.beacon.deactivate player @a ~ ~ ~ 1 2",
   "playsound minecraft:entity.player.hurt_on_fire player @a ~ ~ ~ 1 0.8",
   "execute if score #volt elec matches 1000.. run " + f'title @s title {tc("⚡ ARC ÉLECTRIQUE HT", "red", bold=True)}',
   "execute if score #volt elec matches ..999 run " + f'title @s title {tc("⚡ ÉLECTRISATION", "red", bold=True)}',
   f'title @s subtitle {tc("Partie active sous tension touchée", "gold")}',
   "execute if score #volt elec matches 1000.. run " + tell("@s", tc("⚡ Arc électrique haute tension ! ", "red", bold=True),
        tc("En HTA/HTB, les gants BT ne protègent pas : ouvrez l'appareil, posez le cadenas, vérifiez l'absence de tension.", "gold")),
   "execute if score #volt elec matches ..999 run " + tell("@s", tc("⚡ Électrisation ! ", "red", bold=True), tc("Vous avez touché une partie active sous ", "red"),
        '{score:{name:"#volt",objective:"elec"},color:"red"}', tc(" V. ", "red"),
        tc("Consignez avant d'intervenir : séparer, condamner, identifier, VAT, MALT-CC. Ou gants isolants en main gauche.", "gold")))
patch("comp/shock", "execute as @a[tag=elec.actor,limit=1] at @s run function elec:p/shock",
      "execute as @a[tag=elec.actor,limit=1] at @s run function elec:p/shock\nscoreboard players set #cause elec 1")
patch("cof/trip", "scoreboard players set @s elec.st 2", "scoreboard players set @s elec.st 2\nscoreboard players set @s elec.cause 1")

# ---- actions clic droit
fn("use/coffret",
   "execute if entity @a[tag=elec.actor,predicate=elec:sneak] if score @s elec.st matches 1 run return run function elec:grid/cof_test",
   "scoreboard players operation #st elec = @s elec.st",
   "execute if score #st elec matches 2 run scoreboard players set @s elec.st 0",
   "execute if score #st elec matches 2 run " + tell("@a[tag=elec.actor]", tc("Disjoncteur réarmé sur O. ", "yellow"),
                                                    tc("Recherchez la cause du défaut avant de remettre sous tension !", "gray")),
   "execute if score #st elec matches 1 run scoreboard players set @s elec.st 0",
   "execute if score #st elec matches 1 run " + bar("@a[tag=elec.actor]", "Disjoncteur ouvert (O) – aval hors tension", "green"),
   "execute if score #st elec matches 0 if score @s elec.lock matches 1.. run " + tell(
       "@a[tag=elec.actor]", tc("⚠ COFFRET CONSIGNÉ ", "red", bold=True), tc("– le cadenas interdit la fermeture du disjoncteur.", "red")),
   "execute if score #st elec matches 0 if score @s elec.lock matches 1.. run return run playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 0.5 0.6",
   "execute if score #st elec matches 0 run scoreboard players set @s elec.st 1",
   "execute if score #st elec matches 0 run scoreboard players set @s elec.cause 0",
   "execute if score #st elec matches 0 run " + bar("@a[tag=elec.actor]", "Disjoncteur fermé (I) – aval sous tension (si le transfo est en service)", "red"),
   "playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 0.8 1.3",
   "function elec:cof/vis")
fn("grid/cof_test",
   "scoreboard players set @s elec.st 2",
   "scoreboard players set @s elec.cause 4",
   "playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 1 0.9",
   tell("@a[tag=elec.actor]", tc("✔ Test du différentiel 30 mA : déclenchement correct. ", "green"), tc("Clic droit pour réarmer.", "gray")),
   "function elec:cof/vis")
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
    "playsound minecraft:block.iron_door.close block @a ~ ~ ~ 1 0.7",
    "playsound minecraft:block.beacon.power_select block @a ~ ~ ~ 0.5 1.4"]
fn("use/transfo",
   "execute if score @s elec.st matches 3 if score @s elec.lock matches 1.. run return run function elec:grid/tr_fuses",
   "execute if score @s elec.st matches 3 run return run " + tell("@a[tag=elec.actor]", tc("✖ Fusibles HTA fondus. ", "red"),
        tc("Consignez le transformateur (cadenas) puis clic droit pour remplacer les fusibles.", "gray")),
   TOGGLE_HT("Interrupteur HTA", "Interrupteur HTA fermé – transformateur en service", "Interrupteur HTA ouvert – BT hors tension"),
   "function elec:grid/tr_vis")
fn("grid/tr_fuses",
   "scoreboard players set @s elec.st 0",
   "playsound minecraft:block.chain.place block @a ~ ~ ~ 1 1",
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

# ---- outils
fn("tool/pince",
   "execute if entity @s[tag=elec.coffret] run return run function elec:tool/pince_cof",
   "execute if entity @s[tag=elec.transfo] run return run function elec:tool/pince_tr",
   "function elec:dev/pwr with entity @s data",
   "scoreboard players set #w elec 0",
   [f"execute if entity @s[tag=elec.{t}] if score @s elec.sig matches 1 run scoreboard players set #w elec {w}" for t, w in WATT.items()],
   "execute if entity @s[tag=elec.borne] if score @s elec.st matches 1 if score @s elec.pwr matches 1 run scoreboard players set #w elec 7360",
   "execute if entity @s[tag=elec.api] if score @s elec.pwr matches 1 run scoreboard players set #w elec 50",
   "scoreboard players operation #w elec *= #10 elec",
   "scoreboard players operation #w elec /= #230 elec",
   "function elec:tool/pince_show")
fn("tool/pince_show",
   "scoreboard players operation #x elec = #w elec",
   "scoreboard players operation #x elec /= #10 elec",
   "execute store result storage elec:scr v.ax int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = #w elec",
   "scoreboard players operation #x elec %= #10 elec",
   "execute store result storage elec:scr v.ay int 1 run scoreboard players get #x elec",
   "function elec:tool/pince_msg with storage elec:scr v")
fn("tool/pince_msg", '$title @a[tag=elec.actor] actionbar [{text:"Pince ampèremétrique : ",color:"yellow"},{text:"I = $(ax),$(ay) A",color:"aqua"}]')
fn("tool/pince_cof",
   "execute unless score @s elec.st matches 1 run return run " + bar("@a[tag=elec.actor]", "Pince ampèremétrique : I = 0 A (disjoncteur ouvert)", "yellow"),
   "execute store result storage elec:scr v.c int 1 run scoreboard players get @s elec.cal",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.pct",
   "scoreboard players operation #x elec = @s elec.amp",
   "scoreboard players operation #x elec /= #10 elec",
   "execute store result storage elec:scr v.ax int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = @s elec.amp",
   "scoreboard players operation #x elec %= #10 elec",
   "execute store result storage elec:scr v.ay int 1 run scoreboard players get #x elec",
   "function elec:tool/pince_cof2 with storage elec:scr v")
fn("tool/pince_cof2", '$title @a[tag=elec.actor] actionbar [{text:"Pince : ",color:"yellow"},{text:"I = $(ax),$(ay) A",color:"aqua"},{text:" · calibre $(c) A · charge $(p) %",color:"gray"}]')
fn("tool/pince_tr",
   "function elec:grid/tr_load with entity @s data",
   "scoreboard players operation #x elec = #w elec",
   "scoreboard players operation #x elec /= #1000 elec",
   "execute store result storage elec:scr v.kw int 1 run scoreboard players get #x elec",
   "execute store result storage elec:scr v.kva int 1 run scoreboard players get @s elec.kva",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get @s elec.pct",
   "execute unless score @s elec.st matches 1 run data modify storage elec:scr v.p set value 0",
   "execute unless score @s elec.st matches 1 run data modify storage elec:scr v.kw set value 0",
   "function elec:tool/pince_tr2 with storage elec:scr v")
fn("tool/pince_tr2", '$title @a[tag=elec.actor] actionbar [{text:"Pince (côté BT) : ",color:"yellow"},{text:"$(kw) kW",color:"aqua"},{text:" sur $(kva) kVA · charge $(p) %",color:"gray"}]')

fn("tool/vat",
   "function elec:comp/volt",
   "execute if score #volt elec matches 60000.. run return run function elec:grid/vat_ht {txt:\"HTB 63 kV\"}",
   "execute if score #volt elec matches 1000.. run return run function elec:grid/vat_ht {txt:\"HTA 20 kV\"}",
   "execute if score #volt elec matches 1.. run title @a[tag=elec.actor] actionbar [" + tc("VAT : ⚠ PRÉSENCE DE TENSION ", "red", bold=True) + ',{score:{name:"#volt",objective:"elec"},color:"red"},' + tc(" V", "red") + "]",
   "execute if score #volt elec matches 1.. run playsound minecraft:block.note_block.pling block @a ~ ~ ~ 0.7 2",
   "execute if score #volt elec matches 0 run " + bar("@a[tag=elec.actor]", "VAT : ✔ ABSENCE DE TENSION (testez la VAT avant/après sur une source connue)", "green"),
   "execute if score #volt elec matches 0 run playsound minecraft:block.note_block.bit block @a ~ ~ ~ 0.5 0.7")
fn("grid/vat_ht",
   '$title @a[tag=elec.actor] actionbar [{text:"VAT HT : ⚠ PRÉSENCE DE TENSION $(txt) – DANGER DE MORT",color:"red",bold:true}]',
   "playsound minecraft:block.note_block.pling block @a ~ ~ ~ 1 2",
   "playsound minecraft:block.note_block.pling block @a ~ ~ ~ 1 1.5")
patch("tool/multi", 'execute if entity @s[tag=elec.pc] run',
      'execute if entity @s[tag=elec.transfo] run ' + bar("@a[tag=elec.actor]", "Multimètre : côté BT 400 V entre phases / 230 V phase-neutre (si en service). Côté HTA : interdit !", "yellow") + "\n"
      'execute if entity @s[tag=elec.source] run ' + bar("@a[tag=elec.actor]", "Multimètre : interdit en HTB ! Utilisez la VAT HT et la perche.", "red") + "\n"
      'execute if entity @s[tag=elec.borne] run ' + bar("@a[tag=elec.actor]", "Multimètre : 230 V~ si le coffret est fermé · pince pour le courant", "yellow") + "\n"
      'execute if entity @s[tag=elec.pc] run')
fn("tool/cadenas",
   "execute unless entity @s[tag=elec.coffret] unless entity @s[tag=elec.transfo] unless entity @s[tag=elec.source] run return run " + bar("@a[tag=elec.actor]", "Le cadenas se pose sur un coffret, un transformateur ou un poste source.", "gray"),
   "scoreboard players operation #pid elec = @a[tag=elec.actor,limit=1] elec.pid",
   "execute if score @s elec.st matches 1 run return run " + tell("@a[tag=elec.actor]", tc("Séparez d'abord : ", "red"), tc("ouvrez l'appareil (O) avant de le condamner.", "gray")),
   "execute if score @s elec.lock matches 1.. unless score @s elec.lock = #pid elec run return run " + tell("@a[tag=elec.actor]", tc("Ce cadenas appartient à un autre intervenant !", "red")),
   "execute if score @s elec.lock matches 1.. run return run function elec:tool/cadenas_off",
   "scoreboard players operation @s elec.lock = #pid elec",
   "playsound minecraft:block.chain.place block @a ~ ~ ~ 1 1.2",
   tell("@a[tag=elec.actor]", tc("⚠ Appareil condamné (cadenas posé). ", "yellow"), tc("Identifiez le circuit puis vérifiez l'absence de tension avec la VAT.", "gray")),
   "function elec:grid/vis_any")
patch("tool/cadenas_off", "function elec:cof/vis", "function elec:grid/vis_any")
fn("grid/vis_any",
   "execute if entity @s[tag=elec.coffret] run function elec:cof/vis",
   "execute if entity @s[tag=elec.transfo] run function elec:grid/tr_vis",
   "execute if entity @s[tag=elec.source] run function elec:grid/src_vis")
patch("lbl/upd", "execute if entity @s[tag=elec.api] run function elec:plc/leds",
      "execute if entity @s[tag=elec.api] run function elec:plc/leds\n"
      "execute if entity @s[tag=elec.transfo] run function elec:grid/tr_vis\n"
      "execute if entity @s[tag=elec.source] run function elec:grid/src_vis\n"
      "execute if entity @s[tag=elec.borne] run function elec:lbl/borne with entity @s data\n"
      "execute if entity @s[tag=elec.borne] run function elec:grid/borne_vis")
fn("lbl/borne", '$' + LBLSEL + ' {text:"Réseau n°$(net)",color:"black"}')

# ---- pose : numéros, liens amont, valeurs par défaut
patch("place/setup", "execute if entity @s[tag=elec.api] run function elec:place/free_net",
      "execute if entity @s[tag=elec.api] run function elec:place/free_net\n"
      "execute if entity @s[tag=elec.source] run function elec:place/free_src\n"
      "execute if entity @s[tag=elec.transfo] run function elec:place/free_tr")
patch("place/setup", "execute store result entity @s data.net int 1 run scoreboard players get #n elec",
      "execute store result entity @s data.net int 1 run scoreboard players get #n elec\n"
      "execute if entity @s[tag=elec.coffret] run function elec:place/link_tr\n"
      "execute if entity @s[tag=elec.transfo] run function elec:place/link_src")
patch("place/setup", "playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 0.6 1.6",
      "playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 0.6 1.6\n"
      'execute if entity @s[tag=elec.source] run interaction_height_placeholder\n'
      "execute if entity @s[tag=elec.source] as @a[tag=elec.placer] run " + tell("@s", tc("Poste source n°", "red"), sc("#n"), tc(" en service (63 kV / 20 kV). Reliez-y vos transformateurs.", "gray")) + "\n"
      "execute if entity @s[tag=elec.transfo] as @a[tag=elec.placer] run " + tell("@s", tc("Transformateur n°", "red"), sc("#n"), tc(" posé (50 kVA). Clic droit pour fermer l'interrupteur HTA. Tournevis : poste source, puissance.", "gray")))
F["data/elec/function/place/setup.mcfunction"] = F["data/elec/function/place/setup.mcfunction"].replace(
    "execute if entity @s[tag=elec.source] run interaction_height_placeholder\n",
    "execute if entity @s[tag=elec.source] as @e[type=minecraft:interaction,tag=elec.hit,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s height set value 2.0f\n")
for kind, tag in (("src", "source"), ("tr", "transfo")):
    fn(f"place/free_{kind}",
       "scoreboard players set #n elec 0",
       [f"execute if score #n elec matches 0 unless entity @e[type=minecraft:marker,tag=elec.{tag},tag=!elec.new,scores={{elec.net={i}}}] run scoreboard players set #n elec {i}" for i in range(1, 9)],
       "execute if score #n elec matches 0 run scoreboard players set #n elec 8",
       "scoreboard players set @s elec.heat 0",
       "scoreboard players set @s elec.cause 0")
F["data/elec/function/place/t/source.mcfunction"] += "scoreboard players set @s elec.st 1\n"
fn("place/link_tr",
   "scoreboard players set #t elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.transfo,tag=!elec.new,sort=nearest,limit=1,distance=..64] run scoreboard players operation #t elec = @s elec.net",
   "scoreboard players operation @s elec.tr = #t elec",
   "execute store result entity @s data.tr int 1 run scoreboard players get #t elec",
   "data modify entity @s data.cal set value 16",
   "scoreboard players set @s elec.cal 16",
   "scoreboard players set @s elec.heat 0")
fn("place/link_src",
   "scoreboard players set #t elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.source,tag=!elec.new,sort=nearest,limit=1,distance=..96] run scoreboard players operation #t elec = @s elec.net",
   "scoreboard players operation @s elec.src = #t elec",
   "execute store result entity @s data.src int 1 run scoreboard players get #t elec",
   "data modify entity @s data.kva set value 50",
   "scoreboard players set @s elec.kva 50")
patch("place/t/source", "setblock ~ ~ ~ minecraft:barrier",
      "setblock ~ ~ ~ minecraft:barrier\nexecute if block ~ ~1 ~ minecraft:air run setblock ~ ~1 ~ minecraft:barrier")
patch("comp/dismantle", "execute if entity @s[tag=elec.solid] run setblock ~ ~ ~ minecraft:air",
      "execute if entity @s[tag=elec.solid] run setblock ~ ~ ~ minecraft:air\n"
      "execute if entity @s[tag=elec.source] if block ~ ~1 ~ minecraft:barrier run setblock ~ ~1 ~ minecraft:air")

# ---- câblage / réglages (palettes) : coffret, transfo, poste source
def btn_cfg(label, val, color="white", tip=None, w=34):
    b = {"label": {"text": label, "color": color}, "width": w, "action": {"type": "minecraft:run_command", "command": f"trigger elec.cfg set {val}"}}
    if tip:
        b["tooltip"] = tip
    return b


cfgCOF = ([btn_cfg(f"API{i}", i, tip=f"Réseau / automate n°{i}") for i in range(1, 9)] +
          [btn_cfg(f"TR{i}", 30 + i, "gold", f"Alimenté par le transformateur n°{i}") for i in range(1, 9)] +
          [btn_cfg("Direct", 30, "gray", "Branché sur le réseau public (sans transfo)")] +
          [btn_cfg(f"{a} A", 40 + i + 1, "aqua", f"Calibre du disjoncteur : {a} A") for i, a in enumerate(CAL)] +
          [btn_cfg("✔ OK", 99, "green")])
cfgTR = ([btn_cfg(f"TR{i}", 50 + i, "gold", f"Numéro du transformateur : {i}") for i in range(1, 9)] +
         [btn_cfg(f"PS{i}", 60 + i, "red", f"Alimenté par le poste source n°{i}") for i in range(1, 9)] +
         [btn_cfg("Direct", 60, "gray", "Raccordé directement au réseau HTA")] +
         [btn_cfg(f"{k}", 70 + i + 1, "aqua", f"Puissance : {k} kVA") for i, k in enumerate(KVA)] +
         [btn_cfg("✔ OK", 99, "green")])
cfgPS = [btn_cfg(f"PS{i}", 80 + i, "red", f"Numéro du poste source : {i}") for i in range(1, 9)]
F["data/elec/function/init/ui.mcfunction"] += (
    f"data modify storage elec:tok cfgCOF set value {snbt(cfgCOF)}\n"
    f"data modify storage elec:tok cfgTR set value {snbt(cfgTR)}\n"
    f"data modify storage elec:tok cfgPS set value {snbt(cfgPS)}\n")

fn("ui/cfg_open",
   "tag @e[type=minecraft:marker,tag=elec.cfgc] remove elec.cfgc",
   "scoreboard players operation #sel elec = @s elec.sel",
   "execute as @e[type=minecraft:marker,tag=elec.comp,distance=..10] if score @s elec.uid = #sel elec run tag @s add elec.cfgc",
   "execute unless entity @e[type=minecraft:marker,tag=elec.cfgc] run return 0",
   "data modify storage elec:ui d set value {}",
   "execute as @e[type=minecraft:marker,tag=elec.cfgc,limit=1] run function elec:ui/cfg_idx",
   'data modify storage elec:ui d.title set value "Réglage du numéro"',
   'data modify storage elec:ui d.hint set value "Choisissez le numéro de réseau / d\'automate."',
   "data modify storage elec:ui d.acts set from storage elec:tok cfg1",
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.in] run data modify storage elec:ui d.title set value "Câblage d\'une entrée"',
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run data modify storage elec:ui d.title set value "Câblage d\'une sortie"',
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.in] run data modify storage elec:ui d.hint set value "Ligne du haut : l\'automate.  Ligne du bas : la borne d\'entrée I1 à I8."',
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run data modify storage elec:ui d.hint set value "Ligne du haut : l\'automate.  Ligne du bas : la borne de sortie Q1 à Q8."',
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.in] run data modify storage elec:ui d.acts set from storage elec:tok cfgIO",
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run data modify storage elec:ui d.acts set from storage elec:tok cfgQO",
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.coffret] run data modify storage elec:ui d.title set value "Coffret électrique"',
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.coffret] run data modify storage elec:ui d.hint set value "1. Réseau / automate alimenté   2. Transformateur amont   3. Calibre du disjoncteur"',
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.coffret] run data modify storage elec:ui d.acts set from storage elec:tok cfgCOF",
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.transfo] run data modify storage elec:ui d.title set value "Transformateur HTA/BT"',
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.transfo] run data modify storage elec:ui d.hint set value "1. Numéro du transfo   2. Poste source amont   3. Puissance (kVA)"',
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.transfo] run data modify storage elec:ui d.acts set from storage elec:tok cfgTR",
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.source] run data modify storage elec:ui d.title set value "Poste source HTB/HTA"',
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.source] run data modify storage elec:ui d.acts set from storage elec:tok cfgPS",
   "function elec:ui/cfg_mark with storage elec:ui d",
   "execute if score #j elec matches 0.. run function elec:ui/cfg_mark2 with storage elec:ui d",
   "execute if score #k elec matches 0.. run function elec:ui/cfg_mark3 with storage elec:ui d",
   "function elec:ui/cfg_show with storage elec:ui d")
fn("ui/cfg_idx",
   "execute store result score #i elec run data get entity @s data.net",
   "scoreboard players remove #i elec 1",
   "scoreboard players set #j elec -1",
   "scoreboard players set #k elec -1",
   "execute if entity @s[tag=elec.in] store result score #j elec run data get entity @s data.ch",
   "execute if entity @s[tag=elec.in] run scoreboard players add #j elec 8",
   "execute if entity @s[tag=elec.out] store result score #j elec run data get entity @s data.ch",
   "execute if entity @s[tag=elec.out] run scoreboard players add #j elec 8",
   "execute if entity @s[tag=elec.coffret] store result score #j elec run data get entity @s data.tr",
   "execute if entity @s[tag=elec.coffret] run scoreboard players add #j elec 7",
   "execute if entity @s[tag=elec.coffret] if score #j elec matches 7 run scoreboard players set #j elec 16",
   [f"execute if entity @s[tag=elec.coffret] if score @s elec.cal matches {a} run scoreboard players set #k elec {17 + i}" for i, a in enumerate(CAL)],
   "execute if entity @s[tag=elec.transfo] store result score #j elec run data get entity @s data.src",
   "execute if entity @s[tag=elec.transfo] run scoreboard players add #j elec 7",
   "execute if entity @s[tag=elec.transfo] if score #j elec matches 7 run scoreboard players set #j elec 16",
   [f"execute if entity @s[tag=elec.transfo] if score @s elec.kva matches {k} run scoreboard players set #k elec {17 + i}" for i, k in enumerate(KVA)],
   "execute store result storage elec:ui d.i int 1 run scoreboard players get #i elec",
   "execute store result storage elec:ui d.j int 1 run scoreboard players get #j elec",
   "execute store result storage elec:ui d.k int 1 run scoreboard players get #k elec")
fn("ui/cfg_mark3",
   '$data modify storage elec:ui d.acts[$(k)].label.color set value "green"',
   '$data modify storage elec:ui d.acts[$(k)].label.underlined set value 1b')
F["data/elec/function/ui/cfg_mark.mcfunction"] = F["data/elec/function/ui/cfg_mark.mcfunction"]
fn("ui/t_cfg",
   "scoreboard players operation #val elec = @s elec.cfg",
   "scoreboard players set @s elec.cfg 0",
   "tag @e[type=minecraft:marker,tag=elec.cfgc] remove elec.cfgc",
   "scoreboard players operation #sel elec = @s elec.sel",
   "execute as @e[type=minecraft:marker,tag=elec.comp,distance=..10] if score @s elec.uid = #sel elec run tag @s add elec.cfgc",
   "execute unless entity @e[type=minecraft:marker,tag=elec.cfgc] run return run " + tell("@s", tc("Appareil introuvable (trop loin ?).", "red")),
   "scoreboard players set #dup elec 0",
   "scoreboard players set #reopen elec 0",
   "execute if score #val elec matches 1..8 if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.in] run scoreboard players set #reopen elec 1",
   "execute if score #val elec matches 1..8 if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run scoreboard players set #reopen elec 1",
   "execute if score #val elec matches 1..8 if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.coffret] run scoreboard players set #reopen elec 1",
   "execute if score #val elec matches 30..76 run scoreboard players set #reopen elec 1",
   "execute if score #val elec matches 21..28 run scoreboard players remove #val elec 20",
   "execute as @e[type=minecraft:marker,tag=elec.cfgc] at @s run function elec:ui/cfg_apply2",
   "playsound minecraft:item.spyglass.use master @s ~ ~ ~ 0.6 1.8",
   "execute if score #dup elec matches 2.. run " + tell("@s", tc("⚠ Deux appareils de ce type portent ce numéro !", "gold")),
   "execute if score #reopen elec matches 1 run return run function elec:ui/cfg_open",
   "execute if score #val elec matches 11..18 run return run function elec:ui/cfg_msg",
   tell("@s", tc("✔ Réglage enregistré.", "green")))
fn("ui/cfg_apply2",
   "execute if score #val elec matches 81..88 run scoreboard players remove #val elec 80",
   "execute if score #val elec matches 51..58 run scoreboard players remove #val elec 50",
   "execute if score #val elec matches 1..8 run function elec:ui/cfg_net",
   "execute if score #val elec matches 11..18 run function elec:ui/cfg_ch",
   "execute if score #val elec matches 30..38 run function elec:ui/cfg_tr",
   [f"execute if score #val elec matches {41 + i} run function elec:ui/cfg_cal {{a:{a}}}" for i, a in enumerate(CAL)],
   "execute if score #val elec matches 60..68 run function elec:ui/cfg_src",
   [f"execute if score #val elec matches {71 + i} run function elec:ui/cfg_kva {{k:{k}}}" for i, k in enumerate(KVA)],
   "function elec:grid/vis_any")
patch("ui/cfg_net", "execute if entity @s[tag=elec.api] as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #n elec run scoreboard players add #dup elec 1",
      "execute if entity @s[tag=elec.api] as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #n elec run scoreboard players add #dup elec 1\n"
      "execute if entity @s[tag=elec.transfo] as @e[type=minecraft:marker,tag=elec.transfo] if score @s elec.net = #n elec run scoreboard players add #dup elec 1\n"
      "execute if entity @s[tag=elec.source] as @e[type=minecraft:marker,tag=elec.source] if score @s elec.net = #n elec run scoreboard players add #dup elec 1")
fn("ui/cfg_tr",
   "scoreboard players operation @s elec.tr = #val elec",
   "scoreboard players remove @s elec.tr 30",
   "execute store result entity @s data.tr int 1 run scoreboard players get @s elec.tr")
fn("ui/cfg_src",
   "scoreboard players operation @s elec.src = #val elec",
   "scoreboard players remove @s elec.src 60",
   "execute store result entity @s data.src int 1 run scoreboard players get @s elec.src")
fn("ui/cfg_cal", "$scoreboard players set @s elec.cal $(a)", "$data modify entity @s data.cal set value $(a)")
fn("ui/cfg_kva", "$scoreboard players set @s elec.kva $(k)", "$data modify entity @s data.kva set value $(k)")

# ---- kit : moins de convoyeurs, plus les nouveaux appareils
F["data/elec/function/kit.mcfunction"] = F["data/elec/function/kit.mcfunction"].replace("loot give @s loot elec:item/conv\n" * 6, "loot give @s loot elec:item/conv\n" * 3)
