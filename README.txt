ÉLECTRICIEN RÉALISTE (Realistic Electrician) – Minecraft Java 26.3 / 26.4
=========================================================================

INSTALLATION
1. ElectricienRealiste_DP.zip  -> folder  saves/<your world>/datapacks/
2. ElectricienRealiste_RP.zip  -> folder  resourcepacks/  then enable it (Options > Resource Packs)
3. In the world (cheats on): /reload

LANGUAGE
The pack is available in English and French, for the whole server:
    /function elec:lang/en      /function elec:lang/fr
or Esc → "⚡ Électricien Réaliste" → English / Français (operators).
A new world starts in English; a world that already had the pack stays in French.

COMMAND BLOCK
"Impulse" command block + button, command:
    function elec:kit
(or the catalogue in Creative mode: Esc → "⚡ Électricien Réaliste" → Catalogue)

QUICK START
1. Place the distribution BOARD on a wall, then the PLC: the installation diagram opens,
   click "⚡" on the board that feeds it (or keep the proposed wiring).
2. Place a green PB, a red PB, pilot lights...: the diagram opens. Click "⚡" on the PLC, then
   the terminal (I1..I16 or Q1..Q16). Faster: Diagram tool on the PLC, "+" on each device.
   Later: Diagram tool, "⚡ Wire".
3. Right-click the board: breaker on I -> the PLC powers up (PWR / RUN LEDs).
4. Place the PC and right-click it: AutoLadder software (drawn, clickable diagram).
   Click a cell of the diagram -> symbol palette (contacts I1, i1, Q1...,
   coils ( ), (S), (R), (T), TT, CC). Toolbar: transfer PC -> PLC, read PLC -> PC,
   RUN, STOP, target PLC, examples, help, clear. At the bottom: input / output lights.
   Online (same program as the running PLC): conducting contacts and active coils in green.
   The screen above the PC shows the same diagram for monitoring.

NOTATION (Zelio)
   I1 NO contact · i1 NC contact · Q outputs · M bits · T timers · C counters
   ↳ row under a rung = contacts in parallel (OR), linked automatically.

INSTALLATION DIAGRAM
   Diagram tool (right-click a device), or Esc -> "⚡ Électricien Réaliste" -> Diagram.
   Octopus tab: the device in the centre in a card (icon, name, state, load gauge), the breadcrumb
   of its supply above, below it its tentacles (everything it feeds or controls). Click a tentacle
   to centre on it, "▲" goes up to its supply, "⌂" shows the sources and the public boards.
   "+" buttons: the 8 nearest devices it can feed or control, wired in one click (an input / output
   takes the first free terminal of the PLC).
   List tab: single-line diagram of the whole installation, one line per device, with its state
   (live, open, tripped, locked out...) and its current; the selected device highlighted.
   "⚡ Wire" then a "⚡" button (present supply ticked ✔) or click in the diagram what feeds or
   controls it: board -> MLVS / board / transformer / public network, PLC -> board (its PC and its
   inputs / outputs follow), PB / light -> PLC then terminal I1..I16 / Q1..Q16, load -> PLC output
   or a board (direct), transformer -> primary substation or MV network.
   Loops and more than 3 boards in cascade are refused. Placing a device opens the diagram, ready
   to wire.
   Names (24 characters): shown in the diagram, on the label and on the board screen. Operators type
   it in the diagram; any player: name tag renamed in an anvil, right-click the device with it.
   A device item renamed in an anvil keeps its name when placed.
   16 networks (boards / PLCs) and 16 inputs + 16 outputs per PLC.

