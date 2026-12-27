; The cartridge: starts at once (55 AA), and asks nothing of the console's BIOS.
	.module crt0
	.globl _main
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
start:	di
	im 1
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
	.area _INITIALIZER
	.area _HOME
	.area _GSINIT
	.area _GSFINAL
	.area _DATA
	.area _INITIALIZED
	.area _BSS
	.area _HEAP
