/* Solids, meshes, sprites and pieces of pictures into the lists the drawing chip reads. */
#include "engine.h"
#include <psxspu.h>

#define POOL 33000
#define N 1024
#define ENDS 64
#define OTS (2 * N + 2 * ENDS)
const Row *const cave = (const Row *)way_cave, *const track = (const Row *)way_slide;
static uint32_t ots[2][OTS], pool[2][POOL], *prim, *ot; static int cur, on = N, seed = 7; static uint32_t shown;
static DISPENV disp[2]; static DRAWENV denv[2];
volatile uint32_t now, song_at;
int H = 256, cx = 160, cy = 120, pace = 2, near = 40, far = 6000, zshift = 0, sx = UNIT, sy = UNIT, sz = UNIT; int32_t eye[3]; MATRIX view; uint32_t tint;
static int16_t lamps[3][3]; static MATRIX lampc;
SVECTOR gv[720]; CVECTOR gc[720]; uint32_t pxy[1100], pz[1100], pc[1100];
#define PAGE(m, x, y) getTPage(m, 0, x, y)
#define PAL(i) getClut(16 * (i), 240)
const Tex tex[] = { { PAGE(0, 384, 0), PAL(0), 0, 128, 63, 63 }, { PAGE(0, 384, 0), PAL(1), 64, 128, 63, 63 }, { PAGE(0, 384, 0), PAL(2), 128, 128, 63, 63 }, { PAGE(0, 384, 0), PAL(3), 192, 128, 63, 63 },
	{ PAGE(0, 384, 0), PAL(4), 0, 192, 63, 63 }, { PAGE(0, 384, 0), PAL(5), 64, 192, 63, 63 }, { PAGE(0, 384, 0), PAL(6), 128, 192, 63, 63 }, { PAGE(1, 384, 0), getClut(0, 241), 0, 0, 127, 127 }, { PAGE(0, 320, 0), PAL(7), 0, 224, 255, 31 }, { PAGE(0, 320, 0), PAL(8), 0, 0, 255, 31 } };

