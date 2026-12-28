/* The six scenes: each says, for a picture at time t (sixtieths of a second), all that is in it. */
#include "engine.h"
#define BEAT 28
static const MATRIX still = { { { UNIT, 0, 0 }, { 0, UNIT, 0 }, { 0, 0, UNIT } }, { 0, 0, 0 } };
static int hash(int a) { uint32_t h = a * 2654435761u; h ^= h >> 13; h *= 1274126177u; return (h >> 12) & 4095; }      /* always the same chance for the same number */
static int hop(int t) { int s = SIN(t * 2048 / BEAT); return s < 0 ? -s : s; }      /* once a beat, up and down */
static uint32_t blend3(uint32_t a, uint32_t b, int k) { return RGB(mix(a & 255, b & 255, k), mix(a >> 8 & 255, b >> 8 & 255, k), mix(a >> 16 & 255, b >> 16 & 255, k)); }
static inline void dye(int i, int r, int g, int b) { gc[i].r = r > 255 ? 255 : r; gc[i].g = g > 255 ? 255 : g; gc[i].b = b > 255 ? 255 : b; }
static inline void at(int i, int x, int y, int z) { gv[i].vx = x; gv[i].vy = y; gv[i].vz = z; }

/* the sky: colours at heights, in a hundredth of a turn's worth of picture, that lean when the eye leans */
static void sky(int n, const int16_t *e, const uint32_t *c)
{
	int ux = -view.m[0][1], uy = -view.m[1][1], uz = -view.m[2][1], l = root(ux * ux + uy * uy); if (l < 64) { ux = 0; uy = -4096; l = 4096; } ux = ux * 4096 / l; uy = uy * 4096 / l;
	int mid = uz * H * 5 / 4 >> 12; layer(BACK);      /* how high the middle of the picture looks */
	for (int i = 0; i < n - 1; i++) {
		int a = clamp(e[i] - mid, -300, 300), b = clamp(e[i + 1] - mid, -300, 300); if (a == b) continue; int16_t q[8]; uint32_t k[4] = { c[i], c[i], c[i + 1], c[i + 1] };
		int xa = cx + (ux * a >> 12), ya = cy + (uy * a >> 12), xb = cx + (ux * b >> 12), yb = cy + (uy * b >> 12), px = -uy * 300 >> 12, py = ux * 300 >> 12;
		q[0] = xa - px; q[1] = ya - py; q[2] = xa + px; q[3] = ya + py; q[4] = xb - px; q[5] = yb - py; q[6] = xb + px; q[7] = yb + py; corner4(q, k, 0, 60);
	}
	layer(MAIN);
}
static void stars(int n, int t) { layer(BACK); for (int i = 0; i < n; i++) { int k = 68 + (SIN(t * 30 + hash(i) * 7) >> 6), s = 3 + hash(i + 99) % 6; flat((hash(i * 3) * 340 >> 12) - 10, hash(i * 3 + 1) * 150 >> 12, s, s, T_STAR, k * 0x10101, 2, 40); } layer(MAIN); }
/* a cloud, a sun: something flat in a far direction */
static void afar(int x, int y, int z, int size, int t, uint32_t rgb, int blend) { eyes(eye); layer(BACK); far += 100000; sprite(x, y, z, size, t, rgb, blend); far -= 100000; layer(MAIN); }
static void dancer(int kind, int x, int y, int z, int yaw, int t, int how)
{
	MATRIX w; Pose p; int h = hop(t), s = SIN(t * 1024 / BEAT), q = (t / (BEAT * 4)) & 1; turn(&w, 0, yaw + (s * 160 >> 12), s * 90 >> 12); int keep = sy; sx = sz = keep * (4096 + 260 - (h * 420 >> 12)) >> 12; sy = keep * (3860 + (h * 420 >> 12)) >> 12;
	place(&w, x, y - (61 * sy >> 12) - (h * 26 >> 12), z); p.left = q ? 700 + (h * 500 >> 12) : s * 700 >> 12; p.right = q ? 700 + (h * 500 >> 12) : -s * 700 >> 12; p.swing = 0; p.legs = s * 260 >> 12; p.gills = h * 200 >> 12; p.tail = SIN(t * 2048 / BEAT) * 400 >> 12; axolotl(kind, &w, &p, how); sx = sy = sz = keep;
}

/* what is long and soft: an arm that stands on its thick end, a body that swims behind its head */
static int wag, lean;
static int half(int t, int speed) { return (SIN(t * speed) + 4096) >> 1; }
static void curl(SVECTOR *v) { int s = v->vy + 267; if (s < 0) s = 0; v->vy = s; v->vx += (SIN(wag - s * 9) * (s * s >> 6) >> 17) + (lean * s * (s + 60) >> 16); v->vz += SIN(wag * 2 / 3 - s * 7) * s >> 15; }
static void swim(SVECTOR *v) { int s = 219 - v->vx; v->vy -= 61; v->vz += SIN(s * 17 - wag) * s >> 14; }
static void arm(int x, int y, int z, int side, int size, int t)
{
	MATRIX w; turn(&w, 0, side * -200, 2048); place(&w, x, y, z); wag = t; lean = side * 14; bend = curl; sx = sz = size * 7 >> 2; sy = size * 7 >> 3; figure(ARM, &w, 0); bend = 0; sx = sy = sz = UNIT;
}
static void eel(const MATRIX *w, int t, int jaw) { MATRIX r; figure(MORAY, w, jaw); turn(&r, 0, 1024, 0); wag = t; bend = swim; joint(EEL, w, 0, -4, 250, &r); bend = 0; }

