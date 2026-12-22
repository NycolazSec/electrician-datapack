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
piece of software, and feed everything from a three-phase HV / MV / LV grid with its transformers, cabinets
and motor starters. Protection devices behave like the real ones: overload, short circuit, locked rotor,
insulation fault. Every device has its own sound effects. To work safely, you have to lock out.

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
Each PLC has 16 inputs (I1 to I16) and 16 outputs (Q1 to Q16), plus 8 internal bits, 8 timers and 8 counters.

## The installation diagram

- **A drawn interface**: every screen of the pack (diagram, device settings, terminal choice, names,
  catalogue, menu) shares the same dark dashboard with a yellow and black hazard banner, an icon for each
  device, a coloured state light, load gauges and real buttons.
- **The octopus view**: right-click a device with the **Diagram** tool (or Esc → ⚡ Électricien Réaliste →
  Diagram). The device sits in the centre, in a card with its icon, name, state and load gauge; above it, the
  breadcrumb of its supply (⌂ › primary substation › transformer › MLVS…); below it, its tentacles
  (**FEEDS**): everything it feeds or controls, with their names and states. Click a tentacle or a link of the
  breadcrumb to centre on it, **▲** to go up to its supply, **⌂** to see the sources and the boards on the
  public network.
- **Attach in one click**: under the octopus, the **ATTACH HERE** section offers, with **+** buttons, the 8
  nearest devices the centre device can feed or control: a board under a board or a transformer, a PLC or a
  load under a board, a push button or a pilot light under a PLC (on its first free terminal)… One click wires
  it.
- **List tab**: every loaded device as a single-line diagram, one line per device: primary substation → MV
  substation and its cells → transformer → MLVS → boards → PLC → inputs and outputs, with the loads wired
  direct under their board. Each line shows the state (live, open, tripped, locked out, fuses blown…) and the
  current of the boards or the load of the transformers. The selected device is highlighted.
- **Wire from the diagram**: **⚡ Wire**, then pick the supply among the **⚡** buttons (the present one is
  ticked ✔) or click it in the diagram. A board goes on an
  MLVS or another board, a transformer or the public LV network; a PLC on its board (its PC and its inputs /
  outputs follow it); a push button or a pilot light on a PLC, then on a terminal I1 to I16 or Q1 to Q16; a
  lamp, a heater or a starter on a PLC output or straight on a board; a transformer on a primary substation or
  the MV network; an insulation monitor on its transformer. Loops and chains of more than three boards are
  refused.
- **Placing a device opens the diagram**, with the device ready to wire. Close it to keep the wiring the pack
  proposed (nearest PLC, MLVS or transformer).
- **Names**: every device can be given a name of up to 24 characters, shown in the diagram, on the label of the
  inputs, outputs and chargers, and on the board screens. Operators type it in the diagram. Any player can
  rename a name tag in an anvil and right-click the device with it, and a device item renamed in an anvil
  keeps its name when placed.
- **16 networks**: up to 16 boards and PLCs, each PLC with 16 inputs and 16 outputs.

The screwdriver keeps the settings: rating, curve, Ir, breaking capacity, transformer power, earthing system.

## The power grid

<img src="docs/en/grid.png" alt="Chain from the primary substation to the transformer, the LV board and the loads, with the protection of each stage">

- **Primary substation** HV / MV 63 kV → 20 kV, with an MV switch.
- **Transformer** MV / LV 20 kV → 400 V, 25 to 2500 kVA, with MV fuses and a main LV breaker.
  When overloaded it heats up, then trips and cuts everything downstream.
- **Modular LV board**: 4-pole DIN-rail breaker 10 to 125 A, curve B, C or D (magnetic trip at 5, 10 or 20 In),
  breaking capacity 3 to 25 kA, plus an RCD block of 30 mA, 300 mA or none (Shift + right-click to test it).
  Thermal trip on overload, instant magnetic trip on a short circuit.
- **Main LV switchboard (MLVS)**: moulded-case breaker 100 to 630 A, long-time setting Ir 0.7 to 1 In,
  breaking capacity Icu 25 to 100 kA, optional earth-leakage block.
