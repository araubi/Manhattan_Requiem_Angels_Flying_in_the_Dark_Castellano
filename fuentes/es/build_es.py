#!/usr/bin/env python3
# Monta la MegaROM en castellano de Manhattan Requiem.
# araubi con Claude, 7-11-2026. MIT.
# uso: build_es.py C.dsk traduccion.txt banco0.bin pagina3.sym salida.rom
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuente_es import CODIGO, SALTO, codifica
import presentacion_es

DSK, TRAD, B0, SYM, OUT = sys.argv[1:6]
d = bytearray(open(DSK, 'rb').read())
assert len(d) == 737280
CODE = 0x1F00                       # RAM 0000h = disco 1F00h
def ram(a): return CODE + a

sym = {}
for l in open(SYM):
    m = re.match(r'(\w+)\s+EQU\s+0?([0-9A-F]+)H', l)
    if m: sym[m.group(1)] = int(m.group(2), 16)
TBANK = sym['TBANK']

# ---------------------------------------------------------------- traducción
trad = {}
for n, l in enumerate(open(TRAD, encoding='utf-8')):
    l = l.rstrip('\n')
    if not l or l.startswith('#'): continue
    off, _, txt = l.partition('|')
    trad[int(off, 16)] = txt

# ---------------------------------------------------------------- ventanas
def trozos(a, l):
    """Cadenas completas de la ventana [a, a+l): lista de (desplazamiento, crudo) y fin."""
    r = []; i = a
    while True:
        j = d.find(b'\xff', i)
        if j < 0 or j >= a + l: break
        r.append((i, bytes(d[i:j]))); i = j + 1
    return r, i

def n_cadenas(a, n):
    r = []; i = a
    for k in range(n):
        j = d.find(b'\xff', i); r.append((i, bytes(d[i:j]))); i = j + 1
    return r, i

VENT = [('comun', 0xE400, 0x112, 'dialogo')]
for k in range(4):
    a = ram(0x117F + 4 * k); sec = d[a] | d[a + 1] << 8; off = d[a + 2] | d[a + 3] << 8
    VENT.append((f'banco{k+1}', sec * 512 + off, 0x4000, 'dialogo'))
VENT.append(('final', 236 * 512 + 0x1C2, 0x1800, 'dialogo'))

CONTROL = (b'', b'\x01', b'\x02', b'\x03')
ids = {}          # desplazamiento en disco -> número de frase
tipo = {}
_sig = [0]
def numero(off, t, _c=_sig):
    if off not in ids:
        n = _c[0]
        while (n & 0xFF) == 0xFF or (n >> 8) == 0xFF: n += 1
        ids[off] = n; _c[0] = n + 1; tipo[off] = t
    return ids[off]

def avisos(lista, t):
    out = bytearray()
    for off, raw in lista:
        if raw in CONTROL:
            out += raw
        else:
            n = numero(off, t)
            out += bytes([0xF1, n & 0xFF, n >> 8])
        out += b'\xff'
    return out

imagenes = {}
for nom, a, l, t in VENT:
    lista, fin = trozos(a, l)
    av = avisos(lista, t)
    assert len(av) <= fin - a, nom
    hueco = fin - a - len(av)
    if nom == 'comun' and hueco:
        # aquí el relleno no puede ser FFh: las frases del banco se numeran a
        # continuación de las comunes. Va dentro del primer aviso (F1H lo salta).
        p = av.index(0xF1) + 3
        av = av[:p] + b'\x00' * hueco + av[p:]; hueco = 0
    img = av + b'\xff' * hueco + bytes(d[fin:a + l])
    assert len(img) == l
    imagenes[nom] = img

# menús y nombres (en la RAM del programa)
# (nombre, dirección en disco, cadenas, tipo); 'select' y 'desc_t' van cada una en su sitio
GRUPOS = (('menus', ram(0x2B6C), 35, 'menu'), ('nombres', ram(0x2C99), 183, 'nombre'),
          ('select', ram(0x4B4E), 4, 'menu'),
          # pantalla de «Descansar» (módulo del sector 40h, cargado en 6000h)
          ('desc_t', 0x83C9, 1, 'menu'), ('descanso', 0x8545, 5, 'menu'), ('ficha', 0x86D1, 3, 'menu'))
