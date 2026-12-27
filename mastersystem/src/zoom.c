/* A picture turned and magnified: 64x36 fat dots, each looked up where it falls.
   The program writes the program: the steps along a row are the same for every
   row, so they are put into the loop once a picture. Runs under 0x4000. */
#include "engine.h"
#include <string.h>
#define CODE ((u8 *)0xC800)
static u8 ready, shown; static volatile u16 z_up, z_low, z_to; static u8 z_du, z_dv, z_iu, z_iv;
static void in_blank(void) { if (ready) { VC = shown ? 0xFF : 0xFD; VC = 0x82; ready = 0; } }
/* One cell: four dots of the picture into the number of a tile. 31 bytes. */
static const u8 cell[31] = { 0x1A, 0,0, 0x47, 0x1A, 0,0, 0xA8, 0xE6,0xF3, 0xA8, 0xAE, 0xE6,0x3F, 0xAE, 0,0, 0xAE, 0xE6,0xCF, 0xAE, 0,0, 0xD3,0xBE, 0xAF, 0xD3,0xBE, 0,0,0 };
#define CELL 28
static void row(void) __naked {
__asm
	di
	ld hl, (_z_to)
	ld a, l
	out (0xBF), a
	ld a, h
	or a, #0x40
	out (0xBF), a
	ld hl, (_z_up)
	ld de, (_z_low)
	call 0xC800
	ei
	ret
__endasm; }
/* The steps of the row, 64 of them, into both readers of every cell. */
static void steps(void) __naked {
__asm
	.allow_undocumented
	push ix
	ld ix, #0xC800
	ld iy, (_z_du)
	ld de, (_z_iu)
	ld hl, #0x8080
	ld b, #32
1$:
	ld a, l
	add a, iyl
	ld l, a
	sbc a, a
	and a, e
	ld 15 (ix), a
	jr z, 2$
	sub a, #0x10		; for the other reader
2$:	ld 1 (ix), a
	ld a, h
	add a, iyh
	ld h, a
	sbc a, a
	and a, d
	ld 16 (ix), a
	jr z, 3$
	sub a, #0x10		; for the other reader
3$:	ld 2 (ix), a
	ld a, l
	add a, iyl
	ld l, a
	sbc a, a
	and a, e
	ld 21 (ix), a
	jr z, 4$
	sub a, #0x10		; for the other reader
4$:	ld 5 (ix), a
	ld a, h
	add a, iyh
	ld h, a
	sbc a, a
	and a, d
	ld 22 (ix), a
	jr z, 5$
	sub a, #0x10		; for the other reader
5$:	ld 6 (ix), a
	ld a, b
	ld bc, #28
	add ix, bc
	ld b, a
	djnz 1$
	pop ix
	ret
__endasm; }
#define HI(x) (((u8 *)&(x))[1])
/* From a place in the picture to its address: the column, then the row among 128. */
#define PLACE(z) ((u8 *)&(z))[0] = HI(u); ((u8 *)&(z))[1] = (HI(v) & 0x1F) + low
void turning(void) {
	static const u8 clothes[8] = { 0x21, 0x23, 0x10, 0x32, 0x12, 0x0F, 0x24, 0x33 }; u8 i, a, z, low, lit = 0, dress = 9; int s, c; u16 now, u, v, to; int du, dv;
	load(0, CHUNK_T_B, CHUNK_T, 0x2000); at(0x3000); zero(0xF00); at(0x3F00); VD = 0xD0; colours(pal_zoom, pal_zoom);
	for (i = 0; i < 32; i++) memcpy(CODE + (u16)i * CELL, cell, CELL); CODE[32 * CELL] = 0xC9;
	SLOT1 = ZOOM0_B; bank(ZOOM1_B); ready = 0; shown = 1; vsync(); show(0); hook = in_blank;
	while (LEFT > 4 && LEFT < 60000) {
		now = clock - start; a = (now >> 1) + (SIN(now) >> 1); z = 190 + (SIN((now >> 1) + 200) >> 2) + (SIN(now * 2) >> 3);
		s = ((int)SIN(a) * z) >> 7 ; c = ((int)SIN(a + 64) * z) >> 7; du = c; dv = s;           /* 8.8, under one a dot */
		if (du > 255) du = 255; if (du < -255) du = -255; if (dv > 255) dv = 255; if (dv < -255) dv = -255;
		z_du = du < 0 ? -du : du; z_dv = dv < 0 ? -dv : dv; z_iu = du < 0 ? 0x2D : 0x2C; z_iv = dv < 0 ? 0x25 : 0x24; steps();
		u = 0x1000 + (now << 4) - (du << 5) + dv * 18; v = 0x1100 + (now << 3) - (dv << 5) - du * 18;
		low = dv < 0 ? 0xA0 : 0x40; to = shown ? 0x30C0 : 0x38C0;
		for (i = 0; i < 18; i++) {
			PLACE(z_up); u -= dv; v += du; PLACE(z_low); u -= dv; v += du; z_to = to; to += 64;
			row();
		}
		shown ^= 1; ready = 1; flips++;
		i = LEFT < 16 ? LEFT >> 3 : now < 14 ? 1 : 3; a = (now / 112) & 3;
		if (i != lit || a != dress) { lit = i; dress = a; fg_[0] = fg_[16] = clothes[a << 1]; fg_[2] = clothes[(a << 1) + 1]; fade(i); }
		while (ready);
	}
	quiet(); SLOT1 = 1;
}
