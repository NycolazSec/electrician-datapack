# -*- coding: utf-8 -*-
"""Sound events of the resource pack (namespace elec): files in src/sounds/ (made by gen_sounds.py),
subtitles FR / EN. The datapack plays them with snd() (util.py)."""

# event: (files, subtitle FR, subtitle EN, options of each sound in sounds.json)
LOOP = {"attenuation_distance": 12}
EVENTS = {
    # modular devices and moulded-case breaker
    "disj.on":        (["disj_on_1", "disj_on_2"], "Disjoncteur enclenché", "Breaker closes", {}),
    "disj.off":       (["disj_off_1", "disj_off_2"], "Disjoncteur ouvert", "Breaker opens", {}),
    "disj.trip":      (["disj_trip_1", "disj_trip_2"], "Disjoncteur déclenché", "Breaker trips", {}),
    "disj.hs":        (["disj_hs"], "Disjoncteur détruit", "Breaker destroyed", {"attenuation_distance": 32}),
    "ddr.test":       (["ddr_test"], "Test du différentiel", "RCD test", {}),
    "tgbt.on":        (["tgbt_on"], "Disjoncteur de puissance enclenché", "Power breaker closes", {}),
    "tgbt.off":       (["tgbt_off"], "Disjoncteur de puissance ouvert", "Power breaker opens", {}),
    "tgbt.trip":      (["tgbt_trip"], "Disjoncteur de puissance déclenché", "Power breaker trips", {"attenuation_distance": 24}),
    "verrou":         (["verrou"], "Manette condamnée", "Handle locked out", {}),
    # control
    "contacteur.on":  (["contacteur_on_1", "contacteur_on_2"], "Contacteur collé", "Contactor pulls in", {}),
    "contacteur.off": (["contacteur_off_1", "contacteur_off_2"], "Contacteur retombé", "Contactor drops out", {}),
    "relais":         (["relais_1", "relais_2"], "Relais", "Relay clicks", {}),
    "bouton.on":      (["bouton_on_1", "bouton_on_2"], "Bouton poussoir enfoncé", "Push button pressed", {}),
    "bouton.off":     (["bouton_off_1", "bouton_off_2"], "Bouton poussoir relâché", "Push button released", {}),
    "au.frappe":      (["au_frappe"], "Arrêt d'urgence frappé", "Emergency stop hit", {}),
    "au.rearm":       (["au_rearm"], "Arrêt d'urgence déverrouillé", "Emergency stop released", {}),
    "commutateur":    (["commutateur_1", "commutateur_2"], "Commutateur", "Selector switch", {}),
    "api.runstop":    (["api_runstop"], "Automate RUN / STOP", "PLC RUN / STOP", {}),
    "api.demarrage":  (["api_demarrage"], "Automate sous tension", "PLC powers up", {}),
    "transfert":      (["transfert"], "Transfert du programme", "Program transfer", {}),
    "clavier":        (["clavier_1", "clavier_2", "clavier_3"], "Clavier", "Keyboard", {}),
    # loads
    "moteur.demarrage": (["moteur_demarrage"], "Moteur démarre", "Motor starts", {}),
    "moteur.marche":  (["moteur_marche"], "Moteur tourne", "Motor runs", LOOP),
    "moteur.arret":   (["moteur_arret"], "Moteur s'arrête", "Motor stops", {}),
    "convoyeur":      (["convoyeur"], "Convoyeur", "Conveyor runs", LOOP),
    "moteur.bloque":  (["moteur_bloque"], "Moteur bloqué grogne", "Jammed motor groans", LOOP),
    "moteur.grille":  (["moteur_grille"], "Moteur grille", "Motor burns out", {"attenuation_distance": 24}),
    "variateur":      (["variateur"], "Variateur siffle", "Drive whines", LOOP),
    "progressif":     (["progressif"], "Démarreur progressif bourdonne", "Soft starter buzzes", LOOP),
    "borne.debut":    (["borne_debut"], "Recharge démarrée", "Charging starts", {}),
    "borne.fin":      (["borne_fin"], "Recharge arrêtée", "Charging stops", {}),
    # HV / LV network
    "transfo":        (["transfo"], "Transformateur ronronne", "Transformer hums", LOOP),
    "poste":          (["poste"], "Poste source ronronne", "Substation hums", {"attenuation_distance": 16}),
    "hta":            (["hta"], "Interrupteur HTA manœuvré", "HV switch operated", {"attenuation_distance": 24}),
    "mise_sous_tension": (["mise_sous_tension"], "Mise sous tension", "Energised", {}),
    "fusibles":       (["fusibles"], "Fusibles HTA fondus", "HV fuses blow", {"attenuation_distance": 32}),
    "omt":            (["omt"], "Interrupteur HTA télécommandé", "Remote-controlled HV switch", {"attenuation_distance": 24}),
    "malt":           (["malt"], "Sectionneur de terre manœuvré", "Earthing switch operated", {"attenuation_distance": 16}),
    "acr.alarme":     (["acr_alarme"], "Alarme de téléconduite", "Control room alarm", {"attenuation_distance": 16}),
    "acr.bip":        (["acr_bip"], "Commande à distance envoyée", "Remote command sent", {}),
    # hospital backup power
    "ge.demarrage":   (["ge_demarrage"], "Groupe électrogène démarre", "Generating set starts", {"attenuation_distance": 32}),
    "ge.marche":      (["ge_marche"], "Groupe électrogène tourne", "Generating set runs", {"attenuation_distance": 24}),
    "ge.arret":       (["ge_arret"], "Groupe électrogène s'arrête", "Generating set stops", {"attenuation_distance": 32}),
    "ais.bascule":    (["ais_bascule"], "Inverseur de sources bascule", "Transfer switch operates", {"attenuation_distance": 16}),
    "asi.bip":        (["asi_bip"], "Onduleur sur batterie", "UPS on battery", {}),
    # faults
    "arc.petit":      (["arc_petit_1", "arc_petit_2"], "Arc électrique", "Electric arc", {"attenuation_distance": 24}),
    "arc.fort":       (["arc_fort"], "Court-circuit violent", "Violent short circuit", {"attenuation_distance": 48}),
    "etincelle":      (["etincelle_1", "etincelle_2"], "Étincelles", "Sparks", {}),
    "choc":           (["choc"], "Électrisation", "Electric shock", {}),
    "cpi.alarme":     (["cpi_alarme"], "Alarme du CPI", "IMD alarm", {"attenuation_distance": 24}),
    "cpi.ack":        (["cpi_ack"], "Alarme acquittée", "Alarm acknowledged", {}),
    "cpi.test":       (["cpi_test"], "Test du CPI", "IMD test", {}),
    # tools and installation
    "vat.presence":   (["vat_presence"], "VAT : présence de tension", "Voltage tester: live", {}),
    "vat.absence":    (["vat_absence"], "VAT : absence de tension", "Voltage tester: dead", {}),
    "vat.ht":         (["vat_ht"], "VAT : haute tension !", "Voltage tester: high voltage!", {}),
    "multimetre":     (["multimetre"], "Multimètre", "Multimeter", {}),
    "pince":          (["pince"], "Pince ampèremétrique", "Clamp meter", {}),
    "cadenas.pose":   (["cadenas_pose"], "Cadenas posé", "Padlock fitted", {}),
    "cadenas.retrait": (["cadenas_retrait"], "Cadenas retiré", "Padlock removed", {}),
    "tournevis":      (["tournevis_1", "tournevis_2"], "Tournevis", "Screwdriver", {}),
    "pose":           (["pose"], "Appareil posé", "Device installed", {}),
    "demontage":      (["demontage"], "Appareil démonté", "Device removed", {}),
}
FILES = sorted({f for v in EVENTS.values() for f in v[0]})
