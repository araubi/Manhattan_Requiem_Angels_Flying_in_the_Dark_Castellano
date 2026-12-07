; Manhattan Requiem (Riverhill Soft 1988) - MegaROM ASCII16 de 1 MB
; Arranque desde cartucho que imita el entorno del disco y sustituye el BDOS
; (funciones 1Ah SETDTA y 2Fh lectura absoluta) por lecturas de la ROM.
; araubi con Claude, 7-11-2026. CC BY-NC-SA 4.0. Juego (c) 1988 Riverhill Soft.
;
; Banco 0: este cargador. Bancos 1-45: imagen del disco (32 sectores por banco).

EXPTBL		equ	0FCC1h
SLTTBL		equ	0FCC5h

	include	"comun.inc"

	org	4000h
	db	"AB"
	dw	INIT
	dw	0,0,0,0,0,0

INIT:	di
	ld	sp,0F51Fh
	; --- copiar el código propio a la página 3 (BDOS y lector de frases)
	ld	hl,B_BDOS
	ld	de,HANDLER
	ld	bc,B_BDOS_FIN-B_BDOS
	ldir
	; --- lados punteados del recuadro de listas (E000h)
	ld	hl,B_LADO
	ld	de,0E000h
	ld	bc,B_LADO_FIN-B_LADO
	ldir
	; --- slot de la ROM (página 1)
	in	a,(0A8h)
	rrca
	rrca
	and	3
	ld	c,a
	ld	b,0
	ld	hl,EXPTBL
	add	hl,bc
	ld	a,(hl)
	and	80h
	or	c
	ld	c,a
	jp	p,i_rom1
	inc	hl
	inc	hl
	inc	hl
	inc	hl
	ld	a,(hl)
	and	0Ch
	or	c
	ld	c,a
i_rom1:	ld	a,c
	ld	(ROMSLT),a
	; --- slot de la RAM (el de la página 3)
	in	a,(0A8h)
	rlca
	rlca
	and	3
	ld	c,a
	ld	b,0
	ld	hl,EXPTBL
	add	hl,bc
	ld	a,(hl)
	and	80h
	or	c
	ld	c,a
	jp	p,i_ram1
	inc	hl
	inc	hl
	inc	hl
	inc	hl
	ld	a,(hl)
	rrca
	rrca
	rrca
	rrca
	and	0Ch
	or	c
	ld	c,a
i_ram1:	ld	a,c
	ld	(RAMSLT),a
	; --- entorno de página 3 del disco (Disk BASIC)
	ld	hl,BLOB_DC20+(0DD74h-0DC20h)
	ld	de,0DD74h
	ld	bc,0DFC0h-0DD74h
	ldir
	ld	hl,BLOB_F1C9
	ld	de,0F1C9h
	ld	bc,0F380h-0F1C9h
	ldir
	ld	a,(RAMSLT)
	ld	hl,0F341h
	ld	(hl),a
	inc	hl
	ld	(hl),a
	inc	hl
	ld	(hl),a
	inc	hl
	ld	(hl),a
	ld	a,0C3h
	ld	(0F37Dh),a
	ld	hl,BDOS
	ld	(0F37Eh),hl
	ld	hl,0DF94h
	ld	(0FC4Ah),hl		; HIMEM
	ld	hl,0DCB4h
	ld	(0F674h),hl		; STKTOP
	; --- RAM en página 2 y vectores de página 0 a 8000h
	ld	a,(RAMSLT)
	ld	h,80h
	call	BIOS_ENASLT
	di
	ld	hl,BLOB_P0
	ld	de,8000h
	ld	bc,100h
	ldir
	ld	hl,B_PASO
	ld	de,TEMP
	ld	bc,B_PASO_FIN-B_PASO
	ldir
	jp	TEMP

; ----------------------------------------------------------------
; Rutina de paso en C000h: toda la memoria a RAM y carga del cargador

; Escrituras de relleno para que openMSX y BlueMSX reconozcan ASCII16
	ld	(77FFh),a
	ld	(77FFh),a
	ld	(77FFh),a
	ld	(77FFh),a
	ld	(77FFh),a
	ld	(77FFh),a
	ld	(77FFh),a
	ld	(77FFh),a

B_BDOS:	incbin	"mr_pagina3.bin"
B_BDOS_FIN:
B_LADO:	incbin	"mr_lado.bin"
B_LADO_FIN:
B_PASO:	incbin	"mr_paso.bin"
B_PASO_FIN:
BLOB_P0:	incbin	"blob_p0.bin"
BLOB_DC20:	incbin	"blob_dc20.bin"
BLOB_F1C9:	incbin	"blob_f1c9.bin"
FIN_BANCO0:
