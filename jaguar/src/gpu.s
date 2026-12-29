; The graphics processor's program, whole in its 4 KB: clears the picture, turns and lights every
; corner, sorts the faces by distance, fills them through the blitter: shaded four dots at a time,
; or dot by dot from a drawing. Registers 0-31 are the working bank; the other keeps what lasts.
	.gpu
	.include "build/where.inc"
A1BASE	= $F02200
CMD	= $38			; from A1BASE
G_CTRL	= $F02114
G_DIV	= $F0211C
SLOTS	= $F03C00		; 256 lists of faces, by distance
NEAR	= 40
	.org $F03000
; a signed division: num and den in 16.16 out, tmp is lost
	.macro divs num,den,tmp
	move \num,\tmp
	sharq #31,\tmp
	abs \num
	div \den,\num
	xor \tmp,\num
	sub \tmp,\num
	.endm
	.macro idle			; until the blitter has done; r0 is lost
.w\~:	load (r14+14),r0
	btst #0,r0
	jr EQ,.w\~
	nop
	.endm
	.macro call where		; r23 remembers the way back
	movei #\where,r24
	move pc,r23
	addq #8,r23
	jump T,(r24)
	nop
	.endm
begin:	movei #PARAM,r1			; the picture to draw on, the shades of distance, the lamp
	load (r1),r30
	movei #A1BASE,r14
	idle
	moveta r30,r20
	store r30,(r14)
	movei #$00004220,r2		; 320 wide, 16 bits a dot, four at a time
	store r2,(r14+1)
	moveq #0,r3
	store r3,(r14+3)
	movei #$0001FEC0,r2
	store r2,(r14+4)
	store r3,(r14+26)
	store r3,(r14+27)
	movei #$00F00140,r2
	store r2,(r14+15)
	movei #$00010200,r2
	store r2,(r14+14)
	movei #SLOTS,r4
	movei #256,r5
.clr:	store r3,(r4)
	subq #1,r5
	jr NE,.clr
	addqt #4,r4
	addq #4,r1
	load (r1),r0			; where fog begins
	addq #4,r1
	load (r1),r2			; how quickly
	moveta r0,r21
	moveta r2,r22
	addq #4,r1
	load (r1),r0			; its light
	addq #4,r1
	load (r1),r2			; the lamp: x, y, z, reach
	moveta r0,r23
	moveta r2,r24
	addq #4,r1
	load (r1),r0
	addq #4,r1
	load (r1),r2
	moveta r0,r25
	moveta r2,r26
	addq #4,r1
	load (r1),r0
	moveta r0,r27
	movei #G_DIV,r0
	moveq #0,r2
	store r2,(r0)
	addq #4,r1
	load (r1),r28			; the list of solids
	movei #CORNERS,r17
	movei #NODES,r2
	moveta r2,r29
; ---- a solid
mesh:	load (r28),r16			; its corners
	addq #4,r28
	cmpq #0,r16
	movei #paint,r24
	jump EQ,(r24)
	nop
	moveta r17,r31
	load (r28),r18
	addq #4,r28
	load (r28),r0
	addq #4,r28
	load (r28),r2
	addq #4,r28
	moveta r0,r30
	moveta r2,r28
	load (r28),r19			; 1: with a light of its own and a place on a drawing, 2: near the lamp
	addq #4,r28
	load (r28),r1
	addq #4,r28
	load (r28),r3
	addq #4,r28
	load (r28),r5
	addq #4,r28
	load (r28),r7
	addq #4,r28
	load (r28),r8
	addq #4,r28
	move r1,r0
	move r3,r2
	move r5,r4
	move r7,r6
	sharq #16,r0
	sharq #16,r2
	sharq #16,r4
	sharq #16,r6
	sharq #16,r8
	load (r28),r9
	addq #4,r28
	load (r28),r10
	addq #4,r28
	load (r28),r11
	addq #4,r28
	load (r28),r13
	addq #4,r28
	load (r28),r15
	addq #4,r28
	load (r28),r17			; its skin
	addq #4,r28
	moveta r17,r14
	movefa r31,r17
	moveta r28,r13
	move r13,r12
	move r15,r14
	sharq #16,r12
	sharq #16,r14
	shlq #16,r15
	sharq #16,r15
	movei #vert,r30
	movei #12000,r31
