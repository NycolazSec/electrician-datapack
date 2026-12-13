import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import VM, Ent
vm = VM()
for c in (2, 4, 8, 10, 20, 40, 90, 100, 230, 360, 1000, 10000, 100000):
    vm.ss(f"#{c}", "elec", c, None)
fails = 0
def check(c, m):
    global fails
    print(("  OK  " if c else "  ÉCHEC ") + m); fails += 0 if c else 1
def tick(src, tr, cofs, loads):
    vm.run_function("elec:bus/reset", None)
    if vm.gs("@s", "elec.st", src) == 1:
        vm.run_function("elec:grid/src_pub", src, src.nbt["data"])
    vm.run_function("elec:grid/tr_pub", tr)
    for c in cofs:
        vm.run_function("elec:grid/cof_pub", c)
    for N, w in loads.items():
        if vm.gs(f"n{N}", "elec.pw", None) == 1:
            vm.ss(f"n{N}", "elec.load", w, None)
    for c in cofs:
        vm.run_function("elec:grid/cof_prot", c)
    vm.run_function("elec:grid/tr_prot", tr)
def mk(data, **sc):
    e = Ent(data); e.nbt["Tags"] = []; vm.ss("@s", "elec.uid", id(e) % 100000, e); vm.ss("@s", "elec.lock", 0, e); vm.ss("@s", "elec.cause", 0, e)
    for k, v in sc.items():
        vm.ss("@s", f"elec.{k}", v, e)
    return e
src = mk({"net": 1}, st=1, net=1)
tr = mk({"net": 1, "src": 1, "kva": 25}, st=1, net=1, kva=25, heat=0)
cof = mk({"net": 1, "tr": 1, "cal": 16}, st=1, net=1, tr=1, cal=16, heat=0)
print("Chaîne poste source -> transfo -> coffret")
tick(src, tr, [cof], {1: 0})
check(vm.gs("n1", "elec.pw", None) == 1, "réseau BT n°1 sous tension")
vm.ss("@s", "elec.st", 0, src)
tick(src, tr, [cof], {1: 0})
check(vm.gs("n1", "elec.pw", None) == 0, "départ HTA ouvert -> coffret sans tension")
vm.ss("@s", "elec.st", 1, src)
print("Surcharge du coffret 16 A (radiateur 2 kW + borne 7,4 kW)")
n = 0
while vm.gs("@s", "elec.st", cof) == 1 and n < 400:
    tick(src, tr, [cof], {1: 9360}); n += 1
check(vm.gs("@s", "elec.st", cof) == 2 and vm.gs("@s", "elec.cause", cof) == 2, f"déclenchement thermique après {n} ticks ({n/20:.1f} s), I = {vm.gs('@s','elec.amp',cof)/10} A")
print("Court-circuit (10 x In)")
vm.ss("@s", "elec.st", 1, cof); vm.ss("@s", "elec.heat", 0, cof)
tick(src, tr, [cof], {1: 40000})
check(vm.gs("@s", "elec.st", cof) == 2 and vm.gs("@s", "elec.cause", cof) == 3, "déclenchement magnétique immédiat")
print("Charge normale 1,5 kW sur 16 A")
vm.ss("@s", "elec.st", 1, cof)
for _ in range(400): tick(src, tr, [cof], {1: 1500})
check(vm.gs("@s", "elec.st", cof) == 1, f"pas de déclenchement ({vm.gs('@s','elec.pct',cof)} %)")
print("Surcharge du transformateur 25 kVA (4 coffrets 40 A chargés à 7,4 kW)")
cofs = [mk({"net": i, "tr": 1, "cal": 40}, st=1, net=i, tr=1, cal=40, heat=0) for i in range(1, 5)]
n = 0
while vm.gs("@s", "elec.st", tr) == 1 and n < 4000:
    tick(src, tr, cofs, {i: 7360 for i in range(1, 5)}); n += 1
check(vm.gs("@s", "elec.st", tr) == 2 and vm.gs("@s", "elec.cause", tr) == 2, f"déclenchement BT général après {n/20:.0f} s (charge {vm.gs('@s','elec.pct',tr)} %)")
tick(src, tr, cofs, {i: 7360 for i in range(1, 5)})
check(all(vm.gs(f"n{i}", "elec.pw", None) == 0 for i in range(1, 5)), "tous les coffrets en aval hors tension")
print("Levier du disjoncteur : animé seulement quand sa position change")
anims = []
_rf = vm.run_function
def _spy(name, ctx, args=None):
    if name == "elec:cof/handle":
        anims.append(vm.gs("#hs", "elec", None))
    return _rf(name, ctx, args)
vm.run_function = _spy
lev = mk({"net": 7, "tr": 0, "cal": 16}, st=1, net=7, tr=0, cal=16, heat=0, amp=0, pct=0)
for _ in range(20): vm.run_function("elec:cof/vis", lev)          # 20 rafraîchissements périodiques
check(anims == [1], f"levier posé une seule fois en position haute (animations : {anims})")
vm.ss("@s", "elec.st", 2, lev); vm.run_function("elec:cof/vis", lev)
for _ in range(20): vm.run_function("elec:cof/vis", lev)
check(anims == [1, 0], "déclenchement : le levier descend une fois puis ne bouge plus")
vm.ss("@s", "elec.st", 0, lev); vm.run_function("elec:cof/vis", lev)
check(anims == [1, 0], "déclenché -> ouvert : levier déjà en bas, pas d'animation")
vm.ss("@s", "elec.st", 1, lev); vm.run_function("elec:cof/vis", lev); vm.run_function("elec:cof/vis", lev)
check(anims == [1, 0, 1], "réarmement : le levier remonte une fois")
vm.run_function = _rf
print("échecs :", fails)
