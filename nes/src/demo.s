; The demo, an MMC3 cartridge. One scene at a time, six of them. In each:
;   NMI       figures, colours, what the scene moves at the top (its hook), then
;             the record of the next picture (fetch) and what it needs (think)
;   IRQ       the mapper counts lines and calls where the picture changes
; A record is 16 bytes, one for every television frame (gen/convert.py):
;   0 x, 1 y, 2 figure and flags, 3 4 6 7 what the scene likes, 5 colours,
;   8-10 and 11-13 two more figures (x, y, which), 14 bubbles, 15 the scene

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
src	= 0x2a		; 2
figx	= 0x2c		; 2: where a figure goes, with its ninth bit
figy	= 0x2e
figa	= 0x2f		; what is added to its colours
oam	= 0x30
i	= 0x31
tmp	= 0x32
wave	= 0x33
nmiv	= 0x34		; 2
hookv	= 0x36		; 2
sel	= 0x38		; the mapper's register in use, for who interrupts
scene	= 0x39
want	= 0x3a
busy	= 0x3b
tabbank	= 0x3c
over	= 0x3d		; pictures that came too late: the tests read it
rec	= 0x40		; 16: the story of this frame
new	= 0x50		; 12: prepared for the next picture ...
live	= 0x60		; ... and what the one on the screen uses
L	= live
slice	= 0x6c
tx	= 0x6d
ty	= 0x6e
atab	= 0x70		; 2
btab	= 0x72		; 2
top	= 0x74		; the first bank of what is above the water
low	= 0x75		; and of its reflection
OAMP	= 0x0200

	.area CODE (ABS)
	.org 0xc000
	.include "build/data.inc"

	.macro SELECT n
	lda #n
	sta *sel
	sta 0x8000
	.endm
	.macro REST n, ?l
	ldx #n
l:	dex
	bne l
	.endm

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
	inx
	bne 2$
	jsr hide
4$:	bit 0x2002
	bpl 4$
	lda #0
	sta 0xa000
	lda #0x80
	sta 0xa001
	lda #0x0f
	sta 0x4015
	lda #0x08
	sta 0x4001
	sta 0x4005
	lda #0xa0
	sta *bctrl
	sta *tune+1
	lda #SONGB
	sta *tuneb
	lda #1
	sta *scene
	sta *want
	lda #<nmi_load
	sta *nmiv
	lda #>nmi_load
	sta *nmiv+1
	lda #0xa0
	sta 0x2000
	cli
spin:	lda *want
	beq spin

; ---- the next scene is laid down in the dark, while the song goes on
load:	SELECT 6
	ldx *scene
	dex
	txa
	lsr a
	lsr a
	sta 0x8001
	lda #0
	sta *src
	txa
	and #3
	asl a
	asl a
	asl a
	ora #0x80
	sta *src+1
	bit 0x2002
	lda #0x20
	sta 0x2006
	lda #0
	sta 0x2006
	ldx #8
	ldy #0
1$:	lda [*src],y
	sta 0x2007
	iny
	bne 1$
	inc *src+1
	dex
	bne 1$
	ldx *scene
	lda s_hookl,x
	sta *hookv
	lda s_hookh,x
	sta *hookv+1
	lda s_tab,x
	sta *tabbank
	lda s_top,x
	sta *top
	lda s_low,x
	sta *low
	lda s_axol,x
	sta *atab
	lda s_axoh,x
	sta *atab+1
	lda s_bubl,x
	sta *btab
	lda s_bubh,x
	sta *btab+1
	lda s_chr,x
	sta *tmp
	ldx #2
2$:	stx *sel
	stx 0x8000
	lda *tmp
	sta 0x8001
	inc *tmp
	inx
	cpx #6
	bne 2$
	lda #0xff
	sta *palset
	sta *rec+6
	ldx #0
	lda #0xa0		; a control that keeps the interrupts
3$:	sta *new,x
	sta *live,x
	inx
	cpx #12
	bne 3$
	jsr hide
	lda #0
	sta *busy
	sta *want
	sta *palp
	lda #>sets
	sta *palp+1
	lda #<sets
	sta *palp
	lda #0xfe
	sta *palnew
	lda *frame		; just after an NMI, so that the next finds both
