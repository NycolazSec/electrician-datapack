# =====================================================================  GRAPHICAL INTERFACE (elec:ld font)
# executed after ui_zelio.py: replaces the button grid with a drawn, clickable diagram.
import glyphs as GL

g = GL.g
CANVAS_W = 14 + 2 + 5 * (30 + 4) + 36 + 2      # GUI width of a diagram line (224)
GW = {"cell": 30, "bnd": 4, "coil": 36, "rail": 2, "gut": 14, "led": 14, "icon": 18, "sep": 4}


def gw(*names):
    return sum(GW[GL.G[n][0]] for n in names)


def C(text, **kw):
    d = {"text": text}
    d.update(kw)
    return d


def click(code):
    return {"action": "run_command", "command": f"/trigger elec.ui set {code}"}


def hover(txt):
    return {"action": "show_text", "value": txt}


# ---- tables
ta, tb, tip, qt = {}, {}, {}, {}
for t in range(4):
    for k in range(5):
        for n in range(nk(k)):
            key = f"t{t}k{k}n{n}"
            lab = "IQMTC"[k] + str(n + 1)
            name = (lab.lower() if t == 3 else lab)
            top = "c_top_blank" if t < 2 else f"c_top_{name}"
            ta[key] = g(top, "b_blank")
            tb[key] = g(top)
            tip[key] = {0: "Case vide – cliquer pour placer un contact", 1: "Fil – cliquer pour placer un contact",
                        2: f"Contact NO {lab} ({ZTIP[k]})", 3: f"Contact NF {name} ({ZTIP[k]})"}[t]
for t in range(7):
    for k in range(1, 5):
        for n in range(nk(k)):
            qt[f"t{t}k{k}n{n}"] = g("q_top_blank") if t == 0 else g(f"q_top_{'IQMTC'[k]}{n + 1}")
LD = {
    "ta": ta, "tb": tb, "tip": tip, "qt": qt,
    "ba": {"t0": g("c_wire"), "t1": g("c_wire"), "t2": g("c_no"), "t3": g("c_nc")},
    "bao": {"t0": g("c_wire"), "t1": g("c_wire"), "t2": g("c_no_on"), "t3": g("c_nc_on")},
    "bb": {"t0": g("c_empty"), "t1": g("c_wire"), "t2": g("c_no"), "t3": g("c_nc")},
    "bbo": {"t0": g("c_empty"), "t1": g("c_wire"), "t2": g("c_no_on"), "t3": g("c_nc_on")},
    "qb": {f"t{t}": g(f"q_{t}") for t in range(7)},
    "qbo": {f"t{t}": g(f"q_{t}_on") for t in range(7)},
}

# toolbar (2 bands) – clickable icons
TOOLS_BAR = [("up", 10, "Transférer le programme PC → automate"), ("down", 11, "Lire le programme automate → PC"),
             None, ("run", 12, "RUN / STOP de l'automate"), ("stop", 12, "RUN / STOP de l'automate"),
             None, ("net", 13, "Changer d'automate cible"), ("ex", 15, "Ouvrir un exemple"),
             ("help", 17, "Aide"), None, ("clear", 14, "Effacer tout le programme")]
tbar = [C("", font="elec:ld", shadow_color=0)]
for half in ("t", "b"):
    used = 0
    tbar.append(C(g(f"s_{half}")))
    used += 4
    for it in TOOLS_BAR:
        if it is None:
            tbar.append(C(g(f"s_div_{half}")))
            used += 4
            continue
        nm, code, txt = it
        tbar.append(C(g(f"i_{nm}_{half}", f"s_{half}"), click_event=click(code), hover_event=hover(txt)))
        used += 18 + 4
    pad = (CANVAS_W - used) // 4
    tbar.append(C(g(*([f"s_{half}"] * pad)) + "\n"))
    assert used + pad * 4 == CANVAS_W, (used, pad)
LD["tbar"] = tbar
LD["head"] = [C("", font="elec:ld", shadow_color=0)]

fn("init/ld", f"data modify storage elec:tok ld set value {snbt(LD)}")


def ldapp(text, **kw):
    return f"data modify storage elec:scr ld append value {snbt(C(text, **kw))}"


def ldclick(code):
    return f"data modify storage elec:scr ld[-1].click_event set value {snbt(click(code))}"


