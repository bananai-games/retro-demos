/* The drive, asked directly: read these sectors, and give them to me here. */
#include "xbox.h"
#define P 0x1f0
static void wait(u8 mask, u8 is) { while ((in8(P+7) & (0x80 | mask)) != is); }
void disc_read(u32 at, u32 many, void *to) {
    u16 *w = to;
    while (many) {
        u32 n = many < 16 ? many : 16; u8 c[12] = { 0x28, 0, at >> 24, at >> 16, at >> 8, at, 0, 0, n, 0, 0, 0 };
        out8(P+6, 0xb0); for (int i = 0; i < 4; i++) in8(P+7);
        wait(0, 0); out8(P+1, 0); out8(P+4, 0); out8(P+5, 0x80); out8(P+7, 0xa0); wait(8, 8);
        for (int i = 0; i < 6; i++) __asm__ volatile("outw %0,%1" :: "a"(((u16 *)c)[i]), "Nd"((u16)P));
        for (u32 left = n*2048; left;) { for (;;) { u8 s = in8(P+7); if (s & 0x80) continue; if (s & 1) goto again; if (s & 8) break; } u32 k = in8(P+4) | in8(P+5) << 8; k = k > left ? left : k; u32 q = k/2; __asm__ volatile("cld; rep insw" : "+D"(w), "+c"(q) : "d"((u16)P) : "memory"); left -= k; }
        for (;;) { u8 s = in8(P+7); if (!(s & 0x88)) break; }
        many -= n; at += n; continue;
        again:;         /* the first order after it wakes is always refused */
    }
}
