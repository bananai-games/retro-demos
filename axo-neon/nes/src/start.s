	.module start
; The cartridge's own part: how it wakes, the beam's interrupt, the two pads.
	.globl _main, _queue, _queue_n, _oam, _beam, _chr_rock, _chr_plant, _mask, _bank_now, _pads, _pad_read, _palette, _palette_due
	.globl _bank_a, _load, _load_PARM_2, _load_PARM_3
	.area ZP (PAG)
	.area ZP_main (PAG)
	.area ZP_show (PAG)
	.area ZP_sound (PAG)
	.area ZP_game (PAG)
	.area ZP_lib (PAG)
	.area ZP_start (PAG)
_beam::	.ds 1			; set at each picture
_mask::	.ds 1			; what register 2001 gets
_chr_rock::	.ds 1
_chr_plant::	.ds 1
_bank_now::	.ds 1		; what is at A000
sel:	.ds 1			; what the mapper was told last: the interrupt says it again
_queue_n::	.ds 1		; bytes waiting, 0 none
_palette_due::	.ds 1
_fig_x::	.ds 1			; a figure to be shown: the middle, the top, which one, its colours
_fig_y::	.ds 1
_fig_n::	.ds 1
_fig_a::	.ds 1
_fig_at::	.ds 1			; the place of the next half
_pads::	.ds 2
_load_PARM_2::	.ds 2
_load_PARM_3::	.ds 1
from:	.ds 2
save:	.ds 1
_giant_due::	.ds 1		; the giant has moved by a tile: its window goes to the screen whole
base:	.ds 1
	.area OSEG_main (PAG, OVR)	; build.sh gives these four their places: the linker would not
	.area OSEG_show (PAG, OVR)
	.area OSEG_sound (PAG, OVR)
	.area OSEG_game (PAG, OVR)
	.area BSS
_palette::	.ds 32
_giant_chr::	.ds 1
_win_row::	.ds 1			; the window: 12 tiles by 11 of the cave, that hold the giant before and after
_win_col::	.ds 1
_win_r::	.ds 1			; how far inside it the giant begins: 0 or 1 across
_win_d::	.ds 1			; and down; 128: there is no giant
win_hi:	.ds 11
win_lo:	.ds 11
win:	.ds 132
rows_left:	.ds 1
_cells::	.ds 1024		; a cave with a giant, without the giant; a little more than its 27 rows
	.area QUEUE (ABS)
	.org 0x0200
_oam::	.ds 256
_queue::	.ds 128		; place high, low, how many, the bytes...; 0 at the end
	.area HOME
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
1$:	bit 0x2002
	bpl 1$
	txa
2$:	sta *0,x
	sta 0x0300,x
	sta 0x0400,x
	sta 0x0500,x
	sta 0x0600,x
	sta 0x0700,x
	inx
	bne 2$
	lda #0x80		; the memory of the cartridge, on
	sta 0xa001
	lda #0x60
	sta *from+1
	ldy #0
	ldx #0x20
	tya
3$:	sta [*from],y
	iny
	bne 3$
	inc *from+1
	dex
	bne 3$
	lda #0xff
4$:	sta _oam,x
	inx
	bne 4$
	lda #0			; pictures side by side as they are for caves
	sta 0xa000		; no scrolling: either will do
	lda #6
	sta 0x8000
	lda #0
	sta 0x8001
5$:	bit 0x2002
	bpl 5$
	ldx #5			; the figures: banks 2 to 5, a kilobyte each
6$:	stx 0x8000
	lda figs-2,x
	sta 0x8001
	dex
	cpx #1
	bne 6$
	lda #0x0f
	sta 0x4015
	lda #1
	jsr _bank_a
	jsr _main
7$:	jmp 7$
figs:	.db FIGS, FIGS+1, FIGS+2, FIGS+3
; The bank at A000: the rules' second half is 1.
_bank_a::
	sta *_bank_now
	ldx #7
	stx *sel
	stx 0x8000
	sta 0x8001
	rts
; The picture's interrupt.
nmi:	pha
	txa
	pha
	tya
	pha
	lda 0x2002
	lda #0
	sta 0x2003
	lda #2
	sta 0x4014
	lda *_giant_due
	beq 7$
	jsr giant_out
	jmp 5$
7$:	lda *_palette_due
	beq 1$
	ldx #0x3f
	stx 0x2006
	ldx #0
	stx 0x2006
	stx *_palette_due
2$:	lda _palette,x
	sta 0x2007
	inx
	cpx #32
	bne 2$
1$:	lda *_queue_n
	beq 5$
	ldx #0
3$:	lda _queue,x
	beq 4$
	sta 0x2006
	lda _queue+1,x
	sta 0x2006
	ldy _queue+2,x
	inx
	inx
	inx
6$:	lda _queue,x
	sta 0x2007
	inx
	dey
	bne 6$
	beq 3$			; always
4$:	stx *_queue_n
	lda #0
	sta *_queue_n