/* ---- 1: the sign on wet ground */
void sign(int t)
{
	static const uint32_t *const letter[] = { m_letter_A, m_letter_X, m_letter_O, m_letter_N, m_letter_E, m_letter_O, m_letter_N }; static const int16_t where[] = { -197, -135, -73, 13, 75, 137, 201 };
	int d = mix(1050, 650, ease(t, 0, 460)) - mix(0, 50, ease(t, 896, 1100)), yaw = SIN(t * 5) * 190 >> 12, bars = t / BAR; cy = 136;
	look(SIN(yaw) * d >> 12, -78, -COS(yaw) * d >> 12, 0, -78, 0, 0); backdrop(0); static const int16_t e[] = { 300, 90, 0, -40 }; static const uint32_t c[] = { RGB(4, 4, 26), RGB(26, 10, 70), RGB(150, 40, 120), RGB(20, 8, 40) }; sky(4, e, c); stars(26, t);
	layer(BACK); for (int i = 0; i < 15; i++) { int x = i * 26 - 26 - (yaw * 160 >> 11), h = 10 + (hash(i + 40) * 34 >> 12), y = cy + 2; int16_t q[] = { x, y - h, x + 22, y - h, x, y, x + 22, y }; uint32_t k[] = { RGB(16, 8, 40), RGB(16, 8, 40), RGB(44, 14, 60), RGB(44, 14, 60) }; corner4(q, k, 0, 20); for (int j = 0; j < 3; j++) { int n = hash(i * 9 + j + (t / 90)); if (n > 1500) flat(x + 2 + (n & 15), y - 4 - (n >> 4) % h, 3, 3, T_GLOW, RGB(255, 200, 90), 2, 10); } } layer(MAIN);
	int on[7], pink = 0, blue = 0; for (int i = 0; i < 7; i++) { int s = t - 56 - i * 56; on[i] = s < 0 ? 0 : s < 24 ? (hash(s / 3 + i * 31) & 4095) : 3500 + (hop(t) * 596 >> 12); if (i < 3) pink += on[i]; else blue += on[i]; } pink /= 3; blue /= 4;
	fog(700, 1900, RGB(90, 26, 90));
	/* the ground, lit by the letters */
	static const int32_t o[3] = { 0, 0, 0 }; int n = 0; for (int j = 0; j < 14; j++) for (int i = 0; i < 17; i++, n++) {
		int x = (i - 8) * 120, z = (j - d / 120) * 120; at(n, x, 0, z); int a = (x + 190) * (x + 190) + (z + 40) * (z + 40), b = (x - 160) * (x - 160) + (z + 40) * (z + 40), p = pink * 220 / (4096 + (a >> 3)), q = blue * 220 / (4096 + (b >> 3)); dye(n, 34 + p + q / 5, 30 + p / 4 + q * 4 / 5, 56 + p * 3 / 5 + q); }
	layer(LOW); net(o, n); cells(17, 14, T_FLOOR, BOTH, 20); 
	/* the picture before this one, upside down and shaken: what the water shows */
	int y0 = cy + 78 * H / d; for (int y = y0; y < 240; y += 3) { int s = y0 - (y - y0), k = 100 - (y - y0) * 3 / 4, dx = SIN(y * 230 - t * 100) * (y - y0 + 6) / 30 >> 12; if (s < 3 || k < 8) break; k *= 0x10101; again(dx, y, 160, 3, 0, s, 160, -3, k, 2, 2, 1); again(160 + dx, y, 160, 3, 160, s, 160, -3, k, 2, 2, 1); } layer(MAIN);
	sx = sy = sz = 6000; MATRIX w = still; int32_t z[3] = { 0, 0, 0 };
	for (int i = 0; i < 7; i++) { uint32_t c1 = i < 3 ? RGB(255, 90, 165) : RGB(80, 215, 255); turn(&w, SIN(t * 24 + i * 500) * 60 >> 12, 0, SIN(t * 18 + i * 700) * 40 >> 12); place(&w, where[i] * 6000 >> 12, -222 + (SIN(t * 22 + i * 400) * 6 >> 12), 0); tint = blend3(RGB(34, 30, 54), blend3(c1, RGB(255, 255, 255), 1500), on[i]); solid(letter[i], &w, PLAIN | TINT); eyes(z); sprite(w.t[0], w.t[1], 30, 120, T_GLOW, shade(c1, on[i] * 5 / 8), 2); }
	light(0, 900, -1500, -2600, RGB(150, 140, 190)); light(1, -3000, -1400, 1200, shade(RGB(255, 90, 160), 1200 + pink)); light(2, 3000, -1400, 1200, shade(RGB(70, 210, 255), 1200 + blue)); ambient(RGB(44, 36, 74));
	sx = sy = sz = 4700; if (bars >= 3) { int k = 4096 - ease(t, 3 * BAR, 4 * BAR), up = bars < 4 ? t % 28 : t; dancer(0, -118 - (k * 560 >> 12), 0, -92, 200, t, 0); dancer(1, 118 + (k * 560 >> 12), 0, -92, -200, t + BEAT * 4, 0); }
	/* sparks that fall from the tubes */
	eyes(z); for (int i = 0; i < 26; i++) { int life = (t * 3 + hash(i)) & 255, x = (hash(i * 5 + (t * 3 + hash(i)) / 256) - 2048) * 300 >> 11; if (bars > 3) sprite(x, -230 + (life * life >> 8), (hash(i) & 127) - 60, 5, T_STAR, shade(x < -20 ? RGB(255, 120, 180) : RGB(120, 220, 255), 4096 - life * 15), 2); }
	words(1, 32, 8, t - 7 * BAR, t - 9 * BAR - 60); words(2, 32, 8, t - 9 * BAR - 84, t - 11 * BAR - 70);
}

