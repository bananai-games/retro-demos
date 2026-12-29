; The sound processor's program: eleven recorded voices, each with its own height, loudness and side,
; smoothed from one of their dots to the next, and an echo; 18064 times a second, both sides.
; Working registers are the second bank's; the first is the interrupt's, which only hands out sounds.
	.dsp
	.include "build/where.inc"
D_FLAGS	= $F1A100
LTXD	= $F1A148
VOICES	= $F1C000		; 16 words a voice: 0 place 1 fraction 2 step 3 end 4 loop 5 loudness 6 the one it goes to
RING	= $F1C400		;   7 sides 8 dots 9 echo 12 news 13 its place 14 end 15 loop
COUNT	= 11
	.org $F1B000
	movei #init,r0
	jump T,(r0)
	nop
	nop
	nop
	nop
i2s:	load (r20),r29			; one more pair, out
	load (r21),r22
	addq #4,r21
	move r22,r23
	bclr #8,r21
	sharq #16,r22
	store r22,(r24)
	store r23,(r25)
	load (r31),r28
	bclr #3,r29
	addq #2,r28
	bset #10,r29
	addq #4,r31
	jump T,(r28)
	store r29,(r20)
init:	movei #D_FLAGS,r20
	movei #RING,r21
	movei #LTXD,r24
	movei #LTXD+4,r25
	movei #$F1CFF0,r31
	movei #VOICES,r0		; silence everywhere
	movei #320,r1
	moveq #0,r2
.zero:	store r2,(r0)
	subq #1,r1
	jr NE,.zero
	addqt #4,r0
	movei #$F1A150,r0
	movei #22,r1
	store r1,(r0)
	movei #$F1A154,r0
	movei #$15,r1
	store r1,(r0)
	movei #$4020,r1			; the second bank, and the interrupt of a pair sent
	store r1,(r20)
	nop
	nop
	movei #RING+32,r21
	movei #ECHO,r20
	movei #$7FFF,r19		; its length less one, in bytes
	moveq #0,r18
	movei #voice,r25
	movei #$FFFF,r26
	movei #next,r27
	movei #mix,r24
mix:	movefa r21,r0			; wait for room
	move r21,r1
	addq #4,r1
	bclr #8,r1
	cmp r0,r1
	jr EQ,mix
	nop
	movei #VOICES,r14
	moveq #COUNT,r15
	moveq #0,r10
	moveq #0,r11
	moveq #0,r12
voice:	load (r14+12),r0
	cmpq #0,r0
	jr EQ,.old
	load (r14),r3
	load (r14+13),r3		; a new note
	load (r14+14),r1
	load (r14+15),r2
	store r1,(r14+3)
	store r2,(r14+4)
	moveq #0,r1
	store r1,(r14+1)
	store r1,(r14+5)
	store r1,(r14+12)
	store r1,(r14+8)
	store r3,(r14)
.old:	load (r14+5),r1
	load (r14+6),r2
	sub r1,r2
	load (r14+1),r4
	sharq #5,r2
	load (r14+2),r5
	add r2,r1
	store r1,(r14+5)
	jump EQ,(r27)			; silent: nothing to do
	add r5,r4
	move r4,r6
	and r26,r4
	shrq #16,r6
	store r4,(r14+1)
	jr EQ,.same
	load (r14+8),r7
	load (r14+3),r5
	shlq #1,r6
	add r6,r3
	cmp r5,r3
	jr CS,.on
	nop
	load (r14+4),r6
	nop
	sub r6,r3
.on:	loadw (r3),r7
	store r3,(r14)
	store r7,(r14+8)
.same:	move r7,r8
	shlq #24,r8
	shlq #16,r7
	sharq #24,r8
	sharq #24,r7
	shrq #8,r4
	sub r7,r8
	shlq #8,r7
	imult r4,r8
	load (r14+7),r9
	add r8,r7			; between two dots
	move r9,r6
	imult r1,r7
	shrq #16,r9
	sharq #15,r7
	load (r14+9),r5
	imult r7,r9
	imult r7,r6
	imult r7,r5
	add r9,r10
	add r6,r11
	add r5,r12
next:	subq #1,r15
	addqt #32,r14
	jump NE,(r25)
	addqt #32,r14
	movei #ECHO,r14			; the echo: one line, heard at two places
	movei #11000,r1
	movei #15800,r2
	move r18,r3
	move r18,r4
	sub r1,r3
	sub r2,r4
	and r19,r3
	and r19,r4
	bclr #0,r3
	bclr #0,r4
	add r20,r3
	add r20,r4
	loadw (r3),r5
	loadw (r4),r6
	shlq #16,r5
	shlq #16,r6
	sharq #16,r5
	sharq #16,r6
	sharq #9,r12
	move r6,r7
	move r6,r8
	sharq #2,r7
	sharq #3,r8
	add r7,r12
	add r8,r12
	sat16s r12
	move r20,r9
	add r18,r9
	storew r12,(r9)
	loadw (r9),r0
	addq #2,r18
	or r0,r0
	and r19,r18
	sharq #9,r10
	sharq #9,r11
	add r5,r10
	add r6,r11
	sat16s r10
	sat16s r11
	shlq #16,r10
	and r26,r11
	or r11,r10
	store r10,(r21)
	addq #4,r21
	jump T,(r24)
	bclr #8,r21
