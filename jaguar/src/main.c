/* The Jaguar's demo, the 68000's part: it reads the movements, places every solid for the eye, and
   keeps the list the object processor draws the screen from. The graphics processor does the rest. */
#include "where.h"
#include "assets.h"
typedef unsigned long u32; typedef unsigned short u16; typedef unsigned char u8; typedef short s16; typedef long s32;
#define W(a) (*(volatile u16 *)(a))
#define L(a) (*(volatile u32 *)(a))
#define AT(o) (MODELS + (o))
#define HALF(x) ((s16)(((x) << 2) >> 16))	/* a product of two 2.14, or of one and a length */
#define GPU_CTRL 0xF02114
#define SCREEN(n) (SCREENS + (n) * 0x25800UL)
enum { PACE = 3, WIDE = 320, TALL = 240, TOP = 26 };
typedef struct { u32 corners; u16 n, faces_n; u32 faces; u16 lit, reach; } Mesh;
typedef struct { s16 m[9]; s16 t[3]; } Place;
typedef struct { s16 eye[3], look[9], axo[3], yaw, pitch, roll, light, fog; } Step;
typedef struct { s16 x, y, size, halo; } Dot;
static volatile u32 now; static volatile s16 fresh = -1, dim; static volatile u16 back_x, back_y, dots_n[2]; static Dot dots[2][16]; static s16 shown;
static volatile u16 back_xs[2], back_ys[2]; u32 start_at, late, pictures;
static const s16 *const sines = (const s16 *)AT(SINES);
#define SIN(a) sines[(a) & 1023]
#define COS(a) sines[((a) + 256) & 1023]

/* ---- the screen's list, new at every picture, since drawing uses it up */
static u32 *op; static u32 op_at;
static void phrase(u32 hi, u32 lo) { *op++ = hi; *op++ = lo; op_at += 8; }
static void bitmap(u32 data, s16 x, s16 y, u16 w, u16 h, u32 pitch, u32 more, u16 sx, u16 sy)
{
	int scaled = sx != 0; u32 next; u32 dw = w >> 2;
	while (op_at & (scaled ? 31 : 15)) { *op++ = 0; *op++ = 0; op_at += 8; }
	next = (op_at + 16 + (scaled ? 16 : 0) + 31) & ~31UL;
	phrase(data >> 3 << 11 | next >> 11, (next >> 3) << 24 | (u32)h << 14 | (u32)(TOP + y * 2) << 3 | scaled);
	phrase(dw >> 4 | more, ((u32)(x + 16) & 0xfff) | 4UL << 12 | pitch << 15 | (pitch ? dw : 0) << 18 | dw << 28);
	if (scaled) phrase(0, 0x20UL << 16 | (u32)sy << 8 | sx);
}
#define CLEAR (1UL << 15)
#define ADDS (1UL << 14)
static void list(void)
{
	int i, n = shown; u32 at = OBJECTS; s16 x = -(s16)(back_x & 511);
	op = (u32 *)at; op_at = at;
	bitmap(AT(BACKDROP) + (u32)back_y * 512, x, 0, 256, 120, 1, 0, 0x40, 0x40); if (x < -192) bitmap(AT(BACKDROP) + (u32)back_y * 512, x + 512, 0, 256, 120, 1, 0, 0x40, 0x40);
	if (dim) bitmap(OBJECTS + 0xF00, 0, 0, 44, TALL, 0, ADDS, 0xF0, 0x20);
	bitmap(SCREEN(n), 0, 0, WIDE, TALL, 1, CLEAR, 0, 0);
	for (i = 0; i < dots_n[n]; i++) { Dot *d = &dots[n][i]; bitmap(d->halo ? AT(HALO) : AT(BUBBLE), d->x, d->y, 32, 32, 1, d->halo ? ADDS : CLEAR, d->size, d->size); }
	phrase(0, 4);
	for (i = 0; i < 4; i++) ((u16 *)(OBJECTS + 0xF00))[i] = (u8)dim;
}
/* ---- the song: what changes at this picture, told to the sound processor */
static const u8 *tune; static s16 singing;
static void sing(void)
{
	int n; if (!singing) return; n = tune[0]; tune += 2; if (tune > (const u8 *)AT(TUNE) + TUNE_LONG) { singing = 0; return; }
	for (; n; n--, tune += 8)
	{
		u32 v = 0xF1C000 + (tune[0] & 15) * 64UL, loud = (u32)tune[2] << 7;
		if (tune[0] >> 4 == 1)
		{
			const u32 *q = (const u32 *)AT(VOICES) + tune[1] * 4; u16 side = tune[3] >> 4;
			L(v + 8) = *(const u32 *)(tune + 4); L(v + 28) = (u32)(17 * (side > 7 ? 15 - side : 7) * 2) << 16 | (17 * (side < 8 ? side : 8) * 2); L(v + 36) = (tune[3] & 15) * 17;
			L(v + 52) = q[0]; L(v + 56) = q[1]; L(v + 60) = q[2]; L(v + 48) = 1;
		}
		L(v + 24) = loud;
	}
}
u16 vblank(void)	/* a new picture, or the graphics processor's word that it is done */
{
	u16 seen = W(0xF000E0) & 3; if (!(seen & 1)) return seen;
	now++; sing(); if (fresh >= 0) { shown = fresh; fresh = -1; back_x = back_xs[shown]; back_y = back_ys[shown]; }
	list(); W(0xF00020) = OBJECTS & 0xffff; W(0xF00022) = OBJECTS >> 16; return seen;
}