for nom, da, n, t in GRUPOS:
    a = da - CODE
    lista, fin = n_cadenas(ram(a), n)
    if nom in ('select', 'desc_t'):          # el código usa direcciones fijas: cada aviso en su sitio
        for off, raw in lista:
            av = avisos([(off, raw)], t); assert len(av) <= len(raw) + 1
            d[off:off + len(av)] = av
        continue
    av = avisos(lista, t)
    assert len(av) <= fin - ram(a), nom
    d[ram(a):fin] = av + b'\xff' * (fin - ram(a) - len(av))

# el «点» (puntos) que sigue a las cifras de «Repasar el caso» pasa a «p»
assert d[0x8565:0x8567] == b'\xcd\xff'
d[0x8565] = CODIGO['p']

# ---------------------------------------------------------------- textos
ANCHO = {'dialogo': 40, 'menu': 20, 'nombre': 18}
LINEAS = {'dialogo': 5, 'menu': 1, 'nombre': 1}
problemas = []
def parte(txt, ancho):
    lineas = []
    for trozo in txt.split('|'):
        pal = trozo.split(' ')
        act = ''
        for p in pal:
            if not act: act = p
            elif len(act) + 1 + len(p) <= ancho: act += ' ' + p
            else: lineas.append(act); act = p
        lineas.append(act)
    return lineas

def codifica_texto(off):
    t = tipo[off]
    txt = trad.get(off)
    if txt is None:
        txt = ('Frase %05X sin traducir.' if tipo[off] == 'dialogo' else '%05X') % off
        problemas.append(('falta', off))
    lineas = parte(txt, ANCHO[t])
    if len(lineas) > LINEAS[t] or any(len(x) > ANCHO[t] for x in lineas):
        problemas.append(('larga', off, len(lineas), txt))
    out = bytearray()
    for k, li in enumerate(lineas):
        if k: out.append(SALTO)
        for ch in li:
            if ch not in CODIGO:
                problemas.append(('letra', off, ch)); ch = '?'
            out.append(CODIGO[ch])
    return bytes(out) + b'\xff'

PRIMER_BANCO_TEXTO = 52
texto = bytearray(); tabla = bytearray(b'\xff' * 0x4000)
for off, n in sorted(ids.items(), key=lambda x: x[1]):
    pos = len(texto)
    banco = PRIMER_BANCO_TEXTO + pos // 0x4000; dire = 0x4000 + pos % 0x4000
    tabla[n * 3:n * 3 + 3] = bytes([banco, dire & 0xFF, dire >> 8])
    texto += codifica_texto(off)
assert len(ids) * 3 <= 0x4000
assert PRIMER_BANCO_TEXTO * 0x4000 + len(texto) <= 0x100000, 'no cabe el texto'

# ---------------------------------------------------------------- parches del programa
def parcha(addr, viejo, nuevo):
    a = ram(addr)
    assert bytes(d[a:a + len(viejo)]) == bytes(viejo), (hex(addr), d[a:a + len(viejo)].hex())
    d[a:a + len(nuevo)] = bytes(nuevo)

S_BANCOS = 1440           # sectores virtuales de los bancos 1-4 (bancos ROM 46-49)
S_COMUN = 1568            # banco ROM 50
S_FINAL = 1569
parcha(0x1CD6, [0xFE, 0xF8], [0xFE, 0xF1])
f1 = sym['F1H']
parcha(0x1D22, [0xD6, 0xF7, 0x47, 0x11, 0xA0, 0xE8, 0x23], [0xC3, f1 & 0xFF, f1 >> 8, 0, 0, 0, 0])
for k in range(4):
    s = S_BANCOS + 32 * k
    a = ram(0x117F + 4 * k); d[a:a + 4] = bytes([s & 0xFF, s >> 8, 0, 0])
