/* What every scene shares. Slots 0 and 1 are the code (32 KB), slot 2 one bank
   of data; the turning scene alone puts data in slot 1 too, so what runs then
   lives under 0x4000 (the order of linking sees to it). */
typedef unsigned char u8; typedef unsigned int u16; typedef signed char i8;
__sfr __at 0xBE VD; __sfr __at 0xBF VC; __sfr __at 0x7E VLINE; __sfr __at 0x7F PSG;
__sfr __at 0xF0 FMA; __sfr __at 0xF1 FMD; __sfr __at 0xF2 FMC; __sfr __at 0x3E IOC;
#define SLOT1 (*(volatile u8 *)0xFFFE)
#define SLOT2 (*(volatile u8 *)0xFFFF)
#define bank(n) (SLOT2 = (n))
#include "data.h"
extern volatile u16 clock;              /* television frames since the song began */
extern u16 flips;                       /* pictures shown */
extern void (*hook)(void);              /* a scene's own work at the start of the blank */
extern void (*volatile line)(void);     /* and at a line */
extern u8 fm;
extern u16 start, end;
extern u8 __at 0xC000 hs[256]; extern u8 __at 0xC100 col[400]; extern u8 __at 0xC300 saty[64]; extern u8 __at 0xC340 satx[128];
extern const u8 *r_hs, *r_col;
void reg(u8 r, u8 v);
void at(u16 a);                         /* from the main program */
void at_in(u16 a);                      /* from a hook */
void put(const u8 *p, u16 n);           /* any time */
void put_blank(const u8 *p, u8 n);      /* in the blank only: n bytes, 0 is 256 */
void zero(u16 n);
void load(u16 to, u8 b, const u8 *p, u16 n);
void names(u16 to, u8 b, const u8 *p, u16 cells, u8 add_hi, u8 add_lo);
void vsync(void);
void sat_up(void);                      /* in the blank */
void quiet(void);                       /* no hook, no lines, screen off, sprites away */
void show(u8 flags);                    /* screen on; 2 for tall sprites */
void lines_on(void); void lines_off(void);
void colours(const u8 *bg, const u8 *fg); void fade(u8 level); void fade_up(void); /* level 0 black, 3 full; from a hook or before one */
extern u8 fg_[32];
void figure(const u8 *m, int x, u8 y);   /* added at sn */
void dim_lines(const u8 *p, u8 level); extern u8 *h_to; extern u8 h_n, h_v; void hs_fill(void); void sat_some(void);
extern u8 sn;
void text(u16 to, const char *s, u16 first, u8 hi);
void raster2(void); void raster1(void); void raster_road(void); void raster8(void);
extern u8 rd_first, rd_pos; extern const u8 *rd_z; extern const u8 *rd_sky; extern const u8 *rd_cv; extern u8 rd_far; extern u8 __at 0xC3C0 rd_set[32];
u16 rnd(void);
#define LEFT ((u16)(end - clock))
#define SIN(a) (sine[(u8)(a)])