9$:	cmp *frame		; bytes. (Asking 0x2002 for it can lose the NMI)
	beq 9$
	lda #<nmi_play
	sta *nmiv
	lda #>nmi_play
	sta *nmiv+1
	jmp spin

hide:	ldx #0
	lda #0xf8
1$:	sta OAMP,x
	inx
	bne 1$
	rts

;		   -  lake reef throat columns city dawn
s_tab:	.db 0,TABB,TABB,TABB+1,TABB+2,TABB+3,TABB
s_chr:	.db 0,32,24,28,28,32,32
s_top:	.db 0,36,0,84,56,64,48
s_low:	.db 0,44,0,0,0,0,52
s_hookl: .db 0,<h_lake,<h_reef,<h_throat,<h_column,<h_city,<h_lake
s_hookh: .db 0,>h_lake,>h_reef,>h_throat,>h_column,>h_city,>h_lake
s_axol:	.db 0,<axoC,<axoA,<axoB,<axoB,<axoC,<axoC
s_axoh:	.db 0,>axoC,>axoA,>axoB,>axoB,>axoC,>axoC
s_bubl:	.db 0,<bubC,<bubA,<bubB,<bubB,<bubC,<bubC
s_bubh:	.db 0,>bubC,>bubA,>bubB,>bubB,>bubC,>bubC

nmi:	pha
	txa
	pha
	tya
	pha
	jmp [nmiv]
nmi_load:
	jsr tick
	lda *sel
	sta 0x8000
out:	pla
	tay
	pla
	tax
	pla
	rti
late:	inc *over
	jmp out

; ---- the top of the picture is far away: 2,270 cycles
nmi_play:
	lda *busy
	bne late
	inc *busy
	sta 0x2003
	lda #2
	sta 0x4014
	lda *palnew
	cmp *palset
	beq 1$
	sta *palset
	bit 0x2002		; or the address may be taken by halves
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
	lda #0x3f
	sta 0x2006
	lda #0
	sta 0x2006
	sta 0x2006
	sta 0x2006
1$:	jmp [hookv]
hooked:	lda #0x1e
	sta 0x2001
	jsr fetch
	lda *rec+15
	cmp *scene
	beq 3$
	sta *scene		; the scene is over: dark
	lda #0
	sta 0x2001
	sta 0xe000
	inc *want
	lda #<nmi_load
	sta *nmiv
	lda #>nmi_load
	sta *nmiv+1
	jsr tick
	SELECT 6
	jmp out
3$:	SELECT 6
	lda *tabbank
	sta 0x8001
	lda *scene
	cmp #2
	beq 4$			; the reef thinks after its far water
	cli
	jsr think
4$:	jmp out

; the scroll of the first line (A, X: the control), the banks from Y on
begin:	bit 0x2002
	stx 0x2000
	sta 0x2005
	lda #0
	sta 0x2005
banks:	lda #0
	sta 0x8000
	sty 0x8001
	iny
	iny
	lda #1
	sta 0x8000
	sty 0x8001
	rts
; after A lines, the handler whose address is in X (low) and Y
after:	sta 0xc000
	sta 0xc001
	sta 0xe000
	sta 0xe001
	stx *irqv
	sty *irqv+1
	rts
bring:	ldx #11
1$:	lda *new,x
	sta *live,x
	dex
	bpl 1$
	rts

h_lake:	jsr bring
	lda #0
	ldx #0xa0
	ldy *top
	jsr begin
	lda #15
	ldx #<irq_name
	ldy #>irq_name
	jsr after
	jmp hooked
h_throat:
	jsr bring
	SELECT 6
	lda *tabbank
	sta 0x8001
	ldy #0
	sty *slice
	lda [*L],y
	ldx #0xa0
	ldy *L+2
	jsr begin
	lda #3
	ldx #<irq_throat
	ldy #>irq_throat
	jsr after
	jmp hooked
