# -*- coding: utf-8 -*-
"""Shared geometry: device types, 3D models (resource pack) and animated parts (datapack).
Local coordinates in blocks, origin at the centre of the block, front face = local +Z.
Wall devices: back against z = -0.5. Standing devices: floor at y = -0.5.
Device ids and texture names are French (api = PLC, coffret = board, ...)."""

# ---------------------------------------------------------------- types
# cat: plc | pc | cof | in | out      mount: wall | stand
# solid: real block placed at the position (collision) or None
# volt: voltage tag (v24 / v230 / v400 / None)
TYPES = {
    "api":     dict(name="Automate programmable (API)", color="aqua",   cat="plc", mount="wall",  solid="minecraft:barrier", volt="v230",
                    lore=["16 entrées %I0.0–%I0.15 · 16 sorties %Q0.0–%Q0.15", "Alimentation 230 V~ / E-S 24 V⎓", "Clic droit : RUN / STOP"]),
    "pc":      dict(name="PC de programmation (AutoLadder)", color="aqua", cat="pc", mount="stand", solid="minecraft:barrier", volt=None,
                    lore=["Éditeur ladder + visualisation en ligne", "Clic droit : ouvrir le logiciel", "Schéma : choisir l'API cible"]),
    "coffret": dict(name="Coffret modulaire 400 V (disjoncteur 4P + différentiel)", color="yellow", cat="cof", mount="wall", solid="minecraft:barrier", volt=None,
                    lore=["Triphasé 400 V + neutre : L1 L2 L3 N PE", "Disjoncteur 4P 10 à 125 A · courbes B, C, D",
                          "Pouvoir de coupure 3 à 25 kA · DDR 30 / 300 mA",
                          "Alimente le réseau de l'API du même numéro", "Clic droit : I / O · Tournevis : réglages"]),
    "bpv":     dict(name="Bouton poussoir vert (NO)", color="green", cat="in", mount="wall", solid=None, volt="v24",
                    lore=["Contact normalement ouvert", "Câblage : outil Schéma → entrée %I"]),
    "bpr":     dict(name="Bouton poussoir rouge (NF)", color="red", cat="in", mount="wall", solid=None, volt="v24",
                    lore=["Contact normalement fermé (arrêt)", "Entrée à 1 au repos"]),
    "au":      dict(name="Arrêt d'urgence coup de poing (NF)", color="red", cat="in", mount="wall", solid=None, volt="v24",
                    lore=["Accrochage mécanique", "Clic droit : enfoncer / déverrouiller"]),
    "com":     dict(name="Commutateur 2 positions", color="white", cat="in", mount="wall", solid=None, volt="v24",
                    lore=["Contact maintenu (0 / 1)"]),
    "cap":     dict(name="Détecteur de présence (inductif M18)", color="gold", cat="in", mount="wall", solid=None, volt="v24",
                    lore=["Détecte toute entité dans le bloc", "situé devant sa face sensible", "PNP 24 V⎓ – LED orange"]),
    "mee":     dict(name="Module d'entrée redstone", color="gray", cat="in", mount="block", solid="minecraft:redstone_lamp", volt="v24",
                    lore=["Entrée à 1 quand le module", "reçoit un signal redstone"]),
    "vv":      dict(name="Voyant lumineux vert", color="green", cat="out", mount="wall", solid=None, volt="v24", lore=["Voyant 24 V⎓ Ø22"]),
    "vr":      dict(name="Voyant lumineux rouge", color="red", cat="out", mount="wall", solid=None, volt="v24", lore=["Voyant 24 V⎓ Ø22"]),
    "vo":      dict(name="Voyant lumineux orange", color="gold", cat="out", mount="wall", solid=None, volt="v24", lore=["Voyant 24 V⎓ Ø22"]),
    "lampe":   dict(name="Luminaire LED 230 V", color="white", cat="out", mount="wall", solid=None, volt="v230",
                    lore=["Éclaire réellement (niveau 15)", "Se pose au mur ou au plafond",
                          "Monophasé : sur L1, L2 ou L3 (pince)"]),
    "moteur":  dict(name="Moteur asynchrone triphasé 400 V", color="blue", cat="out", mount="stand", solid="minecraft:barrier", volt="v400",
                    lore=["1,5 kW · 400 V Δ · 3,3 A · cos φ 0,80", "1450 tr/min · démarrage direct 6 × In",
                          "Commandé par contacteur (sortie %Q)"]),
    "conv":    dict(name="Tapis convoyeur", color="dark_aqua", cat="out", mount="stand", solid="minecraft:smooth_stone_slab[type=bottom]", volt="v400",
                    lore=["Transporte joueurs, mobs et objets", "dans le sens des flèches",
                          "Motoréducteur 0,75 kW · 400 V · 1,9 A"]),
    "mse":     dict(name="Module de sortie redstone (relais)", color="gray", cat="out", mount="block", solid="minecraft:polished_blackstone", volt="v24",
                    lore=["Devient un bloc de redstone", "quand la sortie %Q est à 1"]),
}
TYPES.update({
    "source":    dict(name="Poste source HTB/HTA 63 kV / 20 kV", color="red", cat="src", mount="stand", solid="minecraft:barrier", volt="vhtb",
                      lore=["Alimente les transformateurs HTA/BT", "Clic droit : départ HTA fermé / ouvert", "⚠ 63 kV – consignation obligatoire"]),
    "transfo":   dict(name="Transformateur HTA/BT 20 kV / 400 V", color="red", cat="tr", mount="stand", solid="minecraft:barrier", volt="vhta",
                      lore=["Alimente les coffrets BT reliés", "Puissance réglable 25 à 400 kVA", "Clic droit : interrupteur HTA", "⚠ 20 kV"]),
    "borne":     dict(name="Borne de recharge VE 22 kW", color="green", cat="load", mount="wall", solid=None, volt="v400",
                      lore=["Triphasée : 22 kW (32 A par phase) en charge", "Clic droit : démarrer / arrêter la charge"]),
    "radiateur": dict(name="Radiateur électrique 2 kW", color="gold", cat="out", mount="wall", solid=None, volt="v230",
                      lore=["Commandé par une sortie Q", "Monophasé 230 V : 2 kW (8,7 A sur sa phase)"]),
    "tgbt":      dict(name="TGBT – disjoncteur de puissance 100 à 630 A", color="yellow", cat="cof", mount="stand", solid="minecraft:barrier", volt=None,
                      lore=["Disjoncteur boîtier moulé 3P · Icu 25 à 100 kA", "Réglage thermique Ir 0,7 à 1 × In · option Vigi",
                            "Alimente le réseau de l'API du même numéro", "Clic droit : I / O · déclenché = manette au milieu"]),
    "cpi":       dict(name="Contrôleur permanent d'isolement (CPI)", color="aqua", cat="mon", mount="wall", solid=None, volt=None,
                      lore=["Obligatoire en régime IT", "Signale le 1er défaut d'isolement sans couper", "Clic droit : acquitter l'alarme / test"]),
})
ORDER = ["api", "pc", "coffret", "bpv", "bpr", "au", "com", "cap", "mee", "vv", "vr", "vo", "lampe", "moteur", "conv", "mse",
         "radiateur", "borne", "transfo", "source", "tgbt", "cpi"]

