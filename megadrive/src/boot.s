| The start of the cartridge, the two interrupts, and what the chips want in a hurry.
	.text
	.long 0xfffffe00,start
	.rept 26
	.long stop
	.endr
	.long hint,stop,vint
	.rept 33
	.long stop
	.endr
	.ascii "SEGA MEGA DRIVE "
	.ascii "BANANAI 2026    "
	.ascii "AXO NEON                                        "
	.ascii "AXO NEON                                        "
	.ascii "GM AXONEON-00 "
	.word 0
	.ascii "J               "
	.long 0,0x3fffff,0xff0000,0xffffff
	.ascii "                                                                "
	.ascii "JUE             "
stop:	rte
start:	move.w #0x2700,%sr
	move.b 0xa10001,%d0
	andi.b #15,%d0
	beq 1f
	move.l 0x100,0xa14000		| what the later consoles wait for
1:	move.w #0x100,0xa11100		| the Z80 stays aside: the music is ours
	move.w #0x100,0xa11200
	lea 0xff0000,%a0
	move.w #16383,%d0
2:	clr.l (%a0)+
	dbra %d0,2b
	lea 0xfffe00,%sp
	jmp main

	.globl beats
vint:	addq.w #1,beats
	move.l sky,%a5			| a late picture keeps the sky it had
	move.w #0x8a00,0xc00004
	rte
| At every line the sky's next colour; after the mark (0xffff), every eighth. a5 is
| the place in the sky and nobody else's (-ffixed-a5): half the time of saving one.
hint:	tst.w (%a5)
	bmi 1f
	move.l #0xc0000000,0xc00004
	move.w (%a5)+,0xc00000
	rte
1:	addq.l #2,%a5
	move.w #0x8a07,0xc00004
	rte

| song(a0): one frame for the sound chips; gives back where the next one is
	.globl song
song:	move.l 4(%sp),%a0
	movem.l %d2-%d3/%a2,-(%sp)
	lea 0xa04000,%a1
	bsr fm
	bsr fm
	addq.l #2,%a1
	bsr fm
	subq.l #2,%a1
	bsr fm
	moveq #0,%d0
	move.b (%a0)+,%d0
	bra 2f
1:	move.b (%a0)+,0xc00011
2:	dbra %d0,1b
	move.l %a0,%d0
	movem.l (%sp)+,%d2-%d3/%a2
	rts
fm:	moveq #0,%d0
	move.b (%a0)+,%d0
	bra 4f
1:	tst.b 0xa04000
	bmi 1b
	move.b (%a0)+,(%a1)
	nop
	nop
	nop
2:	tst.b 0xa04000
	bmi 2b
	move.b (%a0)+,1(%a1)
	nop
	nop
4:	dbra %d0,1b
	rts
	.section .blob,"a"
	.incbin "build/data.bin"
