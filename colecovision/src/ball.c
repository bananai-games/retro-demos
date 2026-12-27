/* A ball of checks that turns and bounces. Its sixteen turns are in the
   cartridge; the place, the bounce, the floor and the shadow are worked out here. */
#include "engine.h"
static u16 x8; static int vx; static u8 set; static u8 oldc[2], oldr[2], run;
static const u8 *g_src; static u8 g_len;
/* g_len bytes, 32 T each. */
static void strip(void) __naked {
__asm
	ld hl, (_g_src)
	ld a, (_g_len)
	ld b, a
	ld c, #0xBE
1$:	outi
	nop
	jr nz, 1$
	ld (_g_src), hl
	ret
__endasm; }
/* Where a cell of the ball lives: a third's tiles go down a column of eight rows. */
static u8 tile(u8 col, u8 row, u8 s) {
	if (row < 16) return (s ? 88 : 0) + (col << 3) + (row & 7);
	return 160 + (s ? 44 : 0) + (col << 2) + (row & 3);
}
static void draw(u8 col, u8 y) {
	u8 c, r0 = y >> 3, r; const u8 *src;
	src = ball_frames + (u16)((u8)(x8 >> 4) & 15) * 976 + 8 - (y & 7);
	for (c = 0; c < 11; c++, src += 88) {
		u8 left = 11; r = r0; g_src = src;
		while (left) {
			u8 lim = r < 8 ? 8 : r < 16 ? 16 : 20, n = lim - r; if (n > left) n = left;
			if (r >= 20) break;
			at(((u16)(r >> 3) << 11) + ((u16)tile(c, r, set) << 3)); g_len = n << 3; strip();
			r += n; left -= n;
		}
		if (c & 1) poll();
	}
	/* the names: nothing where it was two frames ago, then where it is */
	{ u8 oc = oldc[page], or = oldr[page], i;
	for (i = 0; i < 11; i++) { r = or + i; if (r < 20) { at(base + ((u16)r << 5) + oc); if (r < 19) { for (c = 0; c < 11; c++) VD = 255; } else { u8 t = oc; for (c = 0; c < 11; c++) VD = t++; } } }
	poll(); oldc[page] = col; oldr[page] = r0;
	for (i = 0; i < 11; i++) { r = r0 + i; if (r < 20) { u8 t = tile(0, r, set), st = r < 16 ? 8 : 4; at(base + ((u16)r << 5) + col); for (c = 0; c < 11; c++) { VD = t; t += st; } } } }
}
static u16 l_at; static u8 l_c;
static void line(void) __naked {
__asm
	ld de, (_l_at)
	ld a, (_l_c)
	ld l, a
	ld bc, #0x20BF
1$:	out (c), e
	out (c), d
	ld a, l
	out (0xBE), a
	ld a, e
	add a, #8
	ld e, a
	djnz 1$
	ret
__endasm; }
static void lines(u8 z) {                /* the floor runs: a line at a time, its colours change places */
	u8 i;
	for (i = 0; i < 40; i++) {
		u8 c = (u8)(floor_z[i] + z) & 32 ? 0xD1 : 0x1D; if (i < 6) c = c == 0xD1 ? 0x41 : 0x14; else if (i < 14) c = c == 0xD1 ? 0x51 : 0x15;
		if (((u8 *)work)[i] == c) continue; work[i] = c;
		l_at = 0x7000 + ((u16)(i >> 3) << 8) + (i & 7); l_c = c; line();
		if (!(i & 3)) poll();
	}
}
void ball(void) {
	u8 i, y, z = 0, sh; u16 t, left; int h, v; u8 *s;
	static const u8 rows[20] = { 7,7,7,7,7,7,5,5,5,13,13,13,9,9,9,9,11,11,11,11 };
	screen_off(); bank(2); at(0); fill(0, 0x1800); at(0x2000); fill(0x11, 0x1800);
	for (set = 0; set < 2; set++) for (y = 0; y < 20; y++) for (i = 0; i < 11; i++) { at(0x2000 + ((u16)(y >> 3) << 11) + ((u16)tile(i, y, set) << 3)); fill(rows[y] << 4 | 1, 8); }
	load(0x1000, floor_pat, sizeof floor_pat); letters(0, 200, 0xF1);
	for (page = 0; page < 2; page++) { base = page ? 0x1C00 : 0x1800; at(base); fill(255, 19 * 32); for (i = 0; i < 160; i++) VD = i; oldr[page] = 0; oldc[page] = 0; }
	for (i = 0; i < 40; i++) work[i] = 0;
	page = 1; base = 0x1C00; reg(2, 6); set = 0; x8 = 20 << 4; vx = 22; h = 0; v = 0; z = 0; lines(0);
	s = spr; for (i = 0; i < 4; i++) { s[2] = (32 + i) << 2; s[3] = 1; s += 4; }
	s[2] = 20 << 2; s[3] = 8; s[6] = 21 << 2; s[7] = 9; s[10] = 22 << 2; s[11] = 15; s += 12;
	for (i = 0; i < 16; i++) { u16 r = rnd(); s[0] = 8 + i * 8; s[1] = r; s[2] = 27 << 2; s[3] = i & 1 ? 14 : i & 2 ? 7 : 5; s += 4; }
	*s = 208;
	screen_on();
	for (;;) {
		left = end - clock; if (left > 60000 || left < 4) break;
		t = clock - start;
		/* the bounce: a beat and a half up and down, on the music */
		{ u8 p = (u8)((t & 63) << 2); int q = (int)p - 128; y = 79 - (u8)((16384 - q * q) >> 8); }
		x8 += vx; if (x8 > 164 << 4) { x8 = 164 << 4; vx = -vx; } if (x8 < 6 << 4) { x8 = 6 << 4; vx = -vx; }
		i = x8 >> 4; draw(i >> 3, y);
		lines(z += 5);
		poll(); sh = i + 10; s = spr; for (; s < spr + 16; s += 4) { s[0] = 158; s[1] = sh; sh += 16; }
		{ u8 hop = (t & 63) < 24 ? 0 : (t & 63) - 24; hop = hop > 20 ? 40 - hop : hop; if (hop > 60) hop = 0; hop = y - 14 - (hop >> 2);
		for (; s < spr + 28; s += 4) { s[0] = hop; s[1] = i + 32; } }
		for (i = 0; i < 16; i++) { s[1] -= 1 + (i & 3); s += 4; }
		if (t > 256 && t < 1300) text(1, 3, "STILL IN THE SAME KILOBYTE", 200, 255);
		else if (t > 1300) { at(base + 35); fill(255, 26); }
		flip(); set ^= 1;
	}
	screen_off();
}
