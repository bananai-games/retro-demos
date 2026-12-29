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
#define DATA 0x06040000UL	/* what the cartridge holds is copied here, */
#define ROWS_AT 0x00200000UL	/* the director's rows to the slower memory */
#define CART 0x22000000UL
enum { FOCAL = 280, MIDX = 160, MIDY = 120, MOST = 760, BUCKETS = 1024, NEAR = 24 };

typedef struct { s16 eye[3], look[9], sun[3], base, fog, sky_x, sky_y, veil, tint, glow, sun_at[3], n; } Row;
typedef struct { u16 what; s16 at[3], turn[3]; u8 size; s8 more; } Item;
typedef struct { u16 corners, faces, reach, spare; } Solid;		/* corners: x y z and a direction; faces: four corners, a paint */
typedef struct { u16 k[4], paint, spare; } Face;
typedef struct { u16 ctrl, link, pmod, colr, srca, size; s16 x[8]; u16 grda, spare; } Command;
typedef struct { u16 srca, size, pmod, colr; } Sprite;
typedef struct { s32 x, y, z; s16 sx, sy, light, wet; } Point;
enum { SPRITE = 0x8000, WET = 0x4000, MIRROR = 0x2000, FLAT = 0x1000, WHICH = 0x0fff };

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
static const s16 *wave(void) { return (const s16 *)(DATA + AT_WAVE); }
#define SIN(a) wave()[(a) & 1023]
#define COS(a) wave()[((a) + 256) & 1023]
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
		if (p->x > 2700 || p->x < -2700) x = p->x > 0 ? 1000 : -1000;
		if (p->y > 2700 || p->y < -2700) y = p->y > 0 ? 1000 : -1000;
		p->sx = x > 1000 ? 1000 : x < -1000 ? -1000 : x; p->sy = y > 1000 ? 1000 : y < -1000 ? -1000 : y;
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
		const u16 *t = (const u16 *)(DATA + AT_TILES) + (paint & 0x7fff) * 2;
		if (kind) { o->ctrl = 0x1004; o->pmod = 0xc0; o->colr = 0x2800 | (8 * 16 + 4); return; }
		o->ctrl = 0x1002; o->pmod = 0x10ec; o->srca = t[0]; o->size = t[1]; ramp = (const u16 *)(DATA + AT_PAINTS) + fog * 34;
	}
	else
	{
		ramp = (const u16 *)(DATA + AT_PAINTS) + (paint * 16 + fog) * 34;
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
static void solid(int me, const Row *r, const Item *it, Point *P)
{
	const u32 *at = (const u32 *)(DATA + AT_SOLIDS); const Solid *s; const s16 *v; const Face *f; s16 m[9], w[9], l[4], h[3]; s32 t[3], d[3], light, fog, bias = it->more * 2; Point *p; int i, k, kind = it->what & MIRROR; u32 size = it->size;
	s = (const Solid *)(DATA + AT_SOLIDS + at[it->what & WHICH]); v = (const s16 *)(s + 1); f = (const Face *)(v + s->corners * 6);
	turn(w, it->turn);
	for (i = 0; i < 3; i++) d[i] = it->at[i] - r->eye[i];
	if (kind) { d[1] = -it->at[1] - r->eye[1]; w[3] = -w[3]; w[4] = -w[4]; w[5] = -w[5]; }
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
	for (i = s->corners, p = P; i; i--, v += 6, p++)
	{
		p->x = (dot(m, v) >> 16) + t[0]; p->y = (dot(m + 3, v) >> 16) + t[1]; p->z = (dot(m + 6, v) >> 16) + t[2];
		light = (dot(l, v + 3) >> 16) + r->base; p->light = light < 0 ? 0 : light > 31 ? 31 : light;
		if (it->what & WET) p->wet = (dot(h, v) >> 16) + it->at[1];
		seen(p);
	}
	for (i = s->faces; i; i--, f++)
	{
		const Point *a = P + f->k[0], *b = P + f->k[1], *c = P + f->k[2], *e = P + f->k[3];
		if (it->what & WET)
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
static void sprite(int me, const Row *r, const Item *it)
{
	const Sprite *s = (const Sprite *)(DATA + AT_SPRITES) + (it->what & 0x7ff); Command *o; s32 t[3]; int i, wide, tall;
	if (it->what & FLAT)		/* a caption: at a place on the screen */
	{
		if (!(o = fresh(me, 0))) return;
		o->ctrl = 0x1000; o->pmod = s->pmod; o->colr = s->colr; o->srca = s->srca; o->size = s->size; o->x[0] = it->at[0]; o->x[1] = it->at[1]; return;
	}
	for (i = 0; i < 3; i++) { const s16 *q = r->look + i * 3; t[i] = DOWN(q[0] * (it->at[0] - r->eye[0]) + q[1] * (it->at[1] - r->eye[1]) + q[2] * (it->at[2] - r->eye[2])); }
	if (t[2] < NEAR * 2) return;
	DIVIDE(FOCAL << 14, t[2]); i = DIVIDED; t[0] = t[0] * i >> 14; t[1] = t[1] * i >> 14; wide = it->turn[0] * i >> 14; tall = it->turn[1] * i >> 14; if (!wide) wide = 1; if (!tall) tall = 1;
	if (wide > 500 || t[0] - wide > MIDX || t[0] + wide < -MIDX || t[1] - tall > MIDY || t[1] + tall < -MIDY) return;
	i = (t[2] >> 2) + it->more * 2; if (!(o = fresh(me, it->turn[2] ? SKY_AT : i < 0 ? 0 : i >= WATER_AT ? WATER_AT - 1 : i))) return;
	o->ctrl = 0x1a01; o->pmod = s->pmod; o->colr = s->colr; o->srca = s->srca; o->size = s->size; o->x[0] = t[0]; o->x[1] = t[1]; o->x[2] = wide; o->x[3] = tall;
}
/* Both processors: each takes the next item until there are no more. */
static void work(int me)
{
	static Point many[2][360]; const Row *r = ((typeof(job) *)SHARED(&job))->row; typeof(job) *j = SHARED(&job); int n;
	for (;;)
	{
		while (__builtin_expect(({ int t; __asm__ __volatile__("tas.b @%1\n\tmovt %0" : "=r"(t) : "r"(&j->lock) : "t", "memory"); !t; }), 0)) ;
		n = j->taken++; j->lock = 0;
		if (n >= r->n) return;
		{ const Item *it = (const Item *)(r + 1) + n; if (it->what & SPRITE) sprite(me, r, it); else solid(me, r, it, many[me]); }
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
	const Sprite *s = (const Sprite *)(DATA + AT_SPRITES) + SPRITE_DASH; const s16 *q = r->look; s32 x, y, z, k, hor, i; Command *o; u32 h;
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
	const s16 *q = r->look; s32 high = -r->eye[1], v, i, far, g = q[3 + 1], h = -120 * q[4] + FOCAL * q[7]; if (high < 8) high = 8;
	for (v = 0; v < 240; v++, h += g)
	{
		if (h <= high * 1100) { s->k[v] = 0x80000000; s->line[v] = 512 + 127; continue; }
		L(0xffffff00) = h; L(0xffffff10) = high >> 2; L(0xffffff14) = high << 30; i = DIVIDED;
		far = i >> 16; i += (i >> 11) * (SIN((i >> 13) + t * 9) + SIN((i >> 15) - t * 6)) >> 10; s->k[v] = i & 0xffffff;
		s->line[v] = 512 + (far * high * 5 > 127 * 64 ? 127 : far * high * 5 >> 6);
	}
	s->dx = q[0] << 2; s->dy = q[2] << 2; s->dxst = q[3] << 2; s->dyst = q[5] << 2;
	s->xst = (-160 * q[0] - 120 * q[3] + FOCAL * q[6]) << 2; s->yst = (-160 * q[2] - 120 * q[5] + FOCAL * q[8]) << 2;
	s->mx = ((r->eye[0] + (t >> 2)) & 511) << 16; s->my = (r->eye[2] & 255) << 16; s->sky_x = r->sky_x; s->sky_y = r->sky_y; s->veil = r->veil; s->phase = t * 2;
}
static void show(const Sea *s)
{
	volatile u32 *o = (volatile u32 *)(V2 + 0x20000), *c = (volatile u32 *)0x25F00400; volatile u16 *n = (volatile u16 *)(V2 + 0x20600); const u32 *ramp = (const u32 *)(DATA + AT_RAMP); int i;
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
	copy(DATA, CART + CART_DATA, SIZE_DATA); copy(ROWS_AT, CART + CART_ROWS, SIZE_ROWS);
	copy(V1 + TILES_IN, CART + CART_VDP1, SIZE_VDP1);
	copy(V2, CART + CART_SEA, 0x20000); copy(V2 + 0x40000, CART + CART_SKY, 0x20000);
	for (i = 0; i < 0x1000; i += 4) L(0x25F00000 + i) = 0;
	R2(0x0E) = 0x2000 | 0x0300 | 3 | 1 << 2;		/* colours of 24 bits; bank A0 the sea, A1 its distances, B the sky */
	copy(0x25F00000, CART + CART_CRAM, 0x1000);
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
int main(void)
{
	const u32 *rows; u32 pic, last; typeof(job) *j = SHARED(&job); const Row *r;
	B(0xfffffe92) = 0x11; B(0xfffffe16) = 2; machine(); rows = (const u32 *)(ROWS_AT); *(volatile u32 *)0x26000ffc = (u32)second;
	ask(7); W(0x25B00400) = 0x020f; copy(0x25A00000, CART + CART_SOUND, SIZE_SOUND); ask(6);
	ask(2);	/* the second processor on */
	last = now(); start_at = last + 4; pic = *(const u32 *)(CART + CART_FIRST);
	{ u32 from = pic; while (now() != last + 4) ; R2(0x00) = 0x8110; start_at = now() - from * 2; W(0x25A00FFC) = start_at; }
	for (;; )
	{
		u32 t; r = (const Row *)(ROWS_AT + rows[pic % ROWS]);
		j->row = r; j->taken = 0; j->done = 0; j->lock = 0; made[0] = 0; mark();
		W(0x21000000) = 0xffff; glitter(r, pic); water(&sea[pic & 1], r, pic); work(0); spent[0] = mark();
		while (!j->done) ;
		spent[1] = mark();
		while (pictures && !(W(0x25D00010) & 2)) ;		/* the one before is drawn */
		spent[2] = mark(); chain(pictures & 1); spent[3] = mark(); spent[4] = made[0]; spent[5] = *(volatile u16 *)SHARED(&made[1]);
		while (now() < last + 2) ;
		t = now(); while (now() == t && !(R2(4) & 8)) ;
		W(V1 + 2) = area(pictures & 1) >> 3; W(V1) = 0x5000; W(0x25D00004) = 2; W(0x25D00002) = 3; show(&sea[(pic + 1) & 1]); 
		if (now() - last > 2) late++;
		last = now(); pictures++; pic++; t = (last - start_at) >> 1; if (t > pic) pic = t;
	}
}