/* ---- 2: over the sea */
static int wave(int x, int z, int t) { return ((SIN(x * 5 + t * 30) + SIN(z * 4 - x * 2 + t * 24)) * 17 + SIN(x * 11 + z * 9 + t * 52) * 7) >> 12; }
static void water(int t, int col, int row, int w, int h, int cell, uint32_t deep, uint32_t clear, uint32_t shine, int sunx, int still_z, int from)
{      /* nothing nearer than from: what passes the eye would leave a hole */
	int32_t o[3] = { col * cell, 0, row * cell }; int n = 0; for (int j = 0; j < h; j++) for (int i = 0; i < w; i++, n++) {
		int x = o[0] + i * cell, z = o[2] + j * cell < from ? from : o[2] + j * cell, y = wave(x, z, t), k = clamp((y + 34) * 60, 0, 4096), g = clamp(4096 - (x - sunx > 0 ? x - sunx : sunx - x) * 10, 0, 4096) * clamp(SIN(x * 31 + z * 23 + t * 90) + 2600, 0, 4096) >> 12; at(n, i * cell, -y, z - o[2]); uint32_t c = blend3(deep, clear, k); int f = clamp((y - 26) * 16, 0, 160);
		dye(n, (c & 255) + f + ((shine & 255) * g >> 12), (c >> 8 & 255) + f + ((shine >> 8 & 255) * g >> 12), (c >> 16 & 255) + f + ((shine >> 16 & 255) * g >> 12)); }
	layer(LOW); net(o, n); cells(w, h, T_WATER, BOTH, still_z); layer(MAIN);
}
static int32_t zero[3];
static void palm(int x, int y, int z, int yaw, int size, int t) { MATRIX w; turn(&w, 0, yaw, SIN(t * 14 + x) * 50 >> 12); place(&w, x, y, z); sx = sy = sz = size; solid(m_palm, &w, 0); sx = sy = sz = UNIT; }
static void isle(int kind, int x, int z, int t)
{
	MATRIX w = still; turn(&w, 0, x * 3, 0); place(&w, x, 0, z); sx = sy = sz = 9000; solid(kind ? m_island2 : m_island1, &w, 0); sx = sy = sz = UNIT;
	if (kind == 0) { palm(x - 170, -20, z - 120, 300, 6500, t); palm(x + 150, -20, z - 170, 2300, 5200, t); } else { turn(&w, 0, 0, 0); place(&w, x + 60, -20, z - 190); sx = sy = sz = 6400; solid(m_tower, &w, 0); sx = sy = sz = UNIT; eyes(zero); sprite(x + 60, -20 - 266, z - 190, 90 + (hop(t / 2) * 50 >> 12), T_GLOW, RGB(200, 180, 90), 2); palm(x - 130, -20, z - 110, 900, 5600, t); }
}
void sea(int t)
{
	int z = t * 9, x = SIN(t * 5) * 420 >> 12, ahead = SIN((t + 60) * 5) * 420 >> 12, y = -mix(420, 150, ease(t, 0, 200)) - (SIN(t * 11) * 30 >> 12); cy = 112; H = 230; zshift = 2; near = 16; look(x, y, z, ahead, y + 90, z + 600, SIN(t * 5 + 1024) * -90 >> 12);
	static const int16_t e[] = { 300, 120, 50, 0, -300 }; static const uint32_t c[] = { RGB(38, 60, 170), RGB(120, 100, 200), RGB(255, 130, 130), RGB(255, 214, 150), RGB(255, 200, 140) }; sky(5, e, c); backdrop(RGB(255, 200, 140));
	afar(500, -330, 3600, 420, T_GLOW, RGB(255, 170, 90), 2); afar(500, -330, 3600, 170, T_SUN, RGB(128, 128, 128), 0);
	fog(900, 2700, RGB(255, 200, 140)); light(0, 2400, -1700, 2600, RGB(255, 190, 130)); light(1, -1500, -3000, -2600, RGB(140, 130, 190)); light(2, 0, 3000, 0, RGB(20, 70, 90)); ambient(RGB(70, 60, 90));
	int cell = 140; water(t, (x + 65536 * cell) / cell - 65536 - 10, z / cell, 22, 18, cell, RGB(10, 50, 110), RGB(50, 170, 170), RGB(230, 140, 60), x + 330, 30, z + 90);
	for (int k = 0; k < 8; k++) { int iz = 1500 + k * 1900, side = k & 1 ? 1 : -1; if (iz > z - 300 && iz < z + 2650) isle(k & 1, (SIN(iz / 9 * 5) * 420 >> 12) + side * (640 + (hash(k) >> 4)), iz, t); }
	/* the one who rides the ring, in front */
	int rz = z + 400 + (SIN(t * 9) * 60 >> 12), rx = (SIN((rz / 9) * 5) * 420 >> 12) + (SIN(t * 16) * 90 >> 12), ry = -wave(rx, rz, t) - 12, in = 4096 - ease(t, 60, 220); rz += in >> 2; MATRIX w; turn(&w, (wave(rx, rz + 60, t) - wave(rx, rz - 60, t)) * 8, 2048 + (COS(t * 16) * 500 >> 12), COS(t * 16) * -160 >> 12); place(&w, rx, ry, rz); solid(m_ring, &w, 0);
	int show = ease(t, 420, 470) - ease(t, 860, 910); Pose p = { 500 + (hop(t) * 500 >> 12), 500 + (hop(t) * 500 >> 12), 0, 0, 150, SIN(t * 60) * 500 >> 12 }; MATRIX r; turn(&r, 0, show * 2048 >> 12, 0); times(&w, &w, &r); place(&w, rx, ry - 34, rz); axolotl(0, &w, &p, 0);
	eyes(zero); for (int i = 0; i < 14; i++) { int life = (t * 6 + i * 37) & 255; sprite(rx + ((hash(i) - 2048) * life >> 13) + (i & 1 ? 60 : -60), ry + 10 - (life * (255 - life) >> 9) / 2, rz - 30 - life / 3, 12, T_GLOW, shade(RGB(200, 230, 240), 4096 - life * 16), 2); }
	/* two who hang from umbrellas */
	for (int i = 0; i < 2; i++) { int s = t - 500 - i * 60; if (s < 0 || s > 980) continue; int uz = z + 560 + i * 160, ux = x + (i ? 1 : -1) * (190 + (SIN(t * 12 + i * 900) * 80 >> 12)), uy = mix(-560, -230 - i * 40, ease(s, 0, 180)) + (SIN(t * 20 + i * 1500) * 22 >> 12) - (ease(s, 840, 980) * 500 >> 12); turn(&w, 0, i ? 260 : -260, SIN(t * 20 + i * 900) * 140 >> 12); place(&w, ux, uy, uz); Pose h = { 1050, 1050, 0, SIN(t * 50) * 200 >> 12, 60, SIN(t * 40) * 300 >> 12 }; axolotl(2 + i, &w, &h, 0); w.t[1] -= 128; sx = sy = sz = 5600; solid(i ? m_umbrella2 : m_umbrella1, &w, 0); sx = sy = sz = UNIT; }
	/* the kraken comes up ahead, and its arms round it */
	int up = ease(t, 8 * BAR - 20, 9 * BAR) - ease(t, 13 * BAR, 14 * BAR - 10); if (up > 0) {
		int kx = x + 120 + (SIN(t * 7) * 60 >> 12), kz = z + 900, low = 430 - (up * 430 >> 12); layer(LOW); turn(&w, SIN(t * 13) * 70 >> 12, SIN(t * 9) * 240 >> 12, SIN(t * 16) * 90 >> 12); place(&w, kx, 34 + low + (SIN(t * 22) * 10 >> 12), kz); sx = sy = sz = 8600; figure(KRAKEN, &w, half(t, 60)); sx = sy = sz = UNIT;
		for (int i = 0; i < 4; i++) { int side = i & 1 ? 1 : -1; arm(kx + side * (210 + (i >> 1) * 130), 30 + low * (3 + (i >> 1)) / 3, kz - 20 - (i >> 1) * 90, side, 4300 + (i >> 1) * 300, t * 44 + i * 1100); } layer(MAIN);
		eyes(zero); if (up < 4000) for (int j = 0; j < 14; j++) { int l = (t * 3 + j * 19) & 63, g = hash(j); sprite(kx + ((g - 2048) * (l + 30) >> 9), -l * (6 + (g & 3)) + l * l / 8, kz - 120, 26, T_GLOW, shade(RGB(210, 235, 245), 4096 - l * 62), 2); } }
	for (int i = 0; i < 6; i++) { int s = (t + i * 23) % 150, k = (t + i * 23) / 150; if (s > 60 || t < 200 || up > 0) continue; int side = (k + i / 3) & 1 ? 1 : -1; turn(&w, COS(s * 34) * 700 >> 12, side * 1024, 0); place(&w, x + side * (150 + s * 4 + i * 20), 20 - (SIN(s * 34) * 120 >> 12), z + 620 + (i % 3) * 70); layer(LOW); solid(i % 3 == 0 ? m_fish1 : i % 3 == 1 ? m_fish2 : m_fish3, &w, 0); layer(MAIN); }
}