h_column:
	jsr bring
	SELECT 6
	lda *tabbank
	sta 0x8001
	ldy #0
	sty *slice
	lda *L+4
	ldx #0xa0
	ldy *L+3
	jsr begin
	lda #1
	ldx #<irq_column
	ldy #>irq_column
	jsr after
	jmp hooked
h_city:	jsr bring
	lda *L+3
	ldx #0xa0
	ldy *top
	jsr begin
	lda #95
	ldx #<irq_near
	ldy #>irq_near
	jsr after
	jmp hooked

h_reef:	lda *rec+6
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
	ora #>GIANTA
	sta *src+1
	ldy #16
	bne 8$
5$:	lda #0x23		; and its colours
	sta 0x2006
	lda #0xd0
	sta 0x2006
	lda #0
	sta *src
	lda #>(GIANTA+0x200)
	sta *src+1
	ldy #32
8$:	sty *tmp
	SELECT 6
	lda #GIANTB
	sta 0x8001
	ldy #0
4$:	lda [*src],y
	sta 0x2007
	iny
	cpy *tmp
	bne 4$
3$:	lda *farx+1
	ldx #0xa0
	ldy #0
	jsr begin
	lda #1
	ldx #<irq_far
	ldy #>irq_far
	jsr after
	jmp hooked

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
	lda *sel
	sta 0x8000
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
	lda *sel
	sta 0x8000
	pla
	tax
	pla
	rti


; ---- the lake. Lines 16-63: the name, odd lines from one side and even from the other
	.macro GO x, c
	ldx *c
	lda *x
	stx 0x2000
	sta 0x2005
	sta 0x2005
	.endm
	.macro N3
	bit *0
	.endm
	.macro WATER x, c
	lda [*L],y
	clc
	adc *x
	tax
	lda *c
	adc #0
	sta 0x2000
	stx 0x2005
	stx 0x2005
	iny
	.endm
	.macro ENTER
	sta 0xe000
	pha
	txa
	pha
	tya
	pha
	bit 0x2002
	.endm
	.bndry 256
irq_name:
	ENTER
	REST 9
	lda #8
	sta *lines
1$:	GO L+2,L+3
	REST 18
	nop
	N3
	GO L+4,L+5
	REST 18
	nop
	N3
	GO L+2,L+3
	REST 18
	nop
	nop
	GO L+4,L+5
	REST 18
	nop
	N3
	GO L+2,L+3
	REST 18
	nop
	N3
	GO L+4,L+5
	dec *lines
	beq 2$
	REST 16
	nop
	nop
	jmp 1$
2$:	REST 16
	nop
	nop
	nop
	N3
	lda #0
	ldx #0xa0
	stx 0x2000
	sta 0x2005
	sta 0x2005
	ldy #40
	jsr banks
	lda *sel
	sta 0x8000
	lda #45
	ldx #<irq_water
	ldy #>irq_water
	jsr after
	jmp out

; lines 112-239: the water; from 160 on it holds the name upside down
	.bndry 256
irq_water:
	ENTER
	REST 8
	ldy #8
	sty *lines
	ldy #0
1$:	WATER L+10,L+11
	REST 16
	nop
	WATER L+10,L+11
	REST 16
	nop
	WATER L+10,L+11
	REST 15
	nop
	nop
	nop
	WATER L+10,L+11
	REST 16
	nop
	WATER L+10,L+11
	REST 16
	nop
	WATER L+10,L+11
	dec *lines
	beq 2$
	REST 13
	nop
	nop
	nop
	jmp 1$
2$:	REST 13
	nop
	nop
	nop
	nop
	WATER L+8,L+9
	lda #0
	sta 0x8000
	lda *low
	sta 0x8001
	lda #1
	sta 0x8000
	lda *low
	ora #2
	sta 0x8001
	lda #12			; and out before the next NMI
	sta *lines
	REST 8
	N3
	jmp 3$			; what fills the page is not code
	.bndry 256
