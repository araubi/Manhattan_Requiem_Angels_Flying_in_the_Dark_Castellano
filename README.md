# Manhattan Requiem (MSX2) en castellano

Traducción no oficial al castellano de **J.B. Harold's Case File #2 – Manhattan Requiem: Angels Flying in the Dark** (マンハッタン・レクイエム 天使たちの翔ぶ闇, Riverhill Soft, 1988), la aventura policiaca de MSX2.

La traducción convierte el juego de disco en una MegaROM ASCII16 de 1 MB, que funciona sin disquetera.

El repositorio **no contiene ningún disco ni ninguna ROM**, ni originales ni traducidos. Contiene un parche IPS para tu propia copia del disco japonés, una solución completa y las fuentes de la traducción.

## Capturas

Versión traducida (v1.0) en openMSX, con un Sony HB-F900.

| | |
|---|---|
| ![Presentación](capturas/01_presentacion.png) | ![Diálogo en el bar Bless](capturas/02_juego.png) |
| Presentación | Diálogo en el bar Bless |
| ![Lista «Hablar del caso»](capturas/03_lista.png) | ![Pantalla «Repasar el caso»](capturas/04_descanso.png) |
| Lista de temas | Descanso: repasar el caso |
| ![Pantalla final](capturas/05_final.png) | |
| Final del juego | |

## El disco necesario

El parche parte de esta imagen del disco japonés (720 KB). Es la versión con la presentación correcta, conocida como «[f Opening]»:

| | |
|---|---|
| tamaño | 737.280 bytes |
| SHA-1 | `1ef83ea71a0017359def06d2d0dea6176309eac3` |
| SHA-256 | `56a9569e4c6a2cb7c78273e0770f27298a127c3457e5c88e91e7822cf3cf6d2e` |
| CRC32 | `a65feccd` |

Otra imagen muy extendida (SHA-1 `00422d4b82dfdac398063a0937b169275f0c656b`) tiene la presentación dañada. El parche no sirve con ella.

## Cómo aplicar el parche

Hay dos parches con el mismo resultado. El más sencillo es el BPS, que se aplica directamente al disco.

### Parche BPS (recomendado)

