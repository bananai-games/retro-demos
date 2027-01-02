/* What is seen: a cave and its words in tiles, whoever moves in figures. */
#include "nes.h"

u8 frame, pressed[2], late; static u8 was_held[2], beam_was;

/* ---- the beam ---- */
void wait_frame(void) { late += (u8)(beam - beam_was) != 0; while (beam == beam_was); beam_was = beam; }
void turn(void)
{
	u8 i;
	wait_frame(); frame++; pad_read();
#ifndef FILM
	seed += frame & 1;                  /* nobody presses twice at the same moment */
#endif
	for (i = 0; i < 2; i++) { pressed[i] = pads[i] & ~was_held[i]; was_held[i] = pads[i]; }
}
void no_figures(void) { u8 i = 0; do { oam[i] = 0xFF; } while (++i); }
void off(void) { mask = 0; no_figures(); wait_frame(); wait_frame(); CTRL = 0x20; queue_n = 0; }   /* the interrupt is quiet too */
static void at(u16 a) { (void)*(volatile u8 *)0x2002; PPU_A = (u8)(a >> 8); PPU_A = (u8)a; }
void on(void) { palette_due = 1; CTRL = 0xA0; beam_was = beam; wait_frame(); mask = 0x1E; wait_frame(); }

/* ---- words ---- */
static u16 row_at(u8 r) { return 0x2000 + ((u16)r << 5); }
/* With the picture off, at a row of the whole screen; the queue does it later with the picture on. */
static u8 put_at;
static void ask(u16 a, u8 n) { u8 *q = queue + put_at; q[0] = (u8)(a >> 8); q[1] = (u8)a; q[2] = n; put_at += 3; }
static u8 length(const char *s) { u8 n = 0; while (s[n]) n++; return n; }
void text(u8 row, u8 col, const char *s)
{
	u8 n = length(s);
	while (queue_n && mask);
	put_at = 0; ask(row_at(row) + col, n); while (*s) queue[put_at++] = *s++ - 32; queue[put_at] = 0; queue_n = put_at;
	if (!mask) { at(row_at(row) + col); for (put_at = 3; n; n--) PPU_D = queue[put_at++]; queue_n = 0; }
}
void middle(u8 row, const char *s) { text(row, 16 - (length(s) >> 1), s); }

void picture(const u8 *nt, u8 chr, const u8 *pal)
{
	u8 i;
	off(); bank_a(4); at(0x2000); load(nt, 4); bank_a(1);
	chr_rock = chr; chr_plant = chr + 2; for (i = 0; i < 32; i++) palette[i] = pal[i];
}
/* An empty page for words: pink above, white, cyan below. */
void page(void)
{
	static const u8 pal[16] = { 0x0F, 2, 0x12, 0x30, 0x0F, 2, 0x12, 0x25, 0x0F, 2, 0x12, 0x2C, 0x0F, 2, 0x12, 0x30 }; u8 i, r;
	off(); chr_rock = CHR_ROCK00; chr_plant = CHR_PLANT00; for (i = 0; i < 32; i++) palette[i] = pal[i & 15];
	at(0x2000); for (r = 0; r < 30; r++) for (i = 0; i < 32; i++) PPU_D = 0;
	for (i = 0; i < 64; i++) PPU_D = i < 16 ? 0x55 : i < 40 ? 0 : 0xAA;
}

/* ---- a cave ---- */
static const u8 rock_tint[4][2] = { { 0x14, 0x35 }, { 0x1A, 0x39 }, { 0x17, 0x28 }, { 0x11, 0x31 } };
static const u8 far_tint[4] = { 0x02, 0x0B, 0x04, 0x07 };       /* the reef, the kelp, the temple, the vents */
static const u8 colours[32] = { 0x0F, 2, 0x14, 0x35, 0x0F, 2, 0x15, 0x35, 0x0F, 2, 0x1C, 0x3C, 0x0F, 2, 0x10, 0x30,
	0x0F, 0x0F, 0x25, 0x30, 0x0F, 0x0F, 0x2C, 0x30, 0x0F, 0x0F, 0x13, 0x30, 0x0F, 0x0F, 0x27, 0x30 };
