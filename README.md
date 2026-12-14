<p align="center">
  <img src="docs/en/banner.png" alt="Realistic Electrician: datapack and resource pack for Minecraft Java 26.3 and 26.4">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Minecraft-Java%2026.3%20%7C%2026.4-62B47A?style=flat-square" alt="Minecraft Java 26.3, 26.4">
  <img src="https://img.shields.io/badge/data%20pack-121%E2%80%93129-4C8BF5?style=flat-square" alt="Data pack 121 to 129">
  <img src="https://img.shields.io/badge/resource%20pack-97.1%E2%80%93104-4C8BF5?style=flat-square" alt="Resource pack 97.1 to 104">
  <img src="https://img.shields.io/badge/server-Vanilla%20%7C%20Paper%20%7C%20Purpur-F5B62E?style=flat-square" alt="Vanilla, Paper, Purpur">
  <img src="https://img.shields.io/badge/language-English%20%7C%20Fran%C3%A7ais-9AA6B8?style=flat-square" alt="English, Français">
</p>

<p align="center">
  <a href="https://github.com/NycolazSec/electrician-datapack/raw/main/dist/ElectricienRealiste_DP.zip"><b>⬇ Datapack</b></a>
  &nbsp;·&nbsp; <a href="https://github.com/NycolazSec/electrician-datapack/raw/main/dist/ElectricienRealiste_RP.zip"><b>⬇ Resource pack</b></a>
  &nbsp;·&nbsp; <a href="#installation">Installation</a>
  &nbsp;·&nbsp; <a href="#quick-start">Quick start</a>
  &nbsp;·&nbsp; <a href="README.fr.md">Français</a>
</p>

**Realistic Electrician** (*Électricien Réaliste*) turns Minecraft into an electrician simulator, with no mods.
You wire push buttons and pilot lights to a PLC, program it in ladder logic with a real drawn, clickable
piece of software, and feed everything from an HV / MV / LV grid with its transformers. Protection devices
behave like the real ones: overload, short circuit, insulation fault. To work safely, you have to lock out.

The whole pack is available in **English and French**: one command switches the language of every message,
menu, item and on-device display.

---

## AutoLadder, the programming software

<img src="docs/en/software.png" alt="The AutoLadder software with a self-holding program online, and the contact and coil palettes">

- **Drawn ladder diagram** made with a custom graphic font: click any cell to place a symbol.
- **Symbol palettes**: NO / NC contacts on inputs, outputs, internal bits, timers and counters;
  coils, set / reset, impulse relay, on-delay timer, counter, resets.
- **Parallel branches** (OR) linked automatically.
- **Toolbar**: transfer PC → PLC, read PLC → PC, RUN / STOP, target PLC, examples, help, clear.
- **Online monitoring**: when the PC program is the one running in the PLC, conducting contacts and active
  coils light up green, with the input / output lights at the bottom.
- **Monitoring screen** above the PC, showing the same diagram.
- **7 example programs**: self-holding start/stop, forward/reverse starter, star-delta starter, flasher,
  stairwell timer, conveyor with batch counting, two-way impulse relay lighting.

The PLC runs one scan per game tick: read inputs, 8 rungs of 5 cells on 2 rows, write outputs.

## The power grid

<img src="docs/en/grid.png" alt="Chain from the primary substation to the transformer, the LV board and the loads, with the protection of each stage">

- **Primary substation** HV / MV 63 kV → 20 kV, with an MV switch.
- **Transformer** MV / LV 20 kV → 400 V, 25 to 2500 kVA, with MV fuses and a main LV breaker.
  When overloaded it heats up, then trips and cuts everything downstream.
- **Modular LV board**: DIN-rail breaker module 10 to 125 A, curve B, C or D (magnetic trip at 5, 10 or 20 In),
  breaking capacity 3 to 25 kA, plus an RCD module of 30 mA, 300 mA or none (Shift + right-click to test it).
  Thermal trip on overload, instant magnetic trip on a short circuit.
- **Main LV switchboard (MLVS)**: moulded-case breaker 100 to 630 A, long-time setting Ir 0.7 to 1 In,
  breaking capacity Icu 25 to 100 kA, optional earth-leakage block.
- **Short-circuit current and breaking capacity**: each board computes its prospective short-circuit current
  Icc from the transformer rating and the cable length, and shows it on its screen. If Icc is above the
  breaker's Icu, the breaker blows up and the upstream breaker clears the fault; between Ics and Icu it
  clears the fault but has to be replaced.
- **Earthing systems** set on the transformer (the public network is TT):
  TT (only the RCD clears an insulation fault), TN-S (the fault is a short circuit cleared by the magnetic
  release if the cable is short enough), TN-C (PEN, RCD inoperative, not allowed below 10 mm²) and IT
  (the **insulation monitoring device** raises an alarm on the first fault, the second fault trips).
- **Real loads in watts**: light fitting 80 W, conveyor 750 W, motor 1.5 kW with inrush current at start-up,
  heater 2 kW, EV charger 7.4 kW.
- **Faults**: water on a live device causes a short circuit; removing an MV / HV device without lockout
  causes an arc flash.