5$:	ldx #0
	stx 0x8000
	lda *_chr_rock
	sta 0x8001
	inx
	stx 0x8000
	lda *_chr_plant
	sta 0x8001
	lda *sel
	sta 0x8000
	lda #0
	sta 0x2005
	sta 0x2005
	lda #0xa0		; figures of 8 by 16
	sta 0x2000
	lda *_mask
	sta 0x2001
	inc *_beam
	pla
	tay
	pla
	tax
	pla
	rti
irq:	rti
; 132 tiles in one blank: nothing else has room beside them.
giant_out:
	lda _giant_chr
	sta *_chr_plant
	ldx #0
	stx *_giant_due
	ldy #0
1$:	lda win_hi,y
	sta 0x2006
	lda win_lo,y
	sta 0x2006
	lda win+0,x
	sta 0x2007
	lda win+1,x
	sta 0x2007
	lda win+2,x
	sta 0x2007
	lda win+3,x
	sta 0x2007
	lda win+4,x
	sta 0x2007
	lda win+5,x
	sta 0x2007
	lda win+6,x
	sta 0x2007
	lda win+7,x
	sta 0x2007
	lda win+8,x
	sta 0x2007
	lda win+9,x
	sta 0x2007
	lda win+10,x
	sta 0x2007
	lda win+11,x
	sta 0x2007
	txa
	clc
	adc #12
	tax
	iny
	cpy #11
	bne 1$
	rts
; The window made: rock and words are before the giant, which is before nothing.
_compose::
	lda _win_row
	sta *from+1
	lda #0			; 32 times the row
	lsr *from+1
	ror a
	lsr *from+1
	ror a
	lsr *from+1
	ror a
	clc
	adc _win_col
	sta *from
	tay				; the screen has three rows more, 96 tiles
	clc
	adc #96
	sta win_lo
	lda *from+1
	adc #0x20
	sta win_hi
	ldx #0
1$:	lda win_lo,x
	clc
	adc #32
	sta win_lo+1,x
	lda win_hi,x
	adc #0
	sta win_hi+1,x
	inx
	cpx #10
	bne 1$
	tya
	clc
	adc #<_cells
	sta *from
	lda *from+1
	adc #>_cells
	sta *from+1
	lda #11
	sta rows_left
	lda #128			; the number of the giant's first tile, less where it begins
	sec
	sbc _win_r
	sta *base
	ldx #0
2$:	ldy #0
	lda #11			; which of the giant's rows
	sec
	sbc rows_left
	sec
	sbc _win_d
	cmp #10
	bcs 6$
3$:	lda [*from],y
	bne 4$
	tya
	clc
	adc *base
4$:	sta win,x
	inx
	iny
	cpy #12
	bne 3$
	ldy _win_r			; twelve across and the giant has eleven: one is not its own
	beq 5$
	ldy #0
	lda [*from],y
	sta win-12,x
	jmp 8$
5$:	ldy #11
	lda [*from],y
	sta win-1,x
8$:	lda *base
	clc
	adc #11
	sta *base
	bne 9$
6$:	lda [*from],y
	sta win,x
	inx
	iny
	cpy #12
	bne 6$
9$:	lda *from
	clc
	adc #32
	sta *from
	bcc 7$
	inc *from+1
7$:	dec rows_left
	bne 2$
	rts
; Both pads: a bit each, A first, in the highest.
_pad_read::
	lda #1
	sta 0x4016
	lsr a
	sta 0x4016
	ldx #8
1$:	lda 0x4016
	and #3
	cmp #1
	rol *_pads
	lda 0x4017
	and #3
	cmp #1
	rol *_pads+1
	dex
	bne 1$
	rts
; _load(from, pages of 256): straight to the picture's memory, with the picture off.
_load::
	sta *from
	stx *from+1
	ldx *_load_PARM_2
	ldy #0
1$:	lda [*from],y
	sta 0x2007
	iny
	bne 1$
	inc *from+1
	dex
	bne 1$
	rts
; Nobody is seen.
_hide::
	ldx #0
	lda #0xff
1$:	sta _oam,x
	sta _oam+64,x
	sta _oam+128,x
	sta _oam+192,x
	inx
	inx
	inx
	inx
	cpx #64
	bne 1$
	rts
; A figure in two halves of 8 by 16. After the last place comes the fifth: the first four are the axolotls'.
_figure::
	lda *_fig_y
	cmp #197
	bcs 9$
	adc #15				; three rows of words above, and the eye's nine
	ldx *_fig_at
	sta _oam,x
	sta *_fig_y
	lda *_fig_n
	asl a
	asl a
	ora #1
	bit *_fig_a
	bvc 1$
	ora #2
1$:	sta _oam+1,x
	eor #2
	sta *_fig_n
	lda *_fig_a
	sta _oam+2,x
	lda *_fig_x
	sec
	sbc #8
	sta _oam+3,x
	txa
	clc
	adc #4
	bne 2$
	lda #16
2$:	tax
	lda *_fig_y
	sta _oam,x
	lda *_fig_n
	sta _oam+1,x
	lda *_fig_a
	sta _oam+2,x
	lda *_fig_x
	sta _oam+3,x
	txa
	clc
	adc #4
	bne 3$
	lda #16
3$:	sta *_fig_at
9$:	rts
	.area VECT (ABS)
	.org 0xfffa
	.dw nmi
	.dw reset
	.dw irq
