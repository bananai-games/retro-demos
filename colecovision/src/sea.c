/* Over the sea bed: a map of heights looked at sixteen times for each of the 32
   columns, from near to far, drawn in the module's memory. */
#include "engine.h"
u8 v_x; const u8 *v_xo; u8 *v_fb; const u8 *v_rows[16];
void column(void);
#define FB ((u8 *)0x2400)
static const u8 *g_w; static u8 *g_t;
static void water(void) __naked {          /* a column of water, the ten cells the sea bed never hides for certain */
__asm
	ld hl, (_g_w)
	ld de, (_v_fb)
	.rept 10
	ldi
	.endm
	ret
__endasm; }
static void across(void) __naked {         /* two rows of names, across the columns */
__asm
	ld hl, (_g_t)
	ld de, #32
	.rept 32
	ld a, (hl)
	add hl, de
	out (0xBE), a
	.endm
	ret
__endasm; }
void sea(void) {
	u8 i, c, z = 0, r; u16 t, left; u8 *s; int camx = 0;
	screen_off(); levels(sea_pat, sea_col); few(0, mod_font, MOD_CHARS, 1, 0xF1);
	at(0x7F8); fill(0, 8); at(0x27F8); fill(0x11, 8); reg(2, 6); page = 1; base = 0x1C00; at(0x1800); fill(0, 768);
	s = spr;
	for (i = 0; i < 3; i++) { s[2] = (20 + i) << 2; s[3] = i ? (i == 1 ? 9 : 15) : 8; s += 4; }
	for (i = 0; i < 4; i++) { s[2] = (i & 1 ? 25 : 23) << 2; s[3] = i & 1 ? 11 : 10; s[6] = (i & 1 ? 26 : 24) << 2; s[7] = i & 1 ? 8 : 15; s += 8; }
	for (i = 0; i < 9; i++) { s[0] = i * 28; s[1] = rnd(); s[2] = (16 + (i & 1)) << 2; s[3] = i & 2 ? 15 : 7; s += 4; }
	*s = 208; reg(7, 1);
	for (r = 0;; r++) {
		left = end - clock; if (left > 60000 || left < 5) break;
		t = clock - start; z = t >> 2; camx = (SIN(t >> 2) >> 2) + (SIN(t >> 1) >> 4); v_x = camx & 63;
		for (i = 0; i < DEPTHS; i++) v_rows[i] = sea_map + ((u16)((u8)(z + sea_z[i]) & 127) << 6);
		v_fb = FB; v_xo = sea_x; g_w = sea_water;
		{ u8 w = r + camx;
		for (c = 0; c < 32; c++) {
			g_w = sea_water + ((u8)(c + w) << 4 & 0xF0); water(); column(); v_fb += 32; v_xo += DEPTHS; if (!(c & 7)) poll();
		} }
		at(base);
		for (i = 0; i < 24; i++) { g_t = FB + i; across(); if (!(i & 7)) poll(); }
		if (t > 100 && t < 900) { at(base + 37); g_add = 0; g_from = (u8 *)mod_0; g_n = MOD_0_N; span(); }
		if (t > 220 && t < 900) { at(base + 99); g_add = 0; g_from = (u8 *)mod_1; g_n = MOD_1_N; span(); }
		s = spr;
		{ u8 y = 78 + (SIN(t) >> 4), x = 112 + (SIN((t >> 1) + 40) >> 2); for (i = 0; i < 3; i++) { *s++ = y; *s++ = x; s += 2; } }
		for (i = 0; i < 4; i++) {
			u8 x = (i & 1 ? 0 - (u8)(t + (i << 6)) : (u8)((t >> 1) + (i << 6))), y = 34 + i * 34 + (SIN((t << 1) + (i << 6)) >> 5);
			if (i == 1) y = 46; if (x > 246) y = 193;
			s[0] = y; s[1] = x; s[4] = y; s[5] = x; s += 8;
		}
		for (i = 0; i < 9; i++) { u8 y = s[0] - 2 - (i & 1) * 2; s[0] = y > 192 ? (y > 240 ? 190 : 193) : y; if (y > 240) { s[0] = 190; s[1] = rnd(); } s += 4; }
		flip_now(); if (!r) reg(1, 0xC3);
	}
	screen_off();
}
