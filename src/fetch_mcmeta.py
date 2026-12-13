"""Downloads the official command tree and registries (misode/mcmeta project) of every supported
Minecraft version into ref/<version>/ for validate.py."""
import os, urllib.request
from paths import REF

VERSIONS = ("26.3", "26.4")
for v in VERSIONS:
    base = f"https://raw.githubusercontent.com/misode/mcmeta/{v}-summary"
    os.makedirs(os.path.join(REF, v), exist_ok=True)
    for remote, local in (("commands/data.json", "commands.json"), ("registries/data.json", "registries.json"),
                          ("blocks/data.json", "blocks.json"), ("version.json", "version.json")):
        print("->", v, local)
        urllib.request.urlretrieve(f"{base}/{remote}", os.path.join(REF, v, local))
