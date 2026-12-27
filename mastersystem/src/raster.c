/* What happens while the picture is drawn: a line at a time, until the last. */
#include "engine.h"
u8 rd_first, rd_pos; const u8 *rd_z; const u8 *rd_sky; const u8 *rd_cv; u8 rd_far;
/* Every line: how far it slides, and two colours (0 and 1). */
void raster2(void) __naked {
__asm
	push bc
	push de
	ld a, #0x26
	out (0xBF), a
	ld a, #0x80
	out (0xBF), a
	ld hl, (_r_col)
	ld de, #4
	add hl, de
	ld de, (_r_hs)
	inc de
	inc de
	ld bc, #0x02BE
1$:	ld a, (de)
	inc de
	out (0xBF), a
	ld a, #0x88
	out (0xBF), a
	xor a
	out (0xBF), a
	ld a, #0xC0
	out (0xBF), a
2$:	in a, (0x7E)
	cp a, b
	jr c, 2$
	ld a, b
	outi
	outi
	inc a
	ld b, a
	cp a, #192
	jr nz, 1$
	pop de
	pop bc
	pop hl
	pop af
	ei
	reti
__endasm; }
/* Every line: how far it slides. */
void raster1(void) __naked {
__asm
	push de
	ld a, #0x26
	out (0xBF), a
	ld a, #0x80
	out (0xBF), a
	ld de, (_r_hs)
	inc de
	inc de
	push bc
	ld b, #2
1$:	ld a, (de)
	inc de
	out (0xBF), a
	ld a, #0x88
	out (0xBF), a
2$:	in a, (0x7E)
	cp a, b
	jr c, 2$
	inc b
	ld a, b
	cp a, #192
	jr nz, 1$
	pop bc
	pop de
	pop hl
	pop af
	ei
	reti
__endasm; }
/* The road: a colour a line down to the horizon, then the slide of every line and,
   every second one, the four colours of the ground, light or dark by distance. */
void raster_road(void) __naked {
__asm
	push bc
	push de
	ld a, #0x26
	out (0xBF), a
	ld a, #0x80
	out (0xBF), a
	ld hl, (_rd_sky)
	inc hl
	inc hl
	ld bc, #0x02BE
1$:	ld a, (_rd_far)
	out (0xBF), a
	ld a, #0x88
	out (0xBF), a
	xor a
	out (0xBF), a
	ld a, #0xC0
	out (0xBF), a
2$:	in a, (0x7E)
	cp a, b
	jr c, 2$
	ld a, b
	outi
	inc a
	ld b, a
	ld a, (_rd_first)
	cp a, b
	jr nz, 1$
	ld hl, (_rd_z)
	ld de, (_rd_cv)
	exx
	push bc
	push hl
	ld hl, #_rd_set
	ld c, #0xBE
	exx
	ld a, (_rd_pos)
	ld c, a
3$:	ld a, (de)
	inc de
	out (0xBF), a
	ld a, #0x88
	out (0xBF), a
	ld a, #1
	out (0xBF), a
	ld a, #0xC0
	out (0xBF), a
	ld a, (hl)
	inc hl
	inc hl
	add a, c
	and a, #0x10
	or a, #0xC0
	exx
	ld l, a
	exx
4$:	in a, (0x7E)
	cp a, b
	jr c, 4$
	exx
	outi
	outi
	outi
	outi
	exx
	inc b
	ld a, (de)
	inc de
	out (0xBF), a
	ld a, #0x88
	out (0xBF), a
5$:	in a, (0x7E)
	cp a, b
	jr c, 5$
	inc b
	ld a, b
	cp a, #192
	jr c, 3$
	exx
	pop hl
	pop bc
	exx
	pop de
	pop bc
	pop hl
	pop af
	ei
	reti
__endasm; }
/* Every eighth line one colour, and the processor is free in between. The first
   interrupt only sets the pace, so that the bands can move by two lines. */
u8 r8_first;
void raster8(void) __naked {
__asm
	ld a, (_r8_first)
	or a, a
	jr z, 1$
	xor a
	ld (_r8_first), a
	ld a, #7
	out (0xBF), a
	ld a, #0x8A
	out (0xBF), a
	jr 2$
1$:	xor a
	out (0xBF), a
	ld a, #0xC0
	out (0xBF), a
	ld hl, (_r_col)
	ld a, (hl)
	inc hl
	ld (_r_col), hl
	out (0xBE), a
2$:	pop hl
	pop af
	ei
	reti
__endasm; }