1. Descarga `ManhattanRequiem_ES.bps` de la [Release v1.0](https://github.com/araubi/Manhattan_Requiem_Angels_Flying_in_the_Dark_Castellano/releases) o de la carpeta `parche/`.
2. Abre [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) en el navegador, o usa [Floating IPS](https://github.com/Alcaro/Flips).
3. Elige el disco (`.dsk`) como ROM y `ManhattanRequiem_ES.bps` como parche. Aplica el parche.
4. Cambia la extensión del resultado de `.dsk` a `.rom`. Por ejemplo, `manhattan_requiem (patched).dsk` pasa a `ManhattanRequiem_ES.rom`.

Las dos herramientas comprueban la suma del disco y rechazan un disco distinto.

### Parche IPS

El formato IPS no puede mover datos, así que este parche no se aplica al disco directamente. Se aplica a una imagen de 1 MB llena de bytes FFh, con el disco copiado en la posición 4000h. El script incluido prepara esa imagen, aplica el parche y comprueba las sumas antes y después:

    python3 herramientas/aplica_ips.py manhattan_requiem.dsk parche/ManhattanRequiem_ES.ips ManhattanRequiem_ES.rom

El resultado es una MegaROM ASCII16 de 1 MB:

| | |
|---|---|
| tamaño | 1.048.576 bytes |
| SHA-1 | `ed2cfdbe9141d22bae0b14bfa6f7e0dfa74a84c5` |
| SHA-256 | `75f6efdb2fd6f99b902899b8798e3e4742e48c51e8433bac3d76d31c940a7a55` |
| CRC32 | `a38e3fe8` |

## Cómo jugar

- **Máquina:** MSX2 o superior. No necesita disquetera.
- **openMSX:** `openmsx -machine Sony_HB-F900 -cart ManhattanRequiem_ES.rom`. openMSX reconoce el mapper (ASCII16) sin elegirlo a mano.
- **Controles:**
  - Al empezar, el juego pregunta el mando. Pulsa 2 para teclado o joystick.
  - Los cursores (o el joystick) mueven el cursor. ESPACIO (o el disparo) elige.
  - RETURN cancela una lista o pasa los mensajes que piden «RETURN!!».
- **Guardar:** la ROM no puede escribir en disco. La orden de guardar no hace nada. Usa los savestates del emulador.

## Qué está traducido

- Todas las frases del juego: diálogos, preguntas, registros y el final.
- Los menús, lugares, personas, temas y pruebas.
- La pantalla de descanso: «Repasar el caso», puntos y consejos.
- La lista de órdenes con SELECT.
- La presentación, con los rótulos redibujados.

Todo el texto sale con una fuente latina de 8×11 puntos, en 40 columnas y 5 líneas. Las listas tienen columnas de 150 puntos y resaltan hasta 18 letras. Algunos nombres van abreviados para caber en ellas.

## Guías

- [docs/solucion.pdf](docs/solucion.pdf): solución completa en 29 fases, desde el principio hasta la lápida y la pantalla «END». Incluye las reglas del juego que no están a la vista.
- [docs/notas_tecnicas.md](docs/notas_tecnicas.md): estructura del disco, formato del texto y método de la traducción.

## Pruebas

- Un jugador automático jugó la partida completa en openMSX (Sony HB-F900), desde una partida nueva hasta la lápida y la pantalla «END», con la ruta de la solución.
- Una partida real se completó hasta el final con pulsaciones de teclado.
- Las listas de 2 y 3 ventanas se comprobaron una a una.
- openMSX reconoce el mapper ASCII16 de la ROM traducida sin elegirlo a mano.

**Sin comprobar:** máquinas reales, MSX turbo R y OCM. El banco 0 tiene escrituras de relleno en 77FFh para que los emuladores reconozcan el mapper ASCII16; en un OCM, puede ser necesario cargarla con `mglocm /f`.

## Contenido

- `parche/ManhattanRequiem_ES.bps`: el parche, del disco a la ROM traducida.
- `parche/ManhattanRequiem_ES.ips`: el mismo parche en IPS, de la imagen base a la ROM traducida.
- `herramientas/aplica_ips.py`: prepara la imagen base, aplica el parche y comprueba las sumas.
- `herramientas/crea_ips.py`: crea el parche IPS a partir del disco y de la ROM traducida.
- `herramientas/crea_bps.py`: crea el parche BPS y lo comprueba.
- `fuentes/hazlo.sh`: genera la ROM traducida a partir del disco.
- `fuentes/es/build_es.py`: monta la MegaROM traducida.
- `fuentes/es/trad/p*.txt`: la traducción, con el formato `POSICIÓN|texto`. La posición es la de la frase original en el disco.
- `fuentes/es/fuente_es.py`: la fuente latina de 8×11.
- `fuentes/es/presentacion_es.py`: los rótulos de la presentación.
- `fuentes/rom/*.asm`, `fuentes/rom/comun.inc`: el cargador del cartucho, el BDOS propio, el lector de frases y las rutinas de las listas.
- `fuentes/rom/saca_blobs.py`: saca del parche tres zonas de RAM del entorno Disk BASIC que necesita el cargador.
- `docs/`: guías y notas técnicas.

## Cómo generar la ROM

Necesitas Python 3, [Pillow](https://python-pillow.org/) y [pasmo](https://pasmo.speccy.org/). Si pasmo no está en el PATH, pon su ruta en la variable de entorno `PASMO`.

    sh fuentes/hazlo.sh manhattan_requiem.dsk ManhattanRequiem_ES.rom
    python3 herramientas/crea_ips.py manhattan_requiem.dsk ManhattanRequiem_ES.rom ManhattanRequiem_ES.ips
    python3 herramientas/crea_bps.py manhattan_requiem.dsk ManhattanRequiem_ES.rom ManhattanRequiem_ES.bps

El resultado es idéntico byte a byte a la ROM de la tabla anterior.

## Créditos

- **Juego original:** Riverhill Soft, 1988.
- **Traducción, fuente, rutinas, guías y herramientas:** araubi, con la ayuda de Claude (Anthropic).
- **Ensamblador:** pasmo, de Julián Albo.
- **Emulador de pruebas:** openMSX, del equipo de openMSX.

## Licencias y avisos

- **Herramientas** (`herramientas/`, `fuentes/hazlo.sh`, `fuentes/es/build_es.py`, `fuentes/rom/saca_blobs.py`): [MIT](LICENSE).
- **Traducción, fuente, rutinas, parche y documentación** (este README, `docs/`, `capturas/`, `parche/`, `fuentes/es/trad/`, `fuentes/es/fuente_es.py`, `fuentes/es/presentacion_es.py`, `fuentes/rom/*.asm`, `fuentes/rom/comun.inc`): [CC BY-NC-SA 4.0](LICENSE-DOCS).
- **Juego original:** *J.B. Harold's Case File #2 – Manhattan Requiem* es obra de Riverhill Soft. Sus derechos pertenecen a sus titulares. Este proyecto no distribuye el juego, ni original ni modificado, y no reclama ningún derecho sobre él. Es un homenaje sin ánimo de lucro, sin relación con los titulares. Se retirará si ellos lo piden.
