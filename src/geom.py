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

# ================================================================ primary substation, HV side (1.7)
# The HV yard of a primary substation n°S (1..8): its devices belong to the substation of the same number.
# Chain: 63 kV line -> disconnector -> circuit breaker -> HV/MV transformer (on-load tap changer) -> 20 kV busbar
# (capacitor bank) -> MV feeder of the substation (the "source" device). Every device is 2 blocks high.
TYPES.update({
    "sht": dict(name="Sectionneur HTB 63 kV", color="red", cat="htb", mount="stand", solid="minecraft:barrier", volt="vhtb",
                lore=["Isole électriquement le poste source du réseau 63 kV",
                      "Ne coupe pas le courant : se manœuvre à vide",
                      "Verrouillé tant que le disjoncteur HTB est fermé",
                      "Clic droit : ouvrir / fermer · cadenas : consigner"]),
    "dht": dict(name="Disjoncteur HTB 63 kV", color="red", cat="htb", mount="stand", solid="minecraft:barrier", volt="vhtb",
                lore=["Coupe les courants de défaut et de surcharge",
                      "Déclenche si le transformateur dépasse 120 % pendant 10 s",
                      "Clic droit : I / O · réarmement après déclenchement"]),
    "tht": dict(name="Transformateur HTB/HTA 63 kV / 20 kV 36 MVA", color="red", cat="htb", mount="stand", solid="minecraft:barrier", volt="vhtb",
                lore=["Abaisse la tension de 63 kV à 20 kV",
                      "Alimente la ville et le départ HTA du poste source",
                      "La charge de la ville suit l'heure du jeu",
                      "Clic droit : mesures · Tournevis : charge de la ville"]),
    "rch": dict(name="Régleur en charge (régulation de tension)", color="gold", cat="htb", mount="stand", solid="minecraft:barrier", volt=None,
                lore=["17 prises de 1,5 % sur le transformateur HTB/HTA",
                      "AUTO : tient la consigne à ±1 % (5 s puis 2 s)",
                      "MANU : clic droit prise +, Maj + clic droit prise −",
                      "Tournevis : AUTO / MANU, consigne"]),
    "jdb": dict(name="Jeu de barres 20 kV", color="red", cat="htb", mount="stand", solid="minecraft:barrier", volt="vhta",
                lore=["Répartit l'énergie vers les départs HTA",
                      "Affiche U, I, P, Q et cos φ du poste source",
                      "Clic droit : mesures"]),
    "bcd": dict(name="Batterie de condensateurs 20 kV (3 × 3 Mvar)", color="aqua", cat="htb", mount="stand", solid="minecraft:barrier", volt="vhta",
                lore=["Compense la puissance réactive de la ville",
                      "Relève le cos φ et baisse le courant",
                      "AUTO : vise tan φ ≤ 0,4 · 3 gradins de 3 Mvar",
                      "MANU : clic droit gradin +, Maj + clic droit gradin −"]),
})
HTB_DEV = ("sht", "dht", "tht", "rch", "jdb", "bcd")
ORDER += list(HTB_DEV)
# Real-size models, after photos of 63/20 kV primary substations: galvanised lattice steelwork, brown porcelain
# post insulators with sheds, grey composite insulators on the 20 kV side, forced-air oil coolers.
# They are drawn at world size (1 = one block, floor y = -0.5, front +z) and shown by an item display scaled by
# BODY_SCALE: the model file holds them divided by that factor (gen_rp.model_json), within its ±1.5 bounds.
BODY_SCALE = {"sht": 2, "dht": 2, "tht": 2, "jdb": 2, "bcd": 2}
# blocks they fill around the marker: columns x, columns z (towards the front), layers from the floor
FOOT = {"sht": ((-1, 0, 1), (0,), 4), "dht": ((-1, 0, 1), (0,), 4), "jdb": ((-1, 0, 1), (0,), 4),
        "bcd": ((-1, 0, 1), (0,), 3), "tht": ((-1, 0, 1), (-1, 0, 1), 3), "rch": ((0,), (0,), 2)}
HIT_H = {"sht": 3.3, "dht": 3.3, "jdb": 3.3, "bcd": 3.0, "tht": 3.0, "rch": 1.6}   # height of their click boxes
_LAT = ("treillis", "full")


def lattice(x, z, y0, y1, wx, wz=None, seg=0.5):
    """galvanised lattice column: see-through braced panels on its four sides, corner angles, cap plate"""
    wz = wz or wx
    n = max(1, round((y1 - y0) / seg))
    h = (y1 - y0) / n
    els = [E((x, y0 + h * (i + 0.5), z), (wx, h, wz), {"front": _LAT, "back": _LAT, "px": _LAT, "nx": _LAT}) for i in range(n)]
    els += [E((x + sx * (wx / 2 - 0.015), (y0 + y1) / 2, z + sz * (wz / 2 - 0.015)), (0.04, y1 - y0, 0.04), "galva")
            for sx in (-1, 1) for sz in (-1, 1)]
    return els + [E((x, y1 + 0.015, z), (wx + 0.04, 0.03, wz + 0.04), "galva")]


def lattice_h(x0, x1, y, z, h, wz):
    """horizontal lattice beam along x"""
    n = max(1, round((x1 - x0) / (h * 2)))
    L = (x1 - x0) / n
    els = [E((x0 + L * (i + 0.5), y, z), (L, h, wz), {"front": _LAT, "back": _LAT, "up": _LAT, "down": _LAT}) for i in range(n)]
    return els + [E(((x0 + x1) / 2, y + sy * (h / 2 - 0.015), z + sz * (wz / 2 - 0.015)), (x1 - x0, 0.04, 0.04), "galva")
                  for sy in (-1, 1) for sz in (-1, 1)]


def ins(x, z, y0, h, d, core="porcelaine", shed="porc_ail", pitch=0.075):
    """post insulator from y0 to y0 + h: core and alternating large / small sheds (two squares at 45°: round look)"""
    n = max(2, round(h / pitch))
    els = [E((x, y0 + h / 2, z), (d * 0.5, h, d * 0.5), core)]
    for i in range(n):
        y = y0 + (i + 0.5) * h / n
        w = d if i % 2 == 0 else d * 0.8
        els += [E((x, y, z), (w, 0.026, w), shed), E((x, y, z), (w, 0.016, w), shed, rot=("y", 45))]
    return els


def _plate(c, s, tex, face="front"):
    return E(c, s, {"all": "blanc" if tex == "danger" else "gris", face: (tex, "full")})


# ---- disconnector: centre-break, two rotating columns per pole; the arms swing 90° to open (parts)
SHT_PH = (-1.0, 0.0, 1.0)                      # x of the 3 poles
SHT_ZC, SHT_Y, SHT_L, SHT_OPEN = 0.45, 2.52, 0.47, 90


