/* The end: waves of light worked out cell by cell, the name, and who made it. */
#include "engine.h"
#define TRI ((u8 *)0x2600)              /* two levels from one number */
#define XW ((u8 *)0x2700)
#define SW ((u8 *)0x2800)
#define FX ((int *)0x2900)
#define FY ((int *)0x2940)
#define FU ((int *)0x2980)
#define FV ((int *)0x29C0)
u8 pl_y, pl_s;
/* 32 names: a wave across, a wave aslant, the row's own. */
void plasma_row(void) __naked {
__asm
	push ix
	ld a, (_pl_y)
	.db 0xDD, 0x6F		; ld ixl,a
	ld de, #0x2700
	ld a, (_pl_s)
	ld l, a
	ld h, #0x28
	ld b, #0x26
	.rept 32
	ld a, (de)
	inc e
	add a, (hl)
	inc l
	.db 0xDD, 0x85		; add a,ixl
	ld c, a
	ld a, (bc)
	out (0xBE), a
	.endm
	pop ix
	ret
__endasm; }
static void light(u8 max) {
	u8 i = 0; do { u8 a = plasma_tri[i], b = plasma_tri[(u8)(i + 9)]; if (a > max) a = max; if (b > max) b = max; TRI[i] = a << 4 | b; if (!(i & 63)) poll(); } while (++i);
}
static void line(u8 row, const u8 *p, u8 n) { at(base + ((u16)row << 5) + ((u8)(32 - n) >> 1)); g_add = 0; g_from = (u8 *)p; g_n = n; span(); }
void finale(void) {
	static const u8 *const name[7] = { letter_B, letter_A, letter_N, letter_A, letter_N, letter_A, letter_I };
	u8 i, x, bob = 2, pose = 0, fade = 14, boom = 0, *s; u16 t, left;
	screen_off(); levels(plasma_pat, plasma_col);
	for (i = 0; i < 15; i++) { u16 a = (u16)spare2(i) << 3; at(a); put(fin_pat + (i << 3), 8); at(0x2000 + a); put(fin_col + (i << 3), 8); }
	for (i = 0; i < 3; i++) { u16 a = ((u16)i << 11) + 0x7F8; at(a); fill(0, 8); at(0x2000 + a); fill(0x11, 8); }
	few(2, fin_font, FIN_CHARS, 1, 0xF1); poll();
	axolotl(axo_at2, 0, 2); light(14);
	i = 0; do { SW[i] = SIN(i * 5) >> 1; } while (++i); poll();
	ring(63, 96, 7); s = spr + 48; for (i = 0; i < 16; i++) { s[0] = 193; s[2] = 19 << 2; s[3] = i & 1 ? 15 : 7; s += 4; } *s = 208;
	page = 1; base = 0x1C00; at(0x1800); fill(255, 768); reg(2, 6);
	for (;;) {
		left = end - clock; if (left > 60000 || left < 6) break;
		t = clock - start;
		if (left < 240 && fade != (u8)(left >> 4)) { fade = left >> 4; if (fade > 14) fade = 14; light(fade); }
		{ u8 a = t, b = SIN(t >> 1) >> 1; for (i = 0; i < 32; i++) { XW[i] = (SIN(a) >> 1) + b; a += 7; } }
		at(base);
		{ u8 a = t << 1, b = t >> 1; for (i = 0; i < 24; i++) { pl_y = (SIN(a) >> 1) + (u8)(t << 1); a += 9; pl_s = b; b += 3; plasma_row(); if (!(i & 7)) poll(); } }
		if (t > 40) {
			u8 n = (t - 40) >> 4; if (n > 7) n = 7; x = 0;
			for (i = 0; i < n; i++) { segs(name[i], (u8)((SIN((t << 2) - (i << 5))) + 128) >> 7, x, 0); x += 5; poll(); }
		}
		poll();
		{ const u8 *d = disc2; g_add = 0;
		for (i = 0; i < 16; i += 2) { at(base + 256 + ((u16)i << 4) + runs[i]); if (i == 8) poll(); g_from = (u8 *)d; g_n = runs[i + 1]; span(); d += runs[i + 1]; } }
		if (t > 200 && left > 40) {
			u16 q = t - 200;
			if (q < 420) { line(18, fin_0, FIN_0_N); if (q > 100) line(20, fin_1, FIN_1_N); }
			else if (q > 460 && q < 900) { line(18, fin_2, FIN_2_N); if (q > 540) line(20, fin_3, FIN_3_N); }
			else if (q > 940 && q < 1500) { line(18, fin_4, FIN_4_N); line(20, fin_5, FIN_5_N); }
			else if (q > 1560) { line(18, fin_6, FIN_6_N); if (q > 1660) line(20, fin_7, FIN_7_N); }
		}
		/* a burst of drops every two bars, from one side and then the other */
		if ((u8)(t >> 7) != boom && t < 2100) {
			const int *f = fly; boom = t >> 7; x = boom & 1 ? 40 : 200;
			for (i = 0; i < 16; i++) { FX[i] = x << 5; FY[i] = 70 << 5; FU[i] = *f++ >> 1; FV[i] = (*f++ >> 1) - 60; }
		}
		s = spr + 48;
		for (i = 0; i < 16; i++) {
			FX[i] += FU[i]; FY[i] += FV[i]; FV[i] += 14;
			if ((u16)FX[i] > 240 << 5 || FY[i] > 188 << 5 || FY[i] < 0) s[0] = 193, FU[i] = 0, FY[i] = 7000, FV[i] = 0; else { s[0] = FY[i] >> 5; s[1] = FX[i] >> 5; } s += 4; if (i == 8) poll();
		}
		poll();
		x = 2 + (SIN(t << 1) >> 6); i = (t >> 5) & 1;
		if (left < 60) spr[0] = 208;
		if (x != bob || i != pose) { bob = x; pose = i; while (!(VC & 0x80)); reg(2, page ? 7 : 6); sprites_up(); axolotl(axo_at2, pose, bob); page ^= 1; base = page ? 0x1C00 : 0x1800; clock++; flips++; music(); if (left >= 60) for (i = 0; i < 48; i += 4) { static const u8 dy[12] = { 0,0,0,0,16,16,32,32,48,48,48,48 }; spr[i] = 61 + bob + dy[i >> 2]; } }
		else flip();
		reg(1, 0xC2);
	}
	screen_off();
}
