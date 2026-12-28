; Axo Neon for the Super Nintendo. The cartridge's first 64 KB: this program, which
; runs from the console's own memory because the Super FX takes the cartridge for
; itself, and the Super FX's programs. All the rest is made by gen/ (build/data.asm).
lorom
incsrc "../build/data.asm"

; ---- the console's memory
!beats = $10            ; pictures since the song began
!from = $12             ; when this scene began
!left = $14             ; pictures it still has
!rec = $16              ; three bytes: this picture's record
!size = $19             ; how long a record is
!hook = $1C             ; the scene's own work while the television is dark
!quiet = $1E
!hdma = $20             ; which channels run down the picture
!irq = $22
!scene = $24
!late = $26
!p = $28                ; three bytes
!q = $2B
!n = $30
!drawn = $32
!busy = $34
!t = $36
!tick = $38            ; what the sound chip counts
!frame = $3A            ; whatever a scene needs, to $6F
!scmr = $70             ; what the Super FX owns while it draws
!wide = $72             ; a picture that needs a longer dark: 160 lines
!bright = $73
!up = $74               ; which half goes to video memory next
!shown = $76
!from_ram = $78
!since = $7A
!oam = $7E
!next = $80

org $00FFC0
	db "AXO NEON             "
	db $20,$15,$0B,$07,$01,$33,$00
	dw $0000,$FFFF
org $00FFB0
	db "00","AXON",$00,$00,$00,$00,$00,$00,$00,$07,$00,$00
org $00FFE4
	dw $0104,$0100,$0100,$0108,$0000,$010C
	dw $0000,$0000,$0104,$0000,$0100,$0108,start,$010C

org $008000
start:
	sei
	clc
	xce
	rep #$38
	ldx #$1FFF
	txs
	lda #$0000
	tcd
	sep #$20
	lda #$80
	sta $2100
	stz $4200
	stz $420B
	stz $420C
	ldx #$0001              ; every register at rest
-	stz $2100,x
	inx
	cpx #$0034
	bne -
	ldx #$000D
-	stz $2100,x             ; the ones written twice
	stz $2100,x
	inx
	cpx #$0015
	bne -
	lda #$80
	sta $2115
	lda #$30
	sta $2130
	lda #$E0
	sta $2132
	; memory: nothing
	stz $2181
	stz $2182
	stz $2183
	ldx #$8008
	stx $4300
	ldx.w #zero
	stx $4302
	stz $4304
	ldx #$0000
	stx $4305
	lda #$01
	sta $420B
	sta $420B
	; the program goes to its place
	phb
	rep #$20
	ldx.w #code
	ldy #$2000
	lda.w #code_end-code_run-1
	mvn $7E,$00
	plb
	sep #$20
	ldx #$0000
-	lda.w stubs,x
	sta $0100,x
	inx
	cpx #$0010
	bne -
	jml main
zero:	dw 0
stubs:
	rti
	nop
	nop
	nop
	rti
	nop
	nop
	nop
	jml nmi
	jml irq

code:
base $7E2000
code_run:
main:
	pea $0000
	plb
	plb
	sep #$20
	lda #$01                ; the Super FX at its full speed
	sta $3039
	lda #$80
	sta $3037
	jsr talk                ; the song to the sound chip
	rep #$20
	lda.w #nothing
	sta !hook
	inc !quiet
	sep #$20
	lda #$80
	sta $4200
	cli
again:	rep #$30
	lda !beats
	sec
	sbc !from
	sta !beats
	stz !from
	lda.w #!FIRST
	sta !scene
play:	; lay the scene down in the dark
	sep #$20
	lda #$01
	sta !quiet
	lda !beats
-	cmp !beats
	beq -
	lda #$80
	sta $2100
	sta $4200
	stz $420C
	stz !hdma
	stz !wide
	stz !wide-1
	stz !scmr
	stz !up
	stz !since+2
	lda #31
	sta $4209
	stz $420A
	rep #$30
	lda.w #nothing
	sta !hook
	sta !irq
	lda !scene
	asl
	asl
	asl
	asl
	tax
	lda.l !SCENES+0,x       ; script, records, length, size, hdma, hook, body
	sta !p
	lda.l !SCENES+3,x
	sta !rec
	lda.l !SCENES+5,x
	sta !rec+2
	lda.l !SCENES+6,x
	sta !left
	sep #$20
	lda.l !SCENES+2,x
	sta !p+2
	lda.l !SCENES+8,x
	sta !size
	stz !size+1
	lda.l !SCENES+9,x
	pha
	rep #$20
	lda.l !SCENES+10,x
	pha
	lda.l !SCENES+12,x
	sta !t
	jsr script
	pla
	sta !hook
	; it has begun already: how many pictures ago
	lda !beats
	sec
	sbc !from
	tax
	beq +
	bmi +
-	lda !rec
	clc
	adc !size
	sta !rec
	dec !left
	dex
	bne -
+	sep #$20
	pla
	sta !hdma
	stz !quiet
	rep #$30
	ldx #$0000
	jsr (!t,x)
	rep #$30
-	lda !left
	beq +
	bpl -
+	lda !scene
	asl
	asl
	asl
	asl
	tax
	lda.l !SCENES+6,x
	clc
	adc !from
	sta !from
	inc !scene
	lda !scene
	cmp.w #!COUNT
	beq +
	jmp play
+	jmp again

nothing: rts

; ---- what a scene wants in place: 1 video memory, 2 colours, 3 a register, 4 memory
script:
	sep #$20
	rep #$10
	ldy #$0000
