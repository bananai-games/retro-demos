/* Axo Neon, the rules alone: no picture, no sound, no console. A platform calls
   game_start and then game_tick sixty times a second, and draws what is here.

   Lengths are in 64ths of a pixel; a tile is 8 pixels, a figure 16 by 16 and
   placed by its middle. `px`, `py` are the same in whole pixels. */
#ifndef GAME_H
#define GAME_H
#if defined(__SDCC)
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef signed int s16; typedef unsigned long u32;
#define FAST static             /* a fixed place is quicker to reach than the stack */
#else
#define FAST
#include <stdint.h>
typedef uint8_t u8; typedef int8_t s8; typedef uint16_t u16; typedef int16_t s16; typedef uint32_t u32;
#endif

#ifndef PLAYERS
#define PLAYERS 1               /* a console for two together says -DPLAYERS=2: one score, each their own lives */
#endif

#define WIDE 32
#define HIGH 24                 /* row 0 is for the score, row 1 the roof, row 23 the floor */
#define PX(n) ((s16)(n) * 64)

enum { LEFT = 1, RIGHT = 2, JUMP = 4, BLOW = 8 };

enum { FOES = 6, BUBBLES = 10, FRUITS = 8, MARKS = 4 };

/* What a tick did, for the ears. */
enum {
	E_JUMP = 1, E_BLOW = 2, E_TRAP = 4, E_POP = 8, E_CATCH = 16, E_FRUIT = 32, E_HURT = 64, E_BOUNCE = 128,
	E_BOLT = 256, E_HIT = 512, E_CLEAR = 1024, E_ANGRY = 2048, E_LIFE = 4096, E_BEATEN = 8192, E_SPIT = 16384
};

typedef struct {
	s16 x, y, vx, vy;
	u8 px, py, right, grounded;
	u8 hurt, safe, blowing, wait, walking;
} Player;

enum { GONE, CALM, ANGRY, TRAPPED, THROWN };
enum { URCHIN, CRAB, SMALL, JELLY, PUFFER };     /* SMALL: an urchin half the size, spat by the giant. The jelly swims
                                   slantwise, the puffer does nothing but hop */
typedef struct {
	u8 mood, px, py, kind, charge, ticks;  /* what is drawn, first and in this order */
	s16 x, y, vx, vy;
	u8 right, grounded, leaps, wait, fruit;
} Foe;

enum { NONE, FLYING, FLOATING };
enum { AIR, SPARK };
typedef struct {
	u8 state, px, py, kind;
	s16 x, y, vx, vy;
	u8 flight;
	u8 foe;                     /* who is in it, or NOBODY */
	u8 burst, chain;            /* bursts in `burst`-1 ticks, as part of that chain */
	u16 age;
} Bubble;
#define NOBODY 255

typedef struct { u8 on, px, py, kind, age, grounded; s16 x, y, vy; } Fruit; /* kinds 0 to 4, 5 the treat */
typedef struct { u8 ticks, px, py, kind; } Mark;    /* what it was worth, shown for a moment; or a burst */
enum { M_BURST = 16 };
typedef struct { s16 x; u8 px, py, on, right; } Bolt;

enum { ROAM, BEATEN, AWAY };
typedef struct {
	s16 x, y, vx, vy;
	u8 px, py, on, doing, right, hits, hurt, mouth;
	u16 wait;
} Boss;
#define BOSS_W 30               /* half its width and height, in pixels */
#define BOSS_H 26

enum { READY, PLAY, CLEARED, OVER, WON };

typedef struct { u8 x, y, kind; } Place;            /* in tiles: the feet stand on row y+1 */
typedef struct {
	u8 rock[HIGH][4];           /* a bit a tile */
	u8 start_x, start_y, treat_x, treat_y;
	u8 gather;                  /* the column bubbles meet at, under the roof */
	u8 look, sparks, boss;      /* sparks: every so many pairs of ticks, 0 never; boss: how hard, from 1 */
	Place foes[FOES];           /* kind 255: nobody */
} Cave;
/* The hundred, and after them the five of the short game. */
enum { SHORT = 100, CAVES = 105 };
#define LEVEL(c) ((u8)((c) < SHORT ? (c) + 1 : (c) - SHORT + 1))    /* as it is called */
extern Cave here;               /* the one being played */
extern void cave_read(u8 n, Cave *to);  /* the console's: wherever it keeps them */

extern u8 map[HIGH * WIDE];     /* 1 a ledge, 3 a wall */
extern Player player;
extern Foe foes[FOES];
extern Bubble bubbles[BUBBLES];
extern u8 stirred[BUBBLES];     /* set when one has moved, come or gone: for whoever draws it to clear */
extern Fruit fruits[FRUITS];
extern Mark marks[MARKS];
extern Bolt bolts[2];
extern Boss boss;
extern u8 cave_now, lives, phase;
extern u32 score, best;         /* in tens, 99999 at most */
extern u16 events, clock_, phase_left;
extern u16 seed;

void game_start(u8 cave, u8 fresh);     /* fresh: with no points and all lives */
#if PLAYERS > 1
extern Player both[PLAYERS];
extern u8 left[PLAYERS];        /* lives; 0 is not playing */
extern u8 team;                 /* who begins, a bit each: before game_start */
#define TEAM_LIVES (left[0] + left[1])
void game_tick(u8 input, u8 second);
#else
#define TEAM_LIVES lives
void game_tick(u8 input);
#endif
u8 rnd(void);
#endif