static u8 far_, seen, giant_col, giant_row; static const u8 *field;     /* which backdrop; whether the giant is there, and at which tile */
#define DOWN 3                          /* the screen has three rows over the cave's, and three under */
static u8 row_tiles[32];
/* One row of the cave as it is without words: rock by which sides are open, and behind it the plants. */
static void row_of(u8 r)
{
	static u8 c, k; static const u8 *m, *f;
	/* From the row above and never with an index under nought: the compiler would read 256 further on. */
	m = map + ((u16)(r > 23 ? 22 : r ? r - 1 : 0) << 5); bank_a(4); f = field + ((u16)(u8)(r - 11) << 4);
	for (c = 0; c < 32; c++, m++) {
		if (!r) { row_tiles[c] = 0; continue; }
		if (m[WIDE]) {
			k = 0;
			if (r == 1 || (r < 24 && !*m)) k = 1;
			if (c < 31 && !m[WIDE + 1]) k |= 2;
			if (r < 23 && !m[2 * WIDE]) k |= 4;
			if (c && !m[WIDE - 1]) k |= 8;
			row_tiles[c] = ROCK + k;
		} else row_tiles[c] = here.boss ? 0 : r >= 11 ? f[c & 15] : r > 1 && r < 8 ? RAYS + ((r - 2) << 3) + (c & 7) : 0;
	}
	bank_a(1);
}
static const char *said[24]; static u8 due[24], due_n;
static u8 rock_chr;
/* Plants and light move with the water: 0, 2, 4 or 6. */
void sway(u8 k) { if (here.boss) return; chr_plant = CHR_PLANT0 + (far_ << 3) + k; chr_rock = rock_chr + k; }
/* ---- the giant ----
   It is made of tiles, behind rock and words. Less than a tile further it is another bank;
   at a tile further 12 by 11 tiles are written, all in one blank. */
static const u8 pose_of[2] = { CHR_GIANT0000, CHR_GIANT1000 };
static u8 giant_x, giant_y, giant_flash;
static void giant_place(void)
{
	giant_x = (boss.px - 40) & 0xFE; giant_y = (boss.py - 38) & 0xFE;
	giant_chr = pose_of[boss.mouth || (boss.doing == BEATEN && (boss.wait & 8))] + (boss.right ? 0 : 32) + ((giant_y & 6) << 2) + (giant_x & 6);
}
void giant(void)
{
	static u8 c, r;
	if (!seen || giant_due) return;
	if (!boss.on) { seen = 0; win_col = giant_col; win_row = giant_row; win_r = 0; win_d = 128; compose(); giant_due = 1; return; }
	c = boss.hurt > 60 && (frame & 4) ? 0x30 : 0x13;
	if (c != giant_flash && !queue_n) { giant_flash = palette[2] = c; palette_due = 1; }
	giant_place(); c = giant_x >> 3; r = giant_y >> 3;
	if (c == giant_col && r == giant_row) { chr_plant = giant_chr; return; }
	win_col = c < giant_col ? c : giant_col; win_row = r < giant_row ? r : giant_row; win_r = c - win_col; win_d = r - win_row;
	giant_col = c; giant_row = r; compose(); giant_due = 1;
}
/* What of the giant is seen in a row, where there is nothing else. */
static void behind(u8 r)
{
	static u8 c, n;
	r -= giant_row; if (!seen || r > 9) return;
	n = 128; while (r) { n += 11; r--; }
	for (c = 0; c < 11; c++, n++) if (!row_tiles[giant_col + c]) row_tiles[giant_col + c] = n;
}
void draw_cave(void)
{
	static u16 a; u8 r, c, k = here.look, t = 0;
	off();
	far_ = cave_now < 25 ? 0 : cave_now < 50 ? 1 : cave_now < 75 ? 2 : cave_now < SHORT ? 3 : (cave_now - SHORT) & 3; field = FIELD + ((u16)far_ << 8);
	while (k >= 5) { k -= 5; t++; }
	rock_chr = CHR_ROCK00 + (k << 3); chr_rock = rock_chr; sway(0);
	for (c = 0; c < 32; c++) palette[c] = colours[c];
	for (c = 1; c < 16; c += 4) palette[c] = far_tint[far_];
	c = here.boss ? 14 : 2; palette[c] = rock_tint[t][0]; palette[c + 1] = rock_tint[t][1]; seen = 0;
	if (here.boss) { palette[1] = 0x03; giant_flash = palette[2] = 0x13; palette[3] = 0x35; giant_place(); giant_col = giant_x >> 3; giant_row = giant_y >> 3; chr_plant = giant_chr; seen = 1; }
	at(0x2000); for (r = 0; r < 3; r++) for (c = 0; c < 32; c++) PPU_D = 0;
	for (r = 0, a = 0; r < 27; r++) {
		row_of(r);
		if (seen) { for (c = 0; c < 32; c++) cells[a++] = row_tiles[c]; behind(r); }
		for (c = 0; c < 32; c++) PPU_D = row_tiles[c];
	}
	for (c = 0; c < 64; c++) {          /* with a giant the rock around has the fourth colours; the ledges have the giant's, which comes down on them */
		k = c < 8 ? ((c & 7) < 2 ? 0x55 : (c & 7) > 5 ? 0xAA : 0xFF) : 0;
		if (seen && c >= 8) { t = c >> 3; k = t == 1 ? 0x0F : t == 6 ? 0xF0 : t == 7 ? 0xFF : 0; if (!(c & 7)) k |= 0x33; if ((c & 7) == 7) k |= 0xCC; }
		PPU_D = k;
	}
	for (r = 0; r < 24; r++) said[r] = 0;
	due_n = 0;
	text(2, 2, team & 1 ? "1P" : "  "); text(2, 8, "SCORE"); text(2, 19, "CAVE"); text(2, 28, team & 2 ? "2P" : "  ");
}
void over(u8 row, const char *s) { if (said[row] == s) return; said[row] = s; due[due_n++] = row; }
/* One row that changes, when nothing else is waiting. */
void lines(void)
{
	u8 r, n, i; const char *s;
	if (queue_n || !due_n || giant_due) return;
	r = due[0]; due_n--; for (i = 0; i < due_n; i++) due[i] = due[i + 1];
	row_of(r); s = said[r];
	if (s) { n = length(s); i = 16 - (n >> 1); while (*s) row_tiles[i++] = *s++ - 32; }
	if (here.boss) { u8 *d = cells + ((u16)r << 5); for (i = 0; i < 32; i++) *d++ = row_tiles[i]; behind(r); }
	put_at = 0; ask(row_at(r + DOWN) + 2, 28); for (i = 2; i < 30; i++) queue[put_at++] = row_tiles[i]; queue[put_at] = 0; queue_n = put_at;
}

