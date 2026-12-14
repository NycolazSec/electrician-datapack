# -*- coding: utf-8 -*-
"""Ratings of the protective devices and short-circuit data, shared by prot.py (datapack) and sim_grid.py (tests).
Currents in A, impedances in µOhm."""
import math

CAL_COF = [10, 16, 20, 25, 32, 40, 50, 63, 80, 100, 125]
CURVES = [("B", 5, "Courbe B : magnétique 3 à 5 In (grandes longueurs de câble)"),
          ("C", 10, "Courbe C : magnétique 5 à 10 In (usage général)"),
          ("D", 20, "Courbe D : magnétique 10 à 20 In (moteurs, transformateurs)")]
ICU_COF = [3000, 4500, 6000, 10000, 15000, 25000]
CAL_TG = [100, 160, 250, 400, 630]
IR_TG = [70, 80, 90, 100]
ICU_TG = [25000, 36000, 50000, 70000, 100000]
DDR = [30, 300, 0]
KVA = [25, 50, 100, 160, 250, 400, 630, 1000, 1600, 2500]
SLT = ["TN-C", "TN-S", "TT", "IT"]                  # codes 1 to 4
SECTION = {10: 1.5, 16: 2.5, 20: 2.5, 25: 4, 32: 6, 40: 10, 50: 10, 63: 16, 80: 25, 100: 35, 125: 50,
           160: 70, 250: 120, 400: 240, 630: 480}  # mm2 (630 A: two 240 mm2 cables per phase)
RHO = 22500                                        # µOhm.mm2/m
ZC = {a: round(RHO / s) for a, s in SECTION.items()}


def ics_of(icn):
    """Service breaking capacity of a modular breaker (IEC 60898-1)."""
    if icn <= 6000:
        return icn
    if icn <= 10000:
        return max(6000, icn * 3 // 4)
    return max(7500, icn // 2)


def icc_tr(kva):
    ucc = 0.04 if kva <= 630 else 0.06
    return round(kva * 1000 / (math.sqrt(3) * 400) / ucc)


ZTR = {k: round(230e6 / icc_tr(k)) for k in KVA}
Z_PUBLIC = 230_000_000 // 3000
ID_TT = 5750           # mA: 230 V / (RA 30 Ohm + RB 10 Ohm)
ID_IT1 = 10            # mA: capacitive current of a first fault in IT
KTXT = {3000: "3", 4500: "4,5", 6000: "6", 10000: "10", 15000: "15", 25000: "25",
        36000: "36", 50000: "50", 70000: "70", 100000: "100"}
