; Código propio en página 3 (DC20h): BDOS que lee de la MegaROM y lector de frases en ROM
	include	"comun.inc"
	org	HANDLER
BDOS_:
	ld	a,c
	cp	1Ah
	jr	nz,b_n1a
	ld	(DTA),de
	xor	a
	ret
b_n1a:	cp	2Fh
	jr	z,b_lee
	xor	a
	ret
b_lee:	push	hl
	push	de
	push	bc
	push	ix
	push	iy
	ld	a,i
	push	af
	di
	ld	b,h		; número de sectores
	push	de
	push	bc
	ld	a,(ROMSLT)
	ld	h,40h
	call	BIOS_ENASLT	; versión en RAM de página 0
	di
	pop	bc
	pop	de
	ld	hl,(DTA)
	ex	de,hl		; HL = sector, DE = destino
b_bucle:
	push	bc
	push	hl
	; banco = 1 + sector/32
	ld	a,l
	ld	c,h
	rl	a
	rl	c
	rl	a
	rl	c
	rl	a
	rl	c
	ld	a,c
	inc	a
	ld	(6000h),a
	; origen = 4000h + (sector & 31) * 512
	ld	a,l
	and	1Fh
	add	a,a
	add	a,40h
	ld	h,a
	ld	l,0
	ld	bc,512
	ldir
	pop	hl
	inc	hl
	pop	bc
	djnz	b_bucle

	ld	a,(RAMSLT)
	ld	h,40h
	call	BIOS_ENASLT
	pop	af
	jp	po,b_di
	ei
b_di:	pop	iy
	pop	ix
	pop	bc
	pop	de
	pop	hl
	xor	a
	ret

; ----------------------------------------------------------------
; Frase en ROM. IMPRIME_CADENA salta aquí con los códigos F1h-FDh.
; F1h lo hi = número de frase; se busca en la tabla (banco TBANK) y se
; dibuja a media anchura. F2h = salto de línea. FFh = fin.
F1H:	cp	0F8h
	jr	c,f1_es
	sub	0F7h		; lo que había en 1D22h
	ld	b,a
	ld	de,0E8A0h
	inc	hl
	jp	G_KANJI
f1_es:	inc	hl
	ld	e,(hl)
	inc	hl
	ld	d,(hl)
	inc	hl
	push	hl
	ld	h,d
	ld	l,e
	add	hl,hl
	add	hl,de
	set	6,h		; 4000h + 3 * número
	ld	(RPTR),hl
	ld	a,TBANK
	ld	(RBANK),a
	call	LEEROM
	push	af
	call	LEEROM
	ld	l,a
	call	LEEROM
	ld	h,a
	ld	(RPTR),hl
	pop	af
	ld	(RBANK),a
	ld	a,(G_MODO)
	push	af
	ld	a,1
	ld	(G_MODO),a
	ld	c,0		; sin ajuste automático de línea
f1_bucle:
	call	LEEROM
	cp	0FFh
	jr	z,f1_fin
	cp	0F2h
	jr	z,f1_salto
	ld	de,0D400h
	call	G_DIBUJA
	jr	f1_bucle
f1_salto:
	ld	hl,(G_CURSOR)
	ld	de,0C00h
	add	hl,de
	ld	(G_CURSOR),hl
	ld	(G_CURSOR2),hl
	ld	c,0
	jr	f1_bucle
f1_fin:	pop	af
	ld	(G_MODO),a
	pop	hl
f1_ff:	ld	a,(hl)		; salta el relleno que haya hasta el FFh
	cp	0FFh
	jp	z,G_BUCLE
	inc	hl
	jr	f1_ff

; Lee un byte de la ROM (RBANK:RPTR) y avanza. Conserva BC, DE y HL.
LEEROM:	push	hl
	push	de
	push	bc
	ld	a,i
	push	af
	di
	ld	a,(ROMSLT)
	ld	h,40h
	call	BIOS_ENASLT
	di
	ld	a,(RBANK)
	ld	(6000h),a
	ld	hl,(RPTR)
	ld	e,(hl)
	inc	hl
	bit	7,h
	jr	z,lr_1
	ld	h,40h
	ld	a,(RBANK)
	inc	a
	ld	(RBANK),a
lr_1:	ld	(RPTR),hl
	push	de
	ld	a,(RAMSLT)
	ld	h,40h
	call	BIOS_ENASLT
	pop	de
	pop	af
	jp	po,lr_2
	ei
lr_2:	ld	a,e
	pop	bc
	pop	de
	pop	hl
	ret
FIN_H:
	if FIN_H > RBANK
	.error "manejador demasiado largo"
	endif
