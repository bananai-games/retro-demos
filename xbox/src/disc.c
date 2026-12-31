/* The drive, asked directly: read these sectors, and put them there by yourself. While it does, the demo goes on. */
#include "xbox.h"
#define P 0x1f0
#define DMA 0xff60
static u32 way[2] __attribute__((aligned(16))); static u32 at_, many_, to_; static int on;
static void order(void) {
    u8 c[12] = { 0x28, 0, at_ >> 24, at_ >> 16, at_ >> 8, at_, 0, 0, many_, 0, 0, 0 }; way[0] = to_; way[1] = 0x80000000 | (many_*2048 & 0xffff);
    out8(P+6, 0xb0); for (int i = 0; i < 4; i++) in8(P+7); while (in8(P+7) & 0x80);
    out8(DMA, 8); out8(DMA+2, 6); out32(DMA+4, (u32)way); out8(P+1, 1); out8(P+4, 0); out8(P+5, 0); out8(P+7, 0xa0); while ((in8(P+7) & 0x88) != 8);
    for (int i = 0; i < 6; i++) __asm__ volatile("outw %0,%1" :: "a"(((u16 *)c)[i]), "Nd"((u16)P));
    out8(DMA, 9); on = 1;
}
/* at most 31 sectors, to a place that does not cross 64 KB */
void disc_ask(u32 at, u32 many, void *to) { at_ = at; many_ = many; to_ = (u32)to; order(); }
int disc_done(void) {
    if (!on) return 1; u8 s = in8(P+7); if (s & 0x80) return 0;
    if (s & 1) { out8(DMA, 0); order(); return 0; }         /* the first order after it wakes is always refused */
    if ((in8(DMA+2) & 5) != 4) return 0; out8(DMA, 0); on = 0; return 1;
}
void disc_read(u32 at, u32 many, void *to) { u8 *w = to; while (!disc_done()); while (many) { u32 n = many < 16 ? many : 16; disc_ask(at, n, w); while (!disc_done()); at += n; many -= n; w += n*2048; } }
