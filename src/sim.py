# -*- coding: utf-8 -*-
"""Mini mcfunction interpreter (subset) to test the ladder engine and the rendering of the generated datapack.
ELEC_LANG=en runs the English side."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, REF
import os, re, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from validate import snbt_value, parse_snbt_full

ROOT = BUILD + "/ElectricienRealiste_DP/data/elec/function"


class Ent:
    _n = 0

    def __init__(self, data):
        self.nbt = {"data": data}
        self.scores = {}
        Ent._n += 1
        self.key = ("ent", Ent._n)   # never reused, unlike id()


class VM:
    def __init__(self):
        self.ents = []            # entities that "@e[...]" selectors can match (markers of the grid tests)
        self.scores = {}          # (holder, obj) -> int
        self.storage = {}         # "elec:tok" -> dict
        self.cache = {}
        self.players = []         # entities that "@a[...]" selectors can match (none unless a test adds some)
        self.daytime = 1000       # time query time
        self.dialogs = []         # dialog show commands, for the tests
        self.msgs = []            # tellraw commands, for the tests
        self.skip = set()         # functions not run (visuals the tests do not model)
        self.retval = None        # value of the last "return"
        if os.environ.get("ELEC_LANG") == "en":   # English side of the datapack
            self.scores[("#lang", "elec")] = 1

    # ---------------- scores
    def gs(self, holder, obj, ctx):
        if holder.startswith(("@e[", "@a[")):
            sel = self.select(holder, ctx)
            if not sel:
                return None
            holder, ctx = "@s", sel[0]
        h = ctx if holder == "@s" else holder
        key = (h.key if isinstance(h, Ent) else h, obj)
        return self.scores.get(key)

    def ss(self, holder, obj, val, ctx):
        h = ctx if holder == "@s" else holder
        key = (h.key if isinstance(h, Ent) else h, obj)
        self.scores[key] = int(val)

    # ---------------- selectors (subset: type, tag, scores, limit; distance and sort are ignored)
    def select(self, sel, ctx):
        if sel == "@s":
            return [ctx]
        m = re.fullmatch(r"@([esa])\[(.*)\]", sel)
        if not m:
            return []
        pool = {"s": [ctx], "e": list(self.ents), "a": list(self.players)}[m.group(1)]
        m = re.fullmatch(r"@[esa]\[(.*)\]", sel)
        args, depth, cur = [], 0, ""
        for ch in m.group(1):
            if ch == "," and depth == 0:
                args.append(cur); cur = ""
                continue
            depth += ch in "{[" ; depth -= ch in "}]"
            cur += ch
        args.append(cur)
        out = pool
        limit = None
        for arg in args:
            k, v = arg.split("=", 1)
            if k == "type":
                out = [e for e in out if e.nbt.get("type", "minecraft:marker") == v]
            elif k == "tag":
                neg = v.startswith("!")
                t = v[1:] if neg else v
                out = [e for e in out if (t in e.nbt.get("Tags", [])) != neg]
            elif k == "scores":
                for item in v[1:-1].split(","):
                    o, r = item.split("=")
                    out = [e for e in out if self.gs("@s", o, e) is not None and self.in_range(self.gs("@s", o, e), r)]
            elif k == "limit":
                limit = int(v)
        return out[:limit] if limit else out

    # ---------------- NBT paths
    def split_path(self, path):
        toks = []
        i = 0
        while i < len(path):
            if path[i] == ".":
                i += 1
                continue
            if path[i] == '"':                 # quoted key ("minecraft:custom_name")
                j = path.index('"', i + 1)
                toks.append(("key", path[i + 1:j]))
                i = j + 1
                continue
            if path[i] == "{":
                v, j = snbt_value(path, i)
                toks.append(("filter", v))
                i = j
                continue
            if path[i] == "[":
                j = path.index("]", i)
                toks.append(("all", None) if j == i + 1 else ("idx", int(path[i + 1:j])))
                i = j + 1
                continue
            m = re.compile(r"[A-Za-z0-9_]+").match(path, i)
            toks.append(("key", m.group(0)))
            i = m.end()
        return toks

    def get_path(self, root, path):
        cur = root
        for kind, v in self.split_path(path):
            if kind == "key":
                if not isinstance(cur, dict) or v not in cur:
                    return None
                cur = cur[v]
            elif kind == "idx":
                if not isinstance(cur, list) or not -len(cur) <= v < len(cur):
                    return None
                cur = cur[v]
            elif kind == "all":
                if not isinstance(cur, list):
                    return None
            else:
                if not isinstance(cur, dict):
                    return None
                for k, x in v.items():
                    if cur.get(k) != x:
                        return None
        return cur

    def set_path(self, root, path, val, mode):
        toks = self.split_path(path)
        cur = root
        for kind, v in toks[:-1]:
            if kind == "key":
                cur = cur.setdefault(v, {})
            elif kind == "idx":
                cur = cur[v]
        kind, v = toks[-1]
        if mode == "set":
            cur[v] = val
        elif mode == "append":
            cur.setdefault(v, []).append(val)
        elif mode == "prepend":
            cur.setdefault(v, []).insert(0, val)
        elif mode == "merge":
            (cur[v] if kind == "idx" else cur.setdefault(v, {})).update(val)

    def src(self, kind, target, ctx):
        if kind == "entity":
            if target != "@s":
                sel = self.select(target, ctx)
                return sel[0].nbt if sel else {}
            return ctx.nbt
        return self.storage.setdefault(target, {})

    # ---------------- execution
    def run_function(self, name, ctx, args=None):
        """runs a function; returns the value of its "return" (None without one)"""
        if name in self.skip:
            return None
        path = os.path.join(ROOT, name.split(":")[1] + ".mcfunction")
        if path not in self.cache:
            self.cache[path] = open(path, encoding="utf-8").read().split("\n")
        for line in self.cache[path]:
            if not line.strip():
                continue
            if line.startswith("$"):
                line = re.sub(r"\$\(([A-Za-z0-9_]+)\)", lambda m: self.macro_val(args[m.group(1)]), line[1:])
            r = self.cmd(line, ctx)
            if r == "RETURN":
                return self.retval
        return None

    def macro_val(self, v):
        if isinstance(v, str):
            return v
        if isinstance(v, bool):
            return "1b" if v else "0b"
        if isinstance(v, (int, float)):
            return str(v)
        from util import snbt
        return snbt(v)

    def cmd(self, line, ctx):
        if line.startswith("return run "):
            r = self.cmd(line[11:], ctx)
            self.retval = r if isinstance(r, int) else (self.retval if r == "RETURN" else 1)
            return "RETURN"
        m = re.fullmatch(r"return (-?\d+)", line)
        if m:
            self.retval = int(m.group(1))
            return "RETURN"
        if line.startswith("execute "):
            return self.execute(line[8:], ctx)
        return self.simple(line, ctx)

    def execute(self, rest, ctx):
        store = None
        while True:
            m = re.match(r"(if|unless) score (\S+) (\S+) matches (\S+) ", rest)
            if m:
                v = self.gs(m.group(2), m.group(3), ctx)
                ok = v is not None and self.in_range(v, m.group(4))
                if m.group(1) == "unless":
                    ok = not ok if v is not None else True
                rest = rest[m.end():]
                if not ok:
                    return self.store_fail(store, ctx)
                continue
            m = re.match(r"(if|unless) score (\S+) (\S+) matches (\S+)$", rest)
            if m:
                v = self.gs(m.group(2), m.group(3), ctx)
                ok = v is not None and self.in_range(v, m.group(4))
                if m.group(1) == "unless":
                    ok = not ok
                return self.store_val(store, 1 if ok else 0, ctx, success_only=True)
            m = re.match(r"(if|unless) score (\S+) (\S+) (=|<=|>=|<|>) (\S+) (\S+) ", rest)
            if m:
                a = self.gs(m.group(2), m.group(3), ctx)
                b = self.gs(m.group(5), m.group(6), ctx)
                ok = a is not None and b is not None and {"=": a == b, "<": a < b, ">": a > b,
                                                          "<=": a <= b, ">=": a >= b}[m.group(4)]
                if m.group(1) == "unless":
                    ok = not ok
                rest = rest[m.end():]
                if not ok:
                    return
                continue
            m = re.match(r"(if|unless) data (entity|storage) (\S+) (\S+)( |$)", rest)
            if m:
                v = self.get_path(self.src(m.group(2), m.group(3), ctx), m.group(4))
                ok = v is not None
                if m.group(1) == "unless":
                    ok = not ok
                rest = rest[m.end():]
                if rest == "":
                    return self.store_val(store, 1 if ok else 0, ctx, success_only=True)
                if not ok:
                    return self.store_fail(store, ctx)
                continue
            m = re.match(r"store (result|success) (score|storage|entity) (\S+) (\S+)( int 1)? ", rest)
            if m:
                store = (m.group(1), m.group(2), m.group(3), m.group(4))
                rest = rest[m.end():]
                continue
            if rest.startswith("run "):
                r = self.cmd(rest[4:], ctx)
                if store:
                    self.store_val(store, r if isinstance(r, int) else 1, ctx)
                return r
            if rest.startswith("at @s "):
                rest = rest[6:]
                continue
            m = re.match(r"as (@[ea]\[[^ ]*\]|@s) ", rest)
            if m and (self.ents or self.players):
                for e in self.select(m.group(1), ctx):
                    if self.execute(rest[m.end():], e) == "RETURN":
                        return "RETURN"
                return None
            if rest.startswith(("as @e", "as @a", "positioned ", "on ")):
                return None
            m = re.match(r"(if|unless) items entity (@[esa](?:\[[^ ]*\])?) weapon\.mainhand ([a-z_:]+)(?:\[([a-z_:]+)\])? ", rest)
            if m:
                ents = self.select(m.group(2), ctx)
                it = ents[0].nbt.get("mainhand") if ents else None
                ok = bool(it) and it.get("id") == m.group(3) and (not m.group(4) or m.group(4) in it.get("components", {}))
                if m.group(1) == "unless":
                    ok = not ok
                rest = rest[m.end():]
                if not ok:
                    return self.store_fail(store, ctx)
                continue
            m = re.match(r"(if|unless) entity (@[esa]\[[^ ]*\]) ", rest)
            if m:
                ok = bool(self.select(m.group(2), ctx))
                if m.group(1) == "unless":
                    ok = not ok
                rest = rest[m.end():]
                if not ok:
                    return
                continue
            raise NotImplementedError("execute: " + rest[:80])

    def store_fail(self, store, ctx):
        if store:
            self.store_val(store, 0, ctx)

    def store_val(self, store, val, ctx, success_only=False):
        if not store:
            return val
        kind, dest, a, b = store
        if kind == "success":
            val = 1 if val else 0
        if dest == "score":
            self.ss(a, b, val, ctx)
        elif dest == "entity":
            assert a == "@s", a
            self.set_path(ctx.nbt, b, val, "set")
        else:
            self.set_path(self.storage.setdefault(a, {}), b, val, "set")
        return val

    @staticmethod
    def in_range(v, r):
        if ".." in r:
            lo, hi = r.split("..")
            return (lo == "" or v >= int(lo)) and (hi == "" or v <= int(hi))
        return v == int(r)

    def simple(self, line, ctx):
        if line.startswith("scoreboard objectives "):
            return 1
        m = re.match(r"scoreboard players set (@e\[\S+) (\S+) (-?\d+)$", line)
        if m:
            for e in self.select(m.group(1), ctx):
                self.ss("@s", m.group(2), int(m.group(3)), e)
            return 1
        m = re.match(r"data merge entity @s (\{.*\})$", line)
        if m:
            for k, v in parse_snbt_full(m.group(1)).items():
                if isinstance(v, dict) and isinstance(ctx.nbt.get(k), dict):
                    ctx.nbt[k].update(v)
                else:
                    ctx.nbt[k] = v
            return 1
        m = re.match(r"scoreboard players set (\S+) (\S+) (-?\d+)$", line)
        if m:
            self.ss(m.group(1), m.group(2), int(m.group(3)), ctx)
            return int(m.group(3))
        m = re.match(r"scoreboard players (add|remove) (\S+) (\S+) (-?\d+)$", line)
        if m:
            v = (self.gs(m.group(2), m.group(3), ctx) or 0) + int(m.group(4)) * (1 if m.group(1) == "add" else -1)
            self.ss(m.group(2), m.group(3), v, ctx)
            return v
        m = re.match(r"scoreboard players get (\S+) (\S+)$", line)
        if m:
            v = self.gs(m.group(1), m.group(2), ctx)
            if v is None:
                raise RuntimeError("missing score " + line)
            return v
        m = re.match(r"scoreboard players operation (\S+) (\S+) (\S+) (\S+) (\S+)$", line)
        if m:
            a = self.gs(m.group(1), m.group(2), ctx) or 0
            b = self.gs(m.group(4), m.group(5), ctx)
            if b is None:
                raise RuntimeError("missing source score " + line)
            op = m.group(3)
            if op == "=":
                a = b
            elif op == "+=":
                a += b
            elif op == "-=":
                a -= b
            elif op == "*=":
                a *= b
            elif op == "/=":
                a = a // b
            elif op == "%=":
                a = a % b
            elif op == ">":
                a = max(a, b)
            elif op == "<":
                a = min(a, b)
            self.ss(m.group(1), m.group(2), a, ctx)
            return a
        m = re.match(r"function (\S+) with (entity|storage) (\S+) (\S+)$", line)
        if m:
            args = self.get_path(self.src(m.group(2), m.group(3), ctx), m.group(4))
            self.run_function(m.group(1), ctx, args)
            return 1
        m = re.match(r"function (\S+) (\{.*\})$", line)
        if m:
            self.run_function(m.group(1), ctx, parse_snbt_full(m.group(2)))
            return 1
        m = re.match(r"function (\S+)$", line)
        if m:
            self.run_function(m.group(1), ctx)
            return 1
        m = re.match(r"data get (entity|storage) (\S+) (\S+)( [\d.]+)?$", line)
        if m:
            v = self.get_path(self.src(m.group(1), m.group(2), ctx), m.group(3))
            if v is None:
                return 0                     # the command fails: a store stores 0
            if isinstance(v, (str, list, dict)):
                return len(v)                # length of a string / list, size of a compound
            return int(v * float(m.group(4) or 1))
        m = re.match(r"summon (minecraft:item_display) ~ ~ ~ (\{.*\})$", line)
        if m:                                    # temporary entities of the tests (item display)
            e = Ent({})
            e.nbt.update(parse_snbt_full(m.group(2)))
            e.nbt["type"] = m.group(1)
            self.ents.append(e)
            return 1
        m = re.match(r"item replace entity (@e\[\S+\]) contents from entity (@[as]\S*) weapon\.mainhand$", line)
        if m:
            import copy
            src = self.select(m.group(2), ctx)
            for e in self.select(m.group(1), ctx):
                e.nbt["item"] = copy.deepcopy(src[0].nbt.get("mainhand")) if src else None
            return 1
        m = re.match(r"kill (@e\[type=minecraft:item_display\S*\])$", line)
        if m:
            for e in self.select(m.group(1), ctx):
                self.ents.remove(e)
            return 1
        m = re.match(r"tag (\S+) (add|remove) (\S+)$", line)
        if m:
            for e in self.select(m.group(1), ctx):
                tags = e.nbt.setdefault("Tags", [])
                if m.group(2) == "add" and m.group(3) not in tags:
                    tags.append(m.group(3))
                elif m.group(2) == "remove" and m.group(3) in tags:
                    tags.remove(m.group(3))
            return 1
        m = re.match(r"data modify (entity|storage) (\S+) (\S+) set string (entity|storage) (\S+) (\S+)( -?\d+)?( -?\d+)?$", line)
        if m:
            v = self.get_path(self.src(m.group(4), m.group(5), ctx), m.group(6))
            if v is None:
                return 0
            from util import snbt
            s = v if isinstance(v, str) else snbt(v)
            a = int(m.group(7)) if m.group(7) else 0
            b = int(m.group(8)) if m.group(8) else len(s)
            self.set_path(self.src(m.group(1), m.group(2), ctx), m.group(3), s[a:b], "set")
            return 1
        m = re.match(r"data remove (entity|storage) (\S+) ([A-Za-z0-9_.]+)$", line)
        if m:
            toks = self.split_path(m.group(3))
            parent = self.get_path(self.src(m.group(1), m.group(2), ctx), ".".join(v for _, v in toks[:-1])) if len(toks) > 1 \
                else self.src(m.group(1), m.group(2), ctx)
            if isinstance(parent, dict) and toks[-1][1] in parent:
                del parent[toks[-1][1]]
                return 1
            return 0
        m = re.match(r"scoreboard players reset (\S+) (\S+)$", line)
        if m:
            h = ctx if m.group(1) == "@s" else m.group(1)
            self.scores.pop((h.key if isinstance(h, Ent) else h, m.group(2)), None)
            return 1
        if line == "time query time":
            return self.daytime
        if line.startswith("dialog show "):
            self.dialogs.append(line)
            return 1
        m = re.match(r"data remove (entity|storage) (\S+) (\S+)\[(-?\d+)\]$", line)
        if m:
            lst = self.get_path(self.src(m.group(1), m.group(2), ctx), m.group(3))
            if isinstance(lst, list) and -len(lst) <= int(m.group(4)) < len(lst):
                del lst[int(m.group(4))]
                return 1
            return 0
        m = re.match(r"data modify (entity|storage) (\S+) (\S+) (set|append|prepend|merge) value (.*)$", line)
        if m:
            root, val = self.src(m.group(1), m.group(2), ctx), parse_snbt_full(m.group(5))
            if m.group(4) == "set" and self.get_path(root, m.group(3)) == val:
                return 0                        # unchanged: the command fails (store success 0)
            self.set_path(root, m.group(3), val, m.group(4))
            return 1
        m = re.match(r"data modify (entity|storage) (\S+) (\S+) (set|append|prepend|merge) from (entity|storage) (\S+) (\S+)$", line)
        if m:
            v = self.get_path(self.src(m.group(5), m.group(6), ctx), m.group(7))
            if v is None:
                return 0
            import copy
            if m.group(7).endswith("[]"):       # append from a whole list: each element
                for x in v:
                    self.set_path(self.src(m.group(1), m.group(2), ctx), m.group(3), copy.deepcopy(x), m.group(4))
                return len(v)
            self.set_path(self.src(m.group(1), m.group(2), ctx), m.group(3), copy.deepcopy(v), m.group(4))
            return 1
        if line.startswith("tellraw "):
            self.msgs.append(line)
            return 1
        if line.startswith(("playsound", "title", "particle", "tag ", "kill", "damage", "effect")):
            return 1
        if line.startswith("execute as @e"):
            return 1
        raise NotImplementedError(line[:100])


def render_plain(comps):
    return "".join(c.get("text", "") for c in comps)


def render_ansi(comps):
    col = {"green": "\x1b[92m", "dark_gray": "\x1b[90m", "gray": "\x1b[37m", "aqua": "\x1b[96m", "yellow": "\x1b[93m", "gold": "\x1b[33m"}
    out = ""
    for c in comps:
        out += col.get(c.get("color"), "\x1b[0m") + c.get("text", "") + "\x1b[0m"
    return out


if __name__ == "__main__":
    from gen_dp import EXAMPLES, prog, rung, cell, coil
    NO_ = lambda k, n: cell(2, k, n)
    NF_ = lambda k, n: cell(3, k, n)
    vm = VM()
    vm.run_function("elec:init/tables", None)
    for c in (2, 4, 8, 10, 20, 40, 90, 100, 360, 1000, 10000, 100000):
        vm.ss(f"#{c}", "elec", c, None)
    I = lambda vm, plc, n, v: vm.ss(f"n1i{n}", "elec.in", v, plc)

    def new_plc(program):
        import copy
        idx = [e[2] for e in EXAMPLES].index(program)
        plc = Ent({"net": 1, "ch": 0, "p": copy.deepcopy(vm.storage["elec:tok"][f"ex{idx + 1}"])})
        plc.nbt["Tags"] = ["elec.api"]
        vm.run_function("elec:plc/clear", plc)
        for N in range(1, 17):
            for c in range(16):
                vm.ss(f"n{N}i{c}", "elec.in", 0, plc)
        return plc

    def scan(plc, n=1):
        for _ in range(n):
            vm.run_function("elec:plc/read", plc, {"net": 1})
            vm.run_function("elec:plc/scan", plc)

    def Q(plc, n):
        return vm.gs("@s", f"elec.v1{n}", plc)

    fails = 0

    def check(cond, msg):
        global fails
        print(("  OK  " if cond else "  FAIL  ") + msg)
        if not cond:
            fails += 1

    print("Ex1 start/stop self-holding")
    plc = new_plc(EXAMPLES[0][2])
    I(vm, plc, 1, 1); I(vm, plc, 2, 1)
    scan(plc, 2)
    check(Q(plc, 0) == 0 and Q(plc, 2) == 1, "at rest: motor stopped, red light")
    I(vm, plc, 0, 1); scan(plc, 3); I(vm, plc, 0, 0); scan(plc, 5)
    check(Q(plc, 0) == 1 and Q(plc, 1) == 1 and Q(plc, 2) == 0, "start pulse: self-holding")
    I(vm, plc, 1, 0); scan(plc, 2); I(vm, plc, 1, 1); scan(plc, 3)
    check(Q(plc, 0) == 0, "stop (NC open): motor stops and stays stopped")
    I(vm, plc, 0, 1); scan(plc, 2); I(vm, plc, 0, 0); I(vm, plc, 2, 0); scan(plc, 2)
    check(Q(plc, 0) == 0, "emergency stop cuts")

    print("Ex2 forward/reverse")
    plc = new_plc(EXAMPLES[1][2])
    I(vm, plc, 1, 1); I(vm, plc, 2, 1)
    I(vm, plc, 0, 1); scan(plc, 2); I(vm, plc, 0, 0); scan(plc, 2)
    check(Q(plc, 0) == 1 and Q(plc, 1) == 0, "forward")
    I(vm, plc, 3, 1); scan(plc, 3); I(vm, plc, 3, 0)
    check(Q(plc, 0) == 1 and Q(plc, 1) == 0, "interlock: reverse refused while forward")
    I(vm, plc, 1, 0); scan(plc, 2); I(vm, plc, 1, 1)
    I(vm, plc, 3, 1); scan(plc, 2); I(vm, plc, 3, 0); scan(plc, 2)
    check(Q(plc, 0) == 0 and Q(plc, 1) == 1, "after stop: reverse")

    print("Ex3 star-delta")
    plc = new_plc(EXAMPLES[2][2])
    I(vm, plc, 1, 1); I(vm, plc, 2, 1)
    I(vm, plc, 0, 1); scan(plc, 2); I(vm, plc, 0, 0); scan(plc, 10)
    check(Q(plc, 0) == 1 and Q(plc, 1) == 1 and Q(plc, 2) == 0, "star during the timer")
    scan(plc, 100)
    check(Q(plc, 0) == 1 and Q(plc, 1) == 0 and Q(plc, 2) == 1, "delta after 5 s")

    print("Ex4 flasher")
    plc = new_plc(EXAMPLES[3][2])
    I(vm, plc, 4, 1)
    seq = []
    for _ in range(80):
        scan(plc)
        seq.append(Q(plc, 0))
    trans = sum(1 for a, b in zip(seq, seq[1:]) if a != b)
    on = sum(seq)
    check(trans >= 6 and 30 <= on <= 50, f"flashing ({trans} transitions, {on}/80 ticks at 1)")

    print("Ex5 stairwell timer (S/R)")
    plc = new_plc(EXAMPLES[4][2])
    I(vm, plc, 0, 1); scan(plc, 2); I(vm, plc, 0, 0); scan(plc, 10)
    check(Q(plc, 0) == 1, "light on")
    scan(plc, 600)
    check(Q(plc, 0) == 0, "off after 30 s")

    print("Ex6 conveyor + counter")
    plc = new_plc(EXAMPLES[5][2])
    I(vm, plc, 1, 1)
    I(vm, plc, 0, 1); scan(plc, 2); I(vm, plc, 0, 0); scan(plc, 2)
    check(Q(plc, 0) == 1, "conveyor running")
    for k in range(5):
        I(vm, plc, 4, 1); scan(plc, 3); I(vm, plc, 4, 0); scan(plc, 3)
    check(Q(plc, 0) == 0 and Q(plc, 1) == 1, "5 parts: conveyor stopped, batch-complete light")
    I(vm, plc, 3, 1); scan(plc, 2); I(vm, plc, 3, 0); scan(plc, 2)
    check(Q(plc, 1) == 0 and Q(plc, 0) == 1, "counter reset: restarts")

    print("Ex7 impulse relay two-way")
    plc = new_plc(EXAMPLES[6][2])
    scan(plc, 2)
    check(Q(plc, 0) == 0, "at rest: off")
    I(vm, plc, 0, 1); scan(plc, 4); I(vm, plc, 0, 0); scan(plc, 4)
    check(Q(plc, 0) == 1, "I1 pulse: on")
    I(vm, plc, 1, 1); scan(plc, 4); I(vm, plc, 1, 0); scan(plc, 4)
    check(Q(plc, 0) == 0, "I2 pulse (other end): off")
    I(vm, plc, 1, 1); scan(plc, 30)
    check(Q(plc, 0) == 1, "held press: toggles only once")

    print("16 inputs / outputs")
    plc = new_plc(EXAMPLES[6][2])
    from util import snbt as _snbt
    plc.nbt["data"]["p"]["r1"] = parse_snbt_full(_snbt(rung([NO_(0, 11), NF_(0, 15)], None, coil(1, 1, 14))))
    scan(plc, 2)
    check(Q(plc, 14) == 0, "I12 at 0: Q15 off")
    I(vm, plc, 11, 1); scan(plc, 2)
    check(Q(plc, 14) == 1, "I12 at 1 (contact NO I12, NC i16): Q15 on")
    I(vm, plc, 15, 1); scan(plc, 2)
    check(Q(plc, 14) == 0, "I16 at 1 opens the NC contact: Q15 off")
    vm.run_function("elec:plc/pub", plc, {"net": 3})
    I(vm, plc, 15, 0); scan(plc, 2); vm.run_function("elec:plc/pub", plc, {"net": 3})
    check(vm.gs("n3q14", "elec.out", None) == 1 and vm.gs("n3q0", "elec.out", None) == 0, "Q15 published on network 3 (n3q14)")

    print("Automatic branch links")
    import copy
    pc = Ent({"net": 1, "p": copy.deepcopy(vm.storage["elec:tok"]["empty"])})
    pc.nbt["data"]["p"]["r0"]["b3"] = {"t": 2, "k": 1, "n": 0}
    vm.storage.setdefault("elec:ui", {})["s"] = {"r": 0}
    vm.run_function("elec:ui/autolink", pc, {"r": 0})
    r0 = pc.nbt["data"]["p"]["r0"]
    check([r0[f"l{i}"] for i in range(6)] == [0, 0, 1, 1, 0, 0], "single contact in column 3 -> links 2 and 3")
    pc.nbt["data"]["p"]["r0"]["b4"] = {"t": 1, "k": 0, "n": 0}
    pc.nbt["data"]["p"]["r0"]["b5"] = {"t": 2, "k": 0, "n": 4}
    vm.run_function("elec:ui/autolink", pc, {"r": 0})
    check([r0[f"l{i}"] for i in range(6)] == [0, 0, 1, 0, 0, 1], "group in columns 3-5 -> links 2 and 5")

    print("Screen rendering (ex1 online)")
    plc = new_plc(EXAMPLES[0][2])
    I(vm, plc, 1, 1); I(vm, plc, 2, 1); I(vm, plc, 0, 1); scan(plc, 3)
    vm.ss("#live", "elec", 1, plc)
    vm.ss("#cnt", "elec", 0, plc)
    vm.storage["elec:scr"] = {"out": [{"text": "AutoLadder · API n°1 · ● EN LIGNE\n"}]}
    vm.run_function("elec:scr/rungs", plc)
    print(render_ansi(vm.storage["elec:scr"]["out"]))
    with open(BUILD + "/rendu_ex1.json", "w") as f:
        json.dump(vm.storage["elec:scr"]["out"], f, ensure_ascii=False)
    print("Rendering (ex3 star-delta offline)")
    plc = new_plc(EXAMPLES[2][2])
    vm.ss("#live", "elec", 0, plc)
    vm.storage["elec:scr"] = {"out": [{"text": ""}]}
    vm.run_function("elec:scr/rungs", plc)
    print(render_plain(vm.storage["elec:scr"]["out"]))
    widths = {len(l) for l in render_plain(vm.storage["elec:scr"]["out"]).split("\n") if l}
    print("line widths:", widths)

    print("UI decoding (digits)")
    vm.ss("#val", "elec", 1314, None)
    vm.run_function("elec:ui/digits", None)
    check([vm.gs(f"#d{i}", "elec", None) for i in range(4)] == [4, 1, 3, 1], "1314 -> d0..d3")
    print("failures:", fails)
    sys.exit(1 if fails else 0)
