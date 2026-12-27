| The start of the cartridge, the interrupts, and what the chips want in a hurry.
	.text
	.long 0xfffe00,start
	.rept 26
	.long stop
	.endr
	.long 0xfffff0,stop,vint		| the lines' interrupt: a jump in RAM, each scene writes its own
	.rept 33
	.long stop
	.endr
	.ascii "SEGA MEGA DRIVE "
	.ascii "BANANAI 2026    "
	.ascii "AXO NEON                                        "
	.ascii "AXO NEON                                        "
	.ascii "GM AXONEON-01 "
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
	move.w #0x4ef9,0xfffff0
	move.l #stop,0xfffff2
	jmp main

| Every picture: what the scene has ready goes to the chip (hook); then what the next
| picture needs is worked out (later), and the song plays. While
| quiet is set a scene is being laid down in the dark, and only the song goes on.
	.globl beats,quiet,hook,later,sky,tune
vint:	movem.l %d0-%d1/%a0-%a1,-(%sp)
	tst.w quiet
	bne 1f
	move.l hook,%a0
	jsr (%a0)
	move.l sky,%a5
1:	addq.w #1,beats
	move.w #0x2300,%sr		| the lines go on under what follows
	tst.w quiet
	bne 3f
	move.l later,%a0
	jsr (%a0)
3:	move.l tune,%d0
	beq 2f
	move.l %d0,-(%sp)
	bsr song
	addq.l #4,%sp
	move.l %d0,tune
2:	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte

| The lines' interrupts. a5 is the place in the list and nobody else's (-ffixed-a5).
	.globl hsky,hlist,hband,hrow,stop
hsky:	tst.w (%a5)			| the sky's next colour; after 0xffff, every eighth line
	bmi 1f
	move.l #0xc0000000,0xc00004
	move.w (%a5)+,0xc00000
	rte
1:	addq.l #2,%a5
	move.w #0x8a07,0xc00004
	rte
hband:	move.l #0xc0000000,0xc00004	| the next colour, no marks
	move.w (%a5)+,0xc00000
	rte
hrow:	move.l #0x40000010,0xc00004	| the same height for both planes
	move.w (%a5),0xc00000
	move.w (%a5)+,0xc00000
	rte
hlist:	move.l #0x40000010,0xc00004	| both planes' height; a mark in the top bit: from here in shadow
	move.l (%a5)+,0xc00000
	bmi 1f
	rte
1:	move.w #0x8c89,0xc00004
	rte

| song(a0): one frame for the sound chips; gives back where the next one is
song:	move.l 4(%sp),%a0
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

| fill(ink, n, row, left, right, ends): n lines of one colour. ends: for every dot, how far
| its column is and what stays of its eight dots, first for a left end, then for a right
	.globl fill
fill:	movem.l %d2-%d7/%a2-%a4/%a6,-(%sp)
	movem.l 44(%sp),%d6-%d7/%a0-%a3
	lea 1536(%a3),%a4
	subq.w #1,%d7
1:	move.w (%a1)+,%d0
	move.w (%a2)+,%d1
	cmp.w %d0,%d1
	ble 5f
	lsl.w #3,%d0
	lsl.w #3,%d1
	move.w (%a3,%d0.w),%d2
	move.l 4(%a3,%d0.w),%d3
	move.w -8(%a4,%d1.w),%d4
	move.l -4(%a4,%d1.w),%d1
	lea (%a0,%d2.w),%a6
	sub.w %d2,%d4
	beq 4f
	move.l (%a6),%d5		| what stays of the first eight, ink in the rest
	eor.l %d6,%d5
	and.l %d3,%d5
	eor.l %d6,%d5
	move.l %d5,(%a6)
	lea 640(%a6),%a6
	sub.w #640,%d4
	beq 3f
2:	move.l %d6,(%a6)
	lea 640(%a6),%a6
	sub.w #640,%d4
	bne 2b
3:	move.l (%a6),%d5
	eor.l %d6,%d5
	and.l %d1,%d5
	eor.l %d6,%d5
	move.l %d5,(%a6)
5:	addq.l #4,%a0
	dbra %d7,1b
	bra 6f
4:	or.l %d1,%d3
	move.l (%a6),%d5
	eor.l %d6,%d5
	and.l %d3,%d5
	eor.l %d6,%d5
	move.l %d5,(%a6)
	addq.l #4,%a0
	dbra %d7,1b
6:	movem.l (%sp)+,%d2-%d7/%a2-%a4/%a6
	rts

| turn(points, matrix, out, n): each corner x y z (bytes) becomes across, up, depth (words)
	.globl turn
turn:	move.l 4(%sp),%a0
	move.l 8(%sp),%d0
	movem.l %d2-%d7/%a2-%a3,-(%sp)
	move.l %d0,%a2
	move.l 44(%sp),%a1
	move.l 48(%sp),%d7
	subq.w #1,%d7
1:	move.b (%a0)+,%d0
	ext.w %d0
	move.b (%a0)+,%d1
	ext.w %d1
	move.b (%a0)+,%d2
	ext.w %d2
	move.l %a2,%a3
	.rept 3
	move.w %d0,%d3
	muls (%a3)+,%d3
	move.w %d1,%d4
	muls (%a3)+,%d4
	add.w %d4,%d3
	move.w %d2,%d4
	muls (%a3)+,%d4
	add.w %d4,%d3
	asr.w #7,%d3
	move.w %d3,(%a1)+
	.endr
	dbra %d7,1b
	movem.l (%sp)+,%d2-%d7/%a2-%a3
	rts

| run(code, texture, where): a picture written by the converter as one long list of moves
	.globl run,wipe
run:	move.l 4(%sp),%d0
	move.l 8(%sp),%a0
	move.l 12(%sp),%a1
	move.l %d0,-(%sp)
	rts				| into the list; its own rts goes back to who called

| wipe(end, n): n times 160 bytes of nothing, backwards from the end
wipe:	move.l 4(%sp),%a0
	move.l 8(%sp),%d0
	movem.l %d2-%d7/%a2-%a4,-(%sp)
	moveq #0,%d1
	moveq #0,%d2
	moveq #0,%d3
	moveq #0,%d4
	moveq #0,%d5
	moveq #0,%d6
	moveq #0,%d7
	move.l %d1,%a1
	move.l %d1,%a2
	move.l %d1,%a3
	subq.w #1,%d0
1:	.rept 4
	movem.l %d1-%d7/%a1-%a3,-(%a0)
	.endr
	dbra %d0,1b
	movem.l (%sp)+,%d2-%d7/%a2-%a4
	rts
	.section .blob,"a"
	.incbin "build/data.bin"