/* ---- solids */
static const Step *step; static u32 *line; static Place eye; static s16 lamp[3], sun[3] = { 5200, -12500, 9000 }, bright, dull, reach;
static void turn(s16 *m, u16 x, u16 y, u16 z)	/* about z, then x, then y */
{
	s16 a = COS(x), b = SIN(x), c = COS(y), d = SIN(y), e = COS(z), f = SIN(z), bd = HALF((s32)b * d), bc = HALF((s32)b * c);
	m[0] = HALF((s32)c * e + (s32)bd * f); m[1] = HALF((s32)bd * e - (s32)c * f); m[2] = HALF((s32)d * a);
	m[3] = HALF((s32)a * f); m[4] = HALF((s32)a * e); m[5] = -b;
	m[6] = HALF((s32)bc * f - (s32)d * e); m[7] = HALF((s32)d * f + (s32)bc * e); m[8] = HALF((s32)c * a);
}
static void times(s16 *o, const s16 *a, const s16 *b)
{
	int i, j;
	for (i = 0; i < 3; i++, a += 3) for (j = 0; j < 3; j++) *o++ = HALF((s32)a[0] * b[j] + (s32)a[1] * b[j + 3] + (s32)a[2] * b[j + 6]);
}
static void through(const s16 *m, s16 x, s16 y, s16 z, s16 *o) { int i; for (i = 0; i < 3; i++, m += 3) o[i] = HALF((s32)m[0] * x + (s32)m[1] * y + (s32)m[2] * z); }
static void scaled(s16 *m, s16 k) { int i; for (i = 0; i < 9; i++) m[i] = HALF((s32)m[i] * k); }
static void put(int which, const s16 *m, const s16 *t, const s16 *own)	/* m, t for the eye; own: for the light, in the world */
{
	const Mesh *q = (const Mesh *)AT(MESHES) + which; s16 r = q->reach, side = (t[2] >> 1) + (t[2] >> 3) + r + (r >> 2), high = (t[2] >> 1) + r + (r >> 3); u32 *p = line; int i;
	if (t[2] < 40 - r || t[2] > 2700 + r || t[0] > side || t[0] < -side || t[1] > high || t[1] < -high) return;
	*p++ = q->corners; *p++ = q->n; *p++ = q->faces; *p++ = q->faces_n; *p++ = q->lit | (reach ? 2 : 0);
	for (i = 0; i < 4; i++) *p++ = *(const u32 *)(m + i * 2);
	*p++ = (u32)(u16)m[8] << 16; for (i = 0; i < 3; i++) *p++ = t[i];
	if (own) { s16 l[3]; for (i = 0; i < 3; i++) l[i] = ((s32)HALF((s32)own[i] * sun[0] + (s32)own[i + 3] * sun[1] + (s32)own[i + 6] * sun[2]) * bright) >> 13; *p++ = (u32)(u16)l[0] << 16 | (u16)l[1]; *p++ = (u32)(u16)l[2] << 16 | (u16)dull; }
	else { *p++ = 0; *p++ = 0; }
	line = p;
}
static void solid(int which, const Place *w)
{
	s16 m[9], t[3]; times(m, eye.m, w->m); through(eye.m, w->t[0] - eye.t[0], w->t[1] - eye.t[1], w->t[2] - eye.t[2], t); put(which, m, t, w->m);
}
static void limb(int which, const Place *w, s16 x, s16 y, s16 z, u16 ax, u16 ay, u16 az, s16 k)
{
	Place p; s16 r[9], t[3]; int i; turn(r, ax, ay, az); if (k) scaled(r, k);
	times(p.m, w->m, r); through(w->m, x, y, z, t); for (i = 0; i < 3; i++) p.t[i] = w->t[i] + t[i]; solid(which, &p);
}
static void axolotl(u16 t)
{
	static const s16 gill[3][4] = { { 42, 7, 148, 14600 }, { 27, 7, 51, 16384 }, { 8, 7, -46, 13480 } };
	Place w; int i; s16 g = SIN(t * 9) >> 10, s = SIN(t * 14), u = s >> 7, l = SIN(t * 14 + 200) >> 8;
	turn(w.m, -step->pitch, step->yaw + 512, step->roll); for (i = 0; i < 3; i++) w.t[i] = step->axo[i];
	solid(AXO, &w);
	for (i = 0; i < 3; i++) { s16 x = i ? i == 1 ? 40 : 49 : 45; limb(GILL, &w, x, -gill[i][0], gill[i][1], 0, 0, -(gill[i][2] + g), gill[i][3]); limb(GILL_L, &w, -x, -gill[i][0], gill[i][1], 0, 0, gill[i][2] + g, gill[i][3]); }
	limb(ARM, &w, 24, 21, -13, 0, 30 + (u >> 1), 40 - u, 0); limb(ARM_L, &w, -24, 21, -13, 0, -30 - (u >> 1), -40 + u, 0);
	limb(LEG, &w, 17, 38, 0, 60 + l, 0, 0, 0); limb(LEG, &w, -17, 38, 0, 60 - l, 0, 0, 0); limb(TAIL, &w, 0, 34, 13, 0, SIN(t * 11) >> 8, 0, 0);
}
static const s16 boss_at[3] = { BOSS_AT };
static void world(u32 t)
{
	Place p; int i; const s16 *c = (const s16 *)AT(CHUNKS); static const s16 as_is[9] = { 16384, 0, 0, 0, 16384, 0, 0, 0, 16384 };
	for (i = 0; i < 9; i++) p.m[i] = as_is[i];
	for (i = 0; i < CHUNKS_N; i++, c += 4) { p.t[0] = c[0]; p.t[1] = c[1]; p.t[2] = c[2]; { s16 v[3]; through(eye.m, p.t[0] - eye.t[0], p.t[1] - eye.t[1], p.t[2] - eye.t[2], v); put((v[2] > (t > 640 ? 700 : 1300) || v[2] < -900 ? FAR_CANYON_0 : CANYON_0) + i, eye.m, v, 0); } }
	if (t < 800) for (i = 0; i < 5; i++)
	{
		u16 a = t * 9 + i * 520; s16 k = a % 2600, far; p.t[0] = step->axo[0] + ((i & 1) ? 170 : -190) + (SIN(t * 3 + i * 300) >> 9); p.t[1] = step->axo[1] - 90 + (i * 53 & 127) + (SIN(t * 4 + i * 170) >> 10); p.t[2] = step->axo[2] - 1900 + k;
		if (t > 560 && p.t[2] > step->axo[2] + 500) continue;
		far = p.t[2] - eye.t[2]; if (far < 0) far = -far; solid(far > 700 ? FAR_SHOAL_0 + (i % 3) * 3 : SHOAL_0 + (i % 3) * 3 + ((t + i * 5) >> 3 & 1), &p);
	}
	axolotl(t);
	if (t > 640)
	{
		s16 up = SIN(t * 5) >> 9; turn(p.m, 0, 0, SIN(t * 4) >> 9); p.t[0] = boss_at[0]; p.t[1] = boss_at[1] + up; p.t[2] = boss_at[2]; 
		{ s16 b = bright, d = dull; bright = reach >> 3; dull = reach >> 6; if (bright > 130) bright = 130; if (t > 700) solid(BOSS, &p); bright = b; dull = d; }
	}
	if (t > 9 * 112 - 40)
	{
		static const u8 word[7] = { LETTER_A, LETTER_X, LETTER_O, LETTER_N, LETTER_E, LETTER_O, LETTER_N }; s16 keep = reach, b = bright, d = dull; reach = 0; bright = 80; dull = 165; sun[2] = -9000;
		for (i = 0; i < 7; i++)
		{
			s16 a = t - (9 * 112 - 40) - i * 9, m[9], v[3], far; if (a < 0) continue; far = a < 56 ? 56 - a : 0;
			turn(m, 0, far * 4 + (SIN(t * 5 + i * 60) >> 8), 0); v[0] = (i - 3) * 62 + (i > 2 ? 12 : -14); v[1] = -100 - (far * far >> 3) + (SIN(t * 7 + i * 90) >> 11); v[2] = 440 + far * 12; put(word[i], m, v, m);
		}
		reach = keep; bright = b; dull = d; sun[2] = 9000;
	}
}
static void bubbles(u32 t, int n)
{
	int i, k = 0; for (i = 0; i < 11; i++)
	{
		u16 q = i * 7919, a = t * (3 + (i & 1)) + (q & 1023); s16 w[3], v[3], sz; w[0] = step->axo[0] + (q % 420) - 210 + (SIN(a * 5) >> 10) - eye.t[0]; w[1] = step->axo[1] + 230 - a % 460 - eye.t[1]; w[2] = step->axo[2] + (q >> 5) % 460 - 230 - eye.t[2]; through(eye.m, w[0], w[1], w[2], v);
		if (v[2] < 70) continue;
		sz = 256 * (13 + (i & 3) * 5) / v[2]; if (sz < 2 || sz > 100) continue;
		{ s16 x = 160 + (s32)v[0] * 256 / v[2] - (sz >> 1), y = 120 + (s32)v[1] * 256 / v[2] - (sz >> 1); if (x < -sz || x > 320 || y < 0 || y > 236 - sz) continue; dots[n][k].x = x; dots[n][k].y = y; dots[n][k].size = sz; dots[n][k].halo = 0; k++; }
	}
	if (reach && lamp[2] > 200)
	{
		Dot *d = &dots[n][k]; i = (s32)(reach >> 1) * 140 / lamp[2] + 30; if (i > 220) i = 220; d->size = i; d->x = 160 + (s32)lamp[0] * 256 / lamp[2] - (i >> 1); d->y = 120 + (s32)lamp[1] * 256 / lamp[2] - (i >> 1); d->halo = 1; if (d->y >= 0 && d->y < 236 - i && d->x > -i && d->x < 320) k++;
	}
	dots_n[n] = k;
}
static void prepare(u32 t, int n)
{
	int i; s16 v; step = (const Step *)AT(TRACK) + t; for (i = 0; i < 9; i++) eye.m[i] = step->look[i]; for (i = 0; i < 3; i++) eye.t[i] = step->eye[i];
	line = (u32 *)(LISTS + n * 0x1800UL); v = step->light; bright = 50 + (v >> 1); dull = 58 + v - (v >> 2);
	reach = t < 7 * 112 ? 0 : (t - 7 * 112) * 14 > 1500 ? 1500 : (t - 7 * 112) * 14; if (reach && reach < 700 && (t >> 2 & 3) == 1) reach >>= 2;
	{ s16 a = boss_at[0] - 24, b = boss_at[1] - 239 + (SIN(t * 5) >> 9), c = boss_at[2] - 203; through(eye.m, a - eye.t[0], b - eye.t[1], c - eye.t[2], lamp); }
	world(t); *line = 0; bubbles(t, n);
	{ s16 a = step->look[6], b = step->look[8]; s32 yaw = b > 0 ? (s32)a * 160 / (b > 6000 ? b : 6000) : -(s32)a * 160 / (b < -6000 ? -b : 6000) + 256; back_xs[n] = yaw & 511; v = 30 + (step->look[7] >> 8); back_ys[n] = v < 0 ? 0 : v > 170 ? 170 : v; }
}
static void draw(int n)
{
	volatile u32 *p = (volatile u32 *)PARAM; p[0] = SCREEN(n); p[1] = step->fog; p[2] = 32767 / (2500 - step->fog) * 2 ; p[3] = step->light; p[4] = lamp[0]; p[5] = lamp[1]; p[6] = lamp[2]; p[7] = reach; p[8] = LISTS + n * 0x1800UL;
	L(DONE) = 0; L(0xF02110) = 0xF03000; L(GPU_CTRL) = 1;
}
/* sleep, off the bus, until an interrupt makes it so */
#define UNTIL(x) for (;;) { __asm__ volatile("move #0x2700,%sr"); if (x) { __asm__ volatile("move #0x2000,%sr"); break; } __asm__ volatile("stop #0x2000"); }
static void copy(u32 to, const u32 *from, u32 bytes) { volatile u32 *p = (volatile u32 *)to; for (bytes = (bytes + 3) >> 2; bytes; bytes--) *p++ = *from++; }
void start(void)
{
	extern const u32 gpu_code[], gpu_code_end[], dsp_code[], dsp_code_end[], assets[]; int n = 0; u32 t, last = 0; 
	L(GPU_CTRL) = 0; L(0xF1A114) = 0;
	copy(MODELS, assets, COPIED); copy(HUES, assets + TINTS / 4, TINTS_N); copy(0xF03000, gpu_code, (u32)gpu_code_end - (u32)gpu_code);
	{ volatile u32 *p = (volatile u32 *)ECHO; int i; for (i = 0; i < 0x2000; i++) *p++ = 0; }
	copy(0xF1B000, dsp_code, (u32)dsp_code_end - (u32)dsp_code); L(0xF1A110) = 0xF1B000; L(0xF1A114) = 1;
	L(SKIN) = AT(SKINS); L(0xF02100) = 0;
	W(0xF00038) = 123; W(0xF0003A) = 123; W(0xF0003C) = 1727; W(0xF00046) = TOP; W(0xF00048) = 0xffff; W(0xF0004E) = 507; W(0xF00058) = 0; W(0xF0002A) = 0;
	list(); W(0xF00020) = OBJECTS & 0xffff; W(0xF00022) = OBJECTS >> 16; W(0xF000E2) = 0; W(0xF000E0) = 0x1F03; 
	__asm__ volatile("move #0x2000,%sr"); shown = 1; prepare(0, 0); draw(0); prepare(PACE, 1); UNTIL(L(DONE))
	fresh = 0; UNTIL(fresh < 0)
	W(0xF00028) = 0x6C1; start_at = now; tune = (const u8 *)AT(TUNE); singing = 1; n = 1; t = PACE;
	for (;;)
	{
		draw(n); { u32 next = t + PACE, real = now - start_at + PACE; if (next < real) { late++; next = real; } if (next > FINISH) next = FINISH; prepare(next, n ^ 1);
		UNTIL(L(DONE))
		UNTIL(now - last >= PACE - 1 && now - start_at + 1 >= t)
		{ const Step *s = (const Step *)AT(TRACK) + t; dim = s->light - 118; } fresh = n; UNTIL(fresh < 0)
		last = now; pictures++; t = next; n ^= 1; }
	}
}