vert:	load (r16),r20
	addq #4,r16
	load (r16),r22
	addq #4,r16
	move r20,r21
	move r22,r23
	sharq #16,r20
	sharq #16,r22
	shlq #16,r23
	shrq #24,r23			; the light it was given
	imultn r20,r0
	imacn r21,r1
	imacn r22,r2
	resmac r24
	imultn r20,r3
	imacn r21,r4
	imacn r22,r5
	resmac r25
	imultn r20,r6
	imacn r21,r7
	imacn r22,r8
	resmac r26
	sharq #14,r24
	sharq #14,r25
	sharq #14,r26
	add r9,r24
	add r10,r25
	add r11,r26
	btst #0,r19
	movei #.lamp,r27
	jump EQ,(r27)
	nop
	load (r16),r20			; the way it looks, three bytes
	addq #4,r16
	move r20,r21
	move r20,r22
	sharq #24,r20
	shlq #8,r21
	shlq #16,r22
	sharq #24,r21
	sharq #24,r22
	imultn r20,r12
	imacn r21,r13
	imacn r22,r14
	resmac r23
	sharq #8,r23
	add r15,r23
	load (r16),r27
	addq #4,r16
	addqt #8,r17
	store r27,(r17)
	subqt #8,r17
.lamp:	btst #1,r19
	movei #.fog,r27
	jump EQ,(r27)
	nop
	movefa r24,r20			; how far from the lamp, by its three sides
	movefa r25,r21
	movefa r26,r22
	sub r24,r20
	sub r25,r21
	sub r26,r22
	abs r20
	abs r21
	abs r22
	add r21,r20
	add r22,r20
	movefa r27,r21
	sub r20,r21
	jr MI,.fog
	nop
	shrq #2,r21
	add r21,r23
.fog:	sat8 r23
	movefa r21,r20
	move r26,r21
	sub r20,r21
	jr MI,.near
	movefa r22,r20
	imult r20,r21
	movefa r23,r22
	sharq #8,r21
	sat8 r21
	sub r23,r22
	imult r21,r22
	sharq #8,r22
	add r22,r23
.near:	move r23,r20			; never quite black, never quite white: room for the slopes
	shrq #4,r20
	movei #NEAR,r21
	sub r20,r23
	cmp r21,r26
	addqt #8,r23
	moveq #0,r27
	movei #.gone,r22
	jump MI,(r22)
	nop
	move r24,r21
	abs r24
	sharq #31,r21
	shlq #11,r24
	move r25,r22
	abs r25
	div r26,r24
	sharq #31,r22
	shlq #11,r25
	cmp r24,r31
	jr CC,.xin
	nop
	move r31,r24
.xin:	div r26,r25
	xor r21,r24
	sub r21,r24
	movei #1280,r20
	cmp r25,r31
	jr CC,.yin
	nop
	move r31,r25
.yin:	xor r22,r25
	add r20,r24
	sub r22,r25
	movei #960,r20
	shlq #16,r24
	add r20,r25
	shrq #16,r24
	shlq #16,r25
	move r26,r27
	or r24,r25			; down, across: in eighths of a dot
	shlq #16,r27
	or r23,r27			; far away, light
.gone:	store r25,(r17)
	addq #4,r17
	store r27,(r17)
	subq #1,r18
	jump NE,(r30)
	addq #12,r17
; ---- its faces
	moveta r17,r12
	movefa r30,r1
	movefa r28,r2
	movefa r31,r3
	movefa r29,r4
	movei #face,r30
	movei #next,r31
	movei #$07800A00,r29		; the far corner of the picture
	movei #$80008000,r28
	movei #HUES,r26
	cmpq #0,r2
	movei #faced,r24
	movei #SLOTS,r25
	jump EQ,(r24)
	nop
