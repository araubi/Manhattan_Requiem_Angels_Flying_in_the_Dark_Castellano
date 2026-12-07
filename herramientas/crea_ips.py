#!/usr/bin/env python3
"""Crea un parche IPS (con registros RLE para las zonas de un solo byte).

Uso:  python3 crea_ips.py manhattan_requiem.dsk traducida.rom parche.ips

La base del parche es la imagen de 1 MB que crea aplica_ips.base() a partir del disco.

araubi con Claude, 2026. MIT.
"""
import sys
from aplica_ips import aplica, base

MAX = 0xFFFF


def crea_ips(orig, nueva):
    if len(nueva) < len(orig):
        raise SystemExit("IPS no puede acortar un fichero.")
    out = bytearray(b"PATCH")
    n = len(nueva)
    i = 0
    while i < n:
        if i < len(orig) and orig[i] == nueva[i]:
            i += 1
            continue
        # Fin del tramo distinto: se admiten huecos de hasta 4 bytes iguales para no partirlo.
        j = i
        while j < n and j - i < MAX:
            if j >= len(orig) or orig[j] != nueva[j]:
                j += 1
                continue
            k = j
            while k < n and k < len(orig) and orig[k] == nueva[k] and k - j < 5:
                k += 1
            if k - j >= 5 or k >= n:
                break
            j = min(k, i + MAX)
        tramo = nueva[i:j]
        p = 0
        while p < len(tramo):
            # Racha de un mismo byte: registro RLE si pasa de 8 bytes.
            q = p
            while q < len(tramo) and tramo[q] == tramo[p] and q - p < MAX:
                q += 1
            if q - p > 8:
                a = i + p
                if a == 0x454F46:
                    raise SystemExit("posición 454F46h: no se puede codificar en IPS")
                out += a.to_bytes(3, "big") + b"\0\0" + (q - p).to_bytes(2, "big") + tramo[p:p + 1]
                p = q
                continue
            # Tramo literal hasta la próxima racha larga.
            q = p
            while q < len(tramo):
                r = q
                while r < len(tramo) and tramo[r] == tramo[q] and r - q <= 8:
                    r += 1
                if r - q > 8:
                    break
                q = r
            a = i + p
            if a == 0x454F46:
                raise SystemExit("posición 454F46h: no se puede codificar en IPS")
            out += a.to_bytes(3, "big") + (q - p).to_bytes(2, "big") + tramo[p:q]
            p = q
        i = j
    out += b"EOF"
    return bytes(out)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    a = base(open(sys.argv[1], "rb").read())
    b = open(sys.argv[2], "rb").read()
    p = crea_ips(a, b)
    assert aplica(a, p) == b
    open(sys.argv[3], "wb").write(p)
    print("IPS de %d bytes" % len(p))
