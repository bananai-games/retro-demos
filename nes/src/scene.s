; One scene for the NES, an MMC3 cartridge. The picture is three bands, and the
; mapper's counter of lines says where they begin:
;   lines 0-63     the far water: every line slides on its own (irq_far)
;   lines 64-191   the reef or the giant, 128 lines nobody has to touch
;   lines 192-239  the floor: every line at its own speed (irq_floor)
; NMI: figures, colours, a row of the map. After the far water, in the same
; interrupt but letting others in: what the next picture needs, and the song.

frame	= 0x10		; 2: the television frame of the story
farx	= 0x12		; 2: fraction, whole
floorx	= 0x14		; 2
irqv	= 0x16		; 2
story	= 0x18		; 2
tune	= 0x1a		; 2
tuneb	= 0x1c
lines	= 0x1d
bxlo	= 0x1e
bctrl	= 0x1f
bank0	= 0x20
bank1	= 0x21
cur	= 0x22		; the floor, line by line: fraction, whole
step	= 0x24
palset	= 0x25		; the one shown
palnew	= 0x26
palp	= 0x27		; 2
up	= 0x29
src	= 0x2a		; 2
figx	= 0x2c		; 2: where a figure goes, with its ninth bit
figy	= 0x2e
figa	= 0x2f		; what is added to its colours
oam	= 0x30
i	= 0x31
tmp	= 0x32
wave	= 0x33
rec	= 0x40		; 16: the story of this frame
OAMP	= 0x0200

	.area CODE (ABS)
	.org 0xc000
	.include "build/data.inc"

; ---- start
reset:	sei
	cld
	ldx #0x40
	stx 0x4017
	ldx #0xff
	txs
	inx
	stx 0x2000
	stx 0x2001
	stx 0x4010
	stx 0xe000
	bit 0x2002
1$:	bit 0x2002
	bpl 1$
	lda #0
2$:	sta *0x00,x
	sta 0x0300,x
	sta 0x0400,x
	inx
	bne 2$
	lda #0xf8
3$:	sta OAMP,x
	inx
	bne 3$
4$:	bit 0x2002
	bpl 4$
	ldx #5
5$:	stx 0x8000
	lda chr0,x
	sta 0x8001
	dex
	bpl 5$
	lda #0
	sta 0xa000
	lda #0x80
	sta 0xa001
	ldx #6
	stx 0x8000
	lda #0
	sta 0x8001
	; both screens
	lda #0x20
	sta 0x2006
	lda #0
	sta 0x2006
	sta *src
	lda #0x80
	sta *src+1
	ldx #8
	ldy #0
6$:	lda [*src],y
	sta 0x2007
	iny
	bne 6$
	inc *src+1
	dex
	bne 6$
	lda #0x0f
	sta 0x4015
	lda #0x08
	sta 0x4001
	sta 0x4005
	lda #0xff
	sta *palset
	sta *rec+6
	jsr begin
	jsr think
	lda #0xa0
	sta 0x2000
	cli
spin:	jmp spin

chr0:	.db 0,2,24,25,26,27

begin:	lda #0
	sta *frame
	sta *frame+1
	sta *tune
	lda #0xa0
	sta *tune+1
	lda #4
	sta *tuneb
	rts

; ---- the top of the picture is far away: 2,270 cycles
nmi:	lda #0
	sta 0x2003
	lda #2
	sta 0x4014
	lda *palnew
	cmp *palset
	beq 1$
	sta *palset
	lda #0x3f
	sta 0x2006
	lda #0
	sta 0x2006
	tay
2$:	lda [*palp],y
	sta 0x2007
	iny
	cpy #32
	bne 2$
1$:	lda *rec+6
	cmp #64
	beq 5$
	bcs 3$
	; one column of 16: 0-31 the second screen's goes, 32-63 the giant's comes
	ldx #0x84
	stx 0x2000
	cmp #32
	bcs 6$
	ldx #0x25
	stx 0x2006
	sta 0x2006
	lda #0
	ldx #16
7$:	sta 0x2007
	dex
	bne 7$
	beq 3$
6$:	and #31
	ldx #0x21
	stx 0x2006
	sta 0x2006
	ldx #0
	stx *src+1
	asl a
	asl a
	asl a
	asl a
	rol *src+1
	sta *src
	lda *src+1
	ora #0x88
	sta *src+1
	ldy #16
	bne 8$
