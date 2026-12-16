# =====================================================================  Zelio-style INTERFACE
# (executed by gen_dp.py in place of the old interface)
W = 42          # width of the grid cells (7 columns ≈ 300 px)
WP = 34         # width of the palette buttons (8 columns ≈ 290 px)
ZN = ["I", "Q", "M", "T", "C"]
ZCOL = {0: "yellow", 1: "green", 2: "aqua", 3: "light_purple", 4: "gold"}
ZTIP = {0: "entrée", 1: "sortie", 2: "bit interne", 3: "tempo écoulée", 4: "compteur atteint"}


def zname(k, n, nc=False):
    s = ZN[k] + str(n + 1)
    return s.lower() if nc else s


def act(code):
    return {"type": "minecraft:run_command", "command": f"trigger elec.ui set {code}"}


# ---- grid tables
gA, gB = {}, {}
for t in range(4):
    for k in range(5):
        for n in range(nk(k)):
            key = f"t{t}k{k}n{n}"
            if t < 2:
                gA[key] = {"label": {"text": "───", "color": "gray"}, "width": W,
                           "tooltip": "Fil – cliquer pour placer un contact", "action": act(9)}
                gB[key] = {"label": {"text": "───" if t == 1 else "·", "color": "gray"}, "width": W,
                           "tooltip": "Fil (dérivation)" if t == 1 else "Dérivation : cliquer pour ajouter un contact en parallèle (OU)",
                           "action": act(9)}
            else:
                nm = zname(k, n, t == 3)
                tip = ("Contact NF" if t == 3 else "Contact NO") + f" – {ZTIP[k]} {zname(k, n)}"
                gA[key] = {"label": {"text": nm, "color": "white"}, "width": W, "tooltip": tip, "action": act(9)}
                gB[key] = {"label": {"text": nm, "color": "aqua"}, "width": W, "tooltip": tip + " (en parallèle)", "action": act(9)}
QPRE = {1: "[", 2: "S", 3: "R", 4: "T", 5: "C", 6: "T"}
gQ = {}
for t in range(7):
    for k in range(1, 5):
        for n in range(nk(k)):
            lab = {"text": "( )", "color": "gray"} if t == 0 else {"text": QPRE[t] + ZN[k] + str(n + 1), "color": "yellow"}
            gQ[f"t{t}k{k}n{n}"] = {"label": lab, "width": W, "tooltip": "", "action": act(9)}
QTIP = {0: "Bobine : cliquer pour choisir", 1: "Bobine (contacteur)", 2: "Mise à 1 mémorisée (Set)", 3: "Mise à 0 (Reset)",
        4: "Tempo travail", 5: "Compteur", 6: "Télérupteur (bascule à chaque impulsion)"}
qtip = {}
for t in range(7):
    for p in range(8):
        extra = f" · {TON_TXT[p]}" if t == 4 else (f" · présélection {CTU_VAL[p]}" if t == 5 else "")
        qtip[f"t{t}p{p}"] = QTIP[t] + extra

HEAD = [("⇩ API", 10, "Transférer le programme du PC dans l'automate"),
        ("▶ / ■", 12, "Passer l'automate en RUN ou en STOP"),
        ("⇧ PC", 11, "Lire le programme de l'automate"),
        ("API ⟳", 13, "Changer d'automate cible"),
        ("Ex.", 15, "Charger un programme d'exemple"),
        ("Aide", 17, "Aide sur la notation"),
        ("Vider", 14, "Effacer tout le programme")]
ghead = [{"label": {"text": l, "color": "gold"}, "width": W, "tooltip": tip, "action": act(c)} for l, c, tip in HEAD]

# ---- wiring tables (palette)
cfgnet = [{"label": {"text": f"API{i}", "color": "white"}, "width": WP, "tooltip": f"Automate n°{i}", "action": {"type": "minecraft:run_command", "command": f"trigger elec.cfg set {i}"}} for i in range(1, 9)]
cfgnet1 = [{"label": {"text": f"n°{i}", "color": "white"}, "width": WP, "action": {"type": "minecraft:run_command", "command": f"trigger elec.cfg set {20 + i}"}} for i in range(1, 9)]
cfgI = [{"label": {"text": f"I{i}", "color": "yellow"}, "width": WP, "tooltip": f"Borne d'entrée I{i}", "action": {"type": "minecraft:run_command", "command": f"trigger elec.cfg set {10 + i}"}} for i in range(1, 9)]
cfgQ = [{"label": {"text": f"Q{i}", "color": "green"}, "width": WP, "tooltip": f"Borne de sortie Q{i}", "action": {"type": "minecraft:run_command", "command": f"trigger elec.cfg set {10 + i}"}} for i in range(1, 9)]

fn("init/ui",
   f"data modify storage elec:tok gA set value {snbt(gA)}",
   f"data modify storage elec:tok gB set value {snbt(gB)}",
   f"data modify storage elec:tok gQ set value {snbt(gQ)}",
   f"data modify storage elec:tok qtip set value {snbt(qtip)}",
   f"data modify storage elec:tok ghead set value {snbt(ghead)}",
   f"data modify storage elec:tok cfgIO set value {snbt(cfgnet + cfgI)}",
   f"data modify storage elec:tok cfgQO set value {snbt(cfgnet + cfgQ)}",
   f"data modify storage elec:tok cfg1 set value {snbt(cfgnet1)}")