TOOLS = {
    "tournevis": dict(name="Tournevis isolé 1000 V", color="gold", lore=["Clic droit sur un appareil : réglages", "(calibre, courbe, régime de neutre…)"], parent="minecraft:item/handheld"),
    "schema":    dict(name="Schéma de l'installation", color="aqua", lore=["Clic droit : schéma unifilaire", "Sur un appareil : le sélectionne", "Branchement, bornes et noms"],
                      parent="minecraft:item/generated", base="minecraft:carrot_on_a_stick"),
    "vat":       dict(name="VAT – Vérificateur d'absence de tension", color="yellow", lore=["Clic droit : présence / absence de tension"], parent="minecraft:item/handheld"),
    "multimetre": dict(name="Multimètre", color="yellow", lore=["Clic droit : mesure tension / état"], parent="minecraft:item/generated"),
    "gants":     dict(name="Gants isolants classe 0", color="red", lore=["À tenir en main secondaire", "pour intervenir sous tension"], parent="minecraft:item/generated"),
    "cadenas":   dict(name="Cadenas de consignation", color="red", lore=["Clic droit sur un coffret, transfo ou", "poste source ouvert pour le condamner"], parent="minecraft:item/generated"),
    "pince":     dict(name="Pince ampèremétrique", color="yellow", lore=["Clic droit : courant, charge, calibre"], parent="minecraft:item/handheld"),
}

# ---------------------------------------------------------------- helpers
def C(cx, cy, cz, sx, sy, sz):
    return ((cx, cy, cz), (sx, sy, sz))

# Model element: (centre, size, textures)
# textures: str (every face) or dict {front, back, px, nx, up, down, all}; value "tex" or ("tex", "full")
def E(c, s, tex, **kw):
    d = dict(c=c, s=s, tex=tex)
    d.update(kw)
    return d

# ---------------------------------------------------------------- 3D models (static)
MODELS = {}

MODELS["api"] = [
    E((0, 0, -0.49), (0.96, 0.14, 0.02), "metal"),                                   # DIN rail
    E((0, 0, -0.355), (0.84, 0.6, 0.27), {"all": "gris", "front": "gris", "up": "aeration", "down": "aeration"}),
    E((0, 0.24, -0.205), (0.80, 0.08, 0.03), {"all": "vert", "front": ("bornier", "full")}),
    E((0, -0.24, -0.205), (0.80, 0.08, 0.03), {"all": "vert", "front": ("bornier", "full")}),
    E((0.16, 0.02, -0.217), (0.44, 0.30, 0.01), {"all": "noir", "front": ("vitre_led", "full")}),
    E((-0.25, 0.07, -0.217), (0.22, 0.12, 0.01), {"all": "blanc", "front": ("etiq_api", "full")}),
    E((-0.25, -0.09, -0.217), (0.14, 0.07, 0.01), {"all": "noir", "front": ("port_rj45", "full")}),
]
MODELS["pc"] = [
    E((-0.08, -0.485, -0.14), (0.32, 0.03, 0.20), "noir"),                           # foot
    E((-0.08, -0.36, -0.19), (0.08, 0.22, 0.04), "noir"),                            # column
    E((-0.08, -0.02, -0.15), (0.72, 0.46, 0.05), "noir"),                            # screen frame
    E((-0.08, -0.015, -0.123), (0.66, 0.40, 0.005), {"all": "noir", "front": ("ecran", "full")}),
    E((-0.10, -0.49, 0.17), (0.52, 0.02, 0.18), {"all": "gris_fonce", "up": ("clavier", "full")}),
    E((0.24, -0.49, 0.19), (0.06, 0.02, 0.10), "noir"),                              # mouse
    E((0.38, -0.25, -0.06), (0.20, 0.50, 0.46), {"all": "noir_mat", "front": ("tour", "full")}),
]
# Modular board: white enclosure, DIN rail, 4P breaker + 4P RCD in the style of the usual industrial modular ranges
# (white body, round terminal screws, raised label panel, four white levers tied by an anthracite bar) and a
# L1 L2 L3 N PE terminal strip on a second rail. The rating, curve and breaking capacity printed on the label
# panels are text displays (they follow the settings); the levers are an animated item display.
COF_X = (-0.1575, 0.1575)                                                           # breaker, RCD
COF_LBL_Y = 0.172                                                                   # base of the markings
# front of a 4P device: 0.30 x 0.375 for a 64 x 80 texture; rows of each part (top to bottom) and their heights
MOD4_ROWS = (("haut", 0, 22), ("etiq", 22, 40), ("logement", 40, 62), ("bas", 62, 80))
MOD4_Y0, MOD4_PX = -0.02, 0.30 / 64


def _mod4(x, face, y0=MOD4_Y0, zr=-0.435):
    """4P device of 0.30 x 0.375, bottom at y0, back on the DIN rail at depth zr (its front at zr + 0.09)."""
    out = []
    for part, r0, r1 in MOD4_ROWS:
        h = (r1 - r0) * MOD4_PX
        cy = y0 + (80 - r1) * MOD4_PX + h / 2
        z, dz = (zr + 0.055, 0.11) if part == "etiq" else (zr + 0.045, 0.09)        # raised label panel
        tex = {"all": "mod_cote", "front": (face, (0, r0 * 0.2, 16, r1 * 0.2))}
        if part == "haut":
            tex["up"] = ("mod4_dessus", "full")
        if part == "bas":
            tex["down"] = ("mod4_dessus", "full")
        out.append(E((x, round(cy, 6), z), (0.30, round(h, 6), dz), tex))
    return out


_COF_SHELL = [
    E((0, 0, -0.48), (0.80, 0.90, 0.04), "blanc"),
    E((0.38, 0, -0.36), (0.04, 0.90, 0.20), "blanc"),
    E((-0.38, 0, -0.36), (0.04, 0.90, 0.20), "blanc"),
    E((0, 0.43, -0.36), (0.72, 0.04, 0.20), "blanc"),
    E((0, -0.43, -0.36), (0.72, 0.04, 0.20), "blanc"),
    E((0, 0, -0.455), (0.70, 0.80, 0.01), "tole"),
    E((0, 0.17, -0.44), (0.70, 0.05, 0.02), "metal"),                                # DIN rail
    E((-0.06, -0.085, -0.44), (0.40, 0.05, 0.02), "metal"),                          # DIN rail (terminals)
    E((-0.06, -0.085, -0.40), (0.275, 0.11, 0.07), {"all": "gris", "front": ("bornier_5", "full")}),
    E((0.24, -0.085, -0.448), (0.10, 0.10, 0.005), {"all": "blanc", "front": ("danger", "full")}),
    E((0, -0.47, -0.36), (0.12, 0.05, 0.12), "noir"),
] + _mod4(COF_X[0], "mod4_disj")
MODELS["coffret"] = _COF_SHELL + _mod4(COF_X[1], "mod4_ddr")
MODELS["coffret_sd"] = _COF_SHELL + [E((COF_X[1], MOD4_Y0 + 0.1875, -0.40), (0.30, 0.375, 0.07), {"all": "mod_cote", "front": ("obturateur4", "full")})]