face:	load (r1),r10
	addqt #4,r1
	load (r1),r12
	addqt #4,r1
	move r10,r11
	move r12,r13
	shrq #16,r10
	shlq #16,r11
	shrq #16,r12
	shrq #16,r11
	add r3,r10
	add r3,r11
	add r3,r12
	load (r10),r14
	load (r11),r15
	load (r12),r16
	move r15,r20			; which way it is turned
	move r16,r21
	sub r14,r20
	sub r14,r21
	move r15,r22
	move r16,r23
	move r14,r24
	sharq #16,r22
	sharq #16,r23
	sharq #16,r24
	sub r24,r22
	sub r24,r23
	imult r22,r21
	imult r23,r20
	sub r20,r21
	jump PL,(r31)
	move r14,r20			; all of it past one side
	move r29,r21
	move r29,r22
	move r29,r23
	and r15,r20
	sub r14,r21
	sub r15,r22
	and r16,r20
	sub r16,r23
	and r22,r21
	and r23,r21
	or r21,r20
	and r28,r20
	jump NE,(r31)
	addqt #4,r10
	addqt #4,r11
	load (r10),r17
	addqt #4,r12
	load (r11),r18
	load (r12),r19
	cmpq #0,r17
	jump EQ,(r31)
	cmpq #0,r18
	jump EQ,(r31)
	cmpq #0,r19
	jump EQ,(r31)
	move r17,r20
	add r18,r17
	add r19,r17
	shrq #16,r17
	shlq #24,r20			; the three lights
	move r17,r21
	shrq #5,r17
	shrq #9,r21			; its hue, with the sea between
	sat8 r17
	cmpq #15,r21
	jr MI,.hue
	shlq #2,r17
	moveq #15,r21
.hue:	add r25,r17
	move r13,r22
	shlq #17,r22
	shrq #13,r22			; sixteen hues for each paint
	add r26,r22
	add r21,r22
	loadb (r22),r23
	shrq #8,r20
	shlq #24,r18
	shlq #24,r23
	shrq #16,r18
	shlq #24,r19
	or r23,r20
	shrq #25,r19
	or r18,r20
	shlq #1,r19
	or r19,r20
	btst #15,r13
	load (r17),r22
	store r4,(r17)
	jr EQ,.plain
	store r22,(r4)
	bset #0,r20			; from a drawing: its places come after
.plain:	addqt #4,r4
	store r20,(r4)
	addqt #4,r4
	store r14,(r4)
	addqt #4,r4
	store r15,(r4)
	addqt #4,r4
	store r16,(r4)
	addqt #4,r4
	btst #0,r20
	jump EQ,(r31)
	addqt #4,r10
	addqt #4,r11
	addqt #4,r12
	load (r10),r14
	load (r11),r15
	load (r12),r16
	store r14,(r4)
	addqt #4,r4
	store r15,(r4)
	addqt #4,r4
	store r16,(r4)
	addqt #4,r4
	movefa r14,r14
	store r14,(r4)
	addqt #4,r4
next:	subq #1,r2
	jump NE,(r30)
	nop
faced:	moveta r4,r29
	movefa r13,r28
	movefa r12,r17
	movei #mesh,r24
	jump T,(r24)
	nop
; ---- filling, from the farthest
paint:	movei #G_DIV,r0
	moveq #1,r2
	store r2,(r0)
	movei #A1BASE,r14
	movei #A1BASE+$7C,r15
	movei #SLOTS+1020,r27
slot:	load (r27),r26
nodes:	cmpq #0,r26
	movei #slotted,r24
	jump EQ,(r24)
	nop
	load (r26),r31
	addqt #4,r26
	load (r26),r1
	addqt #4,r26
	load (r26),r4
	addqt #4,r26
	load (r26),r7
	addqt #4,r26
	load (r26),r30
	addqt #4,r26
	move r1,r5
	move r1,r8
	move r1,r29
	shlq #8,r5
	shlq #16,r8
	shlq #24,r29
	shrq #24,r5
	shrq #24,r8
	shrq #24,r29
	btst #0,r1
	jr EQ,.flat
	moveta r1,r9
	load (r26),r6
	addqt #4,r26
	load (r26),r9
	addqt #4,r26
	load (r26),r28
	addqt #4,r26
	load (r26),r0
	moveta r0,r14
