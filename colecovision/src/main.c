/* One scene for the ColecoVision: an axolotl in a bubble, inside a tunnel of
   light. Z80 at 3.58 MHz, 1 KB of RAM, 32 KB of cartridge.

   Two screens of names are kept (0x1800, 0x1C00): one is shown while the other
   is written, all 768 cells, every frame. */
#include "data.h"
typedef unsigned char u8; typedef unsigned int u16;
__sfr __at 0xBE VD; __sfr __at 0xBF VC; __sfr __at 0xFF SND;

static u8 vdp1, late;                  /* late: frames that did not make it */
static u16 now;                        /* the frame of the scene */
static u8 page, turn, shown;           /* the hidden screen, the tunnel's step, rows open */
static u8 *g_from; static u16 g_n; static u8 g_add;
static u8 spr[128];

static void reg(u8 r, u8 v) { VC = v; VC = r | 0x80; }
static void at(u16 a) { VC = (u8)a; VC = (u8)(a >> 8) | 0x40; }

/* g_n bytes from g_from to the screen's memory; 34 T a byte, never too fast. */
static void copy(void) __naked {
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

/* The tunnel: every byte of the map, plus the step. 32 T a cell; the video
   chip takes one byte every 28.6 T while it draws. */
static void tunnel(void) __naked {
__asm
	ld hl, (_g_from)
	ld a, (_g_add)
	ld c, a
	ld a, (_g_n)
	ld b, a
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

/* The same, for g_n bytes: a letter's row. */
static void span(void) __naked {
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

static void fill(u8 v, u16 n) { while (n--) VD = v; }
static void put(const u8 *p, u16 n) { g_from = (u8 *)p; g_n = n; copy(); }

#define SPARE(n) ((u8)(((n) & 15) << 4 | (14 + ((n) >> 4))))
#define DARK SPARE(31)

static void load(void) {
	static const u8 *const pats[3] = { tile_pat0, tile_pat1, tile_pat2 };
	static const u8 *const cols[3] = { tile_col0, tile_col1, tile_col2 };
	u8 t, p, i;
	for (t = 0; t < 3; t++) {
		u16 base = (u16)t << 11;
		for (p = 0; p < 16; p++) {
			u16 o = (u16)p * 112;
			at(base + ((u16)p << 7)); put(pats[t] + o, 112); fill(0, 16);
			at(0x2000 + base + ((u16)p << 7)); put(cols[t] + o, 112); fill(0x11, 16);
		}
	}
	for (i = 0; i < 16; i++) {                      /* the letters' bubbles, above */
		at((u16)SPARE(i) << 3); put(bub_pat + (i << 3), 8);
		at(0x2000 + ((u16)SPARE(i) << 3)); put(bub_col + (i << 3), 8);
	}
	for (i = 0; i < CHARS; i++) {                   /* the words' letters, below */
		at(0x1000 + ((u16)SPARE(i) << 3)); put(font + (i << 3), 8);
		at(0x3000 + ((u16)SPARE(i) << 3)); fill(0xF1, 8);
	}
	at(0x3800); put(sprites, sizeof sprites);
}

/* The axolotl, moved up or down by whole rows of pixels: a column of it is one
   run of bytes, so the bob is only where the run starts. All of it, 480 bytes,
   goes while the beam is going back up: 16 T a byte is too fast otherwise. */
static const u8 *g_axo;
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
	ld de, #_axo_at
	call _axo_part
	ld hl, (_g_axo)
	ld bc, #576
	add hl, bc
	ld (_g_axo), hl
	jp _axo_part
__endasm; }
static void axolotl(u8 pose, u8 dy) { g_axo = axo_pat + (pose ? 288 : 0) + dy; axo_all(); }

/* The sprites, also on the way up. */
static void sprites_up(void) __naked {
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

/* ---- sound ---------------------------------------------------------- */
static const u16 notes[] = { 0, /* 1.. : A2 C3 D3 E3 F3 G3 A3 B3 C4 D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5 B5 C6 */
	1017, 855, 762, 679, 641, 571, 508, 453, 428, 381, 339, 320, 285, 254, 226, 214, 190, 170, 160, 143, 127, 113, 107 };
static const u8 bass[4] = { 1, 5, 2, 6 };             /* Am F C G */
static const u8 arps[4][4] = { {7,9,11,14}, {5,7,9,12}, {9,11,13,16}, {6,8,10,13} };
static const u8 lead[64] = { 18,0,0,16, 0,0,14,0, 16,0,18,0, 21,0,0,0,  19,0,0,18, 0,0,16,0, 14,0,16,0, 14,0,0,0,
	20,0,0,18, 0,0,16,0, 18,0,20,0, 23,0,0,0,  22,0,20,0, 17,0,20,0, 22,0,0,0, 20,0,15,0 };
static u8 v0, v1, v2, v3;
static void tone(u8 ch, u8 n) { u16 p = notes[n]; SND = 0x80 | ch << 5 | (p & 15); SND = p >> 4; }
static void music(void) {
	u8 beat = now & 7;
	if (!beat) {
		u16 row = now >> 3; u8 bar = (row >> 4) & 3, s = row & 15;
		tone(1, arps[bar][s & 3]); v1 = 5;
		if (!(s & 3) || s == 10) { tone(0, bass[bar] + ((s & 4) ? 7 : 0)); v0 = 2; }
		if (row >= 32) {
			u8 n = lead[row & 63]; if (n) { tone(2, n); v2 = 1; }
			if (!(s & 1)) { SND = (s & 7) == 4 ? 0xE5 : 0xE4; v3 = (s & 7) == 4 ? 3 : 8; }
		}
	} else {
		if (!(now & 3)) { if (v0 < 15) v0++; if (v1 < 15) v1 += 1; }
		if (beat == 4 && v2 < 12) v2++;
		if (v3 < 15 && (now & 1)) v3 += 2; if (v3 > 15) v3 = 15;
	}
	SND = 0x90 | v0; SND = 0xB0 | v1; SND = 0xD0 | v2; SND = 0xF0 | v3;
}

/* ---- the scene ------------------------------------------------------- */
#define POP 720
#define END 1260
static const u8 bubble_at[14][4] = {   /* column, phase, size, sway */
	{ 20,0,0,3 },{ 60,40,1,2 },{ 205,90,2,3 },{ 236,130,0,1 },{ 38,170,2,2 },{ 180,210,1,3 },{ 84,250,0,2 },
	{ 225,20,1,2 },{ 12,110,1,1 },{ 160,150,0,3 },{ 48,220,1,1 },{ 212,240,0,2 },{ 30,75,0,1 },{ 190,55,1,1 } };

static void ring(u8 bob) {                      /* twelve sprites round a hole */
	u8 i, *s = spr;
	for (i = 0; i < 16; i++) if (i != 5 && i != 6 && i != 9 && i != 10) {
		*s++ = 61 + (i & 12) * 4 + bob; *s++ = 96 + (i & 3) * 16; *s++ = i << 2; *s++ = 7;
	}
}
static u8 rise[14]; static int fx[24], fy[24];
static void bubbles(void) {
	u8 i, *s = spr + 48; const u8 *b = bubble_at[0];
	for (i = 0; i < 14; i++, b += 4, s += 4) { rise[i] = b[1]; s[0] = 193; s[2] = (16 + b[2]) << 2; s[3] = b[2] == 2 ? 15 : 7; }
}
static void actors(void) {
	u8 i, *s;
	if (now < POP) {
		/* Seven of the fourteen a frame, each moving two frames' worth. */
		const u8 *b = bubble_at[0]; u8 *r = rise; s = spr + 48;
		if (now & 1) { b += 28; r += 7; s += 28; }
		for (i = 7; i; i--) {
			u8 y = *r - (b[2] ? 4 : 2); *r++ = y;
			*s++ = y >= 192 ? 193 : y;
			*s++ = b[0] + (sine[(y >> 1) & 63] >> 4);
			s += 2; b += 4;
		}
		s = spr + 104;
		if (now > POP - 60 && !(now & 3)) { u8 c = now & 4 ? 15 : 7; for (i = 3; i < 48; i += 4) spr[i] = c; }
	} else {                                 /* it bursts: drops in every direction */
		u16 k = now - POP; s = spr;
		if (!k) for (i = 0; i < 24; i++) { fx[i] = (120 << 6) + fly[i << 1] * 4; fy[i] = (88 << 6) + fly[(i << 1) + 1] * 4; }
		if (k < 64) {                         /* twelve a frame, two frames' worth */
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

void main(void) {
	u8 map = 0, i, bob = 2, pose = 0, fresh; u16 base;
	SND = 0x9F; SND = 0xBF; SND = 0xDF; SND = 0xFF;
	reg(0, 2); reg(1, 0x82); reg(2, 6); reg(3, 0xFF); reg(4, 3); reg(5, 0x36); reg(6, 7); reg(7, 1);
	v0 = v1 = v2 = v3 = 15;
	load(); axolotl(0, 2); ring(2); fresh = 0;
	bubbles();
	at(0x1800); fill(DARK, 768); at(0x1C00); fill(DARK, 768);
	at(0x1B00); VD = 208;
	i = VC; 
	for (;;) {
		/* The hidden screen. */
		base = page ? 0x1C00 : 0x1800;
		shown = now < 192 ? now >> 4 : 12;
		g_add = turn << 4;
		if (shown) {
			u8 top = 12 - shown;
			at(base + ((u16)top << 5)); g_from = (u8 *)maps + (u16)map * 768 + ((u16)top << 5); g_n = shown << 1; tunnel();
		}
		{ const u8 *d = disc; g_add = 0;         /* the dark inside of the bubble, and who is in it */
		for (i = 0; i < 16; i += 2) {
			at(base + 256 + ((u16)i << 4) + runs[i]);
			g_from = (u8 *)d; g_n = runs[i + 1]; span(); d += runs[i + 1];
		} }
		if (now > POP + 24) {                    /* 1 KB, a letter at a time, its light going round */
			u8 n = now > POP + 56 ? 18 : now > POP + 40 ? 12 : 6; u16 to = base + 39;
			g_from = (u8 *)big; g_add = (u8)(now << 2) & 0xF0; g_n = n;
			for (i = 0; i < 7; i++) { at(to); span(); g_from += 18; to += 32; }
		}
		g_add = 0; g_n = 32;
		if (now > POP + 180) { at(base + 19 * 32); g_from = (u8 *)text0; span(); }
		if (now > POP + 260) { at(base + 21 * 32); g_from = (u8 *)text1; span(); }

		actors();

		if (VC & 0x80) late++;                   /* the frame was over already */
		else while (!(VC & 0x80));
		reg(2, page ? 7 : 6); page ^= 1;
		sprites_up();
		if (fresh) { axolotl(pose, bob); fresh = 0; }
		reg(7, now >= POP && now < POP + 4 ? 15 : 1);
		reg(1, now >= POP && now < POP + 3 ? 0x82 : 0xC2);
		if (now == POP) { SND = 0xE4; v3 = 0; }
		else music();

		now++;
		turn += now > 240 ? 1 : now & 1;
		if (!(now & 7)) { map = (map + 1) & 15; i = 2 + (sine[(now >> 1) & 63] >> 5);
			if (i != bob) { bob = i; fresh = 1; if (now < POP) ring(bob); }
			if (!(now & 31)) { pose ^= 1; fresh = 1; } }
		if (now == END) { now = 0; ring(bob); bubbles(); }
	}
}