# ---- opening / finding the PC
fn("ui/open_pc",
   "scoreboard players operation @s elec.pc = #uid elec",
   "function elec:ui/findpc",
   "function elec:ui/main",
   "tag @e[type=minecraft:marker,tag=elec.cur] remove elec.cur")
fn("ui/findpc",
   "tag @e[type=minecraft:marker,tag=elec.cur] remove elec.cur",
   "scoreboard players set #ok elec 0",
   "scoreboard players operation #pc elec = @s elec.pc",
   "execute as @e[type=minecraft:marker,tag=elec.pc,distance=..10] if score @s elec.uid = #pc elec run tag @s add elec.cur",
   "execute if entity @e[type=minecraft:marker,tag=elec.cur] run scoreboard players set #ok elec 1")

UI_CODES = [
    ("9", "function elec:ui/main"), ("10", "function elec:ui/transfer"), ("11", "function elec:ui/upload"),
    ("12", "function elec:ui/runstop"), ("13", "function elec:ui/cycle"), ("14", "dialog show @s elec:effacer"),
    ("15", "dialog show @s elec:exemples"), ("16", "function elec:ui/clear"), ("17", "dialog show @s elec:aide"),
    ("18", "function elec:ui/transfer_force"), (f"21..{20 + len(EXAMPLES)}", "function elec:ui/example"),
    ("96", "function elec:ui/clear_rung"), ("140..147", "function elec:ui/preset"),
    ("1000..1799", "function elec:ui/grid_click"),
]
fn("ui/t_ui",
   "scoreboard players operation #val elec = @s elec.ui",
   "scoreboard players set @s elec.ui 0",
   "execute if score #val elec matches 200..299 run return run function elec:ui/give",
   "function elec:ui/findpc",
   "execute if score #ok elec matches 1 run function elec:ui/t_ui2",
   "execute if score #ok elec matches 0 run " + tell("@s", tc("PC hors de portée (rapprochez-vous à moins de 10 blocs).", "red")),
   "tag @e[type=minecraft:marker,tag=elec.cur] remove elec.cur",
   "tag @e[type=minecraft:marker,tag=elec.tgt] remove elec.tgt")
fn("ui/t_ui2", [f"execute if score #val elec matches {rng} run return run {cmd}" for rng, cmd in UI_CODES])
fn("ui/give",
   "execute unless entity @s[gamemode=creative] run return run " + tell("@s", tc("Catalogue réservé au mode Créatif – utilisez /function elec:kit.", "red")),
   [f"execute if score #val elec matches {200 + i} run loot give @s loot elec:item/{t}" for i, t in enumerate(ALL_ITEMS)],
   "dialog show @s elec:catalogue")

# ---- main grid
fn("ui/main",
   "execute as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ui/main_status",
   "scoreboard players set #live elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ui/live_check",
   'data modify storage elec:ui m.lv set value "hors ligne"',
   'execute if score #live elec matches 1 run data modify storage elec:ui m.lv set value "● en ligne"',
   "data modify storage elec:ui g set from storage elec:tok ghead",
   "execute if score #live elec matches 1 as @e[type=minecraft:marker,tag=elec.src,limit=1] run function elec:grid/all",
   "execute if score #live elec matches 0 as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:grid/all",
   "data modify storage elec:ui m.g set from storage elec:ui g",
   "function elec:ui/main_show with storage elec:ui m",
   "tag @e[type=minecraft:marker,tag=elec.src] remove elec.src")
fn("ui/main_status",
   "execute store result storage elec:ui m.net int 1 run scoreboard players get @s elec.net",
   "scoreboard players operation #net elec = @s elec.net",
   'data modify storage elec:ui m.st set value "API absent"',
   "execute as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #net elec run function elec:ui/st_api")
fn("ui/st_api",
   'execute if score @s elec.pwr matches 0 run data modify storage elec:ui m.st set value "hors tension"',
   'execute if score @s elec.pwr matches 1 if score @s elec.run matches 1 run data modify storage elec:ui m.st set value "RUN"',
   'execute if score @s elec.pwr matches 1 if score @s elec.run matches 0 run data modify storage elec:ui m.st set value "STOP"')
fn("ui/live_check",
   "scoreboard players operation #net elec = @s elec.net",
   "execute as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #net elec if score @s elec.pwr matches 1 run tag @s add elec.src",
   "execute unless entity @e[type=minecraft:marker,tag=elec.src] run return 0",
   "data modify storage elec:tmp cmp set from entity @s data.p",
   "execute store success score #diff elec run data modify storage elec:tmp cmp set from entity @e[type=minecraft:marker,tag=elec.src,limit=1] data.p",
   "execute if score #diff elec matches 0 run scoreboard players set #live elec 1")

fn("grid/all", [f"function elec:grid/r{r}" for r in range(8)])


def gapp(btn):
    return f"data modify storage elec:ui g append value {snbt(btn)}"


def gcmd(code):
    return f'data modify storage elec:ui g[-1].action.command set value "trigger elec.ui set {code}"'


