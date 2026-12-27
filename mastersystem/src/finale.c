/* Bubbles that make shapes: 36 points turned in space, waves of light behind, and the names. */
#include "engine.h"
#include <string.h>
#define P 36
static u8 wave, fresh; static const char *l1, *l2; 
/* Six pages of 36: where the points are (x, y, z), and where they come to turned. */
#define PTS ((i8 *)0xD000)
#define OUT ((i8 *)0xD300)
#define WV ((u8 *)0xD600)
extern u8 r8_first; static u8 low, t_a, t_o; static i8 t_m; static const u8 t_sq = (u16)SQ >> 8;
/* OUT[t_o] += PTS[t_a] * t_m / 32 for every point: a*b is a difference of squares. */
static void term(void) __naked {
__asm
	.allow_undocumented
	push ix
	ld a, (_t_a)
	ld ixh, a
	ld a, (_t_o)
	ld iyh, a
	ld a, (_t_m)
	ld c, a
	ld a, (_t_sq)
	ld h, a
	ld e, #0
1$:	ld d, ixh
	ld a, (de)
	ld b, a
	add a, c
	ld l, a
	ld a, b
	ld b, (hl)
	sub a, c
	ld l, a
	ld a, b
	sub a, (hl)
	ld d, iyh
	ex de, hl
	add a, (hl)
	ld (hl), a
	ex de, hl
	inc e
	ld a, e
	cp a, #36
	jr nz, 1$
	pop ix
	ret
__endasm; }
static void mul(u8 o, u8 a, i8 m) { t_o = 0xD3 + o; t_a = 0xD0 + a; t_m = m; term(); }
static void in_blank(void) {
	sat_up(); r_col = WV + 1 + wave; VC = 0; VC = 0xC0; VD = WV[wave]; VC = low; VC = 0x8A; r8_first = 1;
	if (fresh) { if (fresh == 2) { text(0x3800 + 19 * 64, l1, 200, 0); } else text(0x3800 + 21 * 64, l2, 200, 0); fresh--; }
	lines_on();
}
void finale(void) {
	static const char *const said[] = { "                                ", "                                ",
		"     A DEMO FOR BANANAI.GAMES   ", "                                ", "     CODE, PICTURES AND MUSIC   ", "        MADE WITH CLAUDE        ",
		"      ALSO ON COLECOVISION      ", "    NEXT: ANOTHER OLD CONSOLE   ", "       THANKS FOR WATCHING      ", "       PLAY FREE ONLINE AT      ", "       PLAY FREE ONLINE AT      ", "          BANANAI.GAMES         " };
	u8 i, a, b, part = 0, step = 255, s, out; u16 now; i8 m[9];
	load(0, LOGO_T_B, LOGO_T, LOGO_N * 32); at(0x3800); zero(0x700); names(0x3800 + 2 * 64, LOGO_M_B, LOGO_M, 224, 0, 0); load(200 * 32, FONT_T_B, FONT_T, 44 * 32);
	load(0x2000, BUB_T_B, BUB_T, 18 * 32); colours(pal_logo, pal_bub); fg_[15] = 0x3F; memset(PTS, 0, 0x300);
	bank(WAVES_B); memcpy(WV, WAVES, 96); bank(SQ_B); wave = 0; low = 0; r_col = WV; fresh = 0; line = raster8; vsync(); show(0); hook = in_blank;
	while (LEFT > 4 && LEFT < 60000) {
		now = clock - start; s = now / 336; if (s > 5) s = 5;
		if (s != step) { step = s; l1 = said[s * 2]; l2 = said[s * 2 + 1]; fresh = 2; }
		i = 63 - (u8)(now >> 1); low = 3 - (i & 3); wave = (i >> 2) & 31; a = now; b = SIN(now >> 1) >> 2; out = LEFT < 200 ? 1 : 0;
		{ int sa = SIN(a), ca = SIN(a + 64), sb = SIN(b), cb = SIN(b + 64);          /* about y, then about x */
		m[0] = ca * 5 >> 3; m[2] = sa * 5 >> 3; m[3] = (int)(sa * sb >> 7) * 5 >> 3; m[4] = cb * 5 >> 3; m[5] = -((int)(ca * sb >> 7) * 5 >> 3); m[6] = -((int)(sa * cb >> 7) * 5 >> 3); m[7] = sb * 5 >> 3; m[8] = (int)(ca * cb >> 7) * 5 >> 3; }
		/* a third of the numbers goes towards the next shape each time */
		{ const i8 *to = shapes + (u16)((u8)(now / 336) & 3) * (P * 3) + (u16)part * P; i8 *p = PTS + ((u16)part << 8); if (++part == 3) part = 0;
		for (i = P; i; i--) { i8 d = *to++ - *p; if (d > 9) d = 9; else if (d < -9) d = -9; *p++ += d; } }
		memset(OUT, 0, 36); memset(OUT + 256, 0, 36); memset(OUT + 512, 0, 36);
		mul(0, 0, m[0]); mul(0, 2, m[2]); mul(1, 0, m[3]); mul(1, 1, m[4]); mul(1, 2, m[5]); mul(2, 0, m[6]); mul(2, 1, m[7]); mul(2, 2, m[8]);
		{ u8 cx = 124 + (SIN(now >> 1) >> 2), k = (u8)(flips * 7) % P, *xx = satx + (k << 1), tone = (s & 1 ? 6 : 0) + (s == 4 ? 12 : 0); const i8 *p = OUT; i8 q;
		/* told in a different order each time: where more than eight meet on a line, they take turns */
		for (i = P; i; i--, p++) {
			if (out) { int f = p[0] >> 1; f += (f * (int)(200 - LEFT)) >> 5; f += cx; *xx++ = f < 0 || f > 248 ? 0 : f; f = p[256] >> 1; f += (f * (int)(200 - LEFT)) >> 5; f += 106; saty[k] = f < 0 || f > 190 ? 200 : f; }
			else { *xx++ = cx + (p[0] >> 1); saty[k] = 106 + (p[256] >> 1); }
			q = p[512]; *xx++ = tone + (q > 40 ? 0 : q > 0 ? 1 : q > -50 ? 2 : 3); if (++k == P) { k = 0; xx = satx; }
		} saty[P] = 0xD0; }
		flips++; if (now < 30) fade(now >> 3 > 3 ? 3 : now >> 3); if (LEFT < 24) fade(LEFT >> 3);
		{ u8 t = (u8)now + (u8)start; if (t == (u8)clock) vsync(); }
	}
	reg(10, 0);
}