.flat:	move r31,r26
; the three corners from the highest: (r4 r5 r6) (r7 r8 r9) (r30 r29 r28)
	.macro order xa,ia,ua,xb,ib,ub
	cmp \xa,\xb
	jr PL,.k\~
	move \xa,r0
	move \xb,\xa
	move r0,\xb
	move \ia,r0
	move \ib,\ia
	move r0,\ib
	move \ua,r0
	move \ub,\ua
	move r0,\ub
.k\~:
	.endm
	order r4,r5,r6,r7,r8,r9
	order r7,r8,r9,r30,r29,r28
	order r4,r5,r6,r7,r8,r9
	move r4,r25			; the first line, and whether there is one at all
	move r30,r3
	sharq #16,r25
	sharq #16,r3
	addq #7,r25
	addq #7,r3
	sharq #3,r25
	jr PL,.top
	sharq #3,r3
	moveq #0,r25
.top:	cmp r3,r25
	movei #nodes,r24
	jump PL,(r24)
	shlq #16,r25
	moveta r4,r0
	moveta r5,r1
	moveta r6,r2
	moveta r7,r3
	moveta r8,r4
	moveta r9,r5
	moveta r30,r6
	moveta r29,r7
	moveta r28,r8
	movei #$0A00,r2			; is all of it between the screen's sides?
	move r2,r0
	move r2,r1
	sub r4,r0
	sub r7,r1
	sub r30,r2
	or r4,r0
	or r7,r1
	or r30,r2
	or r1,r0
	or r2,r0
	moveta r0,r15
	sub r5,r8			; lights from the first
	sub r5,r29
	move r7,r10			; down and across to the second, r10 r11, and the third, r30 r31
	move r7,r11
	move r4,r12
	move r4,r13
	move r30,r31
	shlq #16,r11
	shlq #16,r13
	shlq #16,r31
	sharq #16,r10
	sharq #16,r11
	sharq #16,r12
	sharq #16,r13
	sharq #16,r30
	sharq #16,r31
	sub r12,r10
	sub r13,r11
	sub r12,r30
	sub r13,r31
	move r31,r12
	move r11,r13
	imult r10,r12
	imult r30,r13
	sub r13,r12			; more than nothing: the second is at the left of the long side
	moveta r12,r11
	abs r12
	movei #16,r0
	cmp r0,r12
	jump MI,(r24)
	imult r10,r29
	imult r30,r8
	movefa r11,r3
	sub r8,r29
	sharq #31,r3
	move r29,r18
	xor r3,r18
	sub r3,r18			; light, a dot to the right: a third of a level an eighth at most
	move r18,r0
	abs r0
	move r0,r1
	add r0,r0
	add r1,r0
	cmp r0,r12
	jr PL,.gentle
	sharq #31,r18
	movei #$0002A000,r0
	xor r18,r0
	sub r18,r0
	jr T,.steep
	move r0,r18
.gentle: div r12,r1
	xor r18,r1
	sub r18,r1
	move r1,r18
	shlq #3,r18
.steep:	movefa r9,r1
	movei #plain,r24
	btst #0,r1
	jump EQ,(r24)
	nop
	sub r6,r9			; and the drawing's two ways
	sub r6,r28
	move r9,r7
	move r28,r8
	sharq #16,r7
	sharq #16,r8
	imult r10,r28
	imult r30,r9
	imult r10,r8
	imult r30,r7
	sub r9,r28
	sub r7,r8
	divs r28,r12,r0
	divs r8,r12,r0
	xor r3,r28
	xor r3,r8
	sub r3,r28
	sub r3,r8
	sharq #4,r28
	sharq #4,r8
	moveta r8,r12			; u and v, a dot to the right
	moveta r28,r13
	idle
	move r28,r1
	move r8,r2
	shrq #16,r1
	shrq #16,r2
	shlq #16,r1
	shlq #16,r28
	or r2,r1
	shlq #16,r8
	shrq #16,r8
	or r8,r28
	store r1,(r14+7)
	store r28,(r14+8)
	movefa r14,r1
	store r1,(r14)
	movei #$00033820,r0		; 128 wide, a step of its own
	store r0,(r14+1)
	movefa r20,r0
	store r0,(r14+9)
	movei #$00014220,r0
	store r0,(r14+10)
	movei #split,r24
	jump T,(r24)
	nop