def sht_arm(i, opened):
    """arm i (pole i // 2, column at -z then +z): centre, size, angle around Y; closed = towards the centre"""
    zc = -SHT_ZC if i % 2 == 0 else SHT_ZC
    d0 = 1 if zc < 0 else -1
    a = (SHT_OPEN if zc < 0 else -SHT_OPEN) if opened else 0
    r = _m.radians(a)
    return ((SHT_PH[i // 2] + d0 * _m.sin(r) * SHT_L / 2, SHT_Y, zc + d0 * _m.cos(r) * SHT_L / 2), (0.05, 0.05, SHT_L), a)


def _sht():
    els = []
    for x in SHT_PH:
        els += [E((x, -0.47, 0), (0.42, 0.06, 0.42), "beton")] + lattice(x, 0, -0.44, 1.44, 0.26)
        els += [E((x, 1.5, 0), (0.12, 0.08, 1.2), "galva"),                          # pole base frame
                E((x, 1.5, -0.66), (0.05, 0.04, 0.12), "galva")]                     # coupling lever
        for zc in (-SHT_ZC, SHT_ZC):
            els += [E((x, 1.58, zc), (0.14, 0.08, 0.14), "gris_fonce")]               # rotating bearing
            els += ins(x, zc, 1.62, 0.8, 0.16)
            els += [E((x, 2.45, zc), (0.12, 0.06, 0.12), "alu_fonte"),                # rotating head
                    E((x, 2.45, zc * 1.32), (0.07, 0.035, 0.12), "alu_fonte")]        # line terminal pad
    return els + [
        E((0, 1.5, -0.72), (2.06, 0.035, 0.035), "galva"),                            # inter-pole coupling tube
        E((0, 0.62, 0.21), (0.34, 0.5, 0.16), {"all": "gris", "front": ("sect_meca", "full")}),   # motor drive
        E((0.1, 1.11, 0.16), (0.035, 0.6, 0.035), "galva"),                           # drive rod
        _plate((0, 0.05, 0.1385), (0.16, 0.14, 0.003), "danger")]


# ---- SF6 live-tank circuit breaker: 3 poles on a common frame, spring operating mechanism cabinet
DHT_PH = (-1.0, 0.0, 1.0)
DHT_WIN = (-0.15, 1.18, 0.303)                 # I/O window of the mechanism cabinet (lens; mark to its right)


def _dht():
    els = []
    for lx in (-0.55, 0.55):
        els += [E((lx, -0.47, 0), (0.4, 0.06, 0.4), "beton")] + lattice(lx, 0, -0.44, 1.36, 0.24)
    els += [E((0, 1.45, 0), (2.5, 0.14, 0.28), "galva"),                              # common frame
            E((0, 1.55, -0.06), (2.3, 0.06, 0.08), "gris"),                           # linkage housing
            E((0, 0.97, 0.14), (0.5, 0.72, 0.32), {"all": "gris", "front": ("dj_armoire", "full")}),
            E((0, 1.355, 0.1), (0.3, 0.05, 0.12), "galva"),
            _plate((0.55, 0.3, 0.1365), (0.14, 0.12, 0.003), "danger")]
    for x in DHT_PH:
        els += [E((x, 1.6, 0), (0.24, 0.16, 0.24), "alu_fonte"),                       # pole base / crank case
                E((x + 0.07, 1.6, 0.126), (0.06, 0.06, 0.012), {"all": "noir", "front": ("cadran", "full")})]   # SF6 density
        els += ins(x, 0, 1.68, 0.76, 0.19)                                             # support insulator
        els += [E((x, 2.47, 0), (0.17, 0.06, 0.17), "alu_fonte")]
        els += ins(x, 0, 2.5, 0.62, 0.21)                                              # interrupting chamber
        els += [E((x, 3.17, 0), (0.17, 0.1, 0.26), "alu_fonte"),
                E((x, 3.17, 0.16), (0.08, 0.03, 0.06), "alu_fonte"),
                E((x, 3.17, -0.16), (0.08, 0.03, 0.06), "alu_fonte")]
    return els


# ---- 63/20 kV 36 MVA transformer: tank on rails, forced-air coolers with 3 fans, control cabinet,
# 63 kV bushings, 20 kV and neutral bushings, conservator (oil gauge, Buchholz relay, breather), tap changer head
def _tht():
    els = [E((0, -0.46, 0), (2.9, 0.08, 1.9), "beton")]
    els += [E((0, -0.39, zz), (2.7, 0.06, 0.08), "metal_fonce") for zz in (-0.5, 0.5)]
    els += [E((xx, -0.31, zz), (0.16, 0.12, 0.14), "noir") for xx in (-0.95, 0.95) for zz in (-0.5, 0.5)]
    els += [E((0, -0.26, 0), (2.3, 0.08, 1.3), "cuve"),
            E((0, 0.6, 0), (2.2, 1.64, 1.2), "cuve"),
            E((0, 1.445, 0), (2.28, 0.05, 1.28), "cuve"),
            E((0, 1.49, 0), (2.2, 0.04, 1.2), "cuve")]
    els += [E((xx, 0.6, 0.62), (0.06, 1.64, 0.04), "cuve") for xx in (-0.8, -0.4, 0.45)]
    els += [E((xx, 0.6, -0.62), (0.06, 1.64, 0.04), "cuve") for xx in (-0.8, -0.4, 0, 0.4, 0.8)]
    els += [E((xx * 1.12, 0.6, zz), (0.04, 1.64, 0.06), "cuve") for xx in (-1, 1) for zz in (-0.3, 0.3)]
    els += [E((-0.3, 0.55, 0.78), (1.6, 0.66, 0.34), "cuve"),                           # oil / air cooler
            E((-0.3, 1.0, 0.7), (1.5, 0.08, 0.1), "cuve"), E((-0.3, 0.12, 0.7), (1.5, 0.08, 0.1), "cuve")]
    for fx in (-0.82, -0.3, 0.22):
        els += [E((fx, 0.55, 0.955), (0.5, 0.5, 0.01), {"all": "cuve", "front": ("ventilo", "full")}),
                E((fx, 0.55, 0.97), (0.07, 0.07, 0.03), "noir")]
    els += [E((0.82, 0.42, 0.74), (0.46, 0.9, 0.28), {"all": "gris", "front": ("armoire_tr", "full")}),   # control cabinet
            E((0.82, 0.885, 0.75), (0.5, 0.03, 0.32), "gris_fonce"),
            _plate((0.75, 1.17, 0.6025), (0.3, 0.2, 0.005), "plaque_tht"),
            _plate((0.02, 1.17, 0.6025), (0.16, 0.14, 0.005), "danger")]
    for bx in (-0.6, 0.0, 0.6):                                                          # 63 kV bushings
        els += [E((bx, 1.6, -0.1), (0.22, 0.18, 0.22), "cuve"), E((bx, 1.71, -0.1), (0.17, 0.04, 0.17), "alu_fonte")]
        els += ins(bx, -0.1, 1.73, 1.05, 0.18)
        els += [E((bx, 2.82, -0.1), (0.1, 0.08, 0.1), "alu_fonte"), E((bx, 2.91, -0.1), (0.04, 0.1, 0.04), "alu_fonte")]
    for hx in (-0.45, -0.15, 0.15):                                                      # 20 kV bushings
        els += ins(hx, 0.38, 1.51, 0.36, 0.12) + [E((hx, 1.9, 0.38), (0.05, 0.06, 0.05), "alu_fonte")]
    els += ins(0.42, 0.38, 1.51, 0.26, 0.1) + [E((0.42, 1.79, 0.38), (0.04, 0.05, 0.04), "alu_fonte")]   # neutral
    els += [E((0, 2.3, -0.5), (1.7, 0.30, 0.38), "cuve"), E((0, 2.3, -0.5), (1.7, 0.38, 0.30), "cuve"),   # conservator
            E((-0.865, 2.3, -0.5), (0.03, 0.26, 0.26), "cuve"), E((0.865, 2.3, -0.5), (0.03, 0.26, 0.26), "cuve"),
            E((0.884, 2.3, -0.5), (0.008, 0.12, 0.12), {"all": "noir", "px": ("cadran", "full")}),        # oil level
            E((0.6, 1.81, -0.5), (0.06, 0.6, 0.2), "cuve"), E((-0.6, 1.81, -0.5), (0.06, 0.6, 0.2), "cuve"),
            E((0.25, 1.81, -0.4), (0.05, 0.6, 0.05), "cuve"), E((0.25, 1.8, -0.4), (0.12, 0.1, 0.12), "gris"),  # Buchholz
            E((-0.99, 2.3, -0.5), (0.24, 0.04, 0.04), "cuve"), E((-1.13, 1.72, -0.5), (0.04, 1.16, 0.04), "cuve"),
            E((-1.13, 1.03, -0.5), (0.1, 0.22, 0.1), "silicagel"),                                       # breather
            E((0.75, 1.58, 0.15), (0.3, 0.14, 0.3), "cuve"), E((0.75, 1.67, 0.15), (0.22, 0.04, 0.22), "cuve"),  # tap changer head
            E((0.75, 1.56, 0.36), (0.08, 0.08, 0.08), "gris"),
            E((-0.8, 1.55, 0.3), (0.14, 0.08, 0.14), "gris")]                                           # pressure relief
    return els


# ---- 20 kV busbar: lattice gantry, tubular bars on composite post insulators, insulating covers,
# droppers to the cable sealing ends of the MV cables going down to the ground
def _jdb():
    els = []
    for lx in (-1.15, 1.15):
        els += [E((lx, -0.47, 0), (0.36, 0.06, 0.9), "beton")] + lattice(lx, 0, -0.44, 2.55, 0.24, 0.8)
    for zz in (-0.3, 0.3):
        els += lattice_h(-1.03, 1.03, 2.65, zz, 0.2, 0.16)
    els += lattice_h(-1.03, 1.03, 1.38, 0.3, 0.16, 0.16)
    for px in (-0.6, 0.0, 0.6):
        for zz in (-0.3, 0.3):
            els += ins(px, zz, 2.75, 0.3, 0.13, core="silicone", shed="silicone", pitch=0.06)
            els += [E((px, 3.07, zz), (0.08, 0.04, 0.08), "alu_fonte")]
        els += [E((px, 3.12, 0), (0.07, 0.07, 0.9), "alu"),
                E((px, 3.12, -0.46), (0.12, 0.12, 0.1), "capot"),
                E((px, 2.55, 0.42), (0.035, 1.1, 0.035), "alu"),
                E((px, 3.12, 0.42), (0.05, 0.05, 0.08), "alu_fonte"),
                E((px, 1.44, 0.4), (0.14, 0.04, 0.14), "galva")]
        els += ins(px, 0.42, 1.46, 0.5, 0.11, core="terminaison", shed="terminaison", pitch=0.07)
        els += [E((px, 1.99, 0.42), (0.1, 0.07, 0.1), "capot"),
                E((px, 0.4, 0.42), (0.07, 1.8, 0.07), "cable"),
                E((px, -0.12, 0.42), (0.11, 0.76, 0.11), "terminaison")]
    return els + [_plate((1.15, 0.2, 0.4065), (0.14, 0.12, 0.003), "danger")]


# ---- 20 kV capacitor bank: insulated rack, one tier of 10 capacitor units per step, damping reactors on top
BCD_WIN = (0.094, -0.235, 0.4615)              # step display on the plate of the rack


def _bcd():
    els = [E((0, -0.46, 0), (2.5, 0.08, 0.9), "beton"), E((0, -0.4, 0), (2.4, 0.04, 0.8), "galva")]
    for ix in (-1.0, 1.0):
        for iz in (-0.28, 0.28):
            els += ins(ix, iz, -0.38, 0.42, 0.13, core="silicone", shed="silicone", pitch=0.06)
    els += [E((xx, 1.3, zz), (0.05, 2.5, 0.05), "galva") for xx in (-1.12, 1.12) for zz in (-0.34, 0.34)]
    for y in (0.06, 0.88, 1.70):
        els += [E((0, y + 0.02, 0), (2.3, 0.04, 0.74), "galva")]
        for cz in (-0.17, 0.17):
            for cx in (-0.8, -0.4, 0.0, 0.4, 0.8):
                els += [E((cx, y + 0.33, cz), (0.3, 0.58, 0.16), "condo"),
                        E((cx, y + 0.67, cz), (0.035, 0.1, 0.035), "porcelaine_bt")]
            els += [E((0, y + 0.72, cz), (1.7, 0.025, 0.025), "alu")]
    els += [E((0, 2.55, 0), (2.3, 0.04, 0.74), "galva")]
    for rx in (-0.6, 0.0, 0.6):
        els += ins(rx, 0, 2.57, 0.14, 0.1, core="silicone", shed="silicone", pitch=0.05)
        els += [E((rx, 2.86, 0), (0.28, 0.3, 0.28), "bobine"), E((rx, 2.86, 0), (0.28, 0.26, 0.28), "bobine", rot=("y", 45))]
    return els + [_plate((0, -0.2, 0.44), (0.5, 0.25, 0.04), "gradins")]


# ---- motor-drive unit of the on-load tap changer: cabinet on its stand, drive shaft and bevel gear
RCH_WIN = (0, 0.83, 0.1825)


def _rch():
    return [
        E((0, -0.47, 0), (0.7, 0.06, 0.5), "beton"),
        E((-0.24, -0.2, -0.05), (0.06, 0.5, 0.06), "galva"), E((0.24, -0.2, -0.05), (0.06, 0.5, 0.06), "galva"),
        E((0, 0.02, -0.05), (0.6, 0.04, 0.1), "galva"),
        E((0, 0.55, 0), (0.62, 0.92, 0.36), {"all": "gris", "front": ("regleur_ed", "full")}),
        E((0, 1.025, 0), (0.68, 0.03, 0.42), "gris_fonce"),
        E((0, 1.215, -0.08), (0.05, 0.37, 0.05), "metal"),
        E((0, 1.4, -0.08), (0.11, 0.1, 0.11), "gris"),
        E((0, 1.4, -0.32), (0.04, 0.04, 0.38), "metal"),
        E((0.16, 0.04, 0.0), (0.06, 0.1, 0.06), "noir"),
        E((0.16, -0.22, 0.0), (0.04, 0.46, 0.04), "cable")]


for _k, _f in (("sht", _sht), ("dht", _dht), ("tht", _tht), ("jdb", _jdb), ("bcd", _bcd), ("rch", _rch)):
    MODELS[_k] = _f()
for _k in HTB_DEV:
    DISPLAY[_k] = DISPLAY["tgbt"]
_STAT = lambda y=1.62: P("text", tag="elec.stat", c=(0, y, 0), scale=0.26, text='{text:""}', bg=-14671840, lw=300, billboard="vertical")
PARTS.update({
    "sht": [_STAT(3.0)] + [P("block", tag=f"elec.b{i + 1}", block="minecraft:iron_block", c=sht_arm(i, False)[0],
                              s=sht_arm(i, False)[1], interp=6) for i in range(6)],
    "dht": [_STAT(3.45), P("block", tag="elec.lens", block="minecraft:red_concrete", c=DHT_WIN, s=(0.06, 0.06, 0.006)),
            P("text", tag="elec.mark", c=(DHT_WIN[0] + 0.13, DHT_WIN[1] - 0.03, DHT_WIN[2] + 0.001), scale=0.2, text='{text:""}', bg=0, lw=80)],
    "tht": [_STAT(3.25)],
    "rch": [_STAT(1.85), P("text", tag="elec.mark", c=RCH_WIN, scale=0.2, text='{text:""}', bg=0, lw=200)],
    "jdb": [_STAT(3.4)],
    "bcd": [_STAT(3.25), P("text", tag="elec.mark", c=BCD_WIN, scale=0.2, text='{text:""}', bg=0, lw=70)],
})

# ================================================================ hospital backup power (1.7)
# The emergency supply of a hospital, after the usual French installations (NF C 15-211, medical locations):
#   transformer n°N --(I)--> automatic transfer switch (ais) --(II)-- diesel generating set (ge) n°N
#   the boards fed by transformer N follow the switch; a UPS (asi) bridges the gap on the board it backs up.
# Generic designs, no brand: sound-proofed generating set on its fuel tank, changeover switch cabinet, UPS tower.
TYPES.update({
    "ge": dict(name="Groupe électrogène diesel 400 V (capoté)", color="dark_green", cat="sec", mount="stand",
               solid="minecraft:barrier", volt=None,
               lore=["Secours du transformateur de même numéro",
                     "100 à 500 kVA · 1500 tr/min · 400 V 50 Hz",
                     "Prêt à débiter en 7 s · réservoir de gazole intégré",
                     "AUTO : démarre à la demande de l'inverseur",
                     "Clic droit : marche / arrêt (MANU) · Maj : arrêt d'urgence"]),
    "ais": dict(name="Inverseur de sources automatique (Normal / Secours)", color="gold", cat="sec", mount="stand",
                solid="minecraft:barrier", volt=None,
                lore=["Bascule les tableaux du transformateur de même numéro",
                      "sur le groupe électrogène en cas de coupure",
                      "Positions I (Normal) · 0 · II (Secours)",
                      "Retour au Normal après 10 s de tension stable",
                      "Maj + clic droit : essai · Tournevis : AUTO / MANU"]),
    "asi": dict(name="Onduleur (ASI) on-line double conversion", color="aqua", cat="sec", mount="stand",
                solid="minecraft:barrier", volt=None,
                lore=["Alimentation sans interruption d'un tableau",
                      "10 à 200 kVA · 10 min d'autonomie à pleine charge",
                      "Tient le tableau le temps que le groupe démarre",
                      "Clic droit : marche / arrêt · bip : sur batterie"]),
})
SEC_DEV = ("ge", "ais", "asi")
ORDER += list(SEC_DEV)
BODY_SCALE["ge"] = 2
FOOT.update({"ge": ((-1, 0, 1), (0,), 2), "ais": ((0,), (0,), 2), "asi": ((0,), (0,), 2)})
HIT_H.update({"ge": 1.9, "ais": 1.9, "asi": 1.75})


# ---- generating set: sound-proofed canopy on its double-walled fuel tank, controller and emergency stop on the
# front door, radiator outlet louvres (+x) and air intake (-x) at the ends, exhaust silencer and stack on the roof
GE_CTRL = (-0.95, 0.95, 0.546)                 # controller window (screen: mark, lamp: lens)
GE_STACK = (1.06, 1.9, -0.25)                  # top of the exhaust stack (smoke)


def _ge():
    side = ("ge_flanc", "full")
    els = [E((0, -0.31, 0), (2.94, 0.38, 1.12), {"all": "ge_cuve", "front": ("ge_cuve_f", "full"), "back": ("ge_cuve_f", "full")}),
           E((0, -0.105, 0), (2.98, 0.03, 1.15), "noir"),
           E((0, 0.62, 0), (2.9, 1.44, 1.08), {"all": "ge_capot", "front": side, "back": side,
                                                "px": ("ge_grille", "full"), "nx": ("ge_grille", "full")}),
           E((0, 1.36, 0), (2.96, 0.04, 1.14), "ge_capot_f")]
    els += [E((x, 1.41, z), (0.07, 0.06, 0.02), "noir") for x in (-1.0, 1.0) for z in (-0.3, 0.3)]          # lifting eyes
    els += [E((0.55, 1.56, -0.25), (0.9, 0.2, 0.2), "ge_echap"),                                            # silencer
            E((0.55, 1.56, -0.25), (0.9, 0.2, 0.2), "ge_echap", rot=("x", 45)),
            E((0.55, 1.56, -0.25), (0.94, 0.12, 0.12), "noir")]
    els += [E((x, 1.43, -0.25), (0.05, 0.08, 0.16), "noir") for x in (0.25, 0.85)]                          # brackets
    els += [E((1.06, 1.72, -0.25), (0.1, 0.34, 0.1), "ge_echap"),                                           # stack
            E((1.06, 1.9, -0.25), (0.14, 0.025, 0.14), "noir"),
            E((-0.2, 1.42, 0.25), (0.5, 0.08, 0.3), "ge_capot_f")]                                          # roof air outlet hood
    els += [E(GE_CTRL, (0.42, 0.3, 0.012), {"all": "noir", "front": ("ge_ctrl", "full")}),
            E((-0.6, 0.98, 0.548), (0.11, 0.11, 0.006), "jaune"),                                            # emergency stop
            E((-0.6, 0.98, 0.562), (0.07, 0.07, 0.03), "rouge"),
            E((-0.6, 0.98, 0.552), (0.035, 0.035, 0.012), "noir")]
    els += [E((x, 0.55, 0.553), (0.03, 0.11, 0.02), "noir") for x in (-0.52, 0.42, 1.36)]                    # door handles
    els += [E((1.2, -0.25, 0.565), (0.11, 0.11, 0.008), {"all": "noir", "front": ("cadran", "full")}),       # fuel gauge
            E((1.38, -0.08, 0.3), (0.1, 0.04, 0.1), "jaune"),                                                # filler cap
            E((-1.47, -0.2, 0.4), (0.02, 0.06, 0.12), "cuivre"),                                             # earth terminal
            _plate((0.0, 1.15, 0.5415), (0.14, 0.12, 0.003), "danger"),
            _plate((-0.25, 1.15, 0.5415), (0.22, 0.12, 0.003), "plaque_ge")]
    return els


# ---- automatic transfer switch: floor-standing cabinet, controller on the door, window on the motorised
# changeover switch (rotary handle I - 0 - II, a part) and the two "source available" lamps
AIS_Z = 0.2                                    # front of the door
AIS_HDL = (0.0, 0.475, AIS_Z + 0.012)          # centre of the rotary handle
AIS_ANG = {1: 55, 0: 0, 2: -55}                # handle angle (around the front axis) for I, 0, II
AIS_HL = 0.13                                  # length of the handle, from the hub


def ais_hdl(pos):
    """rotary handle of the changeover switch in position pos (1 = I, 0, 2 = II): centre, size, angle around Z"""
    a = AIS_ANG[pos]
    r = _m.radians(a)
    return ((AIS_HDL[0] - _m.sin(r) * AIS_HL / 2, AIS_HDL[1] + _m.cos(r) * AIS_HL / 2, AIS_HDL[2]), (0.035, AIS_HL, 0.025), a)
AIS_LCD = (-0.01, 1.125, AIS_Z + 0.003)
AIS_LAMP = (-0.183, -0.02, AIS_Z + 0.004)      # lamp "Normal available"; "Standby available" at -x


def _ais():
    return [
        E((0, -0.45, -0.1), (0.92, 0.1, 0.58), "noir"),
        E((0, 0.475, -0.1), (0.9, 1.75, 0.6), {"all": "gris", "front": ("ais_porte", "full")}),
        E((0, 1.37, -0.1), (0.94, 0.04, 0.64), "gris_fonce"),
        E((0.39, 0.7, AIS_Z + 0.015), (0.03, 0.14, 0.03), "noir"),                                          # door handle
        E(AIS_HDL[:2] + (AIS_Z + 0.006,), (0.13, 0.13, 0.012), "gris_fonce"),                               # handle boss
        E((AIS_LAMP[0], AIS_LAMP[1], AIS_Z + 0.006), (0.08, 0.08, 0.012), "metal"),                         # lamp bezels
        E((-AIS_LAMP[0], AIS_LAMP[1], AIS_Z + 0.006), (0.08, 0.08, 0.012), "metal"),
        _plate((0.0, -0.3, AIS_Z + 0.0015), (0.14, 0.12, 0.003), "danger")]


# ---- UPS: double-conversion tower, touch screen and mimic diagram at the top, air intake grille, battery
# compartment below
ASI_Z = 0.35
ASI_LCD = (0.0, 1.0, ASI_Z + 0.003)
ASI_LED = (0.0, 0.83, ASI_Z + 0.004)


def _asi():
    return [
        E((x, -0.48, z), (0.06, 0.04, 0.06), "noir") for x in (-0.24, 0.24) for z in (-0.38, 0.28)] + [
        E((0, 0.36, -0.05), (0.6, 1.68, 0.8), {"all": "asi_cote", "front": ("asi_face", "full")}),
        E((0, 1.215, -0.05), (0.62, 0.03, 0.82), "noir_mat"),
        E((0.24, -0.2, ASI_Z + 0.012), (0.03, 0.1, 0.02), "gris_fonce")]


for _k, _f in (("ge", _ge), ("ais", _ais), ("asi", _asi)):
    MODELS[_k] = _f()
    DISPLAY[_k] = DISPLAY["tgbt"]
_STAT2 = lambda y: P("text", tag="elec.stat", c=(0, y, 0), scale=0.22, text='{text:""}', bg=-14671840, lw=300, billboard="vertical")
PARTS.update({
    "ge": [_STAT2(2.35),
           P("text", tag="elec.mark", c=(GE_CTRL[0] - 0.035, GE_CTRL[1] + 0.03, GE_CTRL[2] + 0.0075), scale=0.1, text='{text:""}', bg=0, lw=260),
           P("block", tag="elec.lens", block="minecraft:gray_concrete", c=(GE_CTRL[0] + 0.155, GE_CTRL[1] - 0.09, GE_CTRL[2] + 0.007),
             s=(0.035, 0.035, 0.006))],
    "ais": [_STAT2(1.75),
            P("block", tag="elec.hdl", block="minecraft:black_concrete", c=ais_hdl(1)[0], s=ais_hdl(1)[1], rotz=ais_hdl(1)[2], interp=4),
            P("text", tag="elec.mark", c=AIS_LCD, scale=0.1, text='{text:""}', bg=0, lw=220),
            P("block", tag="elec.lens", block="minecraft:gray_concrete", c=AIS_LAMP, s=(0.05, 0.05, 0.006)),
            P("block", tag="elec.lens2", block="minecraft:gray_concrete", c=(-AIS_LAMP[0],) + AIS_LAMP[1:], s=(0.05, 0.05, 0.006))],
    "asi": [_STAT2(1.65),
            P("text", tag="elec.mark", c=ASI_LCD, scale=0.1, text='{text:""}', bg=0, lw=200),
            P("block", tag="elec.lens", block="minecraft:gray_concrete", c=ASI_LED, s=(0.3, 0.02, 0.006))],
})


# ================================================================ big hospital loads (1.7)
# Three-phase 400 V loads of a hospital, wired like any load: on a PLC output, or direct on the board of their
# network (the default when placed). Their apparent power is that of real equipment of the kind (generic designs,
# no brand): it is what makes a 400 kVA hospital with a few devices instead of hundreds of heaters.
GROS_VA = {"gfroid": 100000, "cta": 25000, "irm": 80000, "scanner": 60000, "sterilo": 45000, "four": 40000,
           "baie": 8000, "ascenseur": 18000, "baie_sto": 5000, "baie_res": 3000}
_amps = lambda va: round(va / (3 ** 0.5 * 400))
TYPES.update({
    "gfroid": dict(name="Groupe froid à condensation par air 100 kVA", color="aqua", cat="out", mount="stand",
                   solid="minecraft:barrier", volt="v400",
                   lore=["Eau glacée 7 / 12 °C pour la climatisation", f"400 V triphasé · 100 kVA ({_amps(100000)} A par phase)",
                         "2 compresseurs scroll · 6 ventilateurs", "Câblé en direct sur un tableau (schéma)"]),
    "cta": dict(name="Centrale de traitement d'air double flux 25 kVA", color="aqua", cat="out", mount="stand",
                solid="minecraft:barrier", volt="v400",
                lore=["Air neuf filtré soufflé, air vicié repris", f"400 V triphasé · 25 kVA ({_amps(25000)} A par phase)",
                      "Ventilateurs à variateur · filtres F7 et F9"]),
    "irm": dict(name="IRM 1,5 tesla 80 kVA", color="light_purple", cat="out", mount="stand", solid="minecraft:barrier", volt="v400",
                lore=["Imagerie par résonance magnétique", f"400 V triphasé · 80 kVA en acquisition ({_amps(80000)} A)",
                      "Aimant supraconducteur refroidi à l'hélium", "⚠ Champ magnétique : aucun objet en fer"]),
    "scanner": dict(name="Scanner (tomodensitomètre) 60 kVA", color="light_purple", cat="out", mount="stand",
                    solid="minecraft:barrier", volt="v400",
                    lore=["Tube à rayons X tournant à 3 tours par seconde", f"400 V triphasé · 60 kVA ({_amps(60000)} A par phase)",
                          "⚠ Rayons X : salle plombée"]),
    "sterilo": dict(name="Stérilisateur à vapeur (autoclave) 45 kVA", color="white", cat="out", mount="stand",
                    solid="minecraft:barrier", volt="v400",
                    lore=["Cycle 134 °C · générateur de vapeur électrique", f"400 V triphasé · 45 kVA ({_amps(45000)} A par phase)",
                          "Double porte : côté sale, côté propre"]),
    "four": dict(name="Four mixte de cuisine centrale 40 kVA", color="white", cat="out", mount="stand",
                 solid="minecraft:barrier", volt="v400",
                 lore=["20 niveaux · vapeur et air pulsé", f"400 V triphasé · 40 kVA ({_amps(40000)} A par phase)"]),
    "baie": dict(name="Baie informatique (serveurs) 8 kVA", color="dark_aqua", cat="out", mount="stand",
                 solid="minecraft:barrier", volt="v400",
                 lore=["42 U : 17 serveurs, switchs, console", f"400 V triphasé · 8 kVA maxi ({_amps(8000)} A par phase)",
                       "La charge suit l'activité des serveurs", "À secourir par un onduleur"]),
    "ascenseur": dict(name="Machinerie d'ascenseur 18 kVA", color="gray", cat="out", mount="stand",
                      solid="minecraft:barrier", volt="v400",
                      lore=["Treuil sans réducteur et armoire de manœuvre", "Ascenseur de lits 2 500 kg",
                            f"400 V triphasé · 18 kVA ({_amps(18000)} A par phase)"]),
    "baie_sto": dict(name="Baie de stockage (baies de disques) 5 kVA", color="dark_aqua", cat="out", mount="stand",
                     solid="minecraft:barrier", volt="v400",
                     lore=["42 U : contrôleurs, 216 disques, sauvegarde sur bandes", f"400 V triphasé · 5 kVA maxi ({_amps(5000)} A par phase)",
                           "Sauvegardes la nuit", "À secourir par un onduleur"]),
    "baie_res": dict(name="Baie réseau (cœur de réseau) 3 kVA", color="dark_aqua", cat="out", mount="stand",
                     solid="minecraft:barrier", volt="v400",
                     lore=["42 U : brassage, commutateur de cœur, routeur, pare-feu", f"400 V triphasé · 3 kVA maxi ({_amps(3000)} A par phase)",
                           "À secourir par un onduleur"]),
})
GROS_DEV = tuple(GROS_VA)
ORDER += list(GROS_DEV)
for _t in ("gfroid", "cta", "irm", "scanner"):
    BODY_SCALE[_t] = 2
FOOT.update({"gfroid": ((-1, 0, 1), (0, -1), 2), "cta": ((-1, 0, 1), (0,), 2), "irm": ((-1, 0, 1), (0, -1), 2),
             "scanner": ((-1, 0, 1), (0, -1), 2), "sterilo": ((0, 1), (0,), 2), "four": ((0,), (0,), 2),
             "baie": ((0,), (0,), 2), "ascenseur": ((0, 1), (0,), 2), "baie_sto": ((0,), (0,), 2), "baie_res": ((0,), (0,), 2)})
HIT_H.update({"gfroid": 1.95, "cta": 1.95, "irm": 2.0, "scanner": 1.95, "sterilo": 1.95, "four": 1.9, "baie": 1.98, "ascenseur": 1.9,
              "baie_sto": 1.98, "baie_res": 1.98})
GROS_STAT_Y = {"gfroid": 1.95, "cta": 1.85, "irm": 2.1, "scanner": 1.95, "sterilo": 1.8, "four": 1.75, "baie": 1.78, "ascenseur": 1.7,
               "baie_sto": 1.78, "baie_res": 1.78}
GROS_CX = {"sterilo": 0.5, "ascenseur": 0.5}       # centre of the two-block devices (x), for the status display


# ---- air-cooled chiller: skid, compressor and pump section below, V-shaped finned coils above, 6 fans on top,
# control box and main isolator on the front, chilled water connections at one end
GF_CTRL = (0.95, 0.08, 0.497)


def _gfroid():
    zc = -0.5
    els = [E((0, -0.46, zc), (2.96, 0.08, 1.96), "metal_fonce"),
           E((0, -0.02, zc), (2.9, 0.8, 1.9), {"all": "gf_tole", "front": ("gf_bas", "full"), "back": ("gf_bas", "full"),
                                               "px": ("gf_bout", "full"), "nx": ("gf_bout", "full")}),
           E((0, 0.83, zc), (2.86, 0.9, 1.84), {"all": "gf_tole", "front": ("gf_batt", "full"), "back": ("gf_batt", "full"),
                                                "px": ("gf_batt", "full"), "nx": ("gf_batt", "full")}),
           E((0, 1.3, zc), (2.94, 0.04, 1.94), "gf_tole")]
    els += [E((x, 0.83, z), (0.07, 0.9, 0.07), "gf_tole") for x in (-1.44, 1.44) for z in (zc - 0.935, zc + 0.935)]
    els += [E((x, 1.39, z), (0.9, 0.14, 0.9), {"all": "gf_tole", "up": ("gf_ventilo", "full")})
            for x in (-0.96, 0.0, 0.96) for z in (zc - 0.47, zc + 0.47)]
    els += [E(GF_CTRL, (0.72, 0.56, 0.03), {"all": "gf_tole", "front": ("gf_ctrl", "full")}),
            E((0.35, 0.12, 0.507), (0.18, 0.22, 0.012), "jaune"),                          # main isolator
            E((0.35, 0.12, 0.52), (0.06, 0.16, 0.03), "rouge"),
            _plate((-0.9, 0.2, 0.4815), (0.14, 0.12, 0.003), "danger")]
    els += [E((-1.52, 0.0, z), (0.1, 0.18, 0.18), "noir") for z in (zc - 0.35, zc + 0.35)]     # insulated water pipes
    els += [E((-1.56, 0.0, z), (0.03, 0.26, 0.26), "metal") for z in (zc - 0.35, zc + 0.35)]   # flanges
    return els


# ---- air handling unit: casing of insulated panels on a plinth, access doors (filters, fans, coils, heat
# recovery wheel), supply and return ducts on top, drive box at the end
def _cta():
    els = [E((0, -0.45, 0), (2.96, 0.1, 0.92), "metal_fonce"),
           E((0, 0.36, 0), (2.92, 1.52, 0.88), {"all": "cta_tole", "front": ("cta_face", "full"), "back": ("cta_face", "full"),
                                                "px": ("cta_bout", "full"), "nx": ("cta_bout", "full")})]
    for x in (-0.95, 0.95):
        els += [E((x, 1.16, 0), (0.86, 0.08, 0.72), "noir"),                                # flexible collars
                E((x, 1.34, 0), (0.78, 0.3, 0.64), "alu")]                                   # rectangular ducts
    els += [E((x, 0.42, 0.455), (0.03, 0.16, 0.03), "noir") for x in (-1.12, -0.38, 0.38, 1.12)]
    els += [E((1.49, 0.55, 0.12), (0.05, 0.46, 0.4), {"all": "gris", "px": ("cta_var", "full")})]
    return els


# ---- 1.5 T MRI scanner: magnet housing with rounded edges, front bezel around the bore, patient table
IRM_ZF = -0.33                                 # front of the bezel


def _irm():
    zc = -0.92
    cap = {"all": "irm_capot", "front": ("irm_face", "full"), "back": ("irm_dos", "full")}
    return [E((0, 0.62, zc), (2.5, 2.24, 1.1), cap),
            E((0, 0.62, zc - 0.01), (2.72, 1.8, 1.04), "irm_capot"),
            E((0, 0.62, zc - 0.01), (2.24, 2.24, 1.04), "irm_capot"),
            E((0, 0.62, IRM_ZF - 0.02), (1.6, 1.6, 0.04), {"all": "irm_capot", "front": ("irm_anneau", "full")}),
            E((0, -0.13, 0.15), (0.5, 0.74, 0.6), "irm_capot"),                              # table pedestal
            E((0, 0.3, -0.3), (0.62, 0.12, 1.5), {"all": "blanc", "up": ("irm_matelas", "full")}),
            E((0, 0.22, -0.3), (0.5, 0.04, 1.4), "gris")]


# ---- CT scanner: gantry ring on its feet, patient table going through the bore
TDM_ZF = -0.345


def _scanner():
    zc = -0.75
    cap = {"all": "tdm_capot", "front": ("tdm_face", "full"), "back": ("tdm_face", "full")}
    return [E((0, 0.5, zc), (2.3, 1.98, 0.8), cap),
            E((0, 0.55, zc), (1.98, 2.1, 0.76), "tdm_capot"),
            E((0, -0.47, zc), (1.7, 0.06, 1.0), "gris_fonce"),
            E((0, -0.15, 0.15), (0.45, 0.7, 0.7), "tdm_capot"),
            E((0, 0.27, -0.25), (0.5, 0.1, 1.5), {"all": "blanc", "up": ("irm_matelas", "full")}),
            E((0, 0.2, -0.25), (0.42, 0.04, 1.4), "gris")]


# ---- steam steriliser: stainless chamber cabinet with its vertical sliding door, control column, kick plate
def _sterilo():
    return [E((0.5, -0.45, 0), (1.96, 0.1, 0.98), "gris_fonce"),
            E((0.25, 0.5, 0), (1.44, 1.86, 0.96), {"all": "inox", "front": ("ster_porte", "full"), "back": ("ster_porte", "full")}),
            E((1.23, 0.5, -0.02), (0.48, 1.86, 0.92), {"all": "inox", "front": ("ster_ctrl", "full")}),
            E((0.5, 1.45, 0), (1.98, 0.04, 0.98), "inox"),
            E((0.85, 0.55, 0.495), (0.04, 0.3, 0.04), "metal_fonce")]


# ---- combi oven: stand with tray rails, oven with its glass door and control panel
def _four():
    return [E((0, -0.3, 0), (0.9, 0.4, 0.84), {"all": "inox", "front": ("four_bas", "full")}),
            E((0, 0.65, 0), (0.92, 1.5, 0.86), {"all": "inox", "front": ("four_face", "full")}),
            E((0.18, 0.62, 0.445), (0.04, 0.5, 0.04), "metal_fonce"),
            E((-0.25, 1.45, -0.25), (0.1, 0.1, 0.1), "metal_fonce")]


# ---- server racks (1.8): 42 U cabinets 600 x 1070 x 2000 mm, perforated front door and split rear door, 19"
# equipment drawn unit by unit (1 U = 44.45 mm), vertical PDUs at the rear. Three kinds, as in a real data room:
# compute (servers), storage (disk arrays, tape backup) and network (patching, core switch, router, firewalls).
# Equipment, from the top: (kind, height in U). Kinds: pp patch panel, cm cable manager, sw 48-port switch,
# fo fibre patch panel, s1 1 U server, s2 2 U server, sff 2 U array of 24 small drives, lff 2 U shelf of 12 large
# drives, kvm console drawer, lto tape autoloader, core modular core switch, rt router, fw firewall, v and v2 blanking panels (1 and 2 U).
RACK_U = 42
RACKS = {
    "baie": [("pp", 1), ("cm", 1), ("sw", 1), ("cm", 1), ("sw", 1), ("fo", 1), ("v", 1)] + [("s1", 1)] * 6 + [("v", 1)]
            + [("s2", 2)] * 5 + [("kvm", 1), ("v", 1)] + [("s2", 2)] * 4 + [("v2", 2)] + [("s2", 2)] * 2 + [("v2", 2)],
    "baie_sto": [("pp", 1), ("cm", 1), ("sw", 1), ("sw", 1), ("fo", 1), ("v", 1)] + [("sff", 2)] * 5 + [("lff", 2)] * 4
                + [("v", 1), ("kvm", 1)] + [("s2", 2)] * 2 + [("v2", 2)] + [("lto", 2)] * 2 + [("v2", 2)] * 3,
    "baie_res": [("pp", 1), ("cm", 1)] * 4 + [("fo", 1)] * 2 + [("sw", 1), ("cm", 1)] * 3 + [("v", 1), ("core", 7), ("v", 1),
                ("rt", 2), ("fw", 1), ("fw", 1), ("v", 1), ("s1", 1), ("s1", 1)] + [("v2", 2)] * 5,
}
assert all(sum(u for _k, u in lay) == RACK_U for lay in RACKS.values())
RACK_DEV = tuple(RACKS)
# kinds whose front has lights (an overlay of animated lights, lit only when the rack is on)
RACK_LIT = ("sw", "s1", "s2", "sff", "lff", "kvm", "lto", "core", "rt", "fw")
RACK_REAR = {"s1": "eq_ar1", "s2": "eq_ar2", "sff": "eq_ar2", "lff": "eq_ar2", "lto": "eq_ar2", "rt": "eq_ar2",
             "sw": "eq_arn", "fw": "eq_arn", "kvm": "noir", "core": "eq_arc", "pp": "eq_arp", "cm": "eq_arp", "fo": "eq_arp",
             "v": "noir", "v2": "noir"}
RACK_Y0, RACK_UH = -0.41, 1.84 / RACK_U          # bottom of the 19" rails, height of 1 U (scaled to the cabinet)
RACK_ZF = 0.40                                   # front of the equipment (the door is 6 cm in front)
RACK_STATES = ("on", "boot", "veille")           # lights: running, starting (POST), servers shut down


def _rack_slots(t):
    """(kind, U, index of the kind, y bottom, y top) from the top of the cabinet"""
    top, seen = RACK_Y0 + RACK_U * RACK_UH, {}
    for k, u in RACKS[t]:
        i = seen[k] = seen.get(k, -1) + 1
        yield k, u, i, top - u * RACK_UH, top
        top -= u * RACK_UH


def _rack(t):
    els = [E((x, -0.485, z), (0.05, 0.03, 0.05), "metal_fonce") for x in (-0.25, 0.25) for z in (-0.43, 0.43)]   # levelling feet
    els += [E((0, -0.45, 0), (0.58, 0.04, 0.94), "noir"),                                                         # plinth
            E((0, 1.465, 0), (0.6, 0.04, 0.98), {"all": "noir_mat", "up": ("baie_toit", "full")}),               # roof, cable entries
            E((-0.29, 0.5, 0), (0.02, 1.9, 0.94), {"all": "noir_mat", "nx": ("baie_cote", "full")}),              # side panels
            E((0.29, 0.5, 0), (0.02, 1.9, 0.94), {"all": "noir_mat", "px": ("baie_cote", "full")}),
            E((0, 0.5, 0.47), (0.6, 1.9, 0.02), {"all": "noir_mat", "front": ("baie_porte", "full"), "back": ("baie_porte", "full")}),
            E((0, 0.5, -0.47), (0.6, 1.9, 0.02), {"all": "noir_mat", "back": ("baie_porte_ar", "full"), "front": ("baie_porte_ar", "full")}),
            E((0.255, 0.56, 0.488), (0.03, 0.18, 0.016), "metal"),                                               # swing handle
            E((0.255, 0.62, 0.497), (0.018, 0.018, 0.004), "metal_fonce")]                                       # its lock
    els += [E((-0.296, y, 0.47), (0.012, 0.07, 0.03), "metal_fonce") for y in (-0.25, 0.5, 1.25)]               # hinges
    els += [E((x, 0.52, -0.488), (0.02, 0.14, 0.016), "metal") for x in (-0.03, 0.03)]                          # rear handles
    els += [E((x, 0.5, RACK_ZF - 0.01), (0.03, 1.88, 0.02), {"all": "metal_fonce", "front": ("baie_rail", "full")})
            for x in (-0.255, 0.255)]                                                                             # 19" rails
    els += [E((x, 0.5, -0.4), (0.035, 1.72, 0.05), {"all": "noir", "back": ("pdu", "full")}) for x in (-0.262, 0.262)]  # PDUs
    for k, u, i, y0, y1 in _rack_slots(t):
        zf = RACK_ZF + {"cm": 0.018, "pp": 0.006, "fo": 0.006}.get(k, 0)
        back = RACK_REAR[k]
        els.append(E((0, (y0 + y1) / 2, (zf - 0.4) / 2), (0.48, y1 - y0 - 0.002, zf + 0.4),
                     {"all": "noir", "front": (f"eq_{k}", "full"), "back": (back, "full") if back != "noir" else "noir"}))
    return els


def _rack_lights(t, state):
    """overlay of the lights (item display at full brightness), 4 mm in front of the equipment"""
    return [E((0, (y0 + y1) / 2, RACK_ZF + 0.004), (0.48, y1 - y0 - 0.002, 0.001),
              {"all": None, "front": (f"led_{k}_{state}_{(i + u) % 3}", "full")})
            for k, u, i, y0, y1 in _rack_slots(t) if k in RACK_LIT]


# ---- lift machine room: gearless machine (motor, traction sheave, brake) on its bedplate, ropes going up
# to the car, controller cabinet beside it
def _ascenseur():
    els = [E((0, -0.45, 0), (0.94, 0.1, 0.8), "metal_fonce"),
           E((0, 0.0, -0.12), (0.62, 0.8, 0.5), {"all": "asc_moteur"}),
           E((0, 0.0, 0.22), (0.72, 0.72, 0.18), {"all": "metal_fonce", "front": ("asc_poulie", "full"), "back": ("asc_poulie", "full")}),
           E((0, 0.44, -0.12), (0.34, 0.1, 0.3), "rouge"),
           E((1.0, 0.45, -0.1), (0.86, 1.86, 0.5), {"all": "gris", "front": ("asc_armoire", "full")})]
    els += [E((x, 0.86, 0.3), (0.02, 1.28, 0.02), "metal") for x in (-0.2, -0.07, 0.07, 0.2)]
    return els


for _k, _f in (("gfroid", _gfroid), ("cta", _cta), ("irm", _irm), ("scanner", _scanner), ("sterilo", _sterilo),
               ("four", _four), ("ascenseur", _ascenseur)):
    MODELS[_k] = _f()
    DISPLAY[_k] = DISPLAY["tgbt"]
for _k in RACK_DEV:
    MODELS[_k] = _rack(_k)
    DISPLAY[_k] = DISPLAY["tgbt"]
    for _s in RACK_STATES:
        MODELS[f"{_k}_{_s}"] = _rack_lights(_k, _s)
MODELS["baie_off"] = []                          # lights out: an empty model
_STAT3 = lambda t: P("text", tag="elec.stat", c=(GROS_CX.get(t, 0), GROS_STAT_Y[t], 0 if t not in ("gfroid", "irm", "scanner") else -0.5),
                     scale=0.22, text='{text:""}', bg=-14671840, lw=300, billboard="vertical")
GROS_LENS = {"gfroid": ((GF_CTRL[0] + 0.25, GF_CTRL[1] + 0.18, GF_CTRL[2] + 0.017), (0.05, 0.05, 0.006)),
             "cta": ((1.25, 0.95, 0.445), (0.05, 0.05, 0.006)),
             "irm": ((0, 1.2, IRM_ZF + 0.004), (0.5, 0.03, 0.006)),
             "scanner": ((0, 1.25, TDM_ZF + 0.004), (0.6, 0.03, 0.006)),
             "sterilo": ((1.23, 1.05, 0.443), (0.05, 0.05, 0.006)),
             "four": ((0.36, 1.2, 0.434), (0.04, 0.04, 0.006)),
             "baie": ((0, 1.405, 0.4815), (0.36, 0.014, 0.006)),        # status bar at the top of the door
             "baie_sto": ((0, 1.405, 0.4815), (0.36, 0.014, 0.006)),
             "baie_res": ((0, 1.405, 0.4815), (0.36, 0.014, 0.006)),
             "ascenseur": ((1.25, 1.2, 0.153), (0.05, 0.05, 0.006))}
for _t in GROS_DEV:
    _c, _s = GROS_LENS[_t]
    PARTS[_t] = [_STAT3(_t), P("block", tag="elec.lens", block="minecraft:gray_concrete", c=_c, s=_s)]
for _t in RACK_DEV:
    PARTS[_t].append(P("item", tag="elec.leds", model="elec:baie_off", c=(0, 0, 0)))

# ---- status screens (1.8): no text floats above a device any more. The live status of these devices is written on a
# flat screen laid on their front (+z), beside their controls; it sits just in front of the front-most surface of the
# model behind it. (x, bottom edge y, scale, line width in font pixels): width = lw x 0.025 x scale.
SCREEN = {"transfo": (0, 0.0, 0.1, 230), "source": (0, 0.0, 0.12, 220),
          "sht": (0, 0.79, 0.06, 300), "dht": (0, 0.74, 0.065, 300), "tht": (0.82, 0.5, 0.06, 300),
          "rch": (0, 0.45, 0.075, 300), "jdb": (-1.15, 0.2, 0.06, 300), "bcd": (0, -0.14, 0.06, 300),
          "ge": (-0.95, 1.08, 0.1, 300), "ais": (0, 0.84, 0.12, 240), "asi": (0, 0.66, 0.085, 260),
          "gfroid": (-0.4, 0.14, 0.11, 160), "cta": (1.25, 1.05, 0.12, 160), "irm": (0, 1.28, 0.12, 160),
          "scanner": (0, 1.33, 0.12, 160), "sterilo": (0.25, 1.2, 0.12, 160), "four": (-0.15, 1.12, 0.12, 160),
          "ascenseur": (1.0, 0.95, 0.1, 160), "baie": (0, 1.3, 0.1, 200), "baie_sto": (0, 1.3, 0.1, 200),
          "baie_res": (0, 1.3, 0.1, 200)}


def front_z(t, x0, x1, y0, y1):
    """front-most z of the model of t over the rectangle x0..x1, y0..y1 (elements turned on an axis are left out)"""
    zs = [e["c"][2] + e["s"][2] / 2 for e in MODELS[t] if "rot" not in e
          and e["c"][0] - e["s"][0] / 2 < x1 and e["c"][0] + e["s"][0] / 2 > x0
          and e["c"][1] - e["s"][1] / 2 < y1 and e["c"][1] + e["s"][1] / 2 > y0]
    return max(zs)


for _t, (_x, _y, _s, _lw) in SCREEN.items():
    _w, _h = _lw * 0.025 * _s, 3 * 10 * 0.025 * _s
    _z = round(front_z(_t, _x - _w / 2, _x + _w / 2, _y, _y + _h) + 0.004, 4)
    PARTS[_t] = [dict(p, c=(_x, _y, _z), scale=_s, lw=_lw, billboard=None) if p.get("billboard") else p for p in PARTS[_t]]
# the motor's label: flat on the top of its frame, read from the front
_mt = max(e["c"][1] + e["s"][1] / 2 for e in MODELS["moteur"] if "rot" not in e
          and abs(e["c"][0]) < e["s"][0] / 2 and abs(e["c"][2] - 0.05) < e["s"][2] / 2)
PARTS["moteur"] = [dict(p, c=(0, round(_mt + 0.003, 4), 0.14), rotx=-90, billboard=None) if p.get("billboard") else p
                   for p in PARTS["moteur"]]
assert not any(p.get("billboard") for _ps in PARTS.values() for p in _ps), "a text still turns to the player"
