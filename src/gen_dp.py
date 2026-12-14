# -*- coding: utf-8 -*-
"""Generator of the "Électricien Réaliste" datapack (Minecraft Java 26.4, data pack 129).

The in-game texts are written in French here; lang_en.py holds their English translation
and i18n.py builds the English side (see lang.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, REF
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from geom import TYPES, ORDER, TOOLS, PARTS, ANIM, VOYANT
from util import snbt, tc, fl, tf, block_tf, quat_axis, argb, num

F = {}


def flat(x):
    for l in x:
        if isinstance(l, (list, tuple)):
            yield from flat(l)
        elif l is not None:
            yield l


def fn(path, *lines):
    F[f"data/elec/function/{path}.mcfunction"] = "\n".join(flat(lines)) + "\n"


def js(path, obj):
    F[path] = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


S = "elec"  # main objective
K_NAMES = ["I", "Q", "M", "T", "C"]
TON_TICKS = [10, 20, 40, 60, 100, 200, 400, 600]
TON_TXT = ["0,5 s", "1 s", "2 s", "3 s", "5 s", "10 s", "20 s", "30 s"]
CTU_VAL = [1, 2, 3, 5, 10, 20, 50, 100]

VAR_OBJ = [f"elec.{p}{k}{n}" for p in "vae" for k in range(5) for n in range(8)]
OBJ = ["elec", "elec.uid", "elec.net", "elec.ch", "elec.st", "elec.sig", "elec.last", "elec.tmr", "elec.pwr",
       "elec.run", "elec.lock", "elec.pid", "elec.ang", "elec.pc", "elec.rung", "elec.selc", "elec.sel",
       "elec.in", "elec.out", "elec.pw"] + VAR_OBJ + [f"elec.r{r}" for r in range(8)]
TRIG = ["elec.ui", "elec.cell", "elec.coil", "elec.link", "elec.cfg"]
CONST = [2, 4, 8, 10, 20, 40, 90, 100, 360, 1000, 10000, 100000]


def app(text, color=None, store="out", **kw):
    return f"data modify storage elec:scr {store} append value {tc(text, color, **kw)}"


def tell(sel, *parts):
    return f"tellraw {sel} [{','.join(parts)}]"


def bar(sel, text, color):
    return f"title {sel} actionbar {tc(text, color)}"


def addr_contact(k, n, nc=False):
    s = "IQMTC"[k] + str(n + 1)
    return s.lower() if nc else s


def addr_coil(k, n):
    return "IQMTC"[k] + str(n + 1)


def center(s, w):
    s = s[:w]
    left = (w - len(s)) // 2
    return " " * left + s + " " * (w - len(s) - left)


# =====================================================================  LOAD / TABLES
fn("load",
   [f"scoreboard objectives add {o} dummy" for o in OBJ],
   [f"scoreboard objectives add {o} trigger" for o in TRIG],
   [f"scoreboard players set #{c} elec {c}" for c in CONST],
   "execute unless score #uidmax elec matches 1.. run scoreboard players set #uidmax elec 0",
   "execute unless score #pidmax elec matches 1.. run scoreboard players set #pidmax elec 0",
   "function elec:init/tables",
   "function elec:init/ui",
   "function elec:init/ld",
   "function elec:bus/reset",
   tell("@a", tc("⚡ Électricien Réaliste ", "gold", bold=True), tc("chargé. ", "yellow"),
        tc("[Kit complet]", "aqua", click_event={"action": "run_command", "command": "/function elec:kit"},
           hover_event={"action": "show_text", "value": "Donne tous les appareils et outils"}),
        tc(" "), tc("[Catalogue]", "aqua", click_event={"action": "run_command", "command": "/function elec:catalogue"})))

# ---- rendering tables
symA = {"t0": {"text": "───────", "color": "gray"}, "t1": {"text": "───────", "color": "gray"},
        "t2": {"text": "──] [──"}, "t3": {"text": "──]/[──"}}
symB = {"t0": {"text": "       "}, "t1": {"text": "───────", "color": "gray"},
        "t2": {"text": "──] [──"}, "t3": {"text": "──]/[──"}}
adr, labA, labB = {}, {}, {}
for t in range(4):
    for k in range(5):
        for n in range(8):
            key = f"t{t}k{k}n{n}"
            if t < 2:
                adr[key] = {"text": "       "}
            else:
                adr[key] = {"text": center(addr_contact(k, n, t == 3), 7), "color": "aqua"}
            a = addr_contact(k, n)
            labA[key] = {0: "─────", 1: "─────", 2: "] [ " + a, 3: "]/[ " + a}[t]
            labB[key] = {0: "·", 1: "─────", 2: "] [ " + a, 3: "]/[ " + a}[t]
qsym = {"t0": {"text": "─────────", "color": "gray"}, "t1": {"text": "───( )───"}, "t2": {"text": "───(S)───"},
        "t3": {"text": "───(R)───"}, "t4": {"text": "──[TT]───"}, "t5": {"text": "──[CC]───"}, "t6": {"text": "──[TQ]───"}}
qadr, qlab = {}, {}
for t in range(7):
    for k in range(1, 5):
        for n in range(8):
            key = f"t{t}k{k}n{n}"
            a = addr_coil(k, n)
            qadr[key] = {"text": " " * 9} if t == 0 else {"text": center(a, 9), "color": "aqua"}
            qlab[key] = {0: "(aucune)", 1: "[" + a, 2: "S" + a, 3: "R" + a, 4: "T" + a, 5: "C" + a, 6: "T" + a}[t]
ps = {}
for t in range(7):
    for p in range(8):
        ps[f"t{t}p{p}"] = (" " + TON_TXT[p]) if t == 4 else ((" =" + str(CTU_VAL[p])) if t == 5 else "")

opt = {
    "tA": [{"id": "1", "display": "Fil  ───────"}, {"id": "2", "display": "Contact NO  ──] [──"},
           {"id": "3", "display": "Contact NF  ──]/[──"}],
    "tB": [{"id": "0", "display": "Vide (pas de liaison)"}, {"id": "1", "display": "Fil  ───────"},
           {"id": "2", "display": "Contact NO  ──] [──"}, {"id": "3", "display": "Contact NF  ──]/[──"}],
    "k": [{"id": "0", "display": "%I  Entrée"}, {"id": "1", "display": "%Q  Sortie"},
          {"id": "2", "display": "%M  Bit mémoire"}, {"id": "3", "display": "%TM.Q  Tempo écoulée"},
          {"id": "4", "display": "%C.D  Compteur atteint"}],
    "n": [{"id": str(i), "display": str(i)} for i in range(8)],
    "qt": [{"id": "0", "display": "Aucune"}, {"id": "1", "display": "( )  Bobine"},
           {"id": "2", "display": "(S)  Mise à 1 (Set)"}, {"id": "3", "display": "(R)  Mise à 0 (Reset)"},
           {"id": "4", "display": "TON  Temporisation travail"}, {"id": "5", "display": "CTU  Compteur"}],
    "qk": [{"id": "1", "display": "%Q  Sortie"}, {"id": "2", "display": "%M  Bit mémoire"},
           {"id": "3", "display": "%TM  Tempo"}, {"id": "4", "display": "%C  Compteur"}],
    "qp": [{"id": str(p), "display": f"{TON_TXT[p]}   |   compteur = {CTU_VAL[p]}"} for p in range(8)],
    "net": [{"id": str(i), "display": f"API n°{i}"} for i in range(1, 9)],
    "ch": [{"id": str(i), "display": f"Voie {i}   (%I0.{i} / %Q0.{i})"} for i in range(8)],
}
tpl = {"cell": "trigger elec.cell set 1$(t)$(k)$(n)",
       "coil": "trigger elec.coil set 1$(t)$(k)$(n)$(p)",
       "link": "trigger elec.link set 1$(l0)$(l1)$(l2)$(l3)$(l4)$(l5)",
       "cfg1": "trigger elec.cfg set 1$(net)0",
       "cfg2": "trigger elec.cfg set 1$(net)$(ch)"}
rh = {f"r{r}": {"text": f"Réseau {r + 1}", "color": "gold"} for r in range(8)}
rn = {f"r{r}": str(r + 1) for r in range(8)}


# ---- programs
def cell(t=0, k=0, n=0):
    return {"t": t, "k": k, "n": n}


def coil(t=0, k=1, n=0, p=0):
    pre = TON_TICKS[p] if t == 4 else (CTU_VAL[p] if t == 5 else 10)
    return {"t": t, "k": k, "n": n, "p": p, "pre": pre}


def rung(a=(), b=None, q=None, links=()):
    r = {}
    a = list(a) + [cell()] * (5 - len(a))
    b = (b or {})
    for c in range(1, 6):
        r[f"a{c}"] = a[c - 1]
        r[f"b{c}"] = b.get(c, cell())
    r["q"] = q or coil()
    for i in range(6):
        r[f"l{i}"] = ("b", 1 if i in links else 0)
    return r


def prog(*rungs):
    p = {}
    for i in range(8):
        p[f"r{i}"] = rungs[i] if i < len(rungs) else rung()
    return p


NO = lambda k, n: cell(2, k, n)
NF = lambda k, n: cell(3, k, n)
I, Q, M, T, Cc = 0, 1, 2, 3, 4
EXAMPLES = [
    ("Marche / arrêt avec auto-maintien",
     "I1 BP vert marche · I2 BP rouge arrêt (NF) · I3 arrêt d'urgence (NF) · Q1 moteur ou convoyeur · Q2 voyant vert · Q3 voyant rouge",
     prog(rung([NO(I, 1), NO(I, 2), NO(I, 0)], {3: NO(Q, 0)}, coil(1, Q, 0), (2, 3)),
          rung([NO(Q, 0)], None, coil(1, Q, 1)),
          rung([NF(Q, 0)], None, coil(1, Q, 2)))),
    ("Inverseur de sens de marche (verrouillage électrique)",
     "I1 marche AV · I4 marche AR · I2 arrêt (NF) · I3 AU (NF) · Q1 KM1 avant · Q2 KM2 arrière",
     prog(rung([NO(I, 1), NO(I, 2), NO(I, 0), NF(Q, 1)], {3: NO(Q, 0)}, coil(1, Q, 0), (2, 3)),
          rung([NO(I, 1), NO(I, 2), NO(I, 3), NF(Q, 0)], {3: NO(Q, 1)}, coil(1, Q, 1), (2, 3)))),
    ("Démarrage étoile-triangle (tempo 5 s)",
     "I1 marche · I2 arrêt (NF) · I3 AU (NF) · Q1 KM1 ligne · Q2 KM2 étoile · Q3 KM3 triangle",
     prog(rung([NO(I, 1), NO(I, 2), NO(I, 0)], {3: NO(Q, 0)}, coil(1, Q, 0), (2, 3)),
          rung([NO(Q, 0)], None, coil(4, T, 0, 4)),
          rung([NO(Q, 0), NF(T, 0), NF(Q, 2)], None, coil(1, Q, 1)),
          rung([NO(Q, 0), NO(T, 0), NF(Q, 1)], None, coil(1, Q, 2)))),
    ("Clignoteur 1 Hz",
     "I5 commutateur · Q1 voyant orange (clignote)",
     prog(rung([NO(I, 4), NF(T, 1)], None, coil(4, T, 0, 0)),
          rung([NO(T, 0)], None, coil(4, T, 1, 0)),
          rung([NO(T, 0)], None, coil(1, Q, 0)))),
    ("Minuterie d'escalier (Set / Reset, 30 s)",
     "I1 bouton poussoir · Q1 luminaire",
     prog(rung([NO(I, 0)], None, coil(2, M, 0)),
          rung([NO(M, 0)], None, coil(4, T, 0, 7)),
          rung([NO(T, 0)], None, coil(3, M, 0)),
          rung([NO(M, 0)], None, coil(1, Q, 0)))),
    ("Convoyeur + capteur + comptage de lot (5 pièces)",
     "I1 marche · I2 arrêt (NF) · I5 détecteur en bout de tapis · I4 RAZ compteur · Q1 convoyeur · Q2 voyant lot complet",
     prog(rung([NO(I, 1), NO(I, 0)], {2: NO(M, 0)}, coil(1, M, 0), (1, 2)),
          rung([NO(M, 0), NF(Cc, 0)], None, coil(1, Q, 0)),
          rung([NO(I, 4)], None, coil(5, Cc, 0, 3)),
          rung([NO(Cc, 0)], None, coil(1, Q, 1)),
          rung([NO(I, 3)], None, coil(3, Cc, 0)))),
    ("Télérupteur – éclairage va-et-vient",
     "I1 et I2 boutons poussoirs (un à chaque bout du couloir) · Q1 luminaire",
     prog(rung([NO(I, 0)], {1: NO(I, 1)}, coil(6, Q, 0), (0, 1)))),
]

fn("init/tables",
   f"data modify storage elec:tok symA set value {snbt(symA)}",
   f"data modify storage elec:tok symB set value {snbt(symB)}",
   f"data modify storage elec:tok adr set value {snbt(adr)}",
   f"data modify storage elec:tok qsym set value {snbt(qsym)}",
   f"data modify storage elec:tok qadr set value {snbt(qadr)}",
   f"data modify storage elec:tok ps set value {snbt(ps)}",
   f"data modify storage elec:tok rh set value {snbt(rh)}",
   f"data modify storage elec:tok rn set value {snbt(rn)}",
   f"data modify storage elec:tok empty set value {snbt(prog())}",
   f"data modify storage elec:tok erung set value {snbt(rung())}",
   [f"data modify storage elec:tok ex{i + 1} set value {snbt(e[2])}" for i, e in enumerate(EXAMPLES)])

# =====================================================================  TICK
fn("tick",
   "scoreboard players add #tick elec 1",
   [f"scoreboard players operation #m{m} elec = #tick elec\nscoreboard players operation #m{m} elec %= #{m} elec" for m in (2, 4, 10, 40)],
   # players
   "execute as @a unless score @s elec.pid matches 1.. run function elec:p/newpid",
   "execute as @a[scores={elec.ui=1..}] at @s run function elec:ui/t_ui",
   "execute as @a[scores={elec.cell=1..}] at @s run function elec:ui/t_cell",
   "execute as @a[scores={elec.coil=1..}] at @s run function elec:ui/t_coil",
   "execute as @a[scores={elec.cfg=1..}] at @s run function elec:ui/t_cfg",
   [f"scoreboard players enable @a {o}" for o in TRIG],
   # placement / interactions
   "execute as @e[type=minecraft:item_frame,tag=elec.place] at @s run function elec:place/run",
   "execute as @e[type=minecraft:interaction,tag=elec.hit] if data entity @s attack at @s run function elec:hit/attack",
   "execute as @e[type=minecraft:interaction,tag=elec.hit] if data entity @s interaction at @s run function elec:hit/use",
   # power grid
   "function elec:bus/reset",
   "execute as @e[type=minecraft:marker,tag=elec.coffret,scores={elec.st=1}] run function elec:cof/pub with entity @s data",
   "execute as @e[type=minecraft:marker,tag=elec.in] at @s run function elec:dev/in",
   "execute as @e[type=minecraft:marker,tag=elec.api] at @s run function elec:plc/tick",
   "execute as @e[type=minecraft:marker,tag=elec.out] at @s run function elec:dev/out",
   "execute if score #m10 elec matches 0 as @e[type=minecraft:marker,tag=elec.pc] at @s if entity @a[distance=..16] run function elec:pc/screen")

fn("p/newpid",
   "scoreboard players add #pidmax elec 1",
   "scoreboard players operation @s elec.pid = #pidmax elec")

fn("bus/reset",
   [f"scoreboard players set n{N} elec.pw 0" for N in range(1, 9)],
   [f"scoreboard players set n{N}i{c} elec.in 0" for N in range(1, 9) for c in range(8)],
   [f"scoreboard players set n{N}q{c} elec.out 0" for N in range(1, 9) for c in range(8)])

fn("cof/pub", "$scoreboard players set n$(net) elec.pw 1")
fn("dev/pwr", "$scoreboard players operation @s elec.pwr = n$(net) elec.pw")

# =====================================================================  ITEMS
for t in ORDER:
    d = TYPES[t]
    funcs = [
        {"type": "minecraft:set_components", "components": {
            "minecraft:entity_data": {"id": "minecraft:item_frame", "Tags": ["elec.place", f"elec.t.{t}"],
                                      "Invisible": True, "Fixed": True, "Silent": True},
            "minecraft:item_model": f"elec:{t}",
            "minecraft:custom_data": {"elec": t}}},
        {"type": "minecraft:set_name", "target": "item_name", "name": {"text": d["name"], "color": d["color"]}},
        {"type": "minecraft:set_lore", "mode": "replace_all",
         "lore": [{"text": x, "color": "gray", "italic": False} for x in d["lore"]]},
    ]
    js(f"data/elec/loot_table/item/{t}.json", {"pools": [{"rolls": 1, "entries": [
        {"type": "minecraft:item", "name": "minecraft:item_frame", "modifier": funcs}]}]})
for t, d in TOOLS.items():
    js(f"data/elec/loot_table/item/{t}.json", {"pools": [{"rolls": 1, "entries": [
        {"type": "minecraft:item", "name": "minecraft:stick", "modifier": [
            {"type": "minecraft:set_components", "components": {
                "minecraft:item_model": f"elec:{t}", "minecraft:custom_data": {"elec": t},
                "minecraft:max_stack_size": 1}},
            {"type": "minecraft:set_name", "target": "item_name", "name": {"text": d["name"], "color": d["color"]}},
            {"type": "minecraft:set_lore", "mode": "replace_all",
             "lore": [{"text": x, "color": "gray", "italic": False} for x in d["lore"]]}]}]}]})

NOTICE = [
    "§lÉlectricien Réaliste§r\n\nNotice de mise en service.\n\n1. Coffret électrique\n2. Automate (API)\n3. Appareils + câblage\n4. PC et ladder (style Zelio)\n5. Sécurité",
    "§l1. Coffret§r\nPosez-le sur un mur. Son n° = n° du réseau qu'il alimente (= n° de l'API).\n\nClic droit : disjoncteur I / O.\nUne électrisation fait déclencher le différentiel 30 mA : clic droit pour réarmer.",
    "§l2. Automate§r\nL'API prend un n° libre (1 à 8).\nEntrées I1 à I8\nSorties Q1 à Q8\n\nClic droit : RUN / STOP.\nL'écran affiche l'état des entrées et des sorties.",
    "§l3. Câblage§r\nÀ la pose, une palette s'ouvre : cliquez l'automate puis la borne (I1..I8 ou Q1..Q8). Plus tard : clic droit avec le tournevis.\n\nBP rouge et AU sont NF : l'entrée vaut 1 au repos.",
    "§l4. Ladder§r\nClic droit sur le PC : grille façon Zelio.\nCliquez une case pour choisir le contact, à droite la bobine.\nLigne ↳ = parallèle (OU), reliée automatiquement.\n⇩ API pour transférer.",
    "§lNotation§r\nI1 contact NO\ni1 contact NF\n[Q1 bobine\nSQ1 / RQ1 set / reset\nTQ1 télérupteur\nTT1 tempo, contact T1\nCC1 compteur, contact C1\nRT1 / RC1 remise à 0\nM1 bit interne",
    "§lRéseau HTB/HTA/BT§r\nPoste source 63/20 kV\n→ transfo HTA/BT 20 kV/400 V\n→ TGBT, coffrets BT\n→ automates, charges.\n\nTournevis sur chaque appareil : numéro et appareil amont (PS, TR).",
    "§lProtections§r\nCoffret 10 à 125 A, courbe B, C ou D (magnétique 5, 10 ou 20 In), diff. 30 ou 300 mA.\nTGBT 100 à 630 A, Ir = 0,7 à 1 In.\nSurcharge : thermique.\nCourt-circuit : magnétique.\nMaj + clic droit coffret : test diff.",
    "§lPouvoir de coupure§r\nIcc : courant de court-circuit au tableau, fort près d'un gros transfo (affiché sur l'écran).\nIcu : courant max que le disjoncteur sait couper.\nIcc > Icu : il explose, l'amont coupe.\nIcc > Ics : il coupe mais il est à remplacer.",
    "§lRégimes de neutre§r\nRéglage : tournevis sur le transfo. Réseau public = TT.\n\nTT : défaut ≈ 6 A vers la terre, seul le différentiel coupe.\nTN-S : défaut = court-circuit phase-PE, coupé par le magnétique si le câble n'est pas trop long.",
    "§lTN-C et IT§r\nTN-C : neutre et PE confondus (PEN), différentiel inopérant, interdit sous 10 mm².\n\nIT : neutre isolé.\n1er défaut : pas de coupure, le CPI sonne (clic droit : acquitter).\n2e défaut : coupure.",
    "§lHTA / HTB§r\nLes gants BT ne protègent pas !\nOuvrir l'appareil, poser le cadenas, VAT HT, puis intervenir.\nFusibles HTA fondus : consigner puis clic droit.\nPince ampèremétrique : courant et charge.",
    "§l5. Sécurité§r\n24 V⎓ (TBTS) : sans danger.\n230/400 V : démonter un appareil sous tension = électrisation !\n\nConsignation :\nséparer (O), condamner (cadenas), identifier, VAT, MALT-CC.\nOu gants isolants en main gauche.",
]
js("data/elec/loot_table/item/notice.json", {"pools": [{"rolls": 1, "entries": [
    {"type": "minecraft:item", "name": "minecraft:written_book", "modifier": [
        {"type": "minecraft:set_components", "components": {"minecraft:written_book_content": {
            "title": "Notice électricien", "author": "Électricien Réaliste", "pages": NOTICE}}}]}]}]})

fn("kit",
   [f"loot give @s loot elec:item/{t}" for t in ORDER if t not in ("conv",)],
   ["loot give @s loot elec:item/conv"] * 6,
   [f"loot give @s loot elec:item/{t}" for t in TOOLS],
   "loot give @s loot elec:item/notice",
   tell("@s", tc("⚡ Kit électricien reçu. ", "gold"), tc("Commencez par le coffret + l'API, puis lisez la notice.", "yellow")))

ALL_ITEMS = ORDER + list(TOOLS) + ["notice"]
fn("catalogue", "dialog show @s elec:catalogue")
js("data/minecraft/tags/dialog/pause_screen_additions.json", {"values": ["elec:catalogue"]})
js("data/minecraft/tags/dialog/quick_actions.json", {"values": ["elec:catalogue"]})
js("data/elec/dialog/catalogue.json", {
    "type": "minecraft:multi_action", "title": {"text": "Catalogue électricien (mode Créatif)", "color": "gold"},
    "external_title": {"text": "⚡ Catalogue électricien"},
    "pause": False, "columns": 2,
    # 2 x 200 px still fits a GUI 402 px wide (full-screen MacBook, 1080p at auto scale); longer names scroll
    # inside the button and are shown whole in the tooltip
    "actions": [{"label": n, "tooltip": n, "width": 200,
                 "action": {"type": "minecraft:run_command", "command": f"trigger elec.ui set {200 + i}"}}
                for i, t in enumerate(ALL_ITEMS)
                for n in [TYPES[t]["name"] if t in TYPES else (TOOLS[t]["name"] if t in TOOLS else "Notice")]],
    "exit_action": {"label": "Fermer"}})

# =====================================================================  PLACEMENT
place_tags = []
for t in ORDER:
    d = TYPES[t]
    tags = [f"elec.{t}", f"elec.{d['cat']}"]
    if d["mount"] == "wall":
        tags.append("elec.wall")
    if d["solid"]:
        tags.append("elec.solid")
    if d["volt"]:
        tags.append(f"elec.{d['volt']}")
    if t in ("bpv", "bpr"):
        tags.append("elec.btn")
    if t in VOYANT:
        tags.append("elec.voy")
    place_tags.append(f"execute if entity @s[tag=elec.t.{t}] as @e[type=minecraft:marker,tag=elec.new] run tag @s add " +
                      f"{tags[0]}")
    for tg in tags[1:]:
        place_tags.append(f"execute if entity @s[tag=elec.t.{t}] as @e[type=minecraft:marker,tag=elec.new] run tag @s add {tg}")

fn("place/run",
   "scoreboard players add #uidmax elec 1",
   "scoreboard players operation #uid elec = #uidmax elec",
   "execute store result score #face elec run data get entity @s Facing",
   "tag @p[distance=..10] add elec.placer",
   'execute align xyz positioned ~0.5 ~0.5 ~0.5 run summon minecraft:marker ~ ~ ~ {Tags:["elec.comp","elec.new"],data:{net:1,ch:0,c1:1}}',
   place_tags,
   "execute as @e[type=minecraft:marker,tag=elec.new] at @s run function elec:place/setup",
   "tag @a[tag=elec.placer] remove elec.placer",
   "kill @s")

fn("place/setup",
   "scoreboard players operation @s elec.uid = #uid elec",
   "execute if score #face elec matches 2 run rotate @s 180 0",
   "execute if score #face elec matches 3 run rotate @s 0 0",
   "execute if score #face elec matches 4 run rotate @s 90 0",
   "execute if score #face elec matches 5 run rotate @s -90 0",
   "execute if score #face elec matches 0..1 run function elec:place/face_player",
   "execute if entity @s[tag=elec.wall] if score #face elec matches 0 run data modify entity @s Rotation[1] set value 90.0f",
   "execute if entity @s[tag=elec.wall] if score #face elec matches 1 run data modify entity @s Rotation[1] set value -90.0f",
   "data modify storage elec:tmp rot set from entity @s Rotation",
   # default network number
   "scoreboard players set #n elec 1",
   "execute as @e[type=minecraft:marker,tag=elec.api,tag=!elec.new,sort=nearest,limit=1,distance=..48] run scoreboard players operation #n elec = @s elec.net",
   "execute if entity @s[tag=elec.api] run function elec:place/free_net",
   "execute if entity @s[tag=elec.pc] run data modify entity @s data.p set from storage elec:tok empty",
   "scoreboard players operation @s elec.net = #n elec",
   "scoreboard players set @s elec.ch 0",
   "execute store result entity @s data.net int 1 run scoreboard players get #n elec",
   [f"scoreboard players set @s {o} 0" for o in ("elec.st", "elec.sig", "elec.last", "elec.tmr", "elec.pwr", "elec.lock", "elec.ang")],
   [f"execute if entity @s[tag=elec.{t}] run function elec:place/t/{t}" for t in ORDER],
   'summon minecraft:interaction ~ ~-0.5 ~ {Tags:["elec.part","elec.hit","elec.new"],width:1.0f,height:1.0f,response:1b}',
   'execute if entity @s[tag=elec.conv] as @e[type=minecraft:interaction,tag=elec.new,distance=..1] run data modify entity @s height set value 0.6f',
   "execute as @e[tag=elec.part,tag=elec.new,distance=..1.2] run function elec:place/adopt",
   "function elec:lbl/upd",
   "tag @s remove elec.new",
   "playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 0.6 1.6",
   "execute if entity @s[tag=elec.in] run function elec:place/open_cfg",
   "execute if entity @s[tag=elec.out] run function elec:place/open_cfg",
   "execute if entity @s[tag=elec.api] as @a[tag=elec.placer] run " + tell(
       "@s", tc("API installé : n°", "aqua"), '{score:{name:"#n",objective:"elec"}}',
       tc(". Posez un coffret réglé sur ce numéro pour l'alimenter.", "gray")),
   "execute if entity @s[tag=elec.coffret] as @a[tag=elec.placer] run " + tell(
       "@s", tc("Coffret posé – il alimente le réseau n°", "yellow"), '{score:{name:"#n",objective:"elec"}}',
       tc(" (tournevis pour changer). Disjoncteur sur O.", "gray")),
   "execute if entity @s[tag=elec.pc] as @a[tag=elec.placer] run " + tell(
       "@s", tc("PC relié à l'API n°", "aqua"), '{score:{name:"#n",objective:"elec"}}', tc(". Clic droit pour programmer.", "gray")))

fn("place/free_net",
   "scoreboard players set #n elec 0",
   [f"execute if score #n elec matches 0 unless entity @e[type=minecraft:marker,tag=elec.api,tag=!elec.new,scores={{elec.net={i}}}] run scoreboard players set #n elec {i}"
    for i in range(1, 9)],
   "execute if score #n elec matches 0 run scoreboard players set #n elec 8",
   "function elec:plc/clear",
   "scoreboard players set @s elec.run 1",
   "data modify entity @s data.p set from storage elec:tok empty")

fn("place/face_player",
   "rotate @s facing entity @p[tag=elec.placer] feet",
   "execute store result score #y elec run data get entity @s Rotation[0]",
   "scoreboard players add #y elec 405",
   "scoreboard players operation #y elec %= #360 elec",
   "scoreboard players operation #y elec /= #90 elec",
   "scoreboard players operation #y elec *= #90 elec",
   "execute store result entity @s Rotation[0] float 1 run scoreboard players get #y elec",
   "data modify entity @s Rotation[1] set value 0.0f")

fn("place/adopt",
   "data modify entity @s Rotation set from storage elec:tmp rot",
   "scoreboard players operation @s elec.uid = #uid elec",
   "tag @s remove elec.new")

fn("place/open_cfg",
   "execute as @a[tag=elec.placer,limit=1] run scoreboard players operation @s elec.sel = #uid elec",
   "execute as @a[tag=elec.placer,limit=1] at @s run function elec:ui/cfg_open")


def taglist(*tags):
    return "[" + ",".join(f'"{x}"' for x in ("elec.part", "elec.new") + tags) + "]"


def summon_part(p):
    tag = p["tag"]
    extra = ""
    if p.get("interp"):
        extra += f",interpolation_duration:{p['interp']}"
    if p["kind"] == "block":
        lq = quat_axis((0, 0, 1), p["rotz"]) if p.get("rotz") else (0, 0, 0, 1)
        return (f'summon minecraft:block_display ~ ~ ~ {{Tags:{taglist(tag)},block_state:{{id:"{p["block"]}"}},'
                f'transformation:{block_tf(p["c"], p["s"], lq)}{extra}}}')
    if p["kind"] == "item":
        sc_ = p.get("scale", 1)
        dy = p.get("dy", 0)
        return (f'summon minecraft:item_display ~ ~{num(dy) if dy else ""} ~ {{Tags:{taglist(tag)},item:{{id:"minecraft:item_frame",count:1,'
                f'components:{{"minecraft:item_model":"{p["model"]}"}}}},item_display:"none",'
                f'transformation:{tf(p["c"], (sc_, sc_, sc_))}{extra}}}')
    if p["kind"] == "text":
        lq = (0, 0, 0, 1)
        if p.get("rotx"):
            lq = quat_axis((1, 0, 0), p["rotx"])
        if p.get("roty"):
            lq = quat_axis((0, 1, 0), p["roty"])
        s = p["scale"]
        bb = f',billboard:"{p["billboard"]}"' if p.get("billboard") else ""
        return (f'summon minecraft:text_display ~ ~ ~ {{Tags:{taglist(tag)},text:{p["text"]},'
                f'transformation:{tf(p["c"], (s, s, s), lq)},background:{p["bg"]},line_width:{p["lw"]},'
                f'brightness:{{sky:15,block:15}}{bb}{extra}}}')


for t in ORDER:
    d = TYPES[t]
    lines = []
    if t not in ("mee", "mse"):
        lines.append(f'summon minecraft:item_display ~ ~ ~ {{Tags:{taglist("elec.body")},item:{{id:"minecraft:item_frame",count:1,'
                     f'components:{{"minecraft:item_model":"elec:{t}"}}}},item_display:"none"}}')
    for p in PARTS.get(t, []):
        part = dict(p)
        if t == "pc" and p["tag"] == "elec.scr":
            part["bg"] = argb(235, 8, 14, 24)
        if t in ("coffret", "tgbt") and p["tag"] == "elec.stat":
            part["bg"] = argb(255, 30, 30, 30)
        lines.append(summon_part(part))
    if d["solid"]:
        lines.append(f"setblock ~ ~ ~ {d['solid']}")
    fn(f"place/t/{t}", lines)

# =====================================================================  INTERACTIONS
fn("hit/attack",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute on attacker run tag @s add elec.actor",
   "data remove entity @s attack",
   "execute positioned ~ ~0.5 ~ as @e[type=minecraft:marker,tag=elec.comp,distance=..0.7] if score @s elec.uid = #uid elec at @s run function elec:comp/try_dismantle",
   "tag @a[tag=elec.actor] remove elec.actor")

fn("hit/use",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute on target run tag @s add elec.actor",
   "data remove entity @s interaction",
   "execute positioned ~ ~0.5 ~ as @e[type=minecraft:marker,tag=elec.comp,distance=..0.7] if score @s elec.uid = #uid elec at @s run function elec:comp/use",
   "tag @a[tag=elec.actor] remove elec.actor")

HELD = 'execute as @a[tag=elec.actor,limit=1] if items entity @s weapon.mainhand *[minecraft:custom_data~{elec:"%s"}] run scoreboard players set #tool elec %d'
fn("comp/use",
   "function elec:flt/touch_chk",
   "execute if score #uc elec matches 1 run return 0",
   "scoreboard players set #tool elec 0",
   [HELD % (tool, i + 1) for i, tool in enumerate(["tournevis", "vat", "multimetre", "cadenas"])],
   "execute if score #tool elec matches 1 run return run function elec:tool/tournevis",
   "execute if score #tool elec matches 2 run return run function elec:tool/vat",
   "execute if score #tool elec matches 3 run return run function elec:tool/multi",
   "execute if score #tool elec matches 4 run return run function elec:tool/cadenas",
   "execute if entity @s[tag=elec.api] run return run function elec:use/api",
   "execute if entity @s[tag=elec.pc] run return run function elec:use/pc",
   "execute if entity @s[tag=elec.cof] run return run function elec:use/coffret",
   "execute if entity @s[tag=elec.cpi] run return run function elec:use/cpi",
   "execute if entity @s[tag=elec.btn] run return run function elec:use/btn",
   "execute if entity @s[tag=elec.au] run return run function elec:use/au",
   "execute if entity @s[tag=elec.com] run return run function elec:use/com",
   "execute if entity @s[tag=elec.mse] run return run function elec:use/module",
   "execute if entity @s[tag=elec.mee] run return run function elec:use/module",
   bar("@a[tag=elec.actor]", "Tournevis : câblage · Multimètre / VAT : mesures · Clic gauche : démonter", "gray"))

fn("comp/volt",
   "scoreboard players set #volt elec 0",
   "function elec:dev/pwr with entity @s data",
   "execute if entity @s[tag=elec.coffret] if score @s elec.st matches 1 run scoreboard players set #volt elec 230",
   "execute if entity @s[tag=elec.v24] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 24",
   "execute if entity @s[tag=elec.v230] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 230",
   "execute if entity @s[tag=elec.v400] if score @s elec.pwr matches 1 run scoreboard players set #volt elec 400")

fn("comp/try_dismantle",
   "function elec:comp/volt",
   "scoreboard players set #shock elec 0",
   'execute if score #volt elec matches 200.. as @a[tag=elec.actor,limit=1] unless items entity @s weapon.offhand *[minecraft:custom_data~{elec:"gants"}] run scoreboard players set #shock elec 1',
   "execute if score #shock elec matches 1 run return run function elec:comp/shock",
   "execute if score #volt elec matches 200.. as @a[tag=elec.actor] run " + tell(
       "@s", tc("⚠ Intervention sous tension avec gants isolants. ", "gold"),
       tc("Démontage effectué – la consignation reste la règle !", "gray")),
   "function elec:comp/dismantle")

fn("comp/shock",
   "execute as @a[tag=elec.actor,limit=1] at @s run function elec:p/shock",
   "particle minecraft:electric_spark ~ ~ ~ 0.3 0.3 0.3 0.6 50",
   "scoreboard players operation #net elec = @s elec.net",
   "execute as @e[type=minecraft:marker,tag=elec.coffret,scores={elec.st=1}] if score @s elec.net = #net elec at @s run function elec:cof/trip")

fn("p/shock",
   "execute if score #volt elec matches 400.. run damage @s 16 minecraft:lightning_bolt",
   "execute if score #volt elec matches ..399 run damage @s 10 minecraft:lightning_bolt",
   "effect give @s minecraft:slowness 4 3 true",
   "effect give @s minecraft:nausea 7 0 true",
   "effect give @s minecraft:darkness 3 0 true",
   "particle minecraft:electric_spark ~ ~1 ~ 0.3 0.6 0.3 0.8 80",
   "playsound minecraft:block.beacon.deactivate player @a ~ ~ ~ 1 2",
   "playsound minecraft:entity.player.hurt_on_fire player @a ~ ~ ~ 1 0.8",
   f'title @s title {tc("⚡ ÉLECTRISATION", "red", bold=True)}',
   f'title @s subtitle {tc("Partie active sous tension touchée", "gold")}',
   tell("@s", tc("⚡ Électrisation ! ", "red", bold=True), tc("Vous avez touché une partie active sous ", "red"),
        '{score:{name:"#volt",objective:"elec"},color:"red"}', tc(" V. ", "red"),
        tc("Consignez avant d'intervenir : séparer, condamner, identifier, VAT, MALT-CC. Ou travaillez avec des gants isolants (main gauche).", "gold")))

DROP = [f"execute if entity @s[tag=elec.{t}] run loot spawn ~ ~ ~ loot elec:item/{t}" for t in ORDER]
fn("comp/dismantle",
   "scoreboard players operation #uid elec = @s elec.uid",
   DROP,
   "execute as @e[tag=elec.part,distance=..2] if score @s elec.uid = #uid elec run kill @s",
   "execute if entity @s[tag=elec.solid] run setblock ~ ~ ~ minecraft:air",
   "execute if block ~ ~ ~ minecraft:light run setblock ~ ~ ~ minecraft:air",
   "playsound minecraft:block.iron_trapdoor.open block @a ~ ~ ~ 0.6 1.4",
   "kill @s")

# =====================================================================  ACTIONS (right-click without a tool)
fn("use/api",
   "function elec:dev/pwr with entity @s data",
   "execute if score @s elec.pwr matches 0 run return run " + f"title @a[tag=elec.actor] actionbar {tc('API hors tension : fermez le disjoncteur du coffret de même numéro.', 'red')}",
   "execute store success score @s elec.run if score @s elec.run matches 0",
   "playsound minecraft:block.lever.click block @a ~ ~ ~ 0.6 1.4",
   "execute if score @s elec.run matches 1 run " + bar("@a[tag=elec.actor]", "API → RUN", "green"),
   "execute if score @s elec.run matches 0 run " + bar("@a[tag=elec.actor]", "API → STOP (sorties forcées à 0)", "gold"))

fn("use/pc",
   "execute as @a[tag=elec.actor,limit=1] at @s run function elec:ui/open_pc")

fn("use/coffret",
   "scoreboard players operation #st elec = @s elec.st",
   "execute if score #st elec matches 2 run scoreboard players set @s elec.st 0",
   "execute if score #st elec matches 2 run " + tell("@a[tag=elec.actor]", tc("Disjoncteur réarmé sur O. ", "yellow"),
                                                    tc("Recherchez la cause du défaut avant de remettre sous tension !", "gray")),
   "execute if score #st elec matches 1 run scoreboard players set @s elec.st 0",
   "execute if score #st elec matches 1 run " + bar("@a[tag=elec.actor]", "Disjoncteur ouvert (O) – réseau hors tension", "green"),
   "execute if score #st elec matches 0 if score @s elec.lock matches 1.. run " + tell(
       "@a[tag=elec.actor]", tc("⚠ COFFRET CONSIGNÉ ", "red", bold=True),
       tc("– le cadenas interdit la fermeture du disjoncteur.", "red")),
   "execute if score #st elec matches 0 if score @s elec.lock matches 1.. run return run playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 0.5 0.6",
   "execute if score #st elec matches 0 run scoreboard players set @s elec.st 1",
   "execute if score #st elec matches 0 run " + bar("@a[tag=elec.actor]", "Disjoncteur fermé (I) – réseau sous tension", "red"),
   "playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 0.8 1.3",
   "function elec:cof/vis")

fn("cof/trip",
   "scoreboard players set @s elec.st 2",
   "function elec:cof/vis",
   "playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 1 0.7",
   "playsound minecraft:block.redstone_torch.burnout block @a ~ ~ ~ 1 1",
   tell("@a[distance=..24]", tc("⚡ Le différentiel 30 mA a déclenché ", "gold"),
        tc("(défaut d'isolement – courant de fuite vers la terre). Clic droit sur le coffret pour réarmer.", "gray")))

handle_on = block_tf(ANIM["coffret"]["on"], (0.05, 0.07, 0.04))
handle_off = block_tf(ANIM["coffret"]["off"], (0.05, 0.07, 0.04))
# The lever is animated only when its position changes: sending start_interpolation again with the same
# transformation makes the client replay its last animation (the lever drops and comes back up).
fn("cof/vis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "scoreboard players set #hs elec 0",
   "execute if score @s elec.st matches 1 run scoreboard players set #hs elec 1",
   "execute unless score @s elec.hpos = #hs elec run function elec:cof/handle",
   "function elec:cof/stat with entity @s data")
fn("cof/handle",
   "scoreboard players operation @s elec.hpos = #hs elec",
   f"execute if score #hs elec matches 1 as @e[type=minecraft:block_display,tag=elec.handle,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {{start_interpolation:0,transformation:{handle_on}}}",
   f"execute if score #hs elec matches 0 as @e[type=minecraft:block_display,tag=elec.handle,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {{start_interpolation:0,transformation:{handle_off}}}")
fn("cof/stat",
   "$data modify storage elec:scr st set value [{text:\"Q1 · réseau n°$(net)\\n\",color:\"white\"}]",
   "execute if score @s elec.st matches 1 run " + app("● I  EN SERVICE", "red", store="st"),
   "execute if score @s elec.st matches 0 run " + app("○ O  HORS SERVICE", "green", store="st"),
   "execute if score @s elec.st matches 2 run " + app("⚡ DÉCLENCHÉ (défaut)", "gold", store="st"),
   "execute if score @s elec.lock matches 1.. run " + app("\n⚠ CONSIGNÉ", "yellow", store="st", bold=True),
   "execute as @e[type=minecraft:text_display,tag=elec.stat,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr st")

cap = {t: (block_tf(ANIM[t]["up"], PARTS[t][0]["s"]), block_tf(ANIM[t]["down"], PARTS[t][0]["s"])) for t in ("bpv", "bpr", "au")}
CAPSEL = "as @e[type=minecraft:block_display,tag=elec.btncap,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s"
fn("use/btn",
   "scoreboard players set @s elec.tmr 8",
   "scoreboard players set @s elec.last 1",
   "scoreboard players operation #uid elec = @s elec.uid",
   f"execute if entity @s[tag=elec.bpv] {CAPSEL} {{start_interpolation:0,transformation:{cap['bpv'][1]}}}",
   f"execute if entity @s[tag=elec.bpr] {CAPSEL} {{start_interpolation:0,transformation:{cap['bpr'][1]}}}",
   "playsound minecraft:block.stone_button.click_on block @a ~ ~ ~ 0.6 1.6")
fn("dev/btn_release",
   "scoreboard players set @s elec.last 0",
   "scoreboard players operation #uid elec = @s elec.uid",
   f"execute if entity @s[tag=elec.bpv] {CAPSEL} {{start_interpolation:0,transformation:{cap['bpv'][0]}}}",
   f"execute if entity @s[tag=elec.bpr] {CAPSEL} {{start_interpolation:0,transformation:{cap['bpr'][0]}}}",
   "playsound minecraft:block.stone_button.click_off block @a ~ ~ ~ 0.6 1.6")
fn("use/au",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute store success score @s elec.st if score @s elec.st matches 0",
   f"execute if score @s elec.st matches 1 {CAPSEL} {{start_interpolation:0,transformation:{cap['au'][1]}}}",
   f"execute if score @s elec.st matches 0 {CAPSEL} {{start_interpolation:0,transformation:{cap['au'][0]}}}",
   "execute if score @s elec.st matches 1 run playsound minecraft:block.iron_trapdoor.close block @a ~ ~ ~ 0.8 0.8",
   "execute if score @s elec.st matches 0 run playsound minecraft:block.lever.click block @a ~ ~ ~ 0.6 0.9",
   "execute if score @s elec.st matches 1 run " + bar("@a[tag=elec.actor]", "ARRÊT D'URGENCE ENCLENCHÉ (contact NF ouvert)", "red"),
   "execute if score @s elec.st matches 0 run " + bar("@a[tag=elec.actor]", "Arrêt d'urgence déverrouillé (¼ de tour)", "green"))
com_s = PARTS["com"][1]["s"]
com_c = PARTS["com"][1]["c"]
com1 = block_tf(com_c, com_s, quat_axis((0, 0, 1), -45))
com0 = block_tf(com_c, com_s, quat_axis((0, 0, 1), 45))
fn("use/com",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute store success score @s elec.st if score @s elec.st matches 0",
   f"execute if score @s elec.st matches 1 {CAPSEL} {{start_interpolation:0,transformation:{com1}}}",
   f"execute if score @s elec.st matches 0 {CAPSEL} {{start_interpolation:0,transformation:{com0}}}",
   "playsound minecraft:block.lever.click block @a ~ ~ ~ 0.6 1.2",
   "execute if score @s elec.st matches 1 run " + bar("@a[tag=elec.actor]", "Commutateur → position 1", "green"),
   "execute if score @s elec.st matches 0 run " + bar("@a[tag=elec.actor]", "Commutateur → position 0", "gray"))

NETSC = '{score:{name:"@s",objective:"elec.net"},color:"aqua"}'
CH1 = '{score:{name:"#ch1",objective:"elec"},color:"aqua"}'
fn("use/module",
   "scoreboard players operation #ch1 elec = @s elec.ch",
   "scoreboard players add #ch1 elec 1",
   "execute if entity @s[tag=elec.mse] if score @s elec.sig matches 1 run title @a[tag=elec.actor] actionbar [" + tc("Relais redstone · API n°", "gray") + "," + NETSC + "," + tc(" · sortie Q", "gray") + "," + CH1 + "," + tc(" = 1 → signal redstone 15 émis", "green") + "]",
   "execute if entity @s[tag=elec.mse] if score @s elec.sig matches 0 run title @a[tag=elec.actor] actionbar [" + tc("Relais redstone · API n°", "gray") + "," + NETSC + "," + tc(" · sortie Q", "gray") + "," + CH1 + "," + tc(" = 0 → aucun signal", "red") + "]",
   "execute if entity @s[tag=elec.mee] if score @s elec.sig matches 1 run title @a[tag=elec.actor] actionbar [" + tc("Module d'entrée · API n°", "gray") + "," + NETSC + "," + tc(" · entrée I", "gray") + "," + CH1 + "," + tc(" = 1 (redstone reçue)", "green") + "]",
   "execute if entity @s[tag=elec.mee] if score @s elec.sig matches 0 run title @a[tag=elec.actor] actionbar [" + tc("Module d'entrée · API n°", "gray") + "," + NETSC + "," + tc(" · entrée I", "gray") + "," + CH1 + "," + tc(" = 0 (pas de redstone, ou réseau hors tension)", "red") + "]")

# =====================================================================  TOOLS
fn("tool/tournevis",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute as @a[tag=elec.actor,limit=1] run scoreboard players operation @s elec.sel = #uid elec",
   "execute as @a[tag=elec.actor,limit=1] at @s run function elec:ui/cfg_open")

VAT_ON = tc("VAT : ⚠ PRÉSENCE DE TENSION ", "red", bold=True)
fn("tool/vat",
   "function elec:comp/volt",
   "execute if score #volt elec matches 1.. run title @a[tag=elec.actor] actionbar [" + VAT_ON + ',{score:{name:"#volt",objective:"elec"},color:"red"},' + tc(" V", "red") + "]",
   "execute if score #volt elec matches 1.. run playsound minecraft:block.note_block.pling block @a ~ ~ ~ 0.7 2",
   "execute if score #volt elec matches 0 run " + bar("@a[tag=elec.actor]", "VAT : ✔ ABSENCE DE TENSION (testez la VAT avant/après sur une source connue)", "green"),
   "execute if score #volt elec matches 0 run playsound minecraft:block.note_block.bit block @a ~ ~ ~ 0.5 0.7")


def sc(name, obj="elec"):
    return '{score:{name:"%s",objective:"%s"}}' % (name, obj)


SELF_CH = '{score:{name:"#ch1",objective:"elec"}}'
fn("tool/multi",
   "function elec:comp/volt",
   "scoreboard players operation #ch1 elec = @s elec.ch",
   "scoreboard players add #ch1 elec 1",
   "execute if entity @s[tag=elec.in] run function elec:tool/multi_in",
   "execute if entity @s[tag=elec.out] run function elec:tool/multi_out",
   "execute if entity @s[tag=elec.api] run function elec:tool/multi_api",
   "execute if entity @s[tag=elec.cof] if score @s elec.st matches 1 run " + bar("@a[tag=elec.actor]", "Multimètre : 230 V~ 50 Hz en aval du disjoncteur · Ph-N", "yellow"),
   "execute if entity @s[tag=elec.cof] unless score @s elec.st matches 1 run " + bar("@a[tag=elec.actor]", "Multimètre : 0 V en aval (disjoncteur ouvert) · amont toujours sous tension !", "yellow"),
   "execute if entity @s[tag=elec.pc] run " + bar("@a[tag=elec.actor]", "Multimètre : PC alimenté par prise 230 V~ (classe II)", "yellow"))
fn("tool/multi_in",
   "scoreboard players set #s elec 0",
   "execute if score @s elec.pwr matches 1 run function elec:dev/insig",
   "execute if score #s elec matches 1 run title @a[tag=elec.actor] actionbar [" + tc("Multimètre : entrée I", "yellow") + "," + SELF_CH + "," + tc(" → 24,0 V⎓ (état 1, contact fermé)", "green") + "]",
   "execute if score #s elec matches 0 if score @s elec.pwr matches 1 run title @a[tag=elec.actor] actionbar [" + tc("Multimètre : entrée I", "yellow") + "," + SELF_CH + "," + tc(" → 0,0 V (état 0, contact ouvert)", "gray") + "]",
   "execute if score @s elec.pwr matches 0 run " + bar("@a[tag=elec.actor]", "Multimètre : 0 V – pas d'alimentation 24 V⎓ (coffret ouvert ?)", "gray"))
fn("tool/multi_out",
   "execute if score @s elec.sig matches 1 if entity @s[tag=elec.v400] run title @a[tag=elec.actor] actionbar [" + tc("Multimètre : sortie Q", "yellow") + "," + SELF_CH + "," + tc(" → contacteur fermé · 400 V~ entre phases · I ≈ 3,2 A", "green") + "]",
   "execute if score @s elec.sig matches 1 if entity @s[tag=elec.v230] run title @a[tag=elec.actor] actionbar [" + tc("Multimètre : sortie Q", "yellow") + "," + SELF_CH + "," + tc(" → 230 V~ aux bornes du luminaire", "green") + "]",
   "execute if score @s elec.sig matches 1 if entity @s[tag=elec.v24] run title @a[tag=elec.actor] actionbar [" + tc("Multimètre : sortie Q", "yellow") + "," + SELF_CH + "," + tc(" → 24,0 V⎓ (état 1)", "green") + "]",
   "execute if score @s elec.sig matches 0 run title @a[tag=elec.actor] actionbar [" + tc("Multimètre : sortie Q", "yellow") + "," + SELF_CH + "," + tc(" → 0 V (état 0)", "gray") + "]")
fn("tool/multi_api",
   "execute if score @s elec.pwr matches 0 run " + bar("@a[tag=elec.actor]", "Multimètre : alimentation API 0 V – hors tension", "gray"),
   "execute if score @s elec.pwr matches 1 run title @a[tag=elec.actor] actionbar [" + tc("Multimètre : API n°", "yellow") + ',{score:{name:"@s",objective:"elec.net"}},' + tc(" · alim 230 V~ OK · sortie capteurs 24,0 V⎓ · cycle 50 ms", "green") + "]")

fn("tool/cadenas",
   "execute unless entity @s[tag=elec.coffret] run return run " + bar("@a[tag=elec.actor]", "Le cadenas se pose sur un coffret électrique.", "gray"),
   "scoreboard players operation #pid elec = @a[tag=elec.actor,limit=1] elec.pid",
   "execute if score @s elec.st matches 1 run return run " + tell("@a[tag=elec.actor]", tc("Séparez d'abord : ", "red"), tc("mettez le disjoncteur sur O avant de condamner.", "gray")),
   "execute if score @s elec.lock matches 1.. unless score @s elec.lock = #pid elec run return run " + tell("@a[tag=elec.actor]", tc("Ce cadenas appartient à un autre intervenant !", "red")),
   "execute if score @s elec.lock matches 1.. run return run function elec:tool/cadenas_off",
   "scoreboard players operation @s elec.lock = #pid elec",
   "playsound minecraft:block.chain.place block @a ~ ~ ~ 1 1.2",
   tell("@a[tag=elec.actor]", tc("⚠ Coffret condamné (cadenas posé). ", "yellow"), tc("Identifiez le circuit puis vérifiez l'absence de tension avec la VAT.", "gray")),
   "function elec:cof/vis")
fn("tool/cadenas_off",
   "scoreboard players set @s elec.lock 0",
   "playsound minecraft:block.chain.break block @a ~ ~ ~ 1 1.2",
   tell("@a[tag=elec.actor]", tc("Cadenas retiré – déconsignation. ", "green"), tc("Prévenez les intervenants avant la remise sous tension.", "gray")),
   "function elec:cof/vis")

# =====================================================================  INPUTS / OUTPUTS
fn("dev/insig",
   "execute if entity @s[tag=elec.bpv] if score @s elec.tmr matches 1.. run scoreboard players set #s elec 1",
   "execute if entity @s[tag=elec.bpr] unless score @s elec.tmr matches 1.. run scoreboard players set #s elec 1",
   "execute if entity @s[tag=elec.au] if score @s elec.st matches 0 run scoreboard players set #s elec 1",
   "execute if entity @s[tag=elec.com] if score @s elec.st matches 1 run scoreboard players set #s elec 1",
   "execute if entity @s[tag=elec.cap] positioned ^ ^ ^1 align xyz if entity @e[type=!#elec:ignore,dx=0,dy=0,dz=0] run scoreboard players set #s elec 1",
   "execute if entity @s[tag=elec.mee] if block ~ ~ ~ minecraft:redstone_lamp[lit=true] run scoreboard players set #s elec 1")
fn("dev/in",
   "function elec:dev/pwr with entity @s data",
   "scoreboard players set #s elec 0",
   "execute if score @s elec.pwr matches 1 run function elec:dev/insig",
   "execute if score @s elec.tmr matches 1.. run scoreboard players remove @s elec.tmr 1",
   "execute if entity @s[tag=elec.btn] if score @s elec.tmr matches 0 if score @s elec.last matches 1 run function elec:dev/btn_release",
   "function elec:dev/pubin with entity @s data",
   "execute if entity @s[tag=elec.cap] unless score @s elec.sig = #s elec run function elec:dev/cap_led",
   "execute if entity @s[tag=elec.mee] unless score @s elec.sig = #s elec run function elec:dev/mee_led",
   "scoreboard players operation @s elec.sig = #s elec")
fn("dev/pubin", "$execute if score #s elec matches 1 run scoreboard players set n$(net)i$(ch) elec.in 1")
fn("dev/mee_led",
   "scoreboard players operation #uid elec = @s elec.uid",
   'execute if score #s elec matches 1 as @e[type=minecraft:item_display,tag=elec.mod,distance=..1.2] if score @s elec.uid = #uid elec run data modify entity @s item.components.\"minecraft:item_model\" set value "elec:mee_on"',
   'execute if score #s elec matches 0 as @e[type=minecraft:item_display,tag=elec.mod,distance=..1.2] if score @s elec.uid = #uid elec run data modify entity @s item.components.\"minecraft:item_model\" set value "elec:mee"',
   "playsound minecraft:block.comparator.click block @a[distance=..8] ~ ~ ~ 0.3 2")
fn("dev/cap_led",
   "scoreboard players operation #uid elec = @s elec.uid",
   'execute if score #s elec matches 1 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{id:"minecraft:orange_concrete"},brightness:{sky:15,block:15}}',
   'execute if score #s elec matches 0 as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s {block_state:{id:"minecraft:gray_concrete"},brightness:{sky:0,block:0}}')

fn("dev/out",
   "function elec:dev/rdout with entity @s data",
   "execute unless score @s elec.sig = @s elec.last run function elec:dev/out_chg",
   "scoreboard players operation @s elec.last = @s elec.sig",
   "execute if score @s elec.sig matches 1 if entity @s[tag=elec.conv] run function elec:dev/conv_move",
   "execute if score @s elec.sig matches 1 if entity @s[tag=elec.moteur] run function elec:dev/mot_run")
fn("dev/rdout",
   "$scoreboard players operation @s elec.sig = n$(net)q$(ch) elec.out",
   "$scoreboard players operation @s elec.pwr = n$(net) elec.pw")
LENS = "as @e[type=minecraft:block_display,tag=elec.lens,distance=..1] if score @s elec.uid = #uid elec run data merge entity @s"
voy_lines = []
for t, (on, off) in VOYANT.items():
    voy_lines.append(f'execute if entity @s[tag=elec.{t}] if score @s elec.sig matches 1 {LENS} {{block_state:{{id:"{on}"}},brightness:{{sky:15,block:15}}}}')
    voy_lines.append(f'execute if entity @s[tag=elec.{t}] if score @s elec.sig matches 0 {LENS} {{block_state:{{id:"{off}"}},brightness:{{sky:0,block:0}}}}')
fn("dev/out_chg",
   "scoreboard players operation #uid elec = @s elec.uid",
   voy_lines,
   "execute if entity @s[tag=elec.voy] if score @s elec.sig matches 1 if block ~ ~ ~ minecraft:air run setblock ~ ~ ~ minecraft:light[level=7]",
   f'execute if entity @s[tag=elec.lampe] if score @s elec.sig matches 1 {LENS} {{block_state:{{id:"minecraft:white_concrete"}},brightness:{{sky:15,block:15}}}}',
   f'execute if entity @s[tag=elec.lampe] if score @s elec.sig matches 0 {LENS} {{block_state:{{id:"minecraft:light_gray_concrete"}},brightness:{{sky:0,block:0}}}}',
   "execute if entity @s[tag=elec.lampe] if score @s elec.sig matches 1 if block ~ ~ ~ minecraft:air run setblock ~ ~ ~ minecraft:light[level=15]",
   "execute if score @s elec.sig matches 0 if block ~ ~ ~ minecraft:light run setblock ~ ~ ~ minecraft:air",
   'execute if entity @s[tag=elec.conv] if score @s elec.sig matches 1 as @e[type=minecraft:text_display,tag=elec.arrow,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s text set value {text:"▼ ▼ ▼",color:"yellow"}',
   'execute if entity @s[tag=elec.conv] if score @s elec.sig matches 0 as @e[type=minecraft:text_display,tag=elec.arrow,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s text set value {text:"▼ ▼ ▼",color:"dark_gray"}',
   "execute if entity @s[tag=elec.mse] if score @s elec.sig matches 1 run setblock ~ ~ ~ minecraft:redstone_block",
   'execute if entity @s[tag=elec.mse] if score @s elec.sig matches 1 as @e[type=minecraft:item_display,tag=elec.mod,distance=..1.2] if score @s elec.uid = #uid elec run data modify entity @s item.components.\"minecraft:item_model\" set value "elec:mse_on"',
   'execute if entity @s[tag=elec.mse] if score @s elec.sig matches 0 as @e[type=minecraft:item_display,tag=elec.mod,distance=..1.2] if score @s elec.uid = #uid elec run data modify entity @s item.components.\"minecraft:item_model\" set value "elec:mse"',
   "execute if entity @s[tag=elec.mse] if score @s elec.sig matches 0 run setblock ~ ~ ~ minecraft:polished_blackstone",
   "execute if entity @s[tag=elec.mse] run playsound minecraft:block.comparator.click block @a ~ ~ ~ 0.5 1.8",
   "execute if entity @s[tag=elec.v400] run playsound minecraft:block.iron_trapdoor.close block @a[distance=..16] ~ ~ ~ 0.35 1.9",
   "execute if entity @s[tag=elec.moteur] if score @s elec.sig matches 1 run playsound minecraft:block.beacon.activate block @a[distance=..16] ~ ~ ~ 0.4 2",
   "execute if entity @s[tag=elec.moteur] if score @s elec.sig matches 0 run playsound minecraft:block.beacon.deactivate block @a[distance=..16] ~ ~ ~ 0.4 2")
fn("dev/conv_move",
   "execute positioned ~-0.5 ~ ~-0.5 as @e[type=!#elec:ignore,dx=0,dy=0,dz=0] positioned as @s run tp @s ^ ^ ^0.08")
fn("dev/mot_run",
   "execute if score #m2 elec matches 0 run function elec:dev/mot_step",
   "execute if score #m40 elec matches 0 run playsound minecraft:block.beacon.ambient block @a[distance=..16] ~ ~ ~ 0.5 1.7")
spin = []
for i in range(8):
    q = quat_axis((0, 0, 1), i * 45)
    spin.append(f"execute if score #ang elec matches {i} run data merge entity @s {{start_interpolation:0,transformation:{{left_rotation:[{fl(q)}]}}}}")
fn("dev/mot_step",
   "scoreboard players add @s elec.ang 1",
   "execute if score @s elec.ang matches 8.. run scoreboard players set @s elec.ang 0",
   "scoreboard players operation #ang elec = @s elec.ang",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute as @e[type=minecraft:item_display,tag=elec.spin,distance=..1.2] if score @s elec.uid = #uid elec run function elec:dev/spin")
fn("dev/spin", spin)

js("data/elec/tags/entity_type/ignore.json", {"values": [
    "minecraft:marker", "minecraft:interaction", "minecraft:block_display", "minecraft:item_display",
    "minecraft:text_display", "minecraft:item_frame", "minecraft:glow_item_frame", "minecraft:painting",
    "minecraft:leash_knot", "minecraft:area_effect_cloud", "minecraft:lightning_bolt"]})

# =====================================================================  LABELS (marking)
LBLSEL = "execute as @e[type=minecraft:text_display,tag=elec.lbl,distance=..1.5] if score @s elec.uid = #uid elec run data modify entity @s text set value"
fn("lbl/upd",
   "scoreboard players operation #uid elec = @s elec.uid",
   "execute if entity @s[tag=elec.in] run function elec:lbl/in with entity @s data",
   "execute if entity @s[tag=elec.out] run function elec:lbl/out with entity @s data",
   "execute if entity @s[tag=elec.cof] run function elec:cof/marks",
   "execute if entity @s[tag=elec.cof] run function elec:cof/vis",
   "execute if entity @s[tag=elec.cpi] run function elec:cpi/vis",
   "execute if entity @s[tag=elec.api] run function elec:plc/leds")
fn("lbl/in", '$' + LBLSEL + ' {text:"API$(net) · I$(c1)",color:"black"}')
fn("lbl/out", '$' + LBLSEL + ' {text:"API$(net) · Q$(c1)",color:"black"}')

# =====================================================================  PLC
fn("plc/tick",
   "function elec:dev/pwr with entity @s data",
   "execute if score @s elec.pwr matches 0 if score @s elec.last matches 1 run function elec:plc/clear",
   "execute if score @s elec.pwr matches 0 if score @s elec.last matches 1 run function elec:plc/leds",
   "execute if score @s elec.pwr matches 0 run scoreboard players set @s elec.last 0",
   "execute if score @s elec.pwr matches 0 run return 0",
   "execute if score @s elec.last matches 0 run playsound minecraft:block.note_block.bit block @a[distance=..12] ~ ~ ~ 0.5 1.5",
   "scoreboard players set @s elec.last 1",
   "function elec:plc/read with entity @s data",
   "execute if score @s elec.run matches 1 run function elec:plc/scan",
   "execute if score @s elec.run matches 0 run function elec:plc/qoff",
   "function elec:plc/pub with entity @s data",
   "execute if score #m4 elec matches 0 run function elec:plc/leds")
fn("plc/clear",
   [f"scoreboard players set @s {o} 0" for o in VAR_OBJ],
   [f"scoreboard players set @s elec.r{r} 0" for r in range(8)])
fn("plc/qoff", [f"scoreboard players set @s elec.v1{n} 0" for n in range(8)])
fn("plc/read", [f"$scoreboard players operation @s elec.v0{n} = n$(net)i{n} elec.in" for n in range(8)])
fn("plc/pub", [f"$scoreboard players operation n$(net)q{n} elec.out = @s elec.v1{n}" for n in range(8)])
fn("plc/scan", [f"execute unless data entity @s data.p.r{r}.q{{t:0}} run function elec:plc/r/{r}" for r in range(8)])
for r in range(8):
    P_ = f"data.p.r{r}"
    L = ["scoreboard players set #a elec 1",
         f"execute store result score #b elec run data get entity @s {P_}.l0"]
    for c in range(1, 6):
        L += [f"function elec:plc/cella with entity @s {P_}.a{c}",
              "scoreboard players operation #a elec *= #k elec",
              f"function elec:plc/cellb with entity @s {P_}.b{c}",
              "scoreboard players operation #b elec *= #k elec",
              f"execute if data entity @s {P_}{{l{c}:1b}} run function elec:plc/merge"]
    L += ["scoreboard players operation #pwr elec = #a elec",
          f"scoreboard players operation @s elec.r{r} = #pwr elec",
          f"function elec:plc/coil with entity @s {P_}.q"]
    fn(f"plc/r/{r}", L)
fn("plc/merge",
   "scoreboard players operation #a elec > #b elec",
   "scoreboard players operation #b elec = #a elec")
CELL_COMMON = ["$scoreboard players operation #k elec = @s elec.v$(k)$(n)",
               "$scoreboard players set #ct elec $(t)",
               "execute if score #ct elec matches 1 run scoreboard players set #k elec 1",
               "execute if score #ct elec matches 3 store success score #k elec if score #k elec matches 0"]
fn("plc/cella", CELL_COMMON, "execute if score #ct elec matches 0 run scoreboard players set #k elec 1")
fn("plc/cellb", CELL_COMMON, "execute if score #ct elec matches 0 run scoreboard players set #k elec 0")
fn("plc/coil", "$function elec:plc/coil/$(t) {k:$(k),n:$(n),pre:$(pre)}")
fn("plc/coil/0", "return 0")
fn("plc/coil/1", "$scoreboard players operation @s elec.v$(k)$(n) = #pwr elec")
fn("plc/coil/2", "$execute if score #pwr elec matches 1 run scoreboard players set @s elec.v$(k)$(n) 1")
fn("plc/coil/3",
   "$execute if score #pwr elec matches 1 run scoreboard players set @s elec.v$(k)$(n) 0",
   "$execute if score #pwr elec matches 1 run scoreboard players set @s elec.a$(k)$(n) 0")
fn("plc/coil/4",
   "$execute if score #pwr elec matches 1 run scoreboard players add @s elec.a$(k)$(n) 1",
   "$execute if score #pwr elec matches 0 run scoreboard players set @s elec.a$(k)$(n) 0",
   "$execute if score @s elec.a$(k)$(n) matches $(pre).. run scoreboard players set @s elec.a$(k)$(n) $(pre)",
   "$execute store success score @s elec.v$(k)$(n) if score @s elec.a$(k)$(n) matches $(pre)..")
fn("plc/coil/6",
   "$execute if score #pwr elec matches 1 if score @s elec.e$(k)$(n) matches 0 store success score @s elec.v$(k)$(n) if score @s elec.v$(k)$(n) matches 0",
   "$scoreboard players operation @s elec.e$(k)$(n) = #pwr elec")
fn("plc/coil/5",
   "$execute if score #pwr elec matches 1 if score @s elec.e$(k)$(n) matches 0 run scoreboard players add @s elec.a$(k)$(n) 1",
   "$scoreboard players operation @s elec.e$(k)$(n) = #pwr elec",
   "$execute store success score @s elec.v$(k)$(n) if score @s elec.a$(k)$(n) matches $(pre)..")

led = ["scoreboard players operation #uid elec = @s elec.uid",
       'data modify storage elec:scr led set value [{text:""}]',
       "execute if score @s elec.pwr matches 1 run function elec:plc/lcd",
       "execute as @e[type=minecraft:text_display,tag=elec.led,distance=..1] if score @s elec.uid = #uid elec run data modify entity @s text set from storage elec:scr led"]
fn("plc/leds", led)
lcd = ["function elec:plc/ledhdr with entity @s data",
       "execute if score @s elec.run matches 1 run " + app("RUN", "green", store="led"),
       "execute if score @s elec.run matches 0 run " + app("STOP", "gold", store="led"),
       app("\nI ", "gray", store="led")]
for n in range(8):
    lcd += [app(str(n + 1), "dark_gray", store="led"),
            f'execute if score @s elec.v0{n} matches 1 run data modify storage elec:scr led[-1] merge value {{color:"green",bold:1b}}']
lcd.append(app("\nQ ", "gray", store="led"))
for n in range(8):
    lcd += [app(str(n + 1), "dark_gray", store="led"),
            f'execute if score @s elec.v1{n} matches 1 run data modify storage elec:scr led[-1] merge value {{color:"green",bold:1b}}']
fn("plc/lcd", lcd)
fn("plc/ledhdr", '$data modify storage elec:scr led set value [{text:"API $(net)  ",color:"white"}]')

# =====================================================================  LADDER RENDERING (text)
fn("scr/addr", "$data modify storage elec:scr out append from storage elec:tok adr.t$(t)k$(k)n$(n)")
for row in "AB":
    fn(f"scr/sym_{row.lower()}",
       f"$data modify storage elec:scr out append from storage elec:tok sym{row}.t$(t)",
       "$scoreboard players set #ct elec $(t)",
       f"$execute if score #live elec matches 1 if score #ct elec matches 2.. run function elec:plc/cell{row.lower()} {{t:$(t),k:$(k),n:$(n)}}",
       'execute if score #live elec matches 1 if score #ct elec matches 2.. if score #k elec matches 1 run data modify storage elec:scr out[-1].color set value "green"',
       'execute if score #live elec matches 1 if score #ct elec matches 2.. if score #k elec matches 0 run data modify storage elec:scr out[-1].color set value "dark_gray"')
fn("scr/qaddr", "$data modify storage elec:scr out append from storage elec:tok qadr.t$(t)k$(k)n$(n)")
fn("scr/qsym", "$data modify storage elec:scr out append from storage elec:tok qsym.t$(t)")
fn("scr/qinfo",
   "$scoreboard players set #ct elec $(t)",
   "$scoreboard players set #pre elec $(pre)",
   "scoreboard players set #acc elec 0",
   "$execute if score #live elec matches 1 store result score #acc elec run scoreboard players get @s elec.a$(k)$(n)",
   "execute if score #ct elec matches 4 run function elec:scr/tinfo",
   "execute if score #ct elec matches 5 run function elec:scr/cinfo")
fn("scr/tinfo",
   "scoreboard players operation #x elec = #acc elec",
   "scoreboard players operation #x elec /= #20 elec",
   "execute store result storage elec:scr v.ax int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = #acc elec",
   "scoreboard players operation #x elec %= #20 elec",
   "scoreboard players operation #x elec /= #2 elec",
   "execute store result storage elec:scr v.ay int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = #pre elec",
   "scoreboard players operation #x elec /= #20 elec",
   "execute store result storage elec:scr v.px int 1 run scoreboard players get #x elec",
   "scoreboard players operation #x elec = #pre elec",
   "scoreboard players operation #x elec %= #20 elec",
   "scoreboard players operation #x elec /= #2 elec",
   "execute store result storage elec:scr v.py int 1 run scoreboard players get #x elec",
   "execute if score #live elec matches 1 run function elec:scr/tinfo_l with storage elec:scr v",
   "execute if score #live elec matches 0 run function elec:scr/tinfo_o with storage elec:scr v")
fn("scr/tinfo_l", '$data modify storage elec:scr out append value {text:" $(ax),$(ay)/$(px),$(py) s",color:"yellow"}')
fn("scr/tinfo_o", '$data modify storage elec:scr out append value {text:" $(px),$(py) s",color:"yellow"}')
fn("scr/cinfo",
   "execute store result storage elec:scr v.a int 1 run scoreboard players get #acc elec",
   "execute store result storage elec:scr v.p int 1 run scoreboard players get #pre elec",
   "execute if score #live elec matches 1 run function elec:scr/cinfo_l with storage elec:scr v",
   "execute if score #live elec matches 0 run function elec:scr/cinfo_o with storage elec:scr v")
fn("scr/cinfo_l", '$data modify storage elec:scr out append value {text:" $(a)/$(p)",color:"yellow"}')
fn("scr/cinfo_o", '$data modify storage elec:scr out append value {text:" =$(p)",color:"yellow"}')

fn("scr/rungs", [f"execute unless data entity @s data.p.r{r}.q{{t:0}} run function elec:scr/rung/{r}" for r in range(8)])
for r in range(8):
    P_ = f"data.p.r{r}"
    L = ["scoreboard players add #cnt elec 1",
         app(f"R{r + 1} ┃", "gray")]
    for c in range(1, 6):
        L += [f"function elec:scr/addr with entity @s {P_}.a{c}", app(" ")]
    L += [f"function elec:scr/qaddr with entity @s {P_}.q", app("┃\n", "gray"),
          app("   ┃", "gray")]
    for c in range(1, 6):
        L += [f"function elec:scr/sym_a with entity @s {P_}.a{c}",
              f"execute if data entity @s {P_}{{l{c}:1b}} run " + app("┬", "gray"),
              f"execute unless data entity @s {P_}{{l{c}:1b}} run " + app("─", "gray")]
    L += [f"function elec:scr/qsym with entity @s {P_}.q",
          f'execute if score #live elec matches 1 if score @s elec.r{r} matches 1 run data modify storage elec:scr out[-1].color set value "green"',
          f'execute if score #live elec matches 1 if score @s elec.r{r} matches 0 run data modify storage elec:scr out[-1].color set value "dark_gray"',
          app("┃", "gray"),
          f"function elec:scr/qinfo with entity @s {P_}.q",
          app("\n"),
          "scoreboard players set #bu elec 0",
          [f"execute unless data entity @s {P_}.b{c}{{t:0}} run scoreboard players set #bu elec 1" for c in range(1, 6)],
          [f"execute if data entity @s {P_}{{l{i}:1b}} run scoreboard players set #bu elec 1" for i in range(6)],
          f"execute if score #bu elec matches 1 run function elec:scr/rb/{r}"]
    fn(f"scr/rung/{r}", L)
    # branch
    B = [app("   ┃", "gray")]
    for c in range(1, 6):
        B += [f"function elec:scr/addr with entity @s {P_}.b{c}",
              f"execute if data entity @s {P_}{{l{c}:1b}} run " + app("│", "gray"),
              f"execute unless data entity @s {P_}{{l{c}:1b}} run " + app(" ")]
    B += [app("         ┃\n", "gray"), app("   ")]
    B += [f"execute if data entity @s {P_}{{l0:1b}} run " + app("┣", "gray"),
          f"execute unless data entity @s {P_}{{l0:1b}} run " + app("┃", "gray")]
    for c in range(1, 6):
        B += [f"function elec:scr/sym_b with entity @s {P_}.b{c}",
              f"execute store success score #e1 elec unless data entity @s {P_}.b{c}{{t:0}}"]
        if c < 5:
            B.append(f"execute store success score #e2 elec unless data entity @s {P_}.b{c + 1}{{t:0}}")
        else:
            B.append("scoreboard players set #e2 elec 0")
        LK = f"execute if data entity @s {P_}{{l{c}:1b}}"
        NL = f"execute unless data entity @s {P_}{{l{c}:1b}}"
        B += [f"{LK} if score #e1 elec matches 1 if score #e2 elec matches 1 run " + app("┴", "gray"),
              f"{LK} if score #e1 elec matches 1 if score #e2 elec matches 0 run " + app("┘", "gray"),
              f"{LK} if score #e1 elec matches 0 if score #e2 elec matches 1 run " + app("└", "gray"),
              f"{LK} if score #e1 elec matches 0 if score #e2 elec matches 0 run " + app("│", "gray"),
              f"{NL} if score #e1 elec matches 1 if score #e2 elec matches 1 run " + app("─", "gray"),
              f"{NL} unless score #e2 elec matches 1 run " + app(" "),
              f"{NL} if score #e1 elec matches 0 if score #e2 elec matches 1 run " + app(" ")]
    B += [app("         ┃\n", "gray")]
    fn(f"scr/rb/{r}", B)

# PC screen
fn("pc/screen",
   "scoreboard players operation #uid elec = @s elec.uid",
   "scoreboard players operation #net elec = @s elec.net",
   "scoreboard players set #live elec 0",
   "execute as @e[type=minecraft:marker,tag=elec.api] if score @s elec.net = #net elec if score @s elec.pwr matches 1 run tag @s add elec.src",
   "execute if entity @e[type=minecraft:marker,tag=elec.src] run scoreboard players set #live elec 1",
   "function elec:pc/hdr with entity @s data",
   "execute if score #live elec matches 1 run " + app("● EN LIGNE", "green"),
   "execute if score #live elec matches 0 run " + app("○ HORS LIGNE – programme du PC", "gray"),
   "execute if score #live elec matches 1 as @e[type=minecraft:marker,tag=elec.src,limit=1] if score @s elec.run matches 1 run " + app("  ▶ RUN", "green"),
   "execute if score #live elec matches 1 as @e[type=minecraft:marker,tag=elec.src,limit=1] if score @s elec.run matches 0 run " + app("  ■ STOP", "gold"),
   app("\n"),
   "scoreboard players set #cnt elec 0",
   "execute if score #live elec matches 1 as @e[type=minecraft:marker,tag=elec.src,limit=1] run function elec:scr/rungs",
   "execute if score #live elec matches 0 run function elec:scr/rungs",
   "execute if score #cnt elec matches 0 run " + app("(aucun programme)", "gray"),
   "execute as @e[type=minecraft:text_display,tag=elec.scr,distance=..2] if score @s elec.uid = #uid elec run function elec:pc/settext",
   "tag @e[type=minecraft:marker,tag=elec.src] remove elec.src")
fn("pc/hdr", '$data modify storage elec:scr out set value [{text:"AutoLadder Studio · API n°$(net) · ",color:"aqua"}]')
fn("pc/settext",
   'data modify entity @s text set value {text:"",font:"minecraft:uniform"}',
   "data modify entity @s text.extra set from storage elec:scr out")

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui_zelio.py"), encoding="utf-8").read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui_canvas.py"), encoding="utf-8").read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "grid.py"), encoding="utf-8").read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prot.py"), encoding="utf-8").read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lang.py"), encoding="utf-8").read())

# =====================================================================  PACK FILES
js("data/minecraft/tags/function/load.json", {"values": ["elec:load"]})
js("data/minecraft/tags/function/tick.json", {"values": ["elec:tick"]})
js("pack.mcmeta", {"pack": {"description": [{"text": "Électricien Réaliste ", "color": "gold"},
                                            {"text": "– PLCs, ladder, power grid · EN/FR", "color": "gray"}],
                            "pack_format": 129, "min_format": [121, 0], "max_format": [129, 0]}})


def write(root):
    if os.path.exists(root):
        import shutil
        shutil.rmtree(root)
    for p, c in F.items():
        full = os.path.join(root, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(c)
    return len(F)


if __name__ == "__main__":
    n = write(sys.argv[1] if len(sys.argv) > 1 else BUILD + "/ElectricienRealiste_DP")
    print("files:", n)