# levers of a 4-pole device, origin on the hinge: four white paddles tied by an anthracite bar,
# coloured band on each paddle (green = open, red = closed); the bar follows the tip of the paddles
def _manette(on):
    els = [E((dx, 0, 0.02), (0.05, 0.055, 0.04), {"all": "manette_cote", "front": ("manette_on" if on else "manette_off", "full")})
           for dx in (-0.1125, -0.0375, 0.0375, 0.1125)]
    els.append(E((0, 0.022 if on else -0.022, 0.03), (0.295, 0.018, 0.03), "anthracite"))
    return els


MODELS["manette4_on"] = _manette(True)
MODELS["manette4_off"] = _manette(False)
MODELS["vide"] = []                                                                  # hidden part (board without RCD)
_BOITE = [
    E((0, -0.02, -0.39), (0.32, 0.42, 0.22), "gris"),
    E((0, 0.04, -0.275), (0.22, 0.22, 0.01), {"all": "metal", "front": ("collerette", "full")}),
    E((0, -0.25, -0.39), (0.08, 0.04, 0.08), "noir"),
    E((0, -0.15, -0.279), (0.24, 0.07, 0.005), {"all": "blanc", "front": ("etiquette", "full")}),
]
MODELS["bpv"] = list(_BOITE)
MODELS["bpr"] = list(_BOITE)
MODELS["com"] = list(_BOITE)
MODELS["au"] = [
    E((0, -0.02, -0.39), (0.36, 0.44, 0.22), "jaune"),
    E((0, 0.04, -0.278), (0.28, 0.28, 0.005), {"all": "jaune", "front": ("au_disque", "full")}),
    E((0, 0.04, -0.262), (0.08, 0.08, 0.03), "rouge"),
    E((0, -0.26, -0.39), (0.08, 0.04, 0.08), "noir"),
    E((0, -0.16, -0.279), (0.24, 0.07, 0.005), {"all": "blanc", "front": ("etiquette", "full")}),
]
MODELS["cap"] = [
    E((0, 0, -0.48), (0.30, 0.30, 0.04), "metal"),                                   # bracket
    E((0, 0, -0.27), (0.14, 0.14, 0.40), {"all": "filetage", "front": ("capteur_face", "full")}),
    E((0, 0, -0.40), (0.20, 0.20, 0.04), "metal_fonce"),
    E((0, 0, -0.13), (0.20, 0.20, 0.04), "metal_fonce"),
    E((0, 0, -0.06), (0.15, 0.15, 0.03), {"all": "bleu_capteur", "front": ("capteur_face", "full")}),
    E((0, -0.12, -0.47), (0.06, 0.06, 0.06), "noir"),
]
_VOY = [
    E((0, -0.02, -0.40), (0.30, 0.36, 0.20), "gris"),
    E((0, 0.04, -0.295), (0.20, 0.20, 0.01), {"all": "metal", "front": ("collerette", "full")}),
    E((0, -0.13, -0.299), (0.22, 0.06, 0.005), {"all": "blanc", "front": ("etiquette", "full")}),
    E((0, -0.21, -0.40), (0.07, 0.03, 0.07), "noir"),
]
MODELS["vv"] = list(_VOY)
MODELS["vr"] = list(_VOY)
MODELS["vo"] = list(_VOY)
MODELS["lampe"] = [
    E((0, 0, -0.47), (0.80, 0.80, 0.06), {"all": "blanc", "front": ("lampe_cadre", "full")}),
]
MODELS["moteur"] = [
    E((0, -0.47, 0), (0.60, 0.06, 0.50), "gris_fonce"),
    E((0.22, -0.42, 0), (0.12, 0.05, 0.44), "bleu"),
    E((-0.22, -0.42, 0), (0.12, 0.05, 0.44), "bleu"),
    E((0, -0.15, 0), (0.50, 0.50, 0.60), {"px": "ailettes_h", "nx": "ailettes_h", "up": "ailettes_v", "down": "ailettes_v", "front": "bleu", "back": "bleu"}),
    E((0, -0.15, 0.31), (0.46, 0.46, 0.04), "bleu"),
    E((0, -0.15, -0.34), (0.48, 0.48, 0.10), {"all": "gris_fonce", "back": ("grille", "full")}),
    E((0, 0.14, 0.03), (0.22, 0.10, 0.22), "bleu"),
    E((0, 0.195, 0.03), (0.24, 0.01, 0.24), "bleu_fonce"),
    E((0.13, 0.13, 0.03), (0.04, 0.05, 0.05), "noir"),
    E((0.2525, -0.12, 0.0), (0.005, 0.16, 0.24), {"all": "metal", "px": ("plaque", "full")}),
    E((0, -0.15, 0.39), (0.07, 0.07, 0.12), "metal"),
]
MODELS["conv"] = [
    E((0.475, -0.215, 0), (0.06, 0.57, 1.0), {"all": "alu", "up": "alu"}),
    E((-0.475, -0.215, 0), (0.06, 0.57, 1.0), {"all": "alu", "up": "alu"}),
    E((0, 0.004, 0), (0.89, 0.008, 1.0), {"all": "caoutchouc", "up": ("bande", "full")}),
]
# "icon" models of the redstone modules (the placed blocks are vanilla blocks)
def _module(face):
    return [E((0, 0, 0), (1.0, 1.0, 1.0), {"front": (face, "full"), "back": "module_cote", "px": "module_cote",
                                          "nx": "module_cote", "up": ("module_dessus", "full"), "down": ("module_dessus", "full")})]


MODELS["mee"] = _module("ent_face_off")
MODELS["mee_on"] = _module("ent_face_on")
MODELS["mse"] = _module("rel_face_off")
MODELS["mse_on"] = _module("rel_face_on")


# English variants: same models, textures with English words (used when #lang elec = 1)
def _retex(els, sub):
    out = []
    for e in els:
        e = dict(e)
        t = e["tex"]
        if isinstance(t, dict):
            t = {k: ((sub.get(v[0], v[0]),) + tuple(v[1:]) if isinstance(v, tuple) else sub.get(v, v)) for k, v in t.items()}
        else:
            t = sub.get(t, t)
        e["tex"] = t
        out.append(e)
    return out


LANG_TEX = {"etiq_api": "etiq_api_en", "ent_face_off": "ent_face_off_en", "ent_face_on": "ent_face_on_en",
            "rel_face_off": "rel_face_off_en", "rel_face_on": "rel_face_on_en"}
