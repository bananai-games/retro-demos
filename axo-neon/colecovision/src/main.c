/* Axo Neon on the ColecoVision: what is seen. The rules are in core/game.c. */
#include "video.h"
#include "sound.h"
#include "show.h"

u8 late, bubble_colour, frame, shown_lives, giant_step, giant_x, giant_y, giant_seen, giant_pose, digits[7];
u32 shown_score; u8 look_now[96], keys; static u8 stick; Drawn drawn[BUBBLES];
static u8 held, was, demo_on;

u8 ticks_lo; u16 ticks;                  /* for whoever watches from outside */
static const u8 *demo_at; static u8 demo_left, demo_held;  /* a game already played: pairs of how long and what, 0 at the end */

/* The caves lie where the giant leaves room. */
void cave_read(u8 n, Cave *to)
{
	u8 i, *d = (u8 *)to; const u8 *s;
	if (n < HALF) { bank(0); s = CAVES_0 + (u16)n * sizeof(Cave); } else { bank(1); s = CAVES_1 + (u16)(u8)(n - HALF) * sizeof(Cave); }
	for (i = sizeof(Cave); i; i--) *d++ = *s++;
	bank(2); s = LOOKS + (u16)to->look * 96; d = look_now;
	for (i = 96; i; i--) *d++ = *s++;
	bank(BANK_REST);
}

void wait_frame(void)
{
	if (blank > 1) late += blank - 1;               /* ticks lost for good; a long one followed by a short one is no loss */
	slow = blank;
	while (!blank);
	blank = 0; (void)VC;
}
void screen(u8 on) { reg(1, on ? 0xE2 : 0x82); if (!on) { at(0x1B00); VD = 208; } }

/* Every tile of the screen is its own: 256 for each third. */
static void setup(void)
{
	u8 i;
	reg(0, 2); reg(1, 0x82); reg(2, 6); reg(3, 0xFF); reg(4, 3); reg(5, 0x36); reg(6, 7); reg(7, 1);
	at(0x1800); i = 0; { u8 t; for (t = 0; t < 3; t++) do { VD = i; } while (++i); }
	bank(BANK_REST); load(0x3800, PATTERNS, PATTERNS_N);
}

/* A line of words over the cave, and the cave again. They are crossed into the
   canvas, as the bubbles are: one passing over the other ruins neither. */
#define WORDS words                                 /* and two rows under it */
static u8 words;
static const char *said[25];
static void cross(u8 row, const char *s)
{
	u8 c, k; const u8 *f, *t; u8 *d;
	for (c = 0; s[c]; c++);
	c = 16 - (c >> 1); d = CANVAS + (((u16)row << 8) | (u8)(c << 3));
	for (; *s; s++, c++) {
		f = FONT + ((u16)letter(*s) << 3); t = map[((u16)row << 5) + c] ? skin(row, c) : 0;
		for (k = 0; k < 8; k++) { if (t) *d ^= *t++; *d++ ^= *f++; }         /* in the place of the rock, where there is some */
	}
}
static void over(u8 row, const char *s, u8 colour) { cross(row, s); said[row] = s; cells(row, 2, 28); tint(row, s, colour); }
static void clean(u8 row) { u8 c; if (!said[row]) return; cross(row, said[row]); said[row] = 0; cells(row, 2, 28); for (c = 2; c < 30; c++) paint(row, c); }

