; ---- the Super FX's programs, in the second half of the first 64 KB
arch superfx
org $018000
macro half()                      ; R0:R4 = 2 * (S * R6)
	lmult
	with r4
	add r4
	rol
endmacro
; a plane seen from above it. R1 height, R2 cosine, R3 sine, R5 the first line's
; shift, R12 how many lines; R14 the table of one over n. It writes the matrix.
plane:	ibt r0,#!RECIP>>16
	romb
	iwt r8,#$0000
	iwt r9,#$0400
	iwt r10,#$0800
	cache
	move r13,r15
	to r6                     ; how large a dot of the map is on this line
	getb
	inc r14
	with r6
	getbh
	inc r14
	from r1
	%half()
	move r6,r0
	from r2
	%half()
	stw (r8)
	inc r8
	inc r8
	move r7,r0
	from r3
	%half()
	stw (r8)
	inc r8
	inc r8
	stw (r9)
	inc r9
	inc r9
	from r7
	not
	inc r0
	stw (r9)
	inc r9
	inc r9
	from r5
	stw (r10)
	dec r5
	inc r10
	inc r10
	loop
	nop
	stop
	nop
; two circles of light around one point, as the four edges of the windows. R1 the point's x,
; R2 its first line less its y, times 64; R3 and R5 one circle's size twice and its reciprocal,
; R8 and R9 the other's; R12 the lines; R11 the half circle.
macro circle(size, turn)
	from r2
	moves r0,r2
	bpl ?plus
	nop
	not
	inc r0
?plus:	move r6,<turn>
	fmult
	iwt r7,#128
	cmp r7
	bcs ?none
	nop
	add r0
	to r14
	add r11
	move r6,<size>
	getb
	inc r14
	getbh
	fmult
	move r7,r0
	from r1
	sub r7
	bpl ?left
	nop
	sub r0
?left:	iwt r6,#255
	cmp r6
	bcc ?in
	nop
	move r0,r6
?in:	stb (r10)
	inc r10
	from r1
	add r7
	bpl ?right
	nop
	sub r0
?right:	cmp r6
	bcc ?end
	nop
	move r0,r6
	bra ?end
	nop
?none:	iwt r0,#255
	stb (r10)
	inc r10
	sub r0
?end:	stb (r10)
	inc r10
endmacro
lamp:	ibt r0,#!HALF>>16
	romb
	iwt r11,#!HALF
	iwt r10,#$0000
	cache
	move r13,r15
	%circle(r3, r5)
	%circle(r8, r9)
	with r2
	add #15
	with r2
	add #15
	with r2
	add #15
	with r2
	add #15
	with r2
	add #4
	loop
	nop
	stop
	nop
; a land of 256x256 columns, 128 rays, from near to far; kept as columns of bytes at $A800,
; then painted. $0000: where (y, x), the leftmost ray (y, x), a ray's difference (y, x), the
; eye's height in the high half, the horizon. $0100: for every step, how large and which colours.
!LAND = $A800
!ROWS = 160
voxel:	iwt r0,#!LAND+!ROWS-1
	sms ($0040),r0            ; the foot of the first column
	iwt r0,#128
	sms ($0042),r0
	lms r4,($000C)
	lms r1,($000E)
	iwt r0,#.column
	sms ($0044),r0
	cache
.column	lms r2,($0040)
	lms r7,($0000)
	lms r8,($0002)
	lms r9,($0004)
	lms r10,($0006)
	lms r0,($0008)            ; the next ray
	add r9
	sbk
	lms r0,($000A)
	add r10
	sms ($0006),r0
	with r9
	asr
	with r10
	asr
	with r9
	asr
	with r10
	asr
	with r9
	asr
	with r10
	asr
	with r9
	asr
	with r10
	asr
	from r7
	nop
	iwt r3,#!ROWS
	iwt r5,#$0100
	ibt r0,#!HEIGHTS>>16
	romb
.part	ibt r11,#12
.step	with r7
	add r9
	with r8
	add r10
	to r14
	merge
	to r6
	ldw (r5)
	inc r5
	inc r5
	getbh
	from r4
	sub r0
	fmult
	add r1
	cmp r3
	bge .hidden
	nop
	moves r0,r0
	bpl +
	nop
	sub r0
+	from r3
	to r12
	sub r0
	move r3,r0
	ldw (r5)                  ; the colours of near or of far
	romb
	to r14
	merge
	iwt r13,#.fill
	to r6
	getb
	ibt r0,#!HEIGHTS>>16
	romb