MODELS["transfo"] = [
    E((0, -0.49, 0), (0.62, 0.02, 0.42), "noir"),
    E((0, -0.14, 0), (0.6, 0.68, 0.5), {"all": "gris_tr", "front": "gris_tr"}),
    E((0.36, -0.14, 0), (0.12, 0.6, 0.42), "ailettes_tr"),
    E((-0.36, -0.14, 0), (0.12, 0.6, 0.42), "ailettes_tr"),
    E((0, 0.215, 0), (0.64, 0.03, 0.54), "gris_fonce"),
    E((-0.17, 0.35, -0.08), (0.08, 0.24, 0.08), "porcelaine"),
    E((0, 0.35, -0.08), (0.08, 0.24, 0.08), "porcelaine"),
    E((0.17, 0.35, -0.08), (0.08, 0.24, 0.08), "porcelaine"),
    E((-0.17, 0.49, -0.08), (0.05, 0.04, 0.05), "metal"),
    E((0, 0.49, -0.08), (0.05, 0.04, 0.05), "metal"),
    E((0.17, 0.49, -0.08), (0.05, 0.04, 0.05), "metal"),
] + [E((x, 0.27, 0.17), (0.05, 0.08, 0.05), "porcelaine_bt") for x in (-0.18, -0.06, 0.06, 0.18)] + [
    E((0, -0.04, 0.2505), (0.22, 0.13, 0.001), {"all": "metal", "front": ("plaque_tr", "full")}),
    E((0, -0.3, 0.2505), (0.16, 0.13, 0.001), {"all": "blanc", "front": ("danger", "full")}),
]
MODELS["source"] = [
    E((0, -0.48, 0), (0.86, 0.04, 0.72), "noir"),
    E((0, -0.08, 0), (0.78, 0.76, 0.66), "gris_tr"),
    E((0.46, -0.08, 0), (0.14, 0.66, 0.56), "ailettes_tr"),
    E((-0.46, -0.08, 0), (0.14, 0.66, 0.56), "ailettes_tr"),
    E((0, 0.31, 0), (0.82, 0.03, 0.7), "gris_fonce"),
    E((0, 0.5, -0.26), (0.7, 0.16, 0.16), "gris_tr"),
    E((0.3, 0.4, -0.26), (0.06, 0.06, 0.06), "gris_fonce"),
] + [E((x, 0.62, 0.06), (0.1, 0.6, 0.1), "porcelaine") for x in (-0.25, 0, 0.25)] + \
    [E((x, 0.94, 0.06), (0.06, 0.05, 0.06), "metal") for x in (-0.25, 0, 0.25)] + [
    E((0, 0.05, 0.3305), (0.26, 0.15, 0.001), {"all": "metal", "front": ("plaque_ps", "full")}),
    E((0, -0.22, 0.3305), (0.18, 0.15, 0.001), {"all": "blanc", "front": ("danger", "full")}),
]
MODELS["borne"] = [
    E((0, 0, -0.4), (0.42, 0.62, 0.2), {"all": "blanc", "front": ("borne_face", "full")}),
    E((0.25, -0.12, -0.38), (0.07, 0.2, 0.1), "noir"),
    E((0.25, -0.22, -0.34), (0.05, 0.05, 0.08), "noir_mat"),
]
MODELS["radiateur"] = [
    E((0, -0.08, -0.45), (0.9, 0.56, 0.08), {"all": "blanc", "front": ("radiateur", "full")}),
    E((0.4, 0.08, -0.4), (0.07, 0.16, 0.02), {"all": "blanc", "front": ("thermostat", "full")}),
    E((-0.36, -0.38, -0.48), (0.06, 0.06, 0.04), "metal"),
    E((0.36, -0.38, -0.48), (0.06, 0.06, 0.04), "metal"),
]
# TGBT: floor-standing cabinet 2 blocks high, moulded-case breaker behind a door cut-out at eye level.
_TGBT = [
    E((0, -0.46, 0), (0.92, 0.08, 0.58), "noir"),                                     # plinth
    E((0, 0.48, -0.02), (0.90, 1.80, 0.54), {"all": "armoire", "front": ("armoire_porte", "full")}),
    E((0, 1.40, -0.02), (0.92, 0.04, 0.56), "armoire"),                               # roof
    E((0, 0.78, 0.27), (0.36, 0.52, 0.04), {"all": "mccb_cote", "front": ("mccb_face", "full")}),
    E((0.37, 0.62, 0.26), (0.03, 0.18, 0.03), "noir"),                                # door handle
]
MODELS["tgbt"] = _TGBT
MODELS["tgbt_vigi"] = _TGBT + [E((0, 0.45, 0.27), (0.36, 0.14, 0.04), {"all": "mccb_cote", "front": ("vigi_face", "full")})]
# Insulation monitoring device (CPI) in a small wall box.
MODELS["cpi"] = [
    E((0, 0, -0.42), (0.30, 0.40, 0.16), {"all": "gris", "front": ("cpi_face", "full")}),
    E((0, -0.23, -0.42), (0.07, 0.04, 0.07), "noir"),
]

# animated part: motor coupling (item_display, spins around Z)
MODELS["accouplement"] = [
    E((0, 0, 0), (0.22, 0.22, 0.06), "metal_fonce"),
    E((0, 0.065, 0.035), (0.04, 0.09, 0.012), "jaune"),
    E((0, 0, 0), (0.08, 0.08, 0.08), "metal"),
]

# ---------------------------------------------------------------- dynamic parts (datapack)
# kind block: vanilla block (block_display)   kind text: text_display   kind item: item_display (custom model)
def P(kind, **kw):
    kw["kind"] = kind
    return kw

