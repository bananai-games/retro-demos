/* A picture is a list of figures: which strips, which drawing, where, how small. This places
   every strip of sixteen dots, and hands the video chip the whole table while it is dark. */
typedef unsigned char u8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
#define R16(a) (*(volatile u16 *)(a))
#define VADDR R16(0x3c0000)
#define VDATA R16(0x3c0002)
#define VSTEP R16(0x3c0004)
#define DONE __asm__ volatile("" ::: "memory")
#define TOP 382
typedef struct { u16 w, h; const u32 *map; } Pic;
typedef struct { u16 slot, pic; s16 x, y; u16 sx, sy; } Obj;
typedef struct { u16 to, n; const u16 *from; } Pal;
typedef struct { const u16 *sky; u16 objs, pals, fixes, pad; } Rec;
#include "../build/where.h"
#define pics ((const Pic *)PICS)
#define recs ((const Rec *const *)FRAMES)
const u16 *volatile grade; volatile u16 ready, ticks, late, worst; u16 shrink[TOP], high[TOP], left[TOP]; const Rec *now;
static void send(const u16 *p, u16 at, u16 n) {
    VADDR = at; n = n/2-1;
    __asm__ volatile("1: move.w (%0)+,(%2)\n nop\n move.w (%0)+,(%2)\n dbra %1,1b" : "+a"(p), "+d"(n) : "a"(0x3c0002) : "cc", "memory");
}
static void colours(const u16 *p, volatile u16 *to, u16 n) {      /* sixteen at a time */
    n = n/16-1;
    __asm__ volatile("1: movem.l (%0)+,%%d2-%%d7/%%a2-%%a3\n movem.l %%d2-%%d7/%%a2-%%a3,(%1)\n lea 32(%1),%1\n dbra %2,1b" : "+a"(p), "+a"(to), "+d"(n) : : "d2", "d3", "d4", "d5", "d6", "d7", "a2", "a3", "cc", "memory");
}
static const u16 *shade;
void vblank(void) {
    *(volatile u8 *)0x320000 = ticks == 0 ? 0x11 : 0x10; ticks++;
    if (ready) shade = now->sky;
    { u16 c = R16(0x3c0006) >> 7; grade = shade+(c >= 0x1f0 ? c-0x1f0 : c-0xe8)/2; }      /* first of all: the lines do not wait */
    if (ready) {
        const Rec *r = now; const Pal *p = (const Pal *)((const Obj *)(r+1)+r->objs); const u16 *f; u16 i;
        send(high, 0x8200, TOP); send(left, 0x8400, TOP); send(shrink, 0x8000, TOP);
        for (i = r->pals; i; i--, p++) colours(p->from, (volatile u16 *)(0x400000+p->to), p->n);
        for (f = (const u16 *)p, i = r->fixes; i; i--) { VADDR = *f++; VDATA = *f++; }
        ready = 0;
    }
}
static void place(const Rec *r) {
    const Obj *o = (const Obj *)(r+1); u16 n = r->objs; u32 *z = (u32 *)high; u16 i = TOP/2;
    while (i--) *z++ = 0;
    for (; n; n--, o++) {
        const Pic *p = &pics[o->pic]; s16 v = (o->sy >> 4)-1; u16 c = p->w, *a = shrink+o->slot, *b = high+o->slot, *d = left+o->slot, t, y; s32 x = (s32)o->x << 16, step = (u32)o->sx << 8; s16 e = o->x;
        if (v < 0) continue;
        t = ((u16)(p->h*(u16)(v+1))+255) >> 8; if (!t) t = 1;
        y = ((496-o->y) & 511) << 7 | t;
        while (c--) {
            s16 w = e; x += step; e = x >> 16; { s16 k = e-w-1; if (k >= 0 && w > -16 && w < 320) { *a = k << 8 | v; *b = y; *d = w << 7; } } a++; b++; d++;
        }
    }
}
static void lay(const u16 *s) {      /* a scene's drawings into its strips, once */
    u16 n = *s++; VSTEP = 1;
    for (; n; n--, s += 4) {
        const Pic *p = &pics[s[1]]; u16 c, k, flip = s[2];
        for (c = 0; c < p->w; c++) {
            const u16 *m = (const u16 *)(p->map+(flip ? p->w-1-c : c)*p->h); VADDR = (s[0]+c) << 6;
            for (k = p->h; k; k--) { VDATA = *m++; VDATA = *m++ | flip; }
            for (k = 16-p->h; k; k--) { VDATA = 0; VDATA = 0; }
        }
    }
}
void main(void) {
    u16 i, t; const u16 *s = (const u16 *)SETS;
    *(volatile u8 *)0x3a001f = 0; *(volatile u8 *)0x3a0001 = 0; *(volatile u8 *)0x3a001b = 0;      /* first palettes, no shadow, the cartridge's letters */
    VSTEP = 1; VADDR = 0; for (i = 0; i < 0x7000; i++) { VDATA = 0; if (!(i & 1023)) *(volatile u8 *)0x300001 = 0; }
    VADDR = 0x7000; for (i = 0; i < 0x500; i++) VDATA = 0;
    VADDR = 0x8000; for (i = 0; i < 0x600; i++) VDATA = 0;
    for (i = 0; i < 4096; i++) ((volatile u16 *)0x400000)[i] = 0x8000;
    { static const u16 ink[8] = {0, 0x0fff, 0x0fff, 0x5fcf, 0x3f8f, 0x1b6f, 0x2309, 0x8002}; for (i = 0; i < 8; i++) ((volatile u16 *)0x400000)[i] = ink[i]; }
    shade = grade = recs[0]->sky; ready = 0;
    R16(0x3c0006) = 0; R16(0x3c0008) = 0; R16(0x3c000a) = 767; R16(0x3c0006) = 0xd8; R16(0x3c000c) = 7;
    for (;;) {
        ticks = 0; t = 0; s = (const u16 *)SETS; DONE; __asm__ volatile("move.w #0x2000,%sr");
        while (t < LAST) {
            const Rec *r = recs[t];
            if (*s == t) {
                place(r); now = r; DONE; ready = 1; while (ready); lay(s+1); s += 2+4*s[1]; t++;
                if (ticks > t) t = ticks;
                continue;      /* the pictures under the flash */
            }
            place(r); now = r; DONE; ready = 1; while (ready);
            t++; if (ticks > t+1) { late++; }
        }
        __asm__ volatile("move.w #0x2700,%sr");
    }
}