/* ---- the score: only what has changed ---- */
static u32 shown_score; static u8 shown_left[2], shown_cave; char digits[7];
void forget(void) { shown_score = 0xFFFFFF; shown_left[0] = shown_left[1] = shown_cave = 255; }
void count(void)
{
	static const u16 tens[] = { 10000, 1000, 100, 10, 1 }; static u8 i, n; static u16 v; static u32 s;
	s = score; n = 0; if (s >= 50000) { s -= 50000; n = 5; } while (s >= 10000) { s -= 10000; n++; }        /* in tens: five figures and a nought */
	digits[0] = n + 16; v = (u16)s;
	for (i = 1; i < 5; i++) { n = 16; while (v >= tens[i]) { v -= tens[i]; n++; } digits[i] = n; }
	digits[5] = 16;
}
void status(void)
{
	static u8 i, v;
	if (queue_n) return;
	put_at = 0;
	if (score != shown_score) { shown_score = score; count(); ask(row_at(3) + 8, 6); for (i = 0; i < 6; i++) queue[put_at++] = digits[i]; }
	for (i = 0; i < 2; i++) if (left[i] != shown_left[i] && (team >> i) & 1) { shown_left[i] = left[i]; ask(row_at(3) + (i ? 28 : 2), 2); queue[put_at++] = '*' - 32; queue[put_at++] = 16 + left[i]; }
	if (cave_now != shown_cave) { shown_cave = cave_now; v = LEVEL(cave_now); ask(row_at(3) + 19, 3); i = 16; if (v > 99) { v -= 100; i++; } queue[put_at++] = i == 16 ? 0 : i; i = 16; while (v > 9) { v -= 10; i++; } queue[put_at++] = i; queue[put_at++] = 16 + v; }
	if (put_at) { queue[put_at] = 0; queue_n = put_at; }
}

/* ---- figures ----
   Eight to a line, and the ninth is not seen: the axolotls come first, and the
   others begin from another place at each picture, so that nobody is missing for long. */
