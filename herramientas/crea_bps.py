#!/usr/bin/env python3
# Crea y aplica parches BPS (formato de byuu). araubi con Claude, 2026. MIT.
# uso: crea_bps.py disco.dsk rom_traducida.rom parche.bps
import sys, zlib, struct

def num(n):
    o = bytearray()
    while True:
        x = n & 0x7F; n >>= 7
        if n == 0: o.append(0x80 | x); return bytes(o)
        o.append(x); n -= 1

def crea(src, dst, meta=b''):
    out = bytearray(b'BPS1' + num(len(src)) + num(len(dst)) + num(len(meta)) + meta)
    lit = bytearray(); srel = 0; trel = 0; t = 0; n = len(dst)
    def accion(cmd, ln): out.extend(num(((ln - 1) << 2) | cmd))
    def vacia():
        if lit: accion(1, len(lit)); out.extend(lit); lit.clear()
    def rel(d): return num((abs(d) << 1) | (1 if d < 0 else 0))
    while t < n:
        # 1) copia del origen (desplazado o en el mismo sitio)
        best = (0, None)
        for off in (t, t - 0x4000):
            if 0 <= off < len(src):
                k = 0
                while t + k < n and off + k < len(src) and dst[t + k] == src[off + k]: k += 1
                if k > best[0]: best = (k, off)
        # 2) repetición del byte anterior (relleno)
        r = 0
        if t > 0:
            while t + r < n and dst[t + r] == dst[t - 1]: r += 1
        if best[0] >= 8 and best[0] >= r:
            vacia(); k, off = best
            if off == t: accion(0, k)
            else:
                out.extend(num(((k - 1) << 2) | 2)); out.extend(rel(off - srel)); srel = off + k
            t += k
        elif r >= 8:
            vacia(); out.extend(num(((r - 1) << 2) | 3)); out.extend(rel((t - 1) - trel)); trel = t - 1 + r; t += r
        else:
            lit.append(dst[t]); t += 1
    vacia()
    out += struct.pack('<II', zlib.crc32(src), zlib.crc32(dst))
    out += struct.pack('<I', zlib.crc32(out))
    return bytes(out)

def aplica(src, p):
    assert p[:4] == b'BPS1'
    i = 4
    def rd():
        nonlocal i
        d = 0; s = 1
        while True:
            x = p[i]; i += 1; d += (x & 0x7F) * s
            if x & 0x80: return d
            s <<= 7; d += s
    ss, ts, ms = rd(), rd(), rd(); i += ms
    assert len(src) == ss and zlib.crc32(src) == struct.unpack('<I', p[-12:-8])[0], 'origen incorrecto'
    assert zlib.crc32(p[:-4]) == struct.unpack('<I', p[-4:])[0], 'parche dañado'
    o = bytearray(); srel = trel = 0
    while i < len(p) - 12:
        d = rd(); cmd = d & 3; ln = (d >> 2) + 1
        if cmd == 0: o += src[len(o):len(o) + ln]
        elif cmd == 1: o += p[i:i + ln]; i += ln
        else:
            v = rd(); v = -(v >> 1) if v & 1 else v >> 1
            if cmd == 2: srel += v; o += src[srel:srel + ln]; srel += ln
            else:
                trel += v
                for _ in range(ln): o.append(o[trel]); trel += 1
    assert len(o) == ts and zlib.crc32(o) == struct.unpack('<I', p[-8:-4])[0], 'resultado incorrecto'
    return bytes(o)

if __name__ == '__main__':
    s = open(sys.argv[1], 'rb').read(); d = open(sys.argv[2], 'rb').read()
    p = crea(s, d); assert aplica(s, p) == d
    open(sys.argv[3], 'wb').write(p); print(len(p), 'bytes')
