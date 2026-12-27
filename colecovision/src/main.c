/* A demo for the ColecoVision (1982): six scenes, one song, one axolotl. */
#include "engine.h"
void music_start(void);
void tunnel(void); void ball(void);
void sea(void); void solids(void); void city(void); void finale(void);
#define BAR(n) ((u16)(n) << 7)
#ifndef FROM
#define FROM 0
#endif
static void scene(void (*f)(void), u8 a, u8 b, u8 k) { start = BAR(a); end = BAR(b); if (start >= BAR(FROM)) { bank(k); f(); } }
void music_at(u8 bar);
/* No module in the slot: say so, and begin again. */
void again(void);                      /* from the reset, with one kilobyte */
static void alone(void) {
	u8 i; letters(1, 0, 0xF1); at(0x800 + 255 * 8); fill(0, 8); at(0x2800 + 255 * 8); fill(0x11, 8);
	at(0); fill(0, 0x7F8); at(0x1000); fill(0, 0x7F8); at(0x1800); fill(255, 768); at(0x1B00); VD = 208;
	base = 0x1800; page = 0; reg(2, 6); text(11, 4, "THE REST OF THE DEMO NEEDS", 0, 255); text(13, 5, "THE SUPER GAME MODULE", 0, 255); screen_on();
	i = 0; end = clock + 500; while (clock < end) vsync(); screen_off();
}
void main(void) {
	SND = 0x9F; SND = 0xBF; SND = 0xDF; SND = 0xFF;
	reg(0, 2); reg(1, 0x82); reg(2, 6); reg(3, 0xFF); reg(4, 3); reg(5, 0x36); reg(6, 7); reg(7, 1);
	load(0x3800, sprites, sizeof sprites);
	for (;;) {
		music_start(); if (FROM) { music_at(FROM); clock = BAR(FROM); if (FROM > 23) more_ram(); }
		(void)VC;
		scene(tunnel, 0, 12, 0); scene(ball, 12, 24, 2);
		if (
#ifndef BARE                                    /* -DBARE: as if the slot were empty */
			!ay && !more_ram()
#else
			1
#endif
			) { alone(); continue; }
		scene(sea, 24, 36, 3); scene(solids, 36, 48, 4);
#ifdef ALL
		scene(city, 48, 60, 5); scene(finale, 60, 80, 6);
		again();
#endif
	}
}
