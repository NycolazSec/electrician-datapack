# -*- coding: utf-8 -*-
# Language choice (executed by gen_dp.py after grid.py, like ui_zelio.py and ui_canvas.py).
# #lang elec: 0 = French, 1 = English, for the whole server.
#   /function elec:lang/en   /function elec:lang/fr   (operators), or the "Électricien Réaliste" menu
#   of the pause screen. A new world starts in English; a world that already had the pack stays in French.

LOAD = "data/elec/function/load.mcfunction"
F[LOAD] = F[LOAD].replace(
    "function elec:init/tables\n",
    "scoreboard players set #langnew elec 0\n"
    "execute unless score #lang elec matches 0..1 run scoreboard players set #langnew elec 1\n"
    "execute unless score #lang elec matches 0..1 if score #uidmax elec matches 1.. run scoreboard players set #lang elec 0\n"
    "execute unless score #lang elec matches 0..1 if score #230 elec matches 230 run scoreboard players set #lang elec 0\n"
    "execute unless score #lang elec matches 0..1 run scoreboard players set #lang elec 1\n"
    "function elec:init/tables\n", 1)
F[LOAD] += ("execute if score #langnew elec matches 1 run "
            + tell("@a", tc("Langue / Language : ", "gray"),
                   tc("[Français]", "aqua", click_event={"action": "run_command", "command": "/function elec:lang/fr"}),
                   tc(" "),
                   tc("[English]", "aqua", click_event={"action": "run_command", "command": "/function elec:lang/en"})) + "\n")

fn("lang/en",
   "scoreboard players set #lang elec 1",
   "function elec:lang/refresh",
   tell("@a", tc("⚡ Realistic Electrician: ", "gold"), tc("language set to English.", "yellow")))
fn("lang/fr",
   "scoreboard players set #lang elec 0",
   "function elec:lang/refresh",
   tell("@a", tc("⚡ Électricien Réaliste : ", "gold"), tc("langue réglée sur le français.", "yellow")))
# texts kept in storage, labels, screens and models of the devices already placed
fn("lang/refresh",
   "function elec:init/tables",
   "function elec:init/ui",
   "function elec:init/ld",
   "execute as @e[type=minecraft:marker,tag=elec.comp] at @s run function elec:lbl/upd",
   "execute as @e[type=minecraft:marker,tag=elec.api] at @s run function elec:lang/body_api",
   "execute as @e[type=minecraft:marker,tag=elec.mee] at @s run function elec:lang/body_mod",
   "execute as @e[type=minecraft:marker,tag=elec.mse] at @s run function elec:lang/body_mod")
MODSEL = "as @e[type=minecraft:item_display,tag=elec.{tag},distance=..1.2] if score @s elec.uid = #uid elec run data modify entity @s item.components.\"minecraft:item_model\" set value"
fn("lang/body_api",
   "scoreboard players operation #uid elec = @s elec.uid",
   f'execute {MODSEL.format(tag="body")} "elec:api"')
fn("lang/body_mod",
   "scoreboard players operation #uid elec = @s elec.uid",
   f'execute if entity @s[tag=elec.mee] if score @s elec.sig matches 1 {MODSEL.format(tag="mod")} "elec:mee_on"',
   f'execute if entity @s[tag=elec.mee] unless score @s elec.sig matches 1 {MODSEL.format(tag="mod")} "elec:mee"',
   f'execute if entity @s[tag=elec.mse] if score @s elec.sig matches 1 {MODSEL.format(tag="mod")} "elec:mse_on"',
   f'execute if entity @s[tag=elec.mse] unless score @s elec.sig matches 1 {MODSEL.format(tag="mod")} "elec:mse"')

# pause screen: one neutral menu (a dialog tag cannot follow the language)
js("data/minecraft/tags/dialog/pause_screen_additions.json", {"values": ["elec:menu"]})
js("data/minecraft/tags/dialog/quick_actions.json", {"values": ["elec:menu"]})
js("data/elec/dialog/menu.json", {
    "type": "minecraft:multi_action",
    "title": {"text": "⚡ Électricien Réaliste", "color": "gold"},
    "external_title": {"text": "⚡ Électricien Réaliste"},
    "body": [{"type": "minecraft:plain_message", "contents": {"text": "Catalogue  ·  Schéma / Diagram  ·  Langue / Language", "color": "gray"}}],
    "pause": False, "columns": 1,
    "actions": [
        {"label": {"text": "Catalogue", "color": "gold"}, "width": 200, "action": {"type": "minecraft:run_command", "command": "trigger elec.ui set 300"}},
        {"label": {"text": "Schéma / Diagram", "color": "aqua"}, "width": 200, "action": {"type": "minecraft:run_command", "command": "trigger elec.sca set 1"}},
        {"label": "English", "width": 200, "action": {"type": "minecraft:run_command", "command": "function elec:lang/en"}},
        {"label": "Français", "width": 200, "action": {"type": "minecraft:run_command", "command": "function elec:lang/fr"}},
    ],
    "exit_action": {"label": "✖"}})
T_UI = "data/elec/function/ui/t_ui.mcfunction"
F[T_UI] = F[T_UI].replace("function elec:ui/findpc\n",
                          "execute if score #val elec matches 300 run return run function elec:ui/cat_open\nfunction elec:ui/findpc\n", 1)
fn("ui/cat_open",
   "execute unless entity @s[gamemode=creative] run return run " + tell("@s", tc("Catalogue réservé au mode Créatif – utilisez /function elec:kit.", "red")),
   "dialog show @s elec:catalogue")

import i18n  # noqa: E402  (after every module has written its files)
I18N = i18n.apply(F)