for r in range(8):
    base = 1000 + r * 100
    P_ = f"data.p.r{r}"
    L = [gapp({"label": {"text": f"R{r + 1}", "color": "gold"}, "width": W, "tooltip": f"Réseau {r + 1} : options", "action": act(base)})]
    for c in range(1, 6):
        L += [f"function elec:grid/ca with entity @s {P_}.a{c}", gcmd(base + c)]
    L += [f"function elec:grid/cq with entity @s {P_}.q", gcmd(base + 6),
          f'execute if score #live elec matches 1 if score @s elec.r{r} matches 1 run data modify storage elec:ui g[-1].label.color set value "green"',
          gapp({"label": {"text": "↳", "color": "gray"}, "width": W, "tooltip": f"Dérivation du réseau {r + 1}", "action": act(base + 10)})]
    for c in range(1, 6):
        L += [f"function elec:grid/cb with entity @s {P_}.b{c}", gcmd(base + 10 + c)]
    L.append(gapp({"label": " ", "width": W, "action": act(9)}))
    fn(f"grid/r{r}", L)
for row in "ab":
    fn(f"grid/c{row}",
       f"$data modify storage elec:ui g append from storage elec:tok g{row.upper()}.t$(t)k$(k)n$(n)",
       "$scoreboard players set #ct elec $(t)",
       f"$execute if score #live elec matches 1 if score #ct elec matches 2.. run function elec:plc/cell{row} {{t:$(t),k:$(k),n:$(n)}}",
       'execute if score #live elec matches 1 if score #ct elec matches 2.. if score #k elec matches 1 run data modify storage elec:ui g[-1].label.color set value "green"')
fn("grid/cq",
   "$data modify storage elec:ui g append from storage elec:tok gQ.t$(t)k$(k)n$(n)",
   "$data modify storage elec:ui g[-1].tooltip set from storage elec:tok qtip.t$(t)p$(p)")

LEGEND = ('[{text:"I1 = contact NO   i1 = contact NF   ↳ = en parallèle (OU)\\n",color:"gray"},'
          '{text:"[Q bobine · SQ/RQ set/reset · TQ télérupteur · TT tempo · CC compteur",color:"gray"}]')
fn("ui/main_show",
   '$dialog show @s {type:"minecraft:multi_action",title:"AutoLadder · API $(net) : $(st) · $(lv)",pause:false,columns:7,'
   'body:{type:"minecraft:plain_message",width:294,contents:' + LEGEND + '},actions:$(g),exit_action:{label:"Fermer"}}')

# ---- click in the grid
fn("ui/grid_click",
   "scoreboard players operation #g elec = #val elec",
   "scoreboard players remove #g elec 1000",
   "scoreboard players operation @s elec.rung = #g elec",
   "scoreboard players operation @s elec.rung /= #100 elec",
   "scoreboard players operation @s elec.selc = #g elec",
   "scoreboard players operation @s elec.selc %= #100 elec",
   "scoreboard players operation #c elec = @s elec.selc",
   "scoreboard players operation #c elec %= #10 elec",
   "scoreboard players operation #x elec = @s elec.selc",
   "scoreboard players operation #x elec /= #10 elec",
   "execute if score #c elec matches 0 run return run dialog show @s elec:ligne",
   "execute if score #c elec matches 6 if score #x elec matches 0 run return run dialog show @s elec:palette_bobine",
   "execute if score #c elec matches 1..5 run return run dialog show @s elec:palette_contact",
   "function elec:ui/main")
fn("ui/sel_decode",
   "execute store result storage elec:ui s.r int 1 run scoreboard players get @s elec.rung",
   "scoreboard players operation #x elec = @s elec.selc",
   "scoreboard players operation #x elec /= #10 elec",
   "scoreboard players operation #c elec = @s elec.selc",
   "scoreboard players operation #c elec %= #10 elec",
   'data modify storage elec:ui s.x set value "a"',
   'execute if score #x elec matches 1 run data modify storage elec:ui s.x set value "b"',
   "execute store result storage elec:ui s.c int 1 run scoreboard players get #c elec")
fn("ui/digits",
   [(f"scoreboard players operation #d{i} elec = #val elec",
     *([f"scoreboard players operation #d{i} elec /= #{10 ** i} elec"] if i > 0 else []),
     f"scoreboard players operation #d{i} elec %= #10 elec") for i in range(6)])

# ---- contact chosen in the palette
fn("ui/t_cell",
   "scoreboard players operation #val elec = @s elec.cell",
   "scoreboard players set @s elec.cell 0",
   "function elec:ui/findpc",
   "execute if score #ok elec matches 1 run function elec:ui/t_cell2",
   "tag @e[type=minecraft:marker,tag=elec.cur] remove elec.cur")