/* the figures' own sheets: nine in a row at the top, the others beside the second picture; their colours under them */
#define SHEET_X(i) (448 + 64 * ((i) % 9))
#define SHEET_Y(i) ((i) < 9 ? 0 : (i) < 18 ? 256 : 128)
#define ALL(P) { P(pink), P(blue), P(gold), P(plum), P(urchin), P(crab), P(puffer), P(jelly), P(hermit), P(cuttle), P(octopus), P(star), P(hunter), P(boss), P(kingcrab), P(kraken), P(moray), P(arm), P(eel) }
#define OF_SHEET(n) t_skin_##n
#define OF_INK(n) c_skin_##n
#define OF_SHAPE(n) m_o_##n
static const uint32_t *const sheets[] = ALL(OF_SHEET), *const inks[] = ALL(OF_INK), *const shapes[] = ALL(OF_SHAPE);
uint32_t chance(void) { seed = seed * 1103515245 + 12345; return (uint32_t)seed >> 16; }
static void picture(const uint32_t *d, int x, int y, int w, int h) { RECT r = { x, y, w, h }; LoadImage(&r, d); DrawSync(0); }
static void hall(void)      /* the sound chip's own echo, a large room */
{
	static const uint16_t room[] = { 0x01A5, 0x0139, 0x6000, 0x5000, 0x4C00, 0xB800, 0xBC00, 0xC000, 0x6000, 0x5C00, 0x15BA, 0x11BB, 0x14C2, 0x10BD, 0x11BC, 0x0DC1, 0x11C0, 0x0DC3, 0x0DC0, 0x09C1, 0x0BC4, 0x07C1, 0x0A00, 0x06CD, 0x09C2, 0x05C1, 0x05C0, 0x041A, 0x0274, 0x013A, 0x8000, 0x8000 };
	load(0x80000 - 0xADE0, pool[0], 0xADE0); SPU_REVERB_ADDR = (0x80000 - 0xADE0) >> 3;
	for (int i = 0; i < 32; i++) ((volatile uint16_t *)0xbf801dc0)[i] = room[i];
	SPU_REVERB_VOL_L = SPU_REVERB_VOL_R = 0x2600; SPU_CTRL |= 0x80;
}
void engine(void)
{
	ResetGraph(0); InitGeom(); SetVideoMode(MODE_NTSC); SpuInit(); hall();
	for (int i = 0; i < 2; i++) { SetDefDispEnv(&disp[i], 0, i * 256, 320, 240); SetDefDrawEnv(&denv[i], 0, i * 256, 320, 240); denv[i].isbg = 1; denv[i].dtd = 1; }
	picture(t_words, 320, 0, 64, 224); picture(t_cloud, 320, 224, 64, 32); picture(t_mirror, 384, 0, 64, 128); picture(c_mirror, 0, 241, 256, 1); picture(c_cloud, 112, 240, 16, 1); picture(c_words, 128, 240, 16, 1);
	const uint32_t *const t[] = { t_floor, t_water, t_rock, t_slide, t_glow, t_star, t_sun }, *const c[] = { c_floor, c_water, c_rock, c_slide, c_glow, c_star, c_sun };
	for (int i = 0; i < 7; i++) { picture(t[i], 384 + 16 * (i & 3), 128 + 64 * (i >> 2), 16, 64); picture(c[i], 16 * i, 240, 16, 1); }
	for (int i = 0; i < CAST; i++) { picture(sheets[i], SHEET_X(i), SHEET_Y(i), 64, 128); picture(inks[i], 448, 400 + i, 256, 1); }
	TIMER_CTRL(1) = 0x100; sound(); shown = now; ClearOTagR(ots[1], OTS); cur = 1; SetDispMask(1);
}
static inline void link(uint32_t *p, int len, int i);
void begin(void) { cur ^= 1; prim = pool[cur]; ClearOTagR(ots[cur], OTS); gte_SetGeomOffset(cx, cy); gte_SetGeomScreen(H); layer(BACK); prim[1] = 0xe6000001; link(prim, 1, ENDS - 1); /* every point drawn is marked, or the chip would not let it be seen through when used again */ layer(MAIN); sx = sy = sz = UNIT; }
void finish(void)
{
	DrawSync(0); if (now >= shown + pace) { uint32_t n = now; while (now == n); } else while (now < shown + pace);
	PutDispEnv(&disp[cur ^ 1]); shown = now; DrawOTagEnv(&ots[cur][OTS - 1], &denv[cur]);
}
void backdrop(uint32_t c) { for (int i = 0; i < 2; i++) setRGB0(&denv[i], c & 255, c >> 8 & 255, c >> 16 & 255); }
void layer(int l) { static const int at[] = { 0, ENDS, ENDS + N, ENDS + 2 * N }; ot = &ots[cur][at[l]]; on = l == TOP || l == BACK ? ENDS : N; }
static inline void link(uint32_t *p, int len, int i) { if (i >= on) i = on - 1; else if (i < 0) i = 0; p[0] = len << 24 | (ot[i] & 0xffffff); ot[i] = (uint32_t)p & 0xffffff; prim = p + len + 1; }
#define FULL (prim > pool[cur] + POOL - 64)
#define BLEND(k) (0xe1000200 | (k) << 5)      /* how what follows meets what is there, colours scattered */

/* ---- arithmetic */
int root(uint32_t v) { uint32_t r = 0, b = 1u << 30; while (b > v) b >>= 2; while (b) { if (v >= r + b) { v -= r + b; r = (r >> 1) + b; } else r >>= 1; b >>= 2; } return r; }
void unit(int32_t *v)
{
	int m = 0; for (int i = 0; i < 3; i++) { int a = v[i] < 0 ? -v[i] : v[i]; if (a > m) m = a; }
	while (m > 16000) { v[0] >>= 1; v[1] >>= 1; v[2] >>= 1; m >>= 1; }
	while (m && m < 8000) { v[0] <<= 1; v[1] <<= 1; v[2] <<= 1; m <<= 1; }
	int l = root(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); if (!l) l = 1; for (int i = 0; i < 3; i++) v[i] = v[i] * 4096 / l;
}
void turn(MATRIX *m, int ax, int ay, int az)
{
	int a = SIN(ax), b = COS(ax), c = SIN(ay), d = COS(ay), e = SIN(az), f = COS(az), ca = c * a >> 12, da = d * a >> 12;
	m->m[0][0] = (d * f + ca * e) >> 12; m->m[0][1] = (ca * f - d * e) >> 12; m->m[0][2] = c * b >> 12;
	m->m[1][0] = b * e >> 12; m->m[1][1] = b * f >> 12; m->m[1][2] = -a;
	m->m[2][0] = (da * e - c * f) >> 12; m->m[2][1] = (c * e + da * f) >> 12; m->m[2][2] = d * b >> 12;
}
void place(MATRIX *m, int x, int y, int z) { m->t[0] = x; m->t[1] = y; m->t[2] = z; }
void times(MATRIX *o, const MATRIX *a, const MATRIX *b)
{
	for (int i = 0; i < 3; i++) { int p = a->m[i][0], q = a->m[i][1], r = a->m[i][2]; for (int j = 0; j < 3; j++) o->m[i][j] = (p * b->m[0][j] + q * b->m[1][j] + r * b->m[2][j]) >> 12; }
}
static inline void through(const MATRIX *a, int x, int y, int z, int32_t *o) { for (int i = 0; i < 3; i++) o[i] = (a->m[i][0] * x + a->m[i][1] * y + a->m[i][2] * z) >> 12; }
static void cross(const int32_t *a, const int32_t *b, int32_t *o) { o[0] = (a[1] * b[2] - a[2] * b[1]) >> 12; o[1] = (a[2] * b[0] - a[0] * b[2]) >> 12; o[2] = (a[0] * b[1] - a[1] * b[0]) >> 12; }
void look_up(const int32_t *e, const int32_t *t, const int32_t *up)
{
	int32_t f[3], r[3], d[3]; for (int i = 0; i < 3; i++) { eye[i] = e[i]; f[i] = t[i] - e[i]; } unit(f); cross(f, up, r); unit(r); cross(f, r, d);
	for (int i = 0; i < 3; i++) { view.m[0][i] = r[i]; view.m[1][i] = d[i]; view.m[2][i] = f[i]; }
}
void look(int x, int y, int z, int tx, int ty, int tz, int roll) { int32_t e[3] = { x, y, z }, t[3] = { tx, ty, tz }, u[3] = { SIN(roll), -COS(roll), 0 }; look_up(e, t, u); }

