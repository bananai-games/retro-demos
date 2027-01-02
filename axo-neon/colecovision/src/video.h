/* The video chip, the cartridge's banks, the canvas. 0x8000 is always the last
   16 KB; 0xC000 one of the other seven, which hold only pictures and tunes. */
#include "../../core/game.h"
#include "../build/data.h"
__sfr __at 0xBE VD; __sfr __at 0xBF VC; __sfr __at 0xFF SND; __sfr __at 0x50 AY_R; __sfr __at 0x51 AY_V;
__sfr __at 0x80 PAD_KEYS; __sfr __at 0xC0 PAD_STICK; __sfr __at 0xFC PAD_1;
#define CANVAS ((u8 *)0x2000)           /* 6 KB: the dots of the whole screen, kept here because bubbles are drawn over them */
#define BANK_REST 6
#define BANK_TUNES 3
#define BANK_TITLE 4
#define BANK_END 5
extern volatile u8 blank;               /* frames since the last wait */
extern u8 slow;                         /* the beam is drawing already: the last picture took too long */
extern u8 spr[164], spr_n;              /* and how many bytes of it, by eights */
extern u8 *g_from; extern u16 g_n;
void bank(u8 n);
void reg(u8 r, u8 v);
void at(u16 a);
void copy(void);                        /* g_n bytes of g_from, at any time */
void load(u16 to, const u8 *p, u16 n);
void fill(u16 to, u8 v, u16 n);
void sprites_up(void);                  /* right after wait_frame: quickly as the beam goes back up, or `slow` */
void cells(u8 row, u8 col, u8 n);       /* n tiles of the canvas, from there to the right */
void block(u8 row, u8 col, u8 n, u8 high);   /* the same, row under row */
void ring(const u8 *shape, u8 *to, u8 more);     /* a bubble on the canvas; a second time takes it away. 16 rows and `more` */
void giant_rows(const u8 *from, u8 row, u8 col, u8 n); /* rows of 9 tiles */