- **MLVS → sub-distribution boards**: in the diagram, a board (or a cabinet) is wired to its upstream: a
  transformer or the MLVS of another network (or another board). The board is live only
  when that MLVS is closed, and the MLVS carries the load of all its boards. An overload or a short circuit on a
  board trips that board only (selectivity); if its breaker cannot break the fault, the MLVS clears it. The
  short-circuit current at the board includes the cable from the MLVS. A board placed near an MLVS is fed by
  it by default. Chains go down three levels (MLVS → board → sub-board).
- **A board does not need a PLC**: its number is the number of the network it feeds. When placed, it takes
  the network of the nearest PLC only if no other board feeds it yet, otherwise a free network.
- **Short-circuit current and breaking capacity**: each board computes its prospective short-circuit current
  Icc from the transformer rating and the cable length, and shows it on its screen. If Icc is above the
  breaker's Icu, the breaker blows up and the upstream breaker clears the fault; between Ics and Icu it
  clears the fault but has to be replaced.
- **Earthing systems** set on the transformer (the public network is TT):
  TT (only the RCD clears an insulation fault), TN-S (the fault is a short circuit cleared by the magnetic
  release if the cable is short enough), TN-C (PEN, RCD inoperative, not allowed below 10 mm²) and IT
  (the **insulation monitoring device** raises an alarm on the first fault, the second fault trips).
- **Three-phase 400 V** (L1 L2 L3 N PE): motors, conveyor and EV charger are three-phase; light fittings,
  heaters and PLCs are spread over one phase each. The breaker sees the most loaded phase and the neutral
  carries the imbalance: the clamp meter shows I1, I2, I3 and IN.
- **Real loads**: light fitting 80 W, conveyor 750 W, motor 1.5 kW (3.3 A) with inrush current at start-up,
  heater 2 kW, EV charger 22 kW (3 × 32 A).
- **Faults**: water on a live device causes a short circuit; removing an MV / HV device without lockout
  causes an arc flash.
- The **clamp meter** shows the current, the breaker rating and the transformer load.

## MV switchgear and remote control

- **Modular MV cells**, air insulated (2 blocks high), with a mimic diagram, VPIS voltage presence lamps, a
  position indicator and an earthing switch. Cells with the same substation number share the busbar.
  - **IM switch**: links the busbar to the feeder of a primary substation or to the busbar of another MV
    substation. Linked substations form a **loop** that can be fed from either end.
  - **QM switch-fuse**: feeds a transformer; a fault on the transformer blows the MV fuses and the striker opens
    the switch.
  - **DM circuit breaker**: feeds a transformer, with an adjustable I> relay (2 to 30 A threshold, 0.2 to 2 s
    delay) and an instantaneous trip on short circuit.
  - **CM metering**: busbar voltage and power drawn by the substation.
- **Interlocks**: no earthing on a closed device, no closing on the earth, padlock. Closing the earthing switch
  on a cable that is still live causes an **earth fault**: the primary substation feeder trips.
- **Remote control desk**: like a grid control room, it opens and closes the primary substations and the
  remote-controlled IM switches from afar, with a confirmation, alarms and a timestamped log. A **recloser**
  tries once 15 s after a trip on fault, then trips for good if the fault is still there. A device padlocked on
  site refuses any remote operation. A primary substation in an unloaded chunk keeps feeding the grid and can
  still be operated remotely.

## HV primary substation, hospital backup power and big loads

- **HV primary substation 63 kV / 20 kV**, life-size: 63 kV disconnector (cannot break current, locked while
  the breaker is closed), 63 kV circuit breaker (trips at 120 % for 10 s), 63 / 20 kV 36 MVA transformer whose
  town load follows the time of day, on-load tap changer (17 taps of 1.5 %, AUTO holds the set point within
  ±1 %), 20 kV busbar with U, I, P, Q and power factor, and a 3 × 3 Mvar capacitor bank (AUTO keeps tan φ ≤ 0.4).
- **Diesel generating set** 100 / 250 / 500 kVA, the backup of the transformer with the same number: cranks
  with black smoke, ready to take load in about 7 s, cools down off load for 30 s before stopping, burns fuel
  according to its load, counts its running hours. Trips on overload (5 s at 120 %), short circuit, empty
  tank or emergency stop (Shift + right-click).