3$:	WATER L+6,L+7
	REST 16
	nop
	WATER L+8,L+9
	REST 16
	nop
	WATER L+6,L+7
	REST 15
	nop
	nop
	nop
	WATER L+8,L+9
	REST 16
	nop
	WATER L+6,L+7
	REST 16
	nop
	WATER L+8,L+9
	dec *lines
	beq 4$
	REST 13
	nop
	nop
	nop
	jmp 3$
4$:	lda *sel
	sta 0x8000
	jmp out

; ---- the throat: every four lines, a step to the side or the next bank
irq_throat:
	ENTER
	sta 0xe001
	inc *slice
	ldy *slice
	lda rowbank,y
	bne 1$
	lda [*L],y
	sta *tx
	lsr a
	lsr a
	lsr a
	ora rowlo,y
	tax
	lda #0
	sta 0x2006
	lda rowy,y
	sta 0x2005
	ldy #3
2$:	dey
	bne 2$
	lda *tx
	sta 0x2005
	stx 0x2006
	jmp out
1$:	clc
	adc *L+2
	tay
	ora #2
	ldx #0
	stx 0x8000
	tax
	lda #5
3$:	sec
	sbc #1
	bne 3$
	sty 0x8001
	lda #1
	sta 0x8000
	stx 0x8001
	lda *sel
	sta 0x8000
	jmp out

; ---- the columns: every two lines, the line of another angle
irq_column:
	ENTER
	sta 0xe001
	inc *slice
	ldy *slice
	cpy #119		; the last: none may be half done when the NMI comes
	bcc 1$
	sta 0xe000
1$:	lda [*L],y
	clc
	adc *L+2
	and #127
	sta *ty
	and #0xf8
	asl a
	asl a
	ora *L+5
	tax
	lda *L+6
	sta 0x2006
	lda *ty
	sta 0x2005
	ldy #3
2$:	dey
	bne 2$
	lda *L+4
	sta 0x2005
	stx 0x2006
	jmp out

; ---- the city: line 96, the houses; line 144, the street
	.bndry 256
irq_near:
	ENTER
	REST 10
	lda *L+4
	sta 0x2005
	sta 0x2005
	ldy #68
	jsr banks
	lda *sel
	sta 0x8000
	lda #46
	ldx #<irq_street
	ldy #>irq_street
	jsr after
	jmp out

	.macro STREET ?a, ?b
	lda streetz,y
	clc
	adc *L+2
	and #64
	beq a
	lda streetw,y
	jmp b
a:	nop
	nop
	nop
b:	clc
	adc [*L],y
	sta 0x2005
	sta 0x2005
	iny
	.endm
	.macro PART bank, ?l
	STREET
	lda #0
	sta 0x8000
	lda #bank
	sta 0x8001
	lda #1
	sta 0x8000
	lda #bank+2
	sta 0x8001
	lda #10
	sta *lines
	REST 8
	N3
	nop
	nop
l:	STREET
	REST 14
	nop
	nop
	nop
	STREET
	REST 14
	nop
	nop
	nop
	STREET
	REST 13
	nop
	dec *lines
	bne l
	.endm
	.macro LINE to
	STREET
	REST 14
	N3
	jmp to
	.endm
	.bndry 256
irq_street:
	ENTER
	REST 7
	nop
	nop
	ldy #0
	PART 72
	LINE street2
	.bndry 256
street2:
	PART 76
	LINE street3
	.bndry 256
street3:
	PART 80
	lda *sel
	sta 0x8000
	jmp out

; ---- the record of this frame: sixteen bytes, 512 of them a bank
fetch:	SELECT 6
	lda *frame+1
	lsr a
	clc
	adc #STORYB
	sta 0x8001
	lda #0
	sta *tmp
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
	rts

; ---- what the next picture needs
think:	lda #0			; colours
	sta *palp+1
	lda *rec+5
	sta *palnew
	ldx #5
1$:	asl a
	rol *palp+1
	dex
	bne 1$
	clc
	adc #<sets
	sta *palp
	lda *palp+1
	adc #>sets
	sta *palp+1
	ldx *scene
	lda t_hi,x
	pha
	lda t_lo,x
	pha
	rts			; to the scene's own part