5$:	lda #0x23		; and its colours
	sta 0x2006
	lda #0xd0
	sta 0x2006
	lda #0
	sta *src
	lda #0x8a
	sta *src+1
	ldy #32
8$:	sty *tmp
	ldx #6
	stx 0x8000
	ldy #0
	sty 0x8001
4$:	lda [*src],y
	sta 0x2007
	iny
	cpy *tmp
	bne 4$
3$:	ldx #0
	stx 0x8000
	stx 0x8001
	inx
	stx 0x8000
	inx
	stx 0x8001
	bit 0x2002
	lda #0xa0
	sta 0x2000
	lda *farx+1
	sta 0x2005
	lda #0
	sta 0x2005
	lda #0x1e
	sta 0x2001
	lda #<irq_far
	sta *irqv
	lda #>irq_far
	sta *irqv+1
	lda #1
	sta 0xc000
	sta 0xc001
	sta 0xe000
	sta 0xe001
	rti

irq:	jmp [irqv]

; ---- line 0 to 63. A line is 113 and two thirds cycles: 114, 114, 113.
	.macro FARLINE
	lda sine,y
	clc
	adc *farx+1
	sta 0x2005
	sta 0x2005
	iny
	.endm
	.macro REST n, ?l
	ldx #n
l:	dex
	bne l
	.endm

	.bndry 256
irq_far:
	sta 0xe000
	ldy *wave
	lda #20
	sta *lines
	bit 0x2002
	REST 13
1$:	FARLINE
	REST 18
	nop
	nop
	FARLINE
	REST 18
	nop
	nop
	FARLINE
	REST 17
	dec *lines
	bne 1$
	FARLINE
	REST 18
	nop
	nop
	FARLINE
	REST 16
	nop
	; the reef, or the giant
	lda *bxlo
	sta 0x2005
	sta 0x2005
	lda *bctrl
	sta 0x2000
	lda #0
	sta 0x8000
	lda *bank0
	sta 0x8001
	lda #1
	sta 0x8000
	lda *bank1
	sta 0x8001
	lda #<irq_floor
	sta *irqv
	lda #>irq_floor
	sta *irqv+1
	lda #126
	sta 0xc000
	sta 0xc001
	sta 0xe001
	cli
	jsr think
	rti

; ---- line 191 to 239
	.macro FLOORLINE
	clc
	lda *cur
	adc *step
	sta *cur
	lda *cur+1
	adc #0
	sta *cur+1
	sta 0x2005
	sta 0x2005
	.endm

	.bndry 256
irq_floor:
	sta 0xe000
	pha
	txa
	pha
	bit 0x2002
	REST 11
	nop
	nop
	nop
	lda *cur+1
	sta 0x2005
	sta 0x2005
	lda #0xa0
	sta 0x2000
	lda #0
	sta 0x8000
	lda #4
	sta 0x8001
	lda #1
	sta 0x8000
	lda #6
	sta 0x8001
	lda #15
	sta *lines
	REST 12
1$:	FLOORLINE
	REST 16
	nop
	nop
	nop
	FLOORLINE
	REST 16
	nop
	nop
	nop
	FLOORLINE
	REST 15
	nop
	dec *lines
	bne 1$
	FLOORLINE
	REST 16
	nop
	nop
	nop
	FLOORLINE
	pla
	tax
	pla
	rti

; ---- what the next picture needs
think:	lda #0
	sta *tmp
	lda *frame+1	; sixteen bytes a frame, 512 frames a bank
	lsr a
	clc
	adc #1
	ldx #6
	stx 0x8000
	sta 0x8001
	lda *frame
	asl a
	rol *tmp
	asl a
	rol *tmp
	asl a
	rol *tmp
	asl a
	rol *tmp
	sta *story
	lda *frame+1
	and #1
	asl a
	asl a
	asl a
	asl a
	ora *tmp
	ora #0x80
	sta *story+1
	ldy #15
1$:	lda [*story],y
	sta rec,y
	dey
	bpl 1$
	; the middle band
	lda *rec+3
	sta *bxlo
	lda *rec+4
	and #1
	ora #0xa0
	sta *bctrl
	lda *rec+4
	and #6
	asl a
	adc #8
	sta *bank0
	adc #2
	sta *bank1
	; colours
	lda #0
	sta *palp+1
	lda *rec+5
	sta *palnew
	asl a
	asl a
	asl a
	asl a
	rol *palp+1
	asl a
	rol *palp+1
	clc
	adc #<sets
	sta *palp
	lda *palp+1
	adc #>sets
	sta *palp+1
	; far and floor go on
	inc *wave
	clc
	lda *farx
	adc *rec+7
	sta *farx
	lda *farx+1
	adc #0
	sta *farx+1
	lda #0
	sta *tmp
	lda *rec+7
	ldx #5
