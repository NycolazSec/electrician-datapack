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
1. Place the distribution BOARD on a wall, then the PLC (it takes number 1).
2. Place a green PB, a red PB, pilot lights...: a wiring palette opens.
   Click the terminal (I1..I8 or Q1..Q8). Later: right-click with the screwdriver.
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

HV / MV / LV GRID
   Primary substation 63/20 kV -> MV/LV transformer 20 kV/400 V -> boards -> PLCs and loads.
   Screwdriver: number of each device + upstream device (PS No., TR No.), board rating
   (10 to 125 A, curve B/C/D, Icu 3 to 25 kA, RCD 30/300 mA), transformer rating (25 to 2500 kVA)
   and earthing system (TT, TN-S, TN-C, IT). Older boards stay on "Direct".
   MLVS (main LV switchboard): 100 to 630 A, Ir 0.7 to 1 In, Icu 25 to 100 kA.
   Each board shows its short-circuit current Icc: Icc > Icu -> the breaker blows up and the
   upstream breaker trips; Icc > Ics -> it trips but must be replaced.
   TT: only the RCD clears an insulation fault. TN-S: the magnetic release clears it (short cable).
   TN-C: RCD inoperative. IT: the insulation monitoring device (IMD) alarms on the 1st fault,
   the 2nd fault trips.
   Overload -> thermal trip within a few seconds; short circuit or water on a live
   device -> instant magnetic trip; overloaded transformer -> main LV breaker
   (everything downstream is cut). Shift + right-click a board = RCD test.
   Clamp meter: current, rating, transformer load.
   Loads: 2 kW heater (Q output), 7.4 kW EV charger (right-click).

SAFETY (like in real life)
- 24 V⎓ (buttons, sensors, pilot lights): harmless.
- 230 / 400 V (PLC, light fitting, motor, conveyor, closed board): removing a device while live = electric shock
  + the 30 mA RCD trips.
- Lockout: breaker on O, padlock on the board, voltage tester, then removal.
- MV / HV: LV gloves do not protect you. Open the device, padlock, HV voltage tester, then work.
  Or insulating gloves held in the off hand.

LEFT-CLICK on a device = removal (you get the item back).
