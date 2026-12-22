# exec'd by gen_dp.py after gros.py: registry of the numbers in use (board networks, PLCs, transformers, substations).
# The free numbers were only looked for among the loaded devices: a device placed while another installation was
# not loaded could take its number (two boards n°6 -> loads of both on one bus, a UPS tripped on a phantom load).
# Scoreboard elec.reg, fake players rc<N> (board network N), ra<N> (PLC N), rt<N> (transformer N), rs<N> (substation
# N): 1 = in use somewhere. Set when a device is placed or renumbered, and every 5 s by the loaded devices; cleared
# when the last loaded device with that number is dismantled or renumbered. /function elec:reg/raz forgets it all.
import re

REGK = (("cof", "rc"), ("api", "ra"), ("transfo", "rt"), ("source", "rs"))

F["data/elec/function/load.mcfunction"] += ("scoreboard objectives add elec.reg dummy\n"
                                             "scoreboard players set #100 elec 100\n")
fn("reg/mark", [f"$execute if entity @s[tag=elec.{t}] run scoreboard players set {k}$(net) elec.reg 1" for t, k in REGK])
fn("reg/unmark", [f"$execute if entity @s[tag=elec.{t}] run scoreboard players reset {k}$(net) elec.reg" for t, k in REGK])
# as the device, before it goes or changes its number: the number stays taken if another loaded device has it
fn("reg/free",
   "tag @s add elec.rgme",
   "scoreboard players operation #rn elec = @s elec.net",
   "scoreboard players set #rk elec 0",
   [f"execute if entity @s[tag=elec.{t}] as @e[type=minecraft:marker,tag=elec.{t},tag=!elec.rgme] if score @s elec.net = #rn elec "
    f"run scoreboard players set #rk elec 1" for t, _k in REGK],
   "tag @s remove elec.rgme",
   "execute if score #rk elec matches 0 if data entity @s data.net run function elec:reg/unmark with entity @s data")
fn("reg/scan", [f"execute as @e[type=minecraft:marker,tag=elec.{t}] if data entity @s data.net run function elec:reg/mark with entity @s data"
                for t, _k in REGK])
fn("reg/tick",
   "scoreboard players operation #rg elec = #tick elec",
   "scoreboard players operation #rg elec %= #100 elec",
   "execute if score #rg elec matches 45 run function elec:reg/scan")
F["data/elec/function/tick.mcfunction"] += "execute if score #m10 elec matches 5 run function elec:reg/tick\n"
fn("reg/raz",
   "scoreboard players reset * elec.reg",
   "function elec:reg/scan",
   tell("@s", tc("Registre des numéros remis à zéro : seuls les appareils chargés autour des joueurs y sont de nouveau inscrits. "
                 "Les installations hors chargement s'y réinscriront à leur retour.", "yellow")))
fn("reg/liste",
   tell("@s", tc("Numéros réservés (en jaune) :", "yellow")),
   *[f'data modify storage elec:tmp r set value {{rl:[{{text:"  {lab} : ",color:"gray"}}]}}\n'
     f"function elec:reg/l/{k}\n"
     "function elec:reg/say with storage elec:tmp r"
     for (t, k), lab in zip(REGK, ("Tableaux", "Automates", "Transformateurs", "Postes source"))])
fn("reg/say", "$tellraw @s $(rl)")
# one line per kind: the numbers in use in yellow, the free ones in dark gray
for t, k in REGK:
    fn(f"reg/l/{k}", *[
        f'execute if score {k}{i} elec.reg matches 1.. run data modify storage elec:tmp r.rl append value {{text:"{i} ",color:"yellow"}}\n'
        f'execute unless score {k}{i} elec.reg matches 1.. run data modify storage elec:tmp r.rl append value {{text:"{i} ",color:"dark_gray"}}'
        for i in range(1, (16 if t in ("cof", "api") else 8) + 1)])

# placement: taken as soon as it is given; renumbering (screwdriver, diagram): the old number is freed
patch("place/setup", "execute store result entity @s data.net int 1 run scoreboard players get #n elec\n",
      "execute store result entity @s data.net int 1 run scoreboard players get #n elec\n"
      "function elec:reg/mark with entity @s data\n")
patch("ui/cfg_net", "scoreboard players operation @s elec.net = #val elec\nexecute store result entity @s data.net int 1 run scoreboard players get @s elec.net\n",
      "function elec:reg/free\n"
      "scoreboard players operation @s elec.net = #val elec\nexecute store result entity @s data.net int 1 run scoreboard players get @s elec.net\n"
      "function elec:reg/mark with entity @s data\n")
patch("sch/c/api_cof", "scoreboard players operation #on elec = @s elec.net\n",
      "function elec:reg/free\nscoreboard players operation #on elec = @s elec.net\n")
F["data/elec/function/sch/c/api_cof.mcfunction"] += "execute if data entity @s data.net run function elec:reg/mark with entity @s data\n"
patch("comp/dismantle", "scoreboard players operation #uid elec = @s elec.uid\n",
      "scoreboard players operation #uid elec = @s elec.uid\n"
      + "".join(f"execute if entity @s[tag=elec.{t}] run function elec:reg/free\n" for t, _k in REGK), 1)

# free numbers: first a number free everywhere (loaded devices and registry), then as before (loaded devices only)
_SEL = re.compile(r"unless entity @e\[type=minecraft:marker,tag=elec\.(cof|api|transfo|source),tag=!elec\.new,scores=\{elec\.net=(\d+)\}\]")
_RK = dict(REGK)


def _regify(name):
    key = f"data/elec/function/{name}.mcfunction"
    lines = F[key].rstrip("\n").split("\n")
    cand = [i for i, l in enumerate(lines) if "unless entity" in l and "run scoreboard players set #n elec " in l]
    a, b = cand[0], cand[-1]
    assert cand == list(range(a, b + 1)), name
    orig = lines[a:b + 1]
    regd = [_SEL.sub(lambda m: m.group(0) + f" unless score {_RK[m.group(1)]}{m.group(2)} elec.reg matches 1..", l) for l in orig]
    assert all(r != o for r, o in zip(regd, orig)), name
    pre = "execute if score #n elec matches 0 "
    guarded = [l if l.startswith(pre) else pre + l[len("execute "):] for l in orig]
    lines[a:b + 1] = regd + guarded
    F[key] = "\n".join(lines) + "\n"


for _name in ("place/free_net", "place/free_cof", "place/free_tr", "place/free_src"):
    _regify(_name)