fn("ui/t_cell2",
   "function elec:ui/sel_decode",
   "execute unless score #c elec matches 1..5 run return run function elec:ui/main",
   # value 1tknn: type t, kind k, address n (two digits)
   "scoreboard players operation #d0 elec = #val elec",
   "scoreboard players operation #d0 elec %= #100 elec",
   "scoreboard players operation #d1 elec = #val elec",
   "scoreboard players operation #d1 elec /= #100 elec",
   "scoreboard players operation #d1 elec %= #10 elec",
   "scoreboard players operation #d2 elec = #val elec",
   "scoreboard players operation #d2 elec /= #1000 elec",
   "scoreboard players operation #d2 elec %= #10 elec",
   "execute if score #d2 elec matches 4.. run scoreboard players set #d2 elec 3",
   "execute if score #d1 elec matches 5.. run scoreboard players set #d1 elec 4",
   f"execute if score #d1 elec matches ..1 if score #d0 elec matches {NIO}.. run scoreboard players set #d0 elec {NIO - 1}",
   "execute if score #d1 elec matches 2.. if score #d0 elec matches 8.. run scoreboard players set #d0 elec 7",
   "execute store result storage elec:ui s.t int 1 run scoreboard players get #d2 elec",
   "execute store result storage elec:ui s.k int 1 run scoreboard players get #d1 elec",
   "execute store result storage elec:ui s.n int 1 run scoreboard players get #d0 elec",
   "execute as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ui/wcell with storage elec:ui s",
   "execute if score #x elec matches 1 as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ui/autolink with storage elec:ui s",
   snd("clavier", 0.6, 1, "@s", "master"),
   "function elec:ui/main")
fn("ui/wcell", "$data modify entity @s data.p.r$(r).$(x)$(c) set value {t:$(t),k:$(k),n:$(n)}")
# automatic vertical links: a group of branch cells is linked before and after it
al = [f"$execute store success score #f{c} elec unless data entity @s data.p.r$(r).b{c}{{t:0}}" for c in range(1, 6)]
al += ["scoreboard players set #f0 elec 0", "scoreboard players set #f6 elec 0"]
for k in range(6):
    al += [f"scoreboard players operation #s elec = #f{k} elec",
           f"scoreboard players operation #s elec += #f{k + 1} elec",
           f"execute store success storage elec:ui s.l{k} int 1 if score #s elec matches 1"]
al.append("function elec:ui/wlink with storage elec:ui s")
fn("ui/autolink", al)
fn("ui/wlink", "$data modify entity @s data.p.r$(r) merge value {" + ",".join(f"l{i}:$(l{i})b" for i in range(6)) + "}")

# ---- coil chosen in the palette
fn("ui/t_coil",
   "scoreboard players operation #val elec = @s elec.coil",
   "scoreboard players set @s elec.coil 0",
   "function elec:ui/findpc",
   "execute if score #ok elec matches 1 run function elec:ui/t_coil2",
   "tag @e[type=minecraft:marker,tag=elec.cur] remove elec.cur")
fn("ui/t_coil2",
   "execute store result storage elec:ui s.r int 1 run scoreboard players get @s elec.rung",
   # value 1tknnp: type t, kind k, address n (two digits), preset p
   "scoreboard players operation #d0 elec = #val elec",
   "scoreboard players operation #d0 elec %= #10 elec",
   "scoreboard players operation #d1 elec = #val elec",
   "scoreboard players operation #d1 elec /= #10 elec",
   "scoreboard players operation #d1 elec %= #100 elec",
   "scoreboard players operation #d2 elec = #val elec",
   "scoreboard players operation #d2 elec /= #1000 elec",
   "scoreboard players operation #d2 elec %= #10 elec",
   "scoreboard players operation #d3 elec = #val elec",
   "scoreboard players operation #d3 elec /= #10000 elec",
   "scoreboard players operation #d3 elec %= #10 elec",
   "execute if score #d3 elec matches 7.. run scoreboard players set #d3 elec 6",
   "execute if score #d2 elec matches ..0 run scoreboard players set #d2 elec 1",
   "execute if score #d2 elec matches 5.. run scoreboard players set #d2 elec 4",
   f"execute if score #d2 elec matches 1 if score #d1 elec matches {NIO}.. run scoreboard players set #d1 elec {NIO - 1}",
   "execute if score #d2 elec matches 2.. if score #d1 elec matches 8.. run scoreboard players set #d1 elec 7",
   "execute if score #d0 elec matches 8.. run scoreboard players set #d0 elec 7",
   "execute if score #d3 elec matches 4 run scoreboard players set #d2 elec 3",
   "execute if score #d3 elec matches 5 run scoreboard players set #d2 elec 4",
   "execute if score #d3 elec matches 6 if score #d2 elec matches 3.. run scoreboard players set #d2 elec 1",
   "scoreboard players set #pre elec 10",
   [f"execute if score #d3 elec matches 4 if score #d0 elec matches {p} run scoreboard players set #pre elec {TON_TICKS[p]}" for p in range(8)],
   [f"execute if score #d3 elec matches 5 if score #d0 elec matches {p} run scoreboard players set #pre elec {CTU_VAL[p]}" for p in range(8)],
   "execute store result storage elec:ui s.t int 1 run scoreboard players get #d3 elec",
   "execute store result storage elec:ui s.k int 1 run scoreboard players get #d2 elec",
   "execute store result storage elec:ui s.n int 1 run scoreboard players get #d1 elec",
   "execute store result storage elec:ui s.p int 1 run scoreboard players get #d0 elec",
   "execute store result storage elec:ui s.pre int 1 run scoreboard players get #pre elec",
   "execute as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ui/wcoil with storage elec:ui s",
   snd("clavier", 0.6, 1, "@s", "master"),
   "execute if score #d3 elec matches 4 run return run dialog show @s elec:preset_t",
   "execute if score #d3 elec matches 5 run return run dialog show @s elec:preset_c",
   "function elec:ui/main")
