/* Waves of colour: one picture, bent at every line by two waves, its fifteen
   colours going round a wheel. */
#include "engine.h"
#include <string.h>
static u8 up; static const u8 *cols; static const u8 *g_a, *g_b;
static void in_blank(void) { VC = hs[0]; VC = 0x88; VC = up; VC = 0x89; if (cols) { VC = 1; VC = 0xC0; put_blank(cols, 15); } lines_on(); }
static void bend(void) __naked {
__asm
	.allow_undocumented
	push ix
	ld hl, (_g_a)
	ld de, (_g_b)
	ld bc, #_hs
	ld ixl, #48
1$:	.rept 4
	ld a, (de)
	add a, (hl)
	ld (bc), a
	inc hl
	inc de
	inc c
	.endm
	dec ixl
	jp nz, 1$
	pop ix
	ret
__endasm; }
void plasma(void) {
	u8 t; u16 now;
	load(0, PLASMA_T_B, PLASMA_T, PLASMA_N * 32); names(0x3800, PLASMA_M_B, PLASMA_M, 896, 0, 0); colours(pal_road, pal_road); fg_[0] = 0;
	bank(W1_B); memset(hs, 0, 192); r_hs = hs; line = raster1; cols = 0; vsync(); show(0); hook = in_blank;
	while (LEFT > 2 && LEFT < 60000) {
		t = (u8)clock; now = clock - start;
		g_a = W1 + (u8)(t + (t >> 1)); g_b = W2 + (u8)(0 - t - t); bend();
		up = 112 + (SIN(now) >> 1) + (SIN(now * 2 + 40) >> 3);
		{ u8 p = (now >> 1) % 60; cols = wheel + (u16)(p & 3) * 30 + (p >> 2); }
		if (LEFT < 16) { cols = 0; memcpy(fg_ + 1, pal_road + 1, 0); { u8 i; for (i = 1; i < 16; i++) fg_[i] = i & 1 ? 0x31 : 0x20; } fade(LEFT >> 3); }
		flips++; if (t == (u8)clock) vsync();
	}
}
