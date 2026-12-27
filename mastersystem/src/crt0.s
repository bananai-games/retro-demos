	.module crt0
	.globl _main, _vblank, _line
	.area _HEADER (ABS)
	.org 0
	di
	im 1
	ld sp, #0xDFF0
	jp start
	.org 0x38
	push af
	in a, (0xBF)
	rlca
	jr c, 1$
	push hl
	ld hl, (_line)
	jp (hl)			; it ends with pop hl, pop af, ei, reti
1$:	jp blank
	.org 0x66
	retn			; the pause button
start:	ld a, #0
	ld (0xFFFC), a
	ld (0xFFFD), a
	inc a
	ld (0xFFFE), a
	inc a
	ld (0xFFFF), a
	ld hl, #0xC000
	ld de, #0xC001
	ld bc, #0x1FE0
	ld (hl), #0
	ldir
	call _main
2$:	jr 2$
blank:	push bc
	push de
	push hl
	push ix
	push iy
	call _vblank
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ei
	reti
	.area _HOME
	.area _CODE
	.area _RODATA
	.area _INITIALIZER
	.area _DATA
	.area _INITIALIZED
	.area _BSS