/* ---- light */
void light(int i, int x, int y, int z, uint32_t c) { int32_t v[3] = { x, y, z }; unit(v); for (int k = 0; k < 3; k++) lamps[i][k] = v[k]; lampc.m[0][i] = (c & 255) << 4; lampc.m[1][i] = (c >> 8 & 255) << 4; lampc.m[2][i] = (c >> 16 & 255) << 4; gte_SetColorMatrix(&lampc); }
void ambient(uint32_t c) { gte_SetBackColor(c & 255, c >> 8 & 255, c >> 16 & 255); }
void fog(int a, int b, uint32_t c)
{
	int q = -(256 * a / (b - a) * b / H), r = (b << 12) / (b - a) << 12; __asm__ volatile("ctc2 %0, $27; ctc2 %1, $28" : : "r"(q), "r"(r)); far = b;
	gte_SetFarColor(c & 255, c >> 8 & 255, c >> 16 & 255);
}
uint32_t shade(uint32_t c, int k) { int r = (c & 255) * k >> 12, g = (c >> 8 & 255) * k >> 12, b = (c >> 16 & 255) * k >> 12; return RGB(r > 255 ? 255 : r, g > 255 ? 255 : g, b > 255 ? 255 : b); }

/* ---- solids */
static inline int faces(uint32_t a, uint32_t b, uint32_t c) { int r; __asm__ volatile("mtc2 %1, $12; mtc2 %2, $13; mtc2 %3, $14; nop; nop; cop2 0x01400006; mfc2 %0, $24; nop" : "=r"(r) : "r"(a), "r"(b), "r"(c)); return r; }
static int sort, tight; static uint32_t before;
static void paint(const uint16_t *f, int n, int four, int how, int sign)
{
	int coded = how & (ADD | HALF), code = (four ? 0x38 : 0x30) << 24 | (coded ? 2 << 24 : 0); uint32_t *p = prim;
	for (; n--; f += 4) {
		uint32_t a = pxy[f[0]], b = pxy[f[1]], c = pxy[f[2]]; if ((faces(a, b, c) ^ sign) >= 0) continue;
		int z = pz[f[0]] + pz[f[1]] + pz[f[2]]; if (four) z = (z + pz[f[3]]) >> 2; else z = z * 21 >> 6;
		if (tight && (pz[f[0]] < near || pz[f[1]] < near || pz[f[2]] < near || (four && pz[f[3]] < near))) continue;
		if (p > pool[cur] + POOL - 64) break;
		z = (z >> zshift) + sort; if (z >= on) z = on - 1; else if (z < 0) z = 0; uint32_t *q = p + 1;
		if (coded) *q++ = before;
		*q++ = (pc[f[0]] & 0xffffff) | code; *q++ = a; *q++ = pc[f[1]]; *q++ = b; *q++ = pc[f[2]]; *q++ = c; if (four) { *q++ = pc[f[3]]; *q++ = pxy[f[3]]; }
		p[0] = (q - p - 1) << 24 | (ot[z] & 0xffffff); ot[z] = (uint32_t)p & 0xffffff; p = q;
	}
	prim = p;
}
static uint16_t puv[1100]; uint32_t ink; int skin;
static void gleam(const uint16_t *f, int n, int four, int how, int sign)      /* a mirror, where what it shows depends on the way it looks */
{
	uint32_t *p = prim, code = (four ? 0x3c : 0x34) << 24, clut = tex[T_MIRROR].clut << 16, page = tex[T_MIRROR].page << 16;
	for (; n--; f += 4) {
		uint32_t a = pxy[f[0]], b = pxy[f[1]], c = pxy[f[2]]; if ((faces(a, b, c) ^ sign) >= 0) continue;
		int z = pz[f[0]] + pz[f[1]] + pz[f[2]]; if (four) z = (z + pz[f[3]]) >> 2; else z = z * 21 >> 6;
		if (z < near) continue; if (p > pool[cur] + POOL - 64) break;
		z = (z >> zshift) + sort; if (z >= on) z = on - 1; else if (z < 0) z = 0;
		p[1] = (pc[f[0]] & 0xffffff) | code; p[2] = a; p[3] = puv[f[0]] | clut; p[4] = pc[f[1]]; p[5] = b; p[6] = puv[f[1]] | page; p[7] = pc[f[2]]; p[8] = c; p[9] = puv[f[2]]; int len = 9;
		if (four) { p[10] = pc[f[3]]; p[11] = pxy[f[3]]; p[12] = puv[f[3]]; len = 12; }
		p[0] = len << 24 | (ot[z] & 0xffffff); ot[z] = (uint32_t)p & 0xffffff; p += len + 1;
	}
	prim = p;
}
static const uint16_t *hid[800]; static int hidden;      /* the faces that look away: the dark line is made of them */
static int whole;      /* a small round part, or a line, has one depth for all of it: its faces never cover each other */
static void wear(const uint16_t *f, int n, int four, int sign, const SVECTOR *q)      /* a figure's own sheet: the place on it is kept beside the normal */
{
	uint32_t *p = prim, *end = pool[cur] + POOL - 64, code = (four ? 0x3c : 0x34) << 24, clut = getClut(448, 400 + skin) << 16, page = PAGE(1, SHEET_X(skin), SHEET_Y(skin) & 256) << 16, low = (SHEET_Y(skin) & 128) << 8;
	for (; n--; f += 4) {
		uint32_t a = pxy[f[0]], b = pxy[f[1]], c = pxy[f[2]]; if ((faces(a, b, c) ^ sign) >= 0) { hid[hidden++] = f; continue; }
		int z = whole; if (z < 0) { z = pz[f[0]] + pz[f[1]] + pz[f[2]]; if (four) z = (z + pz[f[3]]) >> 2; else z = z * 21 >> 6; if (z < near) continue; z = z >> zshift; if (z >= on) z = on - 1; }
		if (p > end) break;
		p[1] = (pc[f[0]] & 0xffffff) | code; p[2] = a; p[3] = ((uint16_t)q[f[0]].pad + low) | clut; p[4] = pc[f[1]]; p[5] = b; p[6] = ((uint16_t)q[f[1]].pad + low) | page; p[7] = pc[f[2]]; p[8] = c; p[9] = ((uint16_t)q[f[2]].pad + low); int len = 9;
		if (four) { p[10] = pc[f[3]]; p[11] = pxy[f[3]]; p[12] = ((uint16_t)q[f[3]].pad + low); len = 12; }
		p[0] = len << 24 | (ot[z] & 0xffffff); ot[z] = (uint32_t)p & 0xffffff; p += len + 1;
	}
	prim = p;
}
static void rim(const uint16_t **l, int n, int four)      /* the inside of a slightly larger solid, in one colour: only its edge is seen */
{
	uint32_t *p = prim, *end = pool[cur] + POOL - 64, code = (four ? 0x28 : 0x20) << 24 | ink, len = (4 + four) << 24, last = ot[whole];
	while (n-- && p < end) { const uint16_t *f = *l++; p[0] = len | (last & 0xffffff); last = (uint32_t)p; p[1] = code; p[2] = pxy[f[0]]; p[3] = pxy[f[1]]; p[4] = pxy[f[2]]; if (four) p[5] = pxy[f[3]]; p += 5 + four; }
	ot[whole] = last & 0xffffff; prim = p;
}
static MATRIX seen, lit; static int away, blend_to; void (*bend)(SVECTOR *); static SVECTOR soft[2][510];
static int stand(const MATRIX *w, int r)      /* where a solid is for the eye; no if it cannot be seen */
{
	int32_t t[3]; through(&view, w->t[0] - eye[0], w->t[1] - eye[1], w->t[2] - eye[2], t);
	if (t[2] + r < near || t[2] - r > far) return 0;
	int e = (t[2] + r) * 170 / H, g = (t[2] + r) * (cy > 120 ? cy + 10 : 250 - cy) / H; if (t[0] - r > e || t[0] + r < -e || t[1] - r > g || t[1] + r < -g) return 0;
	away = t[2]; times(&seen, &view, w); int s[3] = { sx, sy, sz }; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) seen.m[i][j] = seen.m[i][j] * s[j] >> 12;
	gte_SetRotMatrix(&seen); gte_ldtr(t[0], t[1], t[2]); tight = t[2] - r < near + 20; return 1;
}
static const SVECTOR *mould(const SVECTOR *a, const SVECTOR *b, SVECTOR *o, int n)      /* between two poses, and bent */
{
	int k = blend_to; if (n > 510) return a; SVECTOR *s = o; for (int i = n; i--; a++, b++, s++) { if (k) { s->vx = a->vx + ((b->vx - a->vx) * k >> 12); s->vy = a->vy + ((b->vy - a->vy) * k >> 12); s->vz = a->vz + ((b->vz - a->vz) * k >> 12); } else *s = *a; if (bend) bend(s); } return o;
}
void solid(const uint32_t *md, const MATRIX *w, int how)
{
	const Model *m = (const Model *)md; int a = sx < 0 ? -sx : sx, s = a > sy ? a : sy, n = m->nv; if (FULL || !stand(w, (m->r * s >> 12) + 1)) return;
	const SVECTOR *v = m->v, *q = v + n; const uint32_t *c = (const uint32_t *)(q + n); const uint16_t *f = (const uint16_t *)(c + n); int sign = sx < 0 ? -1 : 0, i;
	const SVECTOR *hull = (const SVECTOR *)(f + (m->nq + m->nt) * 4), *h = hull; if (blend_to || bend) { v = mould(v, hull + n, soft[0], n); if (how & INKED && n <= 510) { const SVECTOR *a = m->v; SVECTOR *o = soft[1]; h = o; for (i = 0; i < n; i++, a++, hull++, o++) { o->vx = soft[0][i].vx + hull->vx - a->vx; o->vy = soft[0][i].vy + hull->vy - a->vy; o->vz = soft[0][i].vz + hull->vz - a->vz; } } }
	if (how & MIRROR) {      /* 58 steps of the picture from its middle to its edge */
		for (i = 0; i < 9; i++) seen.m[i / 3][i % 3] = seen.m[i / 3][i % 3] * 58 >> 6;
		int k = 4096 * 4096 / (s ? s : 1); for (i = 0; i < 9; i++) seen.m[i / 3][i % 3] = seen.m[i / 3][i % 3] * k >> 12; gte_SetLightMatrix(&seen);
	} else if (!(how & PLAIN)) {
		for (i = 0; i < 3; i++) for (int j = 0; j < 3; j++) { int e = (lamps[i][0] * w->m[0][j] + lamps[i][1] * w->m[1][j] + lamps[i][2] * w->m[2][j]) >> 12; lit.m[i][j] = j == 0 && sx < 0 ? -e : e; }
		gte_SetLightMatrix(&lit);
	}
	if (how & SKIN) { static const uint32_t cloth = 0x969696; gte_ldrgb(&cloth); }
	for (i = 0; i < n; i += 3, v += 3) {
		gte_ldv3c(v); gte_rtpt(); gte_stsxy3c(&pxy[i]); gte_stsz3c(&pz[i]);
		if (how & TINT) { if (how & PLAIN) { pc[i] = pc[i + 1] = pc[i + 2] = tint; continue; } }
		else if (how & PLAIN) { gte_ldrgb3c(c + i); gte_dpct(); gte_strgb3(&pc[i], &pc[i + 1], &pc[i + 2]); continue; }
		if (how & MIRROR) {
			for (int k = 0; k < 3; k++) { int x, y; gte_ldv0(q + i + k); gte_llv0(); __asm__ volatile("mfc2 %0, $9; mfc2 %1, $10; nop" : "=r"(x), "=r"(y)); puv[i + k] = clamp(64 + (x >> 6), 1, 126) | clamp(64 + (y >> 6), 1, 126) << 8; pc[i + k] = tint; }
			continue;
		}
		if (how & SKIN) { gte_ldv3c(q + i); gte_ncdt(); gte_strgb3(&pc[i], &pc[i + 1], &pc[i + 2]); continue; }
#define ONE_LIT(k) gte_ldv0(q + i + k); gte_ldrgb(how & TINT ? &tint : c + i + k); gte_ncds(); gte_strgb(&pc[i + k]);
		ONE_LIT(0) ONE_LIT(1) ONE_LIT(2)
	}
	before = BLEND(how & ADD ? 1 : 0); sort = 0;
	if (how & SKIN) {
		int d = 0; for (i = 0; i < 4; i++) d += pz[n * i >> 2]; d >>= 2; whole = n < 64 && !tight ? clamp(d >> zshift, 0, on - 1) : -1; hidden = 0; wear(f, m->nq, 1, sign, q); int first = hidden; wear(f + m->nq * 4, m->nt, 0, sign, q); if (!(how & INKED) || tight || away > 3 * H * (s >> 4) >> 8) return;      /* too far for its line to be seen */
		v = h; for (i = 0; i < n; i += 3, v += 3) { gte_ldv3c(v); gte_rtpt(); gte_stsxy3c(&pxy[i]); gte_stsz3c(&pz[i]); }
		whole = clamp((n < 64 ? d + 12 : away + (m->r * s >> 14)) >> zshift, 0, on - 1); rim(hid, first, 1); rim(hid + first, hidden - first, 0); return;
	}
	if (how & MIRROR) { gleam(f, m->nq, 1, how, sign); gleam(f + m->nq * 4, m->nt, 0, how, sign); }
	else { paint(f, m->nq, 1, how, sign); paint(f + m->nq * 4, m->nt, 0, how, sign); }
}
void part(const uint32_t *md, const MATRIX *w, int x, int y, int z, const MATRIX *r, int how, int left)
{
	MATRIX m; int32_t t[3]; times(&m, w, r); through(w, x * sx >> 12, y * sy >> 12, z * sz >> 12, t); place(&m, w->t[0] + t[0], w->t[1] + t[1], w->t[2] + t[2]);
	if (left) sx = -sx; solid(md, &m, how); if (left) sx = -sx;
}
/* the figures, made from the game's own models */
static const uint32_t line[CAST] = { RGB(138, 31, 85), RGB(18, 90, 102), RGB(122, 82, 0), RGB(67, 32, 126), RGB(36, 16, 74), RGB(77, 20, 32), RGB(28, 74, 42), RGB(42, 58, 124), RGB(74, 36, 18), RGB(90, 31, 74), RGB(26, 26, 85), RGB(122, 74, 8), RGB(58, 63, 102), RGB(36, 16, 74), RGB(74, 15, 28), RGB(71, 15, 51), RGB(77, 38, 8), RGB(71, 15, 51), RGB(77, 38, 8) };
void axolotl(int kind, const MATRIX *w, const Pose *p, int how)
{
	static const uint32_t *const limb[4][4] = { { m_o_pink_gill, m_o_pink_arm, m_o_pink_leg, m_o_pink_tail }, { m_o_blue_gill, m_o_blue_arm, m_o_blue_leg, m_o_blue_tail }, { m_o_gold_gill, m_o_gold_arm, m_o_gold_leg, m_o_gold_tail }, { m_o_plum_gill, m_o_plum_arm, m_o_plum_leg, m_o_plum_tail } };
	static const int16_t at[3][4] = { { 42, 7, 592, 3650 }, { 27, 7, 205, 4096 }, { 8, 7, -182, 3370 } };
	const uint32_t *const *b = limb[kind]; MATRIX r; int keep = sx; if (!(how & MIRROR)) how = SKIN | INKED; skin = kind; ink = line[kind]; solid(shapes[kind], w, how);
	for (int i = 0; i < 3; i++) { int a = at[i][2] + p->gills; sx = keep * at[i][3] >> 12; int x = 40 * keep / sx; turn(&r, 0, 0, -a); part(b[0], w, x, -at[i][0], at[i][1], &r, how, 0); turn(&r, 0, 0, a); part(b[0], w, -x, -at[i][0], at[i][1], &r, how, 1); } sx = keep;
	int u = clamp(p->right * 5 >> 3, -700, 400), v = clamp(p->left * 5 >> 3, -700, 400); turn(&r, 0, p->swing, -u); part(b[1], w, 24, 21, -13, &r, how, 0); turn(&r, 0, p->swing, v); part(b[1], w, -24, 21, -13, &r, how, 1);
	turn(&r, p->legs, 0, 0); part(b[2], w, 17, 38, 0, &r, how, 0); turn(&r, -p->legs, 0, 0); part(b[2], w, -17, 38, 0, &r, how, 1); turn(&r, 0, p->tail >> 1, 0); part(b[3], w, 0, 34, 13, &r, how, 0);
}
void figure(int kind, const MATRIX *w, int k) { skin = kind; ink = line[kind]; blend_to = kind < ARM ? k : 0; solid(shapes[kind], w, SKIN | INKED); blend_to = 0; }

