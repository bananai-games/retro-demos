/* Plays the game on this computer, to try the rules and to make the film's
   moves: a player that looks ahead by trying many futures.
   With -DPLAYERS=2 it plays for both, the second one's buttons in the upper half of the byte.
   play <cave, -1 the short game, -2 the hundred> <seed> <out>: writes a byte a tick of what was held. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "game.c"
#undef R
extern const Cave caves[CAVES];
void cave_read(u8 n, Cave *to) { *to = caves[n]; }
typedef struct { u8 map[sizeof map]; Player p; Foe f[FOES]; Bubble b[BUBBLES]; Fruit r[FRUITS]; Mark m[MARKS]; Bolt o[2]; Boss s; u8 v[16]; u16 w[6]; u8 z[3 * BUBBLES]; Cave c; u32 q[3];
#if PLAYERS > 1
	Player both[2]; u8 left[2];
#endif
} State;
#if PLAYERS > 1
#define TICK(k) game_tick((k) & 15, (k) >> 4)
#define ANY(k) (any((k) & 15) | (team > 1 ? any((k) >> 4) << 4 : 0))
#define HURT_() ((left[0] && both[0].hurt) || (left[1] && both[1].hurt))
#define TURNED(a, b) (((((a) ^ (b)) & 3) != 0) + ((((a) ^ (b)) & 0x30) != 0))
#else
#define TICK(k) game_tick(k)
#define ANY(k) any(k)
#define HURT_() player.hurt
#define TURNED(a, b) ((((a) ^ (b)) & 3) != 0)
#endif
static void keep(State *s) { memcpy(s->map, map, sizeof map); s->p = player; memcpy(s->f, foes, sizeof foes); memcpy(s->b, bubbles, sizeof bubbles); memcpy(s->r, fruits, sizeof fruits); memcpy(s->m, marks, sizeof marks); memcpy(s->o, bolts, sizeof bolts); s->s = boss;
	u8 v[] = { cave_now, lives, phase, turn, chains, loose, hurried, rain, sparks_in, spark_side, next_mark, grown, fruit_n }; memcpy(s->v, v, sizeof v); s->q[0] = score; s->q[1] = best; s->q[2] = life_at; u16 w[] = { 0, 0, events, clock_, phase_left, seed }; memcpy(s->w, w, sizeof w); s->c = here; memcpy(s->z, busy, BUBBLES); memcpy(s->z + BUBBLES, near_x, BUBBLES); memcpy(s->z + 2 * BUBBLES, near_y, BUBBLES);
#if PLAYERS > 1
	memcpy(s->both, both, sizeof both); memcpy(s->left, left, 2);
#endif
}
static void back(const State *s) { memcpy(map, s->map, sizeof map); player = s->p; memcpy(foes, s->f, sizeof foes); memcpy(bubbles, s->b, sizeof bubbles); memcpy(fruits, s->r, sizeof fruits); memcpy(marks, s->m, sizeof marks); memcpy(bolts, s->o, sizeof bolts); boss = s->s;
	const u8 *v = s->v; cave_now = v[0]; lives = v[1]; phase = v[2]; turn = v[3]; chains = v[4]; loose = v[5]; hurried = v[6]; rain = v[7]; sparks_in = v[8]; spark_side = v[9]; next_mark = v[10]; grown = v[11]; fruit_n = v[12]; score = s->q[0]; best = s->q[1]; life_at = s->q[2]; events = s->w[2]; clock_ = s->w[3]; phase_left = s->w[4]; seed = s->w[5]; here = s->c; memcpy(busy, s->z, BUBBLES); memcpy(near_x, s->z + BUBBLES, BUBBLES); memcpy(near_y, s->z + 2 * BUBBLES, BUBBLES);
#if PLAYERS > 1
	memcpy(both, s->both, sizeof both); memcpy(left, s->left, 2);
#endif
}
static unsigned rs = 1; static unsigned R(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }
static u8 any(u8 was) { static const u8 W[] = { LEFT, RIGHT, LEFT, RIGHT, LEFT | JUMP, RIGHT | JUMP, JUMP, 0, LEFT | BLOW, RIGHT | BLOW }; u8 k = W[R() % 10]; if (R() % 3 == 0 && (was & 3)) k = (k & ~3) | (was & 3); return k; }
/* How good things are, so that what comes nearer is better too. */
static double one_worthy(void);
static double worthy(void)
{
#if PLAYERS > 1
	double v = 0; int n, k = 0; for (n = 0; n < 2; n++) if (left[n]) { player = both[n]; lives = left[0] + left[1]; v += one_worthy(); k++; } return k ? v / k : -9000;
#else
	return one_worthy();
#endif
}
static double one_worthy(void)
{
	double v = score * 1.0 + (phase >= CLEARED && phase != OVER ? 3000 : 0) - (player.hurt ? 4000 : 0) + lives * 4000; int i; double near_ = 999;
	for (i = 0; i < FOES; i++) { if (foes[i].mood == TRAPPED) v += 130; if (foes[i].mood && foes[i].kind != SMALL && foes[i].mood != TRAPPED && foes[i].mood != THROWN) v -= 260; }
	for (i = 0; i < FOES; i++) if (foes[i].mood == TRAPPED || (foes[i].mood && foes[i].mood < 3)) { double d = abs(foes[i].px - player.px) + 1.6 * abs(foes[i].py - player.py) + (foes[i].mood == TRAPPED ? 0 : 30); if (d < near_) near_ = d; }
	for (i = 0; i < FRUITS; i++) if (fruits[i].on) { double d = .8 * (abs(fruits[i].px - player.px) + 1.6 * abs(fruits[i].py - player.py)); if (d < near_) near_ = d; }
	if (boss.on) { v -= boss.hits * 900; for (i = 0; i < BUBBLES; i++) if (bubbles[i].state == FLOATING && bubbles[i].kind == SPARK) { double d = .6 * (abs(bubbles[i].px - player.px) + 1.6 * abs(bubbles[i].py - player.py)); if (d < near_) near_ = d; } }
	return v - (near_ < 999 ? near_ * .9 : 0);
}
#ifndef LIB
int main(int n, char **a)
{
	int c = atoi(a[1]), t, k, d, most = n > 4 ? atoi(a[4]) : atoi(a[1]) < 0 ? 14400 : 7200, tries = n > 5 ? atoi(a[5]) : 60; static u8 out[1 << 20]; int len = 0; State now; rs = atoi(a[2]) * 7919 + 1;
#if PLAYERS > 1
	team = 3;
#endif
	int all = c < 0; if (all) c = c == -1 ? SHORT : 0; game_start(c, 1); seed = 0x5A31 + atoi(a[2]); u8 held = 0; u8 plan[16] = { 0 }; int begins[CAVES] = { 0 }; int died = 0, traps = 0, bolts_ = 0;
	while (len < most && phase != OVER && phase != WON && (all || cave_now == c)) {
		c = cave_now;
		if (phase == READY) { if (!begins[c]) begins[c] = len + 1; TICK(0); out[len++] = 0; continue; }
		keep(&now); double top = -1e9; u8 bestp[16] = { 0 };
		for (t = 0; t < tries; t++) {
			u8 p[16]; back(&now);
			if (t == 0) { memmove(p, plan + 1, 15); p[15] = ANY(0); } else if (t < tries / 3) { memmove(p, plan + 1, 15); p[15] = ANY(0); for (k = 0; k < 3; k++) p[R() % 16] = ANY(held); } else { p[0] = ANY(held); for (k = 1; k < 16; k++) p[k] = R() % 3 ? p[k - 1] : ANY(p[k - 1]); }
			double v = 0; for (k = 0; k < 8; k++) v -= 25 * TURNED(k ? p[k - 1] : held, p[k]);      /* a person does not dither */
			for (k = 0; k < 16; k++) { for (d = 0; d < 10; d++) { TICK(p[k]); if (HURT_()) break; } if (k == 6) v += .5 * worthy(); if (HURT_()) { v -= 3000 - k * 100; break; } if (cave_now != c || phase == WON) { v += 5000; break; } }
			v += worthy(); if (v > top) { top = v; memcpy(bestp, p, 16); }
		}
		back(&now); memcpy(plan, bestp, 16); held = plan[0];
		for (d = 0; d < 10 && cave_now == c && len < most; d++) { TICK(held); out[len++] = held; if (events & E_HURT) died++; if (events & E_TRAP) traps++; if (events & E_BOLT) bolts_++; }
	}
	printf("cave %d seed %s: %d ticks (%.0f s) score %u lives %d died %d traps %d bolts %d phase %d boss %d\n", c, a[2], len, len / 60., score * 10, TEAM_LIVES, died, traps, bolts_, phase, boss.hits);
	{ char n_[300]; snprintf(n_, sizeof n_, "%s.txt", a[3]); FILE *g = fopen(n_, "w"); for (k = 0; k < CAVES; k++) if (begins[k]) fprintf(g, "%d ", begins[k]); fclose(g); }
	FILE *f = fopen(a[3], "wb"); fwrite(out, 1, len, f); fclose(f); return 0;
}
#endif
