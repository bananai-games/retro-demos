/* What is drawn with the bank of the pictures in place, and lives in it. */
#include "video.h"
#include "sound.h"
#include "show.h"

/* ---- letters ---- */
u8 letter(char c) { const char *s = LETTERS; u8 n = 0; while (*s && *s != c) { s++; n++; } return *s ? n : 0; }
void print(u8 row, u8 col, const char *s, u8 colour)
{
	u16 a = ((u16)row << 8) | (u8)(col << 3);
	while (*s) { load(a, FONT + ((u16)letter(*s) << 3), 8); if (colour) fill(a + 0x2000, colour, 8); a += 8; s++; }
}
void middle(u8 row, const char *s, u8 colour) { u8 n = 0; while (s[n]) n++; print(row, 16 - (n >> 1), s, colour); }

void tint(u8 row, const char *s, u8 colour)          /* the colours alone, for words on the canvas */
{
	u8 n = 0; while (s[n]) n++;
	fill(0x2000 + (((u16)row << 8) | (u8)((16 - (n >> 1)) << 3)), colour, (u16)n << 3);
}

/* ---- the cave ---- */
const u8 *skin(u8 r, u8 c)
{
	const u8 *t = look_now;
	if (!map[((u16)(r - 1) << 5) + c] || r == 1 || (r == 23 && c > 1 && c < 30)) return t + 64 + ((c & 1) << 4);
	return t + ((r & 1) << 5) + ((c & 1) << 4);
}
static u8 plant_at(u8 r, u8 c)                    /* 1 to 4: which quarter of it grows here */
{
	u8 k = (u8)(c + here.look * 3) % 9;
	if (k > 1 || c < 3 || c > 27 || !map[23 * WIDE + c] || map[21 * WIDE + c] || map[22 * WIDE + c] || map[21 * WIDE + c + 1] || (c < 9)) return 0;
	return 1 + k + (r == 22 ? 2 : 0);
}
void paint(u8 r, u8 c)                       /* the colours of one tile */
{
	u16 a = 0x2000 + (((u16)r << 8) | (u8)(c << 3)); u8 p;
	if (!r) fill(a, 0xF1, 8);
	else if (map[((u16)r << 5) + c]) load(a, skin(r, c) + 8, 8);
	else if (r > 20 && (p = plant_at(r, c))) load(a, PLANT + ((u16)(p - 1) << 4) + 8, 8);
	else fill(a, bubble_colour << 4 | 1, 8);
}
#define COLOURS ((u8 *)0x5000)                     /* memory nobody uses: the colours are put together there */
void draw_cave(void)
{
	static u8 r, c, i, p, blank_; static u8 *d, *k; static const u8 *s, *m;
	bubble_colour = boss.on ? LILAC : CYAN; blank_ = bubble_colour << 4 | 1;
	d = CANVAS; k = COLOURS; m = map;
	for (r = 0; r < HIGH; r++) for (c = 0; c < WIDE; c++) {
		s = 0;
		if (*m++ && r) s = skin(r, c);
		else if (r > 20 && (p = plant_at(r, c))) s = PLANT + ((u16)(p - 1) << 4);
		if (s) { for (i = 8; i; i--) *d++ = *s++; for (i = 8; i; i--) *k++ = *s++; }
		else {
			p = r ? blank_ : 0xF1;
			for (i = 8; i; i--) { *d++ = 0; *k++ = p; }
			if (r > 2 && ((u8)(r * 23 + c * 37) & 31) == 5) d[(r & 7) - 8] = 1 << (c & 7);      /* specks in the water */
		}
	}
	load(0x2000, COLOURS, 0x1800);
	load(0, CANVAS, 0x1800);
	for (i = 0; i < BUBBLES; i++) drawn[i].on = 0;
	load(0x3800 + CRABS, boss.on ? GIANT_PATTERNS : PATTERNS + CRABS, boss.on ? GIANT_N : PATTERNS_N - CRABS);
	giant_seen = 0; shown_score = 0xFFFFFF; shown_lives = 255;
}

/* Where words hide nobody: three rows, if there are, or the usual ones. */
u8 calm_rows(void)
{
	static const u8 tries[] = { 14, 4, 9, 17, 7, 12 }; u8 i, k, y; const Foe *f;
	if (boss.on) return 14;
	for (i = 0; i < sizeof tries; i++) {
		y = tries[i] << 3;
		for (k = 0, f = foes; k < FOES; k++, f++) if (f->mood && (u8)(f->px - 64) < 128 && (u8)(f->py + 8 - y) < 36) break;
		if (k == FOES) return tries[i];
	}
	return 14;
}

