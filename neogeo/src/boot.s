| The cartridge's head, as the console's own program wants to find it, and the two interrupts.
	.text
	.long 0x10f300, 0xc00402, 0xc00408, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e
	.long 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e
	.long 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e, 0xc0040e
	.long none, blank, line, last
	.org 0x100
	.ascii "NEO-GEO"
	.byte 0
	.word 0x7e01
	.long 0x100000, 0
	.word 0
	.byte 2, 0
	.long 0, 0, 0
	.org 0x122
	jmp _go
	jmp _none
	jmp _none
	jmp _none
	.org 0x200
_none:	rts
_go:	move.w #0x2700,%sr
	lea 0x10f300,%sp
	lea 0x100000,%a0
	move.w #0x3bff,%d0
1:	clr.l (%a0)+
	dbra %d0,1b
	jmp main
none:	rte
last:	move.w #1,0x3c000c
	rte
line:	move.l %a0,-(%sp)			| every two lines: the colour behind everything
	move.l grade,%a0
	move.w (%a0)+,0x401ffe
	move.l %a0,grade
	move.w #2,0x3c000c
	move.l (%sp)+,%a0
	rte
blank:	movem.l %d0-%d7/%a0-%a6,-(%sp)
	move.w #4,0x3c000c
	move.b %d0,0x300001
	jsr vblank
	movem.l (%sp)+,%d0-%d7/%a0-%a6
	rte
