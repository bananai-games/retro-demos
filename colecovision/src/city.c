/* A city in the rain. The picture is in the cartridge; the water under it is
   worked out from it, every line looked up in the lines above, so a sign that
   goes out goes out down there too. */
#include "engine.h"
#define PAT ((u8 *)0x3000)              /* lines 72 to 151, 32 bytes a line */
#define COL ((u8 *)0x4000)
#define CODE ((u8 *)0x2400)             /* the loop that writes the water, patched for every row */
#define TOP 72
static u8 lit[3], neon;
static void cell(u8 x, u8 y, u8 off) {   /* eight colours of a cell, on or off, here and in the water */
	u8 k, c, d; const u8 *q = city_col + ((((u16)y << 5) + x) << 3); u8 *m = COL + ((((u16)y << 3) - TOP) << 5) + x;
	at(0x2000 + ((((u16)y << 5) + x) << 3));
	for (k = 0; k < 8; k++) {
		c = *q++; if (off) c = city_off[c >> 4] << 4 | city_off[c & 15];
		VD = c; if (y >= TOP / 8) { *m = city_wet[c]; m += 32; }
	}
}
static void sign(u8 n, u8 off) {
	const u8 *s = city_signs + (n << 2); u8 x, y;
	if (lit[n] == off) return; lit[n] = off;
	for (y = 0; y < s[3]; y++) { for (x = 0; x < s[2]; x++) cell(s[0] + x, s[1] + y, off); poll(); }
}
static void run(void) __naked { __asm__("jp 0x2400"); }
static void water(u8 t) {
	static const u8 deep[40] = { 0,2,4,6,8,10,12,14,16,18,20,22,24,26,28,30,32,34,36,38,40,42,44,46,48,50,52,54,56,58,60,62,64,66,68,70,72,74,76,78 };
	u8 r, k, l = 0;
	for (r = 0; r < 5; r++) {
		u8 *p = CODE + 2;
		for (k = 0; k < 8; k++, l++, p += 9) {
			signed char w = SIN((l << 4) + (l << 2) - (t << 2)); u8 y; u16 a;
			w = l < 6 ? w >> 6 : l < 18 ? w >> 5 : w >> 4;
			y = 79 - deep[l] + w; if (y > 200) y = 0; else if (y > 79) y = 79;
			a = (u16)y << 5; p[1] = (0x3000 + a) >> 8; p[3] = (u8)a;
		}
		at(0x1300 + ((u16)r << 8)); run();
		p = CODE + 2; for (k = 0; k < 8; k++, p += 9) p[1] += 0x10;
		at(0x3300 + ((u16)r << 8)); run(); poll();
	}
}
void city(void) {
	static const u8 head[2] = { 0x1E, 0x00 };                                              /* ld e,0 */
	static const u8 one[8] = { 0x26, 0, 0x3E, 0, 0xB3, 0x6F, 0x7E, 0xD3 };                   /* ld h,n; ld a,n; or e; ld l,a; ld a,(hl); out */
	static const u8 tail[8] = { 0x1C, 0x7B, 0xFE, 32, 0xC2, 0x02, 0x24, 0xC9 };              /* inc e; ld a,e; cp 32; jp nz; ret */
	u8 i, k, x, y, *s, flash = 0, n = 0; u16 t, left; u8 *p;
	screen_off();
	load(0, city_pat, 19 * 256); load(0x2000, city_col, 19 * 256);
	for (y = TOP / 8; y < 19; y++) { for (x = 0; x < 32; x++) {
		u16 a = ((((u16)y << 5) + x) << 3); u8 *m = PAT + ((((u16)y << 3) - TOP) << 5) + x;
		for (k = 0; k < 8; k++, m += 32) { *m = city_pat[a + k]; m[0x1000] = city_wet[city_col[a + k]]; } if (!(x & 7)) poll(); } poll(); }
	p = CODE; *p++ = head[0]; *p++ = head[1];
	for (k = 0; k < 8; k++) { for (i = 0; i < 8; i++) *p++ = one[i]; *p++ = 0xBE; }
	for (i = 0; i < 8; i++) *p++ = tail[i];
	for (page = 0; page < 2; page++) { at(page ? 0x1C00 : 0x1800); for (k = 0; k < 3; k++) { i = 0; do VD = i; while (++i); } }
	page = 1; base = 0x1C00; reg(2, 6);
	for (i = 0; i < 3; i++) lit[i] = 0;
	s = spr;
	for (i = 0; i < 2; i++) { s[0] = 193; s[1] = i ? 60 : 200; s[2] = (29 + i) << 2; s[3] = i ? 11 : 7; s += 4; }
	for (i = 0; i < 18; i++) { s[0] = rnd(); s[1] = i * 14; s[2] = 28 << 2; s[3] = i & 1 ? 14 : 5; s += 4; }
	for (i = 0; i < 6; i++) { s[0] = 158 + i * 5; s[1] = rnd(); s[2] = 31 << 2; s[3] = 15; s += 4; }
	*s = 208;
	for (;;) {
		left = end - clock; if (left > 60000 || left < 6) break;
		t = clock - start; n++;
		water(t);
		/* the signs come on one by one, and now and then one fails */
		k = rnd(); 
		sign(0, t < 60 || (t < 100 && (k & 1)) || k < 6); sign(1, t < 190 || (t < 240 && (k & 2)) || (k > 250)); sign(2, t < 120 || (t < 170 && (k & 4)) || (k > 100 && k < 104));
		{ const u8 *w = city_win + ((u8)(rnd() % WINDOWS) << 1); cell(w[0], w[1], k & 1); }
		s = spr;
		x = t; s[0] = t < 300 ? 193 : 24 + (SIN(t) >> 5); s[1] = x << 1; s[4] = t < 500 ? 193 : 44 + (SIN(t + 90) >> 5); s[5] = 0 - x - (x >> 1); s += 8;
		if ((u8)(s[-8 + 1]) > 240) s[-8] = 193; if ((u8)(s[-4 + 1]) > 240) s[-4] = 193;
		for (i = 0; i < 18; i++) { y = s[0] + 18 + (i & 3) * 3; if (y > 176 && y < 236) { s[1] = rnd(); y = 240; } s[0] = y; s[1] -= 5; s += 4; }
		for (i = n & 1; i < 6; i += 2) { s[(i << 2) + 1] = rnd(); }
		/* lightning */
		if (t == 0) flash = 0; if ((t & 255) > 246 && t > 400 && !flash) { flash = 5; SND = 0xE6; } if (flash) { flash--; { static const u8 glow[5] = { 1, 4, 4, 5, 15 }; reg(7, glow[flash]); } }   /* one flash that fades: never a strobe */
		flip_now(); reg(1, 0xC2);
	}
	reg(7, 1); screen_off();
}
