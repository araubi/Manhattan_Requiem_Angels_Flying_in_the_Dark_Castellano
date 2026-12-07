; Lados punteados del recuadro de listas (sustituye a la rutina 1371h del juego).
; El dibujo del punteado se ha movido a la página 1, x=C0h, y=56h-75h (32 filas),
; porque al ensanchar las listas su sitio original pisaba el logotipo.
; Entrada: HL = destino (L = x/2, H = y), D = alto, E = ancho.
; araubi con Claude, 8-11-2026. CC BY-NC-SA 4.0.
COPIA_R32	equ	142Ah		; del juego: R32-R39 (origen DE, destino HL), C = puerto, B = 0
LADO		equ	0E000h
	org	LADO
	push	hl
	push	de
l_buc:	ld	a,d
	cp	33
	jr	c,l_1
	ld	a,32		; trozos de 32 filas (par: el punteado repite cada 2)
l_1:	push	hl
	push	de
	push	af
	ld	de,5660h	; origen: y = 56h, x = 60h*2
	call	COPIA_R32
	pop	af
	pop	de
	out	(c),e		; NX
	out	(c),b
	out	(c),a		; NY
	out	(c),b
	out	(c),b
	out	(c),b
	ld	b,0D0h		; HMMM
	out	(c),b
	ei
	pop	hl
	ld	b,a
	add	a,h
	ld	h,a
	ld	a,d
	sub	b
	ld	d,a
	jr	nz,l_buc
	pop	de
	pop	hl
	ret

; ANCHO2 (E031h): ancho del trozo que se repone al volver de la 2.ª ventana
; de una lista (1307h). El original hacía NX = 2*L+2; las ventanas son ahora
; 4 píxeles más anchas, así que NX = 2*L+6 (si no, queda su borde derecho).
ANCHO2:
    rl l
    ld a,l
    add a,6
    ld l,a
    ret
