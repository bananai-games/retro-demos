/* Axo Neon for the PlayStation: the song says which scene it is and how far. */
#include "engine.h"
void sign(int), sea(int), caves(int), slide(int), mirror(int), feast(int);
static void (*const scene[])(int) = { sign, sea, caves, slide, mirror, feast };
uint32_t stat[6][4];      /* pictures, time spent in lines of the television, the longest, darks */
int main(void)
{
	engine(); int was = -1; uint32_t last = 0;
	for (;;) {
		int at = song_at + 3, s = 0; if (at >= BARS * BAR) at = 0; while (at >= scene_at[s + 1] * BAR) s++;
		int t = at - scene_at[s] * BAR, left = scene_at[s + 1] * BAR - at; uint32_t c = TIMER_VALUE(1);
		if (s != was) { was = s; pace = 2; near = 40; H = 256; cx = 160; cy = 120; zshift = 1; }
		begin(); scene[s](t);
		layer(TOP); int k = left < 14 ? 14 - left : t < 14 ? 14 - t : 0; if (k > 0) { k = k * 255 / 12; if (k > 255) k = 255; band(0, 240, k * 0x10101, k * 0x10101, 3, 0); }
		c = (TIMER_VALUE(1) - c) & 0xffff; finish(); stat[s][0]++; stat[s][1] += c; if (c > stat[s][2]) stat[s][2] = c; stat[s][3] += now - last; last = now;
	}
}