LBL_BG = -1  # opaque white background
PARTS = {
    "api": [P("text", tag="elec.led", c=(0.16, -0.115, -0.211), scale=0.17, text='{text:"API"}', bg=0, lw=200)],
    "pc": [P("text", tag="elec.scr", c=(0, 0.42, -0.1), scale=0.2, text='{text:"AutoLadder"}', bg=-15724009, lw=420)],
    "coffret": [
        P("item", tag="elec.handle", model="elec:manette4_on", c=(COF_X[0], 0.127, -0.35), interp=3),
        P("item", tag="elec.handle2", model="elec:manette4_on", c=(COF_X[1], 0.127, -0.35), interp=3),
        P("text", tag="elec.mark", c=(COF_X[0], COF_LBL_Y, -0.3245), scale=0.13, text='{text:"C16"}', bg=0, lw=100),
        P("text", tag="elec.mark2", c=(COF_X[1], COF_LBL_Y, -0.3245), scale=0.13, text='{text:"30 mA"}', bg=0, lw=100),
        P("text", tag="elec.stat", c=(0, -0.35, -0.33), scale=0.13, text='{text:"Q1"}', bg=-14671840, lw=300),
    ],
    "tgbt": [
        P("block", tag="elec.handle", block="minecraft:black_concrete", c=(0, 0.86, 0.305), s=(0.07, 0.1, 0.05), interp=3),
        P("text", tag="elec.mark", c=(0, 0.555, 0.2905), scale=0.1, text='{text:"In 250 A"}', bg=0, lw=150),
        P("text", tag="elec.mark2", c=(0, 0.405, 0.2905), scale=0.11, text='{text:""}', bg=0, lw=120),
        P("text", tag="elec.stat", c=(0, -0.08, 0.26), scale=0.17, text='{text:"Q0"}', bg=-14671840, lw=300),
    ],
    "cpi": [
        P("text", tag="elec.stat", c=(0, 0.0, -0.337), scale=0.08, text='{text:"CPI"}', bg=-16767472, lw=190),
        P("block", tag="elec.lens", block="minecraft:gray_concrete", c=(0.1, 0.14, -0.336), s=(0.03, 0.03, 0.006)),
    ],
    "bpv": [P("block", tag="elec.btncap", block="minecraft:lime_concrete", c=(0, 0.04, -0.245), s=(0.15, 0.15, 0.05), interp=2),
            P("text", tag="elec.lbl", c=(0, -0.172, -0.2755), scale=0.15, text='{text:""}', bg=0, lw=200)],
    "bpr": [P("block", tag="elec.btncap", block="minecraft:red_concrete", c=(0, 0.04, -0.245), s=(0.15, 0.15, 0.05), interp=2),
            P("text", tag="elec.lbl", c=(0, -0.172, -0.2755), scale=0.15, text='{text:""}', bg=0, lw=200)],
    "au": [P("block", tag="elec.btncap", block="minecraft:red_concrete", c=(0, 0.04, -0.215), s=(0.22, 0.22, 0.06), interp=2),
           P("text", tag="elec.lbl", c=(0, -0.182, -0.2755), scale=0.15, text='{text:""}', bg=0, lw=200)],
    "com": [P("block", tag="elec.knob", block="minecraft:black_concrete", c=(0, 0.04, -0.258), s=(0.15, 0.15, 0.025)),
            P("block", tag="elec.btncap", block="minecraft:white_concrete", c=(0, 0.04, -0.235), s=(0.045, 0.16, 0.035), rotz=45, interp=3),
            P("text", tag="elec.lbl", c=(0, -0.172, -0.2755), scale=0.15, text='{text:""}', bg=0, lw=200)],
    "cap": [P("block", tag="elec.lens", block="minecraft:gray_concrete", c=(0, 0.0725, -0.34), s=(0.05, 0.012, 0.05)),
            P("text", tag="elec.lbl", c=(0, -0.22, -0.4585), scale=0.18, text='{text:""}', bg=LBL_BG, lw=200)],
    "mee": [P("item", tag="elec.mod", model="elec:mee", c=(0, -0.51, 0), scale=1.004, dy=0.51),
            P("text", tag="elec.lbl", c=(0, -0.315, 0.507), scale=0.2, text='{text:""}', bg=LBL_BG, lw=200)],
    "vv": [P("block", tag="elec.lens", block="minecraft:green_terracotta", c=(0, 0.04, -0.27), s=(0.14, 0.14, 0.05)),
           P("text", tag="elec.lbl", c=(0, -0.152, -0.2955), scale=0.14, text='{text:""}', bg=0, lw=200)],
    "vr": [P("block", tag="elec.lens", block="minecraft:red_terracotta", c=(0, 0.04, -0.27), s=(0.14, 0.14, 0.05)),
           P("text", tag="elec.lbl", c=(0, -0.152, -0.2955), scale=0.14, text='{text:""}', bg=0, lw=200)],
    "vo": [P("block", tag="elec.lens", block="minecraft:brown_terracotta", c=(0, 0.04, -0.27), s=(0.14, 0.14, 0.05)),
           P("text", tag="elec.lbl", c=(0, -0.152, -0.2955), scale=0.14, text='{text:""}', bg=0, lw=200)],
    "lampe": [P("block", tag="elec.lens", block="minecraft:light_gray_concrete", c=(0, 0, -0.435), s=(0.70, 0.70, 0.012)),
              P("text", tag="elec.lbl", c=(0, -0.39, -0.435), scale=0.16, text='{text:""}', bg=LBL_BG, lw=200)],
    "moteur": [P("item", tag="elec.spin", model="elec:accouplement", c=(0, -0.15, 0.47), interp=2),
               P("text", tag="elec.lbl", c=(0, 0.21, 0.03), scale=0.22, text='{text:""}', bg=LBL_BG, lw=200, billboard="vertical")],
    "conv": [P("text", tag="elec.arrow", c=(0, 0.012, 0.12), scale=1.1, text='{text:"▼ ▼ ▼",color:"dark_gray"}', bg=0, lw=200, rotx=-90),
             P("text", tag="elec.lbl", c=(0.505, -0.3, 0), scale=0.16, text='{text:""}', bg=LBL_BG, lw=200, roty=90)],
    "transfo": [P("text", tag="elec.stat", c=(0, 0.62, 0), scale=0.24, text='{text:"TR"}', bg=-14671840, lw=260, billboard="vertical")],
    "source": [P("text", tag="elec.stat", c=(0, 1.08, 0), scale=0.28, text='{text:"PS"}', bg=-14671840, lw=260, billboard="vertical")],
    "borne": [P("text", tag="elec.stat", c=(0, 0.06, -0.297), scale=0.14, text='{text:""}', bg=-15724524, lw=200),
              P("block", tag="elec.lens", block="minecraft:gray_concrete", c=(0, 0.24, -0.297), s=(0.24, 0.02, 0.006)),
              P("text", tag="elec.lbl", c=(0, -0.28, -0.297), scale=0.13, text='{text:""}', bg=-1, lw=200)],
    "radiateur": [P("block", tag="elec.lens", block="minecraft:gray_concrete", c=(0.4, 0.12, -0.388), s=(0.03, 0.03, 0.006)),
                  P("text", tag="elec.lbl", c=(0.4, -0.02, -0.388), scale=0.12, text='{text:""}', bg=-1, lw=200)],
    "mse": [P("item", tag="elec.mod", model="elec:mse", c=(0, -0.51, 0), scale=1.004, dy=0.51),
            P("text", tag="elec.lbl", c=(0, -0.315, 0.507), scale=0.2, text='{text:""}', bg=LBL_BG, lw=200)],
}

# animated states (centre of the block_display)
ANIM = {
    "bpv": dict(up=(0, 0.04, -0.245), down=(0, 0.04, -0.262)),
    "bpr": dict(up=(0, 0.04, -0.245), down=(0, 0.04, -0.262)),
    "au": dict(up=(0, 0.04, -0.215), down=(0, 0.04, -0.238)),
    # levers of the modular board: (y, z) of the hinge and tilt around X (degrees, + = tip down)
    "coffret": dict(on=(0.127, -0.35), off=(0.103, -0.35), tilt_on=-16, tilt_off=16),
    "tgbt": dict(on=(0, 0.86, 0.305), trip=(0, 0.79, 0.305), off=(0, 0.72, 0.305)),
}
VOYANT = {"vv": ("minecraft:lime_concrete", "minecraft:green_terracotta"),
          "vr": ("minecraft:redstone_block", "minecraft:red_terracotta"),
          "vo": ("minecraft:orange_concrete", "minecraft:brown_terracotta")}


for _n in ("api", "mee", "mee_on", "mse", "mse_on"):
    MODELS[_n + "_en"] = _retex(MODELS[_n], LANG_TEX)

# item models taller than one block: smaller in the inventory and in the hand
DISPLAY = {
    "tgbt": {"gui": {"rotation": [30, 225, 0], "translation": [0, -3.2, 0], "scale": [0.33, 0.33, 0.33]},
             "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.15, 0.15, 0.15]},
             "fixed": {"rotation": [0, 0, 0], "translation": [0, -3, 0], "scale": [0.4, 0.4, 0.4]},
             "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 1.5, 0], "scale": [0.2, 0.2, 0.2]},
             "firstperson_righthand": {"rotation": [0, 45, 0], "translation": [0, -1, 0], "scale": [0.22, 0.22, 0.22]},
             "firstperson_lefthand": {"rotation": [0, 225, 0], "translation": [0, -1, 0], "scale": [0.22, 0.22, 0.22]}},
}

