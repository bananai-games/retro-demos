/* Axo Neon for the Mega Drive: six scenes on one song. Here is what they share;
   each scene has a file of its own, all compiled as one. */
#include "../build/data.h"
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32; typedef short s16; typedef long s32; typedef signed char s8;
#define DATA (*(volatile u16 *)0xc00000)
#define CTRL (*(volatile u16 *)0xc00004)
#define CTRL32 (*(volatile u32 *)0xc00004)
#define LINE (*(volatile u16 *)0xc00008 >> 8)
#define ROM(t, a) ((const t *)(a))
#define SIN(a) (ROM(s8, SINE)[(u8)(a)])
#define COS(a) SIN((a)+64)
volatile u16 beats, quiet = 0; void (*volatile hook)(void), (*volatile later)(void); const void *volatile sky; const u8 *volatile tune;
extern void hsky(void), hlist(void), hband(void), stop(void); extern void run(u32 code, const void *texture, void *to), wipe(void *end, u32 n);
static u32 arena[8500];                                    /* two pictures being drawn, or two lists of lines */
static u16 sat[320], pal[64], seed; static s16 hs[448], vs[40]; static volatile u16 ready;
volatile u16 late, scene, pictures;                        /* what measure.py reads */
static u16 rnd(void) { seed ^= seed << 7; seed ^= seed >> 9; seed ^= seed << 8; return seed; }
static void reg(u16 r, u16 v) { CTRL = 0x8000 | r << 8 | v; }
static u32 go_; 
static void dma(const void *from, u16 to, u16 bytes, u32 kind) {
    u32 s = (u32)from >> 1; u16 n = bytes >> 1; volatile u32 *go = &go_;
    reg(19, n & 255); reg(20, n >> 8); reg(21, s & 255); reg(22, s >> 8 & 255); reg(23, s >> 16 & 127);
    *go = kind | (u32)(to & 0x3fff) << 16 | to >> 14; CTRL = *go >> 16; CTRL = *go;      /* the last word from RAM, as the chip wants */
}
#define TO_VRAM 0x40000080UL
#define TO_CRAM 0xc0000080UL
#define TO_VSRAM 0x40000090UL
/* any length, wherever it is: the chip that copies stops at every 128 KB */
static void load(u32 from, u16 to, u32 bytes) {
    while (bytes) { u32 n = 0x20000-(from & 0x1ffff); if (n > bytes) n = bytes; if (n > 0x4000) n = 0x4000; dma((void *)from, to, n, TO_VRAM); from += n; to += n; bytes -= n; }
}
#define PICTURE(n) load(n##_T, n##_AT, n##_N)
static void at(u16 a) { CTRL32 = 0x40000000UL | (u32)(a & 0x3fff) << 16 | a >> 14; }
static void map(u32 from, u16 to, u16 w, u16 h, u16 times) {      /* a picture's cells into a plane 64 wide */
    for (u16 y = 0; y < h; y++, to += 128) { at(to); for (u16 k = 0; k < times; k++) { const u16 *s = ROM(u16, from)+y*w; for (u16 x = 0; x < w; x++) DATA = s[x]; } }
}
/* what was written before this line is really written: the interrupt is about to read it */
#define DONE __asm__ volatile("" : : : "memory");
static void idle(void) {}
/* In the dark: the picture off, the memory clean, the usual places. 0xc000 and 0xe000
   the planes, 0xd800 the figures, 0xdc00 the lines' shifts. */
