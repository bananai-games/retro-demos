; each scene's own work: what it does in the dark, and what it does the rest of the time
macro table(channel, at)          ; where a channel reads from this time
	ldy.w #<at>
	lda [!rec],y
	sta $4302+(<channel>*16)
endmacro
macro twice(reg, at)              ; a register written in two halves
	ldy.w #<at>
	lda [!rec],y
	tax
	sep #$20
	stx !w0
	lda !w0
	sta <reg>
	lda !w0+1
	sta <reg>
	rep #$20
endmacro
!w0 = $3A
rest:	rts
; colours: from A (address), the bank in !w0+2, first colour in X's low half, how many bytes in Y
paint:	sta $4372
	sty $4375
	lda #$2200
	sta $4370
	sep #$20
	lda !w0+2
	sta $4374
	txa
	sta $2121
	lda #$80
	sta $420B
	rep #$20
	rts

sign:	%table(1, 6)
	%table(2, 8)
	%twice($211B, 10)
	%twice($211C, 12)
	%twice($211D, 14)
	%twice($211E, 16)
	lda.w #!SIGNPAL>>16
	sta !w0+2
	ldy #$0012
	lda [!rec],y
	clc
	adc.w #!SIGNPAL
	ldx #$0001
	ldy #$00FE
	inc
	inc
	jmp paint
; the Super FX from the dark: its program at A; the cartridge is its own meanwhile
chip:	sep #$20
	pha
	lda #$01
	sta $3034
	lda #$18
	sta $303A
	pla
	rep #$20
	sta $301E
	sep #$20
-	lda $3030
	bit #$20
	bne -
	stz $303A
	rep #$20
	rts
macro give(register, at)
	ldy.w #<at>
	lda [!rec],y
	sta $3000+(<register>*2)
endmacro

flight:	%table(1, 6)
	%table(2, 8)
	%table(3, 10)
	%table(4, 12)
	%table(5, 14)
	%table(6, 16)
	%give(1, 18)
	%give(2, 20)
	%give(3, 22)
	%give(5, 24)
	%give(12, 26)
	%twice($211F, 28)
	%twice($2120, 30)
	ldy.w #28                 ; the plane's own shift: half a screen
	lda [!rec],y
	sec
	sbc #$0080
	sta !w0
	sep #$20
	lda !w0
	sta $210D
	lda !w0+1
	sta $210D
	rep #$20
	%twice($210F, 32)
	%twice($2110, 38)
	lda.w #!RECIP
	sta $301C
	lda.w #plane
	jsr chip
	lda.w #!WORLDPAL>>16
	sta !w0+2
	ldy.w #34
	lda [!rec],y
	ldx #$0000
	ldy #$0100
	jsr paint
	ldy.w #36
	lda [!rec],y
	ldx #$0080
	ldy #$00A0
	jmp paint

abyss:	lda #$8000                ; the edges worked out since the last time, to where they are read
	sta $4370
	stz $4372
	stz $2181
	lda #$0380
	sta $4375
	sep #$20
	lda #$70
	sta $4374
	lda #$01
	sta $2183
	lda #$80
	sta $420B
	rep #$20
	%twice($210D, 18)
	%twice($210F, 20)
	%twice($210E, 22)
	sep #$20
	ldy.w #24                 ; how dark it is where the lamp does not reach
	lda [!rec],y
	sta $2132
	iny
	lda [!rec],y
	sta $2132
	iny
	lda [!rec],y
	sta $2132
	iny
	lda [!rec],y
	sta $212E
	rep #$20
	rts
dark:	lda !left                 ; while the picture is drawn: the edges of the next one
	beq ++
	bmi ++
	%give(1, 6)
	%give(2, 8)
	%give(3, 10)
	%give(5, 12)
	%give(8, 14)
	%give(9, 16)
	lda.w #224
	sta $3000+24
	lda.w #lamp
	jsr chip
	rep #$30
	lda !beats
-	cmp !beats
	beq -
	bra dark
++	rts

