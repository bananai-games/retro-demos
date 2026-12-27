/* A demo for the Master System (1986): six scenes, one song, one axolotl. */
#include "engine.h"
void sunset(void); void logo(void); void road(void); void plasma(void); void turning(void); void axolotl(void); void finale(void);
#define BAR(n) ((u16)(n) * 112)
const volatile u8 from_bar = 0;          /* the tests change it, to begin at a scene */
static void scene(void (*f)(void), u8 a, u8 b) { start = BAR(a); end = BAR(b); if (a >= from_bar) { quiet(); f(); } }
/* The Japanese console has a second sound chip: is it there? */
static void find_fm(void) {
	u8 i, ok = 0; IOC = 0xAF; for (i = 0; i < 8; i++) { FMC = i & 1; if ((FMC & 7) == (i & 1)) ok++; } fm = ok == 8; FMC = fm ? 3 : 0; IOC = 0xAB;
}
void main(void) {
	static const u8 r[11] = { 0x26, 0xA0, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0, 0, 0, 0 }; u8 i;
	for (i = 0; i < 11; i++) { VC = r[i]; VC = 0x80 | i; }
	find_fm(); at_in(0); zero(0x4000);
	for (;;) {
		PSG = 0x9F; PSG = 0xBF; PSG = 0xDF; PSG = 0xFF;
		__asm__("di"); (void)VC; clock = BAR(from_bar); if (clock) clock--; flips = 0; __asm__("ei");
		scene(sunset, 0, 16); scene(logo, 16, 28); scene(road, 28, 44); scene(plasma, 44, 52); scene(turning, 52, 60); scene(axolotl, 60, 72); scene(finale, 72, 90);
	}
}
