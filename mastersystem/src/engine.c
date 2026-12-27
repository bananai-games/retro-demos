#include "engine.h"
volatile u16 clock; u16 flips, start, end; void (*hook)(void); void (*volatile line)(void); u8 fm, sn;
u8 __at 0xC000 hs[256]; u8 __at 0xC100 col[400]; u8 __at 0xC300 saty[64]; u8 __at 0xC340 satx[128]; u8 __at 0xC3C0 rd_set[32];
const u8 *r_hs, *r_col; static u8 pal[32]; u8 fg_[32]; static u16 seed; static u8 lvl;
static const u8 *m_p;

/* The song: what each chip is told, frame by frame, from its own banks. */
static void music(void) {
	u8 keep = SLOT2, n; u16 f = clock; const u8 *p;
	if (f < (u16)SONG_FRAMES) {
		f <<= 1; SLOT2 = WHERE_B + (u8)(f >> 14); f = *(u16 *)(0x8000 + (f & 0x3FFF));
		SLOT2 = SONG_B + (u8)(f >> 14); p = (const u8 *)(0x8000 + (f & 0x3FFF));
		for (n = *p++; n; n--) PSG = *p++;
		if (fm) for (n = *p++; n; n--) { FMA = *p++; m_p = p; m_p; FMD = *p++; m_p = p; m_p = p; m_p = p; m_p = p; }
		SLOT2 = keep;
	}
}
void vblank(void) { clock++; if (hook) hook(); music(); }

