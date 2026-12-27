/* A road at night. The picture never changes: every line slides on its own for the
   bends, takes its colours from how far it is, and the whole goes up and down for the hills. */
#include "engine.h"
#include <string.h>
#define N 5
static u8 v, far_[N], tilt; static u16 hill;
static void in_blank(void) {
	VC = rd_far; VC = 0x88; VC = tilt; VC = 0x89; VC = 0; VC = 0xC0; VD = rd_sky[0]; sat_some(); lines_on();
}
void road(void) {
	static const u8 set[8] = { 0x11, 0x33, 0x15, 0x3F, 0x20, 0x3C, 0x15, 0x15 }, wide[4] = { 24,16,16,8 }, tall[4] = { 64,48,32,16 };
	static const i8 bends[17] = { 0,0,20,28,10,-24,-30,-8,24,31,0,-31,-16,26,31,8,0 };
	u8 i, t, first; int c = 0, want, x; const u8 *cv; u8 lit = 0, turn = 0; u16 now;
	load(0, ROAD_T_B, ROAD_T, ROAD_N * 32); names(0x3800, ROAD_M_B, ROAD_M, 896, 0, 0); load(0x2000, CAR_T_B, CAR_T, CAR_N * 32);
	colours(pal_road, pal_car); 
	bank(CURVE_B); memset(hs, 0, 192); tilt = 8; rd_first = 88; rd_z = DEPTH; rd_sky = NIGHT + 8; line = raster_road; hill = 0;
	for (i = 0; i < N; i++) far_[i] = 250 - i * 48;
	memset(rd_set, 0, 32); rd_cv = CURVE + 32 * 128; rd_far = 0; vsync(); show(2); hook = in_blank;
	while (LEFT > 2 && LEFT < 60000) {
		t = (u8)clock; now = clock - start;
		want = bends[(u8)(now / 112)] << 4; if (c < want) c += 4; if (c > want) c -= 4;
		v = 12 + (SIN(now >> 1) >> 4) + (SIN(t + t) >> 6); first = 96 - v;
		hill -= c >> 1; i = hill >> 8; 
		cv = CURVE + ((u16)(32 + (c >> 4)) << 7);
		tilt = v; rd_far = i; rd_cv = cv; rd_first = first; rd_sky = NIGHT + v; rd_pos += 3;
		if (LEFT > 2) flips++; if (!(turn ^= 1)) goto lights;
		sn = 0; i = c > 200 ? 2 : c < -200 ? 0 : 1; x = 104 - (c >> 4) + (SIN(now) >> 4); figure(i == 2 ? car2 : i ? car1 : car0, x, 140 + ((t >> 2) & 1));
		for (i = 0; i < N; i++) {
			u8 d = far_[i] - 6, k, s; if (d < 18 || d > 250) d = 250; far_[i] = d;
			k = LINE_OF[d]; s = k > 62 ? 0 : k > 34 ? 1 : k > 14 ? 2 : 3;
			if (first + k < 192) { x = k + (k >> 2) + (k >> 3) + 8; x = (i & 1 ? 128 + x : 128 - x) + (i8)cv[k] - (wide[s] >> 1); figure(side[(i == 2 ? 4 : 0) + s], x, first + k - tall[s]); }
		}
		if (sn < 40) saty[sn] = 0xD0;
		lights:
		i = LEFT < 18 ? LEFT / 6 : now < 18 ? 1 + now / 6 : 3; if (i != lit) { fade(lit = i); if (i > 1) { memcpy(rd_set, set, 4); memcpy(rd_set + 16, set + 4, 4); } else memset(rd_set, 0, 32); }
		if (t == (u8)clock) vsync();
	}
}