/* ---- bubbles, on the canvas ---- */
#define SPOT(d) (CANVAS + (((u16)((d)->y >> 3) << 8) | (u8)(((d)->x & 0xF8) + ((d)->y & 7))))
static void put_ring(Drawn *d) { ring(RINGS + (d->kind ? 192 : 0) + (u8)((d->x & 6) * 24), SPOT(d), 0); }
static void draw_bubbles(u8 most)
{
	static u8 k, x, y, c0, c1, r0, r1, want; static Bubble *b; static Drawn *d;
	static u8 *w;                                       /* it goes on from where it was: each has its turn */
	if (!w) goto first;
	for (k = BUBBLES; k; k--) {
		w++; b++; d++;
		if (w == stirred + BUBBLES) { first: w = stirred; b = bubbles; d = drawn; }
		if (!*w) continue;
		want = b->state == FLOATING;
		x = (b->px - 8) & 0xFE; y = (b->py - 8) & 0xFE;
		if (want == d->on && (!want || (x == d->x && y == d->y))) { *w = 0; continue; }
		if (!most || blank) { w--; b--; d--; return; }
		most--; *w = 0;
		if (want && d->on && x == d->x && y == (u8)(d->y - 2)) {            /* what most of them do */
			d->y = y; ring(RISES + (d->kind ? 216 : 0) + (u8)((x & 6) * 27), SPOT(d), 2);
			r0 = y >> 3; c0 = x >> 3; block(r0, c0, ((u8)(x + 15) >> 3) - c0 + 1, ((u8)(y + 17) >> 3) - r0 + 1);
			continue;
		}
		r0 = 255; c0 = 255; r1 = c1 = 0;
		if (d->on) {
			put_ring(d); c0 = d->x >> 3; c1 = (u8)(d->x + 15) >> 3; r0 = d->y >> 3; r1 = (u8)(d->y + 15) >> 3;
			/* Far from where it was: that place first, on its own. */
			if (!want || (u8)(x - d->x + 8) > 16 || (u8)(y - d->y + 8) > 16) { block(r0, c0, c1 - c0 + 1, r1 - r0 + 1); r0 = c0 = 255; r1 = c1 = 0; }
		}
		d->on = want;
		if (!want) continue;
		d->x = x; d->y = y; d->kind = b->kind; put_ring(d);
		x >>= 3; y >>= 3;
		if (x < c0) c0 = x; if (y < r0) r0 = y;
		x = (u8)(d->x + 15) >> 3; y = (u8)(d->y + 15) >> 3;
		if (x > c1) c1 = x; if (y > r1) r1 = y;
		block(r0, c0, c1 - c0 + 1, r1 - r0 + 1);
	}
}

/* ---- the giant, in tiles, its eyes and teeth in figures ---- */
static void draw_giant(void)
{
	u8 x, y, r, c; const u8 *from;
	if (!boss.on) {
		if (giant_seen) { for (r = 0; r < 8; r++) cells((giant_y >> 3) + r, (giant_x >> 3), 10); giant_seen = 0; }
		return;
	}
	if (giant_step) {                                   /* the lower half, a frame later */
		giant_step = 0; x = giant_x; y = giant_y;
		bank(giant_pose); from = (const u8 *)0xC000 + (u16)(((y & 6) << 1) + ((x & 6) >> 1)) * 576 + 288;
		giant_rows(from, (y >> 3) + 4, x >> 3, 4); bank(BANK_REST);
		return;
	}
	if (frame & 1) return;
	x = (boss.px - 32) & 0xFE; y = (boss.py - 28) & 0xFE;
	r = (boss.mouth || boss.doing == BEATEN ? 2 : 0) | (boss.right ? 0 : 1);
	if (giant_seen && x == giant_x && y == giant_y && r == giant_pose) return;
	if (giant_seen) {
		/* What it leaves behind: a column or a row, no more, for it moves slowly. */
		c = giant_x >> 3;
		if ((x >> 3) > c) { for (r = 0; r < 8; r++) cells((giant_y >> 3) + r, c, 1); } else if ((x >> 3) < c) { for (r = 0; r < 8; r++) cells((giant_y >> 3) + r, c + 8, 1); }
		if ((y >> 3) > (giant_y >> 3)) cells(giant_y >> 3, c, 9); else if ((y >> 3) < (giant_y >> 3)) cells((giant_y >> 3) + 7, c, 9);
	}
	giant_x = x; giant_y = y; giant_seen = 1; giant_step = 1; giant_pose = (boss.mouth || boss.doing == BEATEN ? 2 : 0) | (boss.right ? 0 : 1);
	bank(giant_pose); from = (const u8 *)0xC000 + (u16)(((y & 6) << 1) + ((x & 6) >> 1)) * 576;
	giant_rows(from, y >> 3, x >> 3, 4); bank(BANK_REST);
}

/* ---- the pad ---- */
static void pad(void)
{
	u8 v, h = 0, k;
	PAD_STICK = 0; __asm__("nop\nnop"); v = ~PAD_1;
	k = (v & 15) | ((v & 0x40) >> 2); if (v & 1) h |= JUMP; if (v & 2) h |= RIGHT; if (v & 8) h |= LEFT; if (v & 0x40) h |= JUMP;
	PAD_KEYS = 0; __asm__("nop\nnop"); v = ~PAD_1;
	if (v & 0x40) { h |= BLOW; k |= 32; }
	v = (v ^ 15) & 15; if (v == 9 || v == 6) h |= 128;       /* * or # */
	was = held; held = h; keys = k & ~stick; stick = k;      /* what has just been pressed */
}
#define PRESSED(k) ((held & (k)) && !(was & (k)))