static u8 begin;
#define PLAIN 0
#define FLIP 0x40
#define fig(x, y, n, a) (fig_x = (x), fig_y = (y), fig_n = (n), fig_a = (a), figure())   /* in start.s */
static const u8 fruit_skin[6] = { S_BANANA, S_CHERRY, S_GRAPES, S_ORANGE, S_PINE, S_GEM }, fruit_pal[6] = { 3, 0, 2, 3, 3, 1 };
static const u8 worth_skin[6] = { S_P500, S_P1000, S_P2000, S_P4000, S_P8000, S_P3000 };
static const u8 skin[5] = { S_URCHIN_1, S_CRAB_1, S_SMALL, S_JELLY_1, S_PUFFER_1 }, caught[5] = { S_CAUGHT_URCHIN, S_CAUGHT_CRAB, S_CAUGHT_URCHIN, S_CAUGHT_JELLY, S_CAUGHT_PUFFER }, foe_pal[5] = { 2, 3, 2, 1, 3 };
void draw(void)
{
	static u8 i, n, p, a, m; static Player *w; static Foe *f; static const Bubble *b; static const Fruit *u; static const Mark *k;
	hide(); fig_at = 0;
	for (i = 0, w = both; i < 2; i++, w++) {
		if (!left[i] || phase == OVER) continue;
		if (w->safe && !(w->safe & 4) && phase == PLAY) continue;
		a = i | (w->right ? 0 : FLIP);
		if (w->hurt) { p = S_AXO_HURT; a = i | (w->hurt & 8 ? FLIP : 0); }
		else if (w->blowing) p = S_AXO_BLOW; else if (!w->grounded) p = S_AXO_JUMP;
		else if (w->walking) p = w->px & 8 ? S_AXO_WALK1 : S_AXO_WALK2; else p = phase == CLEARED && (frame & 16) ? S_AXO_JUMP : S_AXO_STAND;
		fig(w->px, w->py, p, a);
	}
	begin += 40; if (begin < 16) begin += 16; fig_at = begin & 0xF8;
	for (i = 0, f = foes; i < FOES; i++, f++) {
		m = f->mood; if (!m || m == TRAPPED) continue;
		n = f->kind; p = skin[n]; a = foe_pal[n];
		if (m == ANGRY || f->charge) { if (frame & 8) a = 0; }
		if (m == THROWN) a |= frame & 4 ? 0x80 : 0;                     /* head over heels; done by halves, see below */
		if (n != SMALL && (n == JELLY ? frame & 16 : n == PUFFER ? f->leaps : f->px & 8)) p++;
		if (a & 0x80) { a &= 0x7F; p = caught[n]; }
		fig(f->px, f->py, p, a | (f->right ? 0 : FLIP));
	}
	for (i = 0, b = bubbles; i < BUBBLES; i++, b++) {
		if (!b->state) continue;
		if (b->foe != NOBODY) { f = foes + b->foe; n = f->kind; a = foe_pal[n]; if (b->age > 500 && (frame & 8)) a = 0; fig(b->px, b->py, caught[n], a); }
		else if (b->kind == SPARK) fig(b->px, b->py, S_LIT, frame & 8 ? 3 : 1); else fig(b->px, b->py, S_BUBBLE, 1);
	}
	if (seen && boss.on && (boss.doing != BEATEN || frame & 2)) {          /* its lamp, redder as it weakens */
		static const u8 lamps[2][2] = { LAMPS };
		n = boss.mouth != 0; a = lamps[n][0]; if (!boss.right) a = 79 - a;
		fig(giant_x + a, giant_y + lamps[n][1], S_LAMP, boss.hurt && (frame & 4) ? 0 : 3);
	}
	for (i = 0; i < 2; i++) if (bolts[i].on) fig(bolts[i].px, bolts[i].py, S_BOLT, 3);
	for (i = 0, u = fruits; i < FRUITS; i++, u++) if (u->on) fig(u->px, u->py, fruit_skin[u->kind], fruit_pal[u->kind]);
	for (i = 0, k = marks; i < MARKS; i++, k++) if (k->ticks) {
		if (k->kind == M_BURST) fig(k->px, k->py, k->ticks > 5 ? S_BURST_1 : S_BURST_2, 1);
		else fig(k->px, k->py - ((u8)(45 - k->ticks) >> 2), worth_skin[k->kind], 3);
	}
}

void ears(void)
{
	static u16 e; static u8 h;
	e = events; if (!e) return;
	h = (u8)e;
	if (h) {
		if (h & (E_JUMP | E_BOUNCE)) noise(N_JUMP); if (h & E_BLOW) noise(N_BLOW); if (h & E_POP) noise(N_POP); if (h & E_TRAP) noise(N_TRAP);
		if (h & E_FRUIT) noise(N_FRUIT); if (h & E_CATCH) noise(N_CATCH); if (h & E_HURT) noise(N_HURT);
	}
	h = e >> 8;
	if (h) {
		if (h & (E_ANGRY >> 8 | E_SPIT >> 8)) noise(N_ANGRY); if (h & E_BOLT >> 8) noise(N_BOLT); if (h & E_HIT >> 8) noise(N_HIT); if (h & E_LIFE >> 8) noise(N_LIFE);
	}
}