/* ---- ways through space */
static void on_way(const Row *way, int q, int32_t *p, MATRIX *m)      /* q: rows, 256 to a row */
{
	const Row *a = way + (q >> 8), *b = a + 1; int k = q & 255; for (int i = 0; i < 3; i++) p[i] = a->p[i] + ((b->p[i] - a->p[i]) * k >> 8);
	for (int i = 0; i < 9; i++) m->m[i % 3][i / 3] = a->m[i] + ((b->m[i] - a->m[i]) * k >> 8);      /* right, down, ahead are the columns */
}
static void aside(int32_t *p, const MATRIX *m, int x, int y, int z) { for (int i = 0; i < 3; i++) p[i] += (m->m[i][0] * x + m->m[i][1] * y + m->m[i][2] * z) >> 12; }
static void forward(MATRIX *o, const MATRIX *m) { static const MATRIX back = { { { -UNIT, 0, 0 }, { 0, UNIT, 0 }, { 0, 0, -UNIT } }, { 0, 0, 0 } }; times(o, m, &back); }

/* ---- 3: the caves; the eye goes backwards, and looks at who follows */
#define ROUND 13
#define DEEP 15
void caves(int t)
{
	int q = 20 * 256 + t * 14 + (t > 560 ? (t - 560) * 24 : 0) + (SIN(t * 20) * 12 >> 12), r0 = (q >> 8) + 1; int32_t e[3], l[3], u[3], a[3], f[3]; MATRIX m, k, w, r; zshift = 1; H = 220; cy = 120; backdrop(RGB(6, 5, 22)); fog(500, 2000, RGB(6, 5, 22));
	on_way(cave, q, e, &m); aside(e, &m, SIN(t * 13) * 70 >> 12, -30 + (SIN(t * 17) * 40 >> 12), 0); on_way(cave, q - 3 * 256, l, &k); int roll = SIN(t * 7) * 1200 >> 12; for (int i = 0; i < 3; i++) u[i] = (-m.m[i][1] * COS(roll) + m.m[i][0] * SIN(roll)) >> 12; look_up(e, l, u);
	/* the lamp comes near */
	int d = mix(2300, 900, ease(t, 60, 560)); d = mix(d, 430, ease(t, 560, 800)); d += SIN(t * 15) * 60 >> 12; d = mix(d, 150, ease(t, 13 * BAR - 40, 14 * BAR - 10)); int qa = q - d * 256 / 150; on_way(cave, qa, a, &m); aside(a, &m, SIN(t * 21) * 46 >> 12, 20 + (COS(t * 17) * 30 >> 12), 0); forward(&w, &m); turn(&r, SIN(t * 26) * 120 >> 12, SIN(t * 30) * 260 >> 12, SIN(t * 13) * 160 >> 12); times(&w, &w, &r); place(&w, a[0], a[1], a[2]);
	int32_t lamp[3] = { a[0], a[1], a[2] }; aside(lamp, &w, 0, -125, -119); int glow = 3300 + (hash(t / 3) >> 3) + (SIN(t * 70) >> 4);
	/* walls */
	int n = 0; for (int j = 0; j < DEEP; j++) { const Row *w0 = cave + r0 - j; int bx = w0->p[0] - e[0], by = w0->p[1] - e[1], bz = w0->p[2] - e[2];
		for (int i = 0; i < ROUND; i++, n++) {
			int h = hash((r0 - j) * 16 + i % (ROUND - 1)), g = i * 4096 / (ROUND - 1), rad = 210 + (h * 130 >> 12), s = SIN(g) * rad >> 12, c = COS(g) * rad >> 12, x = bx + ((w0->m[0] * s + w0->m[3] * c) >> 12), y = by + ((w0->m[1] * s + w0->m[4] * c) >> 12), z = bz + ((w0->m[2] * s + w0->m[5] * c) >> 12); at(n, x, y, z);
			int X = (x + e[0] - lamp[0]) >> 3, Y = (y + e[1] - lamp[1]) >> 3, Z = (z + e[2] - lamp[2]) >> 3, near2 = (x * x >> 6) + (y * y >> 6) + (z * z >> 6), L = glow * 210 / (900 + (X * X + Y * Y + Z * Z)), S = 90000 / (900 + near2), v = 200 + (h >> 5); L = L * v >> 8; if (L > 210) L = 210;
			dye(n, 14 + L * 11 / 16 + S / 4 + (h >> 8), 8 + L * 3 / 8 + S / 3, 32 + L / 2 + S + (h >> 7)); } }
	net(e, n); cells(ROUND, DEEP, T_ROCK, BOTH, 0);
	light(0, lamp[0] - a[0], lamp[1] - a[1], lamp[2] - a[2], shade(RGB(255, 225, 130), glow)); light(1, e[0] - a[0], e[1] - a[1], e[2] - a[2], RGB(70, 110, 170)); light(2, 0, -4096, 0, RGB(50, 40, 90)); ambient(RGB(26, 24, 60));
	sx = sy = sz = 6000; figure(BOSS, &w, half(t, 90)); sx = sy = sz = UNIT; eyes(zero); int32_t base[3]; base[0] = lamp[0]; base[1] = lamp[1]; base[2] = lamp[2]; int32_t to[3] = { e[0] - lamp[0], e[1] - lamp[1], e[2] - lamp[2] }; unit(to); for (int i = 0; i < 3; i++) base[i] += to[i] * 50 >> 12; eyes(base);      /* its light in front of it */ far = 9999; sprite(0, 0, 0, 150 + (glow >> 6), T_GLOW, shade(RGB(255, 210, 110), glow), 2); sprite(0, 0, 0, 60, T_GLOW, RGB(255, 240, 150), 2); sprite(0, 0, 0, 70, T_STAR, RGB(255, 250, 200), 2); far = 2000;
	/* the moray, first behind the one who swims, then gone into the rock when the lamp is near */
	if (t < 700) { int away = ease(t, 540, 690), dm = mix(1900, 430, ease(t, 40, 280)) + (SIN(t * 31) * 50 >> 12) + (away * 500 >> 12); int32_t b[3]; on_way(cave, q - dm * 256 / 150, b, &m); aside(b, &m, (SIN(t * 27 + 700) * -110 >> 12) + (away * 230 >> 12), 10 + (SIN(t * 29) * 40 >> 12) - (away * 90 >> 12), 0); forward(&w, &m); turn(&r, SIN(t * 29 + 1024) * 160 >> 12, 640 + (SIN(t * 23 + 1900) * 260 >> 12), SIN(t * 19) * 200 >> 12); times(&w, &w, &r); place(&w, b[0], b[1], b[2]);
		light(1, e[0] - b[0], e[1] - b[1], e[2] - b[2], RGB(190, 190, 210)); sx = sy = sz = 6400; eel(&w, t * 110, half(t, 150)); sx = sy = sz = UNIT; }
	/* crystals in the rock */
	static const uint32_t gem[] = { RGB(255, 80, 170), RGB(80, 230, 255), RGB(160, 110, 255), RGB(90, 255, 170) };
	for (int j = 1; j < DEEP - 2; j++) { int row = r0 - j, h = hash(row * 7), g = h * 2 + 700; if (h & 1) continue; const Row *w0 = cave + row; int32_t p[3] = { w0->p[0], w0->p[1], w0->p[2] }; for (int i = 0; i < 9; i++) k.m[i % 3][i / 3] = w0->m[i]; aside(p, &k, SIN(g) * 225 >> 12, COS(g) * 225 >> 12, 0); turn(&r, 0, h, 1024 * 0 - g + (h & 255)); times(&k, &k, &r); place(&k, p[0], p[1], p[2]); tint = gem[row & 3]; sx = sz = 3300; sy = 8400; solid(m_gem, &k, TINT); sx = sy = sz = UNIT; eyes(p); sprite(0, 0, 0, 90, T_GLOW, shade(tint, 1500 + (SIN(t * 40 + h) >> 2)), 2); }
	/* who swims for it */
	on_way(cave, q - 256 * 2 + (SIN(t * 18) * 60 >> 12), f, &m); aside(f, &m, SIN(t * 27 + 700) * 80 >> 12, 34 + (SIN(t * 33) * 44 >> 12), 0); forward(&w, &m); turn(&r, 520 + (SIN(t * 100) * 90 >> 12), SIN(t * 27 + 1700) * 420 >> 12, SIN(t * 27 + 700) * 340 >> 12); times(&w, &w, &r); place(&w, f[0], f[1], f[2]); int fast = t > 560 ? 190 : 90; Pose p = { SIN(t * fast) * 900 >> 12, SIN(t * fast) * 900 >> 12, 300, SIN(t * fast) * 420 >> 12, SIN(t * fast) * 180 >> 12, SIN(t * fast + 900) * 620 >> 12 }; sx = sy = sz = 3000; if (t > 200) axolotl(0, &w, &p, 0); sx = sy = sz = UNIT;
	eyes(e); for (int i = 0; i < 26; i++) { int life = (t * 5 + i * 157) & 2047, h = hash(i + ((t * 5 + i * 157) >> 11) * 40); on_way(cave, q - (life >> 1), f, &m); aside(f, &m, SIN(h * 9) * (40 + (h >> 5)) >> 12, (COS(h * 9) * (40 + (h >> 5)) >> 12) - (life >> 5), 0); sprite(f[0] - e[0], f[1] - e[1], f[2] - e[2], 5 + (h & 3), T_GLOW, RGB(110, 160, 190), 2); }
}