# ---- cells (macros)
for row in "ab":
    fn(f"ld/t{row}",
       "data modify storage elec:scr ld append value {text:\"\"}",
       f"$data modify storage elec:scr ld[-1].text set from storage elec:tok ld.t{row}.t$(t)k$(k)n$(n)",
       'data modify storage elec:scr ld[-1].hover_event set value {action:"show_text",value:""}',
       "$data modify storage elec:scr ld[-1].hover_event.value set from storage elec:tok ld.tip.t$(t)k$(k)n$(n)")
    fn(f"ld/b{row}",
       "data modify storage elec:scr ld append value {text:\"\"}",
       f"$data modify storage elec:scr ld[-1].text set from storage elec:tok ld.b{row}.t$(t)",
       'data modify storage elec:scr ld[-1].hover_event set value {action:"show_text",value:""}',
       "$data modify storage elec:scr ld[-1].hover_event.value set from storage elec:tok ld.tip.t$(t)k$(k)n$(n)",
       "$scoreboard players set #ct elec $(t)",
       f"$execute if score #live elec matches 1 if score #ct elec matches 2.. run function elec:plc/cell{row} {{t:$(t),k:$(k),n:$(n)}}",
       f"$execute if score #live elec matches 1 if score #ct elec matches 2.. if score #k elec matches 1 run data modify storage elec:scr ld[-1].text set from storage elec:tok ld.b{row}o.t$(t)")
fn("ld/qt",
   "data modify storage elec:scr ld append value {text:\"\"}",
   "$data modify storage elec:scr ld[-1].text set from storage elec:tok ld.qt.t$(t)k$(k)n$(n)",
   'data modify storage elec:scr ld[-1].hover_event set value {action:"show_text",value:""}',
   "$data modify storage elec:scr ld[-1].hover_event.value set from storage elec:tok qtip.t$(t)p$(p)")
fn("ld/qb",
   "data modify storage elec:scr ld append value {text:\"\"}",
   "$data modify storage elec:scr ld[-1].text set from storage elec:tok ld.qb.t$(t)",
   'data modify storage elec:scr ld[-1].hover_event set value {action:"show_text",value:""}',
   "$data modify storage elec:scr ld[-1].hover_event.value set from storage elec:tok qtip.t$(t)p$(p)",
   "$execute if score #live elec matches 1 if score #rp elec matches 1 run data modify storage elec:scr ld[-1].text set from storage elec:tok ld.qbo.t$(t)")

# ---- rungs
for r in range(8):
    P_ = f"data.p.r{r}"
    base = 1000 + r * 100
    L = [ldapp(g(f"g_n{r + 1}", "rail"))]
    for c in range(1, 6):
        L += [f"function elec:ld/ta with entity @s {P_}.a{c}", ldclick(base + c)]
    L += [f"function elec:ld/qt with entity @s {P_}.q", ldclick(base + 6), ldapp(g("rail") + "\n"),
          ldapp(g("g_blank", "rail"))]
    for c in range(1, 6):
        L += [f"function elec:ld/ba with entity @s {P_}.a{c}", ldclick(base + c),
              f"execute if data entity @s {P_}{{l{c}:1b}} run " + ldapp(g("b_tee")),
              f"execute unless data entity @s {P_}{{l{c}:1b}} run " + ldapp(g("b_wire"))]
    L += ["scoreboard players set #rp elec 0",
          f"execute if score #live elec matches 1 run scoreboard players operation #rp elec = @s elec.r{r}",
          f"function elec:ld/qb with entity @s {P_}.q", ldclick(base + 6), ldapp(g("rail") + "\n"),
          ldapp(g("g_blank", "rail"))]
    for c in range(1, 6):
        L += [f"function elec:ld/tb with entity @s {P_}.b{c}", ldclick(base + 10 + c),
              f"execute if data entity @s {P_}{{l{c}:1b}} run " + ldapp(g("b_vert")),
              f"execute unless data entity @s {P_}{{l{c}:1b}} run " + ldapp(g("b_blank"))]
    L += [ldapp(g("q_blank", "rail") + "\n"), ldapp(g("g_blank", "rail"))]
    for c in range(1, 6):
        L += [f"function elec:ld/bb with entity @s {P_}.b{c}", ldclick(base + 10 + c),
              f"execute store success score #e1 elec unless data entity @s {P_}.b{c}{{t:0}}",
              (f"execute store success score #e2 elec unless data entity @s {P_}.b{c + 1}{{t:0}}" if c < 5 else "scoreboard players set #e2 elec 0")]
        LK = f"execute if data entity @s {P_}{{l{c}:1b}}"
        NL = f"execute unless data entity @s {P_}{{l{c}:1b}}"
        L += [f"{LK} if score #e1 elec matches 1 if score #e2 elec matches 1 run " + ldapp(g("b_up_lr")),
              f"{LK} if score #e1 elec matches 1 if score #e2 elec matches 0 run " + ldapp(g("b_up_l")),
              f"{LK} if score #e1 elec matches 0 if score #e2 elec matches 1 run " + ldapp(g("b_up_r")),
              f"{LK} if score #e1 elec matches 0 if score #e2 elec matches 0 run " + ldapp(g("b_up")),
              f"{NL} if score #e1 elec matches 1 if score #e2 elec matches 1 run " + ldapp(g("b_wire")),
              f"{NL} unless score #e2 elec matches 1 run " + ldapp(g("b_blank")),
              f"{NL} if score #e1 elec matches 0 if score #e2 elec matches 1 run " + ldapp(g("b_blank"))]
    L.append(ldapp(g("q_blank", "rail") + "\n"))
    fn(f"ld/r{r}", L)