# ================================================================ industrial power (1.2): motor starters, distribution cabinet
TYPES.update({
    "dmot":       dict(name="Départ-moteur direct (disjoncteur-moteur + contacteur)", color="blue", cat="drv", mount="wall", solid=None, volt="v400",
                       lore=["Disjoncteur-moteur : thermique Ir réglable + magnétique 13 × Ir",
                             "ou contacteur + relais thermique (tournevis)",
                             "Bobine du contacteur KM1 : sortie Q de l'API (24 V⎓)",
                             "Démarrage direct : 6 × In pendant 1 s",
                             "Commande les moteurs câblés sur la même sortie Q",
                             "Clic droit : manette I / O · réarmement"]),
    "etoile":     dict(name="Démarreur étoile-triangle", color="blue", cat="drv", mount="wall", solid=None, volt="v400",
                       lore=["KM1 ligne · KM2 étoile Y · KM3 triangle Δ + relais thermique",
                             "Démarrage en étoile : courant ÷ 3 (≈ 2 × In)",
                             "puis passage en triangle (temporisation réglable)",
                             "Bobine KM1 : sortie Q de l'API",
                             "Clic droit : réarmer le relais thermique"]),
    "progressif": dict(name="Démarreur progressif", color="blue", cat="drv", mount="wall", solid=None, volt="v400",
                       lore=["Rampe de tension par thyristors + contacteur de by-pass",
                             "Courant limité à 3 × In pendant la rampe",
                             "Rampe et courant moteur réglables (tournevis)",
                             "Ordre de marche : sortie Q de l'API",
                             "Clic droit : acquitter un défaut"]),
    "variateur":  dict(name="Variateur de vitesse 400 V", color="blue", cat="drv", mount="wall", solid=None, volt="v400",
                       lore=["Convertisseur de fréquence : 10 à 60 Hz, vitesse ∝ fréquence",
                             "Rampe d'accélération : pas d'appel de courant",
                             "cos φ ≈ 0,95 vu du réseau",
                             "Ordre de marche : sortie Q de l'API",
                             "Clic droit : acquitter un défaut"]),
    "armoire":    dict(name="Armoire de distribution 400 V – 4 départs", color="yellow", cat="cof", mount="stand", solid="minecraft:barrier", volt=None,
                       lore=["Disjoncteur de tête Q0 + 4 départs D1 à D4",
                             "Un disjoncteur par départ : éclairage, prises, moteurs…",
                             "Tournevis sur un appareil : choix de son départ",
                             "Clic droit sur une manette : I / O de ce disjoncteur",
                             "Alimente le réseau de l'API du même numéro"]),
})
ORDER += ["dmot", "etoile", "progressif", "variateur", "armoire"]
DRIVES = ("dmot", "etoile", "progressif", "variateur")

# ---- motor starters (wall mounted on a steel plate; contactors and protection in the style of the usual DIN-rail ranges)
_KM = {"all": "km_cote", "front": ("km_face", "full")}
_RT = {"all": "km_cote", "front": ("rt_face", "full")}
_GV = {"all": "gv_cote", "front": ("gv_face", "full")}
DMOT_GV = dict(gv=0.22, km=-0.17)       # y of the motor circuit breaker and of the contactor
DMOT_RT = dict(km=0.20, rt=-0.17)       # y of the contactor and of the thermal relay (below it)
_DMOT = [
    E((0, 0, -0.48), (0.42, 0.92, 0.04), "tole"),
    E((0, -0.40, -0.455), (0.36, 0.07, 0.01), "blanc"),                               # label strip
]
MODELS["dmot"] = _DMOT + [
    E((0, DMOT_GV["gv"], -0.45), (0.42, 0.05, 0.02), "metal"),
    E((0, DMOT_GV["km"], -0.45), (0.42, 0.05, 0.02), "metal"),
    E((0, DMOT_GV["gv"], -0.36), (0.24, 0.36, 0.16), _GV),
    E((0, DMOT_GV["km"], -0.345), (0.26, 0.34, 0.19), _KM),
] + [E((x, 0.02, -0.38), (0.025, 0.06, 0.025), "noir") for x in (-0.07, 0, 0.07)]
MODELS["dmot_rt"] = _DMOT + [
    E((0, DMOT_RT["km"], -0.45), (0.42, 0.05, 0.02), "metal"),
    E((0, DMOT_RT["km"], -0.345), (0.26, 0.34, 0.19), _KM),
    E((0, DMOT_RT["rt"], -0.36), (0.26, 0.22, 0.16), _RT),
]
# rotary handle of the motor circuit breaker (origin on its axis, turns around Z: I up, O horizontal, tripped at 45°)
MODELS["gv_bouton"] = [
    E((0, 0, 0), (0.12, 0.12, 0.02), "noir"),
    E((0, 0, 0.022), (0.04, 0.13, 0.026), {"all": "noir_mat", "front": ("gv_repere", "full")}),
]
ETOILE_X = (-0.27, 0.0, 0.27)           # KM1 (line), KM2 (star), KM3 (delta)
MODELS["etoile"] = [
    E((0, 0, -0.48), (0.86, 0.90, 0.04), "tole"),
    E((0, 0.20, -0.45), (0.86, 0.05, 0.02), "metal"),
    E((0, -0.13, -0.45), (0.86, 0.05, 0.02), "metal"),
    E((0, -0.38, -0.455), (0.70, 0.07, 0.01), "blanc"),
] + [E((x, 0.20, -0.345), (0.24, 0.32, 0.19), {"all": "km_cote", "front": (f"km{i + 1}_face", "full")}) for i, x in enumerate(ETOILE_X)] + [
    E((ETOILE_X[0], -0.13, -0.36), (0.24, 0.20, 0.16), _RT),
    E((ETOILE_X[2], -0.13, -0.37), (0.12, 0.22, 0.14), {"all": "km_cote", "front": ("tempo_face", "full")}),
    E((0, 0.385, -0.39), (0.62, 0.02, 0.02), "noir"),                                 # bridges between the contactors
    E((0.135, 0.015, -0.39), (0.30, 0.02, 0.02), "noir"),
]
MODELS["progressif"] = [
    E((0, 0, -0.48), (0.44, 0.86, 0.04), "tole"),
    E((0, 0.02, -0.45), (0.44, 0.05, 0.02), "metal"),
    E((0, 0.02, -0.36), (0.34, 0.60, 0.16), {"all": "ss_cote", "front": ("ss_face", "full")}),
    E((0, -0.38, -0.455), (0.36, 0.07, 0.01), "blanc"),
]
MODELS["variateur"] = [
    E((0, 0.02, -0.38), (0.40, 0.70, 0.22), {"all": "vfd_cote", "front": ("vfd_face", "full"), "up": "noir_mat", "down": "noir_mat"}),
    E((0, -0.405, -0.475), (0.32, 0.06, 0.01), "blanc"),
]

# ---- distribution cabinet: 2 blocks high, open door; head breaker Q0 and feeders D1..D4 (4P modules)
ARM_ZR = 0.02                                       # front of the DIN rails
ARM_MODS = ((-0.17, 0.95), (-0.17, 0.47), (0.17, 0.47), (-0.17, -0.01), (0.17, -0.01))   # (x, bottom): Q0, D1, D2, D3, D4


