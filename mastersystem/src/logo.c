/* The name in chrome bends line by line over bars of colour; below, a line of text goes by. */
#include "engine.h"
#include <string.h>
static const char *const msg = "        AN AXOLOTL ON THE MASTER SYSTEM, 1986 ... EIGHT BITS, 8 KB OF MEMORY, THREE SQUARE WAVES AND A NOISE ... NO VIDEO IN HERE: BARS, WAVES AND ROAD ARE WORKED OUT LINE BY LINE ... FASTEN YOUR SEAT BELT!          ";
static u16 roll, done; static const char *next; static u8 half, bar_y[5]; static u8 *g_to; static const u8 *g_from;
u8 letter(char c);
#define BIG 96
static void in_blank(void) {
	VC = hs[0]; VC = 0x88; VC = 0; VC = 0xC0; VD = col[0]; VD = col[1]; sat_some();
	if (!(roll & 7) && roll != done) {                                      /* a new column of eight dots */
		u8 c = (u8)(roll >> 3) & 31; done = roll; u16 n = BIG + ((u16)letter(*next) << 2) + (half ? 2 : 0), a = 0x3800 + 20 * 64 + ((u16)c << 1);
		at_in(a); VD = (u8)n; VD = n >> 8; n++; at_in(a + 64); VD = (u8)n; VD = n >> 8;
		if (half) next++; half ^= 1;
	}
	lines_on();
}
static void bar(void) __naked {
__asm
	ld hl, (_g_from)
	ld de, (_g_to)
	.rept 14
	ldi
	inc de
	.endm
	ret
__endasm; }
static void unbar(void) __naked {
__asm
	ld hl, (_g_to)
	xor a
	.rept 14
	ld (hl), a
	inc hl
	inc hl
	.endm
	ret
__endasm; }
static void drift(void) __naked {
__asm
	ld hl, #_satx
	ld b, #16
1$:	dec (hl)
	inc l
	inc l
	djnz 1$
	ld b, #12
2$:	dec (hl)
	dec (hl)
	inc l
	inc l
	djnz 2$
	ld b, #8
3$:	dec (hl)
	dec (hl)
	dec (hl)
	inc l
	inc l
	djnz 3$
	ret
__endasm; }
void logo(void) {
	static const u8 dot[32] = { 0,0,0,0, 0,0,0,0, 0,0,0,0, 0x80,0x80,0x80,0x80 }; u8 i, t, a, lit; u16 now;
	load(0, LOGO_T_B, LOGO_T, LOGO_N * 32); at(0x3800); zero(0x700); names(0x3800 + 3 * 64, LOGO_M_B, LOGO_M, 224, 0, 0); load(BIG * 32, BIG_T_B, BIG_T, 43 * 128); zero(128);
	at(0x2000); put(dot, 32); zero(32); colours(pal_logo, pal_spr); fg_[15] = pal_big[15]; fg_[31] = 0x3F;
	bank(LWAVE_B); memset(hs, 0, 192); memset(col, 0, 384); r_col = col; r_hs = hs; line = raster2; roll = 0; half = 0; next = msg; lit = 1;
	for (i = 0; i < 36; i++) { saty[i] = i * 5 + 3; satx[i << 1] = (u8)rnd(); satx[(i << 1) + 1] = 0; } saty[36] = 0xD0;
	for (i = 0; i < 5; i++) bar_y[i] = 0;
	vsync(); show(2); fade(1); done = 1; hook = in_blank;
	while (LEFT > 2 && LEFT < 60000) {
		t = (u8)clock; now = clock - start;
		a = now < 224 ? 3 - (now >> 6) : (u8)(now >> 7) & 3; if (LEFT < 100) a = 3;
		memcpy(hs + 20, LWAVE + ((u16)a << 11) + ((u16)(t & 31) << 6), 64);
		roll += 2; h_to = hs + 160; h_n = 4; h_v = -(u8)roll; hs_fill();
		for (i = 0; i < 5; i++) { g_to = col + ((u16)bar_y[i] << 1); unbar(); }
		if (LEFT > 30) for (i = 0; i < 5; i++) { a = 88 + (SIN(t + t + i * 20) >> 1) + (SIN(t + i * 9) >> 3); bar_y[i] = a; g_to = col + ((u16)a << 1); g_from = BARS + i * 14; bar(); }
		g_to = col + 321; g_from = RAINBOW + (t & 63); bar();
		drift(); flips++;
		a = LEFT < 18 ? LEFT / 6 : now < 18 ? 1 + now / 6 : 3; if (a != lit) fade(lit = a);
		if (t == (u8)clock) vsync();
	}
}