fn("ui/wcoil", "$data modify entity @s data.p.r$(r).q set value {t:$(t),k:$(k),n:$(n),p:$(p),pre:$(pre)}")

# ---- timer / counter preset
fn("ui/preset",
   "scoreboard players operation #p elec = #val elec",
   "scoreboard players remove #p elec 140",
   "execute store result storage elec:ui s.r int 1 run scoreboard players get @s elec.rung",
   "execute store result storage elec:ui s.p int 1 run scoreboard players get #p elec",
   "execute as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ui/preset2 with storage elec:ui s",
   "function elec:ui/main")
fn("ui/preset2",
   "$execute store result score #ct elec run data get entity @s data.p.r$(r).q.t",
   "scoreboard players set #pre elec 10",
   [f"execute if score #ct elec matches 4 if score #p elec matches {p} run scoreboard players set #pre elec {TON_TICKS[p]}" for p in range(8)],
   [f"execute if score #ct elec matches 5 if score #p elec matches {p} run scoreboard players set #pre elec {CTU_VAL[p]}" for p in range(8)],
   "execute store result storage elec:ui s.pre int 1 run scoreboard players get #pre elec",
   "function elec:ui/preset3 with storage elec:ui s")
fn("ui/preset3", "$data modify entity @s data.p.r$(r).q merge value {p:$(p),pre:$(pre)}")

# ---- toolbar actions
fn("ui/find_tgt",
   "scoreboard players operation #net elec = @e[type=minecraft:marker,tag=elec.cur,limit=1] elec.net",
   "execute as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #net elec run tag @s add elec.tgt")
NOT_FOUND = tell("@s", tc("Aucun API n°", "red"), sc("#net"), tc(" sur le réseau Ethernet.", "red"))
fn("ui/transfer",
   "function elec:ui/find_tgt",
   "execute unless entity @e[type=minecraft:marker,tag=elec.tgt] run return run " + NOT_FOUND,
   "execute if entity @e[type=minecraft:marker,tag=elec.tgt,scores={elec.pwr=0}] run return run " + tell("@s", tc("API hors tension : transfert impossible (fermez le disjoncteur du coffret).", "red")),
   "execute if entity @e[type=minecraft:marker,tag=elec.tgt,scores={elec.run=1}] run return run dialog show @s elec:transfert_run",
   "function elec:ui/do_transfer",
   "function elec:ui/main")
fn("ui/transfer_force",
   "function elec:ui/find_tgt",
   "execute unless entity @e[type=minecraft:marker,tag=elec.tgt] run return run " + NOT_FOUND,
   "execute if entity @e[type=minecraft:marker,tag=elec.tgt,scores={elec.pwr=0}] run return run " + tell("@s", tc("API hors tension : transfert impossible.", "red")),
   "scoreboard players set @e[type=minecraft:marker,tag=elec.tgt] elec.run 0",
   "function elec:ui/do_transfer",
   "scoreboard players set @e[type=minecraft:marker,tag=elec.tgt] elec.run 1",
   tell("@s", tc("API repassé en RUN.", "green")),
   "function elec:ui/main")
fn("ui/do_transfer",
   "data modify entity @e[type=minecraft:marker,tag=elec.tgt,limit=1] data.p set from entity @e[type=minecraft:marker,tag=elec.cur,limit=1] data.p",
   "execute as @e[type=minecraft:marker,tag=elec.tgt] run function elec:plc/clear",
   snd("transfert", 0.7, 1, "@s", "master"),
   tell("@s", tc("✔ Programme transféré dans l'API n°", "green"), sc("#net"), tc(" (bits, tempos et compteurs remis à 0).", "gray")))
fn("ui/upload",
   "function elec:ui/find_tgt",
   "execute unless entity @e[type=minecraft:marker,tag=elec.tgt] run return run " + NOT_FOUND,
   "data modify entity @e[type=minecraft:marker,tag=elec.cur,limit=1] data.p set from entity @e[type=minecraft:marker,tag=elec.tgt,limit=1] data.p",
   tell("@s", tc("⇧ Programme de l'API n°", "aqua"), sc("#net"), tc(" chargé dans le PC.", "aqua")),
   "function elec:ui/main")
fn("ui/runstop",
   "function elec:ui/find_tgt",
   "execute unless entity @e[type=minecraft:marker,tag=elec.tgt] run return run " + NOT_FOUND,
   "execute if entity @e[type=minecraft:marker,tag=elec.tgt,scores={elec.pwr=0}] run return run " + tell("@s", tc("API hors tension.", "red")),
   "execute as @e[type=minecraft:marker,tag=elec.tgt] store success score @s elec.run if score @s elec.run matches 0",
   "execute as @e[type=minecraft:marker,tag=elec.tgt] at @s run " + snd("api.runstop", 0.7),
   "function elec:ui/main")
fn("ui/cycle",
   "execute as @e[type=minecraft:marker,tag=elec.cur] run function elec:ui/cycle_pc",
   "function elec:ui/main")
