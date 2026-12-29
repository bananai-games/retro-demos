/* The sound processor's 68000: it plays the notes that gen/song.py wrote, on the picture they belong to.
The first SH-2 leaves two numbers in its memory: the picture the song starts at, and the present one. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32; typedef short s16;
#define W(a) (*(volatile u16 *)(a))
#define SCSP 0x100000UL
typedef struct { u16 when; u8 voice, what; u16 pitch; u8 quiet, side; } Note;
typedef struct { u16 ctrl, at, loop, end, rise, fall, echo, spare; } Sound;
#define NOTES ((const Note *)0x4000)
#define SOUNDS ((const Sound *)0x3000)
#define EFFECT ((const u16 *)0x2000)		/* coefficients, distances, program */
void start(void) __attribute__((section(".first")));
static void wait(int n) { volatile int k; for (k = 0; k < n; k++) ; }
void start(void)
{
	const Note *n = NOTES; int i; u16 go;
	__asm__ volatile ("move.w #0x2700,%sr");
	W(SCSP + 0x400) = 0x020f; W(SCSP + 0x402) = 2 << 7 | 0x70000 >> 13;
	for (i = 0; i < 32; i++) { W(SCSP + i * 32) = 0; W(SCSP + i * 32 + 0x16) = 0; W(SCSP + i * 32 + 0x14) = 0; }
	W(SCSP) = 0x1000; W(SCSP + 0x16) = 6 << 5 | 0x1f; W(SCSP + 0x36) = 6 << 5 | 0x0f;		/* the echo, left and right */
	for (i = 0; i < 64; i++) W(SCSP + 0x700 + i * 2) = EFFECT[i];
	for (i = 0; i < 32; i++) W(SCSP + 0x780 + i * 2) = EFFECT[64 + i];
	for (i = 0; i < 512; i++) W(SCSP + 0x800 + i * 2) = EFFECT[96 + i];
	for (i = 0x70000; i < 0x80000; i += 2) W(i) = 0;
	while (!(go = W(0xffc))) ;
	for (;;)
	{
		s16 now = W(0xffe) - go; const Note *k; int any = 0;
		while (n->when != 0xffff && (s16)(now - n->when) > 3) n++;	/* what is long past is let go */
		for (k = n; k->when != 0xffff && (s16)(now - k->when) >= 0; k++) { W(SCSP + k->voice * 32) &= ~0x1800; any = 1; }
		if (!any) continue;
		W(SCSP) |= 0x1000; wait(30);
		for (; n->when != 0xffff && (s16)(now - n->when) >= 0; n++)
		{
			u32 v = SCSP + n->voice * 32; const Sound *s;
			if (n->what == 0xff) continue;
			s = SOUNDS + n->what; W(v + 2) = s->at; W(v + 4) = s->loop; W(v + 6) = s->end; W(v + 8) = s->rise; W(v + 10) = s->fall; W(v + 12) = n->quiet; W(v + 14) = 0; W(v + 16) = n->pitch; W(v + 18) = 0;
			W(v + 0x14) = s->echo; W(v + 0x16) = 7 << 13 | (n->side & 31) << 8 | (n->voice < 2 ? 6 << 5 | (n->voice ? 0x0f : 0x1f) : 0); W(v) = 0x800 | s->ctrl;
		}
		W(SCSP) |= 0x1000;
	}
}
