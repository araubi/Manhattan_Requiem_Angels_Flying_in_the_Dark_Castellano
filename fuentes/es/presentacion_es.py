#!/usr/bin/env python3
# Texto de la presentación en castellano: dibuja las cuatro imágenes del texto
# que sube por la derecha (imágenes 4-7 del cargador) y las comprime en su formato.
# araubi con Claude, 7-11-2026. MIT.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuente_es import G

TABLA = 0x1952      # tabla de imágenes del cargador (RAM 5952h = disco 1952h)

# (primera fila, paso, líneas); '' deja una línea en blanco
TEXTOS = {
 4: (1, 12, [
  'A esta Nueva York',
  'llegan cada año',
  'decenas de miles de personas',
  'persiguiendo sueños,',
  'con la esperanza',
  'de protagonizar',
  'el sueño americano.',
  'Y, como es natural,',
  'salvo unos pocos afortunados',
  'que triunfan,',
  'unos vuelven a casa',
  'con los sueños rotos,',
  'y otros, guardando',
  'sus sueños marchitos',
  'en un rincón del alma,',
  'se hunden sin remedio',
  'en el oscuro fango de la ciudad.']),
 5: (15, 13, [
  'Y no son pocos',
  'los que un día,',
  'al darse cuenta de que viven',
  'una vida gris y mecánica',
  'en la calma de la ciudad,',
  'de repente y sin aviso',
  'deciden quitarse la vida.',
  'Y en esta ciudad,',
  'donde ni un asesinato',
  'sorprende a nadie,',
  'cuando alguien se suicida',
  'nadie se pregunta',
  'qué significó su muerte.']),
 6: (18, 13, [
  'Sarah J. Shields',
  '24 años',
  'Grupo sanguíneo A',
  'Natural de Nueva York',
  'Profesión: pianista',
  '',
  'Sucedió el día 9, de madrugada.',
  'Cayó por la ventana de su piso,',
  'en la planta 25.',
  'Muerte instantánea.',
  'Causa: fractura de cráneo.',
  'Pese al estado del cuerpo,',
  'no hay señales de agresión.']),
 7: (58, 13, [
  'En la mayoría de los casos,',
  'una simple hoja de papel',
  'garabateada con palabras vagas',
  'duerme en un archivador',
  'de la comisaría',
  'sin que nadie le preste atención,',
  'y allí se queda para siempre,',
  'igual que aquellos días',
  'vividos y perdidos',
  'entre el gentío de la ciudad.']),
}
CONSERVA = {7: 50}   # filas de arriba que se copian del original (los puntos)

def ancho_glifo(ch):
    if ch == ' ': return 0, 3
    filas = G[ch]
    cols = [x for x in range(7) if any(f[x] == '#' for f in filas)]
    return cols[0], cols[-1] - cols[0] + 1

def mide(txt):
    return sum(ancho_glifo(c)[1] + 1 for c in txt)

def dibuja(px, w, h, x0, y0, txt):
    x = x0
    for ch in txt:
        c0, cw = ancho_glifo(ch)
        if ch != ' ':
            for fy, fila in enumerate(G[ch]):
                for fx in range(cw):
                    if fila[c0 + fx] == '#':
                        X, Y = x + fx, y0 + fy
                        assert X + 1 < w and Y < h, (txt, X, Y)
                        px[Y][X] = 3
                        if px[Y][X + 1] == 0: px[Y][X + 1] = 1
        x += cw + 1

def decodifica(d, mode, p, W, h):
    out = bytearray(); q = p; total = W * h
    while len(out) < total:
        f = d[q]; q += 1
        for k in range(8):
            if f & 0x80:
                m = d[q]; q += 1
                for j in range(8):
                    if m & 0x80:
                        e = d[q]; q += 1
                        out += bytes([e & 0x33, (e & 0xCC) >> 2])
                    else:
                        out += b'\0\0'
                    m = (m << 1) & 0xFF
            else:
                out += bytes(16)
            f = (f << 1) & 0xFF
    return out[:total]

def comprime(px, w, h):
    ent = bytearray()
    for y in range(h):
        for x in range(0, w, 4):
            p0, p1, p2, p3 = px[y][x:x + 4]
            ent.append(p0 << 4 | p1 | p2 << 6 | p3 << 2)
    while len(ent) % 64: ent.append(0)
    out = bytearray()
    for b in range(0, len(ent), 64):
        flags = 0; cuerpo = bytearray()
        for g in range(8):
            gr = ent[b + 8 * g:b + 8 * g + 8]
            flags <<= 1
            if any(gr):
                flags |= 1
                m = 0
                for e in gr: m = m << 1 | (1 if e else 0)
                cuerpo.append(m); cuerpo += bytes(e for e in gr if e)
        out.append(flags); out += cuerpo
    return out

def imagenes(d):
    """Devuelve {i: (bloque, n_original)}; bloque = cabecera + datos comprimidos."""
    res = {}
    for i, (y0, paso, lineas) in TEXTOS.items():
        e = d[TABLA + 6 * i:TABLA + 6 * i + 6]
        sec = e[0] | e[1] << 8; mode = e[2]; n = e[3]; off = e[4] | e[5] << 8
        p = (sec - 1) * 512 + off
        hdr = bytes(d[p:p + 26]); W = (hdr[0] // 2) * 8; h = hdr[1]; w = W * 2
        px = [[0] * w for _ in range(h)]
        if i in CONSERVA:
            orig = decodifica(d, mode, p + 26, W, h)
            for y in range(CONSERVA[i]):
                for x in range(W):
                    b = orig[y * W + x]; px[y][2 * x] = b >> 4; px[y][2 * x + 1] = b & 15
        y = y0
        for li in lineas:
            assert mide(li) <= w - 3, ('ancha', i, li, mide(li), w)
            dibuja(px, w, h, 2, y, li); y += paso
        assert y - paso + 11 <= h, ('alta', i)
        blk = hdr + comprime(px, w, h)
        # comprobación
        chk = decodifica(blk, mode, 26, W, h)
        for yy in range(h):
            for xx in range(W):
                assert chk[yy * W + xx] == (px[yy][2 * xx] << 4 | px[yy][2 * xx + 1])
        res[i] = (blk, n, px)
    return res

if __name__ == '__main__':
    from PIL import Image
    d = open(sys.argv[1], 'rb').read()
    r = imagenes(d)
    pal = [0, 90, 0, 255]
    ims = []
    for i, (blk, n, px) in r.items():
        print(i, len(blk), 'bytes, sitio', n // 2 * 512)
        im = Image.new('L', (len(px[0]), len(px)))
        im.putdata([pal[v] for fila in px for v in fila]); ims.append(im)
    W = Image.new('L', (sum(i.width + 10 for i in ims), 220)); x = 0
    for im in ims: W.paste(im, (x, 0)); x += im.width + 10
    W.save(sys.argv[2])
