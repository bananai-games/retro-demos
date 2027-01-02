/* The rules of Axo Neon, after the ones of the game for the browser. Whole
   numbers of 16 bits and no division, for a processor of 1976 to keep up. */
#include "game.h"

enum {
	RUN = 88, LEAP = 147, GRAVITY = 4, FALL = 119,
	BLOWN = 176, FLIGHT = 19, BLOW_EVERY = 14, BUBBLE_LIFE = 1100, TRAP_TICKS = 660, FLOAT = 100,
	HURRY = 2700, HURT = 75, SAFE = 180, CLEAR_TICKS = 300, READY_TICKS = 110,
	WALL_L = 24, WALL_R = 232   /* where the middle of a figure stops */
};

u8 map[HIGH * WIDE];
Player player; Foe foes[FOES]; Bubble bubbles[BUBBLES]; Fruit fruits[FRUITS]; Mark marks[MARKS]; Bolt bolts[2]; Boss boss; u8 stirred[BUBBLES];
u8 cave_now, lives, phase;
u32 score, best, life_at; u16 events, clock_, phase_left, seed;
static u8 fruit_n, turn, chains, loose, hurried, rain, sparks_in, spark_side, next_mark, grown;
Cave here;
static const u16 worth[6] = { 50, 100, 200, 400, 800, 300 };

u8 rnd(void)
{
	seed ^= seed << 7; seed ^= seed >> 9; seed ^= seed << 8;
	return (u8)seed;
}

#define AWAY_(a, b) ((u8)((a) > (b) ? (a) - (b) : (b) - (a)))

#if PLAYERS > 1
/* Two at once. `player` and `lives` are then those of whoever's turn it is, or
   the one an enemy is after; what lasts is in `both` and `left`. */
Player both[PLAYERS]; u8 left[PLAYERS], team; static u8 who;
#define PLAYING(n) (left[n] && !both[n].hurt)
#endif

/* Nearer than `r` pixels: a circle with its corners cut. */
static u8 ax, ay;
static u8 near(u8 bx, u8 by, u8 r)
{
	FAST u8 dx, dy;
	dx = AWAY_(ax, bx);
	if (dx >= r) return 0;
	dy = AWAY_(ay, by);
	if (dy >= r) return 0;
	return (u8)(dx + dy) < (u8)(r + (r >> 1) - 1);
}

static void points(u16 tens)
{
	score += tens; if (score > 99999) score = 99999;
	if (score >= life_at && (!grown || cave_now < SHORT)) {
		grown = 1; life_at += 5000;
#if PLAYERS > 1
		{ u8 n; for (n = 0; n < PLAYERS; n++) if (left[n] && left[n] < 9) { left[n]++; events |= E_LIFE; } }
#else
		if (lives < 9) { lives++; events |= E_LIFE; }
#endif
	}
	if (score > best) best = score;
}

static void mark(u8 x, u8 y, u8 kind)
{
	Mark *m = marks + next_mark;
	next_mark = (next_mark + 1) & (MARKS - 1);
	m->px = x; m->py = y; m->kind = kind; m->ticks = kind == M_BURST ? 10 : 45;
}

/* ---- how a figure moves ------------------------------------------------- */

/* Row by row, without a multiplication. */
static u8 *const rows[HIGH] = {
#define R(n) map + (n) * WIDE
	R(0), R(1), R(2), R(3), R(4), R(5), R(6), R(7), R(8), R(9), R(10), R(11),
	R(12), R(13), R(14), R(15), R(16), R(17), R(18), R(19), R(20), R(21), R(22), R(23)
};

/* A step to the side from (x, y): the new x. `stopped` says if rock was there.
   What is inside rock already (it jumped up through it) is let through. */
static u8 stopped, hard;         /* hard: what stops it; a ledge one tile thick (1) stops only who walks there */
static s16 side(s16 x, s16 y, s16 vx)
{
	FAST s16 to; FAST u8 a, b, r, e; FAST const u8 *p;
	to = x + vx; stopped = 0;
	if (vx > 0) {
		if (to > PX(WALL_R)) { stopped = 1; return PX(WALL_R); }
		a = (u8)((u16)(x + PX(6)) >> 8) >> 1; b = (u8)((u16)(to + PX(6)) >> 8) >> 1;
	} else {
		if (to < PX(WALL_L)) { stopped = 1; return PX(WALL_L); }
		a = (u8)((u16)(x - PX(6)) >> 8) >> 1; b = (u8)((u16)(to - PX(6)) >> 8) >> 1;
	}
	if (a != b) {
		r = (u8)((u16)(y + PX(1)) >> 8) >> 1; e = (u8)((u16)(y + PX(7)) >> 8) >> 1;
		p = rows[r];
		if ((p[b] & hard) && !(p[a] & hard)) { stopped = 1; return x; }
		if (e != r) { p += WIDE; if ((p[b] & hard) && !(p[a] & hard)) { stopped = 1; return x; } }
	}
	return to;
}