2$:	asl a
	rol *tmp
	dex
	bne 2$
	clc
	adc *floorx
	sta *floorx
	lda *tmp
	adc *floorx+1
	sta *floorx+1
	sta *step
	; its first line: 32 of them
	ldx #0
	stx *cur+1
	ldx #5
3$:	asl a
	rol *cur+1
	dex
	bne 3$
	sta *cur
	; the figures
	lda #0
	sta *oam
	sta *figa
	lda *rec
	sta *figx
	lda #0
	bit *rec+2
	bpl 4$
	lda #0xff
4$:	bvc 5$
	lda #1
5$:	sta *figx+1
	lda *rec+1
	sta *figy
	lda *rec+2
	and #7
	asl a
	tax
	lda axos,x
	sta *src
	lda axos+1,x
	sta *src+1
	jsr figure
	lda *rec+8
	cmp #255
	beq 6$
	sta *figx
	lda #0
	sta *figx+1
	lda #69
	sta *figy
	lda *frame
	and #4
	lsr a
	tax
	lda lamps,x
	sta *src
	lda lamps+1,x
	sta *src+1
	jsr figure
6$:	lda #7
	sta *i
7$:	jsr bubble
	dec *i
	bpl 7$
	ldx *oam
	lda #0xf8
8$:	sta OAMP,x
	inx
	inx
	inx
	inx
	bne 8$
	; the song: how many, then register and value
	ldy #0
	jsr byte
	cmp #255
	bne 9$
	inc *tuneb
	lda #0xa0
	sta *tune+1
	lda #0
	sta *tune
	jsr byte
9$:	sta *i
	ora #0
	beq 11$
10$:	jsr byte
	tax
	jsr byte
	sta 0x4000,x
	dec *i
	bne 10$
11$:	inc *frame
	bne 12$
	inc *frame+1
12$:	lda *frame+1
	cmp #>FRAMES
	bne 13$
	lda *frame
	cmp #<FRAMES
	bne 13$
	jmp reset		; dark: from the beginning
13$:	rts

byte:	lda #7
	sta 0x8000
	lda *tuneb
	sta 0x8001
	ldy #0
	lda [*tune],y
	inc *tune
	bne 1$
	inc *tune+1
1$:	rts

; Bubbles rise and are left behind; each has its own pace.
bubble:	ldx *i
	lda *frame
	and bmask,x
	bne 1$
	dec 0x0300,x
1$:	lda 0x0300,x
	sec
	sbc *rec+7
	bcs 2$
2$:	lda *rec+7
	lsr a
	lsr a
	lsr a
	lsr a
	lsr a
	lsr a
	clc
	adc bpace,x
	sta *tmp
	lda 0x0310,x
	sec
	sbc *tmp
	sta 0x0310,x
	clc
	adc bx,x
	sta *figx
	lda #0
	sta *figx+1
	lda 0x0300,x
	clc
	adc by,x
	and #127
	adc #62
	sta *figy
	lda #0x20
	sta *figa
	lda bkind,x
	tax
	lda bubs,x
	sta *src
	lda bubs+1,x
	sta *src+1
	jmp figure
bmask:	.db 0,1,1,0,1,3,3,1
bpace:	.db 1,1,2,0,1,2,1,2
bx:	.db 20,60,97,130,160,190,215,240
by:	.db 10,90,45,70,20,110,60,100
bkind:	.db 0,2,6,4,2,6,4,6

; A figure: y, tile, colours, x, for each piece.
figure:	ldy #0
	ldx *oam
1$:	lda [*src],y
	cmp #255
	beq 3$
	clc
	adc *figy
	sta OAMP,x
	iny
	lda [*src],y
	sta OAMP+1,x
	iny
	lda [*src],y
	ora *figa
	sta OAMP+2,x
	iny
	lda [*src],y
	iny
	clc
	adc *figx
	sta OAMP+3,x
	lda #0
	adc *figx+1
	bne 1$		; outside: the next one takes its place
	inx
	inx
	inx
	inx
	bne 1$
3$:	stx *oam
	rts

	.org 0xfffa
	.dw nmi,reset,irq