used = []
for r in range(8):
    P_ = f"data.p.r{r}"
    used += ["scoreboard players set #u elec 0",
             f"execute unless data entity @s {P_}.q{{t:0}} run scoreboard players set #u elec 1",
             [f"execute unless data entity @s {P_}.{x}{c}{{t:0}} run scoreboard players set #u elec 1" for x in "ab" for c in range(1, 6)],
             f"execute if score #u elec matches 1 run scoreboard players set #last elec {r}"]
fn("ld/rungs",
   "scoreboard players set #last elec 0",
   used,
   [f"execute if score #last elec matches {r - 1}.. run function elec:ld/r{r}" if r else "function elec:ld/r0" for r in range(8)])

# ---- input / output lights (monitoring): two lines of 8 per kind
LED_LINE_W = gw("g_I", "rail") + 8 * (14 + 4)
PAD = CANVAS_W - LED_LINE_W
assert PAD == 2 * 30 + 4, PAD
io = []
for lab, kv in (("I", 0), ("Q", 1)):
    for n in range(NIO):
        if n % 8 == 0:
            io.append(ldapp(g(f"g_{lab}" if n == 0 else "g_blank", "rail")))
        io += [ldapp(g(f"led_off_{n + 1}", "b_blank"), hover_event=hover(f"{lab}{n + 1}")),
               f"execute if score #iol elec matches 1 if score @s elec.v{kv}{n} matches 1 run data modify storage elec:scr ld[-1].text set value {snbt(g(f'led_on_{n + 1}', 'b_blank'))}"]
        if n % 8 == 7:
            io.append(ldapp(g("c_top_blank", "c_top_blank", "b_blank") + "\n"))
fn("ld/io", io)

# ---- main dialog
fn("ui/main",
   "execute as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ui/main_status",
   "scoreboard players set #live elec 0",
   "scoreboard players set #iol elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ui/live_check",
   "execute if entity @e[type=minecraft:marker,tag=elec.src] run scoreboard players set #iol elec 1",
   'data modify storage elec:ui m.lv set value "hors ligne"',
   'execute if score #iol elec matches 1 run data modify storage elec:ui m.lv set value "en ligne (programme différent)"',
   'execute if score #live elec matches 1 run data modify storage elec:ui m.lv set value "en ligne ●"',
   "data modify storage elec:scr ld set from storage elec:tok ld.tbar",
   "function elec:ui/status with storage elec:ui m",
   "execute if score #live elec matches 1 as @e[type=minecraft:marker,tag=elec.src,limit=1] run function elec:ld/rungs",
   "execute if score #live elec matches 0 as @e[type=minecraft:marker,tag=elec.cur,limit=1] run function elec:ld/rungs",
   ldapp("\n", font="minecraft:default"),
   "execute if score #iol elec matches 1 as @e[type=minecraft:marker,tag=elec.src,limit=1] run function elec:ld/io",
   "execute if score #iol elec matches 0 run function elec:ld/io",
   "data modify storage elec:ui m.body set from storage elec:scr ld",
   "function elec:ui/main_show with storage elec:ui m",
   "tag @e[type=minecraft:marker,tag=elec.src] remove elec.src")
fn("ui/status",
   '$data modify storage elec:scr ld append value {text:"API n°$(net) · $(st) · $(lv)\\n",font:"minecraft:default",color:"#B9C6D8"}')
fn("ui/main_show",
   '$dialog show @s {type:"minecraft:notice",title:"AutoLadder — programme ladder",pause:false,'
   'body:{type:"minecraft:plain_message",width:240,contents:$(body)},'
   'action:{label:"Fermer",width:120}}')

