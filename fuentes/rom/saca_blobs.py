#!/usr/bin/env python3
"""Saca del parche IPS las tres zonas de RAM del entorno de Disk BASIC que el
banco 0 copia al arrancar (blob_p0.bin, blob_dc20.bin, blob_f1c9.bin).

Se tomaron de una instantánea de un Sony HB-F900 al entrar en el cargador del
disco. No son obra de este proyecto y por eso no van como ficheros sueltos:
solo están dentro del parche, en el banco 0.

Uso:  python3 saca_blobs.py ../../parche/ManhattanRequiem_ES.ips

araubi con Claude, 2026. MIT.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "herramientas"))
from aplica_ips import aplica, TAM_ROM

# (fichero, posición en el banco 0, longitud): BLOB_* de mr_megarom.asm
BLOBS = (("blob_p0.bin", 0x02A3, 256), ("blob_dc20.bin", 0x03A3, 928), ("blob_f1c9.bin", 0x0743, 439))

rom = aplica(b"\xff" * TAM_ROM, open(sys.argv[1], "rb").read())
for nom, a, n in BLOBS:
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), nom), "wb").write(rom[a:a + n])
    print(nom, n, "bytes")