/* ---- 4: the slide */
#define SIDES 9
#define LONG 26
static void cloud(int x, int y, int z, int w, int h, int u, int uw)      /* flat, but it leans with the eye */
{
	gv[0].vx = x - (z * w >> 11); gv[0].vz = z + (x * w >> 11); gv[1].vx = x + (z * w >> 11); gv[1].vz = z - (x * w >> 11); gv[2] = gv[0]; gv[3] = gv[1]; gv[0].vy = gv[1].vy = y - h; gv[2].vy = gv[3].vy = y + h; for (int i = 0; i < 4; i++) dye(i, 128, 128, 128);
	int keep = far; far = 30000; net(eye, 4); far = keep; if (pz[0] < 200 || pz[1] < 200 || pz[2] < 200 || pz[3] < 200) return; card(u, uw);
}
void slide(int t)
{
	int go = t * 42 + (t > 896 ? (t - 896) * 38 : 0), q = 5 * 256 + go, fast = ease(t, 860, 940); int32_t e[3], l[3], u[3], p[3]; MATRIX m, k, w, r; zshift = 1; H = mix(230, 170, fast); cy = 116;
	on_way(track, q, e, &m); aside(e, &m, SIN(t * 9) * 40 >> 12, -36 - (SIN(t * 7) * 24 >> 12), 0); on_way(track, q + 5 * 256, l, &k); aside(l, &k, 0, 40, 0); for (int i = 0; i < 3; i++) u[i] = -m.m[i][1]; look_up(e, l, u);
	static const int16_t hi[] = { 420, 160, 30, 0, -30, -420 }; static const uint32_t c[] = { RGB(20, 70, 200), RGB(60, 150, 245), RGB(190, 235, 255), RGB(240, 250, 255), RGB(70, 190, 220), RGB(10, 80, 150) }; sky(6, hi, c); backdrop(RGB(190, 235, 255));
	for (int i = 0; i < 9; i++) { int a = i * 455 + 100, d = 2000; cloud(SIN(a) * d >> 12, -(hash(i + 5) >> 3) - 60 + (i % 3 == 0 ? 700 : 0), COS(a) * d >> 12, 420, 105, (i & 1) * 128, 127); } afar(1400, -1300, 2600, 520, T_GLOW, RGB(255, 240, 190), 2); afar(1400, -1300, 2600, 210, T_SUN, RGB(140, 140, 140), 0);
	fog(1200, 2400, RGB(190, 235, 255)); light(0, 1500, -3000, -1400, RGB(240, 230, 210)); light(1, -2000, 1500, 1500, RGB(60, 110, 160)); light(2, 0, 0, -4096, RGB(60, 60, 60)); ambient(RGB(90, 90, 110));
	int r0 = (q >> 8) - 1, n = 0; if (r0 < 0) r0 = 0; for (int j = 0; j < LONG; j++) { const Row *w0 = track + r0 + j; int bx = w0->p[0] - e[0], by = w0->p[1] - e[1], bz = w0->p[2] - e[2], stripe = ((r0 + j) / 3) % 3;
		for (int i = 0; i < SIDES; i++, n++) { int a = (i - 4) * 300, s = SIN(a) * 135 >> 12, d = COS(a) * 135 >> 12; at(n, bx + ((w0->m[0] * s + w0->m[3] * d) >> 12), by + ((w0->m[1] * s + w0->m[4] * d) >> 12), bz + ((w0->m[2] * s + w0->m[5] * d) >> 12)); int b = 150 - (i - 4 < 0 ? 4 - i : i - 4) * 8 + (((r0 + j) & 1) * 14); 
			if (i == 0 || i == 8) dye(n, 190, 150, 30); else if (i > 2 && i < 6) { int f = SIN((r0 + j) * 700 + i * 900 - t * 130) >> 7; dye(n, 60 + f, 150 + f, 190 + f); } else if (stripe == 0) dye(n, b, b * 2 / 5, b * 3 / 4); else if (stripe == 1) dye(n, b, b, b); else dye(n, b * 2 / 5, b * 4 / 5, b); } }
	if (fast > 600) layer(LOW); net(e, n); cells(SIDES, LONG, T_SLIDE, BOTH, 60); layer(MAIN);
	/* gems in a row, the riders, the drops they throw */
	int first = q + 256 * 5; for (int j = 0; j < 7; j++) { int row = ((q >> 8) + 4 + j * 4) & ~3; if (row * 256 < first || (row >> 5) & 1) continue; on_way(track, row * 256, p, &k); aside(p, &k, SIN(row * 160) * 90 >> 12, 62, 0); turn(&r, 0, t * 90, 0); times(&w, &k, &r); place(&w, p[0], p[1], p[2]); tint = row & 4 ? RGB(255, 220, 60) : RGB(90, 255, 210); sx = sy = sz = 3000; solid(m_gem, &w, TINT); sx = sy = sz = UNIT; eyes(p); sprite(0, 0, 0, 44, T_STAR, shade(tint, 2600 + (hop(t) >> 1)), 2); }
	for (int i = 0; i < 3; i++) {
		static const uint8_t who[] = { 2, 1, 3 }; int go2 = q + 256 * (4 + i * 3) + (SIN(t * (5 + i) + i * 1300) * 200 >> 12); if (i && t < 200 + i * 60) continue; const Row *a = track + (go2 >> 8), *b = a + 2; on_way(track, go2, p, &k); int bend = 0; for (int j = 0; j < 3; j++) bend += (b->m[6 + j] - a->m[6 + j]) * a->m[j] >> 12; int g = clamp(-bend * 1 + (SIN(t * 14 + i * 1500) * 420 >> 12), -760, 760); aside(p, &k, SIN(g) * 104 >> 12, COS(g) * 104 >> 12, 0); turn(&r, 0, 0, -g); times(&w, &k, &r); int spin = 2048 + (SIN(t * 12 + i * 1100) * 700 >> 12) + (((t / 112) % 4 == i + 1) ? ease(t % 112, 0, 80) : 0); turn(&r, 0, spin, 0); times(&w, &w, &r); place(&w, p[0], p[1], p[2]); sx = sy = sz = 2700; solid(m_ring, &w, 0);
		int32_t s[3] = { p[0], p[1], p[2] }; aside(s, &w, 0, -26, 0); place(&w, s[0], s[1], s[2]); int up = hop(t + i * 9); Pose h = { 700 + (up * 400 >> 12), 700 + (up * 400 >> 12), 0, 200, up * 200 >> 12, SIN(t * 60) * 400 >> 12 }; axolotl(who[i], &w, &h, 0); sx = sy = sz = UNIT; eyes(p);
		for (int j = 0; j < 7; j++) { int life = (t * 9 + j * 37) & 255; sprite((k.m[0][0] * ((j & 1 ? 40 : -40) + (j - 3) * life / 20) - k.m[0][2] * life / 2) >> 12, ((k.m[1][0] * ((j & 1 ? 40 : -40) + (j - 3) * life / 20) - k.m[1][2] * life / 2 + k.m[1][1] * (18 - (life * (255 - life) >> 9))) >> 12), (k.m[2][0] * (j & 1 ? 40 : -40) - k.m[2][2] * life / 2) >> 12, 13, T_GLOW, shade(RGB(190, 220, 235), 4096 - life * 16), 2); }
	}
	/* the animals of the reef, on the walls: one after the other */
	for (int j = 0; j < 16; j++) { int row = 26 + j * 22, d = row - (q >> 8); if (d < 2 || d > 25) continue; int side = j & 1 ? 1 : -1, g = side * 560, up = hop(t + j * 7), s = 2900; on_way(track, row * 256, p, &k); aside(p, &k, SIN(g) * 128 >> 12, COS(g) * 128 >> 12, 0); turn(&r, 0, 0, -g); times(&w, &k, &r); turn(&r, 0, side * 260 + (SIN(t * 30 + j * 900) * 200 >> 12), SIN(t * 1024 / BEAT + j * 512) * 110 >> 12); times(&w, &w, &r);
		aside(p, &w, 0, -(61 * s >> 12) - (up * 16 >> 12), 0); place(&w, p[0], p[1], p[2]); sx = sz = s + 160 - (up * 300 >> 12); sy = s - 160 + (up * 300 >> 12); figure(URCHIN + (j & 7), &w, half(t, 90)); sx = sy = sz = UNIT; }
	/* the picture before this one, a little larger, laid on this one: speed */
	if (fast > 600) { layer(LOW); int g = 7 * fast >> 12, k2 = 0x808080; again(0, 0, 160, 240, g, g, 160 - g, 240 - 2 * g, k2, 1, 0, 1); again(160, 0, 160, 240, 160, g, 160 - g, 240 - 2 * g, k2, 1, 0, 1); layer(MAIN); }
}

