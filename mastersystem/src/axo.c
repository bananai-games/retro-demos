/* The axolotl all the way round: 75 pictures, sent to the screen tile by tile;
   a ring of bubbles goes behind and before it. */
#include "engine.h"
static u8 ready, shown; static u8 tb; static u16 tp;
static void in_blank(void) { sat_up(); if (ready) { VC = shown ? 0xFF : 0xFD; VC = 0x82; ready = 0; } }
static u16 g_vram; static u8 g_n; static const u8 *g_p;
/* g_n tiles of 32 bytes from g_p to g_vram: fast in the blank, at the picture's pace outside. */
static void send(void) __naked {
__asm
	ld a, (_g_n)
	ld b, a
	ld hl, (_g_p)
	ld de, (_g_vram)
1$:	push bc
	di
	ld a, e
	out (0xBF), a
	ld a, d
	or a, #0x40
	out (0xBF), a
	in a, (0x7E)
	ld bc, #0x20BE
	cp a, #0xC1
	jr c, 2$
	cp a, #0xF8
	jr nc, 2$
	.rept 32
	outi
	.endm
	jr 3$
2$:	outi
	jr nz, 2$
3$:	ei
	ld bc, #32
	ex de, hl
	add hl, bc
	ex de, hl
	pop bc
	djnz 1$
	ld (_g_p), hl
	ld (_g_vram), de
	ret
__endasm; }
static void line_names(u8 add) __naked { add;
__asm
	ld c, a
	di
	ld hl, (_g_vram)
	ld a, l
	out (0xBF), a
	ld a, h
	or a, #0x40
	out (0xBF), a
	ld hl, (_g_p)
	ld b, #16
1$:	ld a, (hl)
	or a, c
	out (0xBE), a
	inc hl
	ld a, (hl)
	inc hl
	nop
	out (0xBE), a
	djnz 1$
	ei
	ld (_g_p), hl
	ret
__endasm; }
static void turn_page(void) { if ((u16)g_p >= 0xC000) { g_p -= 0x4000; bank(++tb); } }
void axolotl(void) {
	u8 f = 0, i, n, k, t; u16 to; u16 now;
	at(0); zero(32); load(0x2000, STAGE_T_B, STAGE_T, STAGE_N * 32); names(0x3000, STAGE_M_B, STAGE_M, 768, 8, 0); names(0x3800, STAGE_M_B, STAGE_M, 768, 8, 0);
	load(0x2000 + 112 * 32, BUB_T_B, BUB_T, 12 * 32); colours(pal_turn, pal_bub);
	shown = 1; ready = 0; vsync(); show(0); hook = in_blank;
	while (LEFT > 4 && LEFT < 60000) {
		now = clock - start; t = (u8)clock;
		{ u8 *y = saty, *x = satx; const i8 *s = sine;
		for (i = 0; i < 16; i++) { u8 a = t + (i << 4); i8 c = s[(u8)(a + 64)], q = s[a]; *y++ = 96 + (c >> 2) + (q >> 3); *x++ = 124 + q - (q >> 3); *x++ = 112 + (i & 1 ? 6 : 0) + (c > 60 ? 0 : c > 0 ? 1 : c > -60 ? 2 : 3); }
		*y = 0xD0; }
		tp = turn_at[f]; n = turn_n[f]; tb = TURN_B + (tp >> 9); g_p = (const u8 *)(0x8000 + ((tp & 511) << 5)); bank(tb);
		to = (shown ? 0x3000 : 0x3800) + 2 * 64 + 16;
		to += 64; g_p += 32; turn_page();                       /* rows 1 to 13: the others are always empty */
		for (i = 0; i < 13; i++) { g_vram = to; line_names(shown ? 0x80 : 0); to += 64; turn_page(); }
		g_p += 64; turn_page();
		g_vram = shown ? 0x1000 : 0;
		while (n) { k = (u8)((0xC000 - (u16)g_p) >> 5); if (!k || k > n || (u16)g_p < 0xA000) k = n; { u16 room = (0xC000 - (u16)g_p) >> 5; if (room < k) k = room; } g_n = k; send(); n -= k; turn_page(); }
		shown ^= 1; ready = 1; flips++; if (++f == TURNS) f = 0;
		if (now < 40) fade(now < 12 ? 1 : now < 20 ? 2 : 3); if (LEFT < 16) fade(LEFT >> 2);
		while (ready);
	}
}