parcha(0x1130, [0x11, 0x72, 0x00], [0x11, S_COMUN & 0xFF, S_COMUN >> 8])
parcha(0x1154, [0x11, 0xEC, 0x00], [0x11, S_FINAL & 0xFF, S_FINAL >> 8])
parcha(0x1165, [0x21, 0xC2, 0x81], [0x21, 0x00, 0x80])

# listas 4 píxeles más anchas (caben 18 letras) y resalte de 18 letras (v3)
# El recuadro se compone en la página 1 del VDP: dos columnas de 146 px (ahora 150)
# con sus barras, y el arte del marco en y=78h. El punteado de los lados (antes en
# x=12Ah) pasa a x=C0h, y=56h-75h, y lo copia en trozos la rutina LADO (E000h).
for a, v, n in ((0x133D, [0x2E, 0x99], [0x2E, 0x9D]), (0x13F4, [0x2E, 0x99], [0x2E, 0x9D]),
                (0x1362, [0x21, 0x98, 0x03], [0x21, 0x9C, 0x03]), (0x136C, [0x21, 0x98, 0x04], [0x21, 0x9C, 0x04]),
                (0x138E, [0x21, 0x98, 0x02], [0x21, 0x9C, 0x02]),
                (0x1421, [0x2E, 0x92], [0x2E, 0x96]),
                # marco de 1BEFh (cuadros de Descansar): las esquinas derechas del arte se
                # mueven 4 px, así que este marco se ensancha 8 px (aviso del hilo de Kiss of Murder)
                (0x13B8, [0x11, 0x49, 0x00], [0x11, 0x4B, 0x00]), (0x13CB, [0x11, 0x49, 0x00], [0x11, 0x4B, 0x00]),
                (0x13DE, [0x21, 0x95, 0x03], [0x21, 0x99, 0x03]), (0x13E9, [0x21, 0x95, 0x04], [0x21, 0x99, 0x04]),
                (0x1C08, [0x11, 0x90, 0x00], [0x11, 0x94, 0x00]),
                (0x146E, [0x21, 0x20, 0x54], [0x21, 0x28, 0x54]),          # relleno negro de ese marco: 288 -> 296 px
                (0x130F, [0xCB, 0x15, 0x2C, 0x2C], [0xCD, 0x31, 0xE0, 0x00]),   # al volver de la 2.ª ventana, reponer 4 px más (ANCHO2 en mr_lado.asm)
                (0x140C, [0x11, 0x49, 0x00], [0x11, 0x4B, 0x00]), (0x1A3A, [0x11, 0x49, 0x00], [0x11, 0x4B, 0x00]),
                (0x1A68, [0x11, 0x49, 0x00], [0x11, 0x4B, 0x00]),
                (0x1507, [0x21, 0x11, 0x0C], [0x21, 0x12, 0x0C]),          # resalte: 18 letras
                (0x14DF, [0xC6, 0x4B], [0xC6, 0x4D]), (0x4FDF, [0xC6, 0x4B], [0xC6, 0x4D]),
                (0x1BA3, [0x21, 0x4C, 0x01], [0x21, 0x4E, 0x01]),          # 4.ª página de la lista
                (0x1E8C, [0x2E, 0x49], [0x2E, 0x4B]), (0x1E91, [0x2E, 0x92], [0x2E, 0x96]),
                (0x1EA0, [0x2E, 0x4A], [0x2E, 0x4C]), (0x1EA5, [0x2E, 0x93], [0x2E, 0x97]),
                (0x1EB0, [0x11, 0xFF, 0x96], [0x11, 0xFF, 0x9A]),          # ancho del arte del marco
                (0x1F3F, [0x21, 0xA0, 0x79], [0x21, 0xA2, 0x79]),          # esquinas derechas
                (0x2048, [0x21, 0x95, 0x00, 0x06, 0x2B], [0x21, 0x60, 0x56, 0x06, 0x10]),  # punteado
                (0x1371, [0xE5, 0xD5, 0x11], [0xC3, 0x00, 0xE0])):         # lados punteados: LADO
    parcha(a, v, n)

