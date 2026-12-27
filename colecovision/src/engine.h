/* What every scene shares. The cartridge is a MegaCart of 128 KB: 0x8000 is
   always the last 16 KB (this engine), 0xC000 one bank of seven. */
typedef unsigned char u8; typedef unsigned int u16;
__sfr __at 0xBE VD; __sfr __at 0xBF VC; __sfr __at 0xFF SND;
extern u8 work[128];                    /* at 0x7000, a scene's own */
extern u8 spr[132];
extern volatile u16 clock;              /* television frames since the start */
extern u8 *g_from; extern u16 g_n; extern u8 g_add;
extern u8 page;                         /* the hidden screen of names: 0 0x1800, 1 0x1C00 */
extern u16 base;
void music(void);
void bank(u8 n);
void reg(u8 r, u8 v);
void at(u16 a);
void poll(void);                        /* the music's turn, if the television has turned */
void vsync(void);
void flip(void);                        /* wait, show the hidden screen */
void flip_now(void);                    /* the same without waiting: for scenes slower than the beam */
void put(const u8 *p, u16 n);
void load(u16 to, const u8 *p, u16 n);  /* any length, the music goes on */
void fill(u8 v, u16 n);
void span(void);                        /* g_n (to 255) bytes of g_from, plus g_add */
void sprites_up(void);
void screen_off(void); void screen_on(void);
extern const u8 bubble_at[14][4];
void levels(const u8 *pat, const u8 *col); /* tile hi<<4|lo: two halves of a level each */
u16 rnd(void);
#define COLS(x) ((x) << 5)
/* The letters of the plain font, from a tile of a third on; and a line of them. */
void letters(u8 third, u8 first, u8 colour);
void text(u8 row, u8 col, const char *s, u8 first, u8 space);
void few(u8 third, const u8 *shapes, u8 n, u8 kind, u8 colour); /* some letters in the spare tiles: kind 0 the tunnel's, 1 the levels' */
u8 spare(u8 n); u8 spare2(u8 n);
void segs(const u8 *p, u8 row, u8 col, u8 add);
void axolotl(const u8 *where, u8 pose, u8 dy); /* in the vertical blank */
void ring(u8 y, u8 x, u8 colour);        /* twelve sprites round it */
u8 more_ram(void);                       /* the expansion module's 24 KB at 0x2000: 0 if it is not there */
extern u16 flips;
extern u8 ay;                            /* its three voices */
extern u16 start, end;                   /* the scene's, in frames */
#define SIN(a) ((signed char)sine[(u8)(a)])
#include "data.h"
