#include "engine.h"
u8 spr[132]; volatile u16 clock; u8 *g_from; u16 g_n; u8 g_add, page; u16 base; static u16 seed; u16 start, end; u8 ay; u16 flips;
void music(void); void music_more(void);
static const u8 *g_axo, *g_where;

void bank(u8 n) { (void)*(volatile u8 *)(0xFFF8 + n); }
void reg(u8 r, u8 v) { VC = v; VC = r | 0x80; }
void at(u16 a) { VC = (u8)a; VC = (u8)(a >> 8) | 0x40; }
void poll(void) { if (VC & 0x80) { clock++; music(); } }
void vsync(void) { while (!(VC & 0x80)); clock++; music(); }
void flip(void) { flips++; while (!(VC & 0x80)); reg(2, page ? 7 : 6); sprites_up(); page ^= 1; base = page ? 0x1C00 : 0x1800; clock++; music(); }
static void slow_sprites(void) __naked {
__asm
	ld hl, #_spr
	ld bc, #0x80BE
1$:	outi
	nop
	jr nz, 1$
	ret
__endasm; }
void flip_now(void) { flips++; reg(2, page ? 7 : 6); at(0x1B00); slow_sprites(); page ^= 1; base = page ? 0x1C00 : 0x1800; poll(); }
void screen_off(void) { reg(1, 0x82); at(0x1B00); VD = 208; }
void screen_on(void) { reg(1, 0xC2); }

/* 45 T a byte: never too fast for the video chip. */
void copy(void) __naked {
__asm
	ld hl, (_g_from)
	ld bc, (_g_n)
1$:	ld a, (hl)
	out (0xBE), a
	inc hl
	dec bc
	ld a, b
	or c
	jr nz, 1$
	ret
__endasm; }
void put(const u8 *p, u16 n) { g_from = (u8 *)p; g_n = n; copy(); }
void load(u16 to, const u8 *p, u16 n) {
	at(to);
	while (n > 256) { put(p, 256); p += 256; n -= 256; poll(); }
	put(p, n); poll();
}
void fill(u8 v, u16 n) { while (n--) { VD = v; if (!(u8)n) poll(); } }

void span(void) __naked {
__asm
	ld hl, (_g_from)
	ld a, (_g_add)
	ld c, a
	ld a, (_g_n)
	ld b, a
1$:	ld a, (hl)
	inc hl
	add a, c
	out (0xBE), a
	djnz 1$
	ret
__endasm; }

/* 128 bytes of sprites while the beam goes back up. */
void sprites_up(void) __naked {
__asm
	xor a
	out (0xBF), a
	ld a, #0x5B
	out (0xBF), a
	ld hl, #_spr
	ld bc, #0x80BE
1$:	.rept 8
	outi
	.endm
	jp nz, 1$
	ret
__endasm; }

void levels(const u8 *pat, const u8 *col) {
	u8 t, a, b;
	for (t = 0; t < 3; t++) {
		at((u16)t << 11);
		for (a = 0; a < 16; a++) for (b = 0; b < 16; b++) { put(pat + (a << 2), 4); put(pat + (b << 2), 4); if (!(b & 3)) poll(); }
		at(0x2000 + ((u16)t << 11));
		for (a = 0; a < 16; a++) for (b = 0; b < 16; b++) {
			u8 i = col[a]; VD = i; VD = i; VD = i; VD = i; i = col[b]; VD = i; VD = i; VD = i; VD = i; if (!(b & 3)) poll(); }
	}
}
u16 rnd(void) { if (!seed) seed = 0x5A17; seed ^= seed << 7; seed ^= seed >> 9; seed ^= seed << 8; return seed; }

u8 spare(u8 n) { return (u8)(n << 4) | (14 + (n >> 4)); }
u8 spare2(u8 n) { return n < 15 ? 0xF0 | n : (u8)((n - 15) << 4) | 15; }
void letters(u8 third, u8 first, u8 colour) {
	u16 a = ((u16)third << 11) + ((u16)first << 3);
	at(a); put(font, sizeof font); at(0x2000 + a); fill(colour, sizeof font);
}
void text(u8 row, u8 col, const char *s, u8 first, u8 space) {
	char c; at(base + ((u16)row << 5) + col);
	while ((c = *s++)) { u8 k = c >= 'A' ? c - 55 : c >= '0' && c <= '9' ? c - 48 : c == '.' ? 36 : c == '-' ? 37 : c == '\'' ? 38 : c == ':' ? 39 : 255; VD = k == 255 ? space : first + k; }
}
void few(u8 third, const u8 *shapes, u8 n, u8 kind, u8 colour) {
	u8 i; for (i = 0; i < n; i++) {
		u16 a = ((u16)third << 11) + ((u16)(kind ? spare2(i) : spare(i)) << 3);
		at(a); put(shapes + (i << 3), 8); at(0x2000 + a); fill(colour, 8);
	}
}
void segs(const u8 *p, u8 row, u8 col, u8 add) {
	u8 y, n; u16 to; g_add = 0; add;
	while ((y = *p++) != 255) { to = base + ((u16)(row + y) << 5) + col + *p++; n = *p++; at(to); g_from = (u8 *)p; g_n = n; span(); p += n; }
}
static void axo_part(void) __naked {
__asm
	ld hl, (_g_axo)
	ld a, #6
1$:	.db 0x08		; ex af, the other af
	.rept 5
	ld a, (de)
	inc de
	out (0xBF), a
	ld a, (de)
	inc de
	out (0xBF), a
	ld c, #0xBE
	outi
	outi
	outi
	outi
	outi
	outi
	outi
	outi
	.endm
	ld bc, #8
	add hl, bc
	.db 0x08		; ex af, the other af
	dec a
	jp nz, 1$
	ret
__endasm; }
static void axo_all(void) __naked {
__asm
	ld de, (_g_where)
	call _axo_part
	ld hl, (_g_axo)
	ld bc, #576
	add hl, bc
	ld (_g_axo), hl
	jp _axo_part
__endasm; }
void axolotl(const u8 *where, u8 pose, u8 dy) { g_where = where; g_axo = axo_pat + (pose ? 288 : 0) + dy; axo_all(); }
void ring(u8 y, u8 x, u8 colour) {
	u8 i, *s = spr;
	for (i = 0; i < 16; i++) if (i != 5 && i != 6 && i != 9 && i != 10) { *s++ = y + (i & 12) * 4; *s++ = x + (i & 3) * 16; *s++ = i << 2; *s++ = colour; }
}
/* The module's memory takes the place of the console's kilobyte, stack and all:
   every byte is read on one side and written on the other. */
static void swap(void) __naked {
__asm
	ld hl, #0x7000
	ld de, #0x0400
1$:	xor a
	out (0x53), a
	ld b, (hl)
	inc a
	out (0x53), a
	ld (hl), b
	inc hl
	dec de
	ld a, d
	or e
	jr nz, 1$
	ret
__endasm; }
u8 more_ram(void) {
	volatile u8 *p = (volatile u8 *)0x2000, *q = (volatile u8 *)0x5000;
	swap(); *p = 0x5A; *q = 0xA5; if (*p != 0x5A || *q != 0xA5) return 0; *p = 0xA5; if (*p != 0xA5 || *q != 0xA5) return 0;
	ay = 1; music_more(); return 1;
}
