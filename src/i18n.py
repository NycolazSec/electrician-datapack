# -*- coding: utf-8 -*-
"""Builds the English side of the datapack from the French source.

The game language is a server-wide score, #lang elec (0 = French, 1 = English),
because the screens and labels on the devices are shared by every player.

  * mcfunction: every line that shows a translated text (or opens a translated
    dialog, gives a translated item, uses a language-specific model) is kept for
    French behind `unless score #lang elec matches 1` and copied for English
    behind `if score #lang elec matches 1`.
  * dialogs and loot tables with text get an English copy under elec:en/...
"""
import json
import re

from lang_en import EN

NUM = re.compile(r"\d+")
QS = re.compile(r'"((?:[^"\\]|\\.)*)"|\'((?:[^\'\\]|\\.)*)\'')
ESC = re.compile(r"\\(.)")
LANG_MODELS = ("api", "mee", "mee_on", "mse", "mse_on")   # models with French words on their textures
MODEL_RE = re.compile(r'"elec:(' + "|".join(LANG_MODELS) + r')"')
FR_GUARD = "unless score #lang elec matches 1"
EN_GUARD = "if score #lang elec matches 1"


def tr(s):
    """English text for s, or None if s is not a translated string."""
    en = EN.get(NUM.sub("#", s))
    if en is None:
        return None
    nums = iter(NUM.findall(s))
    out = []
    for ch in en:
        if ch == "#":
            out.append(next(nums))      # StopIteration = more '#' in English than numbers in French
        else:
            out.append(ch)
    return "".join(out)


def unescape(raw):
    return ESC.sub(lambda m: "\n" if m.group(1) == "n" else m.group(1), raw)


def escape(s, q):
    s = s.replace("\\", "\\\\").replace("\n", "\\n")
    return s.replace(q, "\\" + q)


class Pass:
    def __init__(self, F):
        self.F = F
        self.dialogs = set()   # dialog ids that have an English copy
        self.loots = set()     # loot table ids that have an English copy
        self.lines = 0

    # ---------------------------------------------------------------- JSON
    def tr_json(self, o):
        if isinstance(o, str):
            t = tr(o)
            if t is not None:
                return t
            m = re.fullmatch(r"elec:(.+)", o)
            if m and m.group(1) in self.dialogs:
                return "elec:en/" + m.group(1)
            if m and m.group(1) in LANG_MODELS:
                return o + "_en"
            return o
        if isinstance(o, list):
            return [self.tr_json(x) for x in o]
        if isinstance(o, dict):
            return {k: self.tr_json(v) for k, v in o.items()}
        return o

    def json_copies(self, folder, registry):
        # a file with an English copy written by hand (its own layout per language) keeps that copy
        files = [p for p in self.F if p.startswith(f"data/elec/{folder}/") and p.endswith(".json")
                 and not p.startswith(f"data/elec/{folder}/en/")]
        # the ids first, so that dialogs pointing to other dialogs point to their English copy
        for p in files:
            obj = json.loads(self.F[p])
            if self.tr_json(obj) != obj or folder == "dialog":
                registry.add(p[len(f"data/elec/{folder}/"):-5])
        for p in files:
            rel = p[len(f"data/elec/{folder}/"):-5]
            if rel in registry and f"data/elec/{folder}/en/{rel}.json" not in self.F:
                obj = self.tr_json(json.loads(self.F[p]))
                self.F[f"data/elec/{folder}/en/{rel}.json"] = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

    # ---------------------------------------------------------------- mcfunction
    def tr_line(self, line):
        def rep(m):
            q = '"' if m.group(1) is not None else "'"
            raw = m.group(1) if q == '"' else m.group(2)
            t = tr(unescape(raw))
            if t is None:
                return m.group(0)
            return q + escape(t, q) + q
        new = QS.sub(rep, line)
        new = re.sub(r"(dialog show \S+ )elec:([a-z0-9_/]+)",
                     lambda m: m.group(1) + ("elec:en/" if m.group(2) in self.dialogs else "elec:") + m.group(2), new)
        new = re.sub(r"(\bloot (?:give|spawn|insert|replace)\b.*?\bloot )elec:([a-z0-9_/]+)",
                     lambda m: m.group(1) + ("elec:en/" if m.group(2) in self.loots else "elec:") + m.group(2), new)
        new = MODEL_RE.sub(lambda m: f'"elec:{m.group(1)}_en"', new)
        return new

    @staticmethod
    def guard(line, cond):
        macro = line.startswith("$")
        body = line[1:] if macro else line
        if body.startswith("execute "):
            g = f"execute {cond} {body[8:]}"
        else:
            g = f"execute {cond} run {body}"
        return ("$" if macro else "") + g

    def functions(self):
        for p in list(self.F):
            if not p.endswith(".mcfunction"):
                continue
            out = []
            for line in self.F[p].split("\n"):
                if not line.strip() or line.lstrip().startswith("#"):
                    out.append(line)
                    continue
                en = self.tr_line(line)
                if en == line:
                    out.append(line)
                else:
                    out.append(self.guard(line, FR_GUARD))
                    out.append(self.guard(en, EN_GUARD))
                    self.lines += 1
            self.F[p] = "\n".join(out)

    def run(self):
        self.json_copies("dialog", self.dialogs)
        self.json_copies("loot_table", self.loots)
        self.functions()
        return self


# ---------------------------------------------------------------- leftover check
FRENCH = re.compile(r"[éèêàçùûôîâœ]|\b(le|la|les|des|du|une|pour|sur|avec|dans|est|sont|clic|réseau|entrée|sortie|"
                    r"tension|coffret|automate|bobine|câblage|tempo|compteur|appareil)\b", re.I)


def leftovers(F, allow=()):
    """French-looking strings still shown in English mode: [(file, text)]."""
    bad = []

    def look(s, where):
        if FRENCH.search(s) and tr(s) is None and not s.startswith(("trigger ", "function ", "/")):
            bad.append((where, s))

    for p, c in F.items():
        if any(a in p for a in allow):
            continue
        if p.endswith(".mcfunction"):
            for line in c.split("\n"):
                if FR_GUARD in line or line.lstrip().startswith("#"):
                    continue
                for m in QS.finditer(line):
                    look(unescape(m.group(1) if m.group(1) is not None else m.group(2)), p)
        elif p.endswith(".json") and ("/en/" in p or not re.search(r"data/elec/(dialog|loot_table)/", p)):
            def walk(o):
                if isinstance(o, str):
                    look(o, p)
                elif isinstance(o, list):
                    for x in o:
                        walk(x)
                elif isinstance(o, dict):
                    for x in o.values():
                        walk(x)
            walk(json.loads(c))
    return bad


def apply(F):
    return Pass(F).run()