- **Automatic transfer switch** I · 0 · II: after 1 s without the Normal supply it starts the set and switches
  the boards of its transformer over to it once the set is ready, then goes back to the Normal 10 s after
  the Normal has stayed stable. Shift + right-click runs a test (simulated power cut); MANU to move the
  handle yourself.
- **UPS** on-line double conversion 10 to 200 kVA on a board: holds the board on its battery with no
  break while the set starts (10 min at full load), beeps on battery, recharges on mains.
- **Big hospital loads**, three-phase 400 V, in the **HOSPITAL EQUIPMENT** group of the catalogue: air-cooled
  chiller 100 kVA, air handling unit 25 kVA, MRI 1.5 tesla 80 kVA, CT scanner 60 kVA, steam steriliser 45 kVA,
  combi oven 40 kVA, bed lift 18 kVA and three IT racks (below). Placed, each one is wired direct on the nearest
  board and runs as soon as its breaker is closed (it can also run from a PLC output). It fills its real
  footprint, up to 3 × 2 blocks, and its screen shows running (kVA, amps per phase), stopped or no voltage.
- **IT racks with real servers**: server rack 8 kVA, storage rack 5 kVA (disk arrays, tape library) and
  network rack 3 kVA (core switches, firewalls, patch panels), each with its own equipment and activity
  LEDs. When the power comes, the servers boot for 24 s with their fans at full speed. Their load then
  follows their activity: busy by day, quiet at night, while the storage runs its backups. Shift +
  right-click shuts them down cleanly in 10 s. A power cut stops them hard: they check their disks on the
  next start (40 s). Put them behind a UPS.
- **Status screens on the devices**: the substation, the backup power, the big loads and the motors show
  their state on a flat screen fixed on their front, not on a text floating above them. Devices placed
  with an older version get their screen when their chunk loads.
- **Network numbers stay unique**: the pack keeps a registry of the numbers in use (boards, PLCs, transformers,
  primary substations), so a new device never takes a number used by an installation in unloaded chunks.
  `/function elec:reg/liste` lists them; `/function elec:reg/raz` rebuilds the list from the loaded devices.

## Industrial power

- **Motor starters**: a starter is wired to a PLC output Q, and the motor to the same output; the starter
  drives and protects it.
  - **Direct-on-line starter**: motor circuit breaker (adjustable thermal Ir + magnetic 13 × Ir, handle that
    can be padlocked) or contactor + thermal overload relay. 6 × In for 1 s at start-up.
  - **Star-delta starter**: KM1 line, KM2 star, KM3 delta and an overload relay. About 2 × In in star,
    a 2 to 8 s timer before switching to delta.
  - **Soft starter**: 2, 5 or 10 s ramp limited to 3 × In, then a bypass contactor.
  - **Variable speed drive**: 10 to 60 Hz, 1 to 10 s ramps, no inrush current, speed and current on its screen.
  - Run (13-14) and fault (97-98) contacts to wire to PLC inputs.