/* A step down, or up through ledges. `vy` and the new y are left in these. */
static s16 f_y, f_vy;
static u8 fall(s16 x, u8 gravity, s16 most)
{
	FAST s16 feet; FAST u8 r, a, b; FAST const u8 *p;
	f_vy += gravity;
	if (f_vy > most) f_vy = most;
	feet = f_y + PX(8);
	f_y += f_vy;
	if (f_y > PX(183)) { f_y = PX(10); return 0; }        /* out through a hole, and in again from above */
	if (f_vy < 0) {
		if (f_y < PX(24)) { f_y = PX(24); f_vy = 0; }
		return 0;
	}
	r = (u8)((u16)(f_y + PX(8)) >> 8) >> 1;
	if ((s16)((u16)r << 9) < feet) return 0;
	a = (u8)((u16)(x - PX(5)) >> 8) >> 1; b = (u8)((u16)(x + PX(5)) >> 8) >> 1;
	p = rows[r];
	while (!(p[a] && !(p - WIDE)[a])) if (++a > b) return 0;
	f_y = (s16)((u16)r << 9) - PX(8); f_vy = 0;
	return 1;
}

/* ---- fruit ---------------------------------------------------------------- */

static void drop(u8 kind, u8 x, u8 y)
{
	u8 i; Fruit *f = fruits;
	for (i = 0; i < FRUITS; i++, f++) if (!f->on) {
		fruit_n++; f->on = 1; f->kind = kind; f->px = x; f->py = y; f->x = PX(x); f->y = PX(y); f->vy = 0; f->age = 0; f->grounded = 0;
		return;
	}
}

