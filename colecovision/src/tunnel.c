/* An axolotl in a bubble, inside a tunnel of light. The screen's 768 names are
   written again every frame: the tunnel turns because each of them grows. */
#include "engine.h"
#define DARK 0xFF
#define POP 1024
static u16 now; static u8 turn; static u8 rise[14]; static int fx[24], fy[24];
const u8 bubble_at[14][4] = {   /* column, phase, size, sway */
	{ 20,0,0,3 },{ 60,40,1,2 },{ 205,90,2,3 },{ 236,130,0,1 },{ 38,170,2,2 },{ 180,210,1,3 },{ 84,250,0,2 },
	{ 225,20,1,2 },{ 12,110,1,1 },{ 160,150,0,3 },{ 48,220,1,1 },{ 212,240,0,2 },{ 30,75,0,1 },{ 190,55,1,1 } };

static void whole(void) __naked {
__asm
	ld hl, (_g_from)
	ld a, (_g_add)
	ld c, a
	ld b, #24
1$:
	.rept 32
	ld a, (hl)
	inc hl
	add a, c
	nop
	out (0xBE), a
	.endm
	dec b
	jp nz, 1$
	ret
__endasm; }
/* Only a circle of it, r of 31. */
static void circle(const u8 *map, u8 r) {
	const u8 *t = iris + r * 12; u8 y, w; u16 a = base;
	for (y = 0; y < 24; y++, a += 32, map += 32) { if (!(y & 3)) poll();
		w = t[y < 12 ? 11 - y : y - 12];
		if (w < 16) { u8 l = 16 - w, k = l > 4 ? 4 : l; at(a + l - k); while (k--) VD = DARK; }
		if (w) { at(a + 16 - w); g_from = (u8 *)map + 16 - w; g_n = w << 1; span(); }
		if (w < 16) { u8 l = 16 - w, k = l > 4 ? 4 : l; at(a + 16 + w); while (k--) VD = DARK; }
	}
}
static void load_tunnel(void) {
	static const u8 *const pats[3] = { tile_pat0, tile_pat1, tile_pat2 };
	static const u8 *const cols[3] = { tile_col0, tile_col1, tile_col2 };
	u8 t, p;
	bank(0);
	for (t = 0; t < 3; t++) { u16 b = (u16)t << 11, o = 0;
		for (p = 0; p < 16; p++, b += 128, o += 112) {
			at(b); put(pats[t] + o, 112); fill(0, 16); at(0x2000 + b); put(cols[t] + o, 112); fill(0x11, 16); poll();
		} }
	for (p = 0; p < 16; p++) { u16 a = (u16)spare(p) << 3; at(a); put(bub_pat + (p << 3), 8); at(0x2000 + a); put(bub_col + (p << 3), 8); }
	few(2, tun_font, TUN_CHARS, 0, 0xF1);
}
static void actors(void) {
	u8 i, *s;
	if (now < POP) {
		const u8 *b = bubble_at[0]; u8 *r = rise; s = spr + 48;
		if (now & 1) { b += 28; r += 7; s += 28; }
		for (i = 7; i; i--) {
			u8 y = *r - (b[2] ? 4 : 2); *r++ = y;
			*s++ = y >= 192 ? 193 : y; *s++ = b[0] + (SIN(y << 1) >> 4); s += 2; b += 4;
		}
		s = spr + 104;
		if (now > POP - 60 && !(now & 3)) { u8 c = now & 4 ? 15 : 7; for (i = 3; i < 48; i += 4) spr[i] = c; }
	} else {
		u16 k = now - POP; s = spr;
		if (k < 64) {
			u8 odd = (u8)k & 1, pat = k < 14 ? 68 : 76, fall = (u8)k << 3;
			const int *f = fly + (odd ? 24 : 0); int *x = fx + (odd ? 12 : 0), *y = fy + (odd ? 12 : 0);
			if (odd) s += 48; else if (!k) for (i = 48; i < 96; i += 4) spr[i] = 193;
			for (i = 12; i; i--) {
				*x += *f << 1; f++; *y += (*f << 1) + fall; f++;
				*s++ = (u16)*x >= 250 << 6 || (u16)*y >= 190 << 6 ? 193 : *y >> 6;
				*s++ = *x++ >> 6; y++; *s++ = pat; *s++ = i & 1 ? 15 : 7;
			}
			s = spr + 96;
		}
	}
	*s = 208;
}
void tunnel(void) {
	u8 map = 0, i, bob = 2, pose = 0, fresh = 0, open; u16 left;
	load_tunnel(); axolotl(axo_at, 0, 2); ring(63, 96, 7); bank(1); now = 0; turn = 0;
	{ u8 *s = spr + 48; const u8 *b = bubble_at[0]; for (i = 0; i < 14; i++, b += 4, s += 4) { rise[i] = b[1]; s[0] = 193; s[2] = (16 + b[2]) << 2; s[3] = b[2] == 2 ? 15 : 7; } }
	for (i = 0; i < 24; i++) { fx[i] = (120 << 6) + fly[i << 1] * 4; fy[i] = (88 << 6) + fly[(i << 1) + 1] * 4; }
	page = 1; base = 0x1C00; at(0x1800); fill(DARK, 1024);  at(0x1C00); fill(DARK, 768); spr[0] = 208; reg(2, 6); ring(63, 96, 7);
	at(0x1B00); VD = 208; screen_on();
	for (;;) {
		left = end - clock; if (left > 60000 || left < 3) break;
		open = now < 124 ? now >> 2 : left < 64 ? left >> 1 : 31;
		g_add = turn << 4; at(base); g_from = (u8 *)maps + (u16)map * 768;
		if (open == 31) whole(); else circle(g_from, open);
		if (left > 40) {
			const u8 *d = disc; g_add = 0;
			for (i = 0; i < 16; i += 2) { at(base + 256 + ((u16)i << 4) + runs[i]); g_from = (u8 *)d; g_n = runs[i + 1]; span(); d += runs[i + 1]; }
		}
		if (now > POP + 24 && left > 44) {
			bank(0);
			poll(); segs(one_kb, 1, 7, 0); poll();
			if (now > POP + 90) { at(base + 19 * 32 + 4); g_from = (u8 *)tun_0; g_n = TUN_0_N; span(); }
			if (now > POP + 170) { at(base + 21 * 32 + 3); g_from = (u8 *)tun_1; g_n = TUN_1_N; span(); }
			bank(1);
		}
		actors(); if (left < 40 && now < POP) spr[0] = 208;
		while (!(VC & 0x80));
		reg(2, page ? 7 : 6); page ^= 1; base = page ? 0x1C00 : 0x1800; sprites_up();
		if (fresh) { axolotl(axo_at, pose, bob); fresh = 0; }
		if (now >= POP && now < POP + 16) { static const u8 flash[4] = { 15, 7, 5, 4 }; reg(7, flash[(u8)(now - POP) >> 2]); reg(1, now < POP + 3 ? 0x82 : 0xC2); } else reg(7, 1);
		if (now == POP) SND = 0xE4;
		clock++; flips++; music();
		now++;
		turn += now > 400 ? (now > POP && now < POP + 96 ? 2 : 1) : now & 1;
		if (!(now & 7)) { map = (map + 1) & 15; i = 2 + (SIN(now << 1) >> 6);
			if (i != bob) { bob = i; fresh = 1; if (now < POP) ring(61 + bob, 96, 7); }
			if (!(now & 31)) { pose ^= 1; fresh = 1; } }
	}
	screen_off();
}