static void dark(void) {
    static const u8 regs[19] = {0x04, 0x34, 0x30, 0, 0x07, 0x6c, 0, 0, 0, 0, 255, 0, 0x81, 0x37, 0, 2, 0x01, 0, 0};
    u16 b = beats; while (beats == b) ; quiet = 1; ready = 0; hook = later = idle;
    for (u16 i = 0; i < 19; i++) reg(i, regs[i]);
    at(0); for (u16 i = 0; i < 0x4000; i++) { DATA = 0; DATA = 0; }
    CTRL32 = 0x40000010; for (u16 i = 0; i < 40; i++) DATA = 0;
    CTRL32 = 0xc0000000UL; for (u16 i = 0; i < 64; i++) DATA = 0;
    for (u16 i = 0; i < 320; i++) sat[i] = 0;
    for (u16 i = 0; i < 448; i++) hs[i] = 0;
}
static void light(void (*lines)(void), const void *list, void (*h)(void)) { sky = list; *(void (**)(void))0xfffff2 = lines; hook = h; quiet = 0; }
static u16 *fig; static u16 figs;
#define PUT(X, Y, SIZE, TILE) { s16 X_ = (X)+128, Y_ = (Y)+128; if (X_ > 90 && X_ < 448 && Y_ > 90 && Y_ < 352 && figs < 80) { *fig++ = Y_; *fig++ = (SIZE) << 8 | ++figs; *fig++ = (TILE); *fig++ = X_; } }
#define FIGURES { fig = sat; figs = 0; }
#define ENDFIGURES { if (figs) fig[-3] &= 0xff00; else { sat[0] = 0; sat[1] = 0; } }
typedef struct { u32 half[2], mask; } Giant;
static void giant(s16 gx, s16 gy, u16 frame, u16 flip, u16 tile) {
    u32 m = ROM(Giant, GIANTS)[frame].mask; s16 yy = gy;
    for (u16 r = 0; r < 5; r++, yy += 32) for (u16 q = 0; q < 5; q++, m >>= 1) {
        u16 w = q < 4 ? 4 : 2, hh = r < 4 ? 4 : 2; s16 xx = flip ? gx+144-q*32-w*8 : gx+q*32;
        if (m & 1) PUT(xx, yy, (w-1) << 2 | (hh-1), (flip ? 0x800 : 0) | tile)
        tile += w*hh;
    }
}
static u16 from;                                           /* when this scene began */
#define SCENE(START, LEN) for (u16 t; (t = beats-from) < (LEN); )
/* the nine numbers of a turn: about the upright, a nod, a roll; 127 is one */
#define MUL(a, b) ((s32)(s16)(a)*(s16)(b))
extern void turn(const void *points, const s16 *matrix, s16 *out, u32 n);
static s16 mat[9], spun[160*3];
static void matrix(u8 a, u8 b, u8 c) {
    s16 sa = SIN(a), ca = COS(a), sb = SIN(b), cb = COS(b), sc = SIN(c), cc = COS(c), ab = MUL(sa, sb) >> 7, cb2 = MUL(ca, sb) >> 7, *m = mat;
    *m++ = (MUL(ca, cc)-MUL(ab, sc)) >> 7; *m++ = -MUL(cb, sc) >> 7; *m++ = (MUL(sa, cc)+MUL(cb2, sc)) >> 7; *m++ = (MUL(ca, sc)+MUL(ab, cc)) >> 7; *m++ = MUL(cb, cc) >> 7;
    *m++ = (MUL(sa, sc)-MUL(cb2, cc)) >> 7; *m++ = -MUL(sa, cb) >> 7; *m++ = sb; *m = MUL(ca, cb) >> 7;
}
#include "name.c"
#include "surf.c"
#include "whirl.c"
#include "solid.c"
#include "bubbles.c"
int main(void) {
    static void (*const play[6])(void) = {name, wave, whirl, solid, bubbles, end};
    hook = later = idle; quiet = 1; reg(0, 4); reg(1, 0x34); __asm__ volatile("move.w #0x2300,%sr");
    for (;;) {
        u16 first = FROM; seed = 1; from = beats; tune = ROM(u8, SONG+ROM(u32, SONGAT)[first]);
        for (scene = first; scene < 6; scene++) { play[scene](); from += ROM(u16, LENGTHS)[scene]; while ((s16)(beats-from) < 0) ; if (ONE) break; }
        dark(); tune = 0;
    }
}
