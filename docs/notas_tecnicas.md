# Manhattan Requiem (MSX2): notas técnicas

Estructura del disco japonés y método de la traducción. Las posiciones son del disco «[f Opening]» indicado en el README.

## 1. El disco

El disco no tiene FAT. El juego lee sectores con el BDOS (llamada F37Dh, funciones 1Ah y 2Fh) y nunca escribe.

| Sectores | Contenido |
|---|---|
| 0-14 | Arranque: se carga en 4000h y salta a 5BDFh |
| 16-66 | Programa principal, en RAM 0100h-66FFh |
| 114 en adelante | Bancos de texto de la investigación |
| 249-269 | Fuentes de kanji |

- Hay 4 bancos de texto de 16 KB. Se cargan en RAM 6112h. La tabla de bancos está en 117Fh.
- Las fuentes van a la VRAM, en D400h y E8A0h. Cada glifo tiene 16×11 puntos (22 bytes) y los bits van en el orden 7,3,6,2,5,1,4,0.
- El programa deja solo 7 KB de RAM libres.

## 2. El texto original

| Código | Significado |
|---|---|
| 00h-EFh | Glifo de la fuente 1 |
| F0h | Comillas |
| F8h-FDh | Vienen 1-6 kanji de la fuente 2 |
| FEh nn | Palabra nn del diccionario (RAM 330Ah) |
| FFh | Fin de cadena |

El juego tiene unas 2.120 cadenas.

## 3. La MegaROM

La traducción convierte el disco en una MegaROM ASCII16 de 1 MB:

- **Banco 0:** cargador del cartucho (`fuentes/rom/mr_megarom.asm`). Busca la RAM, prepara el entorno de Disk BASIC, carga el arranque del disco en 4000h y salta a 5BDFh, como el disco.
- **Bancos 1-45:** la imagen del disco, desde la posición 4000h de la ROM.
- **Bancos 46-59:** los bancos del juego que cambian, la traducción y la presentación.
- **Bancos 60-63:** libres.

El cargador instala un **BDOS propio en DC20h** que atiende las funciones 1Ah y 2Fh. La función 2Fh lee los sectores de la ROM en lugar del disco. Así el juego funciona sin cambios en su forma de cargar.

El entorno de Disk BASIC necesita tres zonas de RAM tomadas de un Sony HB-F900. No están sueltas en el repositorio: `fuentes/rom/saca_blobs.py` las saca del parche.

## 4. La traducción

- Cada frase japonesa se cambia por un aviso `F1h nn nn FFh`. Un **lector propio en DC8Ch** busca la frase en castellano y la escribe.
- La tabla de frases está en el banco 51 y el texto en los bancos 52-58.
- Los bancos del juego que cambian van a los bancos 46-50.
- La presentación redibujada va al banco 59 (`fuentes/es/presentacion_es.py`).
- La fuente latina tiene 8×11 puntos. El diálogo tiene 40 columnas y 5 líneas.
- El fichero de traducción tiene una línea por frase: la posición de la frase japonesa en el disco, `|` y el texto.

## 5. Listas y marcos

Las listas del original son demasiado estrechas para el castellano:

- Las columnas de las listas pasan de 146 a 150 puntos. No caben más por el logotipo de la página 1 del VDP.
- El resalte cubre 18 letras (rutina en 1507h).
- El punteado de los lados de las listas se dibuja con la rutina `LADO`, en E000h (`fuentes/rom/mr_lado.asm`).
- Al volver de la 2.ª ventana de una lista, la rutina `ANCHO2` borra el borde que quedaba.
- El marco de «Repasar el caso» es 8 puntos más ancho.

`LADO` y `ANCHO2` están en E000h porque el búfer de dibujos (C000h-D9FFh) pisaba la primera dirección elegida, D000h.

## 6. Reglas del juego

La tabla de reglas está en RAM 3C0Eh. Una regla se cumple cuando su clave y todas las claves siguientes están marcadas. Algunas claves no tienen texto y solo sirven de control. La solución (`docs/solucion.pdf`) sigue estas reglas.
