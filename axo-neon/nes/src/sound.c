/* The tunes, and the noises over them: lead and arpeggio on the two square
   voices, bass on the triangle, drums on the noise. The noises of the game
   borrow the second square and the noise. */
#include "nes.h"
typedef struct { const u8 *at; u16 steps; u8 speed, once; } Tune;
static const Tune tunes[] = { TUNES };
static const u8 *step, *begin; static u16 left_, steps; static u8 going, speed, once, wait, lead_age, bass_age, arp_age, drum, drum_age, hush, crackle, fx, fx_age, fx_rank, hi1, hi2;
static u16 arp_now;

/* The high part of a period begins the wave again, with a click: only when it changes. */
static void one(u16 p) { u8 h = p >> 8; APU[2] = (u8)p; if (h != hi1) { hi1 = h; APU[3] = h | 8; } }
static void two(u16 p) { u8 h = p >> 8; APU[6] = (u8)p; if (h != hi2) { hi2 = h; APU[7] = h | 8; } }
static u16 note(u8 n) { return ((const u16 *)NOTES)[n]; }

static void silent(void) { APU[0] = 0x30; APU[4] = 0x30; APU[8] = 0x80; APU[12] = 0x30; }
void quiet(void) { silent(); APU[1] = APU[5] = 8; APU[21] = 15; going = 0; fx = fx_rank = 0; hi1 = hi2 = 255; }
void play(u8 n)
{
	const Tune *t = tunes + n;
	begin = step = t->at; steps = left_ = t->steps; speed = t->speed; once = t->once; going = 1; wait = 0; drum = 0; lead_age = bass_age = arp_age = drum_age = 60;
}
void hold(u8 on_) { hush = on_; if (on_) silent(); }
void noise(u8 n) { if (n >= fx_rank) { fx = fx_rank = n; fx_age = 0; } }

static const u8 fade[] = { 12, 13, 13, 12, 12, 11, 11, 10, 10, 10, 9, 9, 9, 8, 8, 8, 7, 7, 7, 6, 6, 6, 5, 5, 5, 5 };
static void next(void)
{
	u8 v; u16 p;
	if (!left_) { if (once) { going = 0; silent(); return; } step = begin; left_ = steps; }
	left_--;
	v = *step++; if (v == 1) lead_age = 60; else if (v) { lead_age = 0; one(note(v - 2)); }
	v = *step++; if (v == 1) { bass_age = 60; APU[8] = 0x80; } else if (v) { bass_age = 0; p = note(v + 10); APU[8] = 0xFF; APU[10] = (u8)p; APU[11] = (u8)(p >> 8) | 8; }
	v = *step++; if (v == 1) arp_age = 60; else if (v) { arp_age = 0; arp_now = note(v - 2); if (!fx) two(arp_now); }
	v = *step++; if (v) { drum = v; drum_age = 0; }
}

/* 1 when the second square is taken. */
static u8 noises(void)
{
	static u8 a, v, n; static u16 p;
	if (!fx) return 0;
	a = fx_age++; v = 0; p = 0; n = 0;
	switch (fx) {
	case N_JUMP: if (a < 12) { p = 640 - (a << 5); v = 9 - (a >> 1); } break;
	case N_BLOW: if (a < 8) { p = 360 + a * 60; v = 9 - a; } break;
	case N_POP: if (a < 6) { p = 240 - a * 28; v = 10 - a; n = 6 - a; } break;
	case N_TRAP: if (a < 14) { p = (a & 2) ? 300 : 220; v = 10 - (a >> 1); } break;
	case N_FRUIT: if (a < 14) { p = a < 5 ? 213 : 142; v = 11 - (a >> 1); } break;
	case N_CATCH: if (a < 24) { p = 600 - a * 22; if (a & 1) p -= 80; v = 13 - (a >> 1); n = a < 6 ? 9 - a : 0; } break;
	case N_ANGRY: if (a < 30) { p = (a & 8) ? 520 : 440; v = 11 - (a >> 2); } break;
	case N_BOLT: if (a < 28) { crackle = crackle * 5 + 31; p = 120 + ((crackle & 127) << 1); v = 10 - (a >> 2); n = 11 - (a >> 2); } break;
	case N_HIT: if (a < 40) { p = 800 + a * 24 + ((a & 2) ? 240 : 0); v = 13 - (a >> 2); n = 12 - (a >> 2); } break;
	case N_LIFE: if (a < 40) { static const u16 up[] = { 283, 225, 189, 141, 112 }; p = up[a >> 3]; v = 11 - (a & 7); } break;
	case N_HURT: if (a < 56) { p = 360 + a * 18 - ((a & 4) ? 100 : 0); v = 12 - (a >> 3); } break;
	}
	if (!v && !n) { fx = fx_rank = 0; APU[12] = 0x30; if (arp_now) two(arp_now); return 0; }
	if (p) two(p);
	APU[4] = 0x70 | v;
	if (n) { APU[12] = 0x30 | n; APU[14] = 4; APU[15] = 8; }
	return 1;
}

void sound(void)
{
	static u8 v, taken, was;
	if (hush) return;
	was = bank_now; bank_a(5);
	taken = noises();
	if (going) {
		if (!wait) { wait = speed; next(); }
		wait--;
	}
	if (going) {
		v = lead_age < 26 ? fade[lead_age++] : lead_age < 60 ? 5 : 0; APU[0] = 0xB0 | v;
		if (!taken) { v = arp_age < 20 ? 6 - (arp_age >> 2) : 0; APU[4] = 0x70 | v; }
		if (arp_age < 60) arp_age++;
		if (bass_age < 60 && ++bass_age == 44) APU[8] = 0x80;
		v = drum_age < 20 ? drum_age++ : 20;
		if (!fx || fx == N_JUMP || fx == N_BLOW) {
			if (drum == 1) { APU[12] = 0x30 | (v < 6 ? 11 - (v << 1) + (v >> 2) : 0); APU[14] = 13; }
			else if (drum == 2) { APU[12] = 0x30 | (v < 9 ? 9 - v : 0); APU[14] = 5; }
			else APU[12] = 0x30 | (drum == 3 && v < 3 ? 4 - v : 0), APU[14] = 1;
			if (!v || v == 1) APU[15] = 8;
		}
	} else if (!taken) APU[4] = 0x30;
	bank_a(was);
}