fn("ui/cycle_pc",
   "scoreboard players add @s elec.net 1",
   f"execute if score @s elec.net matches {NNET + 1}.. run scoreboard players set @s elec.net 1",
   "execute store result entity @s data.net int 1 run scoreboard players get @s elec.net")
fn("ui/clear",
   "data modify entity @e[type=minecraft:marker,tag=elec.cur,limit=1] data.p set from storage elec:tok empty",
   "function elec:ui/main")
fn("ui/clear_rung",
   "execute store result storage elec:ui s.r int 1 run scoreboard players get @s elec.rung",
   "execute as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ui/clear_rung2 with storage elec:ui s",
   "function elec:ui/main")
fn("ui/clear_rung2", "$data modify entity @s data.p.r$(r) set from storage elec:tok erung")
ex = []
for i, (title, wiring, _) in enumerate(EXAMPLES):
    ex.append(f"execute if score #val elec matches {21 + i} run data modify entity @e[type=minecraft:marker,tag=elec.cur,limit=1] data.p set from storage elec:tok ex{i + 1}")
    ex.append(f"execute if score #val elec matches {21 + i} run " + tell("@s", tc(f"Exemple chargé : {title}\n", "gold"), tc("Câblage : " + wiring, "yellow"),
                                                                       tc("\nCliquez ensuite sur « ⇩ API » pour l'envoyer dans l'automate.", "gray")))
fn("ui/example", ex, "function elec:ui/main")

# ---- wiring a device (palette, one click)
fn("ui/cfg_open",
   "tag @e[type=minecraft:marker,tag=elec.cfgc] remove elec.cfgc",
   "scoreboard players operation #sel elec = @s elec.sel",
   "execute as @e[type=minecraft:marker,tag=elec.comp,distance=..10] if score @s elec.uid = #sel elec run tag @s add elec.cfgc",
   "execute unless entity @e[type=minecraft:marker,tag=elec.cfgc] run return 0",
   "data modify storage elec:ui d set value {}",
   "execute store result score #i elec run data get entity @e[type=minecraft:marker,tag=elec.cfgc,limit=1] data.net",
   "scoreboard players remove #i elec 1",
   "execute store result score #j elec run data get entity @e[type=minecraft:marker,tag=elec.cfgc,limit=1] data.ch",
   "scoreboard players add #j elec 8",
   "execute store result storage elec:ui d.i int 1 run scoreboard players get #i elec",
   "execute store result storage elec:ui d.j int 1 run scoreboard players get #j elec",
   'data modify storage elec:ui d.title set value "Réglage du numéro"',
   'data modify storage elec:ui d.hint set value "Choisissez le numéro de réseau / d\'automate."',
   "data modify storage elec:ui d.acts set from storage elec:tok cfg1",
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.in] run data modify storage elec:ui d.title set value "Câblage d\'une entrée"',
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run data modify storage elec:ui d.title set value "Câblage d\'une sortie"',
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.in] run data modify storage elec:ui d.hint set value "Ligne du haut : l\'automate.  Ligne du bas : la borne d\'entrée I1 à I8."',
   'execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run data modify storage elec:ui d.hint set value "Ligne du haut : l\'automate.  Ligne du bas : la borne de sortie Q1 à Q8."',
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.in] run data modify storage elec:ui d.acts set from storage elec:tok cfgIO",
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run data modify storage elec:ui d.acts set from storage elec:tok cfgQO",
   "function elec:ui/cfg_mark with storage elec:ui d",
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.in] run function elec:ui/cfg_mark2 with storage elec:ui d",
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run function elec:ui/cfg_mark2 with storage elec:ui d",
   "function elec:ui/cfg_show with storage elec:ui d")
fn("ui/cfg_mark",
   '$data modify storage elec:ui d.acts[$(i)].label.color set value "green"',
   '$data modify storage elec:ui d.acts[$(i)].label.underlined set value 1b')
fn("ui/cfg_mark2",
   '$data modify storage elec:ui d.acts[$(j)].label.color set value "green"',
   '$data modify storage elec:ui d.acts[$(j)].label.underlined set value 1b')
fn("ui/cfg_show",
   '$dialog show @s {type:"minecraft:multi_action",title:"$(title)",pause:false,columns:8,'
   'body:{type:"minecraft:plain_message",width:290,contents:{text:"$(hint)\\nEn vert souligné : réglage actuel.",color:"gray"}},'
   'actions:$(acts),exit_action:{label:"Fermer"}}')