/* ---- the pages ---- */
u8 wait_press(u16 most)
{
	while (most--) { wait_frame(); sound(); pad(); frame++; seed += frame; if (keys || PRESSED(128)) return 1; }
	return 0;
}
void picture(u8 b) { screen(0); bank(b); load(0, (const u8 *)0xC000, 0x1800); load(0x2000, (const u8 *)0xD800, 0x1800); bank(BANK_REST); }

static void new_cave(u8 again)
{
	static char s[9]; const char *w = "CAVE "; u8 i; for (i = 0; i < 5; i++) s[i] = w[i]; called(s + 5);
	screen(0); draw_cave(); head(); for (i = 0; i < 24; i++) said[i] = 0;
	words = calm_rows(); over(WORDS, boss.on ? "THE GIANT" : s, 0xB1); over(WORDS + 2, demo_on && !FILM ? "AXO NEON  PRESS A BUTTON" : "READY!", 0xF1);
	draw_figures(); status(); status(); tell_word(); wait_frame(); sprites_up(); blank = 0; screen(1);
	if (!again) play(boss.on ? T_GIANT : T_CAVE);
}

/* A game from a cave on: how it ended. */
static u8 game(u8 from, u8 fresh)
{
	u8 before, cave, k;
	game_start(from, fresh); new_cave(0); cave = cave_now; before = phase; giant_step = 0; ticks = 0;
	for (;;) {
		wait_frame(); sprites_up();
		draw_bubbles(frame & 1 ? 3 : 1); draw_giant(); sound(); pad();
		if (demo_on) {
			if (PRESSED(JUMP | BLOW | 128)) return OVER;
			if (!demo_left) { bank(BANK_TITLE); demo_left = *demo_at++; demo_held = *demo_at++; bank(BANK_REST); if (!demo_left) return OVER; }
			demo_left--; held = demo_held;
		} else if (PRESSED(128) && phase != OVER) {
			hold(1); over(9, "PAUSED", 0xF1); do { wait_frame(); pad(); } while (!PRESSED(128)); hold(0); held = 0; clean(9); blank = 0;
		}
		k = held & 15; game_tick(k); ticks++; frame++;
		ears();
		if (cave_now != cave) {
			cave = cave_now; new_cave(here.boss ? 0 : 1); if (!here.boss) play(T_CAVE); before = phase; giant_step = 0; continue;
		}
		if (phase != before) {
			if (phase == PLAY) { clean(WORDS); clean(WORDS + 2); if (word_told) head(); }
			if (phase == CLEARED) { play(T_CLEAR); over(WORDS, "WELL DONE!", 0xB1); }
			if (phase == OVER) { play(T_OVER); over(WORDS, "GAME OVER", 0x81); over(WORDS + 2, "LEFT GOES ON  RIGHT ENDS", 0xF1); }
			if (phase == WON) return WON;
			before = phase;
		}
		if (phase == OVER && phase_left > 40) { if (held & JUMP && !(was & JUMP)) return PLAY; if (PRESSED(BLOW) || phase_left > 1200) return OVER; }
		if (frame & 1) { draw_figures(); } else { draw_quick(); status(); }
	}
}

static void logo(void)
{
	u8 r, k; u16 a;
	screen(0); fill(0, 0, 0x1800); fill(0x2000, 0xF1, 0x1800); bank(2);
	for (r = 0; r < 11; r++) { a = ((u16)(r + 4) << 8) | 80; load(a, LOGO + (u16)r * 88, 88); fill(a + 0x2000, 0xF4, 88); k = r == 0 || r == 10 ? 24 : r < 3 || r > 7 ? 8 : 0; fill(a + 0x2000, 0x41, k); fill(a + 0x2058 - k, 0x41, k); }
	for (r = 0; r < 4; r++) load(((u16)(r + 16) << 8) | 24, MAKER + (u16)r * 208, 208);
	bank(BANK_REST); maker();
}

void main(void)
{
	u8 end, cave;
	setup(); quiet(); logo();
	for (;;) {
		demo_on = !title(); cave = SHORT;
		if (!FILM && !demo_on && (cave = menu()) == 255) continue;
		if (FILM) demo_on = 1;
		if (demo_on) { u16 s = seed; seed = SEED; demo_at = DEMO; demo_left = 0; end = game(START, 1); seed = s; if (end == WON) won(); continue; }
		while ((end = game(cave, 1)) == PLAY) cave = cave_now;
		if (end == WON) won();
	}
}