/* ---- the score ---- */
void called(char *s) { u8 v = LEVEL(cave_now); if (v > 99) { *s++ = '1'; v -= 100; *s++ = '0' + v / 10; } else if (v > 9) *s++ = '0' + v / 10; *s++ = '0' + v % 10; *s = 0; }
void number(u32 v)
{
	static const u32 tens[] = { 10000, 1000, 100, 10, 1 }; u8 i, n;
	for (i = 0; i < 5; i++) { n = '0'; while (v >= tens[i]) { v -= tens[i]; n++; } digits[i] = n; }
	digits[5] = '0'; digits[6] = 0;
}
void head(void) { fill(0, 0, 256); fill(0x2000, 0xF1, 256); print(0, 2, "SCORE", 0); print(0, 23, "CAVE", 0); shown_score = 0xFFFFFF; shown_lives = 255; word_told = 0; }
void status(void)
{
	char n[3]; static char c[4];
	if (word_told) return;
	if (score != shown_score) { shown_score = score; number(score); print(0, 8, digits, 0); }
	else if (lives != shown_lives) { shown_lives = lives; n[0] = '*'; n[1] = '0' + lives; n[2] = 0; print(0, 18, n, 0); called(c); print(0, 28, c, 0); }
}

/* ---- figures: what matters most first, for a line shows four ---- */
static const u8 fruit_skin[6] = { S_BANANA, S_CHERRY, S_GRAPES, S_ORANGE, S_PINE, S_GEM };
static const u8 fruit_colour[6] = { SUN, RED, PINK, 9, 3, CYAN };
static const u8 worth_skin[6] = { S_P500, S_P1000, S_P2000, S_P4000, S_P8000, S_P3000 };
/* The axolotl and the bubbles just blown move at every picture; the others at
   every other one, and their list is made then. */
static void draw_player(void)
{
	static u8 p;
	if (phase != OVER && (!player.safe || (player.safe & 4) || phase != PLAY)) {
		if (player.hurt) p = (player.hurt & 8) ? S_AXO_HURT_R : S_AXO_HURT_L;
		else {
			if (player.blowing) p = S_AXO_BLOW_R; else if (!player.grounded) p = S_AXO_JUMP_R;
			else if (player.walking) p = (player.px & 8) ? S_AXO_WALK1_R : S_AXO_WALK2_R; else p = phase == CLEARED && (frame & 16) ? S_AXO_JUMP_R : S_AXO_STAND_R;
			if (!player.right) p += 8;
		}
		spr[0] = spr[4] = player.py - 9; spr[1] = spr[5] = player.px - 8; spr[2] = p; spr[6] = p + 4; spr[3] = PINK; spr[7] = WHITE;
	} else spr[0] = spr[4] = 193;
}
static u8 quick[4], quick_n;                         /* which bubbles have the figures from 2 on */
void draw_quick(void)
{
	static u8 i, *s; static Bubble *b;
	draw_player();
	for (i = 0, s = spr + 8; i < quick_n; i++, s += 4) { b = bubbles + quick[i]; if (b->state == FLYING) { s[0] = b->py - 9; s[1] = b->px - 8; } else s[0] = 193; }
}