fn("ui/t_cfg",
   "scoreboard players operation #val elec = @s elec.cfg",
   "scoreboard players set @s elec.cfg 0",
   "tag @e[type=minecraft:marker,tag=elec.cfgc] remove elec.cfgc",
   "scoreboard players operation #sel elec = @s elec.sel",
   "execute as @e[type=minecraft:marker,tag=elec.comp,distance=..10] if score @s elec.uid = #sel elec run tag @s add elec.cfgc",
   "execute unless entity @e[type=minecraft:marker,tag=elec.cfgc] run return run " + tell("@s", tc("Appareil introuvable (trop loin ?).", "red")),
   "scoreboard players set #dup elec 0",
   "scoreboard players set #close elec 0",
   "execute if score #val elec matches 21..28 run scoreboard players set #close elec 1",
   "execute if score #val elec matches 21..28 run scoreboard players remove #val elec 20",
   "execute if score #val elec matches 1..8 as @e[type=minecraft:marker,tag=elec.cfgc] at @s run function elec:ui/cfg_net",
   "execute if score #val elec matches 11..18 as @e[type=minecraft:marker,tag=elec.cfgc] at @s run function elec:ui/cfg_ch",
   snd("tournevis", 0.6, 1, "@s", "master"),
   "execute if score #dup elec matches 2.. run " + tell("@s", tc("⚠ Deux automates portent ce numéro : ils partagent les mêmes bornes !", "gold")),
   "execute if score #val elec matches 1..8 if score #close elec matches 0 run return run function elec:ui/cfg_open",
   "execute if score #val elec matches 1..8 run " + tell("@s", tc("✔ Réglé sur le n°", "green"), sc("#val")),
   "execute if score #val elec matches 11..18 run function elec:ui/cfg_msg")
fn("ui/cfg_net",
   "scoreboard players operation @s elec.net = #val elec",
   "execute store result entity @s data.net int 1 run scoreboard players get @s elec.net",
   "function elec:lbl/upd",
   "scoreboard players operation #n elec = @s elec.net",
   "execute if entity @s[tag=elec.api] as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #n elec run scoreboard players add #dup elec 1")
fn("ui/cfg_ch",
   "scoreboard players operation @s elec.ch = #val elec",
   "scoreboard players remove @s elec.ch 11",
   "execute store result entity @s data.ch int 1 run scoreboard players get @s elec.ch",
   "scoreboard players operation #ch1 elec = @s elec.ch",
   "scoreboard players add #ch1 elec 1",
   "execute store result entity @s data.c1 int 1 run scoreboard players get #ch1 elec",
   "scoreboard players operation #net elec = @s elec.net",
   "function elec:lbl/upd")
fn("ui/cfg_msg",
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.in] run tellraw @s [" + tc("✔ Câblé : API n°", "green") + "," + sc("#net") + "," + tc(" · borne I", "green") + "," + sc("#ch1") + "]",
   "execute if entity @e[type=minecraft:marker,tag=elec.cfgc,tag=elec.out] run tellraw @s [" + tc("✔ Câblé : API n°", "green") + "," + sc("#net") + "," + tc(" · borne Q", "green") + "," + sc("#ch1") + "]")

# ---- static dialogs
RUN = lambda cmd: {"type": "minecraft:run_command", "command": cmd}
BACK = {"label": "◀ Retour", "action": RUN("trigger elec.ui set 9")}
pal = []
for k in range(5):
    for nc in (False, True):
        for n in range(nk(k)):
            t = 3 if nc else 2
            pal.append({"label": {"text": zname(k, n, nc), "color": ZCOL[k]}, "width": WP,
                        "tooltip": ("Contact NF – " if nc else "Contact NO – ") + f"{ZTIP[k]} {zname(k, n)}",
                        "action": RUN(f"trigger elec.cell set {10000 + t * 1000 + k * 100 + n}")})
pal.append({"label": {"text": "───", "color": "gray"}, "width": WP, "tooltip": "Fil", "action": RUN("trigger elec.cell set 11000")})
pal.append({"label": {"text": "Vide", "color": "gray"}, "width": WP, "tooltip": "Effacer la case", "action": RUN("trigger elec.cell set 10000")})
js("data/elec/dialog/palette_contact.json", {
    "type": "minecraft:multi_action", "title": "Placer un contact", "pause": False, "columns": 8,
    "body": {"type": "minecraft:plain_message", "width": 290, "contents": {"text": (
        "MAJUSCULE = contact NO (passant à 1)   minuscule = contact NF (passant à 0)\n"
        "I entrées · Q sorties · M bits internes · T tempos · C compteurs"), "color": "gray"}},
    "actions": pal, "exit_action": BACK})
COIL_ROWS = [("[Q", 1, 1, "Bobine de sortie (contacteur)"), ("SQ", 2, 1, "Mise à 1 mémorisée de la sortie"),
             ("RQ", 3, 1, "Mise à 0 de la sortie"), ("TQ", 6, 1, "Télérupteur sur la sortie"),
             ("[M", 1, 2, "Bobine de bit interne"), ("SM", 2, 2, "Mise à 1 du bit interne"), ("RM", 3, 2, "Mise à 0 du bit interne"),
             ("TT", 4, 3, "Lance la tempo (travail)"), ("RT", 3, 3, "Remise à zéro de la tempo"),
             ("CC", 5, 4, "Compte une impulsion"), ("RC", 3, 4, "Remise à zéro du compteur")]
COLC = {1: "green", 2: "aqua", 3: "light_purple", 4: "gold"}
cpal = []
for pre, t, k, tip in COIL_ROWS:
    for n in range(nk(k)):
        cpal.append({"label": {"text": f"{pre}{n + 1}", "color": COLC[k]}, "width": WP, "tooltip": f"{tip} n°{n + 1}",
                     "action": RUN(f"trigger elec.coil set {100000 + t * 10000 + k * 1000 + n * 10}")})
