/* The Jaguar's demo, the 68000's part: it reads the movements, places every solid for the eye, and
   keeps the list the object processor draws the screen from. The graphics processor does the rest. */
#include "where.h"
#include "assets.h"
typedef unsigned long u32; typedef unsigned short u16; typedef unsigned char u8; typedef short s16; typedef long s32;
#define W(a) (*(volatile u16 *)(a))
#define L(a) (*(volatile u32 *)(a))
#define AT(o) (MODELS + (o))
extern const u8 assets[], more[];
#define IN_ROM(o) (more + (o))
#define HALF(x) ((s16)(((x) << 2) >> 16))	/* a product of two 2.14, or of one and a length */
#define GPU_CTRL 0xF02114
#define SCREEN(n) (SCREENS + (n) * 0x25800UL)
enum { PACE = 3, WIDE = 320, TALL = 240, TOP = 26 };
typedef struct { u32 corners; u16 n, faces_n; u32 faces; u16 lit, reach; u32 skin; } Mesh;
typedef struct { s16 m[9]; s16 t[3]; } Place;
/* What gen/stage.py writes, one every three pictures: the eye, the light, the lamp, the scenery, the figures. */
typedef struct { s16 eye[3], look[9], light, fog, lamp[3], reach, sun[3], bright, dull, set, near, back, back_x, back_y, dim, veil, n; } Row;
typedef struct { u16 what; s16 x, y, z; u16 turned_hi, turned_lo, how; } Item;	/* what: a solid, or SPRITE; turned: three times ten bits; how: size, and a little more light */
enum { SPRITE = 0x8000, OURS = 0x4000 };	/* OURS: placed before the eye, wherever it looks */
typedef struct { s16 x, y, size; u16 what; } Dot;
static volatile u32 now, beat; static volatile s16 fresh = -1; static volatile u16 dots_n[2]; static Dot dots[2][48]; static s16 shown;
static const Row *volatile rows[2]; u32 start_at, late, pictures;
static const s16 *const sines = (const s16 *)AT(SINES);
#define SIN(a) sines[(a) & 1023]
#define COS(a) sines[((a) + 256) & 1023]

/* ---- the screen's list: written beside while the picture is drawn, copied in place at every vblank,
   since the object processor uses it up as it draws */