def _arm(head_face):
    els = [
        E((0, -0.46, 0), (0.92, 0.08, 0.58), "noir"),                                 # plinth
        E((0, 0.48, -0.27), (0.90, 1.80, 0.04), "armoire"),                           # back
        E((-0.43, 0.48, 0), (0.04, 1.80, 0.54), "armoire"),
        E((0.43, 0.48, 0), (0.04, 1.80, 0.54), "armoire"),
        E((0, 1.40, -0.02), (0.92, 0.04, 0.58), "armoire"),                           # roof
        E((0, -0.405, 0), (0.82, 0.03, 0.54), "armoire"),
        E((-0.395, 0.48, 0.255), (0.03, 1.80, 0.03), "armoire"),                      # front frame
        E((0.395, 0.48, 0.255), (0.03, 1.80, 0.03), "armoire"),
        E((0, 1.365, 0.255), (0.76, 0.03, 0.03), "armoire"),
        E((0, 0.48, -0.01), (0.78, 1.74, 0.02), "tole"),                              # mounting plate
        E((0, 1.30, 0.27), (0.12, 0.10, 0.005), {"all": "blanc", "front": ("danger", "full")}),
        E((0.17, 1.02, 0.045), (0.30, 0.11, 0.07), {"all": "gris", "front": ("bornier_5", "full")}),   # incoming terminals
        E((0.17, 1.02, 0.0), (0.34, 0.05, 0.02), "metal"),
        E((0, -0.235, 0.015), (0.76, 0.31, 0.03), "noir"),                            # status screen
    ]
    els += [E((0, y0 + 0.1875, ARM_ZR - 0.01), (0.64, 0.05, 0.02), "metal") for y0 in sorted({m[1] for m in ARM_MODS})]  # DIN rails
    for i, (x, y0) in enumerate(ARM_MODS):
        els += _mod4(x, head_face if i == 0 else "mod4_disj", y0, ARM_ZR)
        els.append(E((x, y0 - 0.035, 0.04), (0.30, 0.05, 0.04), "blanc"))           # label of the feeder
    els += [E((x, 0.64, 0.035), (0.05, 1.40, 0.07), {"all": "goulotte", "front": "goulotte"}) for x in (-0.355, 0.355)]  # cable ducts
    return els


MODELS["armoire"] = _arm("mod4_ddr")
MODELS["armoire_sd"] = _arm("mod4_disj")
DISPLAY["armoire"] = DISPLAY["tgbt"]


def _lever_y(y0, state):
    return y0 + (0.147 if state == "on" else 0.123)


PARTS.update({
    "dmot": [
        P("item", tag="elec.knob", model="elec:gv_bouton", c=(0, DMOT_GV["gv"] + 0.04, -0.27), interp=3),
        P("block", tag="elec.lens", block="minecraft:black_concrete", c=(0, DMOT_GV["km"] + 0.07, -0.2485), s=(0.06, 0.035, 0.004)),
        P("text", tag="elec.mark", c=(0, DMOT_GV["gv"] - 0.11, -0.2795), scale=0.1, text='{text:""}', bg=0, lw=200),
        P("text", tag="elec.lbl", c=(0, -0.428, -0.4495), scale=0.1, text='{text:""}', bg=0, lw=340),
    ],
    "etoile": [P("block", tag=f"elec.km{i + 1}", block="minecraft:black_concrete", c=(x, 0.27, -0.2485), s=(0.06, 0.035, 0.004))
               for i, x in enumerate(ETOILE_X)] + [
        P("text", tag="elec.mark", c=(ETOILE_X[0], -0.17, -0.2795), scale=0.1, text='{text:""}', bg=0, lw=200),
        P("text", tag="elec.mark2", c=(ETOILE_X[2], -0.19, -0.2995), scale=0.1, text='{text:""}', bg=0, lw=100),
        P("text", tag="elec.lbl", c=(0, -0.408, -0.4495), scale=0.1, text='{text:""}', bg=0, lw=600),
    ],
    "progressif": [
        P("block", tag="elec.lens", block="minecraft:gray_concrete", c=(-0.09, 0.17, -0.2785), s=(0.035, 0.035, 0.004)),
        P("block", tag="elec.lens2", block="minecraft:gray_concrete", c=(0, 0.17, -0.2785), s=(0.035, 0.035, 0.004)),
        P("block", tag="elec.lens3", block="minecraft:gray_concrete", c=(0.09, 0.17, -0.2785), s=(0.035, 0.035, 0.004)),
        P("text", tag="elec.mark", c=(0, -0.17, -0.2795), scale=0.1, text='{text:""}', bg=0, lw=260),
        P("text", tag="elec.lbl", c=(0, -0.408, -0.4495), scale=0.1, text='{text:""}', bg=0, lw=340),
    ],
    "variateur": [
        P("text", tag="elec.stat", c=(0, 0.215, -0.2695), scale=0.16, text='{text:""}', bg=0, lw=150),
        P("block", tag="elec.lens", block="minecraft:gray_concrete", c=(-0.12, 0.13, -0.2685), s=(0.03, 0.03, 0.004)),
        P("block", tag="elec.lens3", block="minecraft:gray_concrete", c=(0.12, 0.13, -0.2685), s=(0.03, 0.03, 0.004)),
        P("text", tag="elec.lbl", c=(0, -0.43, -0.4695), scale=0.1, text='{text:""}', bg=0, lw=300),
    ],
    "armoire": [P("item", tag=("elec.handle" if i == 0 else f"elec.hd{i}"), model="elec:manette4_on",
                  c=(x, _lever_y(y0, "on"), ARM_ZR + 0.085), interp=3) for i, (x, y0) in enumerate(ARM_MODS)] +
               [P("text", tag=("elec.mark" if i == 0 else f"elec.fm{i}"), c=(x, y0 + 0.192, ARM_ZR + 0.1105), scale=0.13,
                  text='{text:""}', bg=0, lw=100) for i, (x, y0) in enumerate(ARM_MODS)] +
               [P("text", tag=f"elec.fl{i}", c=(x, y0 - 0.055, 0.0605), scale=0.09, text='{text:""}', bg=0, lw=300)
                for i, (x, y0) in enumerate(ARM_MODS) if i > 0] +
               [P("text", tag="elec.mark2", c=(ARM_MODS[0][0], ARM_MODS[0][1] - 0.055, 0.0605), scale=0.09, text='{text:""}', bg=0, lw=300),
                P("text", tag="elec.stat", c=(0, -0.375, 0.031), scale=0.1, text='{text:"Q0"}', bg=-14671840, lw=300)],
})
# position of the parts that move with the variant of the direct starter (contactor flag, Ir marking)
DMOT_POS = {"gv": dict(lens=(0, DMOT_GV["km"] + 0.07, -0.2485), mark=(0, DMOT_GV["gv"] - 0.11, -0.2795)),
            "rt": dict(lens=(0, DMOT_RT["km"] + 0.07, -0.2485), mark=(0, DMOT_RT["rt"] - 0.045, -0.2795))}
# click zones of the cabinet levers (in front of the cabinet, slightly out of the block so that they win against the main one)
ARM_HIT = [(x, _lever_y(y0, "on") - 0.07, 0.36) for x, y0 in ARM_MODS]

