/* The tunes, and the noises over them. The console's own chip has the lead, its
   echo and the noises; the module's has bass, arpeggio and drums. */
#include "video.h"
#include "sound.h"
typedef struct { const u8 *at; u16 steps; u8 speed, once; } Tune;
static const Tune tunes[] = { TUNES };
static const Tune *tune; static const u8 *step; static u16 left; static u8 wait, lead, lead_age, echo[16], echo_at, echo_age, echo_now, bass_age, arp_age, drum, drum_age, hush;

static u8 crackle;
static void ay(u8 r, u8 v) { AY_R = r; AY_V = v; }
static void tone(u8 ch, u16 p) { SND = 0x80 | ch << 5 | ((u8)p & 15); SND = (u8)(p >> 4); }
static u16 psg_note(u8 n) { return ((const u16 *)PSG_NOTES)[n]; }
static u16 ay_note(u8 n) { return ((const u16 *)AY_NOTES)[n]; }

void quiet_(void)
{
	SND = 0x9F; SND = 0xBF; SND = 0xDF; SND = 0xFF;
	ay(7, 0x38 | 0x80); ay(8, 0); ay(9, 0); ay(10, 0); tune = 0; fx = 0; fx_rank = 0;
}
void play_(u8 n)
{
	u8 i;
	tune = tunes + n; step = tune->at; left = tune->steps; wait = 0; lead = 0; echo_now = 0; drum = 0; lead_age = echo_age = bass_age = arp_age = drum_age = 60;
	for (i = 0; i < 16; i++) echo[i] = 0;
}
void hold_(u8 on) { hush = on; if (on) { SND = 0x9F; SND = 0xBF; SND = 0xDF; SND = 0xFF; ay(8, 0); ay(9, 0); ay(10, 0); } }

static const u8 fade[] = { 2, 1, 1, 2, 2, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 8, 9, 9, 9, 9 };
static void next(void)
{
	u8 v;
	if (!left) { if (tune->once) { tune = 0; SND = 0x9F; SND = 0xBF; ay(8, 0); ay(9, 0); ay(10, 0); return; } step = tune->at; left = tune->steps; }
	left--;
	v = *step++; echo_at = (echo_at + 1) & 15; echo[echo_at] = v;
	if (v == 1) lead_age = 60; else if (v) { lead = v - 2; lead_age = 0; tone(0, psg_note(lead)); }
	v = echo[(echo_at - 3) & 15];
	if (v == 1) echo_age = 60; else if (v) { echo_now = v - 2; echo_age = 0; tone(1, psg_note(echo_now) + 1); }
	v = *step++;
	if (v == 1) bass_age = 60; else if (v) { u16 p = ay_note(v - 2); bass_age = 0; ay(0, (u8)p); ay(1, (u8)(p >> 8)); }
	v = *step++;
	if (v == 1) arp_age = 60; else if (v) { u16 p = ay_note(v - 2); arp_age = 0; ay(2, (u8)p); ay(3, (u8)(p >> 8)); }
	v = *step++;
	if (v) { drum = v; drum_age = 0; }
}

static void noises(void)
{
	u8 a = fx_age++, v = 15; u16 p = 0; u8 n = 15;   /* quiet */
	switch (fx) {
	case 0: return;
	case N_JUMP: if (a < 12) { p = 320 - a * 16; v = 5 + (a >> 1); } break;
	case N_BLOW: if (a < 8) { p = 180 + a * 30; v = 6 + a; } break;
	case N_POP: if (a < 6) { p = 120 - a * 14; v = 4 + a; n = 8 + a; } break;
	case N_TRAP: if (a < 14) { p = (a & 2) ? 150 : 110; v = 4 + (a >> 1); } break;
	case N_FRUIT: if (a < 14) { p = a < 5 ? 107 : 71; v = 3 + (a >> 1); } break;
	case N_CATCH: if (a < 24) { p = 300 - a * 11; if (a & 1) p -= 40; v = 2 + (a >> 1); n = a < 6 ? 5 + a : 15; } break;
	case N_ANGRY: if (a < 30) { p = (a & 8) ? 260 : 220; v = 3 + (a >> 2); } break;
	case N_BOLT: if (a < 28) { crackle = crackle * 5 + 31; p = 60 + (crackle & 127);   /* not the chance of the game: what is heard must not change it */ v = 4 + (a >> 2); n = 3 + (a >> 1); if (n > 15) n = 15; } break;
	case N_HIT: if (a < 40) { p = 400 + a * 12 + ((a & 2) ? 120 : 0); v = 1 + (a >> 2); n = 2 + (a >> 2); } break;
	case N_LIFE: if (a < 40) { static const u8 up[] = { 142, 113, 95, 71, 56 }; p = up[a >> 3]; v = 3 + (a & 7); } break;
	case N_HURT: if (a < 56) { p = 180 + a * 9 - ((a & 4) ? 50 : 0); v = 2 + (a >> 3); } break;
	}
	if (v == 15 && n == 15) { fx = 0; fx_rank = 0; }
	else if (p) tone(2, p);
	SND = 0xD0 | v; if (n < 15) SND = 0xE5; SND = 0xF0 | n;
}

void sound_(void)
{
	u8 v;
	if (hush) return;
	noises();
	if (!tune) return;
	if (!wait) { wait = tune->speed; next(); if (!tune) return; }
	wait--;
	v = lead_age < 26 ? fade[lead_age] : 15; if (lead_age < 26) lead_age++; else if (lead_age < 60) v = 9;
	SND = 0x90 | v;
	v = echo_age < 26 ? fade[echo_age] + 5 : 15; if (echo_age < 26) echo_age++; if (v > 15) v = 15;
	SND = 0xB0 | v;
	ay(8, bass_age < 50 ? 13 - (bass_age >> 3) : 0); if (bass_age < 60) bass_age++;
	ay(9, arp_age < 20 ? 10 - (arp_age >> 1) : 0); if (arp_age < 60) arp_age++;
	v = drum_age < 20 ? drum_age++ : 20;
	if (v >= 20 || !drum) { ay(10, 0); return; }
	if (drum == 1) { u16 p = 400 + v * 170; ay(4, (u8)p); ay(5, (u8)(p >> 8)); ay(7, 0x80 | 0x38); ay(10, v < 7 ? 14 - v : 0); }
	else if (drum == 2) { ay(4, 200); ay(5, 1); ay(6, 9); ay(7, v < 2 ? 0x80 | 0x18 : 0x80 | 0x1C); ay(10, v < 10 ? 13 - v : 0); }
	else { ay(6, 2); ay(7, 0x80 | 0x1C); ay(10, v < 3 ? 8 - v * 2 : 0); }
}