# presentación: imágenes del texto en sectores virtuales libres (banco ROM 59)
S_PRES = 1856
pres = presentacion_es.imagenes(d)
def parcha_arr(addr, viejo, nuevo):     # cargador: RAM 4000h = disco 0
    a = addr - 0x4000
    assert bytes(d[a:a + len(viejo)]) == bytes(viejo), (hex(addr), d[a:a + len(viejo)].hex())
    d[a:a + len(nuevo)] = bytes(nuevo)
bloques_pres = []
# imagen 4: se lee del disco por la tabla del cargador
blk4 = pres[4][0]; ns = (len(blk4) + 511) // 512; assert ns * 2 <= pres[4][1]
t = presentacion_es.TABLA + 6 * 4
d[t:t + 6] = bytes([(S_PRES + 1) & 0xFF, (S_PRES + 1) >> 8, d[t + 2], ns * 2, 0, 0])
bloques_pres.append((S_PRES, blk4))
# imágenes 5-7: el cargador lee 19 sectores y copia 2600h bytes a RAM 0100h
S_P57 = S_PRES + 8
b57 = pres[5][0] + pres[6][0] + pres[7][0]
assert len(b57) <= 0x2600, 'presentación 5-7 no cabe'
p6 = 0x100 + len(pres[5][0]); p7 = p6 + len(pres[6][0])
parcha_arr(0x538E, [0x11, 0x82, 0x05], [0x11, S_P57 & 0xFF, S_P57 >> 8])
parcha_arr(0x539C, [0x21, 0x47, 0x81], [0x21, 0x00, 0x80])
parcha_arr(0x4DC8, [0x21, 0x01, 0x0E], [0x21, p6 & 0xFF, p6 >> 8])
parcha_arr(0x4DD1, [0x21, 0x93, 0x18], [0x21, p7 & 0xFF, p7 >> 8])
bloques_pres.append((S_P57, b57 + b'\0' * (19 * 512 - len(b57))))

# fuente latina sobre la fuente 1 (sector 249)
F1 = 249 * 512
for ch, c in CODIGO.items():
    d[F1 + c * 22:F1 + c * 22 + 22] = codifica(ch)

# ---------------------------------------------------------------- ROM
rom = bytearray(b'\xff' * 0x100000)
b0 = open(B0, 'rb').read(); assert len(b0) <= 0x4000
rom[0:len(b0)] = b0
rom[0x4000:0x4000 + len(d)] = d
def sector(s): return 0x4000 + s * 512
for k in range(4):
    img = imagenes[f'banco{k+1}']; rom[sector(S_BANCOS + 32 * k):sector(S_BANCOS + 32 * k) + 0x4000] = img
rom[sector(S_COMUN):sector(S_COMUN) + 0x112] = imagenes['comun']
rom[sector(S_FINAL):sector(S_FINAL) + 0x1800] = imagenes['final']
rom[TBANK * 0x4000:(TBANK + 1) * 0x4000] = tabla
rom[PRIMER_BANCO_TEXTO * 0x4000:PRIMER_BANCO_TEXTO * 0x4000 + len(texto)] = texto
assert PRIMER_BANCO_TEXTO * 0x4000 + len(texto) <= sector(S_PRES)
for s_, blk in bloques_pres: rom[sector(s_):sector(s_) + len(blk)] = blk
open(OUT, 'wb').write(rom)
with open(os.path.splitext(OUT)[0] + '_ids.tsv', 'w', encoding='utf-8') as fi:
    for off, n in sorted(ids.items(), key=lambda x: x[1]):
        fi.write(f'{n}\t{off:05X}\t{tipo[off]}\t{trad.get(off, "")}\n')

falta = sum(1 for p in problemas if p[0] == 'falta')
print(f'{len(ids)} frases, texto {len(texto)} bytes ({len(texto)/16384:.1f} bancos), sin traducir {falta}')
for p in problemas:
    if p[0] != 'falta': print(p)