void draw_figures(void)
{
	static u8 i, n, p, c, m, x, y, k, *s, *e; static const u8 *q; static Foe *f;
	static u8 eyes[FOES * 3], *z; static const u8 colours[] = { LILAC, GOLD, LILAC, CYAN, 3 };
	draw_player();
	s = spr + 8; quick_n = 0;
	for (i = 0, q = (const u8 *)bubbles; i < BUBBLES; i++, q += sizeof(Bubble))
		if (*q == FLYING && quick_n < 4) { quick[quick_n++] = i; *s++ = q[2] - 9; *s++ = q[1] - 8; *s++ = S_BUBBLE; *s++ = bubble_colour; }
	for (i = 0; i < 2; i++) if (bolts[i].on) { *s++ = bolts[i].py - 9; *s++ = bolts[i].px - 8; *s++ = S_BOLT; *s++ = (frame & 2) ? SUN : WHITE; }
	if (boss.on && giant_seen) {
		static const u8 parts[] = { GIANT_PARTS }; static u8 l, g, h;
		l = giant_pose & 1; g = giant_x; h = giant_y - 1;
		p = l ? S_GIANT0_L0 : S_GIANT0_R0;
		for (i = 0, q = parts; i < 5; i++) {
			n = *q++; if (l) n = 48 - n;
			*s++ = h + *q++; *s++ = g + n;
			*s++ = (giant_pose & 2) && (i == 2 || i == 3) ? (l ? S_GIANT1_L2 : S_GIANT1_R2) + ((i - 2) << 2) : p + (i << 2);
			*s++ = i == 4 ? (boss.hurt && (frame & 4) ? RED : SUN) : boss.hurt > 50 ? RED : WHITE;
		}
	}
	/* Those who live there take turns to be first; their eyes come last of
	   all, for where a line is full it is better that those are missing. */
	static u8 first; 
	if (++first >= FOES) first = 0;
	n = first; z = eyes;
	for (i = 0; i < FOES; i++) {
		if (++n >= FOES) n = 0;
		f = foes + n; e = (u8 *)f; m = *e++;
		if (!m) continue;
		x = *e++ - 8; y = *e++ - 9; k = *e++;
		c = m == ANGRY || *e ? RED : colours[k];
		if (k == CRAB) { if (m == TRAPPED) p = S_SMALL_CRAB; else p = (x & 8) ? S_CRAB_2 : S_CRAB_1; }
		else if (k >= JELLY) { if (m == TRAPPED || (m == THROWN && (e[1] & 4))) p = k == JELLY ? S_SMALL_JELLY : S_SMALL_PUFFER; else { p = k == JELLY ? S_JELLY_1 : S_PUFFER_1; if (k == JELLY ? frame & 16 : f->leaps) p += 8; } }
		else if (m == TRAPPED || k == SMALL) p = S_SMALL_URCHIN; else p = (x & 8) ? S_URCHIN_2 : S_URCHIN_1;
		if (m == THROWN && k < JELLY) { if (e[1] & 4) p = k == CRAB ? S_SMALL_CRAB : S_SMALL_URCHIN; }
		*s++ = y; *s++ = x; *s++ = p; *s++ = c;
		*z++ = y; *z++ = x; *z++ = p + 4;
	}
	for (i = 0, q = (const u8 *)fruits; i < FRUITS; i++, q += sizeof(Fruit)) if (*q) { *s++ = q[2] - 9; *s++ = q[1] - 8; p = q[3]; *s++ = fruit_skin[p]; *s++ = fruit_colour[p]; }
	for (i = 0, q = (const u8 *)marks; i < MARKS; i++, q += sizeof(Mark)) if (*q) {
		if (q[3] == M_BURST) { *s++ = q[2] - 9; *s++ = q[1] - 8; *s++ = *q > 5 ? S_BURST_1 : S_BURST_2; *s++ = bubble_colour; }
		else { *s++ = q[2] - 9 - ((u8)(45 - *q) >> 2); *s++ = q[1] - 8; *s++ = worth_skin[q[3]]; *s++ = WHITE; }
	}
	for (e = eyes; e != z && s < spr + 128; ) { *s++ = *e++; *s++ = *e++; *s++ = *e++; *s++ = WHITE; }
	*s = 208;
	i = (u8)(s - spr + 8) & 0xF8; spr_n = i > 128 || !i ? 128 : i;
}

void ears(void)
{
	u16 e = events;
	if (!e) return;
	if (e & E_JUMP) noise(N_JUMP); if (e & E_BOUNCE) noise(N_JUMP); if (e & E_BLOW) noise(N_BLOW); if (e & E_POP) noise(N_POP); if (e & E_TRAP) noise(N_TRAP);
	if (e & E_FRUIT) noise(N_FRUIT); if (e & E_CATCH) noise(N_CATCH); if (e & (E_ANGRY | E_SPIT)) noise(N_ANGRY); if (e & E_BOLT) noise(N_BOLT);
	if (e & E_HIT) noise(N_HIT); if (e & E_LIFE) noise(N_LIFE); if (e & E_HURT) noise(N_HURT);
}


/* ---- pages ---- */
static void black(void) { screen(0); fill(0, 0, 0x1800); fill(0x2000, 0xF1, 0x1800); }

/* Who made it: the picture is in place already. */
void maker(void)
{
	blank = 0; (void)VC; screen(1); play(T_CLEAR); wait_press(170);
}

