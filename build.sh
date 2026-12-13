#!/usr/bin/env bash
# Génère le datapack et le resource pack, vérifie, puis crée les zips dans dist/.
set -euo pipefail
cd "$(dirname "$0")"
CHECK=0; DOCS=0
for a in "$@"; do case "$a" in --check) CHECK=1 ;; --docs) DOCS=1 ;; esac; done
python3 src/gen_dp.py
python3 src/gen_rp.py
if [ "$CHECK" = 1 ]; then
  [ -f ref/commands.json ] || python3 src/fetch_mcmeta.py
  python3 src/validate.py
  python3 src/sim.py | tail -1
  python3 src/sim_grid.py | tail -1
fi
if [ "$DOCS" = 1 ]; then
  python3 src/preview_ld.py >/dev/null
  python3 src/presentation.py
fi
mkdir -p dist
cp LISEZMOI.txt build/ElectricienRealiste_DP/ && cp LISEZMOI.txt build/ElectricienRealiste_RP/
rm -f dist/ElectricienRealiste_DP.zip dist/ElectricienRealiste_RP.zip
# zips reproductibles : dates fixes et ordre trié -> même SHA-1 à chaque build identique
find build/ElectricienRealiste_DP build/ElectricienRealiste_RP -exec touch -h -d "2026-01-01 00:00:00" {} +
(cd build/ElectricienRealiste_DP && find . -type f | sort | zip -X -q -@ ../../dist/ElectricienRealiste_DP.zip)
(cd build/ElectricienRealiste_RP && find . -type f | sort | zip -X -q -@ ../../dist/ElectricienRealiste_RP.zip)
echo "SHA-1 du resource pack : $(sha1sum dist/ElectricienRealiste_RP.zip | cut -d' ' -f1)"
