;	Made by gen/live.py
	.module voxel
	.globl _v_x, _v_xo, _v_fb, _v_rows, _column
	.area _BANK3
_column::	push ix
	.db 0xDD, 0x2E, 48		; ld ixl,48: the line reached
	ld hl, (_v_fb)
	ld de, #23
	add hl, de
	ex de, hl
	exx
	ld de, (_v_xo)
	ld a, (_v_x)
	ld c, a
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+0)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE0
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 10$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #0
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
10$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+2)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE1
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 11$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #8
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
11$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+4)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE2
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 12$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #16
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
12$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+6)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE3
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 13$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #24
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
13$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+8)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE4
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 14$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #32
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
14$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+10)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE5
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 15$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #40
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
15$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+12)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE6
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 16$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #48
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
16$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+14)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE7
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 17$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #56
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
17$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+16)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE8
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 18$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #64
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
18$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+18)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xE9
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 19$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #72
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
19$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+20)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xEA
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 20$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #80
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
20$:
	ld a, (de)
	inc de
	add a, c
	and #63
	ld hl, (_v_rows+22)
	or l
	ld l, a
	ld a, (hl)
	ld b, a
	ld l, a
	ld h, #0xEB
	ld a, (hl)
	.db 0xDD, 0xBD		; cp ixl
	jr nc, 21$
	.db 0xDD, 0x67		; ld ixh,a
	ld a, b
	and #7
	or #88
	ld l, a
	ld h, #0xEC
	ld a, (hl)
	call run
21$:
	pop ix
	ret
;	from the line reached up to ixh, with the level twice in a
run:	exx
	ld c, a
	.db 0xDD, 0x7D		; ld a,ixl
	.db 0xDD, 0x94		; sub ixh
	ld b, a
	.db 0xDD, 0x7D
	rrca
	jr nc, 1$
	ld a, (de)
	xor c
	and #0x0F
	xor c
	ld (de), a
	dec de
	dec b
	jr z, 4$
1$:	srl b
	jr z, 3$
	ld a, c
2$:	ld (de), a
	dec de
	djnz 2$
3$:	jr nc, 4$
	ld a, (de)
	xor c
	and #0xF0
	xor c
	ld (de), a
4$:	.db 0xDD, 0x7C		; ld a,ixh
	.db 0xDD, 0x6F		; ld ixl,a
	exx
	ret