void joint(int kind, const MATRIX *w, int x, int y, int z, const MATRIX *r) { skin = kind; ink = line[kind]; part(shapes[kind], w, x, y, z, r, SKIN | INKED, 0); }

/* ---- meshes: corners in gv and colours in gc, from o */
void net(const int32_t *o, int n)
{
	int32_t t[3]; through(&view, o[0] - eye[0], o[1] - eye[1], o[2] - eye[2], t); gte_SetRotMatrix(&view); gte_ldtr(t[0], t[1], t[2]);
	const uint32_t *c = (const uint32_t *)gc;
	for (int i = 0; i < n; i++) { gte_ldv0(&gv[i]); gte_rtps(); gte_ldrgb(c + i); gte_stsxy2(&pxy[i]); __asm__ volatile("swc2 $19, 0(%0)" : : "r"(&pz[i]) : "memory"); gte_dpcs(); gte_strgb(&pc[i]); }
}
void cells(int w, int h, int t, int how, int away)
{
	const Tex *x = &tex[t]; int blend = how & ADD ? 1 : 0; uint32_t u0 = x->u | x->v << 8 | x->clut << 16, u1 = (x->u + 63) | x->v << 8 | (uint32_t)(x->page | blend << 5) << 16, u2 = x->u | (x->v + 63) << 8, u3 = (x->u + 63) | (x->v + 63) << 8, code = how & (ADD | HALF) ? 0x3e000000 : 0x3c000000;
	for (int j = 0; j < h - 1; j++) for (int i = 0; i < w - 1; i++) {
		int a = j * w + i, b = a + 1, c = a + w, d = c + 1; if (pz[a] < near || pz[b] < near || pz[c] < near || pz[d] < near) continue;
		int z = (pz[a] + pz[b] + pz[c] + pz[d]) >> 2; if (z > far || FULL) continue;
		if (!(how & BOTH) && faces(pxy[a], pxy[b], pxy[c]) <= 0) continue;
		int xa = (int16_t)pxy[a], xb = (int16_t)pxy[b], xc = (int16_t)pxy[c], xd = (int16_t)pxy[d]; if ((xa < 0 && xb < 0 && xc < 0 && xd < 0) || (xa > 320 && xb > 320 && xc > 320 && xd > 320)) continue;
		uint32_t *p = prim;
		if (t == T_PLAIN) { p[1] = BLEND(blend); p[2] = (pc[a] & 0xffffff) | (how & (ADD | HALF) ? 0x3a000000 : 0x38000000); p[3] = pxy[a]; p[4] = pc[b]; p[5] = pxy[b]; p[6] = pc[c]; p[7] = pxy[c]; p[8] = pc[d]; p[9] = pxy[d]; link(p, 9, (z >> zshift) + away); continue; }
		p[1] = (pc[a] & 0xffffff) | code; p[2] = pxy[a]; p[3] = u0; p[4] = pc[b]; p[5] = pxy[b]; p[6] = u1; p[7] = pc[c]; p[8] = pxy[c]; p[9] = u2; p[10] = pc[d]; p[11] = pxy[d]; p[12] = u3; link(p, 12, (z >> zshift) + away);
	}
}

