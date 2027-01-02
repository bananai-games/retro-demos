; The cartridge starts at once (55 AA) and uses nothing of the console's BIOS
; but the way it hands over. A ColecoVision alone has one kilobyte of memory:
; Opcode's Super Game Module brings it to 24 more, which this game needs.
	.module start
	.globl _main, _no_module, _blank
	.area _HEADER (ABS)
	.org 0x8000
	.db 0x55, 0xAA
	.dw 0, 0, 0, 0
	.dw start
	jp none
	jp none
	jp none
	jp none
	jp none
	jp none
	jp none
	jp nmi			; 8021, once a television frame
none:	reti
nmi:	push af
	ld a, (_blank)
	inc a
	ld (_blank), a
	pop af
	retn
	.area _CODE
start:
	di
	im 1
	ld a, #0x82		; picture off, no interrupt
	out (0xBF), a
	ld a, #0x81
	out (0xBF), a
	in a, (0xBF)
	; Is there memory already? Then this is an ADAM, and the module's must stay off.
	ld hl, #0x2000
	ld bc, #0x3A5C
	ld (hl), b
	inc h
	ld (hl), c
	dec h
	ld a, (hl)
	cp b
	jr nz, 1$
	inc h
	ld a, (hl)
	cp c
	jr z, 2$
1$:	ld a, #1
	out (0x53), a
	ld hl, #0x2000
	ld (hl), b
	inc h
	ld (hl), c
	dec h
	ld a, (hl)
	cp b
	jr nz, 3$
	inc h
	ld a, (hl)
	cp c
	jr nz, 3$
2$:	ld hl, #0x2000		; all of it to nothing
	ld de, #0x2001
	ld bc, #0x5FFF
	ld (hl), #0
	ldir
	ld sp, #0x8000
	call _main
4$:	jr 4$
3$:	ld sp, #0x7400		; the console's own kilobyte
	ld a, (0xFFFE)		; bank 6
	call _no_module
5$:	jr 5$
	.area _RODATA
	.area _DATA