; ---- pictures the Super FX paints, 256x160, on two sheets that take turns
!SHEET = $5000                    ; bytes in one
wide:	sep #$20                  ; from now on: dark, line 32 to 192, dark
	lda #$FF
	sta !wide
	lda #$A0
	sta $4200
	rep #$20
	stz !shown
	stz !since
	rts
upload:	ldy !up                   ; the picture that is ready, half in one dark and half in the next
	beq .none
	lda #$1801
	sta $4370
	lda.w #!SHEET/2
	sta $4375
	lda !from_ram
	dey
	beq +
	clc
	adc.w #!SHEET/2
+	sta $4372
	lda !up
	lsr                       ; the second half?
	lda !shown                ; the hidden sheet
	eor #$3000
	bcs ++
	adc.w #!SHEET/4
++	sta $2116
	sep #$20
	lda #$70
	sta $4374
	lda #$80
	sta $420B
	rep #$20
	lda !up
	inc
	cmp #$0003
	bne +
	lda !shown
	eor #$3000
	sta !shown
	xba
	lsr
	lsr
	lsr
	lsr
	sep #$20
	ora #$50                  ; (the other layer's drawings)
	sta $210B
	rep #$20
	lda #$0000
+	sta !up
.none	rts
; one picture: the program at A; it goes on to be shown, no sooner than !n pictures after the last
draw:	pha
	sep #$20
	lda #$01
	sta $3034
	lda #$1D
	sta !scmr
	sta $303A
	lda !from_ram+1           ; the other sheet of the cartridge's memory
	cmp #$04
	beq +
	lda #$04
	ldy #$0001
	bra ++
+	lda #$54
	ldy #$0015
++	sta !next+1
	stz !next
	tya
	sta $3038
	rep #$20
	pla
	sta $301E
	sep #$20
-	lda $3030
	bit #$20
	bne -
	stz !scmr
	stz $303A
	rep #$20
-	lda !up                   ; the last one must have gone
	bne -
-	lda !beats
	sec
	sbc !since
	cmp !n
	bcc -
	lda !beats
	sta !since
	lda !next
	sta !from_ram
	lda #$0001
	sta !up
	rts

valley:	%twice($210F, 6)
	jmp upload
voxels:	jsr wide
	ldx #$0000                ; the table of distances, where the Super FX reads it quickly
-	lda.l !DEPTHS,x
	sta.l $700100,x
	inx
	inx
	cpx.w #!DEPTHS_LEN
	bne -
	lda #$0003
	sta !n
	lda #$0400
	sta !from_ram
.next	ldy #$0008                ; nine words: where, which way, how high
	ldx #$0000
-	lda [!rec],y
	sta.l $700000,x
	iny
	iny
	inx
	inx
	cpx #$0012
	bne -
	lda.w #voxel
	jsr draw
	lda !left
	beq +
	bmi +
	cmp #$0006
	bcs .next
+	rep #$30
	rts

solids:	%twice($210F, 6)
	%twice($2110, 8)
	lda.w #!PLASMA>>16
	sta !w0+2
	ldy.w #10
	lda [!rec],y
	ldx #$0021
	ldy #$001E
	jsr paint
	lda.w #!SOLIDPAL>>16
	sta !w0+2
	ldy.w #12
	lda [!rec],y
	ldx #$0001
	ldy #$001E
	jsr paint
	jmp upload
shapes:	jsr wide
	lda #$0002
	sta !n
	lda #$0400
	sta !from_ram
.next	ldy.w #14
	lda [!rec],y
	sta.l $700010
	iny
	iny
	lda [!rec],y
	sta.l $700012
	iny
	iny
	lda [!rec],y
	sta.l $700016
	lda !from_ram
	cmp #$0400
	beq +
	lda #$0400
	bra ++
+	lda #$5400
++	sta.l $700014
	lda.w #solid
	jsr draw
	lda !left
	beq +
	bmi +
	cmp #$0005
	bcs .next
+	rep #$30
	rts

end:	%table(1, 6)
	%table(2, 8)
	%twice($210D, 10)
	%twice($210E, 12)
	%twice($2112, 14)
	rts
