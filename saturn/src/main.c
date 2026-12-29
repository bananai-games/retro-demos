/* The demo's engine. The first SH-2 reads a row of the director's for each picture (gen/stage.py), turns, lights and
sorts the solids together with the second one, and hands the quadrilaterals to VDP1; the sea and the sky are VDP2's.
A picture is prepared while VDP1 draws the one before and the one before that is on screen. */
#include "assets.h"
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32; typedef signed char s8; typedef short s16; typedef long s32;
#define W(a) (*(volatile u16 *)(a))
#define L(a) (*(volatile u32 *)(a))
#define B(a) (*(volatile u8 *)(a))
#define SHARED(p) ((void *)((u32)(p) | 0x20000000))	/* around the cache */
#define V1 0x25C00000UL
#define V2 0x25E00000UL
#define R2(o) W(0x25F80000 + (o))
#define DATA 0x06040000UL	/* a scene's paints and solids */
#define BANK(k) ((k) & 1 ? 0x00300000UL - scene[k].many * 2048 : 0x00200000UL)	/* the slower memory: scenes from its bottom and from its top in turn, so that of the present one only the rows are kept */
enum { FOCAL = 280, MIDX = 160, MIDY = 120, MOST = 760, BUCKETS = 1024, NEAR = 24 };

typedef struct { s16 eye[3], look[9], sun[3], base, fog, sky_x, sky_y, veil, wave, haze, glow, sun_at[3], n; } Row;
typedef struct { u16 what; s16 at[3], turn[3]; u8 size; s8 more; } Item;
typedef struct { u16 corners, faces, reach, spare; } Solid;		/* corners: x y z and a direction; faces: four corners, a paint */
typedef struct { u16 k[4], paint, spare; } Face;
typedef struct { u16 ctrl, link, pmod, colr, srca, size; s16 x[8]; u16 grda, spare; } Command;
typedef struct { u16 srca, size, pmod, colr; } Sprite;
typedef struct { s32 x, y, z; s16 sx, sy, light, wet; } Point;
enum { SPRITE = 0x8000, WET = 0x4000, MIRROR = 0x2000, FLAT = 0x1000, BODY = 0x0800, MORPH = 0x0400, WHICH = 0x03ff, CLOUD = 0x4000, RAIN = 0x2000 };
typedef struct { u32 plane, sky, cram, ramp, tiles, tiles_n, data, data_n, solids, skins, sprites, set, rows; u16 set_n, rows_n, runs, spare; } Pack;	/* a scene as it comes from the disc */
static Pack pack; static u32 bank;		/* the present scene, where its rows are */
#define SPRITES ((const Sprite *)(DATA + pack.sprites))

volatile u32 beat, start_at, pictures, late;
extern void on_blank(void), fault(void);
static Command command[2][MOST]; static u16 shade[2][MOST][4]; static u16 depth[2][MOST]; static volatile u16 made[2];
static u16 head[BUCKETS], next[2 * MOST];
static struct { volatile u8 lock, pad; volatile u16 taken, done; const Row *row; } job;
typedef struct { u32 k[240]; u16 line[240]; s32 xst, yst, dxst, dyst, dx, dy, mx, my; u16 sky_x, sky_y; s16 veil; u8 phase; } Sea;
static Sea sea[2];

static inline s32 dot(const s16 *a, const s16 *b)
{
	s32 r;
	__asm__("clrmac\n\tmac.w @%1+,@%2+\n\tmac.w @%1+,@%2+\n\tmac.w @%1+,@%2+\n\tsts macl,%0" : "=r"(r), "+r"(a), "+r"(b) : : "mach", "macl", "memory");
	return r;
}
static inline s32 times(s32 a, s32 b) { return (s32)(((long long)a * b) >> 16); }
#define DIVIDE(a, b) (L(0xffffff00) = (b), L(0xffffff04) = (a))
#define DIVIDED L(0xffffff14)
static const s16 wave[1024] = { WAVE };
#define SIN(a) wave[(a) & 1023]
#define COS(a) wave[((a) + 256) & 1023]
/* This processor moves a number by one, two, eight or sixteen places: fourteen to the right is two to the left, then sixteen. */
#define DOWN(x) ((s32)(x) << 2 >> 16)
#define LESS(x) ((s16)DOWN(x))