/* The hundred are too many for one evening: every fifth cave has four letters. */
static const char some[] = "BCDFGHJKLMNPRSTV";
char word[5];
void word_of(u8 k)                                   /* of cave 5 * k + 1 */
{
	u16 h = (u16)k * 0x6B5D + 0x35A7; u8 i;
	h ^= h >> 7;
	for (i = 0; i < 4; i++) { word[i] = some[h & 15]; h >>= 4; }
	word[4] = 0;
}
u8 word_told;
void tell_word(void)                                 /* in the top row, until the game begins: nobody is in front of it there */
{
	u8 k, i;
	if (!cave_now || cave_now >= SHORT) return;
	for (k = 1, i = 5; i < cave_now; i += 5) k++;
	if (i != cave_now) return;
	word_of(k); fill(0, 0, 256); print(0, 9, "PASSWORD", 0x71); print(0, 19, word, 0xB1); word_told = 1;
}
static u8 ask(void)                                  /* the cave, or 255 */
{
	u8 at_ = 0, i, k; static u8 w[4]; static char s[2];
	black(); middle(3, "PASSWORD", 0xB1); middle(16, "STICK CHOOSES THE LETTERS", 0x71); middle(18, "LEFT BUTTON: GO", 0xF1); middle(20, "RIGHT BUTTON: BACK", 0xF1); screen(1);
	s[1] = 0; for (i = 0; i < 4; i++) w[i] = 0;
	for (;;) {
		for (i = 0; i < 4; i++) { s[0] = some[w[i]]; print(9, 10 + i * 3, s, i == at_ ? 0xB1 : 0xF1); s[0] = i == at_ ? '-' : ' '; print(10, 10 + i * 3, s, 0xB1); }
		while (!wait_press(1)) ;
		if (keys & 8 && at_) at_--; if (keys & 2 && at_ < 3) at_++;
		if (keys & 1) w[at_] = (w[at_] + 1) & 15; if (keys & 4) w[at_] = (w[at_] - 1) & 15;
		if (keys & 32) return 255;
		if (keys & 16) {
			for (k = 1; k < 20; k++) { word_of(k); for (i = 0; i < 4 && word[i] == some[w[i]]; i++); if (i == 4) return k * 5; }
			middle(13, "NO SUCH CAVE", 0x81);
		} else middle(13, "            ", 0xF1);
	}
}
u8 menu(void)                                        /* where to begin; 255 for the title again */
{
	static const char *const lines[] = { "100 CAVES", "PASSWORD", "SHORT GAME: 5 CAVES" };
	u8 on = 0, i; u16 idle;
	for (;;) {
		black(); middle(3, "AXO NEON", 0xB1); middle(17, "LEFT BUTTON JUMPS", 0x71); middle(19, "RIGHT BUTTON BLOWS BUBBLES", 0x71); middle(21, "* PAUSES", 0x71); screen(1);
		for (;;) {
			for (i = 0; i < 3; i++) middle(8 + i * 3, lines[i], i == on ? 0xB1 : 0xE1);
			for (idle = 0; !wait_press(1); ) if (++idle > 3000) return 255;
			if (keys & 1 && on) on--; if (keys & 4 && on < 2) on++;
			if (keys & 32) return 255;
			if (keys & 16) break;
		}
		if (!on) return 0;
		if (on == 2) return SHORT;
		i = ask(); if (i != 255) return i;
	}
}
u8 title(void)
{
	quiet(); picture(BANK_TITLE);
	middle(21, "BANANAI.GAMES", 0x71); middle(23, "PRESS A BUTTON", 0xB1);
	blank = 0; (void)VC; screen(1); play(T_TITLE);
	return wait_press(1000);
}
void won(void)
{
	quiet(); number(score); picture(BANK_END);
	middle(0, "THE SEA IS SAFE!", 0xB1); print(2, 9, "SCORE", 0xF1); print(2, 16, digits, 0xF1);
	middle(21, "THANK YOU FOR PLAYING", 0xF1); middle(22, "THE WHOLE GAME IS FREE AT", 0x71); middle(23, "BANANAI.GAMES", 0xB1);
	blank = 0; (void)VC; screen(1); play(T_TITLE); wait_press(120); wait_press(6000);
}

/* Without the module: one kilobyte, no variables of ours. */
void no_module(void)
{
	static const char *const lines[] = { "AXO NEON", "THIS GAME NEEDS THE", "SUPER GAME MODULE", "MADE BY OPCODE" };
	u8 i, k, n; const char *s; u16 a; const u8 *f;
	reg(0, 2); reg(2, 6); reg(3, 0xFF); reg(4, 3); reg(5, 0x36); reg(6, 7); reg(7, 1);
	bank(BANK_REST); at(0x1800); i = 0; for (k = 0; k < 3; k++) do { VD = i; } while (++i);
	fill(0, 0, 0x1800); fill(0x2000, 0xF1, 0x1800); at(0x1B00); VD = 208;
	for (i = 0; i < 4; i++) {
		s = lines[i]; n = 0; while (s[n]) n++;
		a = ((u16)(9 + i * 2) << 8) | (u8)((16 - (n >> 1)) << 3);
		for (; *s; s++, a += 8) { f = FONT + ((u16)letter(*s) << 3); at(a); for (k = 0; k < 8; k++) VD = f[k]; }
	}
	reg(1, 0xC2); for (;;);
}
