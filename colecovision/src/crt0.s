; The cartridge: starts at once (55 AA), and asks nothing of the console's BIOS.
	.module crt0
	.globl _main, _work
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
	jp nmi			; 8021
none:	reti
nmi:	retn
start:
_again::
	di
	im 1
	xor a			; the console's own kilobyte
	out (0x53), a
	ld sp, #0x7400
	ld hl, #0x7000		; the whole kilobyte to nothing
	ld de, #0x7001
	ld bc, #0x03ff
	ld (hl), #0
	ldir
	ld sp, #0x7400
	call _main
1$:	jr 1$
	.area _CODE
	.area _RODATA
	.area _DATA
_work::	.ds 128