plain:	idle
	movefa r20,r0
	store r0,(r14)
	movei #$00004220,r2
	store r2,(r14+1)
	shrq #24,r1
	move r1,r2
	shlq #8,r1
	shlq #24,r2
	or r2,r1
	store r1,(r14+26)
	store r1,(r14+27)
	move r18,r1
	shlq #10,r1
	shrq #8,r1
	store r1,(r14+28)
split:	movefa r11,r0
	cmpq #0,r0
	movei #midleft,r24
	jump PL,(r24)
	nop
	movefa r0,r4			; the long side is at the left
	movefa r1,r5
	movefa r2,r6
	movefa r6,r7
	movefa r7,r8
	movefa r8,r9
	call left
	movefa r0,r4
	movefa r3,r7
	call right
	movefa r3,r9
	call spans
	movefa r3,r4
	movefa r6,r7
	call right
	movei #last,r24
	jump T,(r24)
	nop
midleft: movefa r0,r4
	movefa r6,r7
	call right
	movefa r0,r4
	movefa r1,r5
	movefa r2,r6
	movefa r3,r7
	movefa r4,r8
	movefa r5,r9
	call left
	movefa r3,r9
	call spans
	movefa r3,r4
	movefa r4,r5
	movefa r5,r6
	movefa r6,r7
	movefa r7,r8
	movefa r8,r9
	call left
last:	movefa r6,r9
	call spans
	movei #nodes,r24
	jump T,(r24)
	nop
slotted: movei #SLOTS,r0
	cmp r0,r27
	movei #slot,r24
	jump NE,(r24)
	subqt #4,r27
	idle
	movei #DONE,r1
	moveq #1,r0
	store r0,(r1)
	movei #G_CTRL,r1
	moveq #2,r0			; a word to the 68000, and rest
	store r0,(r1)
	nop
	nop
.halt:	jr T,.halt
	nop
; r2 = r1 (16.16 a line) times r3 (eighths of a line)
	.macro along
	move r1,r2
	move r1,r0
	sharq #16,r2
	imult r3,r2
	mult r3,r0
	shlq #13,r2
	shrq #3,r0
	add r0,r2
	.endm
; a side, from corner r4 to r7: r24 r1 down, r4 r7 across, r3 eighths to its first line; back if flat
	.macro side
	move r4,r1
	move r7,r2
	shlq #16,r4
	shlq #16,r7
	sharq #16,r1
	sharq #16,r2
	sharq #16,r4
	sharq #16,r7
	move r25,r3
	sub r1,r2
	jump EQ,(r23)
	shrq #13,r3
	sub r1,r3
	sub r4,r7
	move r2,r24
	divs r7,r24,r0
	.endm
right:	side
	move r7,r13
	move r7,r1
	along
	shlq #13,r4
	movei #$FFFF,r12
	add r2,r4
	jump T,(r23)
	add r4,r12
left:	side
	move r7,r11
	move r7,r1
	along
	shlq #13,r4
	movei #$FFFF,r10
	add r2,r4
	sub r5,r8
	add r4,r10
	divs r8,r24,r0
	move r5,r16
	shlq #3,r8
	shlq #16,r16
	move r8,r17
	move r8,r1
	along
	movefa r9,r0
	btst #0,r0
	jump EQ,(r23)
	add r2,r16
	move r6,r19
	move r9,r21
	move r6,r20
	move r9,r22
	shlq #16,r20
	shlq #16,r22
	sharq #16,r19
	sharq #16,r20
	sharq #16,r21
	sharq #16,r22
	sub r19,r21
	sub r20,r22
	divs r21,r24,r0
	divs r22,r24,r0
	move r21,r1
	along
	shlq #9,r19
	sharq #4,r2
	sharq #4,r21
	add r2,r19
	move r22,r1
	along
	shlq #9,r20
	sharq #4,r2
	sharq #4,r22
	jump T,(r23)
	add r2,r20
	.macro fill			; dots from r4, r5 of them, their light r2
	move r25,r7
	cmpq #1,r5
	jump MI,(r24)
	and r1,r3			; which of its four it falls among
	or r4,r7
	imult r8,r3
	bset #16,r5
	shlq #8,r3
	sub r3,r2
	move r2,r3
	add r18,r3
	move r3,r4
	add r18,r4
	move r4,r6
	add r18,r6
	idle
	store r6,(r15)			; the last of the four comes first
	store r4,(r15+1)
	store r3,(r15+2)
	store r2,(r15+3)
	store r7,(r14+3)
	store r5,(r14+15)
	store r28,(r14+14)
	.endm
