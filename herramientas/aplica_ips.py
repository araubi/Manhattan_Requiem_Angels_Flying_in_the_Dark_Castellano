#!/usr/bin/env python3
"""Aplica ManhattanRequiem_ES.ips a tu propio disco japonés de Manhattan Requiem
(«[f Opening]», 720 KB) y crea la MegaROM en castellano. Comprueba las sumas.

Uso:  python3 aplica_ips.py manhattan_requiem.dsk ManhattanRequiem_ES.ips ManhattanRequiem_ES.rom

El parche no se aplica al disco tal cual, sino a una imagen base de 1 MB:
FFh, con el disco copiado a partir de la posición 4000h (banco 1 de la MegaROM).

araubi con Claude, 2026. MIT.
"""
import hashlib
import sys

SHA1_DSK = "1ef83ea71a0017359def06d2d0dea6176309eac3"
SHA1_DSK_FERPECT = "00422d4b82dfdac398063a0937b169275f0c656b"
SHA1_ES = "ed2cfdbe9141d22bae0b14bfa6f7e0dfa74a84c5"
TAM_ROM = 0x100000


def base(dsk):
    """Imagen base del parche: 1 MB de FFh con el disco en 4000h."""
    b = bytearray(b"\xff" * TAM_ROM)
    b[0x4000:0x4000 + len(dsk)] = dsk
    return bytes(b)


def aplica(orig, ips):
    if ips[:5] != b"PATCH":
        raise ValueError("el fichero no es un IPS")
    r = bytearray(orig)
    k = 5
    while ips[k:k + 3] != b"EOF":
        a = int.from_bytes(ips[k:k + 3], "big")
        n = int.from_bytes(ips[k + 3:k + 5], "big")
        k += 5
        if n == 0:                                   # registro RLE
            n = int.from_bytes(ips[k:k + 2], "big")
            datos = ips[k + 2:k + 3] * n
            k += 3
        else:
            datos = ips[k:k + n]
            k += n
        if len(r) < a + n:
            r += b"\0" * (a + n - len(r))
        r[a:a + n] = datos
    return bytes(r)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    dsk = open(sys.argv[1], "rb").read()
    h = hashlib.sha1(dsk).hexdigest()
    if h == SHA1_DSK_FERPECT:
        sys.exit("Este disco tiene la presentación dañada. Se necesita la versión «[f Opening]» (SHA-1 %s)." % SHA1_DSK)
    if h != SHA1_DSK:
        sys.exit("Disco desconocido (SHA-1 %s). Se necesita el disco japonés «[f Opening]» de 720 KB con SHA-1 %s." % (h, SHA1_DSK))
    nueva = aplica(base(dsk), open(sys.argv[2], "rb").read())
    if hashlib.sha1(nueva).hexdigest() != SHA1_ES:
        sys.exit("El resultado no coincide con la traducción esperada.")
    open(sys.argv[3], "wb").write(nueva)
    print("OK: %s (Manhattan Requiem en castellano v1.0)" % sys.argv[3])


if __name__ == "__main__":
    main()
