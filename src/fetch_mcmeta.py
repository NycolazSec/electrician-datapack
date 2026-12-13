"""Télécharge l'arbre de commandes et les registres officiels (projet misode/mcmeta) dans ref/ pour validate.py."""
import os, urllib.request
from paths import REF

BASE = "https://raw.githubusercontent.com/misode/mcmeta/summary"
os.makedirs(REF, exist_ok=True)
for remote, local in (("commands/data.json", "commands.json"), ("registries/data.json", "registries.json"),
                      ("blocks/data.json", "blocks.json"), ("version.json", "version.json")):
    print("->", local)
    urllib.request.urlretrieve(f"{BASE}/{remote}", os.path.join(REF, local))