.fill	from r6
	stb (r2)
	loop
	dec r2
	moves r3,r3
	beq .full
	nop
.hidden	inc r5
	inc r5
	dec r11
	bne .step
	nop
	with r9
	add r9
	with r10
	add r10
	iwt r0,#$0100+!DEPTHS_LEN
	from r5
	cmp r0
	bne .part
	nop
	move r12,r3               ; above it all, water
	iwt r13,#.sky
	sub r0
.sky	stb (r2)
	loop
	dec r2
.full	lms r0,($0040)
	iwt r3,#!ROWS
	add r3
	sbk
	lms r0,($0042)
	dec r0
	sbk
	moves r0,r0
	bne .again
	nop
	bra sheet
	nop
.again	iwt r15,#.column
	nop
sheet:	ibt r0,#1
	cmode
	iwt r4,#!LAND
	iwt r9,#!ROWS
	ibt r2,#0
	iwt r13,#.eight
	cache
.row	ibt r1,#0
	ibt r12,#32
	move r3,r4
.eight	ldb (r3)
	color
	with r3
	add r9
	plot
	plot
	ldb (r3)
	color
	with r3
	add r9
	plot
	plot
	ldb (r3)
	color
	with r3
	add r9
	plot
	plot
	ldb (r3)
	color
	with r3
	add r9
	plot
	plot
	loop
	nop
	inc r4
	inc r2
	from r2
	cmp r9
	bne .row
	nop
	rpix
	stop
	nop
; solids: a list of slices, each a top line, a height, and two straight sides. $0010: where the
; list is, its bank, the sheet to clear, the texture's bank or nothing; $0018 is ours.
solid:	lms r1,($0014)
	iwt r12,#$2800
	sub r0
	cache
	move r13,r15
	stw (r1)
	inc r1
	loop
	inc r1
	lms r0,($0012)
	romb
	lms r14,($0010)
	lms r0,($0016)
	moves r0,r0
	bne .textured
	nop
	ibt r0,#2                 ; two colours, turn and turn about
	cmode
	iwt r13,#.point
.next	getb
	inc r14
	moves r11,r0
	beq .end
	nop
	to r2
	getb
	inc r14
	getc
	inc r14
	inc r14
	to r7
	getb
	inc r14
	with r7
	getbh
	inc r14
	to r8
	getb
	inc r14
	with r8
	getbh
	inc r14
	to r9
	getb
	inc r14
	with r9
	getbh
	inc r14
	to r10
	getb
	inc r14
	with r10
	getbh
	inc r14
	cache
.row	from r7
	to r1
	hib
	from r9
	hib
	sub r1
	beq .none
	nop
	bcc .none
	nop
	move r12,r0
.point	loop
	plot
.none	with r7
	add r8
	with r9
	add r10
	dec r11
	bne .row
	inc r2
	iwt r15,#.next
	nop
.end	rpix
	stop
	nop
.textured
	ibt r0,#0
	cmode
	iwt r13,#.texel
.more	lms r0,($0012)
	romb
	lms r14,($0010)
	getb
	inc r14
	moves r11,r0
	beq .end
	nop
	to r2
	getb
	inc r14
	iwt r1,#$0018             ; the four words of the left side go to memory
	ibt r12,#4
	iwt r13,#.word
.word	getb
	inc r14
	getbh
	inc r14
	stw (r1)
	inc r1
	loop
	inc r1
	to r3
	getb
	inc r14
	with r3
	getbh
	inc r14
	to r4
	getb
	inc r14
	with r4
	getbh
	inc r14
	to r5
	getb
	inc r14
	with r5
	getbh
	inc r14
	to r6
	getb
	inc r14
	with r6
	getbh
	inc r14
	to r9
	getb
	inc r14
	with r9
	getbh
	inc r14
	to r10
	getb
	inc r14
	with r10
	getbh
	inc r14
	sms ($0010),r14
	lms r0,($0016)
	romb
	iwt r13,#.texel
	cache
.line	lms r7,($0018)
	lms r8,($001C)
	lms r0,($001A)            ; and where the next line starts
	add r7
	sms ($0018),r0
	lms r0,($001E)
	add r8
	sms ($001C),r0
	from r3
	to r1
	hib
	from r5
	hib
	sub r1
	beq .empty
	nop
	bcc .empty
	nop
	move r12,r0
.texel	to r14
	merge
	with r7
	add r9
	with r8
	add r10
	getc
	loop
	plot
.empty	with r3
	add r4
	with r5
	add r6
	dec r11
	bne .line
	inc r2
	iwt r15,#.more
	nop