# ---- PC screen (same drawing, without the toolbar)
fn("pc/screen",
   "scoreboard players operation #uid elec = @s elec.uid",
   "scoreboard players operation #net elec = @s elec.net",
   "scoreboard players set #live elec 0",
   "scoreboard players set #iol elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #net elec if score @s elec.pwr matches 1 run tag @s add elec.src",
   "execute if entity @e[type=minecraft:marker,tag=elec.src] run scoreboard players set #iol elec 1",
   "execute if score #iol elec matches 1 run scoreboard players set #live elec 1",
   "data modify storage elec:scr ld set from storage elec:tok ld.head",
   "function elec:pc/hdr with entity @s data",
   "execute if score #live elec matches 1 as @e[type=minecraft:marker,tag=elec.src,limit=1] run function elec:ld/rungs",
   "execute if score #live elec matches 0 run function elec:ld/rungs",
   ldapp("\n", font="minecraft:default"),
   "execute if score #iol elec matches 1 as @e[type=minecraft:marker,tag=elec.src,limit=1] run function elec:ld/io",
   "execute if score #iol elec matches 0 run function elec:ld/io",
   "execute as @e[type=minecraft:text_display,tag=elec.scr,distance=..2] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr ld",
   "tag @e[type=minecraft:marker,tag=elec.src] remove elec.src")
fn("pc/hdr", '$data modify storage elec:scr ld append value {text:"AutoLadder · API n°$(net) · supervision\\n",font:"minecraft:default",color:"#7FD0FF"}')

# ---- graphical palettes (static dialogs)
pc_ = [C("", font="elec:ld", shadow_color=0)]
for k in range(5):
    for nc in (False, True):
        for row in range(0, nk(k), 8):          # rows of 8 addresses (I and Q: two rows)
            for half in ("t", "b"):
                for n in range(row, row + 8):
                    lab = "IQMTC"[k] + str(n + 1)
                    name = lab.lower() if nc else lab
                    glyph = f"c_top_{name}" if half == "t" else ("c_nc" if nc else "c_no")
                    pc_.append(C(g(glyph, "b_blank"), click_event={"action": "run_command", "command": f"/trigger elec.cell set {10000 + (3 if nc else 2) * 1000 + k * 100 + n}"},
                                 hover_event=hover(("Contact NF " if nc else "Contact NO ") + f"{name} – {ZTIP[k]} {lab}")))
                pc_[-1]["text"] += "\n"
for half in ("t", "b"):
    pc_.append(C(g("c_top_blank" if half == "t" else "c_wire", "b_blank"), click_event={"action": "run_command", "command": "/trigger elec.cell set 11000"}, hover_event=hover("Fil")))
    pc_.append(C(g("c_top_blank" if half == "t" else "c_empty", "b_blank"), click_event={"action": "run_command", "command": "/trigger elec.cell set 10000"}, hover_event=hover("Effacer la case")))
    pc_.append(C(g(*(["c_top_blank", "b_blank"] * 6)) + ("\n" if half == "t" else "")))
js("data/elec/dialog/palette_contact.json", {
    "type": "minecraft:notice", "title": "Choisir un contact", "pause": False,
    "body": [{"type": "minecraft:plain_message", "width": 290, "contents": {"text": "Cliquez un symbole.   MAJUSCULE = NO   minuscule = NF", "color": "gray"}},
             {"type": "minecraft:plain_message", "width": 290, "contents": pc_}],
    "action": {"label": "◀ Retour", "action": {"type": "minecraft:run_command", "command": "trigger elec.ui set 9"}}})
qc = [C("", font="elec:ld", shadow_color=0)]
for pre, t, k, tipx in COIL_ROWS:
    for row in range(0, nk(k), 8):
        for half in ("t", "b"):
            for n in range(row, row + 8):
                glyph = f"q_top_{'IQMTC'[k]}{n + 1}" if half == "t" else f"q_{t}"
                qc.append(C(g(glyph, "b_blank"), click_event={"action": "run_command", "command": f"/trigger elec.coil set {100000 + t * 10000 + k * 1000 + n * 10}"},
                            hover_event=hover(f"{pre}{n + 1} – {tipx}")))
            qc[-1]["text"] += "\n"
for half in ("t", "b"):
    qc.append(C(g("q_top_blank" if half == "t" else "q_0", "b_blank"), click_event={"action": "run_command", "command": "/trigger elec.coil set 101000"}, hover_event=hover("Pas de bobine")))
js("data/elec/dialog/palette_bobine.json", {
    "type": "minecraft:notice", "title": "Choisir une bobine", "pause": False,
    "body": [{"type": "minecraft:plain_message", "width": 330, "contents": {"text": "( ) bobine · (S) mise à 1 · (R) mise à 0 · (T) télérupteur · TT tempo · CC compteur", "color": "gray"}},
             {"type": "minecraft:plain_message", "width": 330, "contents": qc}],
    "action": {"label": "◀ Retour", "action": {"type": "minecraft:run_command", "command": "trigger elec.ui set 9"}}})
