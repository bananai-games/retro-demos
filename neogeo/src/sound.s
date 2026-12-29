; The sound's own processor: at every word from the 68000 it writes to the chip what
; the song has for that picture. The song is in banks of 16 KB from 0x8000 of its ROM.
	.module sound
	.area _HEADER (ABS)
	.org 0
	di
	jp start
	.org 0x38
	ei
	reti
	.org 0x66
	push af
	in a,(0x00)
	cp #0x10
	jr z,next
	cp #0x11
	jr z,again
	cp #0x03		; the console asks for a fresh start
	jr z,again
	cp #0x01
	jr z,hush
	jr done
again:	ld a,#1
	ld (0xf801),a
next:	ld a,(0xf800)
	inc a
	ld (0xf800),a
	jr done
hush:	xor a
	ld (0xf800),a
done:	out (0x00),a
	ld a,#0xc3
	out (0x0c),a
	pop af
	retn
	.org 0x100
start:	ld sp,#0xfffc
	im 1
	xor a
	ld (0xf800),a
	inc a
	ld (0xf801),a
	out (0x08),a
loop:	ld a,(0xf800)
	or a
	jr z,loop
	ld a,(0xf801)
	or a
	jr z,play
	xor a
	ld (0xf801),a
	inc a
	ld (0xf800),a
	ld hl,#0x8000
	ld a,#2
	ld (0xf802),a
	call bank
play:	ld a,(hl)
	inc a
	jr nz,here
	ld hl,#0x8000
	ld a,(0xf802)
	inc a
	ld (0xf802),a
	call bank
here:	ld c,#0x04
	call port
	ld c,#0x06
	call port
	bit 6,h
	jr z,same
	ld hl,#0x8000
	ld a,(0xf802)
	inc a
	ld (0xf802),a
	call bank
same:	di
	ld a,(0xf800)
	or a
	jr z,none
	dec a
	ld (0xf800),a
none:	jr loop
bank:	ld b,a
	ld c,#0x0b
	in a,(c)
	ret
port:	ld a,(hl)
	inc hl
	or a
	ret z
	ld b,a
each:	in a,(0x04)
	rlca
	jr c,each
	ld a,(hl)
	inc hl
	out (c),a
	inc c
	nop
	nop
	nop
	ld a,(hl)
	inc hl
	out (c),a
	dec c
	djnz each
	ret
