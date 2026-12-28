/* The song: fifteen voices, each with its list of bars, looked at every time the television goes dark. */
#include "engine.h"
#include <psxspu.h>
typedef struct { uint16_t where, adsr1, adsr2, left, right, hall, tremble, pad; } Player;
static struct { const uint8_t *p; int next, pitch, age, tremble; } voice[VOICES];
static uint32_t in_hall;
static void dark(void)
{
	const uint16_t *order = (const uint16_t *)orders, *pitch = (const uint16_t *)pitches; const Player *who = (const Player *)players; const uint8_t *s = (const uint8_t *)song;
	int bar = song_at / BAR, t = song_at % BAR; uint32_t on = 0, off = 0;
	for (int v = 0; v < VOICES; v++) {
		if (t == 0) { voice[v].p = s + order[v * BARS + bar]; voice[v].next = *voice[v].p == 255 ? 999 : *voice[v].p; }
		while (voice[v].next == t) {
			const uint8_t *p = voice[v].p; const Player *w = who + p[2];
			if (!p[1]) { off |= 1 << v; on &= ~(1 << v); }
			else {
				SPU_CH_VOL_L(v) = w->left; SPU_CH_VOL_R(v) = w->right; SPU_CH_FREQ(v) = voice[v].pitch = pitch[p[1]]; SPU_CH_ADDR(v) = w->where; SPU_CH_ADSR1(v) = w->adsr1; SPU_CH_ADSR2(v) = w->adsr2;
				voice[v].tremble = w->tremble; voice[v].age = 0; if (w->hall) in_hall |= 1 << v; else in_hall &= ~(1 << v); on |= 1 << v; off &= ~(1 << v);
			}
			voice[v].p = p += 3; voice[v].next = *p == 255 ? 999 : t + *p;
		}
		if (voice[v].tremble && ++voice[v].age > 20) SPU_CH_FREQ(v) = voice[v].pitch + (voice[v].pitch * SIN(voice[v].age * 360) >> 19);
	}
	SPU_REVERB_ON1 = in_hall; SPU_REVERB_ON2 = in_hall >> 16; if (off) { SPU_KEY_OFF1 = off; SPU_KEY_OFF2 = off >> 16; } if (on) { SPU_KEY_ON1 = on; SPU_KEY_ON2 = on >> 16; }
#if ONLY >= 0
	if (++song_at >= scene_at[ONLY + 1] * BAR) song_at = scene_at[ONLY] * BAR;
#else
	if (++song_at >= BARS * BAR) song_at = 0;
#endif
	now++;
}
void load(int at, const uint32_t *d, int bytes)      /* into the sound chip's memory, 64 bytes at a time by hand: the kit's own way did not arrive */
{
	const uint16_t *s = (const uint16_t *)d; int n = (bytes + 1) / 2; SPU_DMA_CTRL = 4; SPU_CTRL &= ~0x30; while (SPU_STAT & 0x30); SPU_ADDR = at >> 3;
	while (n > 0) { for (int i = 0; i < 32; i++) *(volatile uint16_t *)0xbf801da8 = n-- > 0 ? *s++ : 0; SPU_CTRL = (SPU_CTRL & ~0x30) | 0x10; for (int i = 0; i < 100000 && (SPU_STAT & 0x400); i++); for (volatile int i = 0; i < 40; i++); SPU_CTRL &= ~0x30; }
}
void sound(void)
{
	load(0x1010, waves, sizeof(waves)); SPU_MASTER_VOL_L = SPU_MASTER_VOL_R = 0x3fff;
#if ONLY >= 0
	song_at = scene_at[ONLY] * BAR;
#endif
	VSyncCallback(dark);
}