/* ---- 5: the mirror */
static uint32_t shape[2 + 489 * 5 + 480 * 2 + 8];
static void become(const uint32_t *a, const uint32_t *b, int k)
{
	const Model *p = (const Model *)a, *q = (const Model *)b; Model *o = (Model *)shape; int n = p->nv, f = p->nq * 2, i; const uint32_t *s = (const uint32_t *)(p->v + 2 * n) + n; uint32_t *d = (uint32_t *)(o->v + 2 * n) + n; if (d[-n] == 0) for (i = 0; i < f; i++) d[i] = s[i];
	o->nv = n; o->nq = p->nq; o->nt = 0; o->r = p->r > q->r ? p->r : q->r; const int16_t *x = (const int16_t *)p->v, *y = (const int16_t *)q->v; int16_t *z = (int16_t *)o->v; for (i = 2 * n; i--; x += 4, y += 4, z += 4) { z[0] = x[0] + ((y[0] - x[0]) * k >> 12); z[1] = x[1] + ((y[1] - x[1]) * k >> 12); z[2] = x[2] + ((y[2] - x[2]) * k >> 12); }
}
void mirror(int t)
{
	static const uint32_t *const s[] = { m_knot, m_wheel, m_coil, m_knot }; int i = clamp(t / (BAR * 5 / 2), 0, 3), k = ease(t - i * (BAR * 5 / 2), BAR * 5 / 2 - 60, BAR * 5 / 2); MATRIX w; zshift = 0; H = 256; cy = 120; int bump = 4096 - (hop(t) >> 0); fog(5000, 9000, 0); look(0, 0, -mix(700, 330, ease(t, 0, 200)) - (ease(t, 9 * BAR, 9 * BAR + 90) * 160 >> 12) + (SIN(t * 9) * 40 >> 12), 0, 0, 0, SIN(t * 4) * 300 >> 12); backdrop(0);
	/* colours that breathe, corner by corner */
	layer(BACK); uint32_t c[13][11]; for (int y = 0; y < 11; y++) for (int x = 0; x < 13; x++) { int a = SIN(x * 330 + t * 17) + SIN(y * 420 - t * 13) + SIN((x + y) * 260 + t * 23), b = SIN(x * 270 - t * 19 + 900) + SIN(y * 350 + t * 11); c[x][y] = RGB(clamp(34 + (a >> 8), 0, 120), clamp(16 + (b >> 9), 0, 90), clamp(70 + (a >> 8) - (b >> 9), 0, 160)); }
	for (int y = 0; y < 10; y++) for (int x = 0; x < 12; x++) { int X = x * 27, Y = y * 24; int16_t q[] = { X, Y, X + 27, Y, X, Y + 24, X + 27, Y + 24 }; uint32_t g[] = { c[x][y], c[x + 1][y], c[x][y + 1], c[x + 1][y + 1] }; corner4(q, g, 0, 60); }
	again(0, 0, 160, 240, 6, 5, 154, 230, 0x808080, 1, 30, 1); again(160, 0, 160, 240, 160, 5, 154, 230, 0x808080, 1, 30, 1); layer(MAIN);      /* and what was there before, larger: trails */
	int end = 9 * BAR; tint = 0x808080; int flash = bump > 2600 ? (bump - 2600) >> 6 : 0; tint = RGB(128 + flash, 128 + flash, 128 + flash);
	if (t < end + 56) { if (k > 0 || !shape[0]) become(s[i], s[clamp(i + 1, 0, 3)], k); else { static int had = -1; if (had != i) { become(s[i], s[i], 0); had = i; } } turn(&w, t * 13, t * 19, t * 7); place(&w, 0, 0, 0); int z = 4096 - ease(t, end, end + 56); if (z > 64) { sx = sy = sz = z * (3900 + (bump >> 4)) >> 12; solid(shape, &w, MIRROR); sx = sy = sz = UNIT; } }
	if (t > end) { int z = ease(t, end, end + 70); for (int j = 0; j < 3; j++) { int a = j * 1365 + t * 8, x = SIN(a) * 150 >> 12, d = COS(a) * 150 >> 12; sy = 4600 * z >> 12; if (sy > 64) dancer(j, x, 78, d, SIN(t * 10 + j * 900) * 600 >> 12, t, 0); sx = sy = sz = UNIT; } }
	/* the pale old one goes round, and leaves its ghost behind */
	if (t > 2 * BAR && t < end + 60) { int a = t * 9, in = ease(t, 2 * BAR, 3 * BAR) - ease(t, end, end + 60); light(0, -1500, -2500, -2600, RGB(210, 210, 240)); light(1, 2600, 600, 400, RGB(180, 70, 170)); light(2, -2600, 1200, 800, RGB(40, 110, 190)); ambient(RGB(60, 56, 90)); turn(&w, SIN(t * 17) * 160 >> 12, a + 1024 + (SIN(t * 40) * 90 >> 12), 0); place(&w, SIN(a) * 215 >> 12, SIN(t * 14) * 70 >> 12, 90 + (COS(a) * 170 >> 12)); sx = sy = sz = in * 3300 >> 12; if (in > 300) figure(HUNTER, &w, half(t, 80)); sx = sy = sz = UNIT; }
	/* a round of stars */
	eyes(zero); for (int j = 0; j < 40; j++) { int a = j * 819 + t * (6 + (j & 3)), rad = 150 + (hash(j) >> 5) + (hop(t) >> 7), y = (hash(j + 60) - 2048) >> 4; sprite(SIN(a) * rad >> 12, y, COS(a) * rad >> 12, 7 + (j & 3), T_STAR, j & 1 ? RGB(255, 150, 220) : RGB(140, 230, 255), 2); }
}