; ---- the lines between the two sides, down to corner r9
spans:	sharq #16,r9
	movei #240,r0
	addq #7,r9
	move r25,r1
	sharq #3,r9
	shrq #16,r1
	cmp r9,r0
	jr PL,.low
	nop
	move r0,r9
.low:	sub r1,r9
	jump EQ,(r23)
	nop
	jump MI,(r23)
	movefa r9,r1
	movei #320,r30
	movei #$10000,r29
	btst #0,r1
	movei #drawn,r24
	jump NE,(r24)
	nop
	movei #line,r31
	movei #$00011000,r28
	movei #lined,r24
	move r18,r8
	moveq #3,r1
	movefa r15,r0
	sharq #8,r8
	btst #15,r0
	jump NE,(r31)
	nop
	movei #quick,r31
quick:	move r12,r5
	move r10,r4
	sharq #16,r5
	sharq #16,r4
	move r16,r2
	move r4,r3
	sub r4,r5
	fill
	add r11,r10
	add r13,r12
	add r17,r16
	subq #1,r9
	jump NE,(r31)
	add r29,r25
	jump T,(r23)
	nop
line:	move r12,r5
	move r10,r4
	sharq #16,r5			; to before this dot
	sharq #16,r4			; from this one
	jr PL,.in
	move r16,r2			; its light there
	move r4,r3
	imult r8,r3
	moveq #0,r4
	shlq #8,r3
	sub r3,r2
.in:	cmp r5,r30
	jr PL,.out
	move r4,r3
	move r30,r5
.out:	sub r4,r5
	fill
lined:	add r11,r10
	add r13,r12
	add r17,r16
	subq #1,r9
	jump NE,(r31)
	add r29,r25
	jump T,(r23)
	nop
; r2 = r1 (16.16 a dot) times r4 (dots)
	.macro across
	move r1,r2
	move r1,r0
	sharq #16,r2
	imult r4,r2
	mult r4,r0
	shlq #16,r2
	add r0,r2
	.endm
drawn:	movei #dline,r31
	movei #$41802801,r28
	movei #dlined,r24
	movei #din,r8
dline:	move r12,r5
	move r10,r4
	sharq #16,r5
	sharq #16,r4
	move r19,r6
	jump PL,(r8)
	move r20,r7
	move r4,r3
	neg r4
	movefa r12,r1
	across
	add r2,r6
	movefa r13,r1
	across
	add r2,r7
	moveq #0,r4
din:	cmp r5,r30
	jr PL,.out
	nop
	move r30,r5
.out:	sub r4,r5
	cmpq #1,r5
	jump MI,(r24)
	or r25,r4
	move r5,r3			; one light for the line, that of its middle
	move r18,r2
	sharq #8,r2
	imult r3,r2
	shlq #7,r2
	add r16,r2
	movei #$00A00000,r0		; what the skins were drawn with
	sub r0,r2
	movei #$FF820000,r0
	cmp r0,r2
	jr PL,.dim
	nop
	move r0,r2
.dim:	shlq #8,r2
	bset #16,r5
	shrq #8,r2
	move r6,r0
	move r7,r1
	shrq #16,r0
	shrq #16,r1
	shlq #16,r6
	shlq #16,r1
	shlq #16,r7
	or r0,r1
	shrq #16,r6
	or r6,r7
	idle
	store r1,(r14+3)
	store r7,(r14+6)
	store r2,(r14+28)
	store r4,(r14+12)
	store r5,(r14+15)
	store r28,(r14+14)
dlined:	add r11,r10
	add r13,r12
	add r17,r16
	add r21,r19
	add r22,r20
	subq #1,r9
	jump NE,(r31)
	add r29,r25
	jump T,(r23)
	nop
	.if (* - $F03000) > $C00
	.fail
	.endif
