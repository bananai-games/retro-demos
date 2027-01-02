/* Axo Neon on the NES: who plays, and a game from one end to the other. The
   rules are in core/game.c, made for two. */
#include "nes.h"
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
static u8 press(u16 most) { while (most--) { turn(); sound(); if (pressed[0] | pressed[1]) return 1; } return 0; }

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

/* ---- where to begin ---- */
static const char some[] = "BCDFGHJKLMNPRSTV"; static const char words[19][5] = { WORDS };      /* of the caves 6, 11, 16... */
static char told[14];
/* The last word deserved, or nothing. */
static const char *word_now(void)
{
	static u8 k, i; static const char *w;
	if (cave_now < 5 || cave_now >= SHORT) return 0;
	for (k = 0, i = 5; i + 5 <= cave_now; i += 5) k++;
	w = "PASSWORD "; for (i = 0; i < 9; i++) told[i] = w[i];
	w = words[k]; for (i = 0; i < 4; i++) told[9 + i] = w[i];
	told[13] = 0; return told;
}
static u8 ask(void)                     /* the cave, or 255 */
{
	static u8 w[4], on_, k, i, p, n; static char row[11], under[11];
	page(); middle(5, "PASSWORD"); middle(18, "THE ARROWS CHOOSE THE LETTERS"); middle(21, "A  GOES"); middle(23, "B  BACK"); on();
	for (i = 0; i < 4; i++) w[i] = 0; on_ = 0; row[10] = under[10] = 0; for (i = 0; i < 10; i++) row[i] = under[i] = ' ';
	for (;;) {
		for (i = k = 0; i < 4; i++, k += 3) { row[k] = some[w[i]]; under[k] = i == on_ ? '-' : ' '; }
		text(11, 11, row); text(12, 11, under);
		while (!press(1));
		p = pressed[0] | pressed[1]; if (p & 15) noise(N_TRAP);
		if (p & P_LEFT && on_) on_--; if (p & P_RIGHT && on_ < 3) on_++;
		if (p & P_UP) w[on_] = (w[on_] + 1) & 15; if (p & P_DOWN) w[on_] = (w[on_] - 1) & 15;
		if (p & P_B) return 255;
		if (p & (P_A | P_START)) {
			for (k = 0, n = 5; k < 19; k++, n += 5) { for (i = 0; i < 4 && words[k][i] == some[w[i]]; i++); if (i == 4) return n; }
			noise(N_HURT); middle(15, "NO SUCH CAVE");
		} else middle(15, "            ");
	}
}
static u8 menu(void)                    /* the cave, or 255 for the title again */
{
	static const char *const lines_[3] = { "100 CAVES", "PASSWORD", "SHORT GAME: 5 CAVES" }; static u8 on_, i, p;
	on_ = 0;
	for (;;) {
		page(); middle(5, chosen ? "2 PLAYERS" : "1 PLAYER"); for (i = 0; i < 3; i++) text(10 + i * 3, 8, lines_[i]);
		middle(21, "A  JUMPS"); middle(23, "B  BLOWS BUBBLES"); middle(25, "START  PAUSES"); on();
		for (;;) {
			for (i = 0; i < 3; i++) text(10 + i * 3, 6, i == on_ ? "+" : " ");
			while (!press(1));
			p = pressed[0] | pressed[1]; if (p & (P_UP | P_DOWN | P_SELECT)) noise(N_TRAP);
			if (p & P_UP && on_) on_--; if (p & (P_DOWN | P_SELECT)) { if (on_ < 2) on_++; else if (p & P_SELECT) on_ = 0; }
			if (p & P_B) return 255;
			if (p & (P_A | P_START)) break;
		}
		if (!on_) return 0;
		if (on_ == 2) return SHORT;
		i = ask(); if (i != 255) return i;
	}
}
static void won(void)
{
	static const u8 pal[32] = { 0x0F, 0x03, 0x13, 0x35, 0x0F, 0x0F, 0x25, 0x30, 0x0F, 0x0F, 0x2C, 0x30, 0x0F, 2, 0x12, 0x30, 0x0F }; static u16 n;
	picture(NT_END, CHR_END, pal); forget(); count(); for (n = 0; n < 6; n++) digits[n] += 32; digits[6] = 0;
	middle(4, "THE SEA IS SAFE!"); text(7, 10, "SCORE"); text(7, 16, digits);
	middle(22, "THANK YOU FOR PLAYING"); middle(24, "THE WHOLE GAME IS FREE AT"); middle(26, "BANANAI.GAMES"); on(); play(T_TITLE);
	for (n = 120; n; n--) { turn(); sound(); }
	press(6000);
}

static char cave_name[9];
static void new_cave(void)
{
	u8 i, v = LEVEL(cave_now), n = 5; const char *w = "CAVE ";
	for (i = 0; i < 5; i++) cave_name[i] = w[i];
	if (v > 99) { cave_name[n++] = '1'; v -= 100; cave_name[n++] = '0' + v / 10; } else if (v > 9) cave_name[n++] = '0' + v / 10;
	cave_name[n++] = '0' + v % 10; cave_name[n] = 0;
	draw_cave(); forget(); over(14, here.boss ? "THE GIANT" : cave_name); over(16, "READY!"); if (!(cave_now % 5)) over(18, word_now()); draw(); on();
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
	new_cave(); play(here.boss ? T_GIANT : T_CAVE); cave = cave_now; before = phase; ticks = 0;
	for (;;) {
		turn(); sound();
		if (((pressed[0] | pressed[1]) & P_START) && phase != OVER) {
			hold(1); over(14, "PAUSED"); over(18, word_now()); do { lines(); turn(); } while (!((pressed[0] | pressed[1]) & P_START)); hold(0); over(14, 0); over(18, 0);
		}
		a = asked(pads[0]); b = asked(pads[1]);
#ifdef FILM
		if (!film_left) { film_left = *film_at++; film_held = *film_at++; }
		if (film_left) { film_left--; a = film_held & 15; b = film_held >> 4; }
#endif
		game_tick(a, b); ticks++;
		if (cave_now != cave) { cave = cave_now; new_cave(); play(here.boss ? T_GIANT : T_CAVE); before = phase; continue; }
		ears(); giant(); draw(); status(); lines();
		sway((frame >> 4) & 6);
		if (phase != before) {
			if (phase == PLAY) { over(14, 0); over(16, 0); over(18, 0); }
			if (phase == CLEARED) { play(T_CLEAR); over(14, "WELL DONE!"); }
			if (phase == OVER) { play(T_OVER); over(14, "GAME OVER"); over(16, "A GOES ON   B ENDS"); over(18, word_now()); }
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
		title(); cave = menu(); if (cave == 255) continue;
#else
		chosen = 1; cave = FROM;
#endif
		team = chosen ? 3 : 1;
		while ((end = game(cave, 1)) == PLAY) cave = cave_now;
		if (end == WON) won();
	}
}