static void step_fruits(void)
{
	FAST u8 i; FAST Fruit *f;
	if (!fruit_n) return;
	for (i = 0, f = fruits; i < FRUITS; i++, f++) {
		if (!f->on || ((i ^ turn) & 1)) continue;
		if (f->age < 255) f->age++;
		if (!f->grounded) { f_y = f->y; f_vy = f->vy; f->grounded = fall(f->x, 4 * GRAVITY, 2 * FALL); f->y = f_y; f->vy = f_vy; f->py = (u8)(f_y >> 6); }
#if PLAYERS > 1
		if (f->age <= 4) continue;
		if (PLAYING(0)) { ax = both[0].px; ay = both[0].py; if (near(f->px, f->py, 13)) goto taken; }
		if (!PLAYING(1)) continue;
		ax = both[1].px; ay = both[1].py; if (!near(f->px, f->py, 13)) continue;
taken:	{
#else
		if (f->age > 4 && !player.hurt && near(f->px, f->py, 13)) {
#endif
			fruit_n--; f->on = 0; points(worth[f->kind]); mark(f->px, f->py, f->kind); events |= E_FRUIT;
		}
	}
}

/* ---- bubbles -------------------------------------------------------------- */

/* 1 for those that want a turn every tick: in the air, or about to burst. */
static u8 busy[BUBBLES];
/* Where those that float are, side by side; 0 across for the others, too far
   from anything to touch. */
static u8 near_x[BUBBLES], near_y[BUBBLES];

static void light(u8 i, u8 chain)
{
	Bubble *b = bubbles + i;
	if (!b->burst) { b->burst = 1; b->chain = chain; busy[i] = 1; }
}

static Bubble *new_bubble(u8 x, u8 y)
{
	FAST u8 i, k; FAST u16 oldest; Bubble *b; 
	k = NOBODY; oldest = 0;
	for (i = 0, b = bubbles; i < BUBBLES; i++, b++) {
		if (!b->state) { k = i; break; }
		if (b->state == FLOATING && b->foe == NOBODY && b->kind == AIR && !b->burst && b->age >= oldest) { oldest = b->age; k = i; }
	}
	if (k == NOBODY) return 0;
	b = bubbles + k;
	if (b->state) mark(b->px, b->py, M_BURST);      /* no room: the oldest makes some */
	busy[k] = 1; stirred[k] = 1; near_x[k] = 0;
	b->x = PX(x); b->y = PX(y); b->px = x; b->py = y; b->vx = b->vy = 0; b->kind = AIR; b->flight = 0; b->foe = NOBODY; b->burst = 0; b->age = 0;
	b->state = FLOATING;
	return b;
}

static void strike(Foe *e, u8 nth)
{
	e->mood = THROWN; e->ticks = 0; e->fruit = nth > 4 ? 4 : nth;
	e->vx = (rnd() & 1) ? 100 : -100; e->vy = -230;
	loose--;
}

/* The bubble whose turn it is: copied here, for a fixed place is quick to reach. */
static Bubble B;

/* It bursts: who was in it flies off, and its neighbours follow. */
static void burst(void)
{
	FAST u8 i, k;
	ax = B.px; ay = B.py;
	for (i = 0; i < BUBBLES; i++) {
		k = near_x[i];
		if (k && near(k, near_y[i], 18)) { Bubble *o = bubbles + i; if (o->state == FLOATING && !o->burst) { o->burst = 5; o->chain = B.chain; busy[i] = 1; } }
	}
	B.state = NONE;
	mark(ax, ay, M_BURST);
	if (B.foe != NOBODY) { strike(foes + B.foe, chains); chains++; events |= E_CATCH; }
	else if (B.kind == SPARK) {
		bolts[0].on = bolts[1].on = 1; bolts[0].px = bolts[1].px = ax; bolts[0].py = bolts[1].py = ay; bolts[1].right = 1; bolts[0].right = 0;
		events |= E_BOLT;
	} else { points(1); events |= E_POP; }
}

static void fly(void)
{
	FAST u8 n; Foe *e;
	B.x = side(B.x, B.y, B.vx); B.px = (u8)(B.x >> 6);
	if (stopped || !--B.flight) { B.state = FLOATING; B.vx = stopped ? 0 : B.vx > 0 ? 100 : -100; }
	if (turn & 1) return;
	ax = B.px; ay = B.py;
	for (n = 0, e = foes; n < FOES; n++, e++)
		if ((e->mood == CALM || e->mood == ANGRY) && near(e->px, e->py, 13)) {
			e->mood = TRAPPED; B.foe = n; B.state = FLOATING; B.vx = 0; B.age = 0; events |= E_TRAP;
			return;
		}
}

/* Four ticks of floating. */
static void drift(u8 i)
{
	FAST u8 j, n, dx, dy, x, y, xx; FAST s16 vx, vy; FAST const u8 *q; FAST Bubble *o; Foe *e;
	B.age += 4;
	if (B.foe != NOBODY) {
		if (B.age >= TRAP_TICKS) {
			e = foes + B.foe; e->mood = ANGRY; e->vx = e->vy = 0; e->grounded = 0; e->leaps = 1; B.state = NONE; mark(B.px, B.py, M_BURST); events |= E_ANGRY;
			return;
		}
	} else if (B.age >= BUBBLE_LIFE) { B.state = NONE; mark(B.px, B.py, M_BURST); return; }
	/* The current: up, and under the roof to where they meet. */
	vx = B.vx; vy = B.vy; x = B.px; y = B.py;
	if (y <= 30) {
		vy -= vy >> 1;
		n = here.gather;
		if ((u8)(x + 6) < n) vx += 24; else if (x > (u8)(n + 6)) vx -= 24;
	} else vy -= 30;
	vx -= vx >> 2; if (vx < 0) vx++;
	if (vy < -FLOAT) vy = -FLOAT;
	if (vy > FLOAT) vy = FLOAT;
	/* They make room for one another. */
	if (((turn >> 2) ^ (i >> 2)) & 1) {                 /* every other time, twice as much */
		q = near_x + i + 1; xx = x - 14;
		for (j = BUBBLES - 1 - i; j; j--) {
			if ((u8)(*q++ - xx) >= 29) continue;
			n = BUBBLES - j; o = bubbles + n;
			dx = near_x[n]; dx = AWAY_(x, dx);
			n = near_y[n]; dy = AWAY_(y, n); if (dy >= 15 || (u8)(dx + dy) >= 21) continue;
			if (dx >= dy) {
				if (x < o->px || (x == o->px && (i & 1))) { vx -= 80; o->vx += 80; } else { vx += 80; o->vx -= 80; }
			} else if (y < n) { vy -= 80; o->vy += 80; } else { vy += 80; o->vy -= 80; }
		}
	}
	if (vx) { B.x = side(B.x, B.y, vx); if (stopped) vx = 0; }
	B.y += vy;
	if (B.y < PX(25)) { B.y = PX(25); if (vy < 0) vy = 0; }
	if (B.y > PX(175)) B.y = PX(175);
	B.vx = vx; B.vy = vy;
	B.px = (u8)(B.x >> 6); B.py = (u8)(B.y >> 6);
	if (B.foe != NOBODY) { e = foes + B.foe; e->x = B.x; e->y = B.y; e->px = B.px; e->py = B.py; }
	if (boss.on && boss.doing == ROAM && !B.burst && AWAY_(B.px, boss.px) < BOSS_W + 14 && AWAY_(B.py, boss.py) < BOSS_H + 14) { B.burst = 1; B.chain = 0; }
}

/* The ones in the air move every tick, those that float every fourth. */
static void step_bubbles(void)
{
	FAST u8 i, lit, k; FAST Bubble *b;
	lit = 0; k = turn & 3;
	for (i = 0, b = bubbles; i < BUBBLES; i++, b++) {
		if (!busy[i] && (i & 3) != k) continue;
		if (!b->state) { busy[i] = 0; near_x[i] = 0; continue; }
		B = *b;
		if (B.burst) { lit = 1; if (!--B.burst) burst(); }
		else if (B.state == FLYING) fly();
		else if ((i & 3) == k) drift(i);
		busy[i] = B.state == FLYING || B.burst;
		if (B.state == FLOATING) { near_x[i] = B.px; near_y[i] = B.py; } else near_x[i] = 0;
		*b = B; stirred[i] = 1;
	}
	if (!lit) chains = 0;
}

static void spark(void)
{
	Bubble *b;
	if (!here.sparks) return;
	if (sparks_in) { if (!(turn & 1)) sparks_in--; return; }
	sparks_in = here.sparks;
	b = new_bubble(spark_side ? 32 : 224, 170);
	spark_side ^= 1;
	if (b) { b->kind = SPARK; b->age = 0; }
}

/* ---- the axolotl ----------------------------------------------------------- */

static void place(void)
{
	u8 x = here.start_x;
#if PLAYERS > 1
	if (team == 3) {        /* the first at the left and the second at the right, as near the wall as rock and enemies allow */
		u8 i, c, n; const u8 *p = rows[here.start_y]; const Place *w;
		x = who ? 26 : 4;
		for (i = 0; i < 9; i++) {
			c = who ? 26 - i : 4 + i;
			if (p[c] || p[c + 1] || !p[c + WIDE] || !p[c + WIDE + 1] || (p - WIDE)[c] || (p - WIDE)[c + 1]) continue;
			for (n = 0, w = here.foes; n < FOES; n++, w++) if (w->kind != 255 && AWAY_(w->x, c) < 6 && w->y + 5 > here.start_y) break;
			if (n == FOES) { x = c; break; }
		}
	}
#endif
	player.px = x * 8 + 8; player.py = here.start_y * 8; player.x = PX(player.px); player.y = PX(player.py);
	player.vx = player.vy = 0; player.right = player.px < 128; player.grounded = 1; player.hurt = 0; player.blowing = 0; player.wait = 0;
}

static void step_player(u8 input)
{
	Player *const p = &player; FAST Bubble *b; FAST u8 i, dx, dy, above, right; FAST const u8 *q;
	FAST s16 back;
	back = 0;
	if (p->hurt) {
		if (--p->hurt) return;
		lives--;
#if PLAYERS > 1
		if (!lives) { if (!left[who ^ 1]) { phase = OVER; phase_left = 0; } return; }
#else
		if (!lives) { phase = OVER; phase_left = 0; return; }
#endif
		place(); p->safe = SAFE;
		return;
	}
	if (p->safe) p->safe--;
	if (p->blowing) p->blowing--;
	if (p->wait) p->wait--;
	p->walking = 0; p->vx = 0;
	if (input & LEFT) { p->vx = -RUN; p->right = 0; p->walking = 1; }
	else if (input & RIGHT) { p->vx = RUN; p->right = 1; p->walking = 1; }
	if ((input & JUMP) && p->grounded) { p->vy = -LEAP; events |= E_JUMP; }
	if (p->vx) {
		p->x = side(p->x, p->y, p->vx);
		/* Just short of the top of a rock is as good as reaching it. */
		if (stopped && p->vy >= 0) {
			s16 x = side(p->x, p->y - PX(3), p->vx);
			if (!stopped) { p->x = x; p->y = (s16)(((u16)p->y >> 9) << 9); }
		}
	}
	f_y = p->y; f_vy = p->vy; p->grounded = fall(p->x, GRAVITY, FALL); p->y = f_y; p->vy = f_vy;
	p->px = (u8)(p->x >> 6); p->py = (u8)(p->y >> 6);
	if ((input & BLOW) && !p->wait) {
		b = new_bubble(p->px, p->py);
		if (b) {
			b->state = FLYING; b->flight = FLIGHT; b->vx = p->right ? BLOWN : -BLOWN; b->y = p->y;
			for (i = 0; i < 2; i++) b->x = side(b->x, b->y, p->right ? PX(4) : -PX(4));
			b->px = (u8)(b->x >> 6); events |= E_BLOW;
		}
		p->wait = BLOW_EVERY; p->blowing = 10;
	}
	/* The bubbles it touches. With jump held they carry it; without, they
	   burst under its feet and over its head. Behind it, its spines burst
	   them; in front of it they push back. */
	ax = p->px; ay = p->py;
	q = near_x;
	for (i = 0; i < BUBBLES; i++) {
		dx = *q++; if ((u8)(dx - (u8)(ax - 13)) >= 27) continue;
		right = dx > ax; dx = AWAY_(ax, dx);
		dy = near_y[i]; above = dy < ay; dy = AWAY_(ay, dy); if (dy >= 14 || (u8)(dx + dy) >= 20) continue;
		b = bubbles + i; if (b->burst) continue;
		if ((input & JUMP) && !above && dy > 5 && p->vy >= 0 && !p->grounded) { p->vy = -LEAP; b->vy += 60; events |= E_BOUNCE; continue; }
		if (b->foe != NOBODY || b->kind == SPARK
			|| (dx > 4 && dy < 10 && right != p->right)
			|| (!(input & JUMP) && ((p->vy < -10 && above && dy > 2) || (p->vy > 10 && !above && dy > 4)))) { light(i, 0); continue; }
		b->vx += right ? 20 : -20;
		if (dy < 11) back += right ? -24 : 24;
	}
	if (back) { p->x = side(p->x, p->y, back); p->px = (u8)(p->x >> 6); }
}

#if PLAYERS > 1
#define HIT(n) both[n].hurt
static void hurt(u8 n)
#else
#define HIT(n) player.hurt
static void hurt(void)
#endif
{
	u8 i; Foe *e = foes;
	HIT(n) = HURT; events |= E_HURT; clock_ = 0; hurried = 0;
	for (i = 0; i < FOES; i++, e++) if (e->mood == ANGRY) e->mood = CALM;
}

#if PLAYERS > 1
/* Whom the one at (x, y) is after: the nearer. */
static void prey(u8 x, u8 y)
{
	FAST u8 n, d;
	n = 0;
	if (!PLAYING(0)) n = 1;
	else if (PLAYING(1)) { d = (AWAY_(x, both[0].px) >> 1) + (AWAY_(y, both[0].py) >> 1); if ((u8)((AWAY_(x, both[1].px) >> 1) + (AWAY_(y, both[1].py) >> 1)) < d) n = 1; }
	player.px = both[n].px; player.py = both[n].py; player.hurt = !PLAYING(n);
}
#endif

/* ---- who lives there -------------------------------------------------------- */

/* A floor over (c, feet) that a jump reaches. */
static u8 ledge_over(u8 c, u8 feet)
{
	u8 n; const u8 *p = rows[feet] + c - 2 * WIDE;
	for (n = feet - 2; n + 5 >= feet && n > 3; n--, p -= WIDE) if (*p && !*(p - WIDE) && !*(p - 2 * WIDE)) return 1;
	return 0;
}

/* The one whose turn it is, as `B`. */
static Foe F;
static void think(s16 speed)
{
	FAST u8 feet, c, below, luck, keen, dx, dy, n, over, pa, pb; FAST const u8 *p;
	pa = player.px; pb = player.py; feet = (u8)(F.py + 12) >> 3; over = pb < F.py;
	dx = AWAY_(pa, F.px); dy = AWAY_(pb, F.py);
	if (F.wait & 1) goto walk;                       /* it does not think at every step */
	luck = rnd() >> 1; keen = F.kind == CRAB ? 2 : 1;
	if (!player.hurt) {
		if (luck < 2 * keen) F.right = player.px > F.px;
		if (F.wait < 2) {
			if (F.kind == CRAB && dy < 10 && dx >= 24 && dx < 112 && luck > 121) { F.right = player.px > F.px; F.vx = 0; F.charge = 70; return; }
			if (over && dy > 16 && luck > 50 && luck < 50 + 7 * keen && ledge_over(F.px >> 3, feet)) { F.vx = 0; F.vy = -2 * LEAP; F.leaps = 1; F.wait = 40; return; }
		}
	}
walk:
	F.vx = F.right ? speed : -speed;
	c = (u8)(F.right ? F.px + 9 : F.px - 9) >> 3;
	p = rows[feet] + c;
	if (!*p) {
		/* An edge: over it, down it, or back. */
		below = !over && dy > 12; luck = rnd();
		if (luck < (below ? 218 : 38)) return;
		for (n = 0; n < 5; n++) { p += F.right ? 1 : -1; c += F.right ? 1 : -1; if (c < 3 || c > 28) break; if (*p && !*(p - WIDE)) { if (luck < 190) { F.vy = -2 * 118; F.leaps = 1; F.vx = F.right ? 78 : -78; return; } break; } }
		F.right ^= 1; F.vx = -F.vx;
	}
}

/* The puffer, whenever it comes down. */
static void hop(s16 speed)
{
	FAST u8 luck;
	luck = rnd();
	if (!player.hurt && (luck & 7) < 3) F.right = player.px > F.px;
	F.vx = F.right ? speed : -speed; F.leaps = luck > 200 || (luck > 120 && player.py + 8 < F.py); F.vy = F.leaps ? -2 * LEAP : -2 * 84;
}

/* The jelly, straight on until there is rock. `leaps` is whether it goes down. */
static void swim(s16 v)
{
	FAST u8 r, c; FAST s16 to;
	v -= v >> 2;
	F.vx = F.right ? v : -v;
	hard = 3; F.x = side(F.x, F.y, F.vx); hard = 2; if (stopped) F.right ^= 1;
	F.px = (u8)(F.x >> 6); c = F.px >> 3;
	if (F.leaps) { to = F.y + v; r = (u8)((u8)(to >> 6) + 6) >> 3; if (to > PX(174) || (rows[r][c] && !rows[(u8)(F.py + 6) >> 3][c])) { F.leaps = 0; return; } }
	else { to = F.y - v; r = (u8)((u8)(to >> 6) - 6) >> 3; if (to < PX(24) || (rows[r][c] && !rows[(u8)(F.py - 6) >> 3][c])) { F.leaps = 1; return; } }
	F.y = to; F.py = (u8)(to >> 6);
}

static s16 pace;
static void step_foe(void)
{
	s16 v = pace;
	if (F.mood == TRAPPED) return;
	if (F.mood == THROWN) {
		F.vy += 16; if (F.vy > 2 * FALL) F.vy = 2 * FALL;
		F.x += F.vx; F.y += F.vy; F.ticks++;
		if (F.x < PX(WALL_L) || F.x > PX(WALL_R)) { F.vx = -F.vx; F.x += F.vx; F.x += F.vx; }
		if (F.y < PX(24)) F.y = PX(24);
		if (F.y > PX(176)) F.y = PX(176);
		F.px = (u8)(F.x >> 6); F.py = (u8)(F.y >> 6);
		if (F.ticks > 30 && (F.py >= 176 || !(rows[F.py >> 3][F.px >> 3] | rows[(u8)(F.py + 7) >> 3][F.px >> 3]))) { F.mood = GONE; drop(F.fruit, F.px, F.py); }
		return;
	}
	F.wait = F.wait > 1 ? F.wait - 2 : F.wait ^ 1;       /* the last bit says whether to think */
	if (F.kind == CRAB) v += v >> 2;
	if (F.mood == ANGRY) v += v >> 1;
	if (F.kind == JELLY) { swim(v); return; }
	if (F.charge) {
		F.charge--;
		F.vx = F.charge > 50 ? 0 : F.right ? v + v : -(v + v);
		if (!F.charge || !F.grounded) { F.charge = 0; F.wait = 100; }
	} else if (F.grounded) { if (F.kind == PUFFER) hop(v); else think(v); }
	if (F.vx) {
		hard = 3; F.x = side(F.x, F.y, F.vx); hard = 2;
		if (stopped) { F.right ^= 1; F.vx = -F.vx; F.charge = 0; }
	}
	f_y = F.y; f_vy = F.vy;
	if (f_vy < 0 && !F.leaps && rows[(u8)(F.py - 8) >> 3][F.px >> 3]) f_vy = 0;
	F.grounded = fall(F.x, 16, 2 * FALL);
	if (F.grounded) F.leaps = 0;
	F.y = f_y; F.vy = f_vy;
	F.px = (u8)(F.x >> 6); F.py = (u8)(F.y >> 6);
}

static void step_foes(void)
{
	FAST u8 i, r; FAST Foe *e;
	e = foes;
	for (i = 0; i < FOES; i++, e++) {
		if (!e->mood) continue;
		if ((i ^ turn) & 1) continue;
		if (e->mood != TRAPPED) {
#if PLAYERS > 1
			prey(e->px, e->py);
#endif
			F = *e; step_foe(); *e = F;
		}
		if (e->mood == CALM || e->mood == ANGRY) {
			if (loose == 1 && e->mood == CALM && !boss.on && clock_ > 120) { e->mood = ANGRY; }
			r = e->kind == SMALL ? 8 : 11;
#if PLAYERS > 1
			if (phase == PLAY) { u8 n; for (n = 0; n < PLAYERS; n++) if (PLAYING(n) && !both[n].safe) { ax = both[n].px; ay = both[n].py; if (near(e->px, e->py, r)) hurt(n); } }
#else
			if (phase == PLAY && !player.hurt && !player.safe) { ax = player.px; ay = player.py; if (near(e->px, e->py, r)) hurt(); }
#endif
		}
	}
}

static void new_foe(u8 kind, u8 x, u8 y, u8 right)
{
	u8 i; Foe *e = foes;
	for (i = 0; i < FOES; i++, e++) if (!e->mood) {
		e->mood = CALM; e->kind = kind; e->px = x; e->py = y; e->x = PX(x); e->y = PX(y); e->vx = e->vy = 0; e->right = right; e->grounded = 0; e->leaps = 0;
		e->wait = 60; e->charge = 0; e->ticks = 0; loose++;
		return;
	}
}

/* ---- the giant ----------------------------------------------------------------- */

static void hit_boss(void)
{
	if (boss.hurt || boss.doing != ROAM) return;
	boss.hurt = 90; boss.hits--; points(200); mark(boss.px, boss.py, 2); events |= E_HIT;
	if (!boss.hits) {
		u8 i; Foe *e = foes;
		boss.doing = BEATEN; boss.wait = 200; events |= E_BEATEN; points(2000); rain = 10;
		for (i = 0; i < FOES; i++, e++) if (e->mood == CALM || e->mood == ANGRY) strike(e, 1);
	}
}

static void step_boss(void)
{
	Boss *b = &boss; u8 i, n; s16 v;
	if (!b->on || (turn & 1)) return;
	if (b->hurt) b->hurt -= 2;
	if (b->doing == BEATEN) {
		b->wait--;
		if (!b->wait) { b->on = 0; loose = 0; }
		return;
	}
	if (b->mouth) b->mouth--;
	v = 38 + here.boss * 6 + (u8)(8 - b->hits) * 6;
	if (b->hurt > 60) v = 0;
	b->x += b->right ? v : -v;
	if (b->x > PX(WALL_R - 8 - 30 + 8)) b->right = 0;
	if (b->x < PX(WALL_L + 8 + 30 - 8)) b->right = 1;
	/* It sways towards whoever it hunts. */
#if PLAYERS > 1
	prey(b->px, b->py);
#endif
	if (b->py + 4 < player.py) { if (b->vy < 30) b->vy += 1; } else if (b->vy > -30) b->vy -= 1;
	b->y += b->vy;
	if (b->y < PX(60)) { b->y = PX(60); b->vy = 0; }
	if (b->y > PX(112)) { b->y = PX(112); b->vy = 0; }
	b->px = (u8)(b->x >> 6); b->py = (u8)(b->y >> 6);
	if (b->wait) b->wait--;
	else {
		for (i = 0, n = 0; i < FOES; i++) if (foes[i].mood) n++;
		if (n < 3) { b->mouth = 30; new_foe(SMALL, b->right ? b->px + 20 : b->px - 20, b->py + 6, b->right); events |= E_SPIT; }
		b->wait = 170 - here.boss * 20;
	}
#if PLAYERS > 1
	for (n = 0; n < PLAYERS; n++) { Player *p = both + n; if (PLAYING(n) && !p->safe && AWAY_(p->px, b->px) < BOSS_W && AWAY_(p->py, b->py) < BOSS_H && AWAY_(p->px, b->px) + AWAY_(p->py, b->py) < 44) hurt(n); }
#else
	if (!player.hurt && !player.safe && AWAY_(player.px, b->px) < BOSS_W && AWAY_(player.py, b->py) < BOSS_H
		&& AWAY_(player.px, b->px) + AWAY_(player.py, b->py) < 44) hurt();
#endif
}

static void step_bolts(void)
{
	u8 i, n; Bolt *b = bolts; Foe *e;
	for (i = 0; i < 2; i++, b++) {
		if (!b->on) continue;
		if (b->right) { if (b->px > 236) { b->on = 0; continue; } b->px += 4; } else { if (b->px < 20) { b->on = 0; continue; } b->px -= 4; }
		ax = b->px; ay = b->py;
		if ((turn ^ i) & 1) continue;
		for (n = 0, e = foes; n < FOES; n++, e++) if ((e->mood == CALM || e->mood == ANGRY) && near(e->px, e->py, 14)) { strike(e, 2); events |= E_CATCH; }
		if (boss.on && boss.doing == ROAM && AWAY_(ax, boss.px) < BOSS_W && AWAY_(ay, boss.py) < BOSS_H + 4) { hit_boss(); b->on = 0; }
	}
}

/* ---- the whole --------------------------------------------------------------------- */

void game_start(u8 number, u8 fresh)
{
	u8 i, r, c, b; u8 *m = map; const Place *w;
	hard = 2; if (!seed) seed = 0x5A31;
#if PLAYERS > 1
	if (fresh) for (i = 0; i < PLAYERS; i++) left[i] = (team >> i) & 1 ? 4 : 0;
#endif
	if (fresh) { score = 0; lives = 4; grown = 0; life_at = 5000; }
	cave_now = number; cave_read(number, &here);
	for (r = 0; r < HIGH; r++) for (c = 0; c < 4; c++) { b = here.rock[r][c]; for (i = 0; i < 8; i++) { *m++ = b >> 7; b <<= 1; } }
	/* Rock with rock over or under it is 3: a wall. */
	for (r = 1, m = map + WIDE; r < HIGH; r++) for (c = 0; c < WIDE; c++, m++) if (*m && (*(m - WIDE) || (r < HIGH - 1 && m[WIDE]))) *m = 3;
	for (i = 0; i < FOES; i++) foes[i].mood = GONE;
	for (i = 0; i < BUBBLES; i++) { bubbles[i].state = NONE; busy[i] = 0; near_x[i] = 0; stirred[i] = 1; }
	for (i = 0; i < FRUITS; i++) fruits[i].on = 0;
	fruit_n = 0;
	for (i = 0; i < MARKS; i++) marks[i].ticks = 0;
	bolts[0].on = bolts[1].on = 0; loose = 0; events = 0; clock_ = 0; hurried = 0; chains = 0; rain = 0; turn = 0; sparks_in = 40; spark_side = 0;
	for (i = 0, w = here.foes; i < FOES; i++, w++) if (w->kind != 255) new_foe(w->kind, w->x * 8 + 8, w->y * 8, w->x < 16);
	boss.on = here.boss; boss.doing = ROAM;
	if (boss.on) { boss.px = 180; boss.py = 72; boss.x = PX(180); boss.y = PX(72); boss.vy = 0; boss.right = 0; boss.hits = 8; boss.hurt = 0; boss.mouth = 0; boss.wait = 150; }
#if PLAYERS > 1
	for (who = 0; who < PLAYERS; who++) { place(); player.safe = 60; if (!left[who]) player.px = player.py = 0; both[who] = player; }
#else
	place(); player.safe = 60;
#endif
	pace = number < SHORT ? 44 + ((number * 3) >> 3) : 46 + (number - SHORT) * 4;
	phase = READY; phase_left = READY_TICKS;
}

#if PLAYERS > 1
void game_tick(u8 input, u8 second)
#else
void game_tick(u8 input)
#endif
{
	u8 i;
	events = 0; turn++;
	switch (phase) {
	case READY: if (!--phase_left) phase = PLAY; return;
	case OVER: case WON: phase_left++; return;
	case CLEARED:
		phase_left--;
		if (!phase_left) {
			if (cave_now == SHORT - 1 || cave_now == CAVES - 1) { phase = WON; points((u16)TEAM_LIVES * 1000); } else game_start(cave_now + 1, 0);
			return;
		}
		if (phase_left > 60 && !rain) { if (!fruit_n) { for (i = 0; i < FOES; i++) if (foes[i].mood) break; if (i == FOES) phase_left = 60; } }
	}
	if (phase == PLAY) { clock_++; if (clock_ == 400 && !boss.on) drop(5, here.treat_x * 8 + 8, here.treat_y * 8); spark(); }
#if PLAYERS > 1
	for (who = 0; who < PLAYERS; who++) {
		if (left[who]) { player = both[who]; lives = left[who]; step_player(input); both[who] = player; left[who] = lives; }
		input = second;
	}
#else
	step_player(input);
#endif
	if (phase == OVER) return;
	ax = player.px; ay = player.py;
	step_fruits();
	step_foes();
	step_bubbles();
	step_bolts();
	step_boss();
	{ Mark *m = marks; for (i = MARKS; i; i--, m++) if (m->ticks) m->ticks--; }
	if (rain && !(turn & 7)) { rain--; i = 40 + (rnd() % 176); drop(rnd() & 3, i, 30); }     /* in this order, whoever compiles */
	if (phase == PLAY) {
		if (!hurried && clock_ >= HURRY && !boss.on) { hurried = 1; events |= E_ANGRY; for (i = 0; i < FOES; i++) if (foes[i].mood == CALM) foes[i].mood = ANGRY; }
		if (!loose && !boss.on) { phase = CLEARED; phase_left = CLEAR_TICKS; if (here.boss) phase_left = 560; points(100); events |= E_CLEAR; }
	}
}
