	.module lib
; What the compiler calls for. Ours, because the library's keeps its arguments in an area
; (OSEG) the linker puts over everybody else's variables.
	.globl ___memcpy, ___memcpy_PARM_2, ___memcpy_PARM_3, __muluchar, __mulint, __mulint_PARM_2, __moduchar, __divuchar, __mulschar
	.area ZP_lib (PAG)
___memcpy_PARM_2::	.ds 2
___memcpy_PARM_3::	.ds 2
__mulint_PARM_2::	.ds 2
dst:	.ds 2
t0:	.ds 1
t1:	.ds 1
t2:	.ds 1
t3:	.ds 1
	.area CODE
; 1 to 128 bytes.
___memcpy::
	sta *dst
	stx *dst+1
	ldy *___memcpy_PARM_3
	dey
1$:	lda [*___memcpy_PARM_2],y
	sta [*dst],y
	dey
	bpl 1$
	lda *dst
	ldx *dst+1
	rts
; A times X. Nearly always the place of a bubble (18 bytes) or of an enemy (19).
__mulschar::				; nobody here has less than nothing
__muluchar::
	cpx #18
	beq 4$
	cpx #19
	beq 5$
6$:	sta *t0
	stx *t1
	lda #0
	ldy #8
	lsr *t1
1$:	bcc 2$
	clc
	adc *t0
2$:	ror a
	ror *t1
	dey
	bne 1$
	tax
	lda *t1
	rts
4$:	cmp #10
	bcs 6$
	tay
	lda by18,y
	ldx #0
	rts
5$:	cmp #10
	bcs 6$
	tay
	lda by19,y
	ldx #0
	rts
; A by X, both small: the quotient.
__divuchar::
	stx *t0
	ldx #0xff
	sec
1$:	inx
	sbc *t0
	bcs 1$
	txa
	ldx #0
	rts
by18:	.db 0, 18, 36, 54, 72, 90, 108, 126, 144, 162
by19:	.db 0, 19, 38, 57, 76, 95, 114, 133, 152, 171
; AX times PARM_2, 16 bits.
__mulint::
	sta *t0
	stx *t1
	lda #0
	sta *t2
	sta *t3
	ldx #16
1$:	lsr *t1
	ror *t0
	bcc 2$
	clc
	lda *t2
	adc *__mulint_PARM_2
	sta *t2
	lda *t3
	adc *__mulint_PARM_2+1
	sta *t3
2$:	asl *__mulint_PARM_2
	rol *__mulint_PARM_2+1
	dex
	bne 1$
	lda *t2
	ldx *t3
	rts
; A modulo X.
__moduchar::
	stx *t0
	sec
1$:	sbc *t0
	bcs 1$
	adc *t0
	ldx #0
	rts
	.area ZP (PAG)
REGTEMP::
___SDCC_m6502_ret0::	.ds 1
___SDCC_m6502_ret1::	.ds 1
___SDCC_m6502_ret2::	.ds 1
___SDCC_m6502_ret3::	.ds 1
___SDCC_m6502_ret4::	.ds 1
___SDCC_m6502_ret5::	.ds 1
DPTR::
___SDCC_m6502_ret6::	.ds 1
___SDCC_m6502_ret7::	.ds 1
