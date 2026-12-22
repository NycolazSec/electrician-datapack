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
    d = {"net": net, "tr": tr, "cal": cal, "crb": crb, "icu": icu, "ddr": ddr, "ir": ir, "v": 3}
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
    vm.run_function("elec:grid/pub_all", None)
    for N, w in loads.items():          # apparent power in VA: int = balanced three-phase, (L1, L2, L3) = per phase
        if vm.gs(f"n{N}", "elec.pw", None) == 1:
            ph = w if isinstance(w, tuple) else (w // 3,) * 3
            vm.ss(f"n{N}", "elec.load", sum(ph), None)
            for k, v in enumerate(ph, 1):
                vm.ss(f"n{N}", f"elec.l{k}", v, None)
    vm.run_function("elec:grid/prot_all", None)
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
print("16 A 4P board: 4.6 kVA spread over the three phases, then all on L1 (two 2 kW heaters + lights)")
run(400, {1: (1540, 1530, 1530)})
check(S(cof, "st") == 1, f"balanced: {S(cof, 'i1') / 10} A per phase, no trip")
n = 0
while S(cof, "st") == 1 and n < 1200:
    tick({1: (4600, 0, 0)}); n += 1
check(S(cof, "st") == 2 and S(cof, "cause") == 2, f"unbalanced: thermal trip after {n} ticks ({n / 20:.1f} s), I L1 = {S(cof, 'amp') / 10} A")
vm.run_function("elec:grid/neutral", cof)
check(vm.gs("#in", "elec", None) == S(cof, "i1"), f"neutral current = L1 current ({vm.gs('#in', 'elec', None) / 10} A) when only L1 is loaded")
for (i1, i2, i3), want in (((200, 100, 0), 173), ((150, 150, 150), 0), ((6300, 0, 3150), 5455)):
    for k, v in zip((1, 2, 3), (i1, i2, i3)):
        vm.ss("@s", f"elec.i{k}", v, cof)
    vm.run_function("elec:grid/neutral", cof)
    check(vm.gs("#in", "elec", None) == want, f"I1 {i1 / 10} A, I2 {i2 / 10} A, I3 {i3 / 10} A -> IN = {vm.gs('#in', 'elec', None) / 10} A (expected {want / 10})")
print("Overcurrent above the magnetic threshold (C curve: 10 In = 160 A per phase)")
vm.ss("@s", "elec.st", 1, cof); vm.ss("@s", "elec.heat", 0, cof)
tick({1: 120000})
check(S(cof, "st") == 2 and S(cof, "cause") == 3, f"instant magnetic trip (Im = {S(cof, 'im')} A)")
print("Normal load 1.5 kW on 16 A")
vm.ss("@s", "elec.st", 1, cof)
run(400, {1: 1500})
check(S(cof, "st") == 1, f"no trip ({S(cof, 'pct')} %)")
print("25 kVA transformer overload (4 boards of 40 A loaded at 7.4 kVA)")
reset()
src = source(); tr = transfo(kva=25)
cofs = [board(net=i, cal=40, pos=(5 + i, 64, 0)) for i in range(1, 5)]
n = 0
while S(tr, "st") == 1 and n < 4000:
    tick({i: 7360 for i in range(1, 5)}); n += 1
check(S(tr, "st") == 2 and S(tr, "cause") == 2, f"main LV trip after {n / 20:.0f} s (load {S(tr, 'pct')} %)")
tick({i: 7360 for i in range(1, 5)})
check(all(vm.gs(f"n{i}", "elec.pw", None) == 0 for i in range(1, 5)), "every downstream board de-energised")

print("Curves: direct-on-line start of a motor (inrush 39 A then 52 A per phase) on a 10 A breaker")
for c, letter in ((1, "B"), (2, "C")):
    reset(); source(); transfo(kva=100)
    b = board(cal=10, crb=c)
    tick({1: 27000})
    check(S(b, "st") == 1, f"curve {letter}: Im = {S(b, 'im')} A > 39 A, no magnetic trip")
reset(); source(); transfo(kva=100)
b = board(cal=10, crb=1)
tick({1: 36000})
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
check(S(g, "st") == 1, f"135 kVA = {S(g, 'amp') / 10} A ({S(g, 'pct')} % of Ir): no trip")
n = 0
while S(g, "st") == 1 and n < 2000:
    run(1, {1: 160000}); n += 1
check(S(g, "st") == 2 and S(g, "cause") == 2, f"160 kVA ({S(g, 'pct')} % of Ir): thermal trip after {n / 20:.1f} s")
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

# ------------------------------------------------------------------ motor starters
for c in (3, 5, 12, 13, 20, 84, 200):
    vm.ss(f"#{c}", "elec", c, None)
vm.ss("#m4", "elec", 1, None)
vm.ss("#m40", "elec", 1, None)
vm.ss("#m10", "elec", 1, None)


def starter(kind, irm=33, prt=1, ys=3, rp=5, hz=50, rv=3, net=1, ch=0):
    return mk(["elec.drv", f"elec.{kind}", "elec.v400"], {"net": net, "ch": ch, "c1": ch + 1}, (20, 64, 0),
              net=net, ch=ch, sig=0, tmr=0, ltm=0, irm=irm, prt=prt, ys=ys, rp=rp, hz=hz, rv=rv, rst=50 // rv, spd=0, spx=0,
              amp=0, amn=0, pct=0, dep=0, fbm=0, fbd=0, last=-1, pwr=0)


def motor(kind="moteur", net=1, ch=0, lk=0):
    return mk(["elec.out", "elec.v400", f"elec.{kind}"], {"net": net, "ch": ch, "c1": ch + 1}, (22, 64, 0),
              net=net, ch=ch, sig=0, lk=lk, dtk=0, dsig=0, dfn=0, spd=0, dep=0)


def drive(d, cmd, n=1):
    """n ticks of the starter d with the PLC output n1q<ch> at cmd; returns the motor current (0.1 A) of each tick."""
    out = []
    for _ in range(n):
        vm.ss(f"n{d.nbt['data']['net']}", "elec.pw", 1, None)
        vm.ss(f"n{d.nbt['data']['net']}q{d.nbt['data']['ch']}", "elec.out", cmd, None)
        vm.ss(f"n{d.nbt['data']['net']}", "elec.fa", 0, None)
        vm.run_function("elec:drv/tick", d)
        out.append(S(d, "amp"))
        if S(d, "st") != 1:
            break
    return out


print("Motor starters: starting current and protection of a 1.5 kW motor (In = 3.3 A)")
reset(); d = starter("dmot"); m = motor()
a = drive(d, 1, 60)
check(max(a) == 198 and a[-1] == 33 and S(m, "dsig") == 1 and S(m, "spd") == 100,
      f"direct start: {max(a) / 10} A (6 × In) for {sum(x > 33 for x in a)} ticks, then {a[-1] / 10} A, motor at full speed")
check(S(d, "st") == 1, f"motor circuit breaker set to Ir = In: no trip (heat {S(d, 'heat')})")
check(S(m, "dfn") == 100, "network side: 100 % of the rated VA once started")
drive(d, 0)
check(S(d, "sig") == 0 and S(m, "dsig") == 0 and S(m, "spd") == 0, "output Q at 0: contactor open, motor stopped")
reset(); d = starter("dmot", irm=10); m = motor()
a = drive(d, 1, 10)
check(S(d, "st") == 2 and S(d, "cause") == 3, f"Ir = 1 A: {a[-1] / 10} A ≥ 13 × Ir at start-up → magnetic trip on the first tick")
reset(); d = starter("dmot", irm=19); m = motor()
a = drive(d, 1, 2000)
check(S(d, "st") == 2 and S(d, "cause") == 1, f"Ir = 1.9 A (conveyor setting) on a 3.3 A motor: thermal trip after {len(a) / 20:.0f} s")
reset(); d = starter("dmot"); m = motor()
drive(d, 1, 60)
vm.ss("@s", "elec.lk", 1, m)
a = drive(d, 1, 400)
check(S(d, "st") == 2 and S(d, "cause") == 2 and len(a) / 20 < 15,
      f"locked rotor (6 × In): the thermal relay trips after {len(a) / 20:.1f} s, before the winding burns (15 s)")
reset(); d = starter("dmot", irm=100); m = motor()
drive(d, 1, 60)
vm.ss("@s", "elec.lk", 1, m)
a = drive(d, 1, 400)
check(S(d, "st") == 1 and S(d, "pct") < 200, f"Ir = 10 A on a 3.3 A motor: locked rotor at {S(d, 'pct')} % of Ir, still running after 20 s → the motor burns")
vm.ss("@s", "elec.sig", 1, m); vm.ss("@s", "elec.st", 1, m); vm.ss("@s", "elec.mth", 0, m)
n = 0
while S(m, "st") != 3 and n < 1000:
    vm.run_function("elec:dev/mot_heat", m); n += 1
check(S(m, "st") == 3 and S(m, "sig") == 0, f"jammed and energised: the winding burns after {n / 20:.0f} s")
vm.ss("@s", "elec.dfn", 600, m); vm.ss("@s", "elec.dtk", 2, m)
vm.ss("#w", "elec", 0, None); vm.run_function("elec:drv/va", m)
check(vm.gs("#w", "elec", None) == 13890, f"power drawn by a driven motor follows its starter: 600 % → {vm.gs('#w', 'elec', None)} VA")
reset(); d = starter("dmot", prt=2); m = motor()
vm.ss("@s", "elec.st", 1, d)
vm.ss("@s", "elec.irm", 10, d)
drive(d, 1, 5)
check(S(d, "st") == 1, "contactor + thermal relay: no magnetic release, even with a very low Ir")

print("Star-delta starter (3 s in star)")
reset(); d = starter("etoile", ys=3); m = motor()
a = drive(d, 1, 120)
star, peak = a[5], max(a[61:70])
check(star == 66 and peak == 99 and a[-1] == 33,
      f"star {star / 10} A (2 × In), delta peak {peak / 10} A (3 × In), then {a[-1] / 10} A; direct start would be 19.8 A")
check(S(d, "st") == 1 and S(m, "spd") == 100, "no trip, full speed in delta")

print("Soft starter (5 s ramp)")
reset(); d = starter("progressif", rp=5); m = motor()
a = drive(d, 1, 50)
check(max(a) == 99 and 40 <= S(m, "spd") <= 55, f"current limited to {max(a) / 10} A (3 × In), speed {S(m, 'spd')} % halfway")
a = drive(d, 1, 80)
check(a[-1] == 33 and S(m, "spd") == 100, f"bypass contactor closed at the end of the ramp: {a[-1] / 10} A, full speed")
reset(); d = starter("progressif", rp=2); m = motor(lk=1)
a = drive(d, 1, 100)
check(S(d, "st") == 2 and S(d, "cause") == 5, f"locked rotor: start too long, soft starter fault after {len(a) / 20:.1f} s")

print("Variable speed drive")
reset(); d = starter("variateur", hz=50, rv=3); m = motor()
drive(d, 1, 30)
mid = S(m, "spd"); fn_mid = S(m, "dfn"); a_mid = S(d, "amp")
drive(d, 1, 60)
check(20 <= mid <= 60 and a_mid == 39, f"acceleration ramp: speed {mid} % after 1.5 s, motor current {a_mid / 10} A (1.2 × In), no inrush")
check(S(m, "spd") == 100 and S(m, "dfn") == 84, f"50 Hz: full speed, network side {S(m, 'dfn')} % of the motor VA (cos φ 0.95)")
reset(); d = starter("variateur", hz=30, rv=1); m = motor()
drive(d, 1, 40)
check(S(m, "spd") == 60 and S(m, "dfn") < 84, f"30 Hz: speed {S(m, 'spd')} %, network side {S(m, 'dfn')} %")
drive(d, 0, 5)
check(0 < S(m, "spd") < 60, f"run command removed: deceleration ramp ({S(m, 'spd')} % after 0.25 s)")
drive(d, 0, 30)
check(S(m, "spd") == 0 and S(m, "dsig") == 0, "then stopped")
reset(); d = starter("variateur"); m = motor(lk=1)
a = drive(d, 1, 100)
check(S(d, "st") == 2 and S(d, "cause") == 4 and max(a) <= 50, f"locked rotor: current limited to {max(a) / 10} A, OLF fault after {len(a) / 20:.0f} s")

# ------------------------------------------------------------------ distribution cabinet
print("Distribution cabinet: one breaker per feeder (selectivity)")
FDEF = ((10, 2, 0), (16, 2, 1), (16, 3, 2), (20, 2, 3))


def cabinet(net=1, cal=63):
    tags = ["elec.cof", "elec.armoire"]
    data = {"net": net, "tr": 1, "cal": cal, "crb": 2, "icu": 10000, "ddr": 30, "ir": 100, "v": 3}
    b = mk(tags, data, (18, 64, 0), net=net, tr=1, cal=cal, crb=2, icu=10000, ddr=30, ir=100)
    for k, (c, v, u) in enumerate(FDEF, 1):
        for o, x in (("fc", c), ("fv", v), ("fu", u), ("fs", 1), ("fh", 0), ("fi", 0), ("fp", 0), ("fq", 0), ("fx", -1)):
            vm.ss("@s", f"elec.{o}{k}", x, b)
    vm.run_function("elec:grid/migrate", b)
    return b


def ftick(b, feeders, n=1):
    """n ticks; feeders = {d: VA balanced}; the network load is the sum of the feeders."""
    for _ in range(n):
        vm.run_function("elec:bus/reset", None)
        for s_ in ents("elec.source"):
            vm.run_function("elec:grid/src_pub", s_, s_.nbt["data"])
        for t_ in ents("elec.transfo"):
            vm.run_function("elec:grid/tr_pub", t_)
        vm.run_function("elec:grid/cof_pub", b)
        tot = 0
        for k, w in feeders.items():
            if vm.gs(f"n1f{k}", "elec.pw", None) == 1:
                for ph in (1, 2, 3):
                    vm.ss(f"n1f{k}", f"elec.l{ph}", w // 3, None)
                tot += w
        vm.ss("n1", "elec.load", tot, None)
        for ph in (1, 2, 3):
            vm.ss("n1", f"elec.l{ph}", tot // 3, None)
        vm.run_function("elec:grid/cof_prot", b)
        vm.run_function("elec:arm/prot", b)


reset(); source(); transfo(kva=100)
b = cabinet()
ftick(b, {1: 2000, 2: 3000, 3: 4000, 4: 6000}, 200)
check(S(b, "st") == 1 and all(S(b, f"fs{k}") == 1 for k in range(1, 5)) and all(vm.gs(f"n1f{k}", "elec.pw", None) == 1 for k in range(1, 5)),
      f"normal loads: Q0 and D1..D4 closed, D4 at {S(b, 'fp4')} % of 20 A")
n = 0
while S(b, "fs2") == 1 and n < 2000:
    ftick(b, {1: 2000, 2: 16000, 3: 4000, 4: 6000}); n += 1
check(S(b, "fs2") == 2 and S(b, "fq2") == 2 and S(b, "st") == 1 and S(b, "fs1") == 1 and S(b, "fs3") == 1 and S(b, "fs4") == 1,
      f"16 kVA on the 16 A socket feeder: D2 alone trips (thermal, {n / 20:.1f} s), Q0 and the other feeders stay closed")
ftick(b, {1: 2000, 2: 16000, 3: 4000, 4: 6000})
check(vm.gs("n1f2", "elec.pw", None) == 0 and vm.gs("n1f1", "elec.pw", None) == 1, "feeder D2 de-energised, D1 still powered")
reset(); source(); transfo(kva=100)
b = cabinet()
ftick(b, {1: 0, 2: 0, 3: 60000, 4: 0})
check(S(b, "fs3") == 1, "curve D 16 A: an 87 A starting peak (Im = 320 A) does not trip D3")
vm.ss("@s", "elec.fv3", 1, b)
ftick(b, {1: 0, 2: 0, 3: 60000, 4: 0})
check(S(b, "fs3") == 2 and S(b, "fq3") == 3 and S(b, "st") == 1, "same peak on curve B (Im = 80 A): magnetic trip of D3 only")
reset(); source(); transfo(kva=100)
b = cabinet()
vm.ss("@s", "elec.st", 0, b)
ftick(b, {1: 2000})
check(all(vm.gs(f"n1f{k}", "elec.pw", None) == 0 for k in range(1, 5)), "Q0 open: every feeder de-energised")

# ------------------------------------------------------------------ 1.3: direct wiring (no PLC)
print("Direct wiring: a lamp fed by its board, without a PLC")
reset(); source(); transfo(kva=100)
b = board(cal=16)
lamp = device()
vm.ss("@s", "elec.dir", 1, lamp)
vm.ss("n1q0", "elec.out", 0, None)


def rd(d):
    vm.run_function("elec:dev/rdout", d, d.nbt["data"])
    return S(d, "sig")


tick()
check(rd(lamp) == 1, "direct: lit as soon as the board breaker is closed (PLC output Q1 off)")
vm.ss("@s", "elec.st", 0, b)
tick()
check(rd(lamp) == 0, "direct: off when the board breaker is open")
vm.ss("@s", "elec.st", 1, b); vm.ss("@s", "elec.dir", 0, lamp)
tick()
check(rd(lamp) == 0, "wired to a PLC output again: follows Q1 (off)")

# ------------------------------------------------------------------ 1.3: MV cells, remote control
import re as _re


def hreset():
    reset()
    for k in [k for k in vm.scores if isinstance(k[0], str) and _re.fullmatch(r"(hps|hm|hi|hq|hd|hk|hf|hb|hx|hy|hc)\d+(_\d+)?", k[0])]:
        del vm.scores[k]
    vm.storage.pop("elec:acr", None)
    vm.dialogs.clear()


def cell(kind, p, pos=(30, 64, 0), **kw):
    tags = ["elec.hta", f"elec.{kind}"] + (["elec.qmdm"] if kind in ("qm", "dm") else [])
    e = mk(tags, {"net": p}, pos, net=p)
    vm.run_function("elec:hta/defaults", e)
    for k, v in kw.items():
        vm.ss("@s", f"elec.{k}", v, e)
    if kind == "im":
        vm.run_function("elec:hta/key", e)
    if kind in ("qm", "dm"):
        e.nbt["data"]["tr"] = kw.get("tr", 0)
    return e


def htick(loads=None):
    vm.ss("#tick", "elec", (vm.gs("#tick", "elec", None) or 0) + 1, None)
    for s_ in ents("elec.source"):
        vm.run_function("elec:hta/src_tick", s_, s_.nbt["data"])
    vm.run_function("elec:hta/rec", None)
    vm.run_function("elec:bus/reset", None)
    for s_ in ents("elec.source"):
        if S(s_, "st") == 1:
            vm.run_function("elec:grid/src_pub", s_, s_.nbt["data"])
    vm.run_function("elec:htb/tick", None)
    vm.run_function("elec:hta/tick", None)
    for t_ in ents("elec.transfo"):
        vm.run_function("elec:grid/tr_pub", t_)
    vm.run_function("elec:grid/pub_all", None)
    for N, w in (loads or {}).items():
        if vm.gs(f"n{N}", "elec.pw", None) == 1:
            vm.ss(f"n{N}", "elec.load", w, None)
            for k in (1, 2, 3):
                vm.ss(f"n{N}", f"elec.l{k}", w // 3, None)
    vm.run_function("elec:grid/prot_all", None)
    for t_ in ents("elec.transfo"):
        vm.run_function("elec:grid/tr_prot", t_)
    for d in ents("elec.dm"):
        vm.run_function("elec:hta/dm_prot", d, d.nbt["data"])


def hrun(n, loads=None):
    for _ in range(n):
        htick(loads)


def G(h, o="elec.pw"):
    return vm.gs(h, o, None)


def log():
    from sim import render_plain
    return [render_plain([x["contents"]]) for x in vm.storage.get("elec:acr", {}).get("log", [])]


print("MV substation: PS1 -> IM -> busbar of poste 1 -> QM -> transformer 1 -> board")
hreset()
ps1 = source(1)
tr1 = transfo(kva=400)
b1 = board(cal=63)
im1 = cell("im", 1, lnk=1, tc=1)
qm1 = cell("qm", 1, tr=1)
check(im1.nbt["data"]["nx"] == "hf1" and im1.nbt["data"]["ck"] == 11, "IM linked to the feeder of PS1 (node hf1, cable key 11)")
htick()
check(G("hx1") == 1 and G("hb1") == 0 and G("t1") == 0 and G("n1") == 0, "IM open: busbar dead, transformer claimed by its QM and not fed")
vm.ss("@s", "elec.st", 1, im1)
htick()
check(G("hb1") == 1 and G("t1") == 0, "IM closed: busbar live, QM still open")
vm.ss("@s", "elec.st", 1, qm1)
htick()
check(G("hy1") == 1 and G("t1") == 1 and G("n1") == 1, "QM closed: transformer and board energised")
check(G("hm1", "elec.mst") == 2 and G("hps1", "elec.mst") == 2 and G("hi1_1", "elec.mst") == 2 and G("hq1_1", "elec.mst") == 2,
      "remote control mirrors: PS1 closed, poste 1 live, IM closed, QM closed")
vm.run_function("elec:hta/malt", im1)
check(S(im1, "gnd") == 0, "interlock: the earthing switch cannot be closed while the switch is closed")

print("Loop between two MV substations, back-feed of an open primary substation")
ps2 = source(2)
vm.ss("@s", "elec.st", 0, ps2)
im_a = cell("im", 1, lnk=12, st=1)            # poste 1 -> poste 2
im_b = cell("im", 2, lnk=11, st=1, tc=1)      # poste 2 -> poste 1 (motorised)
im_c = cell("im", 2, lnk=2, st=1)             # poste 2 -> feeder of PS2 (open)
check(im_a.nbt["data"]["ck"] == im_b.nbt["data"]["ck"] == 1012, "both ends of the loop cable share key 1012")
htick()
check(G("hb2") == 1 and G("hb2", "elec.src") == 1, "poste 2 fed by PS1 through the loop")
check(G("hf2") == 1 and G("s2") == 1 and G("hf2", "elec.src") == 1, "the feeder cable of the open PS2 is back-fed (source: PS1)")
vm.ss("@s", "elec.st", 0, im_b)
htick()
check(G("hb2") == 0 and G("hf2") == 0, "loop opened at poste 2: poste 2 and the PS2 cable de-energised")
vm.ss("@s", "elec.st", 0, im_c)
vm.ss("@s", "elec.st", 1, ps2)
vm.ss("@s", "elec.st", 1, im_c)
htick()
check(G("hb2") == 1 and G("hb2", "elec.src") == 2, "PS2 closed: poste 2 now fed by PS2")

print("Earth fault: earthing a live cable trips the feeder, slow recloser")
vm.ss("@s", "elec.st", 1, ps2)
vm.ss("@s", "elec.gnd", 1, im_b)              # open at poste 2, but the cable is live from poste 1
htick()
check(G("hps1", "elec.mst") == 3 and G("hps1", "elec.rtm") == 300 and G("hps1", "elec.rnb") == 1,
      "PS1 trips (mirror 'tripped'), recloser armed for 15 s")
check(len(log()) == 1 and "PS1" in log()[0] and "15 s" in log()[0] or "PS1" in log()[0] and "15 s" in log()[0], f"logged at the desk: {log()[:1]}")
htick()
check(S(ps1, "st") == 2 and G("s1") == 0 and G("hb1") == 0, "the PS1 breaker opened (trip applied on the next tick), poste 1 dead")
hrun(300)
check(G("hps1", "elec.rnb") == 2 and S(ps1, "st") == 2, "reclosed after 15 s onto the same earth: final trip")
check(G("hps1", "elec.rtm") == 0, "no other attempt")
vm.ss("@s", "elec.gnd", 0, im_b)
htick()
check(S(ps1, "st") == 2, "fault removed: PS1 stays open until an operator closes it")

print("Remote control desk (ACR)")
op = Ent({}); op.nbt["Tags"] = []
vm.run_function("elec:acr/xf_ps", op, {"s": 1})
check(G("hps1", "elec.mst") == 2 and G("hps1", "elec.rnb") == 0, "close order: mirror closed at once, recloser re-armed")
htick()
check(S(ps1, "st") == 1 and G("hb1") == 1, "the PS1 breaker closes on the next tick, poste 1 live again")
check(vm.gs("@s", "elec.acrr", op) == 1, "the desk view is refreshed at the end of the tick, once the order is applied")
vm.run_function("elec:acr/refresh", op)
check(vm.dialogs and vm.gs("@s", "elec.acrr", op) == 0 and ("Poste HTA n°1" in vm.dialogs[-1] or "MV substation No. 1" in vm.dialogs[-1])
      and ("● sous tension" in vm.dialogs[-1] or "● energised" in vm.dialogs[-1]), "desk view: poste 1 shown live again")
vm.ents.remove(ps1)                            # its chunk is no longer loaded
hrun(2)
check(G("s1") == 1 and G("hb1") == 1 and G("t1") == 1, "PS1 not loaded: it keeps feeding the network (mirror)")
vm.run_function("elec:acr/xo_ps", op, {"s": 1})
htick()
check(G("s1") == 0 and G("hb1") == 0 and G("n1") == 0, "remote opening of the unloaded PS1: network de-energised at once")
vm.ents.append(ps1)
htick()
check(S(ps1, "st") == 0 and G("hps1", "elec.mst") == 1, "back in a loaded chunk, the PS1 breaker applies the order")
vm.ss("@s", "elec.lock", 1, ps1)
htick()
vm.run_function("elec:acr/xf_ps", op, {"s": 1})
htick()
check(S(ps1, "st") == 0 and G("hps1", "elec.mst") == 11, "padlocked on site: remote closing refused")
vm.ss("@s", "elec.lock", 0, ps1); vm.ss("@s", "elec.st", 1, ps1)
vm.ss("@s", "elec.st", 1, im_b)
htick()
vm.ss("#p", "elec", 2, None)
vm.run_function("elec:acr/xo_im", op, {"p": 2, "l": 11, "n": "poste 1"})
check(G("hi2_11", "elec.mst") == 1, "remote opening of IM poste 2 <-> poste 1: mirror open")
htick()
check(S(im_b, "st") == 0, "the motorised IM opens")
vm.ss("@s", "elec.tc", 0, im_b)
htick()
vm.run_function("elec:acr/xf_im", op, {"p": 2, "l": 11, "n": "poste 1"})
htick()
check(S(im_b, "st") == 0 and G("hi2_11", "elec.mst") == 101, "IM without motor: remote closing refused")

print("Breaker cell DM: overcurrent relay I>")
hreset()
ps1 = source(1)
tr3 = transfo(kva=400, net=3)
b3 = board(net=3, tr=3, cal=250, icu=36000, ddr=0, ir=100, tgbt=True)
im1 = cell("im", 1, lnk=1, st=1)
dm = cell("dm", 1, tr=3, st=1, ith=20, tdl=10)
hrun(5, {3: 60000})
check(S(dm, "st") == 1 and S(dm, "amp") == 60000 // 3464, f"60 kVA: I = {S(dm, 'amp') / 10} A < I> 2 A, no trip")
n = 0
while S(dm, "st") == 1 and n < 100:
    htick({3: 150000}); n += 1
check(S(dm, "st") == 2 and S(dm, "cause") == 1 and n == 10, f"150 kVA: I = {S(dm, 'amp') / 10} A > 2 A, trip after {n} ticks (delay 0.5 s)")
htick({3: 150000})
check(G("t3") == 0 and G("n3") == 0, "transformer 3 and its board de-energised")
check(any("DM" in l for l in log()), "logged at the desk")

print("Switch-fuse cell QM: arc on the transformer blows the MV fuses")
hreset()
ps1 = source(1)
tr1 = transfo(kva=400)
im1 = cell("im", 1, lnk=1, st=1)
qm1 = cell("qm", 1, tr=1, st=1)
htick()
vm.run_function("elec:grid/ht_arc", tr1, tr1.nbt["data"])
check(S(qm1, "st") == 3 and S(tr1, "st") == 1, "the QM fuses blow, the transformer itself is intact")
htick()
check(G("t1") == 0 and S(ps1, "st") == 1, "transformer de-energised, PS1 still closed (selectivity)")
vm.run_function("elec:hta/fuses", qm1)
check(S(qm1, "st") == 3, "fuse replacement refused while the cell is not earthed")
vm.run_function("elec:hta/malt", qm1)
vm.run_function("elec:hta/fuses", qm1)
check(S(qm1, "gnd") == 1 and S(qm1, "st") == 0, "earthed: fuses replaced, switch open")
vm.run_function("elec:hta/close", qm1)
check(S(qm1, "st") == 0, "interlock: no closing while earthed")
vm.run_function("elec:hta/malt", qm1); vm.run_function("elec:hta/close", qm1)
htick()
check(S(qm1, "st") == 1 and G("t1") == 1, "earth opened, switch closed: transformer back in service")

print("Placing a QM / DM cell: it takes the nearest transformer that no other cell feeds")
hreset()
source(1); transfo(kva=400, net=1); transfo(kva=400, net=2)
q = cell("qm", 1, tr=1)
d = mk(["elec.hta", "elec.dm", "elec.new"], {"net": 1}, (31, 64, 0), net=1)
vm.run_function("elec:hta/defaults", d)
vm.run_function("elec:hta/def_tr", d)
check(S(d, "tr") == 2 and d.nbt["data"]["tr"] == 2, "TR1 already fed by the QM: the new DM feeds TR2")

# ------------------------------------------------------------------ TGBT -> sub-distribution boards (1.4)
print("TGBT n°1 feeding a sub-distribution board (TD) on network 2")
reset(); source(); tr = transfo(kva=400)
g = board(net=1, cal=250, icu=36000, ddr=0, tgbt=True, pos=(4, 64, 0))
td = board(net=2, tr=0, cal=40, icu=6000, pos=(14, 64, 0))
vm.ss("@s", "elec.up", 1, td)
tick()
check(G("n1") == 1 and G("n2") == 1 and S(td, "lvl") == 1 and S(g, "lvl") == 0, "TGBT and TD closed: networks 1 and 2 live (TD at level 1)")
check(S(td, "tr") == 1 and td.nbt["data"]["tr"] == 1, "the TD takes the transformer of its TGBT (TR1)")
vm.ss("@s", "elec.st", 0, g)
tick()
check(G("n1") == 0 and G("n2") == 0, "TGBT open: the TD is dead too")
vm.ss("@s", "elec.st", 1, g)
tick({2: 20700})
check(G("n2") == 1 and S(td, "amp") == 300 and S(g, "amp") == 300, f"20.7 kVA on the TD: {S(td, 'amp') / 10} A in the TD and in the TGBT")
check(G("t1", "elec.load") == 20700, f"transformer load {G('t1', 'elec.load')} VA: counted once")
tick({1: 13800, 2: 20700})
check(S(g, "amp") == 500 and S(td, "amp") == 300, f"plus 13.8 kVA on the TGBT's own network: TGBT {S(g, 'amp') / 10} A, TD {S(td, 'amp') / 10} A")
slow()
exp = 230_000_000 // (S(g, "zb") + P.ZC[40] * 13)
check(S(td, "len") == 13 and S(td, "icc") == exp and S(td, "icc") < S(g, "icc"),
      f"Icc at the TD {S(td, 'icc')} A (cable 13 m from the TGBT) < Icc at the TGBT {S(g, 'icc')} A")
n = 0
while S(td, "st") == 1 and n < 2000:
    run(1, {2: 41400}); n += 1
check(S(td, "st") == 2 and S(td, "cause") == 2 and S(g, "st") == 1, f"TD overloaded (60 A on 40 A): the TD trips after {n / 20:.1f} s, the TGBT holds (selectivity)")
vm.ss("@s", "elec.st", 1, td); vm.ss("@s", "elec.heat", 0, td)
tick({2: 330000})
check(S(td, "st") == 2 and S(td, "cause") == 3 and S(g, "st") == 1, "short circuit on the TD: only the TD trips (magnetic)")
print("TD breaker unable to break the fault: the TGBT clears it")
vm.ss("@s", "elec.st", 1, td); vm.ss("@s", "elec.icu", 3000, td)
slow()
pre = S(td, "icc") > 3000
vm.ss("@s", "elec.flt", 1, td)
run(12)
check(pre and S(td, "st") == 3 and S(td, "cause") == 5 and S(g, "st") == 2 and S(g, "cause") == 3 and S(tr, "st") == 1,
      f"Icc {S(td, 'icc')} A > Icu 3 kA: TD destroyed, the TGBT trips, the transformer stays in service")
print("Chain TGBT -> TD -> sub-board")
reset(); source(); transfo(kva=400)
g = board(net=1, cal=250, icu=36000, ddr=0, tgbt=True, pos=(4, 64, 0))
td = board(net=2, cal=63, pos=(10, 64, 0)); vm.ss("@s", "elec.up", 1, td)
sd = board(net=3, cal=16, pos=(20, 64, 0)); vm.ss("@s", "elec.up", 2, sd)
tick({3: 6900})
check(G("n3") == 1 and S(sd, "lvl") == 2 and S(td, "amp") == 100 and S(g, "amp") == 100, "sub-board at level 2: its 10 A goes through the TD and the TGBT")
vm.ss("@s", "elec.st", 0, td)
tick()
check(G("n2") == 0 and G("n3") == 0 and G("n1") == 1, "TD open: the sub-board is dead, the TGBT stays live")
vm.ss("#val", "elec", 503, None)
vm.run_function("elec:ui/cfg_up", sd)
check(S(sd, "up") == 0 and vm.gs("#upself", "elec", None) == 1, "a board cannot be fed by its own network")
print("Placing a board: it does not have to feed a PLC")
reset()
api = mk(["elec.api"], {"net": 1}, (0, 64, 0), net=1)
b1 = board(net=1)
nb = mk(["elec.cof", "elec.coffret", "elec.new"], {"net": 1}, (2, 64, 0), net=1)
vm.run_function("elec:place/free_cof", nb)
check(vm.gs("#n", "elec", None) == 2, "PLC 1 already fed by a board: the new board takes the free network 2")
vm.ents.remove(b1)
vm.run_function("elec:place/free_cof", nb)
check(vm.gs("#n", "elec", None) == 1, "PLC 1 without a board: the new board feeds it")
ng = mk(["elec.cof", "elec.tgbt", "elec.new"], {"net": 1}, (2, 64, 0), net=1)
vm.run_function("elec:place/free_cof", ng)
check(vm.gs("#n", "elec", None) == 2, "a TGBT takes a network with no PLC")
print("Placing a board next to a TGBT: fed by the TGBT")
reset(); source(); transfo(kva=400, net=3)
g = board(net=1, tr=3, cal=250, icu=36000, ddr=0, tgbt=True, pos=(4, 64, 0))
nb = mk(["elec.cof", "elec.coffret", "elec.new"], {"net": 2}, (8, 64, 0), net=2)
vm.run_function("elec:place/link_tr", nb)
check(S(nb, "up") == 1 and S(nb, "tr") == 3 and nb.nbt["data"]["tr"] == 3, "the new board is fed by TGBT n°1 (and inherits TR3)")
# ---------------------------------------------------------------- 1.7: primary substation, HV side
print("Primary substation, HV side: disconnector -> breaker -> HV/MV transformer -> MV feeder")
hreset()
for k in [k for k in vm.scores if isinstance(k[0], str) and _re.fullmatch(r"(ph|pt)\d+", k[0])]:
    del vm.scores[k]
vm.skip |= {"elec:htb/vis", "elec:acr/alarm"}
ps1 = source(1)
tr1 = transfo(kva=400)
b1 = board(cal=63)


def hv(kind, **sc):
    tags = ["elec.htb", f"elec.{kind}"] + (["elec.vhtb"] if kind in ("sht", "dht", "tht") else ["elec.vhta"] if kind in ("jdb", "bcd") else [])
    d = dict(dict(mo=1, csg=2050, vil=28, last=-1), **sc)
    st = d.pop("st", 1)
    e = mk(tags, {"net": 1}, (40, 64, 0), net=1, **d)
    vm.ss("@s", "elec.st", st, e)
    vm.run_function("elec:htb/def_tap", e, e.nbt["data"])
    return e


def hslow(n=1):
    for _ in range(n):
        htick()
        vm.run_function("elec:htb/slow", None)


def P(o, s=1):
    return vm.gs(f"ph{s}", f"elec.{o}", None)


htick()
check(G("s1") == 1 and G("t1") == 1 and P("has") is None, "no HV/MV transformer: the substation is an ideal source, as before")
sht, dht, tht = hv("sht"), hv("dht"), hv("tht")
rch, jdb, bcd = hv("rch"), hv("jdb"), hv("bcd", st=0)
htick()
check(G("s1") == 1 and P("has") == 1 and P("cut") == 0 and P("dc") == 1 and P("tap") == 9, "HV chain closed: feeder live, breaker closed, tap 9")
vm.ss("@s", "elec.st", 0, dht)
htick()
check(G("s1") == 0 and G("t1") == 0 and P("cut") == 1, "HV breaker open: the MV feeder and its transformers are dead")
vm.ss("@s", "elec.st", 1, dht)
htick()
vm.run_function("elec:use/sht", sht, sht.nbt["data"])
check(S(sht, "st") == 1, "interlock: the disconnector cannot be opened while the HV breaker is closed")
vm.ss("@s", "elec.st", 0, dht)
htick()
vm.run_function("elec:use/sht", sht, sht.nbt["data"])
vm.ss("@s", "elec.st", 1, dht)
htick()
check(S(sht, "st") == 0 and P("so") == 1 and G("s1") == 0, "breaker open: the disconnector opens, the substation stays dead with the breaker closed again")
vm.ss("@s", "elec.st", 0, dht); htick()
vm.run_function("elec:use/sht", sht, sht.nbt["data"])
vm.ss("@s", "elec.st", 1, dht)
vm.daytime = 1000                    # 7 h: town at 72 % of its 28 MW peak
hslow()
check(G("s1") == 1 and P("pp") == 2016 and P("qq") == 1249 and P("sa") == 2371 and P("cos") == 85 and P("chg") == 65,
      f"load flow at 7 h: P 20.16 MW, Q 12.49 Mvar, S 23.7 MVA, cos phi 0.85, load 65 % (got {P('pp')} {P('qq')} {P('sa')} {P('cos')} {P('chg')})")
check(P("uh") == 996 and P("u") == 1960 and P("ih") == 217 and P("ia") == 684,
      f"HV 99.6 %, MV 19.60 kV before regulation, I 217 A at 63 kV, 684 A at 20 kV (got {P('uh')} {P('u')} {P('ih')} {P('ia')})")
hslow(9)
check(P("tap") == 10 and S(bcd, "st") == 1, f"AUTO: tap + after 5 s out of the band, first capacitor step in (tap {P('tap')}, steps {S(bcd, 'st')})")
hslow(40)
check(P("tap") == 11 and 2030 <= P("u") <= 2070 and S(bcd, "st") == 1 and P("qc") == 1,
      f"regulated: U within ±1 % of 20.5 kV, 1 step (Q 9.49 Mvar, tan phi < 0.4) (tap {P('tap')}, U {P('u')}, steps {S(bcd, 'st')})")
vm.ss("#val", "elec", 522, None); vm.run_function("elec:htb/cfg", rch)
vm.ss("@s", "elec.st", 0, bcd); vm.ss("@s", "elec.mo", 0, bcd)
hslow()
u_before = P("u")
vm.run_function("elec:use/rch", rch, rch.nbt["data"])
hslow()
check(S(rch, "mo") == 0 and P("rmo") == 2 and P("tap") == 12 and P("u") > u_before, f"MANU: a tap by hand raises U ({u_before} -> {P('u')})")
print("MV metering cell: voltage of the substation")
im1 = cell("im", 1, lnk=1, tc=1, st=1, pos=(30, 64, 0))
cm1 = cell("cm", 1, st=1, pos=(31, 64, 0))
hslow()
vm.run_function("elec:hta/cm_calc", cm1, cm1.nbt["data"])
v = vm.storage["elec:scr"]["v"]
check(G("hb1") == 1 and v["ua"] * 10 + v["ub"] == P("u") // 10, f"CM shows the regulated voltage of PS1 ({v['ua']},{v['ub']} kV, ph1 {P('u')})")
print("Overload of the HV/MV transformer: 40 MW town at 19 h")
vm.daytime = 13000
vm.ss("@s", "elec.vil", 40, tht)
vm.ss("@s", "elec.st", 3, bcd)
hslow(25)
check(S(dht, "st") == 1 and 101 <= P("chg") <= 120, f"3 capacitor steps: 119 %, alarm but no trip (load {P('chg')} %)")
vm.ss("@s", "elec.st", 0, bcd)
hslow(19)
check(S(dht, "st") == 1 and P("chg") > 120, f"130 % for 9.5 s: not yet ({P('chg')} %)")
hslow(2)
check(S(dht, "st") == 2 and G("s1") == 0 and any("surcharge" in l or "overload" in l for l in log()),
      "130 % for 10 s: the HV breaker trips, the substation is dead, logged at the remote control desk")
vm.ss("@s", "elec.st", 2, bcd)
hslow()
check(S(bcd, "st") == 0 and P("u") == 0, "loss of voltage: the capacitor steps trip")
vm.run_function("elec:htb/forget", tht, tht.nbt["data"])
vm.ents.remove(tht)
htick()
check(P("has") is None and G("s1") == 1, "HV/MV transformer removed: back to the ideal source")
# ---------------------------------------------------------------- 1.7: hospital backup power
print("Hospital backup power: transformer -> transfer switch <- generating set, UPS on the board")
hreset()
for k in [k for k in vm.scores if isinstance(k[0], str) and _re.fullmatch(r"(ph|pt|a|g)\d+", k[0])]:
    del vm.scores[k]
vm.skip |= {"elec:sec/vis", "elec:sec/ge_vis", "elec:sec/ais_vis", "elec:sec/ups_vis", "elec:sec/ge_fx", "elec:sec/ge_puff"}
ps1 = source(1)
tr1 = transfo(kva=400)
b1 = board(cal=630, tgbt=True, icu=50000)


def sdev(kind, **sc):
    d = dict(mo=1, last=-1, tst=0, hrs=0, sig=0, pct=0, tmr=0)
    d.update({"ge": dict(st=0, kva=250, fuel=1000000), "ais": dict(st=1), "asi": dict(st=1, kva=20, bat=1200000)}[kind])
    d.update(sc)
    st = d.pop("st")
    e = mk(["elec.sec", f"elec.{kind}"], {"net": 1}, (20, 64, 0), net=1, **d)
    vm.ss("@s", "elec.st", st, e)
    return e


def stick(loads=None):
    t = (vm.gs("#tick", "elec", None) or 0) + 1
    vm.ss("#tick", "elec", t, None)
    for m in (4, 10, 40):
        vm.ss(f"#m{m}", "elec", t % m, None)
    for s_ in ents("elec.source"):
        vm.run_function("elec:hta/src_tick", s_, s_.nbt["data"])
    vm.run_function("elec:hta/rec", None)
    vm.run_function("elec:bus/reset", None)
    for s_ in ents("elec.source"):
        if S(s_, "st") == 1:
            vm.run_function("elec:grid/src_pub", s_, s_.nbt["data"])
    vm.run_function("elec:htb/tick", None)
    vm.run_function("elec:hta/tick", None)
    for t_ in ents("elec.transfo"):
        vm.run_function("elec:grid/tr_pub", t_)
    vm.run_function("elec:sec/tick", None)
    vm.run_function("elec:grid/pub_all", None)
    for N, w in (loads or {}).items():
        if vm.gs(f"n{N}", "elec.pw", None) == 1:
            vm.ss(f"n{N}", "elec.load", w, None)
            for k in (1, 2, 3):
                vm.ss(f"n{N}", f"elec.l{k}", w // 3, None)
    vm.run_function("elec:grid/prot_all", None)
    for t_ in ents("elec.transfo"):
        vm.run_function("elec:grid/tr_prot", t_)
    vm.run_function("elec:sec/after", None)


def until(cond, n_max, loads):
    for n in range(1, n_max + 1):
        stick(loads)
        if cond():
            return n
    return None


L12 = {1: 12000}
gen, ats, ups = sdev("ge"), sdev("ais"), sdev("asi")
stick(L12)
check(G("t1") == 1 and G("n1") == 1 and S(ats, "st") == 1 and S(gen, "st") == 0 and S(ups, "sig") == 1,
      "Normal: board 1 fed by TR1, transfer switch on I, set stopped, UPS on mains")
vm.ss("@s", "elec.st", 0, ps1)
stick(L12)
check(G("n1") == 1 and S(ups, "sig") == 2 and S(ats, "sig") == 1 and S(ats, "st") == 1,
      "power cut: the UPS holds board 1 on its battery at once, the transfer switch confirms the loss")
n1 = until(lambda: G("a1", "elec.req") == 1, 40, L12)
check(n1 is not None and 18 <= n1 <= 21 and until(lambda: S(gen, "st") == 2, 2, L12) is not None,
      f"loss confirmed after 1 s ({n1} ticks): the set is asked to start and cranks")
n2 = until(lambda: S(gen, "st") == 1, 200, L12)
check(n2 is not None and 135 <= n2 <= 142 and S(ats, "st") == 0, f"set ready after 7 s ({n2} ticks): the switch opens I (0, dead time)")
n3 = until(lambda: S(ats, "st") == 2, 20, L12)
check(n3 is not None and 8 <= n3 <= 11 and G("t1") == 1 and G("n1") == 1 and G("g1") == 1,
      f"0.5 s later ({n3} ticks): position II, the boards of TR1 are fed by the set")
stick(L12)
check(S(ups, "sig") == 1 and S(gen, "pct") == 4 and S(tr1, "pct") == 0,
      f"UPS back on mains (from the set), set loaded at 4 % (12 kVA / 250 kVA, got {S(gen, 'pct')}), TR1 unloaded")
bat = S(ups, "bat")
check(1180000 <= bat < 1200000, f"the UPS bridged the 8.5 s gap: battery {bat * 100 // 1200000} %")
vm.ss("@s", "elec.st", 1, ps1)
n4 = until(lambda: S(ats, "st") == 0, 260, L12)
check(n4 is not None and 198 <= n4 <= 202 and S(ups, "sig") == 2 and G("n1") == 1,
      f"Normal back: retransfer after 10 s ({n4} ticks), the UPS holds the board during the dead time")
n5 = until(lambda: S(ats, "st") == 1, 20, L12)
stick(L12)
check(n5 is not None and G("a1", "elec.req") == 0 and S(gen, "st") == 3, f"back on I ({n5} ticks), the request drops: the set cools down")
n6 = until(lambda: S(gen, "st") == 0, 700, L12)
check(n6 is not None and 595 <= n6 <= 602 and S(gen, "fuel") < 1000000 and S(gen, "hrs") > 0,
      f"the set stops after 30 s of cooling down ({n6} ticks), fuel {S(gen, 'fuel') // 10000} %, {S(gen, 'hrs')} ticks run")
print("Test of the transfer switch, overload of the generating set")
vm.ss("@s", "elec.tst", 1, ats)
n7 = until(lambda: S(ats, "st") == 2, 220, {1: 300000})
check(n7 is not None and G("t1") == 1 and G("s1") == 1, f"test: Normal still there, the boards go on the set anyway ({n7} ticks)")
check(S(ats, "sn") == 1, "test: the Normal lamp and label still show the Normal as live")
n8 = until(lambda: S(gen, "st") == 4, 150, {1: 300000})
stick({1: 300000})
check(n8 is not None and 95 <= n8 <= 102 and S(gen, "cause") == 1 and G("t1") == 0,
      f"300 kVA on 250 kVA (120 %): the set trips on overload after 5 s ({n8} ticks), the boards are dead")
stick({1: 300000})
check(S(ups, "sig") == 4 and G("n1") == 0, "the 20 kVA UPS cannot hold 300 kVA: it stops on overload")
vm.ss("@s", "elec.tst", 0, ats)
n9 = until(lambda: S(ats, "st") == 1, 30, L12)
check(n9 is not None and G("n1") == 1 and S(ups, "sig") == 1, f"end of the test, set in fault: back on Normal at once ({n9} ticks), UPS restarts")
vm.run_function("elec:sec/ge_ack", gen)
check(S(gen, "st") == 0 and S(gen, "cause") == 0, "fault acknowledged")
print("Generating set out of fuel, UPS end of backup time")
vm.ss("@s", "elec.fuel", 50, gen)
vm.run_function("elec:sec/mode", gen, {"m": 0})
vm.ss("@s", "elec.sig", 1, gen)
until(lambda: S(gen, "st") == 4, 60, L12)
check(S(gen, "st") == 4 and S(gen, "cause") == 2, "MANU start with 50 units of fuel: out of fuel during the start")
vm.run_function("elec:sec/refuel", gen)
vm.run_function("elec:sec/ge_ack", gen)
vm.run_function("elec:sec/mode", gen, {"m": 1})
vm.ss("@s", "elec.lock", 7, gen)
vm.ss("@s", "elec.bat", 6000, ups)
vm.ss("@s", "elec.st", 0, ps1)
n10 = until(lambda: S(ups, "sig") == 3, 300, L12)
stick(L12)
check(n10 is not None and 95 <= n10 <= 105 and G("n1") == 0 and S(gen, "st") == 0,
      f"set locked out: it does not start; the UPS runs flat after {n10} ticks (60 % load) and the board goes dead")
vm.ss("@s", "elec.lock", 0, gen)
n11 = until(lambda: S(ats, "st") == 2, 200, L12)
check(n11 is not None and G("n1") == 1 and S(ups, "sig") == 1, f"padlock removed: the set starts and takes the board ({n11} ticks), UPS recharging")
vm.ss("@s", "elec.st", 1, ps1)
print("Transfer switch in MANU")
vm.run_function("elec:sec/mode", ats, {"m": 0})
vm.run_function("elec:sec/ais_set", ats, {"p": 0})
stick(L12)
check(S(ats, "st") == 0 and G("t1") == 0 and G("a1", "elec.req") == 0, "MANU, sneak + right-click from II: position 0, the request drops")
vm.run_function("elec:use/ais", ats)
stick(L12)
check(S(ats, "st") == 2, "right-click: position II")
vm.run_function("elec:use/ais", ats)
check(S(ats, "st") == 2, "right-click on II: stays on II (sneak + right-click to go back)")
vm.run_function("elec:sec/forget", ats, ats.nbt["data"])
vm.ents.remove(ats)
stick(L12)
check(G("a1", "elec.pos") == 1 and G("t1") == 1, "transfer switch removed: TR1 feeds its boards again")
print("failures:", fails)
