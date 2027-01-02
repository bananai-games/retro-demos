#ifndef NES_H
#define NES_H
#include "game.h"
#include "data.h"
#define CTRL (*(volatile u8 *)0x2000)
#define MASK (*(volatile u8 *)0x2001)
#define PPU_A (*(volatile u8 *)0x2006)
#define PPU_D (*(volatile u8 *)0x2007)
#define APU ((volatile u8 *)0x4000)
extern u8 oam[256], queue[128], palette[32];
extern volatile __zp u8 beam, queue_n, palette_due;
extern __zp u8 mask, chr_rock, chr_plant, bank_now, pads[2];
void bank_a(u8 n); void load(const u8 *from, u8 pages); void pad_read(void);

enum { P_A = 0x80, P_B = 0x40, P_SELECT = 0x20, P_START = 0x10, P_UP = 8, P_DOWN = 4, P_LEFT = 2, P_RIGHT = 1 };
enum { N_NONE, N_JUMP, N_BLOW, N_POP, N_TRAP, N_FRUIT, N_CATCH, N_ANGRY, N_BOLT, N_HIT, N_LIFE, N_HURT };
void play(u8 tune); void quiet(void); void noise(u8 n); void sound(void); void hold(u8 on);

extern u8 frame, pressed[2];
void wait_frame(void); void turn(void);
void off(void); void on(void);
void picture(const u8 *nt, u8 chr, const u8 *pal);
void text(u8 row, u8 col, const char *s); void middle(u8 row, const char *s);
extern __zp u8 fig_x, fig_y, fig_n, fig_a, fig_at; void figure(void); void hide(void);   /* start.s */
extern volatile __zp u8 giant_due; extern u8 giant_chr, win_row, win_col, win_r, win_d, cells[1024]; void compose(void);
void sway(u8 k); void giant(void); void forget(void); void page(void);
extern char digits[7]; void count(void);
void draw_cave(void); void over(u8 row, const char *s); void lines(void); void status(void);
void draw(void); void ears(void); void no_figures(void);
#endif
