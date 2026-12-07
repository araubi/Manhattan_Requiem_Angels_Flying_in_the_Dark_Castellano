; Rutina de paso en C000h (toda la memoria a RAM y carga del cargador)
	include	"comun.inc"
	org	TEMP
	ld	a,3
	out	(0FCh),a
	dec	a
	out	(0FDh),a
	dec	a
	out	(0FEh),a
	dec	a
	out	(0FFh),a
	ld	a,(RAMSLT)
	ld	b,a
	and	3
	ld	c,a		; primario
	add	a,a
	add	a,a
	or	c
	ld	c,a
	add	a,a
	add	a,a
	add	a,a
	add	a,a
	or	c
	ld	c,a		; primario en las 4 páginas
	bit	7,b
	jr	z,t_noexp
	ld	a,b
	rrca
	rrca
	and	3
	ld	e,a
	add	a,a
	add	a,a
	or	e
	ld	e,a
	add	a,a
	add	a,a
	add	a,a
	add	a,a
	or	e
	ld	(0FFFFh),a	; secundario en las 4 páginas
t_noexp:
	ld	a,c
	out	(0A8h),a
	ld	hl,8000h
	ld	de,0
	ld	bc,100h
	ldir			; vectores de página 0 (RDSLT, CALSLT, 0038h...)
	; sectores 0-14 a 8000h y luego a 4000h
	ld	de,8000h
	ld	c,1Ah
	call	0F37Dh
	ld	de,0
	ld	hl,0F00h
	ld	c,2Fh
	call	0F37Dh
	di
	ld	hl,8000h
	ld	de,4000h
	ld	bc,15*512
	ldir
	ld	sp,0F51Fh
	ei
	jp	5BDFh