t_lo:	.db 0,<(t_lake-1),<(t_reef-1),<(t_throat-1),<(t_column-1),<(t_city-1),<(t_lake-1)
t_hi:	.db 0,>(t_lake-1),>(t_reef-1),>(t_throat-1),>(t_column-1),>(t_city-1),>(t_lake-1)

; a table of 128 bytes a step: A is the step
table:	lsr a
	ora #0x80
	sta *new+1
	lda #0
	ror a
	sta *new
	rts

t_lake:	lda *rec+6
	jsr table
	lda *rec+3
	sta *new+2
	sec
	sbc #6
	sta *new+6
	lda *rec+4
	and #1
	ora #0xa0
	sta *new+3
	sbc #0
	sta *new+7
	lda #0
	sec
	sbc *rec+3
	sta *new+4
	lda #0
	sbc *rec+4
	and #1
	ora #0xa0
	sta *new+5
	lda *new+4
	sec
	sbc #6
	sta *new+8
	lda *new+5
	sbc #0
	sta *new+9
	lda #250
	sta *new+10
	lda #0xa1
	sta *new+11
	; bit 5 must stay set when one is taken from 0xa0
	ldx #9
	jsr 1$
	ldx #7
1$:	lda *new,x
	and #1
	ora #0xa0
	sta *new,x
	jmp figs_or_rts
figs_or_rts:
	cpx #9
	beq 2$
	jmp figs
2$:	rts

t_throat:
	lda *rec+3
	and #63
	lsr a
	lsr a
	ora #0x80
	sta *new+1
	lda *rec+3
	and #3
	lsr a
	ror a
	ror a
	sta *new
	lda *rec+4		; 20 banks a picture
	asl a
	asl a
	sta *tmp
	asl a
	asl a
	clc
	adc *tmp
	adc *top
	sta *new+2
	jmp figs

t_column:
	lda *rec+3
	and #63
	jsr table
	lda *rec+4
	sta *new+2
	lda *rec+6
	sta *new+4
	lsr a
	lsr a
	lsr a
	sta *new+5
	lda *rec+7
	asl a
	asl a
	sta *tmp
	clc
	adc *top
	sta *new+3
	lda *tmp		; the screen before the one that holds it
	eor #4
	sta *new+6
	jmp figs

t_city:	lda *rec+3
	and #63
	jsr table
	lda *rec+4
	sta *new+2
	lda *rec+6
	sta *new+3
	lda *rec+7
	sta *new+4
	jmp figs

t_reef:	lda *rec+3		; the middle band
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

figs:	lda #0
	sta *oam
	lda *rec+2
	and #15
	cmp #15
	beq 5$
	asl a
	tay
	lda [*atab],y
	sta *src
	iny
	lda [*atab],y
	sta *src+1
	lda *rec+2
	and #0x20
	sta *figa
	lda *rec
	sta *figx
	lda #0
	bit *rec+2
	bpl 4$
	lda #0xff
4$:	sta *figx+1
	lda *rec+1
	sta *figy
	jsr figure
5$:	lda #0
	sta *figa
	ldx #8
	jsr extra
	ldx #11
	jsr extra
	lda *rec+14
	cmp #255
	beq 6$
	lda #7
	sta *i
7$:	jsr bubble
	dec *i
	bpl 7$
6$:	ldx *oam
	lda #0xf8
8$:	sta OAMP,x
	inx
	inx
	inx
	inx
	bne 8$
	jsr tick
	lda #0
	sta *busy
	rts

extra:	lda *rec+2,x
	cmp #255
	beq 1$
	asl a
	tay
	lda kinds,y
	sta *src
	lda kinds+1,y
	sta *src+1
	lda *rec,x
	sta *figx
	lda *rec+1,x
	sta *figy
	lda #0
	sta *figx+1
	jmp figure
1$:	rts

; the song: how many, then register and value
tick:	lda *sel
	pha
	SELECT 7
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
11$:	pla
	sta *sel
	sta 0x8000
	inc *frame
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
byte:	lda *tuneb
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
1$:	lda *rec+14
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
	tay
	lda [*btab],y
	sta *src
	iny
	lda [*btab],y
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
