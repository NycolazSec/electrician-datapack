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
                    lore=["8 entrées %I0.0–%I0.7 · 8 sorties %Q0.0–%Q0.7", "Alimentation 230 V~ / E-S 24 V⎓", "Clic droit : RUN / STOP"]),
    "pc":      dict(name="PC de programmation (AutoLadder)", color="aqua", cat="pc", mount="stand", solid="minecraft:barrier", volt=None,
                    lore=["Éditeur ladder + visualisation en ligne", "Clic droit : ouvrir le logiciel", "Tournevis : choisir l'API cible"]),
    "coffret": dict(name="Coffret modulaire (disjoncteur + différentiel)", color="yellow", cat="cof", mount="wall", solid="minecraft:barrier", volt=None,
                    lore=["Disjoncteur 10 à 125 A · courbes B, C, D", "Pouvoir de coupure 3 à 25 kA · DDR 30 / 300 mA",
                          "Alimente le réseau de l'API du même numéro", "Clic droit : I / O · Tournevis : réglages"]),
    "bpv":     dict(name="Bouton poussoir vert (NO)", color="green", cat="in", mount="wall", solid=None, volt="v24",
                    lore=["Contact normalement ouvert", "Câblage : tournevis → entrée %I"]),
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
                    lore=["Éclaire réellement (niveau 15)", "Se pose au mur ou au plafond"]),
    "moteur":  dict(name="Moteur asynchrone triphasé 400 V", color="blue", cat="out", mount="stand", solid="minecraft:barrier", volt="v400",
                    lore=["1,5 kW · 1450 tr/min", "Commandé par contacteur (sortie %Q)"]),
    "conv":    dict(name="Tapis convoyeur", color="dark_aqua", cat="out", mount="stand", solid="minecraft:smooth_stone_slab[type=bottom]", volt="v400",
                    lore=["Transporte joueurs, mobs et objets", "dans le sens des flèches"]),
    "mse":     dict(name="Module de sortie redstone (relais)", color="gray", cat="out", mount="block", solid="minecraft:polished_blackstone", volt="v24",
                    lore=["Devient un bloc de redstone", "quand la sortie %Q est à 1"]),
}
TYPES.update({
    "source":    dict(name="Poste source HTB/HTA 63 kV / 20 kV", color="red", cat="src", mount="stand", solid="minecraft:barrier", volt="vhtb",
                      lore=["Alimente les transformateurs HTA/BT", "Clic droit : départ HTA fermé / ouvert", "⚠ 63 kV – consignation obligatoire"]),
    "transfo":   dict(name="Transformateur HTA/BT 20 kV / 400 V", color="red", cat="tr", mount="stand", solid="minecraft:barrier", volt="vhta",
                      lore=["Alimente les coffrets BT reliés", "Puissance réglable 25 à 400 kVA", "Clic droit : interrupteur HTA", "⚠ 20 kV"]),
    "borne":     dict(name="Borne de recharge VE 7 kW", color="green", cat="load", mount="wall", solid=None, volt="v230",
                      lore=["Consomme 7,4 kW (32 A) en charge", "Clic droit : démarrer / arrêter la charge"]),
    "radiateur": dict(name="Radiateur électrique 2 kW", color="gold", cat="out", mount="wall", solid=None, volt="v230",
                      lore=["Commandé par une sortie Q", "Consomme 2 kW (8,7 A)"]),
    "tgbt":      dict(name="TGBT – disjoncteur de puissance 100 à 630 A", color="yellow", cat="cof", mount="stand", solid="minecraft:barrier", volt=None,
                      lore=["Disjoncteur boîtier moulé 3P · Icu 25 à 100 kA", "Réglage thermique Ir 0,7 à 1 × In · option Vigi",
                            "Alimente le réseau de l'API du même numéro", "Clic droit : I / O · déclenché = manette au milieu"]),
    "cpi":       dict(name="Contrôleur permanent d'isolement (CPI)", color="aqua", cat="mon", mount="wall", solid=None, volt=None,
                      lore=["Obligatoire en régime IT", "Signale le 1er défaut d'isolement sans couper", "Clic droit : acquitter l'alarme / test"]),
})
ORDER = ["api", "pc", "coffret", "bpv", "bpr", "au", "com", "cap", "mee", "vv", "vr", "vo", "lampe", "moteur", "conv", "mse",
         "radiateur", "borne", "transfo", "source", "tgbt", "cpi"]