- **Without a PLC**: in the diagram, wire a lamp, a heater, a motor, a conveyor or a starter to a board (or use
  the screwdriver's **⚡ Direct** button): it runs as soon as the board's breaker is closed. A device placed far
  from any PLC is wired direct by default.
- **Locked rotor**: put a block in front of the motor shaft and it draws 6 × In. An overload relay set to In
  cuts it within seconds; with Ir set too high, the winding burns out after 15 s.
- **Distribution cabinet**: a main breaker Q0 and four feeders D1 to D4, each with its own rating (2 to 63 A),
  curve (B, C or D) and label (lighting, sockets, motors, heating…). With the screwdriver, each device picks its
  feeder. An overload only cuts its own feeder: that is selectivity. The cabinet screen and the clamp meter
  show the current of each feeder.

## Sound effects

Every device and every tool has its own sounds, synthesised for the pack and subtitled in English and French:
breakers and contactors clicking, transformers humming, motors starting and running at their speed, a jammed
motor groaning, the drive whining, the soft starter buzzing, the insulation monitor alarm, arc flashes, and more.

## The hardware

<img src="docs/en/gallery.png" alt="Every device and tool of the pack, rendered from the 3D models">

Every device is a real 3D model from the resource pack, with its own animated parts: buttons that press in,
the breaker lever, pilot lights and light fittings that light up, a spinning motor coupling, a conveyor that
carries entities. The redstone input and output modules connect the PLC to vanilla doors, pistons and lamps.

## Safety and lockout

| Voltage | Devices | Risk |
|---|---|---|
| **SELV 24 V** | buttons, sensors, pilot lights, modules | none |
| **LV 230 / 400 V** | PLC, light fitting, motor, conveyor, board, cabinet, starters | electric shock when removed while live, the RCD trips |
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
resource-pack-sha1=e637f971ba3ef602896c76e78024da6abb2ad969
require-resource-pack=true
```

The SHA-1 matches the current resource pack in `dist/`; `./build.sh` prints it on every build.
Players without operator rights can use everything: the menus go through `/trigger`.

## Quick start

1. Place the **distribution board** on a wall, then the **PLC**: the installation diagram opens, click the
   **⚡** button of the board that feeds the PLC (or close the diagram to keep the proposed wiring).
2. Place a green push button, a red push button and pilot lights: the diagram opens, click **⚡** on the PLC,
   then the terminal (I1 to I16 or Q1 to Q16). Faster: right-click the PLC with the Diagram tool and click
   **+** on each device (first free terminal). To rewire later: the Diagram tool, then **⚡ Wire**.
3. Right-click the board to switch the breaker to I: the PLC powers up.
4. Place the **PC** and right-click it: AutoLadder opens. Load an example or draw your program,
   transfer it to the PLC, then switch to RUN.
5. For a motor: place a starter, wire it to an output Q, wire the motor to the same output, and set Ir to 3.3 A
   with the screwdriver (then right-click the direct-on-line starter to close it).
6. For the full grid, place the primary substation, then the transformer, then the boards: each device links
   to the nearest upstream device. With the Diagram tool you can change that link; with the screwdriver, the
   board rating and the transformer rating. A board with no transformer within 64 blocks is fed directly.

Left-click a device to remove it: you get the item back.

## Building from source

The whole pack is generated by Python scripts, from the functions to the textures:

```bash
pip install pillow numpy
./build.sh            # builds build/, then dist/*.zip, and prints the resource pack SHA-1
./build.sh --check    # + checks every command against the official 26.3 and 26.4 Brigadier trees,
                      #   and simulates the ladder engine, the protection and the diagram, in French and English
./build.sh --docs     # + renders the images of this README (docs/en, docs/fr)
```

| File | Role |
|---|---|
| `src/geom.py` | device types, 3D models, animated parts |
| `src/gen_dp.py` | datapack generator: ladder engine, devices, tools |
| `src/ui_zelio.py`, `src/ui_canvas.py` | AutoLadder software: palettes, drawn diagram |
| `src/grid.py`, `src/prot.py` | three-phase HV / MV / LV grid, protection, short circuits, earthing systems |
| `src/indus.py` | motor starters, drive, cabinet |
| `src/sfx.py`, `src/gen_sounds.py` | sound effects: list of the sounds, synthesis of the OGG files |
| `src/lang.py`, `src/i18n.py`, `src/lang_en.py` | language choice, English side of the datapack, translations |
| `src/glyphs.py` | graphic font of the software (ladder symbols, icons) |
| `src/gen_rp.py` | resource pack: models and textures |
| `src/validate.py` | offline command validation (data from [misode/mcmeta](https://github.com/misode/mcmeta)) |
| `src/td.py` | MLVS → sub-distribution boards, selectivity |
| `src/sch.py` | installation diagram: octopus view, full list, wiring, terminals, names |
| `src/sim.py`, `src/sim_grid.py`, `src/sim_sch.py` | small mcfunction interpreter: ladder, protection and diagram tests |
| `src/presentation.py` | README images, rendered from the models |

The in-game texts are written in French in the generators and translated in `src/lang_en.py`. Internal ids
(functions, tags, scores) keep their French names so that existing worlds keep working.
The zips are reproducible: the same sources always give the same SHA-1.

## Compatibility

- Minecraft Java **26.3** and **26.4** (data pack formats 121 to 129, resource pack formats 97.1 to 104)
- Vanilla (single player and server), Paper, Purpur