/* ---- what is flat */
void eyes(const int32_t *o) { int32_t t[3]; through(&view, o[0] - eye[0], o[1] - eye[1], o[2] - eye[2], t); gte_SetRotMatrix(&view); gte_ldtr(t[0], t[1], t[2]); }
static uint32_t *four(uint32_t *p, int x, int y, int w, int h, uint32_t u0, uint32_t u1, uint32_t u2, uint32_t u3, uint32_t rgb, int blend)
{
	*p++ = rgb | (blend ? 0x2e000000 : 0x2c000000); *p++ = (x & 0xffff) | y << 16; *p++ = u0; *p++ = ((x + w) & 0xffff) | y << 16; *p++ = u1; *p++ = (x & 0xffff) | (y + h) << 16; *p++ = u2; *p++ = ((x + w) & 0xffff) | (y + h) << 16; *p++ = u3; return p;
}
static void stamp(int x, int y, int w, int h, int t, uint32_t rgb, int blend, int depth)
{
	const Tex *q = &tex[t]; uint32_t pg = (uint32_t)(q->page | (blend ? blend - 1 : 0) << 5) << 16; int u = q->u, v = q->v, a = u + q->w, b = v + q->h; if (FULL) return;
	four(prim + 1, x, y, w, h, u | v << 8 | q->clut << 16, a | v << 8 | pg, u | b << 8, a | b << 8, rgb, blend); link(prim, 9, depth);
}
static void halo(int x, int y, int r, uint32_t rgb, int depth)      /* a large glow, round and smooth: a wide one and a small one inside */
{
	for (int k = 0; k < 2; k++) { uint32_t c = shade(rgb, k ? 1700 : 1900); for (int i = 0; i < 12; i += 2) {
		uint32_t *p = prim; if (FULL) return; *++p = BLEND(1); int a = i * 4096 / 12;
#define RIM(j) (((x + (COS(a + (j) * 341) * r >> 12)) & 0xffff) | (y + (SIN(a + (j) * 341) * r >> 12)) << 16)
		*++p = 0x3a000000; *++p = RIM(0); *++p = 0; *++p = RIM(1); *++p = c; *++p = (x & 0xffff) | y << 16; *++p = 0; *++p = RIM(2); link(prim, 9, depth); }
		r = r * 7 / 16; }
}
int sprite(int x, int y, int z, int size, int t, uint32_t rgb, int blend)
{
	SVECTOR v = { x, y, z, 0 }; int32_t xy, d; gte_ldv0(&v); gte_rtps(); gte_stsxy2(&xy); __asm__ volatile("swc2 $19, 0(%0)" : : "r"(&d) : "memory"); if (d < near || d > far) return 0;
	int s = size * H / d, px = (int16_t)xy, py = xy >> 16; if (s < 1 || px + s < 0 || px - s > 320 || py + s < 0 || py - s > 240 || s > 500) return 0;
	if (t == T_GLOW && s > 18) halo(px, py, s, rgb, (d >> zshift) - 6); else stamp(px - s, py - s, 2 * s, 2 * s, t, rgb, blend, (d >> zshift) - 6); return xy;
}
void flat(int x, int y, int w, int h, int t, uint32_t rgb, int blend, int depth) { stamp(x, y, w, h, t, rgb, blend, depth); }
void corner4(const int16_t *xy, const uint32_t *rgb, int blend, int depth)
{
	uint32_t *p = prim; if (FULL) return; *++p = BLEND(blend ? blend - 1 : 0); for (int i = 0; i < 4; i++) { *++p = rgb[i] | (i ? 0 : blend ? 0x3a000000 : 0x38000000); *++p = (xy[2 * i] & 0xffff) | xy[2 * i + 1] << 16; } link(prim, 9, depth);
}
void band(int y0, int y1, uint32_t a, uint32_t b, int blend, int depth) { int16_t q[] = { 0, y0, 320, y0, 0, y1, 320, y1 }; uint32_t c[] = { a, a, b, b }; corner4(q, c, blend, depth); }
void again(int x, int y, int w, int h, int u, int v, int uw, int vh, uint32_t rgb, int blend, int depth, int other)
{      /* pictures live at the left of the memory: a page is 256 wide, so the caller asks for less */
	int px = u >= 160 ? 64 : 0, page = getTPage(2, blend ? blend - 1 : 0, px, (cur ^ other) * 256); u -= px; uint32_t *p = prim; if (FULL) return;
	p[1] = 0x01000000; p[2] = 0xe1000200 | page; int a = u + uw, b = v + vh; if (a > 255) a = 255; four(p + 3, x, y, w, h, u | v << 8, a | v << 8 | (uint32_t)page << 16, u | b << 8, a | b << 8, rgb, blend); link(p, 11, depth);
}
void words(int line, int x, int y, int t, int gone)      /* sixteen slices that arrive one after the other, and wave */
{
	const Tex *q = &tex[T_WORDS]; layer(TOP);
	for (int i = 0; i < 16; i++) {
		int k = ease(t, i * 2, i * 2 + 16), g = 4096 - ease(gone, i * 2, i * 2 + 16); if (g < k) k = g; if (k <= 0 || FULL) continue; int h = 32 * k >> 12, u = i * 16, dy = SIN(t * 40 + i * 260) * 3 >> 12;
		uint32_t v = line * 32, *p = prim; four(p + 1, x + u, y + 16 - h / 2 + dy, 16, h, u | v << 8 | q->clut << 16, (u + 15) | v << 8 | (uint32_t)q->page << 16, u | (v + 31) << 8, (u + 15) | (v + 31) << 8, 0x808080, 0); link(p, 9, 8);
	}
	layer(MAIN);
}
void card(int u, int w)      /* the four corners that net has just seen, with a piece of the clouds */
{
	const Tex *q = &tex[T_CLOUD]; if (FULL) return; uint32_t *p = prim; layer(BACK); p[1] = 0x2c808080; p[2] = pxy[0]; p[3] = u | q->v << 8 | q->clut << 16; p[4] = pxy[1]; p[5] = (u + w) | q->v << 8 | (uint32_t)q->page << 16; p[6] = pxy[2]; p[7] = u | 255 << 8; p[8] = pxy[3]; p[9] = (u + w) | 255 << 8; link(p, 9, 30); layer(MAIN);
}
