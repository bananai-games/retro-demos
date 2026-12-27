/* The sea at sunset: the clouds, the water and the waves slide each at its own
   speed, and the colours of the sky are changed at every line. */
#include "engine.h"
#include <string.h>
static u8 sky;
static void in_blank(void) {
	VC = hs[0]; VC = 0x88; VC = 0; VC = 0xC0; VD = r_col[0]; VD = r_col[1]; sat_some(); lines_on();
}
void sunset(void) {
	static const u8 top[9] = { 0,24,40,52,152,160,168,176,184 }, tall[9] = { 24,16,12,8,8,8,8,8,8 }; static const u16 speed[9] = { 0x50,0x38,0x24,0x14,0x40,0x70,0xB0,0x110,0x190 };
	static u16 at_[9]; u8 i, t, open = 0, tick = 0, turn = 0;
	load(0, SUNSET_T_B, SUNSET_T, SUNSET_N * 32); names(0x3800, SUNSET_M_B, SUNSET_M, 768, 0, 0); at(0x3E00); zero(256);
	load(0x2000, SURF_T_B, SURF_T, SURF_N * 32); colours(pal_sunset, pal_spr);
	bank(SKIES_B); sky = 0; memset(col, 0, 384); r_col = col; r_hs = hs; memset(hs, 0, 192); line = raster2; vsync(); show(2); hook = in_blank;
	while (LEFT > 2 && LEFT < 60000) {
		t = (u8)clock;
		for (i = 0; i < 9; i++) { at_[i] -= speed[i]; h_to = hs + top[i]; h_n = tall[i] >> 2; h_v = at_[i] >> 8; hs_fill(); }
		memcpy(hs + 104, WOB + ((u16)((t >> 1) & 31)) * 48, 48);
		if (turn ^= 1) { sn = 0; figure(t & 16 ? surf0 : surf1, 104 + (SIN(clock >> 1) >> 3), 124 + (SIN(t << 1) >> 5)); }
		else {
			sn = *surf0; i = (u8)(clock >> 3); figure(t & 32 ? far2 : far3, (u8)(190 + (SIN(t) >> 4) - i), 30 + (SIN(t + 60) >> 5)); figure(t & 32 ? far3 : far2, (u8)(214 - i), 44);
			i = (u8)(clock >> 4); figure(far0, (u8)(236 - i), 88); figure(far1, (u8)(60 - i), 88); if (sn < 40) saty[sn] = 0xD0;
		}
		flips++;
		if (open < 3) { if (++tick == 14) { tick = 0; open++; dim_lines(SKIES, open); fade(open); if (open == 3) r_col = SKIES; } }
		else if (LEFT < 24) { i = LEFT >> 3; if (i != sky) { dim_lines(SKIES + (u16)(SKY_N - 1) * 384, i); r_col = col; fade(i); sky = i; } }
		else { i = (u8)((clock - start) / 92); if (i > SKY_N - 1) i = SKY_N - 1; if (i != sky) { sky = i; r_col = SKIES + (u16)i * 384; } }
		if (t == (u8)clock) vsync();
	}
}
