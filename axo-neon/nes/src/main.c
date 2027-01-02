/* Axo Neon on the NES: who plays, and a game from one end to the other. The
   rules are in core/game.c, made for two. */
#include "nes.h"
void forget(void);
u16 ticks;                              /* for whoever watches from outside */
static u8 chosen;                       /* 1 when two play */

/* The caves are in two banks. */
void cave_read(u8 n, Cave *to)
{
	u8 i, *d = (u8 *)to; const u8 *s;
	if (n < HALF) { bank_a(2); s = CAVES_0; } else { bank_a(3); s = CAVES_1; n -= HALF; }
	s += (u16)n * sizeof(Cave);
	for (i = sizeof(Cave); i; i--) *d++ = *s++;
	bank_a(1);
}

static const u8 logo_pal[32] = { 0x0F, 0x01, 0x12, 0x30, 0x0F, 1, 0x12, 0x30, 0x0F, 1, 0x12, 0x30, 0x0F, 1, 0x12, 0x30, 0x0F };
static const u8 title_pal[32] = { 0x01, 0x0F, 0x25, 0x30, 0x01, 0x0F, 0x26, 0x30, 0x01, 0x0F, 0x28, 0x30, 0x01, 0x0F, 0x2C, 0x30, 0x01 };
static const u8 *const none = 0;

/* Until a button, or so many pictures. */
static u8 press(u16 most) { while (most--) { turn(); sound(); if ((pressed[0] | pressed[1]) & (P_A | P_B | P_START)) return 1; } return 0; }

static void title(void)
{
	static const char *const who[2] = { "1 PLAYER ", "2 PLAYERS" }; u8 i, k;
	picture(NT_TITLE, CHR_TITLE, title_pal);
	for (i = 0; i < 2; i++) text(20 + i * 2, 12, who[i]);
	middle(26, "BANANAI.GAMES"); on(); play(T_TITLE); k = 255;
	for (;;) {
		if (k != chosen) { k = chosen; text(20, 10, k ? " " : "+"); text(22, 10, k ? "+" : " "); }
		turn(); sound();
		i = pressed[0] | pressed[1];
		if (i & (P_UP | P_DOWN | P_SELECT)) { chosen ^= 1; noise(N_TRAP); }
		if (i & (P_A | P_START)) return;
	}
}

static char cave_name[9];
static void new_cave(void)
{
	u8 i, v = LEVEL(cave_now), n = 5; const char *w = "CAVE ";
	for (i = 0; i < 5; i++) cave_name[i] = w[i];
	if (v > 99) { cave_name[n++] = '1'; v -= 100; cave_name[n++] = '0' + v / 10; } else if (v > 9) cave_name[n++] = '0' + v / 10;
	cave_name[n++] = '0' + v % 10; cave_name[n] = 0;
	draw_cave(); forget(); over(14, cave_name); over(16, "READY!"); draw(); on();
}

/* What a pad asks of the rules. */
static u8 asked(u8 p) { u8 h = 0; if (p & P_LEFT) h = LEFT; if (p & P_RIGHT) h |= RIGHT; if (p & P_A) h |= JUMP; if (p & P_B) h |= BLOW; return h; }

#ifdef FILM                             /* a game already played, a byte a tick: the second player's in the upper half */
#include "film.h"
static const u8 *film_at; static u8 film_left, film_held;
#endif
/* PLAY: again from this cave. */
static u8 game(u8 from, u8 fresh)
{
	u8 before, cave, a, b;
	game_start(from, fresh);
#ifdef FILM
	seed = FILM_SEED; film_at = MOVES; film_left = 0;
#endif
	new_cave(); play(T_CAVE); cave = cave_now; before = phase; ticks = 0;
	for (;;) {
		turn(); sound();
		if (((pressed[0] | pressed[1]) & P_START) && phase != OVER) {
			hold(1); over(14, "PAUSED"); do { lines(); turn(); } while (!((pressed[0] | pressed[1]) & P_START)); hold(0); over(14, 0);
		}
		a = asked(pads[0]); b = asked(pads[1]);
#ifdef FILM
		if (!film_left) { film_left = *film_at++; film_held = *film_at++; }
		if (film_left) { film_left--; a = film_held & 15; b = film_held >> 4; }
#endif
		game_tick(a, b); ticks++;
		if (cave_now != cave) { cave = cave_now; new_cave(); before = phase; continue; }
		ears(); draw(); status(); lines();
		sway((frame >> 4) & 6);
		if (phase != before) {
			if (phase == PLAY) { over(14, 0); over(16, 0); }
			if (phase == CLEARED) { play(T_CLEAR); over(14, "WELL DONE!"); }
			if (phase == OVER) { play(T_OVER); over(14, "GAME OVER"); over(16, "A GOES ON   B ENDS"); }
			if (phase == WON) return WON;
			before = phase;
		}
		if (phase == OVER && phase_left > 40) { if ((pressed[0] | pressed[1]) & (P_A | P_START)) return PLAY; if ((pressed[0] | pressed[1]) & P_B || phase_left > 1800) return OVER; }
	}
}

void main(void)
{
	u8 end, cave;
	quiet(); CTRL = 0xA0;
#ifndef FILM
	picture(NT_LOGO, CHR_LOGO, logo_pal); on(); play(T_CLEAR); press(170);
#endif
	for (;;) {
#ifndef FILM
		title();
#else
		chosen = 1;
#endif
		team = chosen ? 3 : 1; cave = FROM;
		while ((end = game(cave, 1)) == PLAY) cave = cave_now;
	}
}