cpal.append({"label": {"text": "Vide", "color": "gray"}, "width": WP, "tooltip": "Pas de bobine (réseau désactivé)", "action": RUN("trigger elec.coil set 101000")})
js("data/elec/dialog/palette_bobine.json", {
    "type": "minecraft:multi_action", "title": "Choisir la bobine", "pause": False, "columns": 8,
    "body": {"type": "minecraft:plain_message", "width": 290, "contents": {"text": (
        "[ bobine · S mise à 1 · R mise à 0 · TQ télérupteur\nTT tempo (puis durée) · CC compteur (puis valeur)"), "color": "gray"}},
    "actions": cpal, "exit_action": BACK})
js("data/elec/dialog/preset_t.json", {
    "type": "minecraft:multi_action", "title": "Durée de la tempo (TT)", "pause": False, "columns": 4,
    "body": {"type": "minecraft:plain_message", "width": 260, "contents": {"text": "Le contact T passe à 1 quand la bobine TT est restée alimentée pendant cette durée.", "color": "gray"}},
    "actions": [{"label": TON_TXT[p], "width": 60, "action": RUN(f"trigger elec.ui set {140 + p}")} for p in range(8)],
    "exit_action": BACK})
js("data/elec/dialog/preset_c.json", {
    "type": "minecraft:multi_action", "title": "Présélection du compteur (CC)", "pause": False, "columns": 4,
    "body": {"type": "minecraft:plain_message", "width": 260, "contents": {"text": "Le contact C passe à 1 quand le compteur atteint cette valeur. RC remet à zéro.", "color": "gray"}},
    "actions": [{"label": str(CTU_VAL[p]), "width": 60, "action": RUN(f"trigger elec.ui set {140 + p}")} for p in range(8)],
    "exit_action": BACK})
js("data/elec/dialog/ligne.json", {
    "type": "minecraft:multi_action", "title": "Réseau sélectionné", "pause": False, "columns": 1,
    "actions": [{"label": {"text": "✖ Effacer ce réseau", "color": "red"}, "width": 200,
                 "tooltip": "Contacts, dérivation et bobine", "action": RUN("trigger elec.ui set 96")}],
    "exit_action": BACK})
js("data/elec/dialog/exemples.json", {
    "type": "minecraft:multi_action", "title": {"text": "Exemples de programmes", "color": "gold"}, "pause": False,
    "columns": 1,
    "body": {"type": "minecraft:plain_message", "width": 280,
             "contents": {"text": "Le programme est chargé dans le PC.\nLe câblage à réaliser s'affiche dans le chat.", "color": "gray"}},
    "actions": [{"label": e[0], "tooltip": {"text": "Câblage : " + e[1]}, "width": 280,
                 "action": RUN(f"trigger elec.ui set {21 + i}")} for i, e in enumerate(EXAMPLES)],
    "exit_action": BACK})
js("data/elec/dialog/effacer.json", {
    "type": "minecraft:confirmation", "title": "Effacer tout le programme du PC ?", "pause": False,
    "body": {"type": "minecraft:plain_message", "width": 260, "contents": "Les 8 réseaux seront vidés. L'automate n'est pas modifié tant que vous ne transférez pas."},
    "yes": {"label": {"text": "Effacer", "color": "red"}, "action": RUN("trigger elec.ui set 16")},
    "no": {"label": "Annuler", "action": RUN("trigger elec.ui set 9")}})
js("data/elec/dialog/transfert_run.json", {
    "type": "minecraft:confirmation", "title": "L'automate est en RUN", "pause": False,
    "body": {"type": "minecraft:plain_message", "width": 260,
             "contents": "Le transfert nécessite l'arrêt de l'API.\nPasser en STOP, transférer, puis redémarrer en RUN ?\n\n⚠ Les sorties retombent à 0 pendant l'opération."},
    "yes": {"label": "STOP → transfert → RUN", "action": RUN("trigger elec.ui set 18")},
    "no": {"label": "Annuler", "action": RUN("trigger elec.ui set 9")}})
js("data/elec/dialog/aide.json", {
    "type": "minecraft:notice", "title": "Aide – ladder (notation Zelio)", "pause": False,
    "body": {"type": "minecraft:plain_message", "width": 300, "contents": {"text": (
        "Chaque réseau se lit de gauche à droite : 5 cases de contacts puis la bobine.\n"
        "Cliquez une case pour choisir dans la palette.\n\n"
        "I1 contact NO (passant si l'entrée vaut 1)\n"
        "i1 contact NF (passant si l'entrée vaut 0)\n"
        "Q, M, T, C : sorties, bits internes, tempos, compteurs\n\n"
        "[Q1 bobine · SQ1 / RQ1 mise à 1 / à 0\n"
        "TQ1 télérupteur · TT1 tempo travail · CC1 compteur\n"
        "RT1 / RC1 remise à zéro tempo / compteur\n\n"
        "Ligne ↳ : contacts en parallèle (OU) de la ligne du dessus, reliés automatiquement.\n"
        "Ligne principale : une case vide est un fil.\n\n"
        "Auto-maintien : I2 (arrêt NF) · I1 (marche) · [Q1, et Q1 dans la ligne ↳ sous I1.\n\n"
        "Vert = passant (quand le programme du PC est identique à celui de l'API en marche).")}},
    "action": BACK})
