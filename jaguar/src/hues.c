/* A cartridge that only shows the 256 hues, to measure them. */
#define W(a) (*(volatile unsigned short *)(a))
#define L(a) (*(volatile unsigned long *)(a))
#define LIST 0x10000
static void object(unsigned long *p, unsigned long hi, unsigned long lo) { p[0] = hi; p[1] = lo; }
static void list(void) {
	unsigned long *p = (unsigned long *)LIST, pic = 0x100000;
	object(p, pic >> 3 << 11 | (LIST + 32) >> 11, (LIST + 32) >> 3 << 24 | 240UL << 14 | 26*2 << 3);
	object(p + 2, 80 >> 4, 16 | 4 << 12 | 1UL << 15 | 80UL << 18);
	object(p + 4, 0, 4);
}
void vblank(void) { list(); }
void start(void) {
	unsigned short *q = (unsigned short *)0x100000; int x, y;
	for (y = 0; y < 240; y++) for (x = 0; x < 320; x++) *q++ = x < 256 && y < 128 ? (y >> 3 << 4 | x >> 4) << 8 | 255 : x < 256 && y < 136 ? 0x8800 | x : 0;
	list(); W(0xF00020) = LIST & 0xffff; W(0xF00022) = LIST >> 16;
	W(0xF00038) = 123; W(0xF0003A) = 123; W(0xF0003C) = 1727; W(0xF00046) = 26; W(0xF00048) = 0xffff; W(0xF0004E) = 507;
	W(0xF00058) = 0; W(0xF0002A) = 0; W(0xF00028) = 0x6C1; W(0xF000E2) = 0; W(0xF000E0) = 0x1F01;
	__asm__("move #0x2000,%sr"); for (;;);
}
