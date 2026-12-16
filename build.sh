#!/usr/bin/env bash
# Builds the datapack and the resource pack, checks them, then writes the zips to dist/.
#   --check  validate every command against the 26.3 and 26.4 command trees + run the simulations (FR and EN)
#   --docs   render the README images (docs/en, docs/fr)
set -euo pipefail
cd "$(dirname "$0")"
CHECK=0; DOCS=0
for a in "$@"; do case "$a" in --check) CHECK=1 ;; --docs) DOCS=1 ;; esac; done
python3 src/gen_dp.py
python3 src/gen_rp.py
if [ "$CHECK" = 1 ]; then
  [ -f ref/26.3/commands.json ] && [ -f ref/26.4/commands.json ] || python3 src/fetch_mcmeta.py
  for V in 26.3 26.4; do ELEC_MC=$V python3 src/validate.py; done
  for L in fr en; do
    echo "simulations ($L): ladder $(ELEC_LANG=$L python3 src/sim.py | tail -1) · grid $(ELEC_LANG=$L python3 src/sim_grid.py | tail -1) · diagram $(ELEC_LANG=$L python3 src/sim_sch.py | tail -1)"
  done
fi
if [ "$DOCS" = 1 ]; then
  python3 src/preview_ld.py >/dev/null
  for L in en fr; do ELEC_LANG=$L python3 src/presentation.py; done
fi
mkdir -p dist
for P in DP RP; do cp README.txt LISEZMOI.txt build/ElectricienRealiste_$P/; done
rm -f dist/ElectricienRealiste_DP.zip dist/ElectricienRealiste_RP.zip
# reproducible zips: fixed dates and sorted order -> same SHA-1 for the same sources
find build/ElectricienRealiste_DP build/ElectricienRealiste_RP -exec touch -h -d "2026-01-01 00:00:00" {} +
(cd build/ElectricienRealiste_DP && find . -type f | sort | zip -X -q -@ ../../dist/ElectricienRealiste_DP.zip)
(cd build/ElectricienRealiste_RP && find . -type f | sort | zip -X -q -@ ../../dist/ElectricienRealiste_RP.zip)
echo "resource pack SHA-1: $(sha1sum dist/ElectricienRealiste_RP.zip | cut -d' ' -f1)"