- The **clamp meter** shows the current, the breaker rating and the transformer load.

## The hardware

<img src="docs/en/gallery.png" alt="Every device and tool of the pack, rendered from the 3D models">

Every device is a real 3D model from the resource pack, with its own animated parts: buttons that press in,
the breaker lever, pilot lights and light fittings that light up, a spinning motor coupling, a conveyor that
carries entities. The redstone input and output modules connect the PLC to vanilla doors, pistons and lamps.

## Safety and lockout

| Voltage | Devices | Risk |
|---|---|---|
| **SELV 24 V** | buttons, sensors, pilot lights, modules | none |
| **LV 230 / 400 V** | PLC, light fitting, motor, conveyor, board | electric shock when removed while live, the RCD trips |
| **MV 20 kV / HV 63 kV** | transformer, primary substation | arc flash, LV gloves do not protect you |

**Lock out before working**, like on a real job site: switch the breaker to O, fit the padlock,
test for absence of voltage with the tester, then remove. At MV / HV: open the device, padlock, HV tester.

---

## Installation

1. Download both zips: [datapack](https://github.com/NycolazSec/electrician-datapack/raw/main/dist/ElectricienRealiste_DP.zip)
   and [resource pack](https://github.com/NycolazSec/electrician-datapack/raw/main/dist/ElectricienRealiste_RP.zip)
   (folder [`dist/`](dist)).
2. Put `ElectricienRealiste_DP.zip` in `saves/<your world>/datapacks/` (or `world/datapacks/` on a server),
   then run `/reload`.
3. `ElectricienRealiste_RP.zip` is the resource pack. It is **required**: it holds the 3D models
   and the font of the software.
4. In game: `/function elec:kit` to get the kit, or **Esc → ⚡ Électricien Réaliste → Catalogue** in Creative mode.

### Language

The language applies to the whole server, because the screens and labels on the devices are shared by
every player. Operators switch it with:

```mcfunction
/function elec:lang/en
/function elec:lang/fr
```

or from **Esc → ⚡ Électricien Réaliste → English / Français**. A new world starts in English; a world that
already had the pack stays in French. Devices already placed switch language too, but items already in
inventories keep the name they were given with.

### On a server

The resource pack can be sent to players automatically. In `server.properties`:

```properties
resource-pack=https://raw.githubusercontent.com/NycolazSec/electrician-datapack/main/dist/ElectricienRealiste_RP.zip
resource-pack-sha1=384313fd7de9ca3429c5d53b07c3a3e79237c03e
require-resource-pack=true
```

The SHA-1 matches the current resource pack in `dist/`; `./build.sh` prints it on every build.
Players without operator rights can use everything: the menus go through `/trigger`.

## Quick start

1. Place the **distribution board** on a wall, then the **PLC**: it takes number 1.
2. Place a green push button, a red push button and pilot lights: a wiring palette opens, click the terminal
   (I1 to I8 or Q1 to Q8). To rewire later: right-click with the screwdriver.
3. Right-click the board to switch the breaker to I: the PLC powers up.
4. Place the **PC** and right-click it: AutoLadder opens. Load an example or draw your program,
   transfer it to the PLC, then switch to RUN.
5. For the full grid, place the primary substation, then the transformer, then the boards: each device links
   to the nearest upstream device. With the screwdriver you can change that link, the board rating and the
   transformer rating. A board with no transformer within 64 blocks is fed directly.

Left-click a device to remove it: you get the item back.

## Building from source

The whole pack is generated by Python scripts, from the functions to the textures:

```bash
pip install pillow numpy
./build.sh            # builds build/, then dist/*.zip, and prints the resource pack SHA-1
./build.sh --check    # + checks every command against the official 26.3 and 26.4 Brigadier trees,
                      #   and simulates the ladder engine and the protection, in French and English
./build.sh --docs     # + renders the images of this README (docs/en, docs/fr)
```

| File | Role |
|---|---|
| `src/geom.py` | device types, 3D models, animated parts |
| `src/gen_dp.py` | datapack generator: ladder engine, devices, tools |
| `src/ui_zelio.py`, `src/ui_canvas.py` | AutoLadder software: palettes, drawn diagram |
| `src/grid.py` | HV / MV / LV grid, protection, short circuits |
| `src/lang.py`, `src/i18n.py`, `src/lang_en.py` | language choice, English side of the datapack, translations |
| `src/glyphs.py` | graphic font of the software (ladder symbols, icons) |
| `src/gen_rp.py` | resource pack: models and textures |
| `src/validate.py` | offline command validation (data from [misode/mcmeta](https://github.com/misode/mcmeta)) |
| `src/sim.py`, `src/sim_grid.py` | small mcfunction interpreter: ladder and protection tests |
| `src/presentation.py` | README images, rendered from the models |

The in-game texts are written in French in the generators and translated in `src/lang_en.py`. Internal ids
(functions, tags, scores) keep their French names so that existing worlds keep working.
The zips are reproducible: the same sources always give the same SHA-1.

## Compatibility

- Minecraft Java **26.3** and **26.4** (data pack formats 121 to 129, resource pack formats 97.1 to 104)
- Vanilla (single player and server), Paper, Purpur