#define LISTED 0x1000UL
static u16 long_of[2];
static u32 *op; static u32 op_at;
static void phrase(u32 hi, u32 lo) { *op++ = hi; *op++ = lo; op_at += 8; }
static void bitmap(u32 data, s16 x, s16 y, u16 dots_wide, u16 h, u32 pitch, u32 more, u16 sx, u16 sy, u16 deep)
{
	int scaled = sx != 0; u32 next; u32 dw = dots_wide >> (6 - deep);
	next = (op_at + 16 + (scaled ? 16 : 0) + 31) & ~31UL;
	phrase(data >> 3 << 11 | next >> 11, (next >> 3) << 24 | (u32)h << 14 | (u32)(TOP + y * 2) << 3 | scaled);
	phrase(dw >> 4 | more, ((u32)(x + 16) & 0xfff) | (u32)deep << 12 | pitch << 15 | (pitch ? dw : 0) << 18 | dw << 28);
	if (scaled) phrase(0, 0x20UL << 16 | (u32)sy << 8 | sx);
	while (op_at & 31) phrase(0, 0);
}
#define CLEAR (1UL << 15)
#define ADDS (1UL << 14)
#define FLAT(n) (OBJECTS + (n) * 8)
static void shade(int n, int which, s16 by)	/* the whole screen darker, or lighter: one phrase, over and over */
{
	int i; if (!by) return;
	for (i = 0; i < 4; i++) ((u16 *)(BESIDE + n * LISTED + which * 8))[i] = (u8)(by < -128 ? -128 : by > 127 ? 127 : by);
	bitmap(FLAT(which), 0, 0, 44, TALL, 0, ADDS, 0xF0, 0x20, 4);
}
static void list(int n)
{
	int i; u32 at; const Row *r = rows[n]; s16 x;
	op = (u32 *)(BESIDE + n * LISTED + 32); op_at = OBJECTS + 32;
	if (r)
	{
		x = -(s16)(r->back_x & 511); at = BACKDROP + (u32)r->back_y * 512;
		if (r->back) { bitmap(at, x, 0, 256, 120, 1, 0, 0x40, 0x40, 4); if (x < -192) bitmap(at, x + 512, 0, 256, 120, 1, 0, 0x40, 0x40, 4); }
		shade(n, 0, r->dim); bitmap(SCREEN(n), 0, 0, WIDE, TALL, 1, CLEAR, 0, 0, 4);
		for (i = 0; i < dots_n[n]; i++)
		{
			Dot *d = &dots[n][i]; const u16 *k = (const u16 *)AT(SPRITES) + d->what * 4; u32 from = AT(0) + *(const u32 *)k;
			if (k[2] == 1) bitmap(from, d->x, d->y, 256, 28, 1, CLEAR, 0, 0, 1);
			else bitmap(from, d->x, d->y, 32, 32, 1, k[2] == 2 ? ADDS : CLEAR, d->size, d->size, 4);
		}
		shade(n, 1, r->veil); if (r->veil < -128 || r->veil > 127) shade(n, 2, r->veil < 0 ? r->veil + 128 : r->veil - 127);
	}
	phrase(0, 4); long_of[n] = (op_at - OBJECTS + 31) >> 5;
}
static void lay(void)
{
	const u32 *p = (const u32 *)(BESIDE + shown * LISTED); u32 *q = (u32 *)OBJECTS; u16 i;
	for (i = long_of[shown]; i; i--) { *q++ = *p++; *q++ = *p++; *q++ = *p++; *q++ = *p++; *q++ = *p++; *q++ = *p++; *q++ = *p++; *q++ = *p++; }
	W(0xF00020) = (OBJECTS + 32) & 0xffff; W(0xF00022) = OBJECTS >> 16;
}
/* ---- the song: what changes at this picture, told to the sound processor */
static const u8 *tune; static s16 singing;
static void sing(void)
{
	int n; if (!singing) return; n = tune[0]; tune += 2; if (tune > IN_ROM(TUNE) + TUNE_LONG) { singing = 0; return; }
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
static u16 beats;
u16 vblank(void)	/* a new picture, or the graphics processor's word that it is done */
{
	u16 seen = W(0xF000E0) & 3; if (!(seen & 1)) return seen;
	now++; if (++beats == 3) { beats = 0; beat++; }
	if (fresh >= 0) { shown = fresh; fresh = -1; }
	lay(); sing(); return seen;
}

/* ---- solids */
static u32 *line; static Place eye; static s16 lamp[3], sun[3], bright, dull, reach;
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
	*p++ = AT(SKINS) + q->skin; line = p;
}
static void figure(const Item *q, const Row *r)
{
	s16 w[9], m[9], t[3], size = q->how >> 8; u32 a = (u32)q->turned_hi << 16 | q->turned_lo; int more = (signed char)q->how;
	turn(w, a >> 20, a >> 10 & 1023, a & 1023); if (size != 128) scaled(w, size << 7);
	if (q->what & OURS)
	{
		static const s16 ahead[3] = { 5200, -12500, -9000 }; int i; s16 k = reach; for (i = 0; i < 3; i++) sun[i] = ahead[i];
		bright = 80; dull = 165 + more; reach = 0; t[0] = q->x; t[1] = q->y; t[2] = q->z; put(q->what & 0xfff, w, t, w); reach = k; return;
	}
	{ int i; for (i = 0; i < 3; i++) sun[i] = r->sun[i]; } bright = r->bright; dull = r->dull + more;
	times(m, eye.m, w); through(eye.m, q->x - eye.t[0], q->y - eye.t[1], q->z - eye.t[2], t); put(q->what, m, t, w);
}
#define FAR_OF(r) ((r)->near > 960 ? 2500 : (r)->near * 13 / 5)	/* where all is sea */
static void prepare(const Row *r, int n)
{
	int i, k = 0; const Item *q = (const Item *)(r + 1); rows[n] = r; for (i = 0; i < 9; i++) eye.m[i] = r->look[i]; for (i = 0; i < 3; i++) eye.t[i] = r->eye[i];
	line = (u32 *)(LISTS + n * 0x1800UL); reach = r->reach; through(eye.m, r->lamp[0] - eye.t[0], r->lamp[1] - eye.t[1], r->lamp[2] - eye.t[2], lamp);
	if (r->set >= 0)	/* the scenery, near or far */
	{
		const s16 *c = (const s16 *)(AT(SETS) + ((const u32 *)AT(SETS))[r->set]); s16 v[3];
		for (i = *c++; i; i--, c += 5) { through(eye.m, c[2] - eye.t[0], c[3] - eye.t[1], c[4] - eye.t[2], v); if (v[2] < FAR_OF(r)) put(c[v[2] > r->near || v[2] < -900], eye.m, v, 0); }
	}
	for (i = r->n; i; i--, q++)
	{
		if (q->what & SPRITE)
		{
			Dot *d = &dots[n][k]; s16 v[3], z; if (k > 46) continue; d->what = q->what & 0xff;
			if (q->what & OURS) { d->x = q->x; d->y = q->y; k++; continue; }
			through(eye.m, q->x - eye.t[0], q->y - eye.t[1], q->z - eye.t[2], v); z = v[2]; if (z < 70) continue;
			z = (s32)q->how * 256 / z; if (z < 3) continue; if (z > 220) z = 220;
			d->size = z; d->x = 160 + (s32)v[0] * 256 / v[2] - (z >> 1); d->y = 120 + (s32)v[1] * 256 / v[2] - (z >> 1);
			if (d->x > -z && d->x < 320 && d->y >= 0 && d->y < 236 - z) k++;
		}
		else figure(q, r);
	}
	*line = 0; dots_n[n] = k; list(n);
}
static void draw(int n)
{
	volatile u32 *p = (volatile u32 *)PARAM; const Row *r = rows[n]; p[0] = SCREEN(n); p[1] = r->fog; p[2] = 65280UL / (FAR_OF(r) - r->fog); p[3] = r->light; p[4] = lamp[0]; p[5] = lamp[1]; p[6] = lamp[2]; p[7] = reach; p[8] = LISTS + n * 0x1800UL;
	L(DONE) = 0; L(0xF02110) = 0xF03000; L(GPU_CTRL) = 1;
}
/* sleep, off the bus, until an interrupt makes it so */
#define UNTIL(x) for (;;) { __asm__ volatile("move #0x2700,%sr"); if (x) { __asm__ volatile("move #0x2000,%sr"); break; } __asm__ volatile("stop #0x2000"); }
#define ROW(k) ((const Row *)IN_ROM(((const u32 *)IN_ROM(ROWS))[k]))
static void copy(u32 to, const u32 *from, u32 bytes) { volatile u32 *p = (volatile u32 *)to; for (bytes = (bytes + 3) >> 2; bytes; bytes--) *p++ = *from++; }
void start(void)
{
	extern const u32 gpu_code[], gpu_code_end[], dsp_code[], dsp_code_end[]; int n = 0, back = 0; u32 t, last = 0;
	L(GPU_CTRL) = 0; L(0xF1A114) = 0;
	copy(MODELS, (const u32 *)assets, COPIED); copy(HUES, (const u32 *)IN_ROM(TINTS), TINTS_N); for (t = 0; t < 4; t++) W(0xF00400 + t * 2) = "\0\0\0\20\210\220\210\377"[t * 2] << 8 | (u8)"\0\0\0\20\210\220\210\377"[t * 2 + 1]; copy(0xF03000, gpu_code, (u32)gpu_code_end - (u32)gpu_code);
	{ volatile u32 *p = (volatile u32 *)ECHO; int i; for (i = 0; i < 0x2000; i++) *p++ = 0; }
	copy(0xF1B000, dsp_code, (u32)dsp_code_end - (u32)dsp_code); L(0xF1A110) = 0xF1B000; L(0xF1A114) = 1;
	L(0xF02100) = 0;
	W(0xF00038) = 123; W(0xF0003A) = 123; W(0xF0003C) = 1727; W(0xF00046) = TOP; W(0xF00048) = 0xffff; W(0xF0004E) = 507; W(0xF00058) = 0; W(0xF0002A) = 0;
	list(0); lay(); W(0xF000E2) = 0; W(0xF000E0) = 0x1F03; W(0xF00028) = 0x6C1;
	__asm__ volatile("move #0x2000,%sr");
	for (;;)	/* from the beginning, for ever */
	{
		u32 first = L(0x800408);	/* 0; shoot.py writes a row here, to look at it at once */
		prepare(ROW(first), n); start_at = now - first * 3; beats = 0; beat = first; tune = IN_ROM(TUNE); singing = !first;
		for (t = first; t < ROWS_N; )
		{
			u32 next = t + 1; draw(n); if (next < beat + 1) { late++; next = beat + 1; }
			if (next < ROWS_N) prepare(ROW(next), n ^ 1);
			UNTIL(L(DONE))
			if (rows[n]->back && rows[n]->back != back) { back = rows[n]->back; copy(BACKDROP, (const u32 *)IN_ROM(BACKDROPS) + (back - 1) * 25600UL, 102400); }	/* a new sea, while the screen is black */
			UNTIL(now - last >= PACE - 1 && beat >= t)
			fresh = n; UNTIL(fresh < 0)
			last = now; pictures++; t = next; n ^= 1;
		}
		UNTIL(now - start_at >= FINISH) 
	}
}
