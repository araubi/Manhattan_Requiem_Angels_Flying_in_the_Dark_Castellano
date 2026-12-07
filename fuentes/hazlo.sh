#!/bin/bash
# Genera la MegaROM en castellano a partir del disco japonés «[f Opening]».
# Necesita pasmo y python3 (con Pillow).
# Uso: fuentes/hazlo.sh manhattan_requiem.dsk ManhattanRequiem_ES.rom
# araubi con Claude, 2026. MIT.
set -e
D=$(realpath "$1"); S=$(realpath -m "$2")
cd "$(dirname "$0")"
PASMO=${PASMO:-pasmo}
(cd rom && python3 saca_blobs.py ../../parche/ManhattanRequiem_ES.ips \
  && $PASMO mr_pagina3.asm mr_pagina3.bin mr_pagina3.sym && $PASMO mr_paso.asm mr_paso.bin \
  && $PASMO mr_lado.asm mr_lado.bin && $PASMO mr_megarom.asm b0.bin b0.sym)
cat es/trad/p*.txt > es/traduccion.txt
python3 es/build_es.py "$D" es/traduccion.txt rom/b0.bin rom/mr_pagina3.sym "$S"
sha1sum "$S"
