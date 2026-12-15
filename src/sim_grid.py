"""Grid simulation: protections of the boards (thermal, magnetic, RCD, breaking capacity) and earthing systems,
run on the generated functions by the mini interpreter of sim.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import VM, Ent
import ratings as P

vm = VM()
for c in (2, 4, 8, 10, 20, 40, 90, 100, 230, 360, 1000, 10000, 100000):
    vm.ss(f"#{c}", "elec", c, None)
vm.run_function("elec:grid/init", None)
fails = 0


def check(c, m):
    global fails
    print(("  OK  " if c else "  FAIL  ") + m)
    fails += 0 if c else 1


uid = [0]


def mk(tags, data, pos=(0, 64, 0), **sc):
    e = Ent(dict(data))
    e.nbt["Tags"] = ["elec.comp"] + tags
    e.nbt["Pos"] = [pos[0] + 0.5, float(pos[1]), pos[2] + 0.5]
    uid[0] += 1
    for k, v in dict(uid=uid[0], lock=0, cause=0, heat=0, st=1, **sc).items():
        vm.ss("@s", f"elec.{k}", v, e)
    vm.ents.append(e)
    return e


def S(e, o):
    return vm.gs("@s", f"elec.{o}", e)


def source(net=1):
    return mk(["elec.source"], {"net": net}, net=net)


def transfo(kva=400, slt=3, net=1, pos=(0, 64, 0)):
    t = mk(["elec.transfo"], {"net": net, "src": 1, "kva": kva, "slt": slt}, pos, net=net, src=1, kva=kva, slt=slt)
    vm.run_function("elec:grid/tr_z", t)
    return t


def board(net=1, tr=1, cal=16, crb=2, icu=6000, ddr=30, pos=(17, 64, 0), tgbt=False, ir=100):
    tags = ["elec.cof", "elec.tgbt" if tgbt else "elec.coffret"]
    d = {"net": net, "tr": tr, "cal": cal, "crb": crb, "icu": icu, "ddr": ddr, "ir": ir, "v": 2}
    b = mk(tags, d, pos, net=net, tr=tr, cal=cal, crb=crb, icu=icu, ddr=ddr, ir=ir)
    vm.run_function("elec:grid/migrate", b)
    return b


def device(net=1, pos=(17, 64, 5), tag="elec.lampe"):
    return mk([tag, "elec.v230"], {"net": net, "ch": 0, "c1": 1}, pos, net=net, flt=0)


def ents(tag):
    return [e for e in vm.ents if tag in e.nbt["Tags"]]


def tick(loads=None):
    loads = loads or {}
    vm.run_function("elec:bus/reset", None)
    for s in ents("elec.source"):
        if S(s, "st") == 1:
            vm.run_function("elec:grid/src_pub", s, s.nbt["data"])
    for t in ents("elec.transfo"):
        vm.run_function("elec:grid/tr_pub", t)
    for c in ents("elec.cof"):
        vm.run_function("elec:grid/cof_pub", c)
    for N, w in loads.items():
        if vm.gs(f"n{N}", "elec.pw", None) == 1:
            vm.ss(f"n{N}", "elec.load", w, None)
    for c in ents("elec.cof"):
        vm.run_function("elec:grid/cof_prot", c)
    for t in ents("elec.transfo"):
        vm.run_function("elec:grid/tr_prot", t)


def slow():
    """grid/slow without the water test: the tests set elec.flt themselves."""
    vm.run_function("elec:flt/reset", None)
    for c in ents("elec.cpi"):
        vm.run_function("elec:cpi/pub", c, c.nbt["data"])
    for d in vm.ents:
        if S(d, "flt") == 1:
            fn_ = "elec:flt/it_cnt_b" if "elec.cof" in d.nbt["Tags"] else "elec:flt/it_cnt"
            vm.run_function(fn_, d, d.nbt["data"])
    for d in vm.ents:
        if S(d, "flt") == 1:
            vm.run_function("elec:flt/dev", d)
    for c in ents("elec.cof"):
        vm.run_function("elec:cof/vis", c)
    for c in ents("elec.cpi"):
        vm.run_function("elec:cpi/vis", c)


clock = [0]


def run(n, loads=None):
    for _ in range(n):
        i = clock[0]; clock[0] += 1
        vm.ss("#m10", "elec", i % 10, None)
        vm.ss("#m40", "elec", i % 40, None)
        tick(loads)
        if i % 10 == 5:
            slow()


def reset():
    vm.ents.clear()


def screen():
    from sim import render_plain
    return render_plain(vm.storage["elec:scr"]["st"])


# ------------------------------------------------------------------ chain and loads
print("Chain substation -> transformer -> board")
src = source()
tr = transfo(kva=25)
cof = board(pos=(10, 64, 0))
tick()
check(vm.gs("n1", "elec.pw", None) == 1, "LV network No. 1 energised")
vm.ss("@s", "elec.st", 0, src)
tick()
check(vm.gs("n1", "elec.pw", None) == 0, "MV feeder open -> board without voltage")
vm.ss("@s", "elec.st", 1, src)
print("16 A board overload (2 kW heater + 7.4 kW charger)")
n = 0
while S(cof, "st") == 1 and n < 400:
    tick({1: 9360}); n += 1
check(S(cof, "st") == 2 and S(cof, "cause") == 2, f"thermal trip after {n} ticks ({n / 20:.1f} s), I = {S(cof, 'amp') / 10} A")
print("Overcurrent above the magnetic threshold (C curve: 10 In)")
vm.ss("@s", "elec.st", 1, cof); vm.ss("@s", "elec.heat", 0, cof)
tick({1: 40000})
check(S(cof, "st") == 2 and S(cof, "cause") == 3, f"instant magnetic trip (Im = {S(cof, 'im')} A)")
print("Normal load 1.5 kW on 16 A")
vm.ss("@s", "elec.st", 1, cof)
run(400, {1: 1500})
check(S(cof, "st") == 1, f"no trip ({S(cof, 'pct')} %)")
print("25 kVA transformer overload (4 boards of 40 A loaded at 7.4 kW)")
reset()
src = source(); tr = transfo(kva=25)
cofs = [board(net=i, cal=40, pos=(5 + i, 64, 0)) for i in range(1, 5)]
n = 0
while S(tr, "st") == 1 and n < 4000:
    tick({i: 7360 for i in range(1, 5)}); n += 1
check(S(tr, "st") == 2 and S(tr, "cause") == 2, f"main LV trip after {n / 20:.0f} s (load {S(tr, 'pct')} %)")
tick({i: 7360 for i in range(1, 5)})
check(all(vm.gs(f"n{i}", "elec.pw", None) == 0 for i in range(1, 5)), "every downstream board de-energised")

print("Curves: motor inrush (9 kW for 1 s) on a 10 A breaker")
for c, letter in ((1, "B"), (2, "C")):
    reset(); source(); transfo(kva=100)
    b = board(cal=10, crb=c)
    tick({1: 9000})
    check(S(b, "st") == 1, f"curve {letter}: Im = {S(b, 'im')} A > 39 A, no magnetic trip")
reset(); source(); transfo(kva=100)
b = board(cal=10, crb=1)
tick({1: 12000})
check(S(b, "st") == 2 and S(b, "cause") == 3, f"curve B: 52 A >= Im = {S(b, 'im')} A, magnetic trip (C would hold: Im 100 A)")

# ------------------------------------------------------------------ short-circuit current and breaking capacity
print("Transformer placed with 1.0.x, in a chunk that was not loaded when the pack was updated")
reset(); source()
old = mk(["elec.transfo"], {"net": 1, "src": 1, "kva": 400}, (0, 64, 0), net=1, src=1, kva=400)
tick()
check(old.nbt["data"].get("slt") == 3 and S(old, "slt") == 3 and S(old, "ztr") == P.ZTR[400] and vm.gs("t1", "elec.ztr", None) == P.ZTR[400],
      f"migrated on its first tick: TT, Ztr = {S(old, 'ztr')} µΩ")

print("Prospective short-circuit current")
reset(); source()
tr = transfo(kva=400)
check(S(tr, "icc") == P.icc_tr(400), f"400 kVA transformer: Icc = {S(tr, 'icc')} A at its terminals")
b = board(cal=16, pos=(17, 64, 0))
exp = 230_000_000 // (P.ZTR[400] + P.ZC[16] * 20)
check(S(b, "len") == 20 and S(b, "icc") == exp, f"16 A board 20 m away (2.5 mm²): Icc = {S(b, 'icc')} A (expected {exp})")
b2 = board(net=2, cal=63, icu=6000, pos=(2, 64, 0))
vm.run_function("elec:cof/vis", b2)
txt = screen()
check(S(b2, "icc") > 6000 and "> Icu 6 kA ✖" in txt, f"63 A board 5 m away: Icc = {S(b2, 'icc')} A > Icu 6 kA shown in red")
b3 = board(net=3, tr=0, cal=32, icu=3000, pos=(40, 64, 0))
check(S(b3, "icc") == 3000 and S(b3, "slt") == 3, "board on the public network: Icc 3 kA, TT")

print("Bolted fault in a board (water): breaking capacity")
for icu, L, what in ((6000, 5, "Icu exceeded"), (10000, 7, "between Ics and Icu"), (25000, 5, "below Ics")):
    reset(); source(); tr = transfo(kva=400)
    b = board(cal=63, icu=icu, pos=(L - 3, 64, 0))
    vm.ss("@s", "elec.flt", 1, b)
    run(12)
    icc = S(b, "icc")
    if what == "Icu exceeded":
        check(S(b, "st") == 3 and S(b, "cause") == 5 and S(tr, "st") == 2,
              f"Icc {icc} A > Icu {icu} A: breaker destroyed, main LV breaker of the transformer trips")
    elif what == "between Ics and Icu":
        check(S(b, "st") == 3 and S(b, "cause") == 6 and S(tr, "st") == 1,
              f"Ics {S(b, 'ics')} A < Icc {icc} A <= Icu {icu} A: cleared, breaker to replace")
    else:
        check(S(b, "st") == 2 and S(b, "cause") == 3 and S(tr, "st") == 1, f"Icc {icc} A <= Ics {S(b, 'ics')} A: normal trip")

# ------------------------------------------------------------------ earthing systems
print("TT: insulation fault (wet light fitting)")
reset(); source(); transfo(kva=160, slt=3)
b = board(cal=16, ddr=30)
lamp = device()
vm.ss("@s", "elec.flt", 1, lamp)
run(12)
check(S(b, "st") == 2 and S(b, "cause") == 1, "30 mA RCD trips on a ~6 A fault current")
reset(); source(); transfo(kva=160, slt=3)
b = board(cal=16, ddr=0)
lamp = device()
vm.ss("@s", "elec.flt", 1, lamp)
run(200)
vm.run_function("elec:flt/touch_chk", lamp, lamp.nbt["data"])
check(S(b, "st") == 1 and S(b, "uc") == 1 and vm.gs("#uc", "elec", None) == 1,
      "without an RCD the fault stays: no trip, exposed parts live (indirect contact)")

print("TN-S: the fault is a short circuit cleared by the magnetic release")
reset(); source(); transfo(kva=400, slt=2)
b = board(cal=16, ddr=0)
lamp = device(pos=(17, 64, 5))
vm.ss("@s", "elec.flt", 1, lamp)
run(12)
check(S(b, "st") == 2 and S(b, "cause") == 7, f"Id = {S(b, 'ib')} A >= Im = {S(b, 'im')} A: magnetic trip")
reset(); source(); transfo(kva=400, slt=2)
b = board(cal=16, ddr=0)
lamp = device(pos=(17, 64, 60))
vm.ss("@s", "elec.flt", 1, lamp)
n = 0
while S(b, "st") == 1 and n < 400:
    run(1); n += 1
check(S(b, "st") == 2 and S(b, "cause") == 8,
      f"device 60 m away: Id = {S(b, 'ib')} A < Im = {S(b, 'im')} A, delayed thermal trip after {n} ticks")
reset(); source(); transfo(kva=400, slt=2)
b = board(cal=16, ddr=30)
lamp = device(pos=(17, 64, 60))
vm.ss("@s", "elec.flt", 1, lamp)
run(12)
check(S(b, "st") == 2 and S(b, "cause") == 1, "same fault with a 30 mA RCD: the RCD clears it at once")
print("TN-C: the RCD cannot work (PEN)")
reset(); source(); transfo(kva=400, slt=1)
b = board(cal=16, ddr=30)
lamp = device(pos=(17, 64, 60))
vm.ss("@s", "elec.flt", 1, lamp)
n = 0
while S(b, "st") == 1 and n < 400:
    run(1); n += 1
check(S(b, "st") == 2 and S(b, "cause") == 8, "far fault in TN-C with a 30 mA RCD: only the delayed thermal trip")
vm.run_function("elec:cof/vis", b)
txt = screen()
check("DDR inopérant" in txt or "RCD inoperative" in txt, "screen: RCD inoperative in TN-C")
check("TN-C interdit" in txt or "TN-C not allowed" in txt, "screen: TN-C not allowed below 10 mm² (16 A board)")

print("IT: first fault reported by the insulation monitor, second fault trips")
reset(); source(); tr = transfo(kva=400, slt=4)
b1 = board(net=1, cal=16, ddr=30, pos=(17, 64, 0))
b2 = board(net=2, cal=16, ddr=30, pos=(17, 64, 8))
cpi = mk(["elec.cpi"], {"net": 1, "tr": 1}, (2, 64, 0), tr=1, sig=0)
lamp1 = device(net=1, pos=(17, 64, 4))
lamp2 = device(net=2, pos=(17, 64, 12))
vm.ss("@s", "elec.flt", 1, lamp1)
run(200)
check(S(b1, "st") == 1 and S(b2, "st") == 1, "first fault: no trip, service continues")
check(S(cpi, "sig") == 1 and vm.gs("t1", "elec.nflt", None) == 1, "the insulation monitor raises its alarm")
check(S(b1, "uc") == 0, "no dangerous touch voltage on the first fault")
vm.ss("@s", "elec.flt", 1, lamp2)
run(12)
check(S(b1, "st") == 2 and S(b1, "cause") == 9 and S(b2, "st") == 2,
      f"second fault on another network: double fault Id = {S(b1, 'ib')} A, both breakers trip")

print("IT: water in a board")
reset(); source(); tr = transfo(kva=400, slt=4)
b1 = board(net=1, cal=16, ddr=30, pos=(17, 64, 0))
cpi = mk(["elec.cpi"], {"net": 1, "tr": 1}, (2, 64, 0), tr=1, sig=0)
vm.ss("@s", "elec.flt", 1, b1)
run(200)
check(S(b1, "st") == 1 and S(cpi, "sig") == 1 and vm.gs("t1", "elec.nflt", None) == 1,
      "1st fault: no trip, the insulation monitor raises its alarm")
lamp = device(net=1, pos=(17, 64, 6))
vm.ss("@s", "elec.flt", 1, lamp)
run(12)
check(S(b1, "st") == 2 and S(b1, "cause") == 9, f"2nd fault on a device: double fault Id = {S(b1, 'ib')} A, the board trips")

print("Direct contact (removing a live device by hand)")
for slt, ddr, trips, what in ((3, 30, True, "TT + 30 mA"), (3, 300, False, "TT + 300 mA"), (1, 30, False, "TN-C + 30 mA")):
    reset(); source(); transfo(kva=160, slt=slt)
    b = board(cal=16, ddr=ddr)
    lamp = device()
    tick(); vm.run_function("elec:cof/vis", b)
    vm.ss("#volt", "elec", 230, None)
    vm.run_function("elec:comp/shock", lamp)
    check((S(b, "st") == 2) == trips, f"{what}: {'the RCD trips' if trips else 'nothing trips'}")

# ------------------------------------------------------------------ TGBT (moulded-case breaker)
print("TGBT 250 A, Ir = 0.8 In (200 A), three-phase load")
reset(); source(); transfo(kva=400, slt=2)
g = board(cal=250, icu=36000, ddr=0, ir=80, tgbt=True, pos=(4, 64, 0))
run(400, {1: 135000})
check(S(g, "st") == 1, f"135 kW = {S(g, 'amp') / 10} A ({S(g, 'pct')} % of Ir): no trip")
n = 0
while S(g, "st") == 1 and n < 2000:
    run(1, {1: 160000}); n += 1
check(S(g, "st") == 2 and S(g, "cause") == 2, f"160 kW ({S(g, 'pct')} % of Ir): thermal trip after {n / 20:.1f} s")
reset(); source(); tr = transfo(kva=2500)
g = board(cal=630, icu=36000, ddr=0, tgbt=True, pos=(1, 64, 0))
vm.ss("@s", "elec.flt", 1, g)
run(12)
check(S(g, "st") == 3 and S(g, "cause") == 5 and S(tr, "st") == 2,
      f"next to a 2500 kVA transformer: Icc {S(g, 'icc')} A > Icu 36 kA, breaker destroyed")
reset(); source(); tr = transfo(kva=2500)
g = board(cal=630, icu=70000, ddr=0, tgbt=True, pos=(1, 64, 0))
vm.ss("@s", "elec.flt", 1, g)
run(12)
check(S(g, "st") == 2 and S(g, "cause") == 3 and S(tr, "st") == 1, "with Icu 70 kA (Ics = 100 %): normal trip")

# ------------------------------------------------------------------ breaker toggles
print("Breaker toggle: animated only when its position changes")
reset(); source(); transfo()
lev = board()
anims = []
_rf = vm.run_function


def _spy(name, ctx, args=None):
    if name == "elec:cof/handle":
        anims.append(vm.gs("#hs", "elec", None))
    return _rf(name, ctx, args)


vm.run_function = _spy
vm.ss("@s", "elec.hpos", -1, lev)
for _ in range(20):
    vm.run_function("elec:cof/vis", lev)
check(anims == [1], f"toggle set once in the up position (animations: {anims})")
vm.ss("@s", "elec.st", 2, lev); vm.ss("@s", "elec.cause", 2, lev)
for _ in range(20):
    vm.run_function("elec:cof/vis", lev)
check(anims == [1, 0], "overload trip: the toggle drops once and then stays still")
vm.ss("@s", "elec.st", 1, lev); vm.run_function("elec:cof/vis", lev)
vm.ss("@s", "elec.st", 2, lev); vm.ss("@s", "elec.cause", 1, lev); vm.run_function("elec:cof/vis", lev)
check(anims == [1, 0, 1], "RCD trip: the breaker toggle stays up (only the RCD toggle drops)")
vm.run_function = _rf
print("failures:", fails)