HV / MV / LV GRID
   Primary substation 63/20 kV -> MV/LV transformer 20 kV/400 V -> boards -> PLCs and loads.
   Diagram tool: upstream of each device. Screwdriver: number of the PLC / transformer, board rating
   (10 to 125 A, curve B/C/D, Icu 3 to 25 kA, RCD 30/300 mA), transformer rating (25 to 2500 kVA)
   and earthing system (TT, TN-S, TN-C, IT). Older boards stay on "Direct".
   MLVS (main LV switchboard): 100 to 630 A, Ir 0.7 to 1 In, Icu 25 to 100 kA.
   MLVS -> boards: in the diagram, wire the board to the MLVS (or to another board)
   (a board placed near an MLVS is fed by it). The MLVS carries the load of its boards; an overload
   on a board trips that board only. A board does not need a PLC: it feeds its own network.
   Each board shows its short-circuit current Icc: Icc > Icu -> the breaker blows up and the
   upstream breaker trips; Icc > Ics -> it trips but must be replaced.
   TT: only the RCD clears an insulation fault. TN-S: the magnetic release clears it (short cable).
   TN-C: RCD inoperative. IT: the insulation monitoring device (IMD) alarms on the 1st fault,
   the 2nd fault trips.
   Overload -> thermal trip within a few seconds; short circuit or water on a live
   device -> instant magnetic trip; overloaded transformer -> main LV breaker
   (everything downstream is cut). Shift + right-click a board = RCD test.
   Three-phase 400 V (L1 L2 L3 N PE): motors, conveyor, EV charger on 3 phases; lights, heaters,
   PLCs on one phase each. The breaker sees the most loaded phase.
   Clamp meter: I1 I2 I3 and IN, rating, transformer load.
   Loads: 2 kW heater (Q output), 22 kW EV charger (right-click).

MOTOR STARTERS AND CABINET (400 V)
   Wire a starter to a PLC output Q, and the motor to the same output: the starter drives it.
   Direct-on-line (motor CB or contactor + overload relay): 6 x In for 1 s.
   Star-delta: about 2 x In in star, then delta (2 to 8 s). Soft starter: 3 x In ramp (2 to 10 s).
   Variable speed drive: 10 to 60 Hz, ramps 1 to 10 s, no inrush.
   Screwdriver: Ir = motor nameplate current (3.3 A; belt 1.9 A), run / fault contacts -> PLC inputs.
   Locked rotor (block against the motor shaft): 6 x In; the overload relay must trip before
   the winding burns (15 s).
   Distribution cabinet: main breaker Q0 + feeders D1 to D4 (2 to 63 A, curve B/C/D, label).
   Screwdriver on a device: choose its feeder. An overload only cuts its feeder (selectivity).
   Right-click a handle: I / O of that breaker.

WITHOUT A PLC
   Diagram: select the lamp, heater, motor, conveyor or starter, "⚡ Wire", then click a board (or the
   screwdriver's "⚡ Direct" button): wired straight to the board's network; it runs as soon as the
   breaker is closed. A device placed far from any PLC is wired direct by
   default.

MV SWITCHGEAR AND REMOTE CONTROL
   Same substation No. = same busbar. IM: cable to a primary substation or another MV substation (loop).
   QM: switch-fuse -> transformer. DM: breaker + I> relay (2 to 30 A, 0.2 to 2 s) -> transformer.
   CM: metering. Right-click: I / O. Shift + right-click: earthing switch (interlocked while the device is closed).
   Earth closed on a live cable = fault: the primary substation trips.
   Remote control desk (right-click): open / close the primary substations and the remote-controlled IM
   switches from afar, with a confirmation, alarms and a log. Recloser: one attempt after 15 s. Padlock = no
   remote operation.

SOUND EFFECTS
   Every device and tool has its own subtitled sounds (resource pack).

SAFETY (like in real life)
- 24 V⎓ (buttons, sensors, pilot lights): harmless.
- 230 / 400 V (PLC, light fitting, motor, conveyor, starters, closed board or cabinet): removing a device while live = electric shock
  + the 30 mA RCD trips.
- Lockout: breaker on O, padlock on the board, voltage tester, then removal.
- MV / HV: LV gloves do not protect you. Open the device, padlock, HV voltage tester, then work.
  Or insulating gloves held in the off hand.

LEFT-CLICK on a device = removal (you get the item back).