/* About z, then x, then y, as rot() in gen/kit.py. */
static void turn(s16 *m, const s16 *t)
{
	s32 a = COS(t[0]), b = SIN(t[0]), c = COS(t[1]), d = SIN(t[1]), e = COS(t[2]), f = SIN(t[2]), bd = LESS(b * d), bc = LESS(b * c);
	m[0] = LESS(c * e + bd * f); m[1] = LESS(bd * e - c * f); m[2] = LESS(d * a);
	m[3] = LESS(a * f); m[4] = LESS(a * e); m[5] = -b;
	m[6] = LESS(bc * f - d * e); m[7] = LESS(d * f + bc * e); m[8] = LESS(c * a);
}
static inline void seen(Point *p)
{
	if (p->z >= NEAR)
	{
		s32 k; DIVIDE(FOCAL << 16, p->z);
		s32 x, y; k = DIVIDED; x = p->x * k >> 16; y = p->y * k >> 16;
		if (p->x > 2700 || p->x < -2700 || p->y > 2700 || p->y < -2700 || x > 800 || x < -800 || y > 800 || y < -800) p->z = 0;	/* against the eye: no faces from here, or VDP1 would be at them for a sixth of a second */
		p->sx = x; p->sy = y;
	}
}
enum { WATER_AT = BUCKETS - 3, MIRROR_AT = BUCKETS - 2, SKY_AT = BUCKETS - 1 };
static inline Command *fresh(int me, u32 bucket)
{
	int n = made[me]; if (n >= MOST) return 0;
	made[me] = n + 1; depth[me][n] = bucket; return &command[me][n];
}
static void quad(int me, const Point *a, const Point *b, const Point *c, const Point *d, u32 paint, u32 fog, s32 bias, int kind)
{
	const Point *p[4]; Command *o; u16 *g; const u16 *ramp; s32 z; int i;
	if (a->z < NEAR || b->z < NEAR || c->z < NEAR || d->z < NEAR) return;
	if (a->sx < -MIDX && b->sx < -MIDX && c->sx < -MIDX && d->sx < -MIDX) return;
	if (a->sx > MIDX && b->sx > MIDX && c->sx > MIDX && d->sx > MIDX) return;
	if (a->sy < -MIDY && b->sy < -MIDY && c->sy < -MIDY && d->sy < -MIDY) return;
	if (a->sy > MIDY && b->sy > MIDY && c->sy > MIDY && d->sy > MIDY) return;
	z = (s32)(c->sx - a->sx) * (d->sy - b->sy) - (s32)(c->sy - a->sy) * (d->sx - b->sx);
	if (kind == MIRROR ? z >= 0 : z <= 0) return;
	if (kind) z = kind == MIRROR ? MIRROR_AT : WATER_AT;
	else { z = ((a->z + b->z + c->z + d->z) >> 4) + bias; z = z < 0 ? 0 : z >= WATER_AT ? WATER_AT - 1 : z; }
	if (!(o = fresh(me, z))) return;
	p[0] = a; p[1] = b; p[2] = c; p[3] = d;
	for (i = 0; i < 4; i++) o->x[i * 2] = p[i]->sx, o->x[i * 2 + 1] = p[i]->sy;
	if (kind == WET) { o->ctrl = 0x1004; o->pmod = 0xc0; o->colr = 0x27fe; return; }	/* under water: a shadow in the sea */
	g = shade[me][o - command[me]];
	if (paint & 0x8000)
	{
		const u16 *t = (const u16 *)(DATA + pack.skins) + (paint & 0x7fff) * 2;
		if (kind) { o->ctrl = 0x1004; o->pmod = 0xc0; o->colr = 0x2800 | (8 * 16 + 4); return; }
		o->ctrl = 0x1002; o->pmod = 0x10ec; o->srca = t[0]; o->size = t[1]; ramp = (const u16 *)DATA + fog * 34;
	}
	else
	{
		ramp = (const u16 *)DATA + (paint * 16 + fog) * 34;
		if (kind) { i = (a->light + c->light) >> 2; o->ctrl = 0x1004; o->pmod = 0xc0; o->colr = 0x2800 | ((ramp[33] & 15) * 16 + (i > 15 ? 15 : i)); return; }	/* mirrored in the sea: only light */
		o->ctrl = 0x1004; o->pmod = 0xc4; o->colr = ramp[32];
	}
	for (i = 0; i < 4; i++) g[i] = ramp[p[i]->light];
}
/* Where an edge meets the water. */
static void meet(Point *o, const Point *a, const Point *b)
{
	s32 t; DIVIDE((s32)a->wet << 14, a->wet - b->wet); t = DIVIDED;
	o->x = a->x + ((b->x - a->x) * t >> 14); o->y = a->y + ((b->y - a->y) * t >> 14); o->z = a->z + ((b->z - a->z) * t >> 14);
	o->light = a->light + ((b->light - a->light) * t >> 14); o->wet = 0; seen(o);
}
/* A solid at a place, turned by w; so big, in 128ths. */
static Point many[2][360];
static void solid(int me, const Row *r, u32 what, const s16 *place, const s16 *turned, u32 size, s32 bias, u32 to)
{
	const u32 *at = (const u32 *)(DATA + pack.solids); const Solid *s; const s16 *v; const Face *f; s16 m[9], w[9], l[4], h[3]; s32 t[3], d[3], light, fog; Point *p, *P = many[me]; int i, k, kind = what & MIRROR;
	s = (const Solid *)(DATA + pack.solids + at[what & WHICH]); v = (const s16 *)(s + 1); f = (const Face *)(v + s->corners * 6);
	for (i = 0; i < 9; i++) w[i] = turned[i];
	for (i = 0; i < 3; i++) d[i] = place[i] - r->eye[i];
	if (kind) { d[1] = -place[1] - r->eye[1]; w[3] = -w[3]; w[4] = -w[4]; w[5] = -w[5]; }
	for (i = 0; i < 3; i++)
	{
		const s16 *q = r->look + i * 3; t[i] = DOWN(q[0] * d[0] + q[1] * d[1] + q[2] * d[2]);
		for (k = 0; k < 3; k++) m[i * 3 + k] = (LESS(q[0] * w[k] + q[1] * w[k + 3] + q[2] * w[k + 6]) * (s32)size) >> 7;
		l[i] = DOWN(r->sun[0] * w[i] + (kind ? -r->sun[1] : r->sun[1]) * w[i + 3] + r->sun[2] * w[i + 6]);
	}
	k = s->reach * size >> 7;		/* out of sight? */
	if (t[2] < NEAR - k || t[1] - k > (t[2] + k) >> 1 || t[1] + k < -(t[2] + k) >> 1) return;
	i = (t[2] + k) * 5 >> 3; if (t[0] - k > i || t[0] + k < -i) return;
	for (i = 0; i < 3; i++) h[i] = (s32)w[i + 3] * size >> 7;
	fog = t[2] > 0 ? times(t[2] << 8, r->fog) >> 4 : 0; fog = fog > 15 ? 15 : fog;
	if (what & MORPH)		/* half way to the solid after it */
	{
		static s16 mixed[2][360 * 6]; const s16 *a = v, *b = (const s16 *)((const Solid *)(DATA + pack.solids + at[(what & WHICH) + 1]) + 1); s16 *o = mixed[me];
		for (i = s->corners * 6; i; i--, a++, b++) *o++ = *a + ((*b - *a) * (s32)to >> 8);
		v = mixed[me];
	}
	for (i = s->corners, p = P; i; i--, v += 6, p++)
	{
		p->x = (dot(m, v) >> 16) + t[0]; p->y = (dot(m + 3, v) >> 16) + t[1]; p->z = (dot(m + 6, v) >> 16) + t[2];
		light = (dot(l, v + 3) >> 16) + r->base; p->light = light < 0 ? 0 : light > 31 ? 31 : light;
		if (what & WET) p->wet = (dot(h, v) >> 16) + place[1];
		seen(p);
	}
	for (i = s->faces; i; i--, f++)
	{
		const Point *a = P + f->k[0], *b = P + f->k[1], *c = P + f->k[2], *e = P + f->k[3];
		if (what & WET)
		{
			const Point *in[4] = { a, b, c, e }; Point cut[4]; const Point *up[6], *down[6]; int nu = 0, nd = 0, nc = 0, n = c == e ? 3 : 4;
			for (k = 0; k < n; k++)
			{
				const Point *q = in[k], *z = in[k + 1 == n ? 0 : k + 1];
				if (q->wet <= 0) up[nu++] = q; else down[nd++] = q;
				if ((q->wet <= 0) != (z->wet <= 0) && q->z > 0 && z->z > 0) { meet(&cut[nc], q, z); up[nu++] = down[nd++] = &cut[nc++]; }
				if (nu > 5 || nd > 5) break;
			}
			if (nd >= 3) { quad(me, down[0], down[1], down[2], down[nd > 3 ? 3 : 2], 0, 0, 0, WET); if (nd == 5) quad(me, down[0], down[3], down[4], down[4], 0, 0, 0, WET); }
			if (nd) { if (nu >= 3) { quad(me, up[0], up[1], up[2], up[nu > 3 ? 3 : 2], f->paint, fog, bias, 0); if (nu == 5) quad(me, up[0], up[3], up[4], up[4], f->paint, fog, bias, 0); } continue; }
		}
		quad(me, a, b, c, e, f->paint, fog, bias, kind);
	}
}
/* The axolotl: one line of the director's, twelve solids. The body, a gill and its opposite, an arm and its opposite, a leg, the tail. */
static void body(int me, const Row *r, const Item *it)
{
	static const struct { s16 what, at[3], turn[3], size; } limb[12] = {
		{ 0, { 0, 0, 0 }, { 0, 0, 0 }, 128 }, { 1, { 45, -42, 7 }, { 0, 0, -148 }, 114 }, { 2, { -45, -42, 7 }, { 0, 0, 148 }, 114 }, { 1, { 40, -27, 7 }, { 0, 0, -51 }, 128 }, { 2, { -40, -27, 7 }, { 0, 0, 51 }, 128 }, { 1, { 49, -8, 7 }, { 0, 0, 46 }, 105 }, { 2, { -49, -8, 7 }, { 0, 0, -46 }, 105 },
		{ 3, { 24, 21, -13 }, { 0, 30, 40 }, 128 }, { 4, { -24, 21, -13 }, { 0, -30, -40 }, 128 }, { 5, { 17, 38, 0 }, { 60, 0, 0 }, 128 }, { 5, { -17, 38, 0 }, { 60, 0, 0 }, 128 }, { 6, { 0, 34, 13 }, { 0, 0, 0 }, 128 } };
	s16 w[9], o[9], q[9], t[3], at[3]; int i, j, k, time = (u8)it->more * 4, g = SIN(time * 9) >> 10, u = SIN(time * 14) >> 7, l = SIN(time * 14 + 200) >> 8, far;
	turn(w, it->turn); far = DOWN(r->look[6] * (it->at[0] - r->eye[0]) + r->look[7] * (it->at[1] - r->eye[1]) + r->look[8] * (it->at[2] - r->eye[2]));
	for (i = 0; i < 12; i++)
	{
		for (k = 0; k < 3; k++) t[k] = limb[i].turn[k];
		if (i && i < 7) t[2] += i & 1 ? -g : g;
		if (i == 7) t[1] += u >> 1, t[2] -= u;
		if (i == 8) t[1] -= u >> 1, t[2] += u;
		if (i == 9) t[0] += l;
		if (i == 10) t[0] -= l;
		if (i == 11) t[1] = SIN(time * 11) >> 8;
		turn(o, t);
		for (j = 0; j < 9; j += 3) for (k = 0; k < 3; k++) q[j + k] = LESS(w[j] * o[k] + w[j + 1] * o[k + 3] + w[j + 2] * o[k + 6]);
		for (j = 0; j < 3; j++) at[j] = it->at[j] + (DOWN(w[j * 3] * limb[i].at[0] + w[j * 3 + 1] * limb[i].at[1] + w[j * 3 + 2] * limb[i].at[2]) * it->size >> 7);
		k = (it->what & (WHICH | WET)) + limb[i].what; j = limb[i].size * it->size >> 7; solid(me, r, k, at, q, j, 0, 0);
		if (it->what & MIRROR && (!i || i > 10) && far < 1200) solid(me, r, (k & ~WET) | MIRROR, at, q, j, 0, 0);
	}
}
/* A picture facing us, at a place; order: 0 among the solids, or so far behind them. */
static void spot(int me, const Row *r, const Sprite *s, s32 ax, s32 ay, s32 az, s32 wide, s32 tall, int order, int more)
{
	Command *o; s32 t[3]; int i; ax -= r->eye[0]; ay -= r->eye[1]; az -= r->eye[2];
	for (i = 0; i < 3; i++) { const s16 *q = r->look + i * 3; t[i] = DOWN(q[0] * ax + q[1] * ay + q[2] * az); }
	if (t[2] < NEAR * 2) return;
	DIVIDE(FOCAL << 14, t[2]); i = DIVIDED; t[0] = DOWN(t[0] * i); t[1] = DOWN(t[1] * i); wide = DOWN(wide * i); tall = DOWN(tall * i); if (!wide) wide = 1; if (!tall) tall = 1;
	if (wide > 500 || t[0] - wide > MIDX || t[0] + wide < -MIDX || t[1] - tall > MIDY || t[1] + tall < -MIDY) return;
	i = (t[2] >> 2) + more; if (!(o = fresh(me, order ? BUCKETS - order : i < 0 ? 0 : i >= WATER_AT ? WATER_AT - 1 : i))) return;
	o->ctrl = 0x1a01; o->pmod = s->pmod; o->colr = s->colr; o->srca = s->srca; o->size = s->size; o->x[0] = t[0]; o->x[1] = t[1]; o->x[2] = wide; o->x[3] = tall;
}
/* Many small ones from one line of the director's: 0 what a splash throws up, 1 a firework, 2 bubbles or flakes about a place, 3 sparks of a fire. */
static void cloud(int me, const Row *r, const Item *it)
{
	const Sprite *s = SPRITES + (it->what & WHICH); int n = it->turn[1] & 255, kind = it->turn[1] >> 8, z = it->turn[0], i; s32 wide = it->turn[2], high = it->size * 4, x, y, q, v, w; u32 h = (u8)it->more * 7919 + 1;
	for (i = 0; i < n; i++)
	{
		h = h * 1664525 + 1013904223; q = h >> 22; v = 90 + (h >> 12 & 127) + (h >> 6 & 31); w = h >> 16 & 255;
		if (kind == 0)
		{
			s32 up = (100 + w * 6 / 10) * high >> 8; y = -((up * z >> 8) * (1023 - z) >> 8); if (y > -4) continue;
			x = wide * (76 + (v * z >> 10)) >> 8; v = (8 + (high >> 6)) * (1180 - z) >> 10; spot(me, r, s, it->at[0] + DOWN(COS(q) * x), y, it->at[2] + DOWN(SIN(q) * x), v, v, 0, 0);
		}
		else if (kind == 1)
		{
			s32 out = 1023 - ((1023 - z) * (1023 - z) >> 10), e = (w - 128) * 2; x = DOWN(COS(e) * (wide * out >> 10)); y = DOWN(SIN(e) * (wide * out >> 10)) + (z * z >> 13) * 2; v = 4 + (high * (1023 - z) >> 10);
			spot(me, r, s, it->at[0] + DOWN(COS(q) * x), it->at[1] + y, it->at[2] + DOWN(SIN(q) * x), v, v, 0, 0);
		}
		else if (kind == 2)
		{
			y = high - ((w * 8 + z * (2 + (i & 1))) & 1023) * (high * 2) / 1024; x = (q - 512) * wide >> 9; v = 7 + (i & 3) * 4;
			spot(me, r, s, it->at[0] + x + (SIN(z * 6 + q) >> 11), it->at[1] + y, it->at[2] + ((s32)(h >> 8 & 511) - 256) * wide / 256, v, v, 0, 0);
		}
		else
		{
			s32 a = (w * 4 + z * 5) & 1023; x = (q - 512) * wide >> 9; v = 26 - (a >> 6) + (i & 7); x = x * (1200 - a) >> 10;
			spot(me, r, s, it->at[0] + x, it->at[1] - (a * high >> 10), it->at[2] + (SIN(q * 3) * (wide >> 1) >> 14), v, v + (v >> 1), 0, 0);
		}
	}
}
static void sprite(int me, const Row *r, const Item *it)
{
	const Sprite *s = SPRITES + (it->what & WHICH); Command *o; int i;
	if (it->what & FLAT)		/* a caption: at a place on the screen */
	{
		if (!(o = fresh(me, 0))) return;
		o->ctrl = 0x1000; o->pmod = s->pmod; o->colr = s->colr; o->srca = s->srca; o->size = s->size; o->x[0] = it->at[0]; o->x[1] = it->at[1]; return;
	}
	if (it->what & CLOUD) { cloud(me, r, it); return; }
	if (it->what & RAIN)
	{
		u32 h = beat * 40503 + 7;
		for (i = it->at[0]; i; i--)
		{
			h = h * 1664525 + 1013904223; if (!(o = fresh(me, i & 63))) return;
			o->ctrl = 0x1a01; o->pmod = s->pmod; o->colr = s->colr; o->srca = s->srca; o->size = s->size; o->x[0] = (h >> 20 & 511) - 256; o->x[1] = (h >> 10 & 255) - 128; o->x[2] = 1; o->x[3] = 10 + (h >> 28);
		}
		return;
	}
	spot(me, r, s, it->at[0], it->at[1], it->at[2], it->turn[0], it->turn[1], it->turn[2], it->more * 2);
}
/* Both processors: each takes the next item until there are no more. */
static void work(int me)
{
	const Row *r = ((typeof(job) *)SHARED(&job))->row; typeof(job) *j = SHARED(&job); int n, k, still = pack.set_n; s16 w[9];
	for (;;)
	{
		while (__builtin_expect(({ int t; __asm__ __volatile__("tas.b @%1\n\tmovt %0" : "=r"(t) : "r"(&j->lock) : "t", "memory"); !t; }), 0)) ;
		n = j->taken++; j->lock = 0;
		if (n >= still + r->n) return;
		if (n < still)		/* what stands still: near enough, and ahead? */
		{
			const Item *it = (const Item *)(DATA + pack.set) + n; s32 x = it->at[0] - r->eye[0], z = it->at[2] - r->eye[2], far = DOWN(r->look[6] * x + r->look[8] * z);
			if (far > (u8)it->more * 32 || far < -700 || x > 6000 || x < -6000 || z > 7000 || z < -7000) continue;
			turn(w, it->turn); solid(me, r, it->what & ~MIRROR, it->at, w, it->size, 0, 0); if (it->what & MIRROR && far < 1900 && far > 200) solid(me, r, (it->what & ~WET) | MIRROR, it->at, w, it->size, 0, 0);
		}
		else
		{
			const Item *it = (const Item *)(r + 1) + n - still;
			if (it->what & SPRITE) sprite(me, r, it); else if (it->what & BODY) body(me, r, it);
			else { u32 u = it->what & ~MIRROR; turn(w, it->turn); k = it->what & MORPH ? 0 : it->more * 2; solid(me, r, u, it->at, w, it->size, k, (u8)it->more); if (it->what & MIRROR) solid(me, r, (u & ~WET) | MIRROR, it->at, w, it->size, k, (u8)it->more); }
		}
	}
}
static void second(void)
{
	B(0xfffffe92) = 0x11;
	for (;;)
	{
		while (!(B(0xfffffe11) & 0x80)) ;
		B(0xfffffe11) = 0; B(0xfffffe92) = 0x11;	/* what the first wrote is not in our cache: forget it all */
		made[1] = 0; work(1); *(volatile u16 *)SHARED(&made[1]) = made[1]; ((typeof(job) *)SHARED(&job))->done = 1;
	}
}
/* The path of the sun on the water: strokes of light, new at every picture. */
static void glitter(const Row *r, u32 t)
{
	const Sprite *s = SPRITES + 0; const s16 *q = r->look; s32 x, y, z, k, hor, i; Command *o; u32 h;
	x = (q[0] * r->sun_at[0] + q[1] * 0 + q[2] * r->sun_at[2]) >> 14; z = (q[6] * r->sun_at[0] + q[8] * r->sun_at[2]) >> 14; y = (q[3] * r->sun_at[0] + q[5] * r->sun_at[2]) >> 14;
	if (z < 100) return;
	DIVIDE(FOCAL << 14, z); k = DIVIDED; x = x * k >> 14; hor = y * k >> 14; if (x > 260 || x < -260) return;
	for (i = 0; i < r->glow; i++)
	{
		s32 d = 2 + (i * i * 150) / (56 * 56), wide = 3 + d / 5, off; h = (i * 7919 + (t >> 2) * ((i & 3) + 1) * 2654435) * 2654435769UL; h ^= h >> 15;
		if ((h & 7) < 2 || hor + d > MIDY) continue;
		off = (s32)((h >> 8) & 255) - 128; off = off * (6 + d / 3) >> 7; wide += (h >> 20) & 7;
		if (!(o = fresh(0, WATER_AT))) return;
		o->ctrl = 0x1a01; o->pmod = s->pmod; o->colr = s->colr; o->srca = s->srca; o->size = s->size; o->x[0] = x + off; o->x[1] = hor + d; o->x[2] = wide; o->x[3] = 1 + d / 40;
	}
}
/* The sea of a picture, line by line: how far the water is, and the haze for it. */
static void water(Sea *s, const Row *r, u32 t)
{
	const s16 *q = r->look; s32 high = -r->eye[1], v, i, far, g = q[3 + 1], h = -120 * q[4] + FOCAL * q[7];
	if (high < 0) { high = -high; g = -g; h = -h; }		/* from below: the surface is over us */
	if (high < 8) high = 8;
	for (v = 0; v < 240; v++, h += g)
	{
		if (h <= high * 1100) { s->k[v] = 0x80000000; s->line[v] = 512 + 127; continue; }
		L(0xffffff00) = h; L(0xffffff10) = high >> 2; L(0xffffff14) = high << 30; i = DIVIDED;
		far = i >> 16; if (r->wave) i += ((i >> 11) * (SIN((i >> 13) + t * 9) + SIN((i >> 15) - t * 6)) >> 13) * r->wave; s->k[v] = i & 0xffffff;
		i = far * r->haze >> 6; s->line[v] = 512 + (i > 127 ? 127 : i);
	}
	s->dx = q[0] << 2; s->dy = q[2] << 2; s->dxst = q[3] << 2; s->dyst = q[5] << 2;
	s->xst = (-160 * q[0] - 120 * q[3] + FOCAL * q[6]) << 2; s->yst = (-160 * q[2] - 120 * q[5] + FOCAL * q[8]) << 2;
	s->mx = ((r->eye[0] + (pack.runs ? t >> 2 : 0)) & 511) << 16; s->my = (r->eye[2] & 255) << 16; s->sky_x = r->sky_x; s->sky_y = r->sky_y; s->veil = r->veil; s->phase = pack.runs ? t * 2 : 0;
}
static u32 ramp_now[256];
static void show(const Sea *s)
{
	volatile u32 *o = (volatile u32 *)(V2 + 0x20000), *c = (volatile u32 *)0x25F00400; volatile u16 *n = (volatile u16 *)(V2 + 0x20600); const u32 *ramp = ramp_now; int i;
	R2(0x70) = s->sky_x; R2(0x74) = s->sky_y; R2(0x114) = R2(0x116) = R2(0x118) = s->veil & 0x1ff;
	for (i = 0; i < 240; i++) o[i] = s->k[i];
	for (i = 0; i < 240; i++) n[i] = s->line[i];
	o = (volatile u32 *)(V2 + 0x20800); o[0] = s->xst; o[1] = s->yst; o[3] = s->dxst; o[4] = s->dyst; o[5] = s->dx; o[6] = s->dy; o[17] = s->mx; o[18] = s->my;
	for (i = 0; i < 256; i++) c[i] = ramp[(i + s->phase) & 255];
}
static void copy(u32 to, u32 from, u32 bytes) { volatile u32 *o = (volatile u32 *)to; const u32 *i = (const u32 *)from; for (bytes = (bytes + 3) >> 2; bytes; bytes--) *o++ = *i++; }
static void move(u32 to, const void *from, u32 bytes)		/* by the bus's own hand */
{
	if (!bytes) return;
	while (L(0x25FE007C) & 0x30) ;
	L(0x25FE0000) = (u32)from & 0x07ffffff; L(0x25FE0004) = to & 0x07ffffff; L(0x25FE0008) = bytes; L(0x25FE000C) = 0x101; L(0x25FE0014) = 7; L(0x25FE0010) = 0x101;
	while (L(0x25FE007C) & 0x30) ;
}
static u32 area(int a) { return a ? 0x10000 : 0x100; }
#define SHADES (2 * MOST * 32 + 96)
static void chain(int a)
{
	u32 base = area(a), i, m, k; u16 *last; static Command first[3]; int b;
	for (i = 0; i < BUCKETS; i++) head[i] = 0xffff;
	for (m = 0; m < 2; m++)
	{
		const u16 *d = (const u16 *)SHARED(depth[m]); Command *c = SHARED(command[m]); int n = m ? *(volatile u16 *)SHARED(&made[1]) : made[0];
		for (i = 0; i < n; i++) { k = m * MOST + i; next[k] = head[d[i]]; head[d[i]] = k; c[i].grda = (base + SHADES + k * 8) >> 3; }
	}
	first[0].ctrl = 0x0009; first[0].x[4] = 319; first[0].x[5] = 239; first[1].ctrl = 0x000a; first[1].x[0] = MIDX; first[1].x[1] = MIDY;	/* the window, the middle */
	first[2].ctrl = 0x1004; first[2].pmod = 0xc0; first[2].colr = 0; first[2].x[0] = first[2].x[6] = first[2].x[1] = first[2].x[3] = -160; first[2].x[2] = first[2].x[4] = first[2].x[5] = first[2].x[7] = 160;	/* wiped */
	last = &first[2].link;
	for (b = BUCKETS - 1; b >= 0; b--) for (k = head[b]; k != 0xffff; k = next[k]) { *last = (base + 96 + k * 32) >> 3; last = &((Command *)SHARED(command[k / MOST]))[k % MOST].link; }
	*last = 0xc0 >> 3;		/* the end */
	move(V1 + base, first, 96);
	for (m = 0; m < 2; m++) { u32 n = m ? *(volatile u16 *)SHARED(&made[1]) : made[0]; move(V1 + base + 96 + m * MOST * 32, command[m], n * 32); move(V1 + base + SHADES + m * MOST * 8, shade[m], n * 8); }
}
#include "disc.h"
static void machine(void)
{
	u32 i;
	for (i = 0; i < 128; i++) L(0x06000000 + i * 4) = (u32)fault;
	__asm__("ldc %0,vbr" : : "r"(0x06000000));
	W(0xfffffee0) = 1;		/* interrupts say themselves which they are */
	L(0x25FE00A0) = 0xbfff; L(0x25FE00B0) = 0x1ff01ff0; L(0x25FE00B8) = 0x1f; L(0x25FE00A4) = 0;
	R2(0x00) = 0;
	for (i = 2; i < 0x120; i += 2) if (i != 4 && i != 6) R2(i) = 0;
	W(0x25D00000) = 0; W(0x25D00002) = 0; W(0x25D00004) = 0; W(0x25D00006) = 0; W(0x25D00008) = 0; W(0x25D0000A) = 40 << 9 | 239; W(0x25D0000C) = 0;
	W(V1) = 0x8000; W(V1 + 0xc0) = 0x8000;
	for (i = 0; i < 0x1000; i += 4) L(0x25F00000 + i) = 0;
	R2(0x0E) = 0x2000 | 0x0300 | 3 | 1 << 2;		/* colours of 24 bits; bank A0 the sea, A1 its distances, B the sky */
	R2(0x10) = R2(0x12) = R2(0x14) = R2(0x16) = 0xeeee; R2(0x18) = 0x44ee; R2(0x1A) = 0xeeee; R2(0x1C) = 0xeeee; R2(0x1E) = 0xeeee;
	R2(0x28) = 0x0012; R2(0x2A) = 0x1200; R2(0x3C) = 2; R2(0x3E) = 0;	/* both are pictures of 512 by 256 in 256 colours */
	R2(0x78) = 1; R2(0x7C) = 1;
	R2(0xB0) = 0; R2(0xB4) = 1; R2(0xB6) = 0; L(0x25F800BC) = (0x20800 >> 1); L(V2 + 0x20854) = (0x20000 >> 2) << 16; L(V2 + 0x20858) = 0x10000; L(V2 + 0x2085C) = 0;
	L(V2 + 0x2081C) = 0x10000; L(V2 + 0x2082C) = 0x10000; L(V2 + 0x2084C) = 0x10000; L(V2 + 0x20850) = 0x10000;
	L(0x25F800A8) = 0x80000000 | 0x20600 >> 1; R2(0xE8) = 0x10;		/* a colour a line, over the sea */
	L(0x25F800AC) = 0x207f0 >> 1; W(V2 + 0x207f0) = 0;
	R2(0xE0) = 0x5 | 0x20 | 5 << 8; R2(0xE2) = 0x0111 & 0x3f; R2(0xE6) = 1 | 3 << 4;
	R2(0xF0) = 6 | 1 << 8; R2(0xF2) = 5 | 7 << 8; R2(0xF8) = 1; R2(0xFC) = 2;
	R2(0xEC) = 0x0100 | 0x10 | 0x40; R2(0x110) = 0x7f; R2(0x112) = 0;
	R2(0x20) = 0x0011 | 0x0100;
	L(0x06000000 + 0x40 * 4) = (u32)on_blank; L(0x25FE00A0) = 0xbffe; __asm__("ldc %0,sr" : : "r"(0x20));
}
u32 spent[6];	/* the last picture, in 128ths of a clock: our items, the wait for the second, for VDP1, the chain; how many faces, by whom */
static u32 mark(void) { static u16 was; u16 t; u32 d; t = B(0xfffffe12) << 8; t |= B(0xfffffe13); d = (u16)(t - was); was = t; return d; }
static u32 now(void) { return *(volatile u32 *)SHARED(&beat); }
/* What the system manager is asked: 2 the second SH-2, 6 and 7 the sound processor on and off. */
static void ask(int what) { while (B(0x20100063) & 1) ; B(0x20100063) = 1; B(0x2010001f) = what; while (B(0x20100063) & 1) ; }
static const struct { u32 sector, many, first; } scene[SCENES + 1] = { SCENE_TABLE };
/* A scene from its half of the slower memory to its places; the screen is black. */
static void set_up(int k)
{
	const Pack *p = (const Pack *)BANK(k); bank = BANK(k); copy((u32)&pack, (u32)p, sizeof pack);
	copy(DATA, bank + p->data, p->data_n); copy(V1 + TILES_IN, bank + p->tiles, p->tiles_n); copy(V2, bank + p->plane, 0x20000); copy(V2 + 0x40000, bank + p->sky, 0x20000); copy(0x25F00000, bank + p->cram, 0x1000); copy((u32)ramp_now, bank + p->ramp, 0x400);
}
void *memcpy(void *a, const void *b, unsigned long n) { u16 *p = a; const u16 *q = b; for (n >>= 1; n; n--) *p++ = *q++; return a; }	/* the compiler asks for it; ours are all even */
/* The rows are fifteen a second: every other picture is half way between two. */
static const Row *between(const Row *a, const Row *b)
{
	static u32 room[600]; Row *o = (Row *)room; const Item *p = (const Item *)(a + 1), *q = (const Item *)(b + 1); Item *z = (Item *)(o + 1); int i, k, n = a->n;
	*o = *a; if (a->glow != b->glow) q = 0;
	k = a->eye[0] - b->eye[0]; i = a->eye[2] - b->eye[2];
	if (k < 500 && k > -500 && i < 500 && i > -500)		/* not where the eye jumps */
	{
		for (i = 0; i < 15; i++) ((s16 *)o)[i] = (((const s16 *)a)[i] + ((const s16 *)b)[i]) >> 1;
		o->veil = (a->veil + b->veil) >> 1; o->sky_x = (a->sky_x + ((s16)((b->sky_x - a->sky_x) << 7) >> 8)) & 511; o->sky_y = (a->sky_y + b->sky_y) >> 1; for (i = 0; i < 3; i++) o->sun_at[i] = (a->sun_at[i] + b->sun_at[i]) >> 1;
	}
	else q = 0;
	for (i = 0; i < n && i < 140; i++, p++, z++)
	{
		*z = *p;
		if (q && i < b->n && q[i].what == p->what)
		{
			const Item *w = q + i;
			for (k = 0; k < 3; k++) z->at[k] = (p->at[k] + w->at[k]) >> 1;
			if (!(p->what & SPRITE)) { for (k = 0; k < 3; k++) z->turn[k] = p->turn[k] + ((s16)((w->turn[k] - p->turn[k]) << 6) >> 7); z->more = p->what & MORPH ? ((u8)p->more + (u8)w->more) >> 1 : p->more + ((s8)(w->more - p->more) >> 1); z->size = (p->size + w->size) >> 1; }
			else if (p->what & CLOUD && !(p->what & FLAT) && w->turn[0] > p->turn[0]) z->turn[0] = (p->turn[0] + w->turn[0]) >> 1;
		}
	}
	o->n = i; return o;
}
int main(void)
{
	u32 pic, last, here; typeof(job) *j = SHARED(&job); const Row *r;
	B(0xfffffe92) = 0x11; B(0xfffffe16) = 2; machine(); *(volatile u32 *)0x26000ffc = (u32)second; disc_open();
	ask(7); W(0x25B00400) = 0x020f; ask_for(SOUND_AT, SOUND_MANY, 0x00200000); read_all(); copy(0x25A00000, 0x00200000, SOUND_MANY * 2048); ask(6);
	ask(2);	/* the second processor on */
	pic = *(const u32 *)0x2007fff0; for (here = 0; here < SCENES - 1 && pic >= scene[here + 1].first; here++) ;
	ask_for(scene[here].sector, scene[here].many, BANK(here)); read_all(); set_up(here); if (here < SCENES - 1) ask_for(scene[here + 1].sector, scene[here + 1].many, BANK(here + 1));
	last = now(); while (now() != last + 4) ;
	sea[0].veil = sea[1].veil = -255; start_at = now() - pic * 2; W(0x25A00FFC) = start_at; last = now();
	for (;; )
	{
		u32 t, q;
		while (pic >= scene[here + 1].first)
		{
			if (here == SCENES - 1) for (;;) ;		/* the end: black */
			while (pictures && !(W(0x25D00010) & 2)) ;
			read_all(); set_up(++here); if (here < SCENES - 1) ask_for(scene[here + 1].sector, scene[here + 1].many, BANK(here + 1));
			sea[0].veil = sea[1].veil = -255; t = (now() - start_at + 2) >> 1; if (t > pic) pic = t;
		}
		q = pic - scene[here].first; { const u32 *rows = (const u32 *)(bank + pack.rows); r = (const Row *)(bank + pack.rows + rows[q >> 1]); if (q & 1 && (q >> 1) + 1 < pack.rows_n) r = between(r, (const Row *)(bank + pack.rows + rows[(q >> 1) + 1])); }
		j->row = r; j->taken = 0; j->done = 0; j->lock = 0; made[0] = 0; mark();
		W(0x21000000) = 0xffff; if (r->glow) glitter(r, pic); water(&sea[pictures & 1], r, pic); work(0); spent[0] = mark();
		while (!j->done) ;
		spent[1] = mark();
		while (pictures && !(W(0x25D00010) & 2)) ;		/* the one before is drawn */
		spent[2] = mark(); chain(pictures & 1); spent[3] = mark(); spent[4] = made[0]; spent[5] = *(volatile u16 *)SHARED(&made[1]); feed();
		while (now() < last + 2) ;
		t = now(); while (now() == t && !(R2(4) & 8)) ;
		W(V1 + 2) = area(pictures & 1) >> 3; W(V1) = 0x5000; W(0x25D00004) = 2; W(0x25D00002) = 3; show(&sea[(pictures + 1) & 1]); R2(0) = 0x8110;
		if (now() - last > 2) late++;
		last = now(); pictures++; pic++; t = (last - start_at) >> 1; if (t > pic) pic = t;
	}
}
