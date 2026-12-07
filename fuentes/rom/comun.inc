BIOS_ENASLT	equ	0024h
HANDLER		equ	0DC20h	; código propio en página 3 (DC20h-DD47h, antes datos del Disk BASIC)
BDOS		equ	HANDLER
TEMP		equ	0C000h
RBANK		equ	0DD48h	; lector de texto en ROM: banco actual
RPTR		equ	0DD49h	; y puntero (4000h-7FFFh)
DTA		equ	0DD4Ch
ROMSLT		equ	0DD4Eh
RAMSLT		equ	0DD4Fh
TBANK		equ	51	; banco de la tabla de frases (3 bytes por frase: banco, dirección)
; rutinas y variables del juego
G_BUCLE		equ	1CC9h	; bucle de IMPRIME_CADENA
G_KANJI		equ	1D29h	; dibujo de kanji tras F8h-FDh
G_DIBUJA	equ	2067h	; DIBUJA_CARACTER
G_CURSOR	equ	5DF4h	; CURSOR_VRAM
G_CURSOR2	equ	5DF6h
G_MODO		equ	5E10h	; MODO_MEDIO_ANCHO