# ================================================================ MV switchgear (1.3): air-insulated modular cells, remote control desk
import math as _m
TYPES.update({
    "im":  dict(name="Cellule HTA interrupteur (arrivée / départ)", color="red", cat="hta", mount="stand", solid="minecraft:barrier", volt="vhta",
                lore=["Interrupteur-sectionneur 630 A + sectionneur de terre",
                      "Relie le jeu de barres du poste à un départ HTA",
                      "du poste source ou à un autre poste (boucle)",
                      "Télécommandable depuis le pupitre ACR",
                      "Clic droit : I / O · Maj + clic droit : mise à la terre"]),
    "qm":  dict(name="Cellule HTA protection transformateur (interrupteur-fusibles)", color="red", cat="hta", mount="stand", solid="minecraft:barrier", volt="vhta",
                lore=["Interrupteur + fusibles HTA + sectionneur de terre",
                      "Alimente et protège un transformateur",
                      "Fusible fondu : le percuteur ouvre l'interrupteur",
                      "Clic droit : I / O · Maj + clic droit : mise à la terre"]),
    "dm":  dict(name="Cellule HTA disjoncteur (protection générale)", color="red", cat="hta", mount="stand", solid="minecraft:barrier", volt="vhta",
                lore=["Disjoncteur HTA + relais de protection I>",
                      "Alimente un transformateur · seuil et temporisation réglables",
                      "Clic droit : I / O · réarmement après déclenchement",
                      "Maj + clic droit : mise à la terre"]),
    "cm":  dict(name="Cellule HTA mesure de tension", color="red", cat="hta", mount="stand", solid="minecraft:barrier", volt="vhta",
                lore=["Transformateurs de tension protégés par fusibles",
                      "Affiche la tension du jeu de barres et",
                      "la puissance appelée par le poste"]),
    "acr": dict(name="Pupitre de téléconduite HTA (ACR)", color="aqua", cat="acr", mount="stand", solid="minecraft:barrier", volt=None,
                lore=["Agence de conduite : postes sources et",
                      "interrupteurs télécommandés de tout le réseau",
                      "Ouvrir / fermer à distance · alarmes · journal",
                      "Clic droit : ouvrir la téléconduite"]),
})
ORDER += ["im", "qm", "dm", "cm", "acr"]
HTA_CELLS = ("im", "qm", "dm", "cm")

# A cell: 1 block wide, 2 blocks high, in the style of the usual metal-enclosed MV ranges (no brand): low-voltage box
# at the top, black operating panel with the mimic diagram, white cable compartment door. Front plane z = 0.42.
# Mimic panel: x -0.48..0.48, y 0.62..1.10, texture 96 x 48 (1 px = 0.01 block); LV box: y 1.12..1.40, 96 x 28.
HTA_Z = 0.4245                                       # centre of the moving parts in front of the panels
HTA_PIV, HTA_L = (-0.14, 0.84), 0.14                 # main switch: pivot, length (fixed contact above)
HTA_GPIV, HTA_GL = (0.08, 0.66), 0.06                # earthing switch blade
HTA_OPEN, HTA_GOPEN = 40, -40                        # angles of the open blades (degrees, + = towards the left)
HTA_VPIS = (0.24, 0.32, 0.40)                        # voltage presence lamps (x), at y 1.00
HTA_FLAG = (0.01, 0.91)                              # position flag (red I / green O / orange tripped)


def hta_bar(piv, length, a):
    """centre of a blade of the given length, pivoting at piv, turned by a degrees"""
    r = _m.radians(a)
    return (piv[0] - _m.sin(r) * length / 2, piv[1] + _m.cos(r) * length / 2)


def _cell(kind):
    door = {"im": "hta_porte", "qm": "hta_porte_qm", "dm": "hta_porte_dm", "cm": "hta_porte_cm"}[kind]
    bt = "hta_bt_relais" if kind in ("dm", "cm") else "hta_bt"
    return [
        E((0, -0.47, 0), (0.98, 0.06, 0.80), "noir"),                                 # plinth
        E((0, 0.46, -0.01), (0.99, 1.80, 0.82), "hta_cote"),                          # enclosure
        E((0, 0.08, 0.41), (0.96, 1.04, 0.02), {"all": "hta_cote", "front": (door, "full")}),
        E((0, 0.86, 0.41), (0.96, 0.48, 0.02), {"all": "noir_mat", "front": (f"hta_syn_{kind}", "full")}),
        E((0, 1.26, 0.41), (0.96, 0.28, 0.02), {"all": "hta_cote", "front": (bt, "full")}),
        E((0, 1.375, 0.42), (0.99, 0.03, 0.02), "hta_bande"),                        # top band
        E((0.42, 0.10, 0.435), (0.025, 0.16, 0.03), "noir"),                          # door handle
    ]


for _k in HTA_CELLS:
    MODELS[_k] = _cell(_k)
    DISPLAY[_k] = DISPLAY["tgbt"]
MODELS["acr"] = [
    E((0, 0.225, 0.04), (0.98, 0.04, 0.74), "gris_fonce"),                            # desk top
    E((0.30, -0.14, 0.02), (0.34, 0.69, 0.62), {"all": "gris", "front": ("acr_caisson", "full")}),
    E((-0.45, -0.14, 0.04), (0.04, 0.69, 0.66), "gris"),
    E((0, -0.14, -0.30), (0.86, 0.60, 0.02), "gris"),
    E((0, 0.255, -0.21), (0.22, 0.02, 0.13), "noir"),                                 # monitor foot and column
    E((0, 0.31, -0.235), (0.05, 0.10, 0.03), "noir"),
    E((0, 0.62, -0.215), (0.94, 0.52, 0.04), {"all": "noir", "front": ("acr_ecran", "full")}),
    E((-0.06, 0.255, 0.13), (0.52, 0.02, 0.17), {"all": "gris_fonce", "up": ("clavier", "full")}),
    E((0.30, 0.255, 0.15), (0.06, 0.02, 0.09), "noir"),                               # mouse
    E((-0.38, 0.275, 0.20), (0.15, 0.06, 0.19), {"all": "rouge", "up": ("acr_tel", "full")}),   # direct line
]


def _hta_parts(kind):
    out = []
    if kind != "cm":
        out += [P("block", tag="elec.sw", block="minecraft:white_concrete", c=hta_bar(HTA_PIV, HTA_L, HTA_OPEN) + (HTA_Z,),
                  s=(0.022, HTA_L, 0.006), rotz=HTA_OPEN, interp=4),
                P("block", tag="elec.es", block="minecraft:white_concrete", c=hta_bar(HTA_GPIV, HTA_GL, HTA_GOPEN) + (HTA_Z,),
                  s=(0.022, HTA_GL, 0.006), rotz=HTA_GOPEN, interp=4),
                P("block", tag="elec.lens", block="minecraft:lime_concrete", c=HTA_FLAG + (HTA_Z,), s=(0.05, 0.05, 0.006))]
    out += [P("block", tag="elec.vp", block="minecraft:gray_concrete", c=(x, 1.0, HTA_Z), s=(0.035, 0.035, 0.006)) for x in HTA_VPIS]
    out.append(P("text", tag="elec.lbl", c=(-0.17, 1.222, 0.4215), scale=0.1, text='{text:""}', bg=0, lw=220))
    if kind in ("dm", "cm"):
        out.append(P("text", tag="elec.stat", c=(0.29, 1.252, 0.4215), scale=0.065, text='{text:""}', bg=-15259625, lw=300))
    return out


PARTS.update({k: _hta_parts(k) for k in HTA_CELLS})
PARTS["acr"] = [P("text", tag="elec.scr", c=(0, 0.42, -0.1935), scale=0.16, text='{text:"ACR"}', bg=-16246740, lw=230)]
