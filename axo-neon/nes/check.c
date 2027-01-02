/* The same game on this computer, a line a tick, for check.py. */
#define LIB
#include "../core/play.c"
int main(int n, char **a)
{
	static u8 m[1 << 20]; FILE *f = fopen(a[1], "rb"); int l = fread(m, 1, sizeof m, f), i, k;
	team = 3; game_start(atoi(a[3]), 1); seed = 0x5A31 + atoi(a[2]);
	for (i = 0; i < l; i++) {
		TICK(m[i]); printf("%d %u %u %d", i + 1, seed, score, cave_now);
		for (k = 0; k < 2; k++) printf(" P %d,%d,%d", both[k].px, both[k].py, left[k]);
		for (k = 0; k < FOES; k++) printf(" %d,%d,%d", foes[k].mood, foes[k].px, foes[k].py);
		for (k = 0; k < BUBBLES; k++) printf(" %d,%d,%d", bubbles[k].state, bubbles[k].px, bubbles[k].py);
		printf("\n");
	}
}
