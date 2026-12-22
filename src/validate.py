# -*- coding: utf-8 -*-
"""Offline validation of the datapack against the Brigadier tree of a Minecraft version (mcmeta).

    python3 src/validate.py [datapack dir]        ELEC_MC=26.3 (default 26.4) picks ref/<version>/"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import BUILD, REF
import json, os, re, sys

MC = os.environ.get("ELEC_MC", "26.4")
REFV = os.path.join(REF, MC)
TREE = json.load(open(REFV + "/commands.json"))
REG = json.load(open(REFV + "/registries.json"))
BLOCKS = json.load(open(REFV + "/blocks.json"))


# Before 26.4 the tree used "parser" + "properties": convert it to the 26.4 "argument" form.
_OLD = {"brigadier:bool": "minecraft:bool", "brigadier:double": "minecraft:double", "brigadier:float": "minecraft:float",
        "brigadier:integer": "minecraft:integer", "brigadier:long": "minecraft:long",
        "minecraft:resource_key": "minecraft:resource", "minecraft:resource_or_tag_key": "minecraft:resource_or_tag"}


def _norm(node):
    for c in node.get("children", {}).values():
        if c.get("type") == "argument" and "parser" in c:
            p, props = c.pop("parser"), c.pop("properties", {})
            a = {"type": _OLD.get(p, p)}
            if p == "brigadier:string":
                a["type"] = {"greedy": "minecraft:greedy_string", "phrase": "minecraft:quoted_string", "word": "minecraft:word"}[props["type"]]
            elif p == "minecraft:entity":
                a.update(players_only=props["type"] == "players", single_result=props["amount"] == "single")
            elif p == "minecraft:score_holder":
                a["multiple"] = props["amount"] == "multiple"
            else:
                a.update(props)
            c["argument"] = a
        _norm(c)


_norm(TREE)
ROOT = sys.argv[1] if len(sys.argv) > 1 else BUILD + "/ElectricienRealiste_DP"


class PErr(Exception):
    pass


# ------------------------------------------------------------------ SNBT
WS = " \t"


def skip_ws(s, i):
    while i < len(s) and s[i] in WS:
        i += 1
    return i


UNQ = re.compile(r"[0-9A-Za-z_\-.+]+")
NUM = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?[bBsSlLfFdD]?$")


def snbt_value(s, i):
    i = skip_ws(s, i)
    if i >= len(s):
        raise PErr("SNBT: unexpected end")
    c = s[i]
    if c == "{":
        i += 1
        out = {}
        i = skip_ws(s, i)
        if i < len(s) and s[i] == "}":
            return out, i + 1
        while True:
            i = skip_ws(s, i)
            key, i = snbt_key(s, i)
            i = skip_ws(s, i)
            if i >= len(s) or s[i] != ":":
                raise PErr(f"SNBT: ':' expected after key {key!r} at {i}: {s[max(0,i-30):i+30]!r}")
            val, i = snbt_value(s, i + 1)
            out[key] = val
            i = skip_ws(s, i)
            if i < len(s) and s[i] == ",":
                i += 1
                continue
            if i < len(s) and s[i] == "}":
                return out, i + 1
            raise PErr(f"SNBT: ',' or '}}' expected at {i}: {s[max(0,i-40):i+40]!r}")
    if c == "[":
        i += 1
        i = skip_ws(s, i)
        if s[i:i + 2] in ("B;", "I;", "L;"):
            i += 2
        out = []
        i = skip_ws(s, i)
        if s[i] == "]":
            return out, i + 1
        while True:
            v, i = snbt_value(s, i)
            out.append(v)
            i = skip_ws(s, i)
            if s[i] == ",":
                i += 1
                continue
            if s[i] == "]":
                return out, i + 1
            raise PErr(f"SNBT: ',' or ']' expected at {i}: {s[max(0,i-30):i+30]!r}")
    if c in "\"'":
        return snbt_string(s, i)
    m = UNQ.match(s, i)
    if not m:
        raise PErr(f"SNBT: invalid value at {i}: {s[i:i+30]!r}")
    tok = m.group(0)
    if NUM.match(tok):
        t = tok[-1].lower()
        if t in "bslfd":
            body = tok[:-1]
        else:
            body = tok
        return (float(body) if any(ch in body for ch in ".eE") else int(body)), m.end()
    if tok in ("true", "false"):
        return tok == "true", m.end()
    return tok, m.end()


def snbt_string(s, i):
    q = s[i]
    i += 1
    out = []
    while i < len(s):
        ch = s[i]
        if ch == "\\":
            nx = s[i + 1]
            if nx not in "\\\"'nrtbfsuUxN":
                raise PErr(f"SNBT: invalid escape \\{nx}")
            out.append({"n": "\n"}.get(nx, nx))
            i += 2
            continue
        if ch == q:
            return "".join(out), i + 1
        out.append(ch)
        i += 1
    raise PErr("SNBT: unclosed string")


def snbt_key(s, i):
    if s[i] in "\"'":
        return snbt_string(s, i)
    m = UNQ.match(s, i)
    if not m:
        raise PErr(f"SNBT: invalid key at {i}: {s[i:i+20]!r}")
    return m.group(0), m.end()


def parse_snbt_full(s):
    v, i = snbt_value(s, 0)
    if skip_ws(s, i) != len(s):
        raise PErr("SNBT: trailing data")
    return v


# ------------------------------------------------------------------ helpers
def word(s, i, pat=r"[^\s]+"):
    m = re.compile(pat).match(s, i)
    if not m or m.end() == i:
        raise PErr(f"word expected at {i}: {s[i:i+20]!r}")
    return m.group(0), m.end()


def balanced(s, i, open_c, close_c):
    depth = 0
    q = None
    j = i
    while j < len(s):
        ch = s[j]
        if q:
            if ch == "\\":
                j += 2
                continue
            if ch == q:
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == open_c:
            depth += 1
        elif ch == close_c:
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    raise PErr("unbalanced brackets")


RL = r"#?[a-z0-9_.\-]+(:[a-z0-9_.\-/]+)?"
SEL_KEYS = {"type", "tag", "scores", "distance", "dx", "dy", "dz", "x", "y", "z", "limit", "sort", "gamemode",
            "name", "nbt", "predicate", "level", "team", "x_rotation", "y_rotation", "advancements"}
ENTITY_TYPES = set(REG["entity_type"])
ETYPE_TAGS = {"elec:ignore"}
for _d, _, _fs in os.walk(ROOT):           # entity type tags defined by the pack being checked
    _rel = os.path.relpath(_d, ROOT).split(os.sep)
    if len(_rel) >= 4 and _rel[0] == "data" and _rel[2:4] == ["tags", "entity_type"]:
        ETYPE_TAGS |= {_rel[1] + ":" + "/".join(_rel[4:] + [f[:-5]]) for f in _fs if f.endswith(".json")}


def parse_selector_opts(body):
    # body without brackets
    i = 0
    while i < len(body):
        i = skip_ws(body, i)
        m = re.compile(r"[a-z_]+").match(body, i)
        if not m:
            raise PErr(f"selector: invalid option {body[i:i+20]!r}")
        key = m.group(0)
        if key not in SEL_KEYS:
            raise PErr(f"selector: unknown option {key}")
        i = skip_ws(body, m.end())
        if body[i] != "=":
            raise PErr("selector: '=' expected")
        i = skip_ws(body, i + 1)
        if body[i] == "{":
            j = balanced(body, i, "{", "}")
            val = body[i:j]
        else:
            m2 = re.compile(r"!?[^,\]]*").match(body, i)
            j = m2.end()
            val = body[i:j].strip()
        if key == "type":
            v = val.lstrip("!")
            if v.startswith("#"):
                if v[1:] not in ETYPE_TAGS:
                    raise PErr(f"unknown entity tag {v}")
            elif ("minecraft:" + v if ":" not in v else v).replace("minecraft:", "") not in ENTITY_TYPES:
                raise PErr(f"unknown entity type {v}")
        if key == "scores":
            inner = val[1:-1]
            for part in filter(None, inner.split(",")):
                k, _, r = part.partition("=")
                if not re.fullmatch(r"[A-Za-z0-9_.\-+]+", k.strip()) or not re.fullmatch(r"-?\d*(\.\.)?-?\d*", r.strip()):
                    raise PErr(f"invalid scores {part}")
        if key == "nbt":
            parse_snbt_full(val.lstrip("!"))
        if key in ("distance", "level") and not re.fullmatch(r"(-?\d*\.?\d*)(\.\.)?(-?\d*\.?\d*)", val):
            raise PErr(f"invalid range {val}")
        if key == "sort" and val not in ("nearest", "furthest", "random", "arbitrary"):
            raise PErr("invalid sort")
        if key == "gamemode" and val.lstrip("!") not in ("survival", "creative", "adventure", "spectator"):
            raise PErr("invalid gamemode")
        i = skip_ws(body, j)
        if i < len(body):
            if body[i] != ",":
                raise PErr(f"selector: ',' expected: {body[i:i+20]!r}")
            i += 1


def p_entity(s, i, arg):
    if s.startswith("@", i):
        if i + 1 >= len(s) or s[i + 1] not in "parsen":
            raise PErr("invalid selector")
        j = i + 2
        if j < len(s) and s[j] == "[":
            k = balanced(s, j, "[", "]")
            parse_selector_opts(s[j + 1:k - 1])
            j = k
        return j
    w, j = word(s, i, r"[A-Za-z0-9_#\-.+*]+")
    return j


def p_coords(n):
    def f(s, i, arg):
        for k in range(n):
            if k:
                if i >= len(s) or s[i] != " ":
                    raise PErr("missing coordinate")
                i += 1
            m = re.compile(r"[~^]?-?(\d+\.?\d*|\.\d+)?").match(s, i)
            if not m or m.end() == i:
                raise PErr(f"invalid coordinate {s[i:i+10]!r}")
            i = m.end()
        return i
    return f


def p_regex(pat):
    def f(s, i, arg):
        m = re.compile(pat).match(s, i)
        if not m or m.end() == i:
            raise PErr(f"pattern {pat} expected at {s[i:i+20]!r}")
        return m.end()
    return f


def p_snbt(compound_only=False):
    def f(s, i, arg):
        v, j = snbt_value(s, i)
        if compound_only and not isinstance(v, dict):
            raise PErr("compound expected")
        CHECKS.append((arg.get("type"), v))
        return j
    return f


def p_block(s, i, arg):
    m = re.compile(RL).match(s, i)
    if not m:
        raise PErr("block expected")
    bid = m.group(0)
    j = m.end()
    props = {}
    if j < len(s) and s[j] == "[":
        k = balanced(s, j, "[", "]")
        for part in filter(None, s[j + 1:k - 1].split(",")):
            a, _, b = part.partition("=")
            props[a.strip()] = b.strip()
        j = k
    if not bid.startswith("#"):
        full = bid.split(":", 1)[1] if ":" in bid else bid
        if full not in BLOCKS:
            raise PErr(f"unknown block {full}")
        defs = BLOCKS[full][0]
        for a, b in props.items():
            if a not in defs or b not in defs[a]:
                raise PErr(f"invalid property {a}={b} for {full}")
    if j < len(s) and s[j] == "{":
        v, j = snbt_value(s, j)
    return j


def p_item(s, i, arg):
    if s[i] == "*":
        j = i + 1
    else:
        m = re.compile(RL).match(s, i)
        if not m:
            raise PErr("item expected")
        j = m.end()
    if j < len(s) and s[j] == "[":
        k = balanced(s, j, "[", "]")
        inner = s[j + 1:k - 1]
        m2 = re.match(r"(minecraft:)?([a-z_/]+)(~|=)(.*)$", inner)
        if not m2:
            raise PErr(f"invalid item predicate {inner}")
        comp = m2.group(2)
        if m2.group(3) == "~" and comp not in REG["data_component_predicate_type"]:
            raise PErr(f"unknown ~ predicate {comp}")
        parse_snbt_full(m2.group(4))
        j = k
    return j


def p_path(s, i, arg):
    j = i
    while j < len(s) and s[j] != " ":
        if s[j] == "{" and j > i and s[j - 1] in "].":
            raise PErr("NBT path: a {…} filter only follows a name or starts the path (not after [i] or .)")
        if s[j] in "[{":
            j = balanced(s, j, s[j], "]" if s[j] == "[" else "}")
        elif s[j] in "\"'":
            _, j = snbt_string(s, j)
        else:
            j += 1
    if j == i:
        raise PErr("empty NBT path")
    return j


def p_greedy(s, i, arg):
    return len(s)


def p_resource_or_inline(s, i, arg):
    if s[i] == "{":
        v, j = snbt_value(s, i)
        CHECKS.append((arg.get("type"), v))
        return j
    return p_regex(RL)(s, i, arg)


def p_feature(s, i, arg):
    """place feature <configured feature>"""
    j = p_regex(RL)(s, i, arg)
    v = s[i:j]
    if (":" not in v or v.startswith("minecraft:")) and v.split(":")[-1] not in REG["worldgen/feature"]:
        raise PErr(f"{v} absent du registre worldgen/feature")
    return j


def p_resource(s, i, arg):
    """resource id; a vanilla id must exist in its registry (e.g. time query <timeline>)"""
    j = p_regex(RL)(s, i, arg)
    reg, v = arg.get("registry", "").split(":")[-1], s[i:j]
    if reg in REG and (":" not in v or v.startswith("minecraft:")) and v.split(":")[-1] not in REG[reg]:
        raise PErr(f"{v} absent du registre {reg}")
    return j


PARSERS = {
    "minecraft:entity": p_entity, "minecraft:score_holder": p_entity, "minecraft:game_profile": p_entity,
    "minecraft:objective": p_regex(r"[A-Za-z0-9_.\-+]+"), "minecraft:objective_criteria": p_regex(r"[A-Za-z0-9_.\-:]+"),
    "minecraft:integer": p_regex(r"-?\d+"), "minecraft:float": p_regex(r"-?(\d+\.?\d*|\.\d+)"),
    "minecraft:double": p_regex(r"-?(\d+\.?\d*|\.\d+)"),
    "minecraft:int_range": p_regex(r"-?\d*(\.\.)?-?\d*"), "minecraft:float_range": p_regex(r"-?[\d.]*(\.\.)?-?[\d.]*"),
    "minecraft:vec3": p_coords(3), "minecraft:block_pos": p_coords(3), "minecraft:vec2": p_coords(2),
    "minecraft:rotation": p_coords(2), "minecraft:column_pos": p_coords(2),
    "minecraft:block_state": p_block, "minecraft:block_predicate": p_block,
    "minecraft:item_stack": p_item, "minecraft:item_predicate": p_item,
    "minecraft:nbt_compound_tag": p_snbt(True), "minecraft:nbt_tag": p_snbt(), "minecraft:component": p_snbt(),
    "minecraft:nbt_path": p_path, "minecraft:message": p_greedy, "minecraft:greedy_string": p_greedy,
    "minecraft:resource_location": p_regex(RL), "minecraft:function": p_regex(RL), "minecraft:resource": p_resource,
    "minecraft:resource_or_tag": p_regex(RL), "minecraft:dimension": p_regex(RL), "minecraft:loot_table": p_resource_or_inline,
    "minecraft:loot_predicate": p_resource_or_inline, "minecraft:loot_modifier": p_resource_or_inline,
    "minecraft:dialog": p_resource_or_inline, "minecraft:feature": p_feature,
    "minecraft:particle": p_regex(RL + r"(\{[^ ]*\})?"), "minecraft:entity_anchor": p_regex(r"(feet|eyes)"),
    "minecraft:swizzle": p_regex(r"[xyz]{1,3}"), "minecraft:operation": p_regex(r"(\+=|-=|\*=|/=|%=|=|<|>|><)"),
    "minecraft:item_slot": p_regex(r"[a-z_.0-9*]+"), "minecraft:slot_source": p_regex(r"[a-z_.0-9*]+"),
    "minecraft:gamemode": p_regex(r"(survival|creative|adventure|spectator)"), "minecraft:bool": p_regex(r"(true|false)"),
    "minecraft:time": p_regex(r"\d+(\.\d+)?[dst]?"), "minecraft:word": p_regex(r"[A-Za-z0-9_.\-+]+"),
    "minecraft:team": p_regex(r"[A-Za-z0-9_.\-+]+"), "minecraft:uuid": p_regex(r"[0-9a-f\-]+"),
}
CHECKS = []


def parse_node_children(node, s, i, path):
    """Tries the children of node from s[i]. Returns True if a branch consumes the whole line."""
    children = node.get("children", {})
    if i >= len(s):
        return node.get("executable", False)
    if s[i] != " ":
        return False
    i += 1
    errs = []
    # literals first
    for name, ch in children.items():
        if ch["type"] == "literal":
            if s.startswith(name, i) and (i + len(name) == len(s) or s[i + len(name)] == " "):
                if follow(ch, s, i + len(name), path + [name]):
                    return True
    for name, ch in children.items():
        if ch["type"] == "argument":
            p = PARSERS.get(ch["argument"]["type"])
            if p is None:
                errs.append(f"parseur absent {ch['argument']['type']}")
                continue
            snap = len(CHECKS)
            try:
                j = p(s, i, ch["argument"])
            except (PErr, IndexError, ValueError) as e:
                LAST_ERR.append(f"{'/'.join(path)} <{name}>: {e}")
                del CHECKS[snap:]
                continue
            if follow(ch, s, j, path + [f"<{name}>"]):
                return True
            del CHECKS[snap:]
    return False


LAST_ERR = []


def follow(node, s, i, path):
    if "redirect" in node:
        target = TREE
        for p in node["redirect"]:
            target = target["children"][p]
        if i >= len(s):
            return node.get("executable", False)
        return parse_node_children(target, s, i, path)
    if node["type"] == "literal" and not node.get("children") and "executable" not in node:
        # 'run' -> racine
        if i >= len(s):
            return False
        return parse_root(s, i + 1)
    return parse_node_children(node, s, i, path)


def parse_root(s, i=0):
    m = re.compile(r"[a-z\-]+").match(s, i)
    if not m:
        return False
    cmd = m.group(0)
    if cmd not in TREE["children"]:
        LAST_ERR.append(f"commande inconnue {cmd}")
        return False
    return follow(TREE["children"][cmd], s, m.end(), [cmd])


# validation of block_display block_state values inside SNBT
def check_block_states(v):
    if isinstance(v, dict):
        bs = v.get("block_state")
        if isinstance(bs, dict):
            # since 26.3 a block state is {id:..., properties:{...}}: the old {Name:...} decodes to air
            if "id" not in bs:
                raise PErr(f"block_state without 'id' (renders as air): {bs}")
            n = bs["id"].split(":", 1)[-1]
            if n not in BLOCKS:
                raise PErr(f"unknown block_state {bs['id']}")
        for x in v.values():
            check_block_states(x)
    elif isinstance(v, list):
        for x in v:
            check_block_states(x)


# ------------------------------------------------------------------ dialogs
DIALOG_COMMON = {"type", "title", "external_title", "body", "inputs", "can_close_with_escape", "pause", "after_action"}
DIALOG_TYPES = {"notice": {"action"}, "confirmation": {"yes", "no"}, "multi_action": {"actions", "exit_action", "columns"},
                "dialog_list": {"dialogs", "exit_action", "columns", "button_width"}, "server_links": {"exit_action", "columns", "button_width"}}
ACTION_FIELDS = {"run_command": {"command"}, "suggest_command": {"command"}, "show_dialog": {"dialog"},
                 "open_url": {"url"}, "change_page": {"page"}, "copy_to_clipboard": {"value"},
                 "dynamic/run_command": {"template"}, "dynamic/custom": {"id", "additions"}, "custom": {"id", "payload"}}
INPUT_FIELDS = {"text": {"width", "label", "label_visible", "initial", "max_length", "multiline"},
                "boolean": {"label", "initial", "on_true", "on_false"},
                "single_option": {"label", "label_visible", "width", "options"},
                "number_range": {"label", "label_format", "width", "start", "end", "initial", "step"}}


def strip_ns(t):
    return t.split(":", 1)[1] if ":" in t else t


def check_button(b, where):
    if not isinstance(b, dict):
        raise PErr(f"{where}: button is not a compound")
    extra = set(b) - {"label", "tooltip", "width", "action"}
    if extra:
        raise PErr(f"{where}: unknown fields {extra}")
    if "label" not in b:
        raise PErr(f"{where}: missing label")
    if "action" in b:
        a = b["action"]
        t = strip_ns(a["type"])
        if t not in ACTION_FIELDS:
            raise PErr(f"{where}: unknown action {t}")
        extra = set(a) - {"type"} - ACTION_FIELDS[t]
        if extra:
            raise PErr(f"{where}: unknown action fields {extra}")
        if t == "run_command":
            cmd = a["command"].lstrip("/")
            LAST_ERR.clear()
            if not parse_root(cmd):
                raise PErr(f"{where}: invalid command {cmd!r}")
        if t == "show_dialog":
            DIALOG_REFS.add(a["dialog"])


DIALOG_REFS = set()


def check_dialog(d, where):
    if not isinstance(d, dict):
        return
    t = strip_ns(d.get("type", "?"))
    if t not in DIALOG_TYPES:
        raise PErr(f"{where}: unknown dialog type {t}")
    extra = set(d) - DIALOG_COMMON - DIALOG_TYPES[t]
    if extra:
        raise PErr(f"{where}: unknown fields {extra}")
    if "title" not in d:
        raise PErr(f"{where}: missing title")
    if t == "multi_action":
        for k, b in enumerate(d["actions"]):
            check_button(b, f"{where}.actions[{k}]")
    for key in ("yes", "no", "action", "exit_action"):
        if key in d:
            check_button(d[key], f"{where}.{key}")
    bodies = d.get("body", [])
    if isinstance(bodies, dict):
        bodies = [bodies]
    for b in bodies:
        bt = strip_ns(b["type"])
        if bt == "plain_message":
            if set(b) - {"type", "contents", "width"}:
                raise PErr(f"{where}: unknown body fields")
    for inp in d.get("inputs", []):
        it = strip_ns(inp["type"])
        extra = set(inp) - {"type", "key"} - INPUT_FIELDS[it]
        if extra:
            raise PErr(f"{where}: unknown input fields {extra}")
        if not re.fullmatch(r"[A-Za-z0-9_]+", inp["key"]):
            raise PErr(f"{where}: invalid input key")
        if it == "single_option":
            if not isinstance(inp["options"], list) or not inp["options"]:
                raise PErr(f"{where}: empty options")
            for o in inp["options"]:
                if set(o) - {"id", "display", "initial"}:
                    raise PErr(f"{where}: unknown option fields")


# ------------------------------------------------------------------ loot tables / predicates
# Since 26.3 a loot modifier is {"type": ...} under "modifier", and a predicate is {"type": ...} under "condition".
# The old keys are not rejected by the game: they are silently ignored, so the item comes out bare.
LEGACY_LOOT_KEYS = {"functions": "modifier", "function": "type", "conditions": "condition"}


def check_loot_format(o):
    if isinstance(o, dict):
        for k, new in LEGACY_LOOT_KEYS.items():
            if k in o:
                raise PErr(f"pre-26.3 key '{k}' (ignored by the game, use '{new}'): {json.dumps(o)[:120]}")
        if isinstance(o.get("condition"), str):
            raise PErr(f"pre-26.3 predicate (use 'type'): {json.dumps(o)[:120]}")
        for v in o.values():
            check_loot_format(v)
    elif isinstance(o, list):
        for v in o:
            check_loot_format(v)


# ------------------------------------------------------------------ macros
SAMPLE = {"t": "2", "k": "1", "n": "3", "net": "1", "ch": "0", "r": "0", "x": "a", "c": "1", "pre": "10", "p": "0",
          "dst": "r.a1", "row": "A", "a": "txt", "b": "txt", "rn": "1", "st": "RUN", "xl": "ligne", "title": "Titre",
          "tpl": "trigger elec.cell set 1$(t)", "body": '[{text:"x"},{text:"y",color:"green"}]', "ax": "1", "ay": "5",
          "px": "5", "py": "0", "tr": "1", "s": "cal", "v": "16", "d": "30", "cal": "16", "icu": "6000", "ir": "225",
          "i": "0", "l": "12"}
for i in range(6):
    SAMPLE[f"l{i}"] = "1"
for v in ("ot", "ok", "on", "op", "onet", "och"):
    SAMPLE[v] = '[{id:"0",display:"x",initial:1b},{id:"1",display:"y"}]'
for i in range(8):
    SAMPLE[f"q{i}"] = "( ) %Q0.0"
BTN = '{label:{text:"I1",color:"white"},width:42,tooltip:"x",action:{type:"minecraft:run_command",command:"trigger elec.ui set 9"}}'
SAMPLE.setdefault("f", "elec:place/run")      # function name passed to a macro (hopital:interne/el)
SAMPLE.update({"kv": "6", "kd": "9", "cd": "12"})   # server racks (1.8): kVA, tenths, countdown
SAMPLE["g"] = "[" + BTN + "," + BTN + "]"
# industrial: starters, drives, feeders
SAMPLE.update({"im": "330", "id": "1", "ys": "5", "o": "fbm", "m": "2", "fb": "0", "rv": "3", "dep": "0", "fa": "0", "rp": "10", "hz": "50",
               "u": "Éclairage"})
SAMPLE["acts"] = "[" + BTN + "]"
SAMPLE.update({"i": "0", "j": "8", "hint": "Indice", "lv": "en ligne", "c1": "1", "cal": "16", "tr": "1", "kw": "12",
               "kva": "50", "src": "1", "txt": "HTA 20 kV"})
for c in ("ia", "ja", "ib", "jb", "ic", "jc", "na", "nb", "ph"):     # phase currents (three-phase boards)
    SAMPLE[c] = "3"
for c in ("a1", "a2", "a3", "a4", "a5", "b1", "b2", "b3", "b4", "b5", "q"):
    SAMPLE[c] = "] [ %I0.0"
# sub-distribution boards (1.4)
SAMPLE.update({"un": "1", "uk": "TGBT"})
# MV cells and remote control (1.3)
SAMPLE.update({"lk": "11", "ck": "1012", "nx": "hb2", "lp": "2", "ua": "20", "ub": "5", "ra": "15", "rb": "0", "h1": "0", "h2": "8",
               "m1": "3", "m2": "0", "msg": "PS1 : ouverture", "h": "hq", "xo": "31", "xf": "41", "go": "31", "co": "2111", "cf": "4111",
               "bd": '[{type:"minecraft:plain_message",width:320,contents:{text:"x"}}]',
               "ac": '[{label:{text:"x"},width:150,action:{type:"minecraft:run_command",command:"trigger elec.acr set 1"}}]'})
# installation diagram (1.5)
SAMPLE.update({"B": '[{type:"minecraft:plain_message",width:330,contents:{text:"x",extra:[{text:"y",font:"elec:mono"}]}}]',
               "A": "[" + BTN + "," + BTN + "]", "cmd": "/trigger elec.sch set 12", "uid": "12", "cn": "2",
               "I": '{type:"minecraft:text",key:"n",label:"Nom",width:220,max_length:24}'})
# electric UI kit (1.6): dialog title, close label, gauge segments lit
SAMPLE.update({"T": '{text:"",extra:[{text:"x",font:"elec:ui"},{text:"SCHÉMA",font:"elec:big",color:"#FFCC1A"}]}',
               "X": '"Fermer"', "gn": "5",
               "hb": '{type:"minecraft:plain_message",width:350,contents:{text:"",extra:[{text:"x",font:"elec:mono"}]}}'})

# primary substation, HV side (1.7)
SAMPLE.update({"ps": "1", "chg": "78", "tap": "9", "ih": "302", "mv": "6", "pa": "24", "pb": "1", "qa": "8", "qb": "2", "qs": "−",
               "za": "62", "zb": "1", "ka": "20", "kb": "5", "c1": "0", "c2": "93", "cp": ""})
# hospital backup power (1.7)
SAMPLE.update({"sg": "4", "mo": "AUTO", "cd": "6", "pct": "45", "fu": "87", "amp": "162", "mn": "12", "b": "93", "hu": "1", "hx": "4",
               "kw": "90", "un": "1"})
# number registry (1.7): a tellraw line built in storage
SAMPLE.update({"rl": '[{text:"  Tableaux : ",color:"gray"},{text:"1 ",color:"yellow"}]'})


def subst(line, fname):
    def rep(m):
        k = m.group(1)
        if k not in SAMPLE:
            raise PErr(f"unknown macro variable {k}")
        v = SAMPLE[k]
        if fname.endswith("ui/wlink") and k.startswith("l"):
            v = "1"
        if fname.endswith("ui/cfg_cal") and k == "a":
            v = "16"
        return v
    return re.sub(r"\$\(([A-Za-z0-9_]+)\)", rep, line)


# ------------------------------------------------------------------ main
def main():
    n_lines = 0
    errors = []
    funcs = set()
    v_called = set()                       # functions called "with storage elec:scr v"
    refs = []
    for dp, _, files in os.walk(os.path.join(ROOT, "data")):
        for f in files:
            if f.endswith(".mcfunction"):
                rel = os.path.relpath(os.path.join(dp, f), ROOT)
                ns = rel.split(os.sep)[1]
                name = ns + ":" + "/".join(rel.split(os.sep)[3:])[:-11]
                funcs.add(name)
                v_called.update(re.findall(r"function (elec:[a-z0-9_/]+) with storage elec:scr v(?![.\w])",
                                           open(os.path.join(dp, f), encoding="utf-8").read()))
    for dp, _, files in os.walk(os.path.join(ROOT, "data")):
        for f in files:
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, ROOT)
            if f.endswith(".json"):
                try:
                    obj = json.load(open(full, encoding="utf-8"))
                except Exception as e:
                    errors.append(f"{rel}: JSON {e}")
                    continue
                if "/dialog/" in rel and "/tags/" not in rel:
                    try:
                        check_dialog(obj, rel)
                    except PErr as e:
                        errors.append(f"{rel}: {e}")
                # tags: every vanilla tag / id they reference must exist (a missing reference voids the whole tag)
                m_tag = re.match(r"data[\\/](\w+)[\\/]tags[\\/](\w+)[\\/]", rel)
                if m_tag and m_tag.group(2) in ("block", "item", "entity_type"):
                    kind = m_tag.group(2)
                    for v in obj.get("values", []):
                        v = v["id"] if isinstance(v, dict) else v
                        if v.startswith("#minecraft:") and v[11:] not in REG.get("tag/" + kind, []):
                            errors.append(f"{rel}: tag inexistant {v}")
                        elif v.startswith("minecraft:") and v[10:] not in REG[kind]:
                            errors.append(f"{rel}: {kind} inexistant {v}")
                if ("/loot_table/" in rel or "/predicate/" in rel) and "/tags/" not in rel:
                    try:
                        check_loot_format(obj)
                    except PErr as e:
                        errors.append(f"{rel}: {e}")
                continue
            if not f.endswith(".mcfunction"):
                continue
            fname = "elec:" + "/".join(rel.split(os.sep)[3:])[:-11]
            has_macro = False
            # macro arguments are bound when the function is called: writing v.K inside the function that reads $(K)
            # comes too late, the call fails ("missing argument") and the whole function is skipped without a word
            body = open(full, encoding="utf-8").read() if fname in v_called else ""
            used = set(re.findall(r"\$\(([a-z_]+)\)", "\n".join(l for l in body.split("\n") if l.startswith("$"))))
            for k in sorted(used & set(re.findall(r"data modify storage elec:scr v\.([a-z_]+) set", body))):
                errors.append(f"{fname}: $({k}) lu par la macro mais v.{k} écrit dans la même fonction (trop tard)")
            for ln, line in enumerate(open(full, encoding="utf-8").read().split("\n"), 1):
                if not line.strip() or line.startswith("#"):
                    continue
                n_lines += 1
                if line.startswith("$"):
                    has_macro = True
                    if "$(" not in line:
                        errors.append(f"{fname}:{ln}: ligne macro sans variable")
                    try:
                        line = subst(line[1:], fname)
                    except PErr as e:
                        errors.append(f"{fname}:{ln}: {e}")
                        continue
                elif "$(" in line and "tpl" not in fname and "init/tables" not in fname and "template:" not in line:
                    errors.append(f"{fname}:{ln}: $( dans une ligne non macro")
                LAST_ERR.clear()
                CHECKS.clear()
                ok = parse_root(line)
                if not ok:
                    errors.append(f"{fname}:{ln}: INVALIDE: {line[:160]}\n      -> {LAST_ERR[-3:]}")
                    continue
                for m in re.finditer(r"(?:^| )function (elec:[a-z0-9_/]+)", line):
                    if m.group(1) not in funcs and os.path.isdir(os.path.join(ROOT, "data", "elec")):
                        errors.append(f"{fname}:{ln}: fonction inexistante {m.group(1)}")   # another pack: elec is a dependency
                for m in re.finditer(r"loot (?:give @s|spawn ~ ~ ~) loot (elec:[a-z0-9_/]+)", line):
                    p = os.path.join(ROOT, "data/elec/loot_table", m.group(1).split(":")[1] + ".json")
                    if not os.path.exists(p):
                        errors.append(f"{fname}:{ln}: loot table inexistante {m.group(1)}")
                for m in re.finditer(r"dialog show @s (elec:[a-z0-9_/]+)", line):
                    p = os.path.join(ROOT, "data/elec/dialog", m.group(1).split(":")[1] + ".json")
                    if not os.path.exists(p):
                        errors.append(f"{fname}:{ln}: dialogue inexistant {m.group(1)}")
                for typ, val in CHECKS:
                    try:
                        check_block_states(val)
                    except PErr as e:
                        errors.append(f"{fname}:{ln}: {e}")
                    if typ == "minecraft:dialog":
                        try:
                            check_dialog(val, f"{fname}:{ln}")
                        except (PErr, KeyError) as e:
                            errors.append(f"{fname}:{ln}: dialogue: {e}")
    print(f"Minecraft {MC}: command lines checked: {n_lines}")
    print(f"errors: {len(errors)}")
    for e in errors[:80]:
        print(" -", e)
    return len(errors)


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
