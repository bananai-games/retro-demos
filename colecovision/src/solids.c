/* Solids with filled faces: turned, lit, drawn in the module's memory, sent to the screen. */
#include "engine.h"
#define BUF 0x2800                      /* 15 columns of 128 lines */
#define XL ((u8 *)0x2600)
#define XR ((u8 *)0x2700)
/* Pages of the module's memory, by x or by y: the right mask, the column, its
   address in two parts, the left mask; then the twelve tones. */
#define PG(n) ((u8 *)(0x3000 + ((n) << 8)))
#define WHERE ((u16 *)0x2400)
typedef signed char i8;
#define MUL(a, b) ((int)sq[(u8)((a) + (b))] - (int)sq[(u8)((a) - (b))])   /* twice a*b/62 */
static u8 f_y, f_n, f_s; static i8 m[9]; static u8 px[12], py[12];
static u16 e_x; static int e_d; static u8 *e_to; static u8 e_n;
static u16 keep; static u8 bx0[2], bx1[2], by0[2], by1[2], nx0, nx1, ny0, ny1;
void clear(void) __naked {
__asm
	ld (_keep), sp
	ld sp, #0x2F80
	ld hl, #0
	ld b, #240
2$:	push hl
	push hl
	push hl
	push hl
	djnz 2$
	ld sp, (_keep)
	ret
__endasm; }
/* An edge: x at every line. */
void edge(void) __naked {
__asm
	ld hl, (_e_x)
	ld bc, (_e_d)
	ld de, (_e_to)
	ld a, (_e_n)
1$:	.db 0x08
	ld a, h
	ld (de), a
	inc e
	add hl, bc
	.db 0x08
	dec a
	jp nz, 1$
	ret
__endasm; }
void spans(void) __naked {
__asm
	ld a, (_f_y)
	ld e, a
1$:	ld d, #0x26
	ld a, (de)
	ld l, a
	inc d
	ld a, (de)
	ld h, a
	sub a, l
	jr c, 9$
	jr z, 9$
	dec h
	ld c, h
	ld b, #0x30
	ld a, (bc)
	push af			; the right end
	inc b
	ld a, (bc)
	ld h, a
	ld c, l
	ld a, (bc)
	sub a, h
	ld d, a			; how many columns, below nothing
	inc b
	ld a, (bc)
	ld h, a
	inc b
	ld a, (bc)
	or a, e
	ld l, a
	inc b
	ld a, (bc)
	push af			; the left end
	ld a, (_f_s)
	ld b, a
	ld c, e
	ld a, (bc)
	ld c, a
	ld a, d
	ld d, c			; the dots
	pop bc
	ld c, b
	neg
	ld b, a
	jr z, 5$
	ld a, (hl)
	xor a, d
	and a, c
	xor a, d
	ld (hl), a
	ld a, l
	xor a, #0x80
	ld l, a
	jp m, 2$
	inc h
2$:	dec b
	jr z, 4$
3$:	ld (hl), d
	ld a, l
	xor a, #0x80
	ld l, a
	jp m, 6$
	inc h
6$:	djnz 3$
4$:	pop af
	ld c, a
	jr 7$
5$:	pop af
	or a, c
	ld c, a
7$:	ld a, (hl)
	xor a, d
	and a, c
	xor a, d
	ld (hl), a
9$:	inc e
	ld hl, #_f_n
	dec (hl)
	jr nz, 1$
	ret
__endasm; }
/* dx * 65536/dy, the middle 16 bits */
static u8 q_a; static u16 q_b, q_r;
void slope(void) __naked {
__asm
	ld a, (_q_a)
	ld de, (_q_b)
	ld hl, #0
	ld c, l
	ld b, #8
1$:	add hl, hl
	rl c
	rlca
	jr nc, 2$
	add hl, de
	jr nc, 2$
	inc c
2$:	djnz 1$
	ld l, h
	ld h, c
	ld (_q_r), hl
	ret
__endasm; }
void side(u8 a, u8 b) {
	u8 ya = py[a], yb = py[b], xa, xb; u8 *t = XR;    /* going down: the right side */
	if (ya == yb) return;
	if (ya > yb) { u8 k = ya; ya = yb; yb = k; k = a; a = b; b = k; t = XL; }
	xa = px[a]; xb = px[b]; e_n = yb - ya; q_b = rec[e_n];
	if (xb >= xa) { q_a = xb - xa; if (e_n == 1) e_d = 0; else { slope(); e_d = q_r; } } else { q_a = xa - xb; if (e_n == 1) e_d = 0; else { slope(); e_d = -(int)q_r; } }
	e_x = ((u16)xa << 8) + 128; e_to = t + ya; edge();
}
static const u8 *up; static u8 up_n;
void send(void) __naked {
__asm
	ld hl, (_up)
	ld a, (_up_n)
	ld b, a
	ld c, #0xBE
1$:	outi
	nop
	jr nz, 1$
	ld (_up), hl
	ret
__endasm; }
void turnto(u8 a, u8 b, u8 c) {
	i8 sa = SIN(a) >> 1, ca = SIN(a + 64) >> 1, sb = SIN(b) >> 1, cb = SIN(b + 64) >> 1, sc = SIN(c) >> 1, cc = SIN(c + 64) >> 1, k, q;
#define M(x, y) ((i8)(MUL(x, y) >> 1))
#define TRIM(v) { if (v > 62) v = 62; else if (v < -62) v = -62; }
	TRIM(sa) TRIM(ca) TRIM(sb) TRIM(cb) TRIM(sc) TRIM(cc)
	k = M(sa, sb); q = M(ca, sb);
	m[0] = M(cb, cc); m[1] = M(k, cc) - M(ca, sc); m[2] = M(q, cc) + M(sa, sc);
	m[3] = M(cb, sc); m[4] = M(k, sc) + M(ca, cc); m[5] = M(q, sc) - M(sa, cc);
	m[6] = -sb; m[7] = M(sa, cb); m[8] = M(ca, cb);
	for (k = 0; k < 9; k++) TRIM(m[k])
}
void draw(const u8 *v, const u8 *f, u8 size) {
	u8 half = *f++, n = *f++, i; i8 lx, ly, lz;
	const i8 *p = (const i8 *)v;
	for (i = 0; i < half; i++, p += 3) {
		int x = MUL(m[0], p[0]) + MUL(m[1], p[1]) + MUL(m[2], p[2]), y = MUL(m[3], p[0]) + MUL(m[4], p[1]) + MUL(m[5], p[2]), z = MUL(m[6], p[0]) + MUL(m[7], p[1]) + MUL(m[8], p[2]);
		i8 k, X = x >> 1, Y = y >> 1; TRIM(X) TRIM(Y)
		if (z > 124) z = 124; if (z < -124) z = -124;
		k = M((i8)persp[(u8)z], (i8)size); px[i] = 60 + (MUL(X, k) >> 1); py[i] = 64 + (MUL(Y, k) >> 1);
		k = M((i8)persp[(u8)-z], (i8)size); px[i + half] = 60 - (MUL(X, k) >> 1); py[i + half] = 64 - (MUL(Y, k) >> 1);
	}
	poll();
	nx0 = ny0 = 255; nx1 = ny1 = 0; for (i = 0; i < half << 1; i++) { u8 a = px[i], b = py[i]; if (a < nx0) nx0 = a; if (a > nx1) nx1 = a; if (b < ny0) ny0 = b; if (b > ny1) ny1 = b; }
	/* the light, seen from the solid: over the left shoulder */
	lx = (-(m[0] >> 1) - (m[3] >> 1) + (m[6] >> 1) + (m[6] >> 2)); ly = (-(m[1] >> 1) - (m[4] >> 1) + (m[7] >> 1) + (m[7] >> 2)); lz = (-(m[2] >> 1) - (m[5] >> 1) + (m[8] >> 1) + (m[8] >> 2));
	TRIM(lx) TRIM(ly) TRIM(lz)
	for (i = 0; i < n; i++) {
		const i8 *q = (const i8 *)f; u8 c = f[3], j, lo, hi; int d;
		f += 4;
		/* its winding on the screen says whether it looks at us */
		{ u8 a = f[0], b = f[1], g = f[2]; int A = (int)px[b] - px[a], B = (int)py[b] - py[a], C = (int)px[g] - px[a], D = (int)py[g] - py[a];
		A >>= 1; B >>= 1; C >>= 1; D >>= 1;
		if (MUL((i8)A, (i8)D) <= MUL((i8)B, (i8)C)) { f += c + 1; continue; } }
		d = MUL(lx, q[0]) + MUL(ly, q[1]) + MUL(lz, q[2]);
		d = (d >> 4) + 4; if (d < 0) d = 0; if (d > 11) d = 11; f_s = 0x35 + (u8)d;
		lo = 255; hi = 0;
		for (j = 0; j < c; j++) { u8 y = py[f[j]]; if (y < lo) lo = y; if (y > hi) hi = y; side(f[j], f[j + 1]); }
		f += c + 1;
		poll(); if (hi > lo) { f_y = lo; f_n = hi - lo; spans(); }
		poll();
	}
}
static void colours(u8 kind) {
	static const u8 ramp[3][8] = { { 0x71, 0x71, 0x51, 0x51, 0x51, 0xD1, 0xD1, 0xD1 }, { 0xF1, 0xB1, 0xB1, 0x91, 0x91, 0x81, 0x81, 0x61 }, { 0xF1, 0x71, 0x71, 0x31, 0x31, 0x21, 0x21, 0xC1 } };
	u8 s, c, r;
	for (s = 0; s < 2; s++) for (c = 0; c < 15; c++) {
		at(0x2000 + ((u16)(s * 60 + (c << 2)) << 3)); for (r = 0; r < 4; r++) { u8 k = ramp[kind][r >> 1]; fill(k, 8); }
		at(0x2800 + ((u16)(s * 120 + (c << 3)) << 3)); for (r = 4; r < 12; r++) { u8 k = ramp[kind][r >> 1]; fill(k, 8); }
		at(0x3000 + ((u16)(s * 60 + (c << 2)) << 3)); for (r = 12; r < 16; r++) { u8 k = ramp[kind][r >> 1]; fill(k, 8); }
		poll();
	}
}
void solids(void) {
	u8 i, c, set = 0, kind = 255; u16 t, left; u8 *s;
	static const u8 *const V[3] = { cube_v, octa_v, icosa_v }, *const F[3] = { cube_f, octa_f, icosa_f };
	static const char *const name[3] = { "    CUBE  -  6 FACES    ", " OCTAHEDRON  -  8 FACES ", "ICOSAHEDRON  -  20 FACES" };
	screen_off(); at(0); fill(0, 0x1800); at(0x2000); fill(0x11, 0x1800);
	letters(0, 120, 0xF1); letters(2, 120, 0x71);
	for (i = 0; i < 128; i++) {
		PG(0)[i] = masks[8 + (i & 7)]; PG(1)[i] = i >> 3; PG(2)[i] = 0x28 + (i >> 4); PG(3)[i] = (i & 8) << 4; PG(4)[i] = masks[i & 7];
		for (c = 0; c < 12; c++) PG(5 + c)[i] = tone[(c << 3) + (i & 7)]; if (!(i & 7)) poll();
	}
	for (i = 0; i < 2; i++) for (c = 0; c < 15; c++) { u16 *a = WHERE + (i ? 45 : 0) + c * 3; /* a column's three pieces */
		a[0] = (u16)(i * 60 + (c << 2)) << 3; a[1] = 0x800 - 32 + ((u16)(i * 120 + (c << 3)) << 3); a[2] = 0x1000 - 96 + ((u16)(i * 60 + (c << 2)) << 3); }
	for (i = 0; i < 2; i++) { bx0[i] = 0; bx1[i] = 14; by0[i] = 0; by1[i] = 15; }
	for (page = 0; page < 2; page++) {
		base = page ? 0x1C00 : 0x1800; at(base); fill(255, 768); text(1, 4, "EVERY FACE DRAWN LIVE", 120, 255);
		for (i = 0; i < 16; i++) { at(base + ((u16)(i + 4) << 5) + 8); for (c = 0; c < 15; c++) VD = i < 4 ? page * 60 + (c << 2) + i : i < 12 ? page * 120 + (c << 3) + i - 4 : page * 60 + (c << 2) + i - 12; }
	}
	s = spr;
	for (i = 0; i < 3; i++) { s[2] = (20 + i) << 2; s[3] = i ? (i == 1 ? 9 : 15) : 8; s += 4; }
	for (i = 0; i < 24; i++) { s[0] = 32 + i * 6; s[1] = rnd(); s[2] = 27 << 2; s[3] = i & 1 ? 15 : i & 2 ? 7 : 5; s += 4; }
	*s = 208; page = 1; base = 0x1C00; reg(2, 6); poll();
	for (;;) {
		u8 k, size; u16 in, leave;
		left = end - clock; if (left > 60000 || left < 8) break;
		t = clock - start; /* five bars, four, three */
		if (t < 640) { k = 0; in = t; leave = 640 - t; } else if (t < 1152) { k = 1; in = t - 640; leave = 1152 - t; } else { k = 2; in = t - 1152; leave = left; }
		if (k != kind) { kind = k; colours(k); for (i = 0; i < 2; i++) { base = i ? 0x1C00 : 0x1800; text(22, 4, name[k], 120, 255); } base = page ? 0x1C00 : 0x1800; }
		size = in < 56 ? 6 + in : leave < 56 ? leave + 6 : 62; if (k == 2 && size > 54) size = 54;
		set = page;
		clear(); poll(); turnto(t, (t >> 1) + (t >> 2), t >> 2); poll(); draw(V[k], F[k], size);
		{ u8 x0 = nx0 >> 3, x1 = nx1 >> 3, y0 = ny0 >> 3, y1 = ny1 >> 3, w; /* only where it is, or was in this screen */
		k = x0; if (bx0[set] < x0) x0 = bx0[set]; bx0[set] = k; k = x1; if (bx1[set] > x1) x1 = bx1[set]; bx1[set] = k;
		k = y0; if (by0[set] < y0) y0 = by0[set]; by0[set] = k; k = y1; if (by1[set] > y1) y1 = by1[set]; by1[set] = k;
		if (x1 > 14) x1 = 14; if (y1 > 15) y1 = 15;
		{ const u16 *a = WHERE + (set ? 45 : 0) + x0 * 3;
		for (c = x0; c <= x1; c++, a += 3) {
			for (w = y0; w <= y1;) {
				u8 lim = w < 4 ? 4 : w < 12 ? 12 : 16, n; if (lim > y1) lim = y1 + 1; n = lim - w;
				up = (u8 *)BUF + ((u16)c << 7) + (w << 3); up_n = n << 3;
				at(a[w < 4 ? 0 : w < 12 ? 1 : 2] + (w << 3));
				send(); w = lim;
			}
			if (!(c & 3)) poll();
		} } }
		s = spr;
		{ u8 a = t, y = 84 + (SIN(a) >> 1), x = 120 + (SIN(a + 64) >> 1) + (SIN(a + 64) >> 2); for (i = 0; i < 3; i++) { *s++ = y; *s++ = x; s += 2; } }
		{ u8 y = 32, a = 72 + nx0, w = nx1 - nx0;     /* the stars pass behind it */
		if (page) { s += 4; y += 6; }
		for (i = page; i < 24; i += 2) { u8 x = s[1] - 2 - (i & 6); s[1] = x; s[0] = y > (u8)(24 + ny0) && y < (u8)(24 + ny1) && (u8)(x - a) < w ? 193 : y; s += 8; y += 12; } }
		flip_now(); reg(1, 0xC2);
	}
	screen_off();
}
