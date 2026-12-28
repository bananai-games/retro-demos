/* What every scene uses. x goes right, y down, z ahead; a whole turn is 4096, one is 4096. */
#pragma once
#include <stdint.h>
#include <psxetc.h>
#include <psxapi.h>
#include <psxgpu.h>
#include <psxgte.h>
#include <inline_c.h>
#include "data.h"
#include "song.h"

enum { LIT = 0, PLAIN = 1, MIRROR = 2, ADD = 4, HALF = 8, TINT = 16, BOTH = 32, SKIN = 64, INKED = 128 };      /* how a solid is painted */
enum { TOP, MAIN, LOW, BACK };                                                       /* drawn from the last to the first */
enum { PINK, BLUE, GOLD, PLUM, URCHIN, CRAB, PUFFER, JELLY, HERMIT, CUTTLE, OCTOPUS, STAR, HUNTER, BOSS, KINGCRAB, KRAKEN, MORAY, ARM, EEL, CAST };
enum { T_FLOOR, T_WATER, T_ROCK, T_SLIDE, T_GLOW, T_STAR, T_SUN, T_MIRROR, T_CLOUD, T_WORDS, T_PLAIN };
typedef struct { uint16_t page, clut; uint8_t u, v, w, h; } Tex;
typedef struct { uint16_t nv, nq, nt, r; SVECTOR v[1]; } Model;
typedef struct { int32_t p[3]; int16_t m[9], pad; } Row;
typedef struct { int16_t left, right, swing, legs, gills, tail; } Pose;

/* the kit's own three forget to say that they use t0 and t1 */
#define SET3(m, a, b, c, d, e) __asm__ volatile("lw $t0, 0(%0); lw $t1, 4(%0); nop; ctc2 $t0, $" #a "; ctc2 $t1, $" #b "; lw $t0, 8(%0); lw $t1, 12(%0); lhu $t2, 16(%0); ctc2 $t0, $" #c "; ctc2 $t1, $" #d "; ctc2 $t2, $" #e : : "r"(m) : "$t0", "$t1", "$t2", "memory")
#undef gte_SetRotMatrix
#undef gte_SetLightMatrix
#undef gte_SetColorMatrix
#define gte_SetRotMatrix(m) SET3(m, 0, 1, 2, 3, 4)
#define gte_SetLightMatrix(m) SET3(m, 8, 9, 10, 11, 12)
#define gte_SetColorMatrix(m) SET3(m, 16, 17, 18, 19, 20)
#define SIN(a) (((const int16_t *)sines)[(a) & 4095])
#define COS(a) SIN((a) + 1024)
#define RGB(r, g, b) ((uint32_t)(r) | (uint32_t)(g) << 8 | (uint32_t)(b) << 16)
#define UNIT 4096
static inline int clamp(int a, int lo, int hi) { return a < lo ? lo : a > hi ? hi : a; }
static inline int ease(int t, int a, int b) { t = clamp((t - a) * 4096 / (b - a), 0, 4096); return (t * t >> 12) * (12288 - 2 * t) >> 12; }     /* 0 to 4096, gently */
static inline int mix(int a, int b, int k) { return a + ((b - a) * k >> 12); }

extern const Tex tex[];
extern volatile uint32_t now, song_at;
extern int H, cx, cy, pace, near, far, zshift;
extern int32_t eye[3];
extern MATRIX view;
extern int sx, sy, sz;                 /* the size of the next solids, along their own axes */
extern uint32_t tint, ink; extern int skin;     /* a figure's dark line, and which sheet it wears */
extern void (*bend)(SVECTOR *v);       /* what moves the corners of the next figure, one by one */
extern SVECTOR gv[]; extern CVECTOR gc[]; extern uint32_t pxy[], pz[], pc[];

void engine(void); void begin(void); void finish(void); void backdrop(uint32_t rgb); uint32_t chance(void);
void layer(int which);
void fog(int from, int to, uint32_t rgb);
void light(int i, int x, int y, int z, uint32_t rgb); void ambient(uint32_t rgb);
void turn(MATRIX *m, int ax, int ay, int az); void times(MATRIX *o, const MATRIX *a, const MATRIX *b); void place(MATRIX *m, int x, int y, int z);
void look(int x, int y, int z, int tx, int ty, int tz, int roll); void look_up(const int32_t *e, const int32_t *t, const int32_t *up);
int root(uint32_t v); void unit(int32_t *v);
void solid(const uint32_t *md, const MATRIX *w, int how);
void part(const uint32_t *md, const MATRIX *w, int x, int y, int z, const MATRIX *r, int how, int left);
void axolotl(int kind, const MATRIX *w, const Pose *p, int how); void figure(int kind, const MATRIX *w, int k);      /* an animal; k, 0 to 4096: from its first pose to its second */
void joint(int kind, const MATRIX *w, int x, int y, int z, const MATRIX *r);      /* one held by another */
void net(const int32_t *o, int n); void cells(int w, int h, int t, int how, int away);      /* gv and gc, seen; then as quads */
void eyes(const int32_t *o); int sprite(int x, int y, int z, int size, int t, uint32_t rgb, int blend);     /* blend: 0 plain, 1 half, 2 added, 3 taken away */
void flat(int x, int y, int w, int h, int t, uint32_t rgb, int blend, int depth);
void band(int y0, int y1, uint32_t a, uint32_t b, int blend, int depth); void corner4(const int16_t *xy, const uint32_t *rgb, int blend, int depth);
void again(int x, int y, int w, int h, int u, int v, int uw, int vh, uint32_t rgb, int blend, int depth, int other);     /* a piece of a picture already drawn */
void card(int u, int w);
void words(int line, int x, int y, int t, int gone);
uint32_t shade(uint32_t rgb, int k);
void sound(void); void load(int at, const uint32_t *d, int bytes);
extern const Row *const cave, *const track;