/* ---- 6: the feast */
void feast(int t)
{
	int yaw = SIN(t * 5) * 260 >> 12, d = mix(900, 520, ease(t, 0, 200)) + (SIN(t * 7) * 40 >> 12); zshift = 1; near = 16; H = 240; cy = 138; look(SIN(yaw) * d >> 12, -120 - (SIN(t * 6) * 26 >> 12), -COS(yaw) * d >> 12, 0, -92, 60, 0);
	static const int16_t e[] = { 300, 110, 30, 0, -300 }; static const uint32_t c[] = { RGB(8, 8, 50), RGB(30, 20, 100), RGB(120, 40, 130), RGB(255, 120, 110), RGB(90, 40, 90) }; sky(5, e, c); stars(24, t); backdrop(RGB(60, 30, 80)); fog(900, 2600, RGB(120, 50, 120));
	/* fireworks: every burst has its own light */
	uint32_t flash = 0; static const uint32_t ink[] = { RGB(255, 110, 170), RGB(110, 220, 255), RGB(255, 220, 90), RGB(150, 255, 150), RGB(200, 140, 255) }; int32_t far_off[3] = { 0, 0, 1500 }; eyes(far_off);
	for (int i = 0; i < 4; i++) { int k = (t + i * 28) / 112, s = (t + i * 28) % 112, h = hash(k * 4 + i), x = ((h - 2048) * 900 >> 12), y = -520 - (hash(h) >> 5); uint32_t in = ink[(k + i) % 5]; if (t < 60 || (t < 8 * BAR && (i & 1))) continue;
		if (s < 20) { sprite(x, y * s / 20 - 20, 0, 26, T_STAR, RGB(255, 230, 180), 2); continue; } int l = s - 20, r = 420 - (92 - l) * (92 - l) * 420 / 8464, dim = 4096 - l * 44; if (l < 12) flash = shade(in, 4096 - l * 340);
		if (l < 14) sprite(x, y, 0, 150 + l * 12, T_GLOW, shade(in, 3600 - l * 250), 2);
		for (int j = 0; j < 17; j++) { int a = j * 1564 + h, up = j * 8192 / 17 - 3850, cb = root(16777216 - up * up), out = r * (j % 3 == 0 ? 2700 : 4096) >> 12; sprite(x + ((SIN(a) * cb >> 12) * out >> 12), y + (up * out >> 12) + (l * l >> 6), (COS(a) * cb >> 12) * out >> 13, j & 1 ? 66 : 34, j & 1 ? T_STAR : T_GLOW, shade(in, dim), 2); } }
	water(t, -8, 1, 17, 9, 210, RGB(16, 20, 70), RGB(70, 60, 140), RGB(200, 90, 90), 0, 40, -9999);
	/* sand, lit by the fire */
	int n = 0, fire = 3000 + (hash(t / 4) >> 2); for (int j = 0; j < 8; j++) for (int i = 0; i < 13; i++, n++) { int x = (i - 6) * 150, z = j * 150 - 700 < 90 - d ? 90 - d : j * 150 - 700, r2 = x * x + z * z, L = fire * 150 / (4096 + (r2 >> 4)), h = hash(j * 15 + i) >> 8; at(n, x, z > 320 ? 14 : -(h >> 1), z); dye(n, 60 + h + L + (flash & 255) / 6, 44 + h + L * 2 / 3 + (flash >> 8 & 255) / 6, 60 + h + L / 4 + (flash >> 16 & 255) / 6); } layer(LOW); net(zero, n); cells(13, 8, T_ROCK, BOTH, 0); layer(MAIN);
	light(0, 0, -900, -2600, shade(RGB(255, 170, 90), fire)); light(1, 1000, -3600, 1500, blend3(RGB(120, 90, 190), flash ? flash : RGB(120, 90, 190), 2600)); light(2, -3000, -1200, -1200, RGB(90, 60, 130)); ambient(RGB(56, 44, 80));
	eyes(zero); for (int i = 0; i < 18; i++) { int life = (t * 5 + hash(i)) & 255, x = ((hash(i + 20) - 2048) * (255 - life) >> 14) + (SIN(t * 50 + i * 700) * 8 >> 12); sprite(x, -14 - life / 2, 60, 40 - life / 8, T_GLOW, shade(life < 90 ? RGB(255, 190, 80) : RGB(255, 90, 40), 3000 - life * 11), 2); } sprite(0, -40, 70, 170 + (fire >> 6), T_GLOW, RGB(120, 60, 24), 2);
	palm(-430, 0, 140, 200, 7800, t); palm(420, 0, 190, 2300, 7000, t); MATRIX w; turn(&w, 0, 300, -200); place(&w, -300, -84, 240); sx = sy = sz = 6400; solid(m_umbrella1, &w, 0); sx = sy = sz = UNIT;
	/* the king crab walks out of the sea and beats time; the reef comes to say hello, one after the other */
	int up = ease(t, 2 * BAR, 4 * BAR); if (up) { int s = 7600; turn(&w, 0, SIN(t * 9) * 160 >> 12, SIN(t * 1024 / BEAT) * 90 >> 12); place(&w, SIN(t * 6) * 60 >> 12, mix(330, 0, up) - (61 * s >> 12) - (hop(t) * 12 >> 12), mix(800, 300, up)); sx = sz = s; sy = s - 200 + (hop(t) * 400 >> 12); layer(LOW); figure(KINGCRAB, &w, hop(t)); layer(MAIN); sx = sy = sz = UNIT; }
	if (t > 4 * BAR) { int v = t - 4 * BAR, i = v / 150, s = v % 150, side = i & 1 ? 1 : -1, in = 4096 - ease(s, 0, 36) + ease(s, 114, 150), h = hop(t), z = 2900; turn(&w, 0, side * -260 + (ease(s, 50, 90) * side), SIN(t * 1024 / BEAT) * 120 >> 12); place(&w, side * (184 + (in * 260 >> 12)), -(61 * z >> 12) - (h * 26 >> 12), -140); sx = sz = z + 200 - (h * 400 >> 12); sy = z - 200 + (h * 400 >> 12); figure(URCHIN + (i & 7), &w, half(t, 90)); sx = sy = sz = UNIT; }
	for (int i = 0; i < 4; i++) { static const int16_t px[] = { -162, -54, 54, 162 }, pd[] = { -50, -110, -110, -50 }; int in = 4096 - ease(t, i * 28, i * 28 + 110), round = t >= 8 * BAR ? ease((t + i * 28) % (4 * BAR), 0, 90) : 0; sy = 4096; dancer(i, px[i] + ((px[i] * in) >> 10), 0, pd[i], -px[i] * 2 + round, t + (i & 1 ? 0 : BEAT * 4 * (t < 8 * BAR)), 0); sx = sy = sz = UNIT; }
	words(0, 32, 6, t - BAR, t - 4 * BAR); words(3, 32, 6, t - 5 * BAR, t - 8 * BAR); words(4, 32, 2, t - 8 * BAR - 50, t - 12 * BAR); words(5, 32, 32, t - 8 * BAR - 80, t - 12 * BAR); words(6, 32, 10, t - 12 * BAR - 50, 0);
}
