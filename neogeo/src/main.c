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
typedef struct { u8 shape, turn, tilt, pad; s16 x, y; u16 size; } Cloud;
typedef struct { const u16 *sky; u16 objs, pals, fixes, loose; } Rec;
#include "../build/where.h"
#include "../build/shapes.h"
#define LIVE 25
#define N 240
#define pics ((const Pic *)PICS)
#define recs ((const Rec *const *)FRAMES)      /* the highest byte, which the processor leaves out of an address, is the bank */
#define clouds ((const Cloud *)CLOUDS)
const u16 *volatile grade; volatile u16 ready, ticks, late, skipped; u16 shrink[TOP], high[TOP], left[TOP]; const Rec *now;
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
static s16 at[N][3], sx[N], sy[N]; static u8 deep[N];
static void cloud(const Cloud *c, u16 fresh) {      /* 240 bubbles: each goes an eighth of what is left towards its place, the whole turns */
    const signed char *to = shape[c->shape][0]; s16 *p = at[0]; u16 i, size = c->size; static s16 k[80]; static u16 many[80];
    s16 si = wave[c->turn], co = wave[c->turn+64], ti = wave[c->tilt], ct = wave[c->tilt+64], cx = c->x, cy = c->y;
    for (i = 0; i < 80; i++) { k[i] = (s32)nearer[i]*(s16)size >> 8; many[i] = 0; }
    for (i = 0; i < N; i++, p += 3) {
        s16 x, y, z, u, v, q; u16 d;
        if (fresh) { p[0] = *to++ << 6; p[1] = *to++ << 6; p[2] = *to++ << 6; }
        else { p[0] += ((s16)(*to++ << 6)-p[0]) >> 3; p[1] += ((s16)(*to++ << 6)-p[1]) >> 3; p[2] += ((s16)(*to++ << 6)-p[2]) >> 3; }
        x = p[0] >> 6; y = p[1] >> 6; z = p[2] >> 6;
        u = ((s32)x*co+(s32)z*si) >> 8; v = ((s32)z*co-(s32)x*si) >> 8; q = ((s32)y*ct-(s32)v*ti) >> 8; v = ((s32)y*ti+(s32)v*ct) >> 8;
        d = (160-v) >> 2; if (d > 79) d = v > 0 ? 0 : 79;
        deep[i] = d; many[d]++; sx[i] = cx+((s32)u*k[d] >> 8); sy[i] = cy+((s32)q*k[d] >> 8);
    }
    { u16 n = LIVE; i = 80; while (i--) { u16 m = many[i]; many[i] = n; n += m; } }      /* the farthest take the first strips */
    for (i = 0; i < N; i++) {
        u16 d = deep[i], s = many[d]++; s16 w = k[d]*9 >> 8, x, y; if (w > 16) w = 16; if (w < 2) w = 2;
        x = sx[i]-(w >> 1); y = sy[i]-(w >> 1);
        if (x > -16 && x < 320 && y > -16 && y < 224) { shrink[s] = (w-1) << 8 | ((w << 4)-1); high[s] = ((496-y) & 511) << 7 | 1; left[s] = x << 7; }
    }
}
static void lay(const u16 *s) {      /* a scene's drawings into its strips, once */
    u16 n = *s++; VSTEP = 1;
    for (; n; n--, s += 4) {
        const Pic *p = &pics[s[1]]; u16 c, k, flip = s[2];
        for (c = 0; c < p->w; c++) {
            const u16 *m = (const u16 *)(p->map+(flip ? p->w-1-c : c)*p->h); VADDR = (s[0]+c) << 6;
            for (k = p->h; k; k--) { VDATA = *m++; VDATA = (*m++ | flip)+s[3]; }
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
    { static const u16 bar[8] = {0, 0x0fd2, 0x0ffb, 0x0f34, 0x0fab, 0x0fff, 0x0408, 0x8002}; for (i = 0; i < 8; i++) ((volatile u16 *)0x400000)[16+i] = bar[i]; }
    R16(0x2ffff0) = 0; shade = grade = recs[0]->sky; ready = 0;
    R16(0x3c0006) = 0; R16(0x3c0008) = 0; R16(0x3c000a) = 767; R16(0x3c0006) = 0xd8; R16(0x3c000c) = 7;
    for (;;) {
        ticks = 0; t = 0; s = (const u16 *)SETS; DONE; __asm__ volatile("move.w #0x2000,%sr");
        while (t < LAST) {
            const Rec *r = recs[t]; R16(0x2ffff0) = (u32)r >> 24;
            if (*s != t && ticks > t+1 && r->loose) { t++; if (t < CLOUD0 || t > CLOUD1) skipped++; continue; }      /* behind the music: this picture is left out */
            if (*s == t) {
                place(r); now = r; DONE; ready = 1; while (ready); lay(s+1); s += 2+4*s[1]; t++;
                if (ticks > t) t = ticks;
                continue;      /* the pictures under the flash */
            }
            place(r); if (t >= CLOUD0 && t < CLOUD1) cloud(&clouds[t-CLOUD0], t < CLOUD0+6);
            now = r; DONE; ready = 1; while (ready);
            t++; if (ticks > t+1 && (t < CLOUD0 || t > CLOUD1)) late++;
        }
        __asm__ volatile("move.w #0x2700,%sr");
    }
}