.next	lda [!p],y
	iny
	cmp #$01
	beq .video
	cmp #$02
	beq .colours
	cmp #$03
	beq .reg
	cmp #$04
	beq .ram
	rep #$30
	rts
.src	lda [!p],y
	sta $4302
	iny
	lda [!p],y
	sta $4303
	iny
	lda [!p],y
	sta $4304
	iny
	rts
.len	rep #$20
	lda [!p],y
	sta $4305
	iny
	iny
	sep #$20
	lda #$01
	sta $420B
	rts
.video	jsr .src
	rep #$20
	lda [!p],y
	sta $2116
	iny
	iny
	lda #$1801
	sta $4300
	sep #$20
	jsr .len
	bra .next
.colours jsr .src
	lda [!p],y
	sta $2121
	iny
	ldx #$2200
	stx $4300
	jsr .len
	bra .next
.reg	rep #$20
	lda [!p],y
	tax
	iny
	iny
	sep #$20
	lda [!p],y
	sta $0000,x
	iny
	bra .next
.ram	jsr .src
	rep #$20
	lda [!p],y
	sta $2181
	iny
	iny
	sep #$20
	lda [!p],y
	sta $2183
	iny
	ldx #$8000
	stx $4300
	jsr .len
	jmp .next

; ---- every picture, while the television is dark
nmi:
	rep #$30
	pha
	phx
	phy
	phd
	phb
	lda #$0000
	tcd
	pea $0000
	plb
	plb
	sep #$20
	lda $4210
	lda !scmr                ; the Super FX waits
	beq +
	stz $303A
+	lda !quiet
	beq +
	jmp .song
+	lda #$80
	sta $2100
	stz $420C
	rep #$20
	lda !left
	bne +
	sep #$20
	jmp .song
+	; the figures: the list from the cartridge, the rest off the picture, the high bits
	ldy #$0002
	lda [!rec],y
	asl
	asl
	tax
	lda #$0400
	sta $4370
	stz $2102
	lda.l !SHOWS,x
	sta $4372
	sep #$20
	lda.l !SHOWS+2,x
	sta $4374
	rep #$20
	lda.l !SHOWS+3,x
	and #$00FF
	asl
	asl
	sta $4375
	sta !oam
	sep #$20
	lda #$80
	sta $420B
	rep #$20
	lda $4372
	pha
	lda #$0200
	sec
	sbc !oam
	beq +
	sta $4375
	lda.w #away
	sta $4372
	sep #$20
	lda $4374
	pha
	lda #$7E
	sta $4374
	lda #$08
	sta $4370
	lda #$80
	sta $420B
	pla
	sta $4374
	rep #$20
+	pla
	sta $4372
	lda #$0020
	sta $4375
	sep #$20
	stz $4370
	lda #$80
	sta $420B
	rep #$20
	; what else goes to video memory
	ldy #$0004
	lda [!rec],y
	beq .none
	asl
	asl
	asl
	tax
.more	lda.l !LOADS,x
	sta $4372
	lda.l !LOADS+3,x
	sta $2116
	lda.l !LOADS+5,x
	sta $4375
	lda #$1801
	sta $4370
	sep #$20
	lda.l !LOADS+2,x
	sta $4374
	lda #$80
	sta $420B
	lda.l !LOADS+7,x
	rep #$20
	beq .none
	txa
	clc
	adc #$0008
	tax
	bra .more
.none	ldx #$0000
	jsr (!hook,x)
	sep #$20
	rep #$10
	ldy #$0001
	lda [!rec],y
	sta $2106
	lda [!rec]
	sta !bright
	ldx !wide-1
	bmi +
	sta $2100
+	lda !hdma
	sta $420C
	rep #$20
	lda !rec
	clc
	adc !size
	sta !rec
	dec !left
.song	rep #$20
	inc !beats
	sep #$20
	inc !tick
	lda !tick
	sta $2140
	lda !scmr
	beq +
	sta $303A
+	rep #$30
	plb
	pld
	ply
	plx
	pla
	rti
away:	db $E0

irq:	rep #$30
	pha
	phx
	phy
	phd
	phb
	lda #$0000
	tcd
	pea $0000
	plb
	plb
	sep #$20
	lda $4211
	lda !since+2
	eor #$01
	sta !since+2
	beq .down
	lda !bright              ; line 32: the picture
	sta $2100
	lda #192
	bra +
.down	lda #$80                ; line 192: dark again
	sta $2100
	lda #31
+	sta $4209
	rep #$30
	plb
	pld
	ply
	plx
	pla
	rti

; ---- the sound chip: its program and its song, by the way it wakes up with
talk:	rep #$30
	lda #$BBAA
-	cmp $2140
	bne -
	sep #$20
	lda.b #!SOUND>>16
	sta !p+2
	ldx.w #!SOUND
	stx !p
	ldy.w #!SOUND_AT
	sty $2142
	lda #$01
	sta $2141
	lda #$CC
	sta $2140
-	cmp $2140
	bne -
	ldy #$0000
.byte	lda [!p],y
	sta $2141
	tya
	sta $2140
-	cmp $2140
	bne -
	iny
	cpy.w #!SOUND_LEN
	bne .byte
	ldx.w #!SOUND_AT
	stx $2142
	stz $2141
	tya
	inc
	inc
	sta $2140
-	cmp $2140
	bne -
	stz $2140
	rep #$30
	rts

incsrc "scenes.asm"
code_end:
base off
incsrc "../build/scenes.asm"
assert pc() <= $00FFB0
incsrc "fx.asm"
arch 65816