TOOLS = {
    "tournevis": dict(name="Tournevis isolé 1000 V", color="gold", lore=["Clic droit sur un appareil : câblage", "(n° d'API et voie d'E/S)"], parent="minecraft:item/handheld"),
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
# Modular board: white enclosure, DIN rail, 2P breaker + 2P RCD (white modules, dark grey toggles) and terminals.
# The rating, curve and breaking capacity printed on the modules are text displays (they follow the settings).
_COF_SHELL = [
    E((0, 0, -0.48), (0.80, 0.90, 0.04), "blanc"),
    E((0.38, 0, -0.36), (0.04, 0.90, 0.20), "blanc"),
    E((-0.38, 0, -0.36), (0.04, 0.90, 0.20), "blanc"),
    E((0, 0.43, -0.36), (0.72, 0.04, 0.20), "blanc"),
    E((0, -0.43, -0.36), (0.72, 0.04, 0.20), "blanc"),
    E((0, 0, -0.455), (0.70, 0.80, 0.01), "tole"),
    E((0, 0.17, -0.44), (0.70, 0.05, 0.02), "metal"),                                # DIN rail
    E((-0.19, 0.17, -0.385), (0.17, 0.27, 0.10), {"all": "mod_cote", "front": ("mod_disj", "full")}),
    E((0.22, 0.17, -0.40), (0.13, 0.16, 0.07), {"all": "gris", "front": ("bornier_gris", "full")}),
    E((0, 0.375, -0.448), (0.12, 0.10, 0.005), {"all": "blanc", "front": ("danger", "full")}),
    E((0, -0.47, -0.36), (0.12, 0.05, 0.12), "noir"),
]
MODELS["coffret"] = _COF_SHELL + [E((0.0, 0.17, -0.385), (0.17, 0.27, 0.10), {"all": "mod_cote", "front": ("mod_ddr", "full")})]
MODELS["coffret_sd"] = _COF_SHELL + [E((0.0, 0.17, -0.40), (0.17, 0.27, 0.07), {"all": "mod_cote", "front": ("obturateur", "full")})]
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
    "api": [P("text", tag="elec.led", c=(0.16, -0.105, -0.211), scale=0.22, text='{text:"API"}', bg=0, lw=200)],
    "pc": [P("text", tag="elec.scr", c=(0, 0.42, -0.1), scale=0.2, text='{text:"AutoLadder"}', bg=-15724009, lw=420)],
    "coffret": [
        P("block", tag="elec.handle", block="minecraft:gray_concrete", c=(-0.19, 0.205, -0.322), s=(0.10, 0.045, 0.035), interp=3),
        P("block", tag="elec.ind", block="minecraft:lime_concrete", c=(-0.125, 0.268, -0.334), s=(0.025, 0.014, 0.004)),
        P("block", tag="elec.handle2", block="minecraft:gray_concrete", c=(0.0, 0.205, -0.322), s=(0.10, 0.045, 0.035)),
        P("text", tag="elec.mark", c=(-0.19, 0.052, -0.3345), scale=0.13, text='{text:"C16"}', bg=0, lw=60),
        P("text", tag="elec.mark2", c=(0.0, 0.052, -0.3345), scale=0.13, text='{text:"30 mA"}', bg=0, lw=60),
        P("text", tag="elec.stat", c=(0, -0.35, -0.33), scale=0.15, text='{text:"Q1"}', bg=-14671840, lw=280),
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
    "coffret": dict(on=(-0.19, 0.205, -0.322), off=(-0.19, 0.145, -0.322)),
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