void reg(u8 r, u8 v) { __asm__("di"); VC = v; VC = r | 0x80; __asm__("ei"); }
void at_in(u16 a) __naked { a;
__asm
	ld a, l
	out (0xBF), a
	ld a, h
	or #0x40
	out (0xBF), a
	ret
__endasm; }
void at(u16 a) __naked { a;
__asm
	di
	ld a, l
	out (0xBF), a
	ld a, h
	or #0x40
	out (0xBF), a
	ei
	ret
__endasm; }
/* 28 T a byte: the video chip takes no faster while it draws. */
void put(const u8 *p, u16 n) __naked { p; n;
__asm
	ld b, e
	ld a, e
	dec de
	inc d
	ld c, #0xBE
1$:	outi
	jr nz, 1$
	dec d
	jr nz, 1$
	ret
__endasm; }
void put_blank(const u8 *p, u8 n) __naked { p; n;
__asm
	ld iy, #2
	add iy, sp
	ld b, 0 (iy)
	ld c, #0xBE
1$:	outi
	jp nz, 1$
	pop hl
	inc sp
	jp (hl)
__endasm; }
void zero(u16 n) { while (n--) VD = 0; }
void load(u16 to, u8 b, const u8 *p, u16 n) { bank(b); at(to); put(p, n); }
void names(u16 to, u8 b, const u8 *p, u16 n, u8 hi, u8 lo) { bank(b); at(to); while (n--) { VD = *p++ + lo; VD = *p++ | hi; } }
void vsync(void) { u8 c = (u8)clock; while (c == (u8)clock); }
void sat_up(void) __naked {
__asm
	xor a
	out (0xBF), a
	ld a, #0x7F
	out (0xBF), a
	ld hl, #_saty
	ld bc, #0x40BE
1$:	.rept 8
	outi
	.endm
	jp nz, 1$
	ld a, #0x80
	out (0xBF), a
	ld a, #0x7F
	out (0xBF), a
	ld hl, #_satx
	ld b, #0x80
2$:	.rept 8
	outi
	.endm
	jp nz, 2$
	ret
__endasm; }
/* The first forty sprites: enough where the lines take the time. */
void sat_some(void) __naked {
__asm
	xor a
	out (0xBF), a
	ld a, #0x7F
	out (0xBF), a
	ld hl, #_saty
	ld bc, #0x28BE
1$:	.rept 8
	outi
	.endm
	jp nz, 1$
	ld a, #0x80
	out (0xBF), a
	ld a, #0x7F
	out (0xBF), a
	ld hl, #_satx
	ld b, #0x50
2$:	.rept 8
	outi
	.endm
	jp nz, 2$
	ret
__endasm; }
void lines_on(void) { VC = 0x36; VC = 0x80; }
void lines_off(void) { VC = 0x26; VC = 0x80; }
void quiet(void) {
	__asm__("di"); hook = 0; lines_off(); VC = 0xA0; VC = 0x81; VC = 0; VC = 0x88; VC = 0; VC = 0x89; VC = 0xFF; VC = 0x82;
	VC = 0; VC = 0xC0; for (sn = 0; sn < 32; sn++) VD = 0;
	at_in(0x3F28); VD = 0xD0; at_in(0x3F00); VD = 0xD0; __asm__("ei"); sn = 0; lvl = 0; saty[0] = 0xD0;
}
void show(u8 f) { reg(1, 0xE0 | f); }
void colours(const u8 *bg, const u8 *fg) { u8 i; for (i = 0; i < 16; i++) { fg_[i] = bg[i]; fg_[i + 16] = fg[i]; } }
/* Two bits a colour: each goes down on its own. */
void fade(u8 l) {
	static const u8 down[4][4] = { { 0,0,0,0 }, { 0,0,0,1 }, { 0,0,1,2 }, { 0,1,2,3 } }; const u8 *d = down[l]; u8 i, c;
	for (i = 0; i < 32; i++) { c = fg_[i]; pal[i] = d[c & 3] | d[(c >> 2) & 3] << 2 | d[(c >> 4) & 3] << 4; }
	__asm__("di"); VC = 0; VC = 0xC0; for (i = 0; i < 32; i++) VD = pal[i]; __asm__("ei"); lvl = l;
}
void fade_up(void) { u8 i; for (i = 1; i < 4; i++) { vsync(); fade(i); vsync(); vsync(); vsync(); } }
/* The sprites of a figure, added after the others; those past an edge are left out. */
u16 f_x; u8 f_y; const u8 *f_p;
static void figure_(void) __naked {
__asm
	.allow_undocumented
	push ix
	ld a, (_sn)
	ld e, a
	ld d, #0
	ld ix, #_saty
	add ix, de
	add a, a
	add a, #0x40
	ld e, a
	ld d, #0xC3
	ld a, (_f_x)
	ld b, a
	ld a, (_f_x + 1)
	ld iyh, a
	ld a, (_f_y)
	dec a
	ld c, a
	ld hl, (_f_p)
	ld a, (hl)
	inc hl
	ld iyl, a
1$:	ld a, (hl)
	inc hl
	add a, c
	ld 0 (ix), a
	ld a, (hl)
	inc hl
	add a, b
	ld (de), a
	sbc a, a
	xor a, iyh
	jr nz, 2$
	inc e
	ld a, (hl)
	ld (de), a
	inc e
	inc ix
2$:	inc hl
	dec iyl
	jr nz, 1$
	ld a, e
	sub a, #0x40
	srl a
	ld (_sn), a
	pop ix
	ret
__endasm; }
void figure(const u8 *m, int x, u8 y) { f_p = m; f_x = x; f_y = y; figure_(); }
u8 letter(char c) { return c >= 'A' && c <= 'Z' ? c - 55 : c >= '0' && c <= '9' ? c - 48 : c == '.' ? 36 : c == '-' ? 37 : c == ',' ? 38 : c == '\'' ? 39 : c == ':' ? 40 : c == '!' ? 41 : c == '/' ? 42 : 43; }
void text(u16 to, const char *s, u16 first, u8 hi) { at_in(to); while (*s) { u16 c = first + letter(*s++); VD = (u8)c; VD = (u8)(c >> 8) | hi; } }
u16 rnd(void) { if (!seed) seed = 0x5A17; seed ^= seed << 7; seed ^= seed >> 9; seed ^= seed << 8; return seed; }
/* The colours of the lines, darker: into col, from a table of pairs. */
void dim_lines(const u8 *p, u8 l) {
	static const u8 down[4][4] = { { 0,0,0,0 }, { 0,0,0,1 }, { 0,0,1,2 }, { 0,1,2,3 } }; const u8 *d = down[l]; u16 i; u8 c;
	for (i = 0; i < 384; i++) { c = p[i]; col[i] = d[c & 3] | d[(c >> 2) & 3] << 2 | d[(c >> 4) & 3] << 4; }
}
u8 *h_to; u8 h_n, h_v;                  /* h_n fours of h_v */
void hs_fill(void) __naked {
__asm
	ld hl, (_h_to)
	ld a, (_h_n)
	ld b, a
	ld a, (_h_v)
1$:	ld (hl), a
	inc l
	ld (hl), a
	inc l
	ld (hl), a
	inc l
	ld (hl), a
	inc l
	djnz 1$
	ret
__endasm; }
